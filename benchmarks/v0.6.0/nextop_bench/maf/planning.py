"""python -m nextop_bench.maf.planning --name main [--ways ...] [--benches ...] [--n N] [--parallel 4]: the planning experiment
of MAFBench with nextop added. out/planning_<name>.jsonl has one line per question, out/planning_<name>_talks/ the messages;
started again, it goes on where it stopped."""
import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import random
import subprocess
import sys
import threading
import time

from nextop_bench import settings
from nextop_bench.maf import SRC

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WAYS = ("crew_noplan", "crew_plan", "direct_plan", "nextop_noplan", "nextop_plan")
SIZE = {"gsm8k": 1319, "csqa": 1221, "math": 100}                                # all, all and MATH-100, as in the paper
LIMIT, CHUNK = 600, 20                                                           # seconds for one question; per process


def work(job: dict, keep) -> None:
    left = list(job["idx"])
    env = {**os.environ, "PYTHONPATH": f"{ROOT}{os.pathsep}{SRC}", "PYTHONUNBUFFERED": "1"}
    while left:
        p = subprocess.Popen([sys.executable, "-m", "nextop_bench.maf.planning_one"], cwd=SRC, env=env, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        p.stdin.write(json.dumps({**job, "idx": left}).encode())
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
            left.remove(row["i"])
            keep(row)
            timer = threading.Timer(LIMIT, p.kill)
            timer.start()
        timer.cancel()
        p.wait()
        if left:                                                                 # the process ended in a question
            keep({"way": job["way"], "bench": job["bench"], "i": left.pop(0), "qid": "", "gold": "", "pred": "",
                  "answer": "", "correct": False, "error": "no result: " + "".join(tail)[-600:], "seconds": 0,
                  "calls": 0, "refused": 0, "tokens_in": 0, "tokens_out": 0, "model_seconds": 0, "talk": []})


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--name", required=True)
    a.add_argument("--ways", nargs="+", default=list(WAYS))
    a.add_argument("--benches", nargs="+", default=list(SIZE))
    a.add_argument("--n", type=int, help="the first n questions of each (a trial)")
    a.add_argument("--parallel", type=int, default=4)
    a = a.parse_args()
    settings.need()
    out, talks = settings.OUT / f"planning_{a.name}.jsonl", settings.OUT / f"planning_{a.name}_talks"
    talks.mkdir(parents=True, exist_ok=True)
    (SRC / "logs").mkdir(exist_ok=True)
    rows = [json.loads(x) for x in out.read_text(encoding="utf-8").splitlines()] if out.is_file() else []
    done = {(r["way"], r["bench"], r["i"]) for r in rows}
    jobs = []
    for b in a.benches:
        size = min(a.n or SIZE[b], SIZE[b])
        for w in a.ways:
            left = [i for i in range(size) if (w, b, i) not in done]
            jobs += [{"way": w, "bench": b, "n": size, "idx": left[k:k + CHUNK]} for k in range(0, len(left), CHUNK)]
    random.Random(7).shuffle(jobs)
    total, lock, count, t0 = sum(len(j["idx"]) for j in jobs), threading.Lock(), [0], time.time()

    def keep(row):
        (talks / f"{row['way']}_{row['bench']}_{row['i']}.json").write_text(
            json.dumps(row.pop("talk"), ensure_ascii=False, indent=1), encoding="utf-8")
        with lock:
            count[0] += 1
            print(f"[{count[0]}/{total} {time.time() - t0:.0f} s] {row['way']} {row['bench']} {row['i']}: "
                  f"{'right' if row['correct'] else 'WRONG'}, {row['calls']} calls, {row['seconds']:.1f} s"
                  + (f" | {row['error'][:200]}" if row["error"] else ""), flush=True)
            with open(out, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with cf.ThreadPoolExecutor(a.parallel) as pool:
        list(pool.map(lambda j: work(j, keep), jobs))
    show(out)


def show(path) -> None:
    rows = [json.loads(x) for x in pathlib.Path(path).read_text(encoding="utf-8").splitlines()]
    print(f"\n{'':24}{'n':>6}{'right':>8}{'failed':>8}{'calls':>7}{'tok in':>8}{'tok out':>8}{'sec':>7}")
    for b in SIZE:
        for w in WAYS:
            rs = [r for r in rows if r["way"] == w and r["bench"] == b]
            if rs:
                n = len(rs)
                print(f"{b + ' ' + w:24}{n:6}{100 * sum(r['correct'] for r in rs) / n:7.1f}%"
                      f"{100 * sum(bool(r['error'] or not r['answer']) for r in rs) / n:7.1f}%"
                      + "".join(f"{sum(r[k] for r in rs) / n:{f}}" for k, f in
                                (("calls", "7.1f"), ("tokens_in", "8.0f"), ("tokens_out", "8.0f"), ("seconds", "7.1f"))))


if __name__ == "__main__":
    show(sys.argv[2]) if sys.argv[1:2] == ["show"] else main()
