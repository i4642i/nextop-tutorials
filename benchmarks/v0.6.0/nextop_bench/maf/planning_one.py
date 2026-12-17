"""One process of the planning experiment: reads {"way", "bench", "n", "idx": [...]}, answers those questions one after
the other and prints one RESULT {...} for each. The questions, the grading, the CrewAI crews and the direct planner are
MAFBench's. Run in the MAFBench folder (planning.py does)."""
import json
import os
import pathlib
import sys
import time
import uuid

job = json.loads(sys.stdin.read())
WAY, BENCH = job["way"], job["bench"]

from nextop_bench.door import Proxy                                              # noqa: E402
from nextop_bench.maf import SRC                                                 # noqa: E402
from nextop_bench.settings import ALIAS, extra                                   # noqa: E402

door = Proxy(keep_bodies=True, add=extra())
os.environ.update(OPENAI_API_KEY="local", OPENAI_BASE_URL=door.url, OPENAI_API_BASE=door.url, LOCAL_KEY="local",
                  AGENT_URL=door.url, CREWAI_DISABLE_TELEMETRY="true", OTEL_SDK_DISABLED="true")

from single_agent.reasoning import config                                        # noqa: E402

SRC_HERE = pathlib.Path(__file__).resolve().parent
NAME = "openai/" + ALIAS                                                         # how LiteLLM names the server's model
config.CONFIG.update(llm=NAME, planning_llm=NAME, judge_llm=ALIAS, planning=WAY == "crew_plan")


def questions():
    if BENCH == "gsm8k":
        from benchmarks.gsm8k import GSM8KBenchmark
        return GSM8KBenchmark(split="test", n=job["n"])
    if BENCH == "csqa":
        from benchmarks.csqa import CSQABenchmark
        return CSQABenchmark(split="validation", n=job["n"])
    from benchmarks.math import MATHBenchmark
    # MAFBench takes its 100 questions in the order in which the disk lists the folders, so another machine gets others:
    # math_100.txt names the ones we used
    bench = MATHBenchmark(root="data/MATH/test")
    by_id = {q.qid: q for q in bench.questions}
    ids = (SRC_HERE / "math_100.txt").read_text(encoding="utf-8").split()
    bench.questions = [by_id[i] for i in ids[:job["n"]]]
    return bench


def crew_way():
    """MAFBench's crew, one for all questions, as in its crewai_test.py."""
    from single_agent.reasoning import crew_csqa, crew_gsm8k, crew_math
    cls = {"gsm8k": crew_gsm8k.SingleAgentCrewGSM8K, "csqa": crew_csqa.SingleAgentCrewCSQA,
           "math": crew_math.SingleAgentCrewMATH}[BENCH]
    crew = cls().crew()
    return lambda q: str(crew.kickoff(inputs={"question": q, "planning": config.CONFIG["planning"]})).strip()


def direct_way():
    from single_agent.reasoning import direct_llm_planning_test as direct
    mode = {"gsm8k": "gsm8k_number", "csqa": "csqa_mcq", "math": "math_expression"}[BENCH]
    return lambda q: direct.solve_with_direct_planning(q, NAME, NAME, answer_mode=mode)[1]


def nextop_way():
    """One worker; the task is the description CrewAI gets. nextop_plan: a step that plans, then a step that answers."""
    import yaml
    from nextop.core.load import load_project
    from nextop.runtime.flow import run_flow
    from nextop_bench.maf.make_projects import HOME, words
    project = load_project(HOME / "reasoning")
    tasks = yaml.safe_load((SRC / "single_agent/reasoning/config/tasks.yaml").read_text(encoding="utf-8"))
    form, last = tasks[f"{BENCH}_task"]["description"], "o2" if WAY == "nextop_plan" else "o1"

    def ask(q):
        res = run_flow(project, f"{BENCH}_{'plan' if WAY == 'nextop_plan' else 'noplan'}",
                       {"request": form.replace("{question}", q).strip()}, run_id="m-" + uuid.uuid4().hex[:10])
        if not res.ok:
            raise RuntimeError(str(res.failed or res.reason)[:400])
        return str(res.outputs["agent"][last]["answer"])
    return ask


bench = questions()
way = {"crew_noplan": crew_way, "crew_plan": crew_way, "direct_plan": direct_way}.get(WAY, nextop_way)()
for i in job["idx"]:
    q = bench.questions[i]
    door.requests.clear()
    error, t0 = "", time.perf_counter()
    try:
        pred = way(q.question)
    except Exception as e:                                                       # as MAFBench: counted as wrong
        pred, error = "", f"{type(e).__name__}: {str(e)[:400]}"
    seconds, use = time.perf_counter() - t0, door.totals()                       # before the judge's call (MATH)
    talk = [{"sent": r["body"]["messages"], "tools": [t["function"]["name"] for t in r["body"].get("tools", [])],
             "reply": r.get("reply")} for r in door.requests]
    bench.set_pred(q, pred or "FAILED", time_used=seconds, llm_response=pred)
    print("\nRESULT " + json.dumps({"way": WAY, "bench": BENCH, "i": i, "qid": q.qid, "gold": q.gold, "pred": q.pred,
                                    "answer": pred[:2000], "correct": bool(q.correct and not error), "error": error,
                                    "seconds": round(seconds, 3), **use, "talk": talk}, ensure_ascii=False), flush=True)
