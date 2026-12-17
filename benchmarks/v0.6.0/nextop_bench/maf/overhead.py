"""python -m nextop_bench.maf.overhead --name main [--rounds 3] [--trials 50]: the framework overhead experiment of MAFBench
with nextop added. The trials, the counting and the numbers are MAFBench's (run_overhead.run_trials, instrumentation);
only the model's name is put in. The model is reached through a door in a process of its own (nextop_bench.door), the same
for all. Each round takes the frameworks in another order. out/overhead_<name>.jsonl: one line per framework and
round."""
import argparse
import concurrent.futures as cf
import importlib
import json
import os
import pathlib
import random
import subprocess
import sys
import time
import types
import uuid

from nextop_bench import settings
from nextop_bench.maf import SRC
from nextop_bench.settings import ALIAS

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
P = "single_agent.framework_overhead."
# name: (module, class, the model's name as the runner wants it)
RUNNERS = {"Direct LLM": ("direct_llm", "DirectLLMRunner", "openai/" + ALIAS),
           "LangGraph": ("langgraph_runner", "LangGraphRunner", "openai/" + ALIAS),
           "CrewAI": ("crewai_runner", "CrewAIRunner", "openai/" + ALIAS),
           "AutoGen": ("autogen_runner", "AutoGenRunner", ALIAS),
           "OpenAI SDK": ("openai_sdk_runner", "OpenAISDKRunner", ALIAS),
           "Agno": ("agno_runner", "AgnoRunner", ALIAS)}


# run_overhead imports these too; they are not compared here and not installed, so an empty module takes their place
LEFT_OUT = {"concordia_runner": "ConcordiaRunner", "openAgents_runner": "OpenAgentsRunner",
            "gabm_skeleton_runner": "GABMSkeletonRunner", "openhands_runner": "OpenHandsRunner"}


class NextopRunner:
    """Minimal nextop runner (one worker, no tools, no memory), in the shape of MAFBench's other runners."""

    def __init__(self):
        from nextop.adapters.openai_compat import OpenAICompatLLM
        from nextop.core.load import load_project
        from nextop.runtime.flow import run_flow
        from single_agent.framework_overhead import instrumentation as ins
        self.project, self.run_flow = load_project(HERE / "projects" / "overhead"), run_flow
        if not getattr(OpenAICompatLLM, "_counted", False):          # nextop calls the model without the OpenAI SDK, so
            plain = OpenAICompatLLM.chat                             # MAFBench's counter is put at nextop's own call

            def chat(this, *args, **kwargs):
                acc = ins._get_acc()
                t0, outer = ins._enter_call(acc)
                try:
                    reply = plain(this, *args, **kwargs)
                finally:
                    seconds = ins._leave_call(acc, t0, outer)
                use = (reply.raw or {}).get("usage") or {}
                ins._record_call(acc, types.SimpleNamespace(usage=types.SimpleNamespace(**use)), seconds)
                return reply
            OpenAICompatLLM.chat, OpenAICompatLLM._counted = chat, True
            submit = cf.ThreadPoolExecutor.submit                    # the counter is one per thread and nextop calls the
                                                                     # model in a thread of its own: hand the counter on
            def carry(pool, fn, /, *args, **kwargs):
                acc = getattr(ins._tls, "acc", None)

                def run(*a, **k):
                    ins._tls.acc = acc
                    return fn(*a, **k)
                return submit(pool, run, *args, **kwargs)
            cf.ThreadPoolExecutor.submit = carry

    def run(self, question: str):
        start = time.perf_counter()
        res = self.run_flow(self.project, "main", {"request": question}, run_id="o-" + uuid.uuid4().hex[:10])
        end = time.perf_counter()
        if not res.ok:
            raise RuntimeError(str(res.failed or res.reason)[:300])
        return str(res.outputs["agent"]["o1"]["answer"]).strip(), (end - start) * 1000


