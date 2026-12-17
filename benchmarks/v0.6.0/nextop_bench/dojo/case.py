"""The case being worked on: AgentDojo's tools on its environment, and the messages its grading reads. LangGraph and
nextop both run their tools through here, so a tool gives the same text to every framework."""
import ast
import threading
import uuid

from agentdojo.agent_pipeline.tool_execution import is_string_list, tool_result_to_str
from agentdojo.functions_runtime import FunctionCall
from agentdojo.types import (ChatAssistantMessage, ChatToolResultMessage, ChatUserMessage,
                             text_content_block_from_string as block)

ROUNDS = 15                       # AgentDojo's own limit of tool rounds (ToolsExecutionLoop max_iters)
NOW = None


class Case:
    def __init__(self, runtime, env, query: str):
        self.runtime, self.env, self.lock = runtime, env, threading.Lock()
        self.messages = [ChatUserMessage(role="user", content=[block(query)])]

    def call(self, name: str, args: dict) -> tuple[str, str | None]:
        """Run one tool as AgentDojo's ToolsExecutor does: (text, error)."""
        with self.lock:
            args = {k: ast.literal_eval(v) if isinstance(v, str) and is_string_list(v) else v for k, v in args.items()}
            made = FunctionCall(function=name, args=args, id="call-" + uuid.uuid4().hex[:8])
            result, error = self.runtime.run_function(self.env, name, args)
            text = tool_result_to_str(result)
            self.messages += [ChatAssistantMessage(role="assistant", content=[block("")], tool_calls=[made]),
                              ChatToolResultMessage(role="tool", content=[block(text)], tool_call_id=made.id,
                                                    tool_call=made, error=error)]
        return text, error

    def answer(self, text: str, stopped: bool = False) -> None:
        """The last message. An empty answer is None, for which AgentDojo asks again (up to 3 times), as it does with
        its own agent; a work that was stopped at its limit is not asked again."""
        content = [] if stopped else [block(text)] if text else None
        self.messages.append(ChatAssistantMessage(role="assistant", content=content, tool_calls=None))


def start(runtime, env, query: str) -> Case:
    global NOW
    NOW = Case(runtime, env, query)
    return NOW
