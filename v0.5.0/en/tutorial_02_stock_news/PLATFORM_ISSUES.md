# Platform issues found while building tutorial 2 (US edition)

Found with nextop 0.3.0 installed from PyPI (`pip install nextop==0.3.0` in a fresh venv, no platform checkout on the path). Nothing was worked around by changing the platform. The issues found while building the Korean edition (on the platform branch before the release) are in `../../ko/tutorial_02_stock_news/PLATFORM_ISSUES.md`; the ones marked fixed there are fixed in 0.3.0.

## No new platform problem
- The English language pack, the persistent news file server with tags and expiry, the tool's read-only file server view (`ctx["file_servers"]["news"].sources()`), `for_each` steps, `record_address` and `FILES_IN` worked as documented in the real run (2026-11-25, 20 model calls, mail sent) and in the tests.

## Note (not a platform problem)
- In the real run Quinn (collector) called `news_get` on the article file the search tool had just written (`fs://news/9e37ef30f5.md`) and got `You do not own 'fs://news/9e37ef30f5.md'; only files listed in your input can be read.` twice. Harmless (it went on and uploaded the files), and the message says what is wrong. Quinn has no reason to open files; the mission does not ask it to.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)

The tutorial now uses a file server with one type folder (`types/articles/type.json`: md, the example `paragraphs` splitter copied to `parts/splitter/paragraphs.py`, `first_sentence` map) and the common tools (`upload`, `query`, `get`). A reason cites one article paragraph (`fs://news/003#1.2`); the program copies that paragraph into the mail (the worker no longer types a quote), and `checks.py` checks that the address is one body paragraph the worker may read. Checked with the compiled wheel 0.4.0.dev5 in a fresh venv: `nextop check` OK and the offline tests pass. Issues 1 to 4 below were found in the real run of the Korean edition (`../../ko/tutorial_02_stock_news/PLATFORM_ISSUES.md`, issues 6 to 9: same platform code, not dependent on the language); this edition was not run against a real model for 0.4.0.

### 1. A `for_each` conversation can write the items of the other conversations (high) - fixed in 0.4.0.dev6, verified in the real run
- Happened: in the judge conversation for the last company the analyst saved `outlook.items` for all four companies. The final output held 7 items (three companies twice); the mail took the last copy of each, so the earlier per-company judgments were replaced by thin ones written in the last conversation.
- Cause: `nextop/steps.py` `focus_widen` (about line 562-590): `mine` takes every item of the narrowed save; only the old items whose key is in the focus item's values are dropped, so items of other keys are added again.
- Suggested fix: in a for_each conversation a save may only hold items whose key is one of the focus item's values; refuse the others with a sentence the worker can act on ("this conversation is about SpaceX; save only its item").

### 2. `get` gives paragraph text without addresses, or addresses without text (medium) - fixed in 0.4.0.dev6, verified in the real run
- Happened: with the paragraph splitter an article is one section `#1` with paragraphs `#1.1 ...`. `get fs://news/001` answers one card (`#1`); `get fs://news/001#1` answers the paragraph cards without text (4 paragraphs > 3); a short article (3 leaves or fewer) comes as one text with no paragraph addresses. The worker cannot see a paragraph's text and its address together except through `query` or by opening every paragraph.
- Cause: `nextop/file_server/typed.py` `_open_typed` (about line 213-226): the leaf count (`LONG_TEXT_PARTS` = 3, `nextop/file_server/__init__.py:151`) decides between cards and the joined text; the joined text drops the leaf addresses; a node with a single child answers that child's card.
- Suggested fix: decide by the length of the text (not the number of leaves), and when the text is given, give it as its leaves `[{"address", "text"}]`; a node with one child opens the child.

### 3. A part address that does not exist is answered as "not a file I own" (low) - fixed in 0.4.0.dev6 (not met in the real run; covered by the platform's test)
- Happened: `get fs://news/001#2` (no such part; the unit is readable) answered that the address is not a file the worker owns and that only files listed in its input can be read. The worker cannot tell a wrong part from a missing right.
- Cause: `nextop/file_server/typed.py:206-209`: `node_at` gives None for a missing part of a readable unit too, and the answer is `file_server_no_access`.
- Suggested fix: when the unit is readable, say the part does not exist and name its top parts (nothing leaks).

