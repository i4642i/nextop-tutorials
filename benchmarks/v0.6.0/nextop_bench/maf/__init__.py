"""nextop in MAFBench (arXiv 2602.03128). The tasks, the grading and the other frameworks' agents are MAFBench's files,
unchanged; setup.sh clones them into mafbench/ (github.com/CoDS-GCS/MAFBench, commit 86893aa)."""
import pathlib

SRC = pathlib.Path(__file__).resolve().parent.parent.parent / "mafbench"
