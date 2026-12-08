"""The meaning check of the quotes: this tutorial's own code. The platform gives only the checks.py slot.

A quote may be written in the worker's own words, so the program cannot compare it letter by letter. Instead one
chat-completions call per save asks the model about every (quote, paragraph) pair, in pair order. For each pair the model
first writes its reason and then its verdict:
- "same": the quote says what the paragraph says;
- "differs": it does not (the reason goes back to the worker, who writes the quote again);
- "unreadable": the part of the paragraph the quote rests on was broken when the PDF was read (a formula or symbols
  lost or turned into stray characters), so the text cannot show whether the quote is right. The model decides this
  from the text; the program keeps no list of symbols. Such a quote is not refused: it is recorded as not judged.
Plain standard library, with the settings the workers use: LLM_BASE_URL and LLM_API_KEY from the environment or .env,
and the worker's own model from its worker.json. Temperature 0.

Every verdict is recorded in meaning_checks/ (one small file per cited address and quote; the newest verdict wins), so
the program that uses the quotes later can say which ones were not judged (not_judged).

When the call fails (no key, an HTTP error, an answer that is not the JSON asked for) it raises MeaningCheckError:
the check never passes a quote it could not judge.
"""
import hashlib
import json
import os
import urllib.error
import urllib.request

from functions._common import ROOT, setting

VERDICTS = ("same", "differs", "unreadable")
RECORDS = ROOT / "meaning_checks"

PROMPT = (
    "You compare quotes with the paragraphs they cite. The paragraphs are text a program read out of a PDF, and the "
    "reader often breaks formulas: a sign lands away from its place, roots and fractions fall apart, sub- and "
    "superscripts move.\n"
    "For each numbered pair, first write your reason, then the verdict that follows from it.\n"
    '- "same": the quote means the same as its paragraph. Judge the meaning, not the wording: a quote in other words, '
    "shorter, in another language, or giving only one point of the paragraph is the same when the paragraph says it.\n"
    '- "differs": the quote adds, changes or reverses a claim, a number or a condition, or says something the paragraph '
    "does not say.\n"
    '- "unreadable": the formula or value the quote rests on looks broken in the paragraph\'s text, so the text cannot '
    'show what the paragraph says there. Do not decide "same" or "differs" from a broken reading. When the readable '
    'text is enough to judge the quote, answer "same" or "differs".\n'
    'Answer with JSON only: {"pairs": [{"reason": "<one or two short English sentences>", "verdict": "same" or '
    '"differs" or "unreadable"}, ...]}. One entry per pair, in pair order; in each entry write the reason before the '
    "verdict."
)


class MeaningCheckError(RuntimeError):
    """The meaning check got no usable answer, so it cannot say whether the quotes are right."""


def worker_model(worker: str) -> str:
    """The model in workers/<worker>/worker.json: the check uses the same model as the worker."""
    path = ROOT / "workers" / worker / "worker.json"
    return json.loads(path.read_text(encoding="utf-8"))["model"]


def ask(pairs: list[tuple[str, str]], model: str) -> list[tuple[str, str]]:
    """pairs: [(quote, paragraph text)]. One model call; returns [(verdict, reason)] in pair order."""
    key = setting("LLM_API_KEY")
    if not key:
        raise MeaningCheckError("the meaning check needs LLM_API_KEY in .env")
    text = "\n\n".join(f"Pair {n}\nQuote: {q}\nParagraph: {p}" for n, (q, p) in enumerate(pairs, 1))
    body = {"model": model, "temperature": 0, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": text}]}
    request = urllib.request.Request(
        setting("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/") + "/chat/completions",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=180) as reply:
            answer = json.loads(reply.read().decode("utf-8"))["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        try:                                            # the API's error code only (for example insufficient_quota)
            code = json.loads(e.read().decode("utf-8", "replace"))["error"].get("code") or ""
        except (ValueError, KeyError, TypeError, AttributeError, OSError):
            code = ""
        raise MeaningCheckError(f"the meaning check's model call failed: HTTP {e.code} {code}".rstrip()) from None
    except (urllib.error.URLError, OSError) as e:
        raise MeaningCheckError(f"the meaning check's model call failed: {type(e).__name__}") from None
    except (ValueError, KeyError, IndexError, TypeError):
        raise MeaningCheckError("the meaning check's model call returned a reply of an unexpected shape") from None
    try:
        entries = json.loads(answer)["pairs"]
    except (ValueError, KeyError, TypeError):
        raise MeaningCheckError("the meaning check's answer is not the JSON it asked for") from None
    if (not isinstance(entries, list) or len(entries) != len(pairs)
            or not all(isinstance(x, dict) and x.get("verdict") in VERDICTS for x in entries)):
        raise MeaningCheckError(f"the meaning check's answer does not give one verdict ({', '.join(VERDICTS)}) per "
                                f"pair ({len(pairs)} pairs)")
    return [(x["verdict"], str(x.get("reason") or "").strip()) for x in entries]


def _record_path(address: str, quote: str):
    return RECORDS / (hashlib.sha256(f"{address}\n{quote}".encode("utf-8")).hexdigest()[:32] + ".json")


def record(address: str, quote: str, verdict: str, reason: str):
    """Keep the newest verdict for one (cited address, quote); written whole, so parallel copies never mix a file."""
    path = _record_path(address, quote)
    RECORDS.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"address": address, "quote": quote, "verdict": verdict, "reason": reason},
                              ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def not_judged(address: str, quote: str) -> str | None:
    """The model's reason when the newest verdict for this (address, quote) was "unreadable"; else None."""
    path = _record_path(address, quote)
    try:
        got = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return (got.get("reason") or "unreadable") if got.get("verdict") == "unreadable" else None


def meaning_errors(citations: list[tuple[str, str, str]], sources, worker: str) -> list[str]:
    """citations: [(field of the quote, cited address, quote)]. The cited text is read with sources.text(address), the
    same text the worker may read. One sentence per quote that does not say what its paragraph says. A quote whose
    paragraph was too broken to judge passes and is recorded as not judged."""
    if not citations:
        return []
    texts = [sources.text(address) for _, address, _ in citations]
    unread = [f"{where}: the text at {address} cannot be read; cite a paragraph you opened"
              for (where, address, _), text in zip(citations, texts) if not text]
    if unread:
        return unread
    verdicts = ask([(quote, text) for (_, _, quote), text in zip(citations, texts)], worker_model(worker))
    errors = []
    for (where, address, quote), (verdict, reason) in zip(citations, verdicts):
        record(address, quote, verdict, reason)
        if verdict == "differs":
            errors.append(f"{where} does not say what its paragraph {address} says: {reason or 'the meaning differs.'} "
                          "Write it again so it says what that paragraph says.")
    return errors