### 4. A test that hands its own adapters gets no default index, and no `query` tool, silently (low) - fixed in 0.4.0.dev6 (the tests still name the index part; harmless)
- Happened: the tutorial tests call `run_flow(..., adapters={"llm": ...})`; the analyst had no `query` tool, although `nextop run` gives it (the default `bm25` index part is added only when the adapters are built from project.json).
- Cause: `nextop/runtime/flow.py:139` and `:771` use the given adapters as they are; `_index_parts` runs only inside `build_adapters` (`flow.py:105`).
- Suggested fix: add the index parts to given adapters too (a part, not an adapter), or `nextop check` / the run says which file server has no index. The tests now name `{"index": {"bm25": make_index("bm25", ROOT)}}` (`tests/conftest.py`).

### Notes (tutorial changes from the Korean edition's real run, not platform problems)
- The collector copied one long file path wrong (a part of the scratch folder name was dropped) and that article was refused. `news_search` now returns the file name only; `upload` finds a relative name in the block's files folder.
- `query` with a Korean question found no paragraph in an English article (bm25 matches words). The mission now says to ask in the article's language.
- Articles written on Windows have `\r\n` line ends; the paragraph check first missed a whole section (`#1`) because its blank-line rule did not allow `\r`. Fixed in `checks.py` (and a test with `\r\n`).

## nextop 0.4.0.dev6: real run on 2026-11-26 (compiled wheel from the fs-graph branch, a fresh venv per tutorial, gpt-5.4-mini)

