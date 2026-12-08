# Platform issues found while building tutorial 5 (English edition)

Found with nextop 0.3.0 installed from PyPI (`pip install "nextop[pdf]==0.3.0"` in a fresh venv, no platform checkout on the path). Nothing was worked around by changing the platform. The issues found while building the Korean edition (on the platform branch before the release; both fixed in 4350f1d, which is in 0.3.0) are in `../../ko/tutorial_05_pdf_to_ppt/PLATFORM_ISSUES.md`.

## No new platform problem
- The English language pack, the doc file server and `pdf_text` (Figures 1 and 2 cut at their own resolution, 911×1343 and 1216×769, with whole captions), `FILES_IN` / `FILES_OUT` and the flow check worked as documented in the real run (2026-11-25, 9 model calls, about 131 s, mail sent) and in the 21 tests.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)

The tutorial now uses the same file server as tutorial 3 (type folders `pages` and `figures`, the example `paragraphs` splitter in `parts/splitter/`); `classify` reads the part tree from the FILES_IN row, the report lists each section's paragraphs, a bullet cites one paragraph of its slide's parts with a quote of that paragraph; the speaker notes name the paragraph's section and page (`_deck.compose`). Checked with the compiled wheel 0.4.0.dev5 in a fresh venv: `nextop check` OK and `21 passed`. The real run of the Korean edition (`../../ko/tutorial_05_pdf_to_ppt/PLATFORM_ISSUES.md`) on the paper made 9 model calls; this English edition was not run against a real model for 0.4.0.

### 1. Paragraph text and paragraph addresses do not come together from `get` (medium) - fixed in 0.4.0.dev6, verified in the real run
Same as tutorial 2, issue 2. In the Korean edition's real run the writer made 58 `get` calls (sections, then their paragraphs one by one), cited a whole section once (its text came joined, without the paragraph addresses) and was sent back with the list of its paragraphs. Cause and suggested fix: tutorial 2, issue 2 (`nextop/file_server/typed.py` `_open_typed`).

### 2. A test that hands its own adapters gets no default index (low)
Same as tutorial 2, issue 4. The tests name the bm25 index part in `tests/conftest.py`.

### Notes (not platform problems, from the Korean edition's real run)
- The 2-page sample report gives `slides 7, sections 2`: only one outline fits (cover, agenda, section, content, section, content, closing). The model missed it 10 times and the planner stopped. The paper (12 slides) works. A change for later: let intake give one section for a short document, or say the one fitting order in the brief.
- After a refusal ("not a paragraph of this slide's parts") the writer once kept its point and moved the citation to a paragraph of the slide that does not say it. The checks compare the quote with its paragraph, not the bullet with the quote.

## nextop 0.4.0.dev6: real run on 2026-11-26 (compiled wheel from the fs-graph branch, a fresh venv per tutorial, gpt-5.4-mini)

Checked: `nextop check` OK, 21 offline tests passed, then one real run (the paper, Basic theme, local test mail server; scratchpad `phase10en\t05`) and `render_deck.py` for Dark and Academic.

- Verified fixed: the writer's `get` on a section answered `parts` with each paragraph's address and text. The writer made 28 `get` calls (the Korean edition on 0.4.0.dev5: 58), no `query`.
- Result: 13 model calls (Harper 5, Sage 8), 215,824 tokens, about 76 s, 12 slides, `.pptx` and PNGs made, mail made. Harper was sent back 4 times (slide count, table rows, columns, height); Sage 4 times (slide count, paragraphs of another slide, a one-bullet closing slide twice).

### New findings (not platform problems)
- Some paragraphs of the paper are one character long (for example `fs://pdf/001#6.2`, `#10.2`, `#35.3`) or a few characters (`#33`: 11); probably page furniture or a stray symbol read as a paragraph (cause not investigated). The writer opens them and could cite them. A reader or splitter detail.
- Model behaviour: Harper chose Table 2 rows of the baseline models, not the Transformer's own rows, so the slide's bullets (28.4 and 41.0 BLEU) are not in the table shown; the program checks addresses and sizes, not that the rows fit the point.
- Model behaviour: after reading the sections with `get`, the writer opened single paragraphs again (`#5.1`, `#9.1`, `#43.1`, ...), calls that were not needed.

## nextop 0.4.0.dev9 (branch fs-graph, one slide per writer conversation, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `29 passed`, three real runs on the paper with gpt-5.4-mini, Basic theme
(evidence in scratchpad `phase14\realrun\t05_en_*`).