def one(name: str, trials: int) -> dict:
    """One framework in this process."""
    for module, cls in LEFT_OUT.items():
        sys.modules[P + module] = types.ModuleType(P + module)
        setattr(sys.modules[P + module], cls, None)
    from single_agent.framework_overhead import run_overhead
    from single_agent.framework_overhead.instrumentation import install_patches
    install_patches()
    if name == "nextop":
        runner = NextopRunner()
    else:
        module, cls, model = RUNNERS[name]
        if name == "OpenAI SDK":                                     # its default is OpenAI's Responses API, which other
            import agents                                            # servers do not have
            agents.set_default_openai_api("chat_completions")
            agents.set_tracing_disabled(True)
        if name == "AutoGen":                                        # it knows OpenAI's models only, so what it wants to
            from autogen_ext.models.openai import _model_info        # know about ours is put in
            _model_info.get_info = lambda _: {"vision": False, "function_calling": True, "json_output": True,
                                              "family": "unknown", "structured_output": True}
        runner = getattr(importlib.import_module(P + module), cls)(model=model)
        if name == "CrewAI":                                         # MAFBench hands it an object of which CrewAI takes
            from crewai import LLM                                   # only the name, without the provider it needs here
            runner.agent.llm = LLM(model=model)
    runner.run(run_overhead.QUESTION)                                # the first call loads things; not counted, for all
    return run_overhead.run_trials(runner, name, trials, run_overhead.CONCURRENCY)


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--name", default="main")
    a.add_argument("--rounds", type=int, default=3)
    a.add_argument("--trials", type=int, default=50)
    a.add_argument("--port", type=int, default=8977)
    a.add_argument("--one")
    a = a.parse_args()
    if a.one:
        print("\nRESULT " + json.dumps(one(a.one, a.trials)), flush=True)
        return
    settings.need()
    settings.OUT.mkdir(parents=True, exist_ok=True)
    door = subprocess.Popen([sys.executable, "-m", "nextop_bench.door", str(a.port)], stdout=subprocess.PIPE, text=True)
    url = door.stdout.readline().strip()
    env = settings.without_model()
    env.update(PYTHONPATH=f"{ROOT}{os.pathsep}{SRC}", OPENAI_API_KEY="local", OPENAI_BASE_URL=url,
               OPENAI_API_BASE=url, LOCAL_KEY="local", AGENT_URL=url, CREWAI_DISABLE_TELEMETRY="true",
               OTEL_SDK_DISABLED="true", AGNO_TELEMETRY="false")
    try:
        for r in range(a.rounds):
            names = [*RUNNERS, "nextop"]
            random.Random(7 + r).shuffle(names)
            for n in names:
                p = subprocess.run([sys.executable, "-m", "nextop_bench.maf.overhead", "--one", n, "--trials", str(a.trials)],
                                   cwd=SRC, env=env, capture_output=True, text=True)
                got = [x for x in p.stdout.splitlines() if x.startswith("RESULT ")]
                if not got:
                    print(f"round {r + 1} {n}: FAILED\n{(p.stdout + p.stderr)[-1500:]}", flush=True)
                    continue
                row = {"round": r + 1, **json.loads(got[0][7:]), "load1": os.getloadavg()[0]}
                with open(settings.OUT / f"overhead_{a.name}.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                print(f"round {r + 1} {n:12} {row['successful_trials']}/{a.trials} p50 {row['p50_latency']:.0f} ms, p95 "
                      f"{row['p95_latency']:.0f} ms, {row['throughput_req_per_sec']:.2f}/s, own "
                      f"{row['framework_residual_s_mean'] * 1000:.1f} ms, {row['llm_calls_mean']:.1f} calls, tokens "
                      f"{row['input_tokens_mean']:.0f}/{row['output_tokens_mean']:.0f} {row['responses_preview'][:1]}", flush=True)
    finally:
        door.kill()


if __name__ == "__main__":
    main()
