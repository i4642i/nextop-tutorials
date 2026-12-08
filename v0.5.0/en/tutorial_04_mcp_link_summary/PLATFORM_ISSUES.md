# Platform issues found while building tutorial 4 (English edition)

Found with nextop 0.3.0 installed from PyPI (`pip install "nextop[mcp]==0.3.0"` in a fresh venv, no platform checkout on the path). Nothing was worked around by changing the platform. The issues found while building the Korean edition (on the platform branch before the release) are in `../../ko/tutorial_04_mcp_link_summary/PLATFORM_ISSUES.md`.

## No new platform problem
- All three official reference servers (fetch 2026.11.4, time 2026.11.4, filesystem 2.2.0) started on Windows 10 through `mcp_servers` (stdio, `uvx` and `npx`) with the PyPI build; the flow check said `OK: mcp link summary (workers 2, tools 20, flows 1, file servers 0)`, and the real run (2026-11-25, 5 model calls, about 16 s, mail sent) and the 14 tests passed.
- The English language pack, project `notes` on an MCP tool and the program checks on the saved file worked as documented.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)
- This tutorial has no file server, so the file server rework changed nothing here; only `setup.bat` changed (it can install a local nextop wheel). Checked with the compiled wheel 0.4.0.dev5 in a fresh venv: `nextop check` OK and the offline tests pass. The real run of the Korean edition (`../../ko/tutorial_04_mcp_link_summary/PLATFORM_ISSUES.md`) started the three MCP servers and finished with no new platform problem; this English edition was not run against a real model for 0.4.0.

## nextop 0.4.0.dev6: real run on 2026-11-26 (compiled wheel from the fs-graph branch, a fresh venv per tutorial, gpt-5.4-mini)

Checked: `nextop check` OK (three MCP servers started), 14 offline tests passed, then two real runs with a local test mail server.

- The three servers (`fetch`, `time`, `filesystem`) started and answered. No new platform problem.
- Tutorial change: the reader mission now says to fetch each page once with `max_length` 5000 (at most the first 5,000 characters) and never to page on with `start_index`. In the first run the model paged on for Wikipedia although the mission said not to (6 model calls, 14,987 tokens); after the mission said "even when the result ends with a note that the content was cut", the second run fetched each page once: 5 model calls, 10,356 tokens, about 12 s, passed at the first save, mail made.

## nextop 0.4.0.dev9 (branch fs-graph, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `14 passed`, one real run with gpt-5.4-mini (evidence in scratchpad
`phase14\realrun\t04_en`): reader 2 calls (`fetch__fetch` twice, first 5,000 characters, no `start_index`), writer 3
calls, 10,264 tokens, 18.0 s; report and mail made. No tutorial file changed (the Korean edition has no change after
0.4.0.dev6 either). No new platform problem.

## nextop 0.5.0 (v0.5.0 edition, 2026-12-06)

Checked with the 0.5.0 build: `nextop check` OK. What changed for this tutorial:

- `max_calls` of `project.json` `defaults` is now applied (0.4.0 gave every worker 40 calls). This tutorial's limit is 14; the real runs stayed within it.
- A value read from `{env:NAME}` and listed in `"secrets"` is shown as `<hidden>` in records and the console; an `{env:}` value that is not hidden gives a `nextop check` warning naming the field.
- `nextop run` prints a `records: <run folder>` line after `run <id>: done` (and after a failed start).
- The LLM address is read from `.env`: `"base_url": "{env:LLM_BASE_URL}"` in `project.json` and `LLM_BASE_URL=https://api.openai.com/v1` in `.env.example`, as in a new project made by nextop 0.5.0.
- Real run with OpenAI gpt-5.4-mini (2026-12-06, fresh `.venv` from `setup.bat`, 0.5.0 wheel built from the platform commit 8d4bd92): the three MCP servers started (`uvx` and `npx` downloaded them on the first run), 6 model calls (Avery 3, Blake 3, limit 14), 15,319 tokens, 14.6 s; the mail in `outbox/` has the report attached. No platform problem.

## nextop 0.5.0 with the file server rights redesign (2026-12-07)

Checked with the compiled 0.5.0 wheel built from the platform commit 7135f7c (file server rights per principal, the
`model` tool list, `type.json` without `tools`, no `find`/`mark`, no built-in quote check). This tutorial has no file
server, no `type.json` and no quote check, so no tutorial file needed a change.

- Fresh copy, `setup.bat <wheel>`: nextop 0.5.0 loaded from the compiled `.pyd` files; `nextop check`:
  `OK: mcp link summary (workers 2, tools 20, flows 1, file servers 0)`.
- Real run with OpenAI gpt-5.4-mini: the three MCP servers started; Avery fetched each page once (`max_length` 5000,
  no `start_index`) and saved at the first try; Blake got the date (2026-12-07, Monday, Asia/Seoul), wrote the bare
  file name and saved at the first try. 5 model calls (Avery 2, Blake 3, limit 14), 10,141 tokens, 15.8 s; the
  report has both addresses word for word and today's date, and the mail in `outbox/` has it attached.
- The model saw only the tools its step holds (`fetch__fetch` + `save_output`; `time__get_current_time`,
  `filesystem__write_file` + `save_output`), and no file server tool text. No platform problem.

## Language check aligned with the Korean and Japanese editions (2026-12-07)

- Tutorial fix: `cjk_errors` blocked only a list of Chinese, Japanese and Korean letters, so a word in another script
  (Devanagari, Cyrillic, ...) passed; the Japanese edition's run of the same day had a Hindi word (`स्रोत`) slip
  into a key point. Like the Korean and Japanese editions, the check now accepts only the writing systems English
  text uses (Latin, Greek for symbols) and sends every other letter back: `english_errors` and `script_of` in
  `functions/_links.py` (the writing system is read from the letter's Unicode name), the `RULES` of both
  `checks.py` and the language line of both missions. `script_of` is now the same code in all three editions.
- Checked with the compiled 0.5.0 wheel (branch naw-fixes-0.4.1, 9a84ff8) in a fresh copy: `.pyd` loaded,
  `nextop check` OK. The reader check run on the real notes with ` (स्रोत, Привет)` added sends it back
  (`letters that are not English (Пвеиртतरस)`).
- Real run with OpenAI gpt-5.4-mini: 5 model calls (Avery 2, Blake 3, limit 14), 10,262 tokens, 11.4 s; Avery
  fetched each page once (`max_length` 5000, no `start_index`), both workers saved at the first try, only English
  letters, both addresses word for word, date 2026-12-07 (Mon), mail in `outbox/` with the report attached. The
  README run is now this run. No new platform problem.