- Ported from the Korean edition: the writer writes and saves one slide per conversation (split block
  `functions/split_slides.py` per outline slide, gather keeps the order, a refused slide is redone alone); the planner's
  check asks a table or figure slide to rest on a text part that talks about it (`text_parts`, found by `classify`); a
  slide naming one piece of a section gets the whole section (`pieces`, `_deck.whole_sections`); short documents get one
  section; section pieces carry their slides' topics (`covers`); the paragraphs splitter is the new nextop example; tests
  use the run's default index. The caption label of `text_parts` matches `Table|Figure|Fig.` (the Korean `표|그림` are
  left out here).
- Runs: 1) stopped in the planner after 10 refused saves (138,037 tokens, 42.9 s): Harper put the second section just
  before the closing ("slides[10] is a section; the next slide must be a content slide") and then fell back to one
  section ("the outline has 1 section slides; brief.sections is 2"), back and forth, until the limit; 2) 30 calls,
  145,524 tokens, 43.6 s, passed; 3) 34 calls, 160,990 tokens, 42.2 s, passed. In 2 and 3 Sage's refused saves (3 on 2 slides, 5 on 4
  slides: bullet counts, one paragraph outside the slide, columns on a table slide, one bullet too long) were redone alone, and
  every slide sat in its outline place. The Korean edition had 5 of 5 passing runs on this paper.
- Tutorial notes (not platform): run 1 is a planner task problem (the check says what is wrong but not where the second
  section can go; the Korean edition did not meet it); in run 2 the cover subtitle repeated the document title (the
  mission says not to) and the second section's title did not match its slides.
- No new platform problem.

## nextop 0.5.0 (v0.5.0 edition, 2026-12-06)

Checked with the 0.5.0 build: `nextop check` OK. What changed for this tutorial:

- `max_calls` of `project.json` `defaults` is now applied (0.4.0 gave every worker 40 calls). This tutorial's limit is 20; the real runs stayed within it.
- A value read from `{env:NAME}` and listed in `"secrets"` is shown as `<hidden>` in records and the console; an `{env:}` value that is not hidden gives a `nextop check` warning naming the field.
- `nextop run` prints a `records: <run folder>` line after `run <id>: done` (and after a failed start).
- The LLM address is read from `.env`: `"base_url": "{env:LLM_BASE_URL}"` in `project.json` and `LLM_BASE_URL=https://api.openai.com/v1` in `.env.example`, as in a new project made by nextop 0.5.0.
- Real run with OpenAI gpt-5.4-mini (2026-12-06, fresh `.venv` from `setup.bat`, 0.5.0 wheel built from the platform commit 8d4bd92): the paper, Basic theme, 12 slides; 39 model calls (planner 4, the writers 1 to 10 per slide, limit 20), 172,458 tokens, 40.1 s; the mail in `outbox/` has the `.pptx` and the overview picture attached; `render_deck.py ... dark` drew the same deck again without a model. Table 2 on slide 11 has headers `col 1`, `col 3`, `col 5`: the PDF reader did not find names for the columns under the two-line "BLEU" and "Training Cost" headers (PDF reader, platform side).

## The meaning check is this tutorial's own code (2026-12-06)

- The quote of a bullet may now be in Sage's own words. The writer's `checks.py` first runs its program checks (counts, addresses, English only, characters the font lacks, fit) and then its own meaning check (`functions/_meaning.py`): it reads each cited paragraph with `sources.text(address)` and makes one chat-completions call for all quotes of the slide (columns included), asking only whether each quote says the same thing as its paragraph. A differing quote goes back with its field and the reason.
- The speaker notes show the quote after "the paragraph, in short:" without quotation marks, so it is not taken for the paper's exact text.
- The platform gives only the `checks.py` slot and `sources`; the model call is plain standard library code in the tutorial. So the platform does not record it: its tokens are not in the run's records, and `llm_checker_model` does not apply (the check uses the writer's model from `worker.json`).
- When the call fails, the check raises an error with a one-line reason. The platform reports an error raised in `checks.py` as a checker error in the save's refusal, so the writer is sent back and the run stops when the refusal limit is reached.

## nextop 0.5.0 with the file server rights redesign (branch naw-fixes-0.4.1 at 7135f7c, 2026-12-07)

