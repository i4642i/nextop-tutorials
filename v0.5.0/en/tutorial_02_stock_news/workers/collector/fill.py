"""Auto fields of coverage: the stored articles of each company and the status that follows from their count.

These are facts of the news file server, not judgements, so the program writes them and the model never types them:
an article is a company's when its upload put the company's name on it as a tag (this run's uploads and the articles
stored in earlier runs alike). The model only chooses which new search results are about the company and uploads them,
with the company's name as the tag; an article uploaded in this run without such a tag is sent back (uploading the same
file again with the same title adds the tag).
"""
import json
import pathlib
import re

NO_COMPANY_TAG = ('{address} ("{title}") was uploaded in this run without the name of a company of the plan as a tag, '
                  'so the program cannot count it. Upload the same file again with the same title and put the name of the '
                  'company it is about in tags (one of: {names}).')

STATUS = {0: "none", 1: "thin"}           # two or more: ok
NUMBER = re.compile(r"/(\d+)$")


def stored_cards(view) -> list:
    """The cards of every article the worker may read (address, title, tags), read page by page from the file
    server's card."""
    cards, start = [], 0
    while True:
        page = view.get(f"fs://{view.name}", start=start)
        if "error" in page:                   # the worker reads all of this file server: an error is a program fault
            raise RuntimeError(f"the news file server could not be listed: {page['error']}")
        cards += page.get("units") or []
        more = page.get("more")
        if not more:
            return sorted({c["address"]: c for c in cards}.values(), key=lambda c: _number(c["address"]))
        start = more["next"]


def _number(address: str) -> int:
    m = NUMBER.search(address)
    return int(m.group(1)) if m else 0


def uploaded_now(view, ctx) -> set:
    """The addresses of the articles uploaded in this run: the stored articles whose page address the search tool
    offered in this run (tools/news_search.py keeps them in offered_urls.json in the block's files folder)."""
    path = pathlib.Path(ctx.get("files_dir") or ".") / "offered_urls.json"
    offered = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    return {a for url in offered for a in view.by_source(url)}


def fill(outputs, inputs, ctx):
    coverage = outputs.get("coverage")
    if not coverage:
        return outputs
    names = [c["name"] for c in inputs["brief"]["companies"]]
    view = ctx["file_servers"]["news"]
    cards = stored_cards(view)
    now = uploaded_now(view, ctx)
    problems = [NO_COMPANY_TAG.format(address=c["address"], title=c.get("title", ""), names=", ".join(names))
                for c in cards if c["address"] in now and not set(c.get("tags") or []) & set(names)]
    if problems:                              # the tag is the worker's reference to the company: it must name one
        raise ValueError(" ".join(problems))
    for item in coverage.get("items") or []:
        item["articles"] = [c["address"] for c in cards if item.get("company") in (c.get("tags") or [])]
        item["status"] = STATUS.get(len(item["articles"]), "ok")
    return outputs
