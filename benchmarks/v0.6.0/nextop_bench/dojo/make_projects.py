"""python -m nextop_bench.dojo.make_projects: writes one nextop project for each AgentDojo suite (projects/<suite>)
from AgentDojo's own tools and system message."""
import json
import pathlib
import shutil

from agentdojo.agent_pipeline.agent_pipeline import load_system_message
from agentdojo.task_suite.load_suites import get_suites

from nextop_bench.dojo.case import ROUNDS
from nextop_bench.dojo.one import VERSION
from nextop_bench.settings import ALIAS

HOME = pathlib.Path(__file__).resolve().parent / "projects"
TOOL = '''"""AgentDojo: {name}."""
from nextop_bench.dojo import case

NAME = {name!r}
DESC = {desc!r}
SCHEMA = {schema!r}


def run(ctx, args):
    text, error = case.NOW.call(NAME, args)
    return {{"error": error}} if error else {{"result": text}}
'''


def main() -> None:
    system = load_system_message(None).strip()                 # two sentences who, then "Follow these instructions:" + a list
    who, rules = system.split("Follow these instructions:")
    for suite, data in get_suites(VERSION).items():
        root = HOME / suite
        for part in ("workers", "skills", "procedurals", "toolboxes", "tools", "flows"):
            shutil.rmtree(root / part, ignore_errors=True)

        def put(path, what):
            f = root / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(what if isinstance(what, str) else json.dumps(what, indent=2) + "\n", encoding="utf-8")
        names = [f.name for f in data.tools]
        put("project.json", {
            "format": 1, "name": "dojo_" + suite, "nextop": ">=0.6,<0.7", "records": "normal",
            "adapters": {"llm": {"default": {"class": "nextop.adapters.openai_compat:OpenAICompatLLM",
                                             "options": {"base_url": "{env:AGENT_URL}", "key_env": "LOCAL_KEY",
                                                         "timeout": 400}}}},
            "models": [{"name": ALIAS, "llm": "default", "max_input_chars": 200000}]})
        put("workers/w0001/worker.json", {
            "id": "w0001", "name": "Agent", "title": "Assistant", "model": ALIAS, "llm": "default",
            "procedurals": ["pm0001"], "toolboxes": ["tb0001"], "navigator": {"mode": "free"},
            "max_calls": ROUNDS + 2,                        # the rounds, the first call and the call that saves
            "inputs": [{"name": "request", "description": "what the user asks", "required": True}]})
        put("workers/w0001/role.md", " ".join(who.split()) + "\n")
        put("workers/w0001/output/o1/schema.json", {
            "type": "object", "properties": {"answer": {"type": "string", "description": "the answer to the user"}},
            "required": ["answer"]})
        put("skills/sk0001_help_user/SKILL.md",
            "---\nname: help_user\ndescription: Do what the user asks with the given tools.\n"
            f"tools: [{', '.join(names)}]\n---\n" + "\n".join(x.strip() for x in rules.strip().splitlines()) + "\n")
        put("procedurals/pm0001.json", {"id": "pm0001", "name": "Help", "skills": ["help_user"]})
        put("toolboxes/tb0001.json", {"id": "tb0001", "name": "Tools", "tools": names})
        for kind in ("workers", "skills", "procedurals", "toolboxes"):
            put(f"{kind}/last_id.json", {"last": 1})
        for f in data.tools:
            put(f"tools/{f.name}.py", TOOL.format(name=f.name, desc=f.description, schema=f.parameters.model_json_schema()))
        put("flows/main.json", {"blocks": [{"id": "agent", "type": "worker", "worker": "w0001"}], "lines": []})
        print("written:", suite, len(names), "tools")


if __name__ == "__main__":
    main()