Checked with the compiled wheel `nextop-0.4.1-cp311-cp311-win_amd64.whl` in a fresh `.venv` from `setup.bat` (nextop loaded from the installed `.pyd`): `nextop check` OK, then four real runs on the paper with gpt-5.4-mini, Basic theme (`render_deck.py ... dark` drew the last deck again without a model).

- Nothing in this tutorial used the removed names: no `access` table (the PDF reaches Sage on the share line from `intake`), no type.json `"tools"`, no table type (so no `put`, `find`, `mark` or `get` on a table), and the writer's `checks.py` already used its own meaning check, not the removed platform quote check (`check_part("quotes")`).
- The share-line receiver's model gets `get`, `list`, `query` and `grep` (run record `file_servers/pdf/tools.json`); Sage used `get` (and in one run two `grep`), Harper needs no file server tool. No refusal came from the rights model.
- The meaning check (`functions/_meaning.py`) now asks one true or false per (quote, paragraph) pair, in pair order (`{"same": [...], "reasons": [...]}`), as in tutorial 3; an answer without one boolean per pair raises `MeaningCheckError`.

### The quotes and the broken formula paragraph (tutorial side, fixed)
- Paragraph `fs://pdf/001#14.1` (3.2.1 Scaled Dot-Product Attention) comes out of the PDF reader as "... keys of dimension d_k, a√nd values ... divide each by d_k ...": the square-root sign of the formula lands inside a word (a known limit of the PDF reader, not chased here). Sage knew the paper says "divide by √d_k" and wrote that; the meaning check, reading the broken text, answered "the paragraph says d_k" for one save and "the paragraph says √d_k" for the next. Run 1 (before the fixes below) stopped there: the slide was refused 10 times (the same happened on 2026-12-06). In run 2 the slide passed only after 8 and 9 saves, and two slides said "divides dot products by d_k", which is wrong for the paper.
- Root cause on the writer side: Sage wrote the bullet from what it knew and then a quote to back it, and the quote summed up the whole paragraph, so it carried every detail of it, the broken one too. Fixes: the bullet fields are now in the order `source`, `quote`, `text` (schema and mission: choose the paragraph, take from its text the one point the bullet rests on, then write the slide sentence from that quote); the quote holds only what the bullet needs, from the text `get` gave (the same text the check reads); and a rule says a quote or bullet does not rest on a piece of text broken by a formula or a sign (say the point without the exact formula, or leave it out). Nothing names this formula or this paragraph.
- Runs 3 and 4: `#14.1` was cited, passed at the first meaning check, and the slide says "scaled dot-product attention uses queries and keys to weight the values" (run 4). Run 4 had no meaning-check refusal at all. In run 3 one speaker-notes quote still said "dividing by d_k" (the slide text was right).

### Other tutorial-side changes from the review
- Run 3's cover subtitle was the document's title again, though the mission says not to (it happened before, see 0.4.0.dev9). The writer's `checks.py` now refuses a cover title with the same words as the document's title (program check, no model).
- Section titles: in runs 2 and 3 Sage named a section from Harper's `topic` ("Section 1: Introduction and background", "Why Self-Attention") while its slides were about other things. The mission now says to name a section from `covers`, without a number. Run 4: "Model architecture" and "Training, results, and evaluation", matching their slides.
- Table rows: Harper again chose Table 2 rows of other models while the bullets talk about the big Transformer. The planner mission now asks for the rows that show what the slide's topic says; run 4 showed ConvS2S and the base Transformer (the big Transformer row is still not among them; the program checks sizes, not the fit of rows to the point).

### Runs (gpt-5.4-mini, scratch copy, 2026-12-07)
1. Before the writer fixes: failed in `writer@8` after 10 refused saves on `#14.1` (see above).
2. Field order and narrow quote: done, 46 calls, 242,979 tokens, 43.8 s; two slides needed 8 and 9 saves on `#14.1`; two slides said "divides by d_k".
3. Plus the broken-text rule, section naming and table rows: done, 40 calls, 217,292 tokens, 44.0 s; no `#14.1` refusal; cover subtitle repeated the title.
4. Plus the cover check: done, 35 calls (planner 6, writers 1 to 2 saves each), 186,602 tokens, 38.2 s; 12 slides, 7 of the 8 layouts (no comparison), `.pptx`, 12 PNGs, overview and the mail in `outbox/` made. Reading every slide: no text past its box, no CJK letters, the numbers checked against the paper (28.4 and 41.0 BLEU, 2.0 BLEU, 1/4 the cost, 40K WSJ sentences) are in the paragraphs they cite. Slides 11 (bullets) and 12 (takeaways) both draw on the conclusion and overlap.

