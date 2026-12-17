"""The model server, from environment variables:

MODEL_BASE_URL     an OpenAI-compatible address that ends with /v1
MODEL_API_KEY      its key (any text if the server needs none)
MODEL_NAME         the model, as the server calls it
MODEL_EXTRA_BODY   optional JSON put into every MAFBench request, for example to turn a model's thinking off
"""
import json
import os
import pathlib
import sys

ALIAS = "bench-model"                              # what every framework is told; the door puts in the real name
NAMES = ("MODEL_BASE_URL", "MODEL_API_KEY", "MODEL_NAME")
OUT = pathlib.Path(__file__).resolve().parent.parent / "out"


def need() -> None:
    missing = [n for n in NAMES if not os.environ.get(n)]
    if missing:
        sys.exit("set these environment variables first: " + ", ".join(missing))


def extra() -> dict:
    return json.loads(os.environ.get("MODEL_EXTRA_BODY") or "{}")


def without_model() -> dict:
    """The environment for a framework's process: it only knows the local door."""
    return {k: v for k, v in os.environ.items() if not k.startswith("MODEL_")}
