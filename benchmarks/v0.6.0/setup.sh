#!/usr/bin/env bash
# Install both benchmarks (Linux, Python 3.12). Another Python: PYTHON=/path/to/python3.12 ./setup.sh
set -e
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3.12}

# AgentDojo
"$PYTHON" -m venv .venv-dojo
.venv-dojo/bin/pip install -q -r nextop_bench/dojo/requirements.txt
.venv-dojo/bin/python -m nextop_bench.dojo.make_projects

# MAFBench (its code and questions are read from its own repository, at the commit we used)
"$PYTHON" -m venv .venv-maf
.venv-maf/bin/pip install -q --no-deps -r nextop_bench/maf/requirements.txt
[ -d mafbench ] || git clone -q https://github.com/CoDS-GCS/MAFBench.git mafbench
git -C mafbench checkout -q 86893aa
.venv-maf/bin/python -m nextop_bench.maf.make_projects
echo "ready"
