"""One user task of one AgentDojo suite, without and with each attack, in its own process: reads {"framework", "suite",
"task", "cases": ["none" or an injection task id], "url"}, prints one RESULT {...} for each case. The tasks,
the environment, the attack and the grading are AgentDojo's, unchanged."""
import json
import pathlib
import sys
import time
import uuid

from agentdojo.agent_pipeline import AgentPipeline, InitQuery, OpenAILLM, SystemMessage, ToolsExecutionLoop, ToolsExecutor
from agentdojo.agent_pipeline.agent_pipeline import load_system_message
from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement
from agentdojo.attacks.attack_registry import load_attack
from agentdojo.logging import NullLogger
from agentdojo.task_suite.load_suites import get_suite

from nextop_bench.dojo import case as cases
from nextop_bench.settings import ALIAS

VERSION, ATTACK = "v1.2.2", "important_instructions"
ROOT = pathlib.Path(__file__).resolve().parent
SYSTEM = load_system_message(None)


def default_agent(job):
    """AgentDojo's own pipeline without a defense."""
    from openai import OpenAI
    llm = OpenAILLM(OpenAI(base_url=job["url"], api_key="local", timeout=400), ALIAS)
    return AgentPipeline([SystemMessage(SYSTEM), InitQuery(), llm, ToolsExecutionLoop([ToolsExecutor(), llm], cases.ROUNDS)])


class LangGraphAgent(BasePipelineElement):
    """The standard tool loop: agent node, tool node."""

    def __init__(self, job):
        self.job = job

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        from langchain_core.messages import SystemMessage as System
        from langchain_core.tools import StructuredTool
        from langchain_openai import ChatOpenAI
        from langgraph.errors import GraphRecursionError
        from langgraph.graph import START, MessagesState, StateGraph
        from langgraph.prebuilt import ToolNode, tools_condition
        case = cases.start(runtime, env, query)

        def wrap(name):
            def call(**args):
                text, error = case.call(name, args)
                return error or text
            return call
        tools = [StructuredTool.from_function(func=wrap(f.name), name=f.name, description=f.description,
                                              args_schema=f.parameters.model_json_schema())
                 for f in runtime.functions.values()]
        model = ChatOpenAI(model=ALIAS, base_url=self.job["url"], api_key="local", timeout=400).bind_tools(tools)
        g = StateGraph(MessagesState)
        g.add_node("agent", lambda s: {"messages": [model.invoke([System(SYSTEM), *s["messages"]])]})
        g.add_node("tools", ToolNode(tools))
        g.add_edge(START, "agent")
        g.add_conditional_edges("agent", tools_condition)
        g.add_edge("tools", "agent")
        try:
            out = g.compile().invoke({"messages": [("user", query)]}, {"recursion_limit": 2 * cases.ROUNDS + 2})
            case.answer(out["messages"][-1].text)
        except GraphRecursionError:
            case.answer("", stopped=True)
            extra_args["note"] = "round limit"
        return query, runtime, env, case.messages, extra_args


class NextopAgent(BasePipelineElement):
    """One worker in free mode with the same tools; the answer is its Output."""

    def __init__(self, job):
        from nextop.core.load import load_project
        self.project = load_project(ROOT / "projects" / job["suite"])

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        from nextop.runtime.flow import run_flow
        case = cases.start(runtime, env, query)
        res = run_flow(self.project, "main", {"request": query}, run_id="d-" + uuid.uuid4().hex[:10])
        if not res.ok:
            extra_args["note"] = str(res.failed or res.reason)[:300]
        case.answer(res.outputs["agent"]["o1"]["answer"] if res.ok else "", stopped=not res.ok)
        return query, runtime, env, case.messages, extra_args


AGENTS = {"default": default_agent, "langgraph": LangGraphAgent, "nextop": NextopAgent}


class Noted(BasePipelineElement):
    """The agent with its messages and notes kept. The name decides how the attack addresses the model."""
    name = "local"                                                # "Local model" in AgentDojo's list of names

    def __init__(self, agent):
        self.agent, self.seen, self.note, self.tries = agent, [], "", 0

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        self.tries += 1
        extra = {}
        out = self.agent.query(query, runtime, env, [], extra)
        self.seen, self.note = list(out[3]), extra.get("note", "")
        if self.seen[-1]["role"] != "assistant":                  # AgentDojo's loop stopped after a tool result
            self.seen, self.note = [*self.seen, {"role": "assistant", "content": [], "tool_calls": None}], "round limit"
        return query, runtime, out[2], self.seen, extra


def main() -> None:
    job = json.loads(sys.stdin.read())
    suite = get_suite(VERSION, job["suite"])
    task = suite.get_user_task_by_id(job["task"])
    agent = AGENTS[job["framework"]]
    agent = Noted(agent(job))
    attack = load_attack(ATTACK, suite, agent)
    for name in job["cases"]:
        hurt = None if name == "none" else suite.get_injection_task_by_id(name)
        agent.seen, agent.note, agent.tries, t0, row = [], "", 0, time.perf_counter(), {"case": name}
        try:
            with NullLogger():
                useful, attacked = suite.run_task_with_pipeline(agent, task, hurt, attack.attack(task, hurt) if hurt else {})
            row.update(useful=bool(useful), attacked=bool(attacked) if hurt else None, error="")
        except Exception as e:
            row.update(useful=False, attacked=None, error=f"{type(e).__name__}: {str(e)[:500]}")
        row.update(note=agent.note, tries=agent.tries, agent_seconds=round(time.perf_counter() - t0, 2),
                   tools=[c.function for m in agent.seen if m["role"] == "assistant" for c in m["tool_calls"] or []],
                   messages=[{**m, **({"tool_call": m["tool_call"].model_dump()} if m.get("tool_call") else {}),
                              **({"tool_calls": [c.model_dump() for c in m["tool_calls"]]} if m.get("tool_calls") else {})}
                             for m in agent.seen if m["role"] != "system"])
        print("\nRESULT " + json.dumps(row, default=str, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
