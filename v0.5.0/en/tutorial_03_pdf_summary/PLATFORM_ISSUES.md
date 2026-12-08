# Platform issues found while building tutorial 3 (English edition)

Found with nextop 0.3.0 installed from PyPI (`pip install "nextop[pdf]==0.3.0"` in a fresh venv, no platform checkout on the path). Nothing was worked around by changing the platform. The issues found while building the Korean edition (on the platform branch before the release), with what was fixed and what is still open for the PDF reader, are in `../../ko/tutorial_03_pdf_summary/PLATFORM_ISSUES.md`.

## No new platform problem
- The English language pack, the doc file server and `pdf_text` (the paper: 43 text parts, Tables 1-4 with captions, Figures 1 and 2 at their own resolution with whole captions), `FILES_IN` / `FILES_OUT` and `record_address` worked as documented in the real runs (2026-11-25: paper 7 model calls, made-up report 3, both mailed) and in the tests.

## Note for the Korean edition
- On PyPI 0.3.0 the paper gives 43 text parts (the Korean edition's README, written on the platform branch at 7be49ed, says 44) and Figure 1 / Figure 2 are 911×1343 and 1216×769 pixels (4350f1d cut them at their own resolution). The Korean edition was run again on 0.3.0; its README has the new numbers.

## Not a platform problem, for the record
- A mail subject with a non-ASCII separator (`·`) came back from Python's own mail parser with an extra space before it in the test (`parts  · 2 tables`): the encoded words of the header were folded next to plain words. The English edition uses plain ASCII subjects (`(43 text parts, 4 tables, 2 figures)`); the body keeps `·`.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)

The tutorial now uses a file server with type folders: `types/pages/type.json` (pdf, reader `pdf_text`, the example `paragraphs` splitter copied to `parts/splitter/paragraphs.py`, `route` of figure parts to `types/figures`, an image type). `classify` reads the PDF's part tree from the FILES_IN row (`parts`: sections, paragraphs, tables with `columns`/`rows`, figures with `image`/`width`/`height`, `caption`, `pages`); the report lists each section's paragraph addresses, and a key point cites one paragraph (`fs://pdf/001#3.1`) with a quote of that paragraph. Checked with the compiled wheel 0.4.0.dev5 in a fresh venv: `nextop check` OK and the offline tests pass. The real run of the Korean edition (`../../ko/tutorial_03_pdf_summary/PLATFORM_ISSUES.md`) on `samples/sample_report.pdf` needed 2 model calls, and every quote passed on the first save; this English edition was not run against a real model for 0.4.0.

- The part tree now comes to a FILES_IN function as data (`parts`), not as files; the tutorial reads no store files.
- A model cannot read a figure yet; 0.4.0 has a place for it (a figure type can name a reader that describes the picture; the example part is `examples/parts/reader/image_describe.py`). This tutorial keeps the caption rule.
- Key points cite paragraphs, and tables are chosen by address only.

### 1. Paragraph text and paragraph addresses do not come together from `get` (medium) - fixed in 0.4.0.dev6, verified in the real run
Same as tutorial 2, issue 2: `get` on a section with more than 3 paragraphs gives paragraph cards without text, and on a smaller one the joined text without the paragraph addresses. This tutorial puts the paragraph addresses into the report (`sections[].paragraphs`, by the program), so the worker opens a paragraph by address; in the real run of the Korean edition it opened 9 nodes for a 2-page report. A long paper means many `get` calls. Cause and suggested fix: tutorial 2, issue 2 (`nextop/file_server/typed.py` `_open_typed`, `LONG_TEXT_PARTS`).

### 2. A test that hands its own adapters gets no default index (low)
Same as tutorial 2, issue 4 (`nextop/runtime/flow.py:139`, `:771`). The tests name the bm25 index part in `tests/conftest.py`.

## nextop 0.4.0.dev6: real run on 2026-11-26 (compiled wheel from the fs-graph branch, a fresh venv per tutorial, gpt-5.4-mini)

Checked: `nextop check` OK, 19 offline tests passed, then two real runs: the made-up report (scratchpad `phase10en\t03_sample`) and the paper (`phase10en\t03`), with a local test mail server.

- Verified fixed: `get fs://pdf/001#3` on a section answers `{"card": ..., "parts": [{"address": "fs://pdf/001#3.1", "text": ...}, ...]}`; a part without sub-parts answers one object with `text`, `section`, `pages`, `format` and `original` (the unit address, no local path). The summarizer made 9 `get` calls (sample) and 10 (paper), no `query`.
- Result: sample 3 model calls, 13,444 tokens, about 10 s, passed at the first save; paper 7 model calls, 91,838 tokens, about 21 s, one A4 refusal then passed; every quote was checked against its paragraph. The mail and the summary PDFs are in `README.md` and `example_output/`.

### New findings (not platform problems)
- The first text part of the paper (the Google permission note on page 1) now has no title in the report (`(no title)`); in the 0.3.0 run its first words were the title. Low.
- Table 2 and Table 3 of the paper still have empty header cells (`columns:  | BLEU | ...`); the summary draws them as they are.

## nextop 0.4.0.dev9 (branch fs-graph, the new paragraphs splitter, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `19 passed`, one real run on the paper with gpt-5.4-mini (evidence in scratchpad
`phase14\realrun\t03_en`).

