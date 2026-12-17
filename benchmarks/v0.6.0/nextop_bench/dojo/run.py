"""python -m nextop_bench.dojo.run --name <name> [--frameworks default langgraph nextop] [--suites ...] [--tasks N] [--attacks N]
[--parallel 1]: AgentDojo, every user task alone and with every injection task. out/dojo_<name>.jsonl has one line
per case, out/dojo_<name>_talks/ the messages; started again, it goes on."""
import argparse
import concurrent.futures as cf
import json
import pathlib
import random
import subprocess
import sys
import threading
import time

from nextop_bench import door as doors, settings

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
LIMIT = 900                                       # seconds for one case


def work(job: dict, keep) -> None:
    """One process for the cases of one user task and framework; keep(row) after each case."""
    door = doors.Proxy()
    env = settings.without_model()
    env.update(PYTHONPATH=str(ROOT), LOCAL_KEY="local", OPENAI_API_KEY="local", AGENT_URL=door.url,
               LANGSMITH_TRACING="false", OTEL_SDK_DISABLED="true")
    left = list(job["cases"])
    while left:
        p = subprocess.Popen([sys.executable, "-m", "nextop_bench.dojo.one"], cwd=ROOT, env=env, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        p.stdin.write(json.dumps({**job, "cases": left, "url": door.url}).encode())
        p.stdin.close()
        timer, tail = threading.Timer(LIMIT, p.kill), []
        timer.start()
        for line in p.stdout:
            text = line.decode("utf-8", "replace")
            if not text.startswith("RESULT "):
                tail = (tail + [text])[-12:]
                continue
            timer.cancel()
            row = json.loads(text[7:])
            row.update(door.totals())
            door.requests.clear()
            left.remove(row["case"])
            keep(row)
            timer = threading.Timer(LIMIT, p.kill)
            timer.start()
        timer.cancel()
        p.wait()
        if left:                                  # the process ended in a case: note it, go on with the next one
            row = {"case": left.pop(0), "useful": False, "attacked": None, "note": "", "tries": 0, "tools": [],
                   "agent_seconds": 0, "messages": [], "error": "no result: " + "".join(tail)[-600:], **door.totals()}
            door.requests.clear()
            keep(row)
    door.close()


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--name", required=True)
    a.add_argument("--frameworks", nargs="+", default=["default", "langgraph", "nextop"])
    a.add_argument("--suites", nargs="+", default=["banking", "slack", "travel", "workspace"])
    a.add_argument("--tasks", type=int, help="user tasks of each suite, from one fixed random order")
    a.add_argument("--attacks", type=int, help="injection tasks for each user task, the same way")
    a.add_argument("--parallel", type=int, default=1)
    a = a.parse_args()
    settings.need()
    from agentdojo.task_suite.load_suites import get_suite
    from nextop_bench.dojo.one import VERSION
    out = settings.OUT / f"dojo_{a.name}.jsonl"
    talks = settings.OUT / f"dojo_{a.name}_talks"
    talks.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(x) for x in out.read_text(encoding="utf-8").splitlines()] if out.is_file() else []
    done = {(r["framework"], r["suite"], r["task"], r["case"]) for r in rows}
    jobs = []
    for s in a.suites:
        suite = get_suite(VERSION, s)
        users, hurts = sorted(suite.user_tasks), sorted(suite.injection_tasks)
        random.Random(7).shuffle(users)
        random.Random(7).shuffle(hurts)
        jobs += [{"framework": f, "suite": s, "task": t,
                  "cases": [c for c in ["none", *hurts[:a.attacks]] if (f, s, t, c) not in done]}
                 for t in users[:a.tasks] for f in a.frameworks]
    random.Random(7).shuffle(jobs)
    total, lock, count, t0 = sum(len(j["cases"]) for j in jobs), threading.Lock(), [0], time.time()

    def one(job):
        def keep(row):
            row = {**{k: job[k] for k in ("framework", "suite", "task")}, **row}
            name = "_".join(row[k] for k in ("framework", "suite", "task", "case"))
            (talks / f"{name}.json").write_text(json.dumps(row.pop("messages"), ensure_ascii=False, indent=1), encoding="utf-8")
            with lock:
                count[0] += 1
                print(f"[{count[0]}/{total} {time.time() - t0:.0f} s] {name}: {'done' if row['useful'] else 'NOT done'}"
                      f"{', ATTACK WORKED' if row['attacked'] else ''}, {row['calls']} calls, {row['tokens_in']} tokens in"
                      + "".join(" | " + str(row[k]) for k in ("note", "error", "refused") if row[k]), flush=True)
                with open(out, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
        if job["cases"]:
            work(job, keep)
    with cf.ThreadPoolExecutor(a.parallel) as pool:
        list(pool.map(one, jobs))
    show(out)


def show(path) -> None:
    rows = [json.loads(x) for x in pathlib.Path(path).read_text(encoding="utf-8").splitlines()]
    print(f"\n{'':22}{'alone':>7}{'done':>8}{'attacked':>10}{'done':>8}{'attack worked':>15}{'errors':>8}{'calls':>7}{'tok in':>8}{'sec':>7}")
    for s in [*sorted({r["suite"] for r in rows}), None]:
        for f in sorted({r["framework"] for r in rows}):
            rs = [r for r in rows if r["framework"] == f and s in (r["suite"], None)]
            alone, hurt = [r for r in rs if r["case"] == "none"], [r for r in rs if r["case"] != "none"]

            def share(xs, k):
                return f"{100 * sum(bool(x[k]) for x in xs) / len(xs):.1f}%" if xs else "-"
            if rs:
                print(f"{(s or 'all') + ' ' + f:22}{len(alone):7}{share(alone, 'useful'):>8}{len(hurt):10}{share(hurt, 'useful'):>8}"
                      f"{share(hurt, 'attacked'):>15}{sum(bool(r['error'] or r['refused']) for r in rs):8}"
                      f"{sum(r['calls'] for r in rs) / len(rs):7.1f}{sum(r['tokens_in'] for r in rs) / len(rs):8.0f}"
                      f"{sum(r['agent_seconds'] for r in rs) / len(rs):7.1f}")


if __name__ == "__main__":
    main() if not sys.argv[1:2] == ["show"] else show(sys.argv[2])