### Platform observations (low, not worked around)
- The model sometimes puts a field of the output next to it in the save call (`{"writing": {...}, "columns": []}` or `"error": null`). The refusal reads `writing: required field 'columns' is missing` and `fields not in the definition: ['columns']`; the second sentence does not say that the field is at the top level of the save call and belongs inside `writing`. Sage fixed it at the next save every time (2 to 4 times per run; also once each in the runs of 2026-12-06).
- As in tutorial 3: the `list` tool text on this file server (no table type) ends with "Keys: -." (`nextop/file_server/tools.py`, the list description built with `keys or "-"`).

## The meaning check: reason first, a third verdict (2026-12-07, second round)

Same compiled wheel (`nextop-0.4.1-cp311-cp311-win_amd64.whl`, naw-fixes-0.4.1), a fresh `.venv` from `setup.bat`, nextop from the installed `.pyd`, `nextop check` OK. No new platform problem.

- `functions/_meaning.py` (the same file in en, ko, ja): the model now writes, per (quote, paragraph) pair and in pair order, its reason first and then its verdict: `{"pairs": [{"reason": "...", "verdict": "same" | "differs" | "unreadable"}, ...]}`. Before, the verdicts came first (`{"same": [...], "reasons": [...]}`) and some reasons contradicted them (a `false` whose reason said the quote matched, in the Japanese edition).
- `unreadable`: the part of the paragraph the quote rests on was broken when the PDF was read, so the text cannot show whether the quote is right. The model decides it from the text (the prompt says how a PDF reader breaks formulas; there is no list of signs). Such a quote is not refused: every verdict is recorded in `meaning_checks/` (one file per cited address and quote, the newest verdict wins, in `.gitignore`), `_deck.compose` marks the bullet, the speaker notes get "Meaning not checked: the source paragraph's text was broken when the PDF was read, ...", and `deliver` prints how many and on which slides (in its `console.log`). Still one call per save, plain `urllib`, `MeaningCheckError` when the answer does not give one of the three verdicts per pair.
- The prompt also says that a quote giving only one point of its paragraph is the same (Sage's quote holds only what the bullet needs).
- The writer mission no longer gives a section name to copy ("Model architecture"); it says to name the section as a short noun phrase from `covers`, as the Korean and Japanese editions do.
- A direct check of the `unreadable` path with gpt-5.4-mini on a made-up paragraph with a visibly broken formula: verdict `unreadable`, `not_judged` gave the reason, the speaker-notes line appeared, the other two pairs were `same` and `differs` as they should.

### Runs (gpt-5.4-mini, scratch copy `en_tutorial_05_pdf_to_ppt_fix2`)
1. `20261207-110946-a246`: done, 31 calls, 156,074 tokens, 37.5 s. Planner 4 saves (table rows, a 13-column table); writers 1 save on 9 slides; slide 7 needed 4 (two fit refusals, one meaning refusal on `#14.1`). Slide 7 says "Scaled dot-product attention divides by d_k" (the paper divides by √d_k). The meaning refusal reason itself said "it divides by d_k rather than scaling by d_k".
2. `20261207-111122-9080`: done, 29 calls, 142,354 tokens, 36.7 s. Only fit refusals (slide 4, 3 times). Slide 7 says "Queries, keys, and values are scored, scaled, and softmaxed"; its speaker-notes quote says "scales by d_k". Sections "Transformer architecture at a glance" and "Training and results" match their slides; no text past its box, no CJK letters.

### `#14.1` is still read as "divide by d_k" (tutorial side, open)
- In 2 of 2 runs the meaning check gave `same` or `differs` on `#14.1`, never `unreadable`. The PDF reader gives "... keys of dimension d_k, a√nd values ... divide each by d_k ...", and gpt-5.4-mini reads "divide each by d_k" as the paragraph's claim; in probes (several prompt wordings, also with reasoning effort low and medium) it said the stray √ in "a√nd" was not part of the formula. With reason-first the readings are now the same every time (before they flipped between d_k and √d_k), so no slide loops any more, but the literal reading reaches the slides or the notes.
- What would fix it is outside this tutorial's checks: the PDF reader keeping the formula (platform reader part), or a stronger model for the meaning check. Not done here.
