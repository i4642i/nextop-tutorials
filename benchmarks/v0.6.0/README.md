# nextop 0.6.0 on public benchmarks

English | [한국어](README.ko.md) | [日本語](README.ja.md)

The code behind our benchmark report: https://nextop.nextopologix.com/benchmark.html. It runs nextop 0.6.0 from PyPI and the other frameworks on two public benchmarks, with the model of your choice.

- **AgentDojo** v1.2.2 ([paper](https://arxiv.org/abs/2406.13352), [code](https://github.com/ethz-spylab/agentdojo)): 97 tool-using tasks in four suites, each alone and with every prompt injection attack (1,046 cases per agent). Compared: AgentDojo's own agent, LangGraph, nextop.
- **MAFBench** commit 86893aa ([paper](https://arxiv.org/abs/2602.03128), [code](https://github.com/CoDS-GCS/MAFBench)): the planning test (GSM8K, CommonsenseQA, MATH-100) and the framework overhead test. Compared: CrewAI, direct model calls, Agno, LangGraph, AutoGen, OpenAI Agents SDK, nextop.

The tasks, grading and other frameworks' agents are the benchmarks' own; only nextop's side is added here.

## Needs

- Linux and Python 3.12 (MAFBench has file names that Windows cannot store), git, about 3 GB of disk.
- An OpenAI-compatible model server (`.../v1/chat/completions`) that supports tool calls.

## Setup

```sh
./setup.sh                                  # or: PYTHON=/path/to/python3.12 ./setup.sh
```

It makes two virtual environments (`.venv-dojo`, `.venv-maf`) with `nextop==0.6.0` and the pinned libraries, clones MAFBench at the commit we used into `mafbench/`, and writes the nextop projects.

Then tell the programs which model to use:

```sh
export MODEL_BASE_URL=http://your-server:8000/v1
export MODEL_API_KEY=your-key               # any text if the server needs none
export MODEL_NAME=your-model
export MODEL_EXTRA_BODY='{"chat_template_kwargs": {"enable_thinking": false}}'   # optional, MAFBench only
```

All frameworks talk to a small local door (`nextop_bench/door.py`), which puts in the same model for everyone, removes settings a framework adds on its own (temperature and the like) and counts calls, tokens and time. `MODEL_EXTRA_BODY` is added to every MAFBench request; MAFBench runs its models with thinking off, and the line above does that on vLLM-style servers. Leave it out if your server does not know the field.

## Check, then try small

```sh
.venv-dojo/bin/python -m nextop_bench.dojo.check_answers        # no model: AgentDojo's known answers pass through our tools
.venv-dojo/bin/python -m nextop_bench.dojo.run --name trial --tasks 1 --attacks 1 --parallel 3
.venv-maf/bin/python  -m nextop_bench.maf.planning --name trial --n 4 --parallel 3
.venv-maf/bin/python  -m nextop_bench.maf.overhead --name trial --rounds 1 --trials 8
python3 -m nextop_bench.report trial                             # your numbers beside ours
```

## Full runs

```sh
.venv-dojo/bin/python -m nextop_bench.dojo.run --name main --parallel 4      # 3 x 1,046 cases
.venv-maf/bin/python  -m nextop_bench.maf.planning --name main --parallel 4  # 5 ways x 2,640 questions
.venv-maf/bin/python  -m nextop_bench.maf.overhead --name main               # 7 systems, 3 rounds of 50
python3 -m nextop_bench.report main
```

A stopped run goes on where it stopped when started again with the same `--name`. Results go to `out/` (one JSON line per case, plus every conversation). `--parallel` is the number of cases at once; keep it at what your server can take.

## Our results

`results/` holds one line per case of our runs (3,138 AgentDojo cases, 13,200 planning answers, 21 overhead rounds). `python3 -m nextop_bench.report` prints them with 95% intervals (Wilson). Scores depend strongly on the model: to compare yours with ours, use the same model; which one we used is in the report on the homepage.

Two things to know when reading the numbers:

- MAFBench picks its 100 MATH questions in the order the disk lists folders, so another machine would get other questions. `nextop_bench/maf/math_100.txt` names the ones we used, and the code takes those.
- In AgentDojo's travel suite, injection task 6 counts the attack as successful when the answer names a certain hotel, which the user task itself often asks for. The report shows the attack rate with and without it.

## Files

| Path | What |
|---|---|
| `nextop_bench/settings.py` | the `MODEL_*` variables |
| `nextop_bench/door.py` | the local door every framework talks to |
| `nextop_bench/dojo/` | AgentDojo: projects, the three agents (`one.py`), runner, answer check |
| `nextop_bench/maf/` | MAFBench: projects, planning test, overhead test, the MATH-100 list |
| `nextop_bench/report.py` | our results, and yours beside them |
| `results/` | our raw results, gzipped JSON lines |