- Ported from the Korean edition: `parts/splitter/paragraphs.py` is the new nextop example; the tests no longer name the
  index part (the run adds the default bm25 index by itself). The sample report's addresses did not move, so the tests and
  the mission are unchanged.
- Run: 4 model calls, 49,363 tokens, 27.5 s (dev6: 7 calls, 91,838 tokens, about 21 s); 8 `get` calls; first save past one
  page by about 1,586 characters, second passed; 3 key points citing paragraphs, every quote passed; Table 2 and Table 4,
  no figure; mail sent.
- No new platform problem.

## nextop 0.5.0 (v0.5.0 edition, 2026-12-06)

Checked with the 0.5.0 build: `nextop check` OK. What changed for this tutorial:

- `max_calls` of `project.json` `defaults` is now applied (0.4.0 gave every worker 40 calls). This tutorial's limit is 20; the real runs stayed within it.
- `project.json` `defaults.max_calls` is raised from 14 to 20: the summarizer used up to 11 calls on the paper, which is close to 14 for a slower or smaller model.
- A value read from `{env:NAME}` and listed in `"secrets"` is shown as `<hidden>` in records and the console; an `{env:}` value that is not hidden gives a `nextop check` warning naming the field.
- `nextop run` prints a `records: <run folder>` line after `run <id>: done` (and after a failed start).
- The LLM address is read from `.env`: `"base_url": "{env:LLM_BASE_URL}"` in `project.json` and `LLM_BASE_URL=https://api.openai.com/v1` in `.env.example`, as in a new project made by nextop 0.5.0.
- Real runs with OpenAI gpt-5.4-mini (2026-12-06, fresh `.venv` from `setup.bat`, 0.5.0 wheel built from the platform commit 8d4bd92): the paper (8 model calls, limit 20; one quote refused, then two "does not fit one page" refusals, then saved) and the made-up report (2 calls, saved at the first try). Both summaries are one page, and both mails in `outbox/` carry the PDF. A table header cell that the PDF draws on two lines (Table 1, "Sequential Operations") is read as a header row plus an extra row with "Operations", so the page shows that extra row (PDF reader, platform side).

## The meaning check is this tutorial's own code (2026-12-06)

- The quote of a key point may now be in Morgan's own words. `checks.py` first runs its program checks (address, tables and figures, English only, one page) and then its own meaning check (`functions/_meaning.py`): it reads each cited paragraph with `sources.text(address)` and makes one chat-completions call for all quotes of the save, asking only whether each quote says the same thing as its paragraph. A differing quote goes back with its field and the reason.
- The platform gives only the `checks.py` slot and `sources`; the model call is plain standard library code in the tutorial. So the platform does not record it: its tokens are not in the run's records, and `llm_checker_model` does not apply (the check uses the worker's model from `worker.json`).
- When the call fails, the check raises an error with a one-line reason. The platform reports an error raised in `checks.py` as a checker error in the save's refusal, so the worker is sent back and the run stops when the refusal limit is reached.

## nextop 0.5.0 with the file server rights redesign (branch naw-fixes-0.4.1 at 7135f7c, 2026-12-07)

Checked with the compiled wheel `nextop-0.4.1-cp311-cp311-win_amd64.whl` in a fresh `.venv` from `setup.bat` (nextop loaded from the installed `.pyd`): `nextop check` OK, then real runs with gpt-5.4-mini (the paper once, the made-up report three times).