Checked: `nextop check` OK, 20 offline tests passed, then one real run with the real Tavily search (the key from the tutorial's `.env`) and a local test mail server (records `runs/20261126-235152-afa0` of the scratchpad copy `phase10en\t02`).

- Verified fixed 1: three times the analyst tried to save all four companies' items in one conversation and the program refused (`This conversation is only about NVIDIA; save only its share. Not taken, each of these has its own conversation: outlook.items`, analyst `tools.jsonl`); the final output has 4 items (3, 2, 3, 3 reasons), none overwritten.
- Verified fixed 2: `get fs://news/005` answers `card` plus `parts`, each paragraph with address and text (`fs://news/005#1.2`). The analyst made 10 `get` and 25 `query` calls.
- Result: 22 model calls (Quinn 3, Dana 19), 92,739 tokens, about 50 s. The mail is in `README.md`.

### New findings (not platform problems)
- The model's habit of saving every company in each conversation costs calls (3 refused saves, then more queries). The mission could say "save only this company's item"; not changed, so this run stays as it was.
- A news page's stored text has no blank lines, so one "paragraph" (`#1.2`) is often the whole article body, with page furniture in front of it for some sites ("2. Best 0% APR Cards. ..."). That is how the tutorial's `paragraphs` splitter and the search text behave, not the platform.
- `grep` with the pattern `NVIDIA|Micron|SpaceX` answered no hits: the tool matches literally unless `regex` is true, and the model did not set it. Not a problem; the parameter description says it.

## nextop 0.4.0.dev9 (branch fs-graph, the new paragraphs splitter, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `20 passed`, one real run with gpt-5.4-mini and Tavily (the key from the Korean
tutorial's `.env`, in the process only; evidence in scratchpad `phase14\realrun\t02_en`).

- Ported from the Korean edition: `parts/splitter/paragraphs.py` is the new nextop example (a block over 800 characters
  is cut at sentence ends into paragraphs of about 400, a fragment under 15 characters that ends no sentence joins its
  neighbour, a long "#" line is text); the tests no longer name the index part (the run adds the default bm25 index by
  itself; this was "4." of the dev6 notes, now used as fixed); the analyst mission says `get` on an article gives all its
  paragraphs with addresses. On this run's 11 articles: 42 paragraphs, longest 710 characters, none over 800, none under
  15.
- The Korean edition's `tavily.com` exclusion is not needed here: `search.include_domains` keeps the search to the US news
  sites of `stocks.json`, and `news_search` drops any other site, so a `tavily.com` profile page never comes in.
- Run: 22 model calls (collector 5, analyst 17), 93,399 tokens, 64.3 s (dev6: 22, 92,739, about 50 s); 3 analyst saves
  refused (another company's items in the conversation); mail sent (README sample replaced with this mail).
- Tutorial notes (not platform): Apple's only article was Yahoo Finance's quote page `finance.yahoo.com/quote/AAPL` (a
  company profile with tables, on an allowed site), so Apple got Flat with one reason saying there is no news, the same
  kind of page the Korean edition excluded as `tavily.com`; two Micron reasons cite one article; some paragraphs still
  carry site furniture at the start ("2. Best 0% APR Cards.").
- No new platform problem.

## nextop 0.5.0 (v0.5.0 edition, 2026-12-06)

Checked with the 0.5.0 build: `nextop check` OK. What changed for this tutorial:

- `max_calls` of `project.json` `defaults` is now applied (0.4.0 gave every worker 40 calls). This tutorial's limit is 14; the real runs stayed within it.
- A value read from `{env:NAME}` and listed in `"secrets"` is shown as `<hidden>` in records and the console; an `{env:}` value that is not hidden gives a `nextop check` warning naming the field.
- `nextop run` prints a `records: <run folder>` line after `run <id>: done` (and after a failed start).
- The LLM address is read from `.env`: `"base_url": "{env:LLM_BASE_URL}"` in `project.json` and `LLM_BASE_URL=https://api.openai.com/v1` in `.env.example`, as in a new project made by nextop 0.5.0.
- Tutorial fix (a bug of the tutorial, not of the platform; it was also in v0.4.0): the analyst check (`workers/analyst/checks.py`, `paragraph_errors`) refused the address of a section that holds one paragraph, because the paragraphs splitter gives such a section no children and its text starts with the heading line, which the check took for a blank-line-separated section. The check now removes the heading line (a `#` line of at most 200 characters, the splitter's own rule) before its blank-line and date/URL tests. A short paywalled article could not be cited before and the analyst ran out of calls.
- The mail's cited paragraph drops the heading line the same way (`functions/mail_outlook.py`).
- Real run with OpenAI gpt-5.4-mini (2026-12-06, fresh `.venv` from `setup.bat`, 0.5.0 wheel built from the platform commit 8d4bd92): 4 Tavily searches, 9 articles, 22 model calls (Quinn 3; Dana at most 6 in one company's conversation, limit 14), 80,278 tokens, 50.5 s, the mail saved to `outbox/` (no SMTP). The program refused 3 saves that held other companies' items and 1 save with a broken extra field (a stray line of Chinese text from the model); every next save passed. No platform problem.

## nextop 0.5.0 again (branch naw-fixes-0.4.1, compiled wheel, 2026-12-07)

Checked with the compiled 0.5.0 wheel of branch naw-fixes-0.4.1 (file server rights redesign) in a fresh `.venv` from `setup.bat`, `nextop check` OK, three real runs with OpenAI gpt-5.4-mini and Tavily, mail saved to `outbox/` (no SMTP).

| Run | Store at start | Model calls | Tokens | Time | Result |
|---|---|---|---|---|---|
| 20261207-080623-583a | empty | 26 (Quinn 5, Dana 21) | 103,746 | 54.5 s | done; Micron cited an "Access Denied" page (fixed below) |
| 20261207-081026-e01a | empty (after the fixes) | 21 (Quinn 3, Dana 18) | 83,917 | 46.6 s | done; good mail; SpaceX cited one paragraph twice (check added below) |
| 20261207-081208-29e3 | the 8 articles of the run before | 26 (Quinn 5, Dana 21) | 141,848 | 53.0 s | done, but Quinn made no search and stored typed copies (open point 3) |

Tools the workers held (`runs/<id>/file_servers/news/tools.json`): before the fix both workers held `upload`, `get`, `list`, `query`, `grep`; Dana held `upload` only because the share line `analyst -> mail_outlook` made her a sender. Now Quinn holds `upload`, `get`, `list`, `query`, `grep` and Dana `get`, `list`, `query`, `grep`. Dana used `get` most (whole articles with paragraph addresses) and a few `query` calls. The program refused the saves that held other companies' items (2 to 3 per run); the next save of that conversation held only its company.

### Tutorial fixes
- `tools/news_search.py`: a page with less than 200 characters of text is left out (`MIN_TEXT`). Run 1: Tavily gave a nasdaq.com "Access Denied" page as Micron's only result; Quinn first left it out, then uploaded it after the platform's "work by calling tools" nudge, and Dana cited it. The smallest real article text seen is about 400 characters; the blocked page had about 120.
- `workers/analyst/checks.py`: a part whose text is only its heading line (`fs://news/007#2` = `# Access Denied`) is not a body paragraph (the mail had printed `Cited paragraph: ""`); and two reasons of a company may not cite the same paragraph (the mission already says so; it happened on 2026-12-06 and in run 2). Both are program facts.
- `file_servers/news/file_server.json`: one share line `collector -> analyst, mail_outlook` instead of `collector -> analyst` and `analyst -> mail_outlook`, so Dana is no sender and holds no `upload`. `functions/mail_outlook.py` comment updated.

### Platform problems
1. A `for_each` conversation lists only its item's tagged files, but reads every file of the worker (medium). Run 1, Micron conversation: `get fs://news` listed all 7 articles, `query fs://news` returned NVIDIA, Apple and SpaceX paragraphs, `get fs://news/001..006` opened the other companies' articles (analyst `tools.jsonl` no 11-12); run 2, SpaceX conversation: the same (no 13-14). The input header says "cards of the files you may read (1)" and the manual says "A for_each conversation sees only the files with a tag ...". Cause: the focus is applied only to the input listing (`nextop/runtime/react.py:805` `now_inputs`, `nextop/file_server/__init__.py:2041` `rows`); `seen()` (`nextop/file_server/__init__.py:260-283`) and the common tools do not know the focus. Fix: pass the step focus to the file server view of the conversation and apply the same tag rule in `seen()` (a tagged file whose tags miss the focus values is not seen), so get, list, query, grep and the share all follow it.
2. `upload` with `file` set to a stored address answers a wrong reason (low). Run 3: `upload {"file": "fs://news/001", ...}` answered `File fs://news/001 does not exist or is not inside this run's folder.`; the file does exist (it is stored), and the model then typed the articles itself as new files. Cause: `nextop/file_server/__init__.py:914-916` (`check_upload`) treats every `file` value as a path; text `file_server_upload_bad_file` in `nextop/prompts/en.json:110`. Fix: when `file` is an fs:// address, say it is already stored at that address (nothing to upload) or, for an address the uploader cannot read, that `file` takes a file this run made, not a file server address.

### Open point (tutorial design) - settled in the finishing pass below
3. A second run with articles already stored (README step 5, "Run it once more"). Run 3: Quinn's input listed the 8 stored articles (Quinn owns them from the run before, and a share line gives its sender read tools), so Quinn opened them with `get` and never called `news_search`; after the refusal of problem 2 it uploaded its own typed copies (`upload` with `name` and `text`, first as `.txt`, then `.md`), which became 8 duplicate articles (`fs://news/009-016`) with the same page addresses. The tool's dedupe by address was never asked. Possible fix: an access table in `file_server.json` that gives Quinn's model only `upload` (`"collector": {"read": "all", "write": true, "model": ["upload"]}`, `"analyst": {"read": "all"}`, `"mail_outlook": {"read": "all"}`), so the tool still reads every stored address but the model cannot open stored articles. Not changed: whether the stored cards still show in Quinn's input with that table, and how the table changes the `for_each` tag narrowing and the mail function's files, needs a real run (the three runs of this check were used).

## Finishing pass (same wheel, branch naw-fixes-0.4.1 at 9a84ff8, 2026-12-07)

Checked like a user: the tutorial copied without `.venv`, runs and the store, `setup.bat <wheel>` (nextop 0.5.0 from the installed `.pyd` files), `nextop check` OK (no warning), four real runs with OpenAI gpt-5.4-mini and Tavily, mail saved to `outbox/` (scratchpad `tut_runs\en_tutorial_02_stock_news_fin`).

| Run | Store at start | Model calls | Tokens | Time | Result |
|---|---|---|---|---|---|
| 20261207-091008-ceec | empty | - | - | - | failed: Quinn wrote SpaceX "thin" but never uploaded its article; Dana's SpaceX conversation could not cite one and ran out of calls (fixed below: coverage check) |
| 20261207-091312-97a9 | empty (coverage check added) | - | - | - | failed: coverage right (4 articles, each listed); Dana's SpaceX conversation used its 14 calls: 3 saves of all four companies and 1 save with 3 reasons for a thin company (fixed below: the outlook description) |
| 20261207-091513-1abc | the 4 articles of the run before | 34 (Quinn 3, Dana 31) | 176,007 | 73.7 s | done: 4 searches, `skipped_known` 3, 8 new articles, no article stored twice, Quinn made no `get` |
| 20261207-091658-d258 | empty | 22 (Quinn 3, Dana 19) | 103,008 | 56.6 s | done: 9 articles; the README sample mail |

Tools the workers held (`runs/<id>/file_servers/news/tools.json`): Quinn `upload`; Dana `get`, `list`, `query`, `grep`.

### Tutorial fixes
- `file_servers/news/file_server.json`: an access table, `"collector": {"read": "all", "write": true, "model": ["upload"]}`, `"analyst": {"read": "all"}`, `"mail_outlook": {"read": "all"}` (open point 3). Quinn's model gets only `upload`, so it cannot open a stored article and retype it; Quinn's tool still reads every stored page address (`sources()`), so the dedupe works (run 3: `skipped_known` 1 for Apple, Micron and SpaceX; the 12 stored sources are all different). Checked against the manual first: with an access table the share line gives no rights (kept for the flow's order), the `for_each` tag listing works the same (it lists the tagged files the read right shows), and the mail function gets every article it may read (`FILES_IN`; every cited article was found in runs 3 and 4). `upload` with `name` and `text` stays open (the platform has no setting to close it); with no read tool Quinn has no article text to copy, and runs 3 and 4 used `file` only.
- `workers/collector`: `coverage.items[].articles`, the addresses of the company's stored articles (from the upload result and the cards in Quinn's input), and `checks.py` checks them with `sources.text`: each is a stored whole article, none twice, and the status fits the count (ok 2+, thin 1, none 0). The status is a count, so the program checks it; before, a status Quinn only claimed (run 1) made Dana's check ask for a reason no article could give. Mission step 4 and the coverage item text say the same. After the runs one line of the check was corrected so that a refused address is not counted toward the status (that path did not occur in the runs; checked by calling the function, `nextop check` OK).
- `workers/analyst/worker.json`: the description of `outlook.items` said "Write one entry for every company.", against the `for_each` conversation that may save only its company; it now says "Write one entry for the company this conversation is about (each company has its own conversation)." Saves of all four companies still come (2 in run 3, 3 in run 4, the next save passes), at most 1 per conversation, where run 2 had 3 in its SpaceX conversation.
- `functions/mail_outlook.py`: the `FILES_IN` comment names the access table. README: sample mail (run 4), tool counts, time and cost, the access table, the second run, and that a `for_each` conversation's tools still reach every article (only its input list is narrowed).

### Checked
- No language mixing: no Chinese, Japanese or Korean letters in the mails of runs 3 and 4; every sentence is English.
- The duplicate-paragraph check did not fire in these runs (no two reasons of a company cited one paragraph); its rule is unchanged. The other program checks fired as meant (run 2: `3 reasons; ... "thin", so write 1 to 2` and `... is the date and URL lines`).
- Quinn's coverage of run 3 left out one stored NVIDIA article (`fs://news/001`) from its list; the status (ok) was right anyway. The check sees only what is listed, not what is missing.

### Notes (not platform problems)
- Stored article files have `

` line ends (`tools/news_search.py` writes them with `write_text` on Windows), so `outlooks/<date>.txt` shows a cited paragraph with line breaks inside as `


`. Cosmetic; not changed in this pass.
- The scan step of run 3 opened every article (12 calls) though its step text says it need not; the result was right.

### Platform problems
- No new platform problem. The known deferred ones were met as before and not worked around: a `for_each` conversation's read tools reach the other companies' articles (Dana's `get fs://news` in run 1).


## Second fix pass (same wheel, branch naw-fixes-0.4.1 at 9a84ff8, 2026-12-07)

Owner decisions for this pass: the program carries the values it knows (no model types or picks a stored address), and the rule "two reasons of one company may not cite the same paragraph" is removed. Checked like a user: the tutorial copied without `.venv`, runs and the store, `setup.bat <wheel>` (nextop 0.5.0 from the installed `.pyd` files), `nextop check` OK, three real runs with OpenAI gpt-5.4-mini and Tavily, mail saved to `outbox/` (scratchpad `tut_runs\en_tutorial_02_stock_news_fix2`).

| Run | Store at start | Model calls | Tokens | Time | Result |
|---|---|---|---|---|---|
| 20261207-113052-e61d | empty | 18 (Quinn 3, Dana 15) | 60,522 | 48.4 s | done: 6 articles; Apple's two reasons cite one paragraph and the mail says `the same paragraph as reason 1`; the README sample mail |
| 20261207-113209-fb90 | the 6 articles of run 1 | 22 (Quinn 4, Dana 18) | 108,588 | 53.6 s | done: `skipped_known` 2, 1, 0, 0; 11 new articles; every stored article counted (NVIDIA 5, Apple 1, Micron 5, SpaceX 4); 2 uploads with no tag (fixed below: tag check) |
| 20261207-113505-7d70 | the 17 articles of runs 1-2 | 29 (Quinn 6, Dana 23) | 167,038 | 48.3 s | done (tag check in): `skipped_known` 5, 3, 5, 3; 2 new articles; every tagged article counted (NVIDIA 6, Apple 1, Micron 5, SpaceX 5) |

Runs 1 and 2 ran with the first `fill.py` (lists and status only); the tag check below was added after run 2, so only run 3 has it. It changes no mail (it can only send an upload back to Quinn), so run 1 stays the README sample.

### Tutorial fixes
- `workers/collector`: `coverage.items[].articles` and `status` are auto fields (`"auto": "fill"` in `worker.json`), written by the new `fill.py`: it reads the cards of the news file server through Quinn's file server view (`ctx["file_servers"]["news"].get("fs://news")`, page by page) and lists, per company, the stored articles whose tags hold the company's name, then sets the status from the count. Before, Quinn's model copied the stored addresses from its input cards and left them out in second runs (finishing pass: 1 of 8 here, Korean edition 2 of 2 runs, Japanese 1 of 2), so a company with stored articles could get `none`. `checks.py` keeps only "every company once" (the program now writes what it checked before). Mission and descriptions say Quinn writes the note and the program the rest.
- `workers/collector/fill.py` also sends back an article uploaded in this run whose tags name no company of the plan (the tag is now Quinn's only reference to the company, so it must be an allowed name). Run 2 (before this check) stored two NVIDIA articles of the Apple search with no tag; an untagged article counts for no company and, as a file with no tags, is listed in every `for_each` conversation of Dana. The articles of this run are the stored ones whose page address the search tool offered in this run (`offered_urls.json` in the block's files folder, `view.by_source`). Uploading the same file again with the same title adds the tag (the platform's store merges tags). This path did not occur in run 3; it was checked by calling `fill` directly with a small stand-in view (lists, status, and the sentence sent back).
- `workers/analyst/checks.py`: the rule against two reasons citing one paragraph is removed (code and `RULES`). The cited paragraph must still exist, be readable by Dana and be a body paragraph (not a heading line, not the date and URL lines, not a section of several paragraphs). In the finishing pass the rule made the model cite a paragraph that did not show its reason, or loop until its call limit (Korean and Japanese editions).
- `functions/mail_outlook.py`: a reason that cites the same paragraph as an earlier reason of the company is printed with `Cited paragraph: the same paragraph as reason 1` (text and HTML), from the program's comparison of the normalized addresses.
- `workers/analyst/mission.md`: "to use one article twice, pick two different paragraphs" became "Each reason cites the paragraph that really shows it, even when another reason cites the same paragraph." (the old sentence only served the removed rule).
- `tools/news_search.py`: its error sentence no longer tells Quinn to set the status (the program sets it).
- From the Korean and Japanese editions: nothing else to bring over. Their language-neutral changes of the finishing pass were the worker-language check texts (this edition's are already English) and the count range in the duplicate-paragraph sentence, which went with the rule.

### Checked
- No article retyped: Quinn's uploads used `file` only; stored sources all different (17 after run 2, 19 after run 3).
- No language mixing: no Chinese, Japanese or Korean letters outside the cited paragraphs in the three mails.
- Saves refused: only "this conversation is only about <company>" (1, 4 and 3 per run); the next save of that conversation passed. No conversation came near its 14 calls (at most 6 in run 1).

### Notes (not platform problems)
- Model judgement, not checked by the program: run 3 uploaded Yahoo Finance's NVIDIA quote page (`NVIDIA Corporation (NVDA) Stock Price, News, Quote & History`) as an article; in run 1 NVIDIA's first reason calls its article "the latest" although another cited article is newer.
- The search text of some sites still carries page furniture into a paragraph (`[...]`, a title line at the end of a Micron paragraph).

### Platform problems
- No new platform problem. The deferred ones were met as before and not worked around: a `for_each` conversation's read tools reach the other companies' articles (run 3: 30 of Dana's 59 `get` calls in the company conversations opened another company's article).
