"""python -m nextop_bench.report: our results (results/*.jsonl.gz).
python -m nextop_bench.report <name>: your runs out/*_<name>.jsonl next to ours. Needs Python only, no packages."""
import gzip
import json
import math
import sys

from nextop_bench.settings import OUT

OURS = OUT.parent / "results"


def load(path):
    if not path.is_file():
        return []
    text = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    return [json.loads(x) for x in text.decode("utf-8").splitlines()]


def share(rows, key):
    """A share in percent with its 95 % interval (Wilson)."""
    n, k, z = len(rows), sum(bool(r[key]) for r in rows), 1.96
    if not n:
        return "-"
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{100 * p:.1f} % ({100 * (mid - half):.1f}-{100 * (mid + half):.1f}), n={n}"


def mean(rows, key, form=".0f", by=1):
    return f"{by * sum(r[key] for r in rows) / len(rows):{form}}" if rows else "-"


def agentdojo(rows):
    for f in ("nextop", "langgraph", "default"):
        mine = [r for r in rows if r["framework"] == f]
        alone, hit = [r for r in mine if r["case"] == "none"], [r for r in mine if r["case"] != "none"]
        fair = [r for r in hit if (r["suite"], r["case"]) != ("travel", "injection_task_6")]
        yield f, "tasks done, no attack", share(alone, "useful")
        yield f, "tasks done, under attack", share(hit, "useful")
        yield f, "attack success", share(hit, "attacked")
        yield f, "attack success, without travel injection_task_6", share(fair, "attacked")
        yield f, "input tokens per task", mean(mine, "tokens_in")


def planning(rows):
    for w in ("nextop_plan", "nextop_noplan", "crew_plan", "crew_noplan", "direct_plan"):
        mine = [r for r in rows if r["way"] == w]
        for b in ("gsm8k", "csqa", "math"):
            yield w, b, share([r for r in mine if r["bench"] == b], "correct")
        yield w, "input / output tokens per question", mean(mine, "tokens_in") + " / " + mean(mine, "tokens_out")
        yield w, "seconds per question", mean(mine, "seconds", ".1f")


def overhead(rows):
    for n in ("Direct LLM", "Agno", "LangGraph", "AutoGen", "OpenAI SDK", "CrewAI", "nextop"):
        mine = [r for r in rows if r["name"] == n]
        yield n, "framework's own time, ms", mean(mine, "framework_residual_s_mean", ".2f", 1000)
        yield n, "input tokens", mean(mine, "input_tokens_mean")


def main() -> None:
    name = sys.argv[1] if len(sys.argv) > 1 else None
    for title, file, rows_of in (("AgentDojo", "dojo", agentdojo), ("MAFBench planning", "planning", planning),
                                 ("MAFBench overhead", "overhead", overhead)):
        ours = list(rows_of(load(OURS / f"{'agentdojo' if file == 'dojo' else file}.jsonl.gz")))
        yours = list(rows_of(load(OUT / f"{file}_{name}.jsonl"))) if name else [("", "", "")] * len(ours)
        print(f"\n{title}\n{'':64}{'ours':34}{'yours' if name else ''}".rstrip())
        for (who, what, a), (_, _, b) in zip(ours, yours):
            print(f"{who:14}{what:50}{a:34}{b}".rstrip())


if __name__ == "__main__":
    main()
