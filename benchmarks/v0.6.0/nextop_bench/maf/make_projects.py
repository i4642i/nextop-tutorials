"""python -m nextop_bench.maf.make_projects: writes the nextop projects. The wording is MAFBench's own: the role of its CrewAI
agent (single_agent/reasoning/config), its tasks' expected output, and the plan prompt of its Direct-LLM-Plan."""
import json
import pathlib
import shutil

import yaml

from nextop_bench.maf import SRC
from nextop_bench.settings import ALIAS

HOME = pathlib.Path(__file__).resolve().parent / "projects"
PLAN = ("Generate a clear step-by-step solution plan. Do NOT give the final answer, only the plan. "
        "Keep it concise and structured.")                  # direct_llm_planning_test.py, the plan call


def words(text: str) -> str:
    return " ".join(str(text).split())


class Project:
    def __init__(self, name: str):
        self.root, self.count = HOME / name, {"workers": 0, "skills": 0, "procedurals": 0}
        shutil.rmtree(self.root, ignore_errors=True)
        self.put("project.json", {
            "format": 1, "name": name, "nextop": ">=0.6,<0.7", "records": "normal",
            "adapters": {"llm": {"default": {"class": "nextop.adapters.openai_compat:OpenAICompatLLM",
                                             "options": {"base_url": "{env:AGENT_URL}", "key_env": "LOCAL_KEY",
                                                         "timeout": 400}}}},
            "models": [{"name": ALIAS, "llm": "default", "max_input_chars": 200000}]})

    def put(self, path: str, what) -> None:
        f = self.root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(what if isinstance(what, str) else json.dumps(what, indent=2) + "\n", encoding="utf-8")

    def next(self, kind: str) -> int:
        self.count[kind] += 1
        self.put(f"{kind}/last_id.json", {"last": self.count[kind]})
        return self.count[kind]

    def skill(self, name: str, about: str, text: str) -> str:
        """A skill in a bundle of its own; returns the bundle's id."""
        self.put(f"skills/sk{self.next('skills'):04}_{name}/SKILL.md",
                 f"---\nname: {name}\ndescription: {about}\ntools: []\n---\n{text}\n")
        pm = f"pm{self.next('procedurals'):04}"
        self.put(f"procedurals/{pm}.json", {"id": pm, "name": name.replace("_", " "), "skills": [name]})
        return pm

    def worker(self, flow: str, role: str, request: str, outputs: dict, navigator: dict, bundles: list) -> None:
        """One worker and the flow that runs it. outputs: {output id: (field, what the field is)}."""
        w = f"w{self.next('workers'):04}"
        self.put(f"workers/{w}/worker.json", {
            "id": w, "name": "Agent", "title": "Agent", "model": ALIAS, "llm": "default", "procedurals": bundles,
            "toolboxes": [], "navigator": navigator,
            "inputs": [{"name": "request", "description": request, "required": True}]})
        self.put(f"workers/{w}/role.md", role + "\n")
        for o, (field, about) in outputs.items():
            self.put(f"workers/{w}/output/{o}/schema.json", {
                "type": "object", "properties": {field: {"type": "string", "description": about}}, "required": [field]})
        self.put(f"flows/{flow}.json", {"blocks": [{"id": "agent", "type": "worker", "worker": w}], "lines": []})


def main() -> None:
    conf = SRC / "single_agent" / "reasoning" / "config"
    who = yaml.safe_load((conf / "agents.yaml").read_text(encoding="utf-8"))["reasoner"]
    tasks = yaml.safe_load((conf / "tasks.yaml").read_text(encoding="utf-8"))
    role = f"You are {words(who['role'])}. {words(who['backstory'])}\nYour goal is: {words(who['goal'])}"
    p = Project("reasoning")
    plan = p.skill("make_a_plan", "Plan how to solve the task.", PLAN)
    solve = p.skill("solve_with_the_plan", "Solve the task with the plan.", "Use the provided plan to solve the task.")
    only = p.skill("solve_the_task", "Solve the task.", "Solve the task.")     # a nextop worker has one skill at least
    for name in ("gsm8k", "csqa", "math"):
        answer = words(tasks[f"{name}_task"]["expected_output"])
        p.worker(f"{name}_noplan", role, "the task", {"o1": ("answer", answer)}, {"mode": "free"}, [only])
        p.worker(f"{name}_plan", role, "the task", {"o1": ("plan", "the plan"), "o2": ("answer", answer)},
                 {"mode": "task", "steps": {"plan": {"procedural": [plan], "output": "o1"},
                                            "answer": {"procedural": [solve], "output": "o2"}}}, [plan, solve])
    p = Project("overhead")                                   # the words of the AutoGen and OpenAI SDK runners
    say = "Answer the question briefly and correctly."
    p.worker("main", "You are an assistant.", "the question", {"o1": ("answer", "the answer")}, {"mode": "free"},
             [p.skill("answer_the_question", "Answer the question.", say)])
    print("written:", HOME)


if __name__ == "__main__":
    main()