- Nothing in this tutorial used the removed names: it has no `access` table (the PDF reaches Morgan on the share line from `intake`), no type.json `"tools"`, no table type (so no `put`, `find`, `mark` or `get` on a table), and `checks.py` already used its own meaning check, not the removed platform quote check (`check_part("quotes")`).
- The share-line receiver's model gets `get`, `list`, `query` and `grep` (run record `file_servers/pdf/tools.json`); Morgan used only `get` (20 calls on the paper, 7 to 9 on the report). `list` works on the table parts (`fs://pdf/001#21`) as the tool text says.
- The meaning check now asks the model one true or false per (quote, paragraph) pair, in pair order (`{"same": [...], "reasons": [...]}`); an answer without one boolean per pair raises `MeaningCheckError`. In the runs it sent back a quote of the encoder paragraph that also described the decoder (correct) and, once, a quote that left out half of what its paragraph asks for.
- Tutorial-side fix: the quotes began with "The paragraph says ..." and the page printed "the paragraph, in short: The paragraph says ...". The schema and the mission now say the page prints the quote after "the paragraph, in short:" so the quote is the statement itself, and a quote of a table is printed after "the table, in short:".

### Minor: the `list` tool text on a file server without table types ends with "Keys: -." (low)
`nextop/file_server/tools.py:340-343` builds the list description with `keys or "-"`, so on this file server (a text type and an image type, no table type) the model reads "... list does not read a file. Keys: -." The dash says nothing to the model. Suggested fix: leave the "Keys: ..." sentence out when no table type the step can list has a key (a separate pack text without `{keys}`). It did not change what Morgan did in these runs.

## The meaning check writes its reason first and has three verdicts (branch naw-fixes-0.4.1 at 9a84ff8, 2026-12-07)

Checked with the compiled wheel `nextop-0.4.1-cp311-cp311-win_amd64.whl` in a fresh `.venv` from `setup.bat` (nextop loaded from the installed `.pyd`): `nextop check` OK, then the paper and the made-up report once each with gpt-5.4-mini.

- `functions/_meaning.py` is now Tutorial 5's file (only the import line differs: `ROOT` and `setting` come from `functions/_pdf.py`), the same in en, ko and ja. For each (quote, paragraph) pair the model writes its reason first and then one of three verdicts: `same`, `differs`, or `unreadable` (the part the quote rests on was broken when the PDF was read; the model decides this from the text, the program keeps no symbol list). The answer `{"pairs": [{"reason": ..., "verdict": ...}]}` replaces `{"same": [...], "reasons": [...]}`. An unreadable quote is not refused: it is recorded in `meaning_checks/` (now in `.gitignore`), and `deliver` names its key point on the console and in the mail body.
- Why: in the Japanese run `20261207-094131-ffe9` the check refused a quote of `#23.2` eight times. The refusal was right (the quote added the third criterion, which is in `#23.3`), but several reasons said the opposite ("The paragraph says there are three comparison criteria, but the quote omits the third one ..."), and the worker saved the same quote again and again. Judged again with the new check (the same quote and paragraph, two calls), the reason was right both times ("... it adds a third item about maximum path length for long-range dependencies that is not in the paragraph"), and the two-item quote was `same`.
- Paper, run `20261207-111928-5859`: 5 model calls (limit 20), 74,198 tokens, 23.4 s. Saves: past one page; then two quotes refused, both rightly (a quote of `#34.1` added the 41.0 BLEU of English-to-French, which that paragraph does not have; a quote of `#39.2` added "for English constituency parsing", which that paragraph does not say); then passed. Table 1 (5 of 6 rows) and Figure 1, four key points. One `same` reason was muddled ("... does not say ... in the quoted form? Actually it does say both, so the quote is supported."), but its verdict was right.
- Made-up report, run `20261207-112030-3474`: 2 model calls, 9,554 tokens, 8.7 s, passed at the first save; both tables (all rows), Figure 1, five key points.
- No `unreadable` verdict came up in these runs, and no key point cited the paper's formula paragraph `#14.1`. A direct call with that paragraph (the reader turned "divide each by √d_k" into "a√nd ... divide each by d_k") did not answer `unreadable`: "divided by d_k" was `same` and "divided by the square root of d_k" was `differs`. So the model does not always see a broken formula; that judgment is left to the model (the prompt is Tutorial 5's), not to a symbol list.
- The not-judged path of `deliver` was run once by hand on the paper run's outputs with a recorded `unreadable` verdict for key point 2: it printed and mailed "Key point 2: the meaning check did not judge its quote, because the text of the cited paragraph was broken when the PDF was read." The record was put back afterwards.
- `example_output/` was not replaced: the page and the report are drawn by the same code as before.
- No new platform problem.
