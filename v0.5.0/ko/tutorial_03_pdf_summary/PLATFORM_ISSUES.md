# Platform problems found while building tutorial 3

Found with the platform checkout on branch naw-steps (nextop 0.3.0, commit 9a63576, not published yet). Nothing was worked around by changing the platform. Where the tutorial text or code adapts to a problem, it says so below.

## 1. (withdrawn 2026-12-06) A doc table part and the word-for-word quote comparison
- This item was about comparing quotes letter by letter. Quotes are now checked by meaning in the tutorial's own code (see the last section), so it no longer applies.

## 2. A function with FILES_IN gets doc parts only as Markdown files (low)
- Tried: `functions/classify.py` counts rows and columns of each table part.
- Happened: the record rows a function receives (`inputs["files/pdf"]`) have `path`, `region` and `regions`, but not `table.rows`, and the document row has no `doc.meta.pages`. The function parsed the Markdown file of the table part (`table_rows()`) and `intake` counted the pages itself with pypdfium2.
- Expected: a supported way to get the cells and the page count (for example `table` and `doc` on the row, or a helper in `nextop.file_server`). The store's `items/*.json` hold both, but the guides tell nobody to read them.
- Tutorial impact: none since 3f80f38 (parser and page count removed; `classify` uses `table.rows`, `doc.pages`, `figure.width`).

## 3. `pdf_text` names tables and figures `Table 1` / `Figure 1` and does not connect their captions (low)
- Happened: the caption ("표 1. 분기별 방문자와 대출 권수") is a line of the neighbouring text part. The tutorial found it with a small rule in `build_report` (a table's caption is the last line of the text part before it, a figure's the first line of the text part after it, when it starts with 표/그림/Table/Figure).
- Expected: nothing required; a caption link in the reader result would remove the rule. The first text part of a document (the title) has an empty text and only a heading.
- Tutorial impact: none since 3f80f38 (`classify` reads `region.caption`).

## 4. Figures cannot be read, only located (low, known)
- A figure part has an empty `description` until an `image_describe` reader exists. The summarizer therefore describes a figure only from its caption and the text near it, and the tutorial says so.
- Tutorial impact: low.

## 5. The published "nextop 0.2.0" wheel has no `doc` media, no `pdf_text` and no `pdf` extra (blocker for readers until 0.3.0 is released)
- Tried: `pip install "nextop[pdf]"` and `from nextop.parts.reader import pdf_text` with the PyPI wheel.
- Happened: no such extra, no such module (the doc reader exists only on the branch).
- Expected: a release that has them before the tutorial goes on the homepage (README says "nextop 0.3.0 이상"). The tests fall back to the platform checkout (`NEXTOP_SRC`) for our own development, same as tutorials 1 and 2.
- Tutorial impact: high until release.

## 6. `pdf_text` on "Attention Is All You Need" (arXiv 1706.03762v7, 15 pages): several wrong readings (high for this paper)
Found 2026-11-25 with the platform checkout on branch naw-steps (commit 4fa4538). Nothing was worked around in the tutorial; its run just shows the result.
Reproduce (after `python get_paper.py`):
```
import sys; sys.path.insert(0, r"<platform checkout>")
from nextop.parts.reader import pdf_text
g = pdf_text.read("input/attention_is_all_you_need.pdf")
for p in g["parts"]: print(p["kind"], p["pages"], p["title"], p.get("rows") and len(p["rows"]))
```
It gives (with `meta.pages` 15) 32 parts: 24 text, 5 table, 3 figure. What is right and what is not:
- **The real tables are not found (6a).** Tables 1-4 of the paper (pages 6, 8, 9, 10) have no ruled lines (typeset with horizontal rules only), so no table part exists for them. Their rows stay in the text part as lines, and the caption stays in the text (for example the text part of page 8, index 15 counted from 0: `Table2: TheTransformerachievesbetterBLEUscores...` followed by the model rows). The tutorial therefore cannot put Table 1-4 on the A4 page.
- **Five false tables (6b).** Pages 13-15 (attention visualisations, words drawn rotated or reversed) give table parts `Table 1` .. `Table 5` of 3-6 rows and 27-59 columns, made of fragments (`ehT | waL | lliw | reven ...`, `tI | si | ni ...`). They are counted in the classification (표 5개) and are not tables.
- **The vertical arXiv stamp becomes headings (6c).** The sideways text `arXiv:1706.03762v7 [cs.CL] 2 Aug 2023` is read as reversed lines (`3202 guA 2`, `]LC.sc[`, `7v26730.6071:viXra`), is bigger than 1.2 times the body, and so becomes a heading: three text parts on page 1 get these as titles, and every later text part up to page 12 keeps `7v26730.6071:viXra` as its section title. The real headings (`1 Introduction`, `3.5 Positional Encoding`) are bold but the same size as the body, so no heading is found. The summary page shows `쪽 8 · 7v26730.6071:viXra` as the place of a quote.
- **Missing spaces (6d).** In most lines the text has no spaces: `Thedominantsequencetransductionmodelsarebasedoncomplexrecurrent...`, while other lines are fine (`In this work we employ h = 8 parallel attention layers, or heads.`). A worker copies what it sees, so the quotes on the page are unreadable (`basedsolelyonattentionmechanisms,...`). Probably the word-gap tolerance of the line extraction against this PDF's tight spacing.
- **Figures: partly right (6e).** Figure 1 (page 3, 334x492 px) is cut correctly and its caption is attached (`Figure1: TheTransformer-modelarchitecture.`, again without spaces). Figure 2 (page 4) is two pictures (scaled dot-product, multi-head): the first has the caption, the second is `Figure 3` (a number by position; the paper's Figure 3 is on page 13). Figures 3-5 (page 13-15, attention maps) are not figures but the false tables of 6b. The pictures are cut at 110 dpi, so Figure 1 looks soft on the A4 page.
- **Equations (6f).** The positional-encoding equations of page 6 come out as `PE =sin(pos/100002i/dmodel)` / `(pos,2i)`: subscripts and superscripts are separate lines or glued. Not usable as a quote; no worker should quote an equation.
- **Layout (6g).** The paper is a single column, so column order was not tested; a two-column paper still has to be tried.
- **Page 1 (6h).** The first part is the arXiv permission note without spaces (`Providedproperattributionisprovided,Googleherebygrantspermissionto...`) with an empty title; the title (`Attention Is All You Need`) is the second part, the authors and the abstract follow with the stamp titles.
- Expected: tables without vertical rules found as tables (or not claimed as tables), no table parts from rotated text, a vertical margin stamp not used as a heading, words with their spaces, bold headings of body size, the second picture of a figure not numbered as a new figure.
- Tutorial impact: high for this paper. The summarizer worker is told to skip tables with broken cells or more than 10 columns, and the program check refuses them, so the A4 page of the Attention run shows figures only. The offline sample PDF (`python make_sample_pdf.py`) has ruled tables and shows the table drawing.

## Not a platform problem, for the record
- `reportlab` is not in the `pdf` extra. The tutorial needs it for the A4 page and the sample PDF, so the README says `pip install reportlab`.

## Fixed in 3f80f38 (platform, branch naw-steps, 2026-11-25)
- 1: a table part now has one text for reading (_get) and grep (the Markdown table).
- 2: FILES_IN functions get doc.pages, table.rows/n_rows/n_cols and figure.image/width/height.
- 3 and 4: pdf_text sets the nearest Table/Figure caption as the part title (region.caption); figure descriptions stay empty without an image_describe reader.
- Reportlab: stays out of the pdf extra (reading needs nextop[pdf] only; documented).

## Tutorial refreshed on 3f80f38 (2026-11-25)
- The workarounds for 1, 2 and 3 are removed; a real run with the local model quoted whole table rows and passed. No new platform problem found in this run.

## Fixed in 3ad8486 (platform, branch naw-steps, 2026-11-25)
- 6a: tables without ruled lines are found from the text alignment under their "Table N:" caption (header row and cells kept); the paper's Tables 1-4 are now table parts with their captions.
- 6b, 6c: only upright characters are read, so the rotated attention-map labels give no false tables and the vertical arXiv stamp is gone (no stamp headings).
- 6d: word gaps of 0.15 of the font size or more get a space (`Provided proper attribution is provided, Google hereby ...`).
- 6e: pictures with one caption (or touching) are one figure part: Figure 1 and Figure 2 are one part each. Figures 3-5 are drawings made of lines (vector graphics), not pictures; they are still not figure parts.
- 6f: lines made mostly of math fonts or symbols read as "(equation)" ("(수식)" in a Korean document). Equations themselves are still not read.
- 6h: the permission note and title still come out as the first two parts; headings now include the real section headings (bold of body size, e.g. "1 Introduction", "3.2 Attention"). Author lines at 12 pt still become a heading (not changed).
- Still open: 6g (two-column papers not tried); a bold figure label inside a drawing ("Input-Input Layer5") on pages 13-15 still becomes a heading.

## Found in the real run on 3ad8486 (2026-11-25)
- 7a: superscripts are flattened into the line: "2.3 x 10^19" in Table 2 is read as `2.3 · 1019`, so the table on the A4 page shows 1019 (checked: the cells equal the parsed table, so the loss is in the reader). Suggest: mark a smaller, raised run as a superscript (for example `^19`) or keep the font-size change visible. Reproduce: read pages 8 of the paper and look at Table 2, columns "Training Cost (FLOPs)". Fixed in 7be49ed (nextop pdf_text: raised and lowered runs are read as `10^19` and `x_i`; Table 2 now shows `2.3 · 10^19`). Rerun for real on 7be49ed (2026-11-25): the A4 page shows `2.3 · 10^19`, `1.4 · 10^20`, `9.6 · 10^18`, `3.3 · 10^18`, equal to the parsed cells.
- Nothing else in this run was a platform problem: the 4 tables, 2 figures, section headings and word spaces came out as listed above.

## Found in the real run on 7be49ed (2026-11-25)
- 7b (low): on page 13 (the attention visualisation, rotated words), the new raised/lowered marking turns the figure's word fragments into a heading `In_ttpenutito-nInVipsuuatli zLataioynes r5` (before: `Input-Input Layer5`). It is a text part of 45 characters, not used by the summary. Suggest: no `^`/`_` marking (and no heading) for lines whose characters are rotated or come from inside a figure area. Reproduce: read the paper, list the text parts of page 13. Fixed in 4350f1d (nextop pdf_text: text inside or next to a vector drawing is no longer body text or a heading; page 13 gives no garbled heading).
- 7c (note, not a fault): the author lines now join the title part (`Attention Is All You Need`, 431 characters); text parts went from 45 to 44.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)

The tutorial now uses a file server with type folders: `types/pages/type.json` (pdf, reader `pdf_text`, the example
`paragraphs` splitter copied to `parts/splitter/paragraphs.py`, `route` of figure parts to `types/figures`, an image
type). `classify` reads the PDF's part tree from the FILES_IN row (`parts`: sections, paragraphs, tables with
`columns`/`rows`, figures with `image`/`width`/`height`, `caption`, `pages`); the report lists each section's paragraph
addresses, and a key point cites one paragraph (`fs://pdf/001#3.1`) with a quote of that
paragraph. Checked with the compiled wheel in a fresh venv: `nextop check` OK, tests pass, one real run on
`samples/sample_report.pdf` with gpt-5.4-mini (run `20261126-224905-4c43`: 2 model calls, 9,469 tokens, 8.5 s; the
0.3.0 run had 2 calls, 12,090 tokens, 16.6 s). The worker opened the paragraphs by the report's addresses, every quote
passed on the first save, the page is one A4 page with both tables and the figure.

- Issue 2 (FILES_IN gets doc parts only as files): now the part tree comes as data (fs-graph `ba54649`, early finding
  P1). The early 0.4 workaround that read the store's `items/*.json` is not used.
- Issue 4 (figures cannot be read): 0.4.0 has a place for it (a figure type can name a reader that describes the
  picture; the example part is `examples/parts/reader/image_describe.py`). This tutorial keeps the caption rule.
- Issue 1 (table quote text): key points here cite paragraphs, and tables are chosen by address only.

### 8. Paragraph text and paragraph addresses do not come together from `get` (medium)
Same as tutorial 2, issue 7: `get` on a section with more than 3 paragraphs gives paragraph cards without text, and on
a smaller one the joined text without the paragraph addresses. This tutorial puts the paragraph addresses into the
report (`sections[].paragraphs`, by the program), so the worker opens a paragraph by address; in the real run it opened
9 nodes for a 2-page report. A long paper means many `get` calls. Cause and suggested fix: tutorial 2, issue 7
(`nextop/file_server/typed.py` `_open_typed`, `LONG_TEXT_PARTS`).

### 9. A test that hands its own adapters gets no default index (low)
Same as tutorial 2, issue 9 (`nextop/runtime/flow.py:139`, `:771`). The tests name the bm25 index part in
`tests/conftest.py`.

## nextop 0.4.0.dev6 (branch fs-graph `044087f`, R1-R8 fixed, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev6 in a fresh venv (nextop imported from the installed `.pyd`, no source on the path): `nextop check` OK, tests pass, one real run with gpt-5.4-mini (evidence in scratchpad `phase10ko`).

- 8 (`get` text and addresses not together): fixed in `ccf42ab` (R3), confirmed: `get fs://pdf/001#3` answers `parts`
  `#3.1`, `#3.2` with address and text; a one-paragraph part answers its text. The mission and README now say so.
- 9 (given adapters without index): fixed in `9f2c9c3` (R6); `tests/conftest.py` no longer names the index.
- Run (sample report): 2 model calls, 9,434 tokens, 7.6 s; 7 `get` calls (dev5: 9); 5 key points, every quote passed on
  the first save; A4 page with 2 tables and 1 figure; mail sent (run `20261126-235318-310b`).
- No new platform problem.

## nextop 0.4.0.dev7 (branch fs-graph, F1-F6 fixed, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev7 in a fresh venv (nextop imported from the installed `.pyd`, version
0.4.0.dev7, no source on the path): `nextop check` OK, `19 passed`, one real run with gpt-5.4-mini on the sample report
(evidence in scratchpad `phase11ko\realrun\t03`).

- `parts/splitter/paragraphs.py` is the new example (F2). The sample report's parts and paragraph addresses did not
  move (`#3.1`, `#3.2`, `#7.1`, `#7.2`; the other sections one paragraph each), so the tests and mission are unchanged.
- F4 (table parts give `columns` + `rows`): `build_report` already put `columns` first; the report's tables are
  5 x 4 and 4 x 3 with the header row `분기 | 방문자(명) | 대출(권) | 전년 대비` (tests pass unchanged). No tutorial code reads
  a header from `get(...)["rows"][0]`.
- F3 (page numbers, first-words title): on the paper (read the same way in tutorial 5) no text part is a page number
  and the first part is titled with its first words; the README paper example (0.3.0) already showed a first-words
  title, so it was not changed.
- Run: 3 model calls, 14,507 tokens, 9.7 s (dev6: 2 calls, 9,434 tokens, 7.6 s); 8 `get` calls, 5 key points cite
  paragraphs, every quote passed on the first save; A4 page with 2 tables and 1 figure; mail sent.
- No new platform problem.

## nextop 0.5.0 (v0.5.0판, 2026-12-06)

0.5.0 빌드로 확인했습니다. `nextop check`는 OK입니다. 이 튜토리얼에서 달라진 것:

- `project.json` `defaults`의 `max_calls`가 이제 적용됩니다(0.4.0은 모든 직원에게 40번을 주었습니다). 이 튜토리얼의 한도는 20번이고, 실제 실행은 한도 안에서 끝났습니다.
- `project.json`의 `defaults.max_calls`를 14에서 20으로 올렸습니다. 논문에서 요약가가 최대 11번을 썼으므로, 더 느리거나 작은 모델에는 14가 빠듯합니다.
- `{env:NAME}`으로 읽고 `"secrets"`에 적은 값은 기록과 콘솔에 `<hidden>`으로 나옵니다. 숨기지 않은 `{env:}` 값은 `nextop check`가 해당 필드를 짚어 경고합니다.
- `nextop run`이 `run <id>: done` 뒤에(시작에 실패했을 때도) `records: <실행 폴더>` 줄을 보여 줍니다.
- LLM 서버 주소를 `.env`에서 읽습니다. `project.json`의 `"base_url": "{env:LLM_BASE_URL}"`와 `.env.example`의 `LLM_BASE_URL=https://api.openai.com/v1`로, nextop 0.5.0이 만드는 새 프로젝트와 같습니다.

## 뜻 검사는 이 튜토리얼의 코드입니다 (2026-12-06)

- 요점의 인용은 이제 하늘이 자기 말로 써도 됩니다. `checks.py`는 먼저 프로그램 검사(주소, 표와 그림, 한자, A4 한 장)를 하고, 그다음 직접 코딩한 뜻 검사(`functions/_meaning.py`)를 합니다. 인용한 문단을 `sources.text(address)`로 읽고, 그 저장의 모든 인용을 chat-completions 호출 한 번으로 "인용이 그 문단과 같은 말을 하는가"만 묻습니다. 다른 인용은 필드와 이유와 함께 돌려보냅니다.
- 이 위의 기록에서 인용을 글자 그대로 비교하던 검사에 관한 내용은 지난 기록입니다.
- 플랫폼은 `checks.py` 자리와 `sources`만 줍니다. 모델 호출은 튜토리얼 안의 표준 라이브러리 코드라서 플랫폼이 기록하지 않습니다. 그 토큰은 실행 기록에 없고, `llm_checker_model`도 적용되지 않습니다(검사는 `worker.json`의 직원 모델을 씁니다).
- 호출이 실패하면 검사가 한 줄 이유와 함께 오류를 냅니다. 플랫폼은 `checks.py`가 낸 오류를 저장 거절의 검사기 오류로 알리므로, 직원이 돌려보내지고 거절 한도에 닿으면 실행이 멈춥니다.

## 파일 서버 권한을 새로 짠 nextop 0.5.0 (브랜치 naw-fixes-0.4.1, 2026-12-07)

컴파일한 휠 `nextop-0.4.1-cp311-cp311-win_amd64.whl`을 `setup.bat`으로 새 `.venv`에 설치해(nextop은 설치된 `.pyd`에서 읽힘) 확인했습니다. `nextop check`는 OK이고, gpt-5.4-mini로 실제 실행 세 번(논문 두 번, 가짜 보고서 한 번)을 했습니다.

- 없어진 이름은 이 튜토리얼에 없었습니다. `access` 표가 없고(PDF는 `intake`에서 오는 공유선으로 하늘에게 갑니다), type.json의 `"tools"`도 없고, 표 유형이 없어서(`put`, `find`, `mark`, 표에 대한 `get` 없음) 그대로 돕니다. `checks.py`는 이미 없어진 플랫폼 인용 검사(`check_part("quotes")`)가 아니라 직접 코딩한 뜻 검사를 씁니다.
- 공유선을 받는 하늘의 모델에는 `get`, `list`, `query`, `grep`이 주어집니다. 하늘은 논문에서 `get`을 12번과 15번 썼고, 한 번은 표 부분 4개(`fs://pdf/001#21` 등)를 `list`로 읽었습니다(도구 설명대로 표의 행을 줍니다). 가짜 보고서에서는 `get` 7번입니다.
- 영어판에 맞춰 옮긴 것: 뜻 검사가 이제 (인용, 문단) 쌍마다 참 또는 거짓 하나를 쌍의 순서대로 묻습니다(`{"same": [...], "reasons": [...]}`, 쌍마다 불리언 하나가 없는 답은 `MeaningCheckError`). `functions/_meaning.py`는 영어판과 같은 파일입니다. 실행에서 결론 문단(`#43.2`)에 없는 "영어 구문 분석에도 잘 일반화된다"를 덧붙인 인용을 맞게 돌려보냈습니다.
- 영어판에 맞춰 옮긴 것(튜토리얼 쪽): 요약 쪽은 인용을 "문단 요지:" 뒤에 찍으므로, 출력 틀과 미션에 인용을 문단에 관한 문장이 아니라 그 말 자체로 쓰라고 적었고, 표를 근거로 한 인용은 "표 요지:" 뒤에 찍습니다(`functions/_pdf.py` `cite()`). 실행에서 인용은 모두 그 말 자체였습니다("이 문단은 ..." 모양 없음).
- 영어판·일본어판과 맞춘 것: 한자 검사에서 제목을 뺐습니다. 제목은 문서에 있는 그대로 쓰라고 하므로, 한자가 든 원문 제목을 돌려보내면 미션과 검사가 어긋납니다.
- 새로운 플랫폼 문제는 없습니다. 표 1의 두 줄 머리 행("Sequential Operations")이 머리 행과 "Operations" 한 행으로 읽히는 것은 위에 적은 PDF 읽는 부품 쪽 한계 그대로입니다.

## 뜻 검사가 이유를 먼저 쓰고, 판정이 셋이 되었습니다 (브랜치 naw-fixes-0.4.1의 9a84ff8, 2026-12-07)

컴파일된 wheel `nextop-0.4.1-cp311-cp311-win_amd64.whl`을 `setup.bat`으로 새 `.venv`에 넣어(nextop은 설치된 `.pyd`에서 읽힘) 확인했습니다. `nextop check` OK, 그다음 `gpt-5.4-mini`로 논문과 가상의 보고서를 한 번씩 실제로 돌렸습니다.

- `functions/_meaning.py`는 이제 튜토리얼 5의 파일과 같습니다(가져오는 줄만 다름: `ROOT`와 `setting`을 `functions/_pdf.py`에서 가져옴). en, ko, ja 세 판도 같은 파일입니다. 모델은 (인용, 문단) 쌍마다 이유를 먼저 쓰고 그다음에 판정 셋 중 하나를 씁니다: 같음(`same`), 다름(`differs`), 판단 불가(`unreadable`, 인용이 기대는 부분이 PDF를 읽을 때 깨짐. 모델이 글을 보고 정하고, 프로그램은 기호 목록을 두지 않음). 답의 모양은 `{"same": [...], "reasons": [...]}`에서 `{"pairs": [{"reason": ..., "verdict": ...}]}`로 바뀌었습니다. 판단 불가인 인용은 거절하지 않고 `meaning_checks/`에 기록하며(이제 `.gitignore`에 있음), 전달(`deliver`)이 그 요점 번호를 콘솔과 메일 본문에 적습니다.
- 바꾼 이유: 일본어판 실행 `20261207-094131-ffe9`에서 뜻 검사가 `#23.2`의 인용을 8번 거절했습니다. 거절 자체는 맞았지만(인용에 `#23.3`에 있는 세 번째 기준이 들어감), 여러 번의 이유가 거꾸로 "문단은 세 기준을 말하는데 인용이 세 번째를 빠뜨렸다"였고, 직원은 같은 인용을 계속 다시 저장했습니다. 같은 인용과 문단을 새 검사로 다시 판정시키니(호출 2번) 이유가 두 번 모두 맞았고("문단에 없는 세 번째 항목을 더했다"), 두 가지만 말하는 인용은 같음이었습니다.
- 논문, 실행 `20261207-111928-3c13`: 모델 호출 4번(상한 20번), 58,679 토큰, 22.2초. 저장: 한 쪽 넘음, 그다음 통과. 네 요점의 인용은 모두 같음이었습니다. 표 1(6행 중 5행)과 그림 1. 요점과 결론은 한국어이고, 다른 문자권 글자는 없었습니다.
- 가상의 보고서, 실행 `20261207-112030-3704`: 모델 호출 2번, 10,627 토큰, 8.9초, 첫 저장에서 통과. 표 둘(모든 행), 그림 1, 요점 다섯. 요점 3은 표(`#4`)를 근거로 하면서 인용에 표의 제목("표 1. 분기별 방문자와 대출 권수")만 적었고, 페이지에는 "표 요지: 표 1. 분기별 방문자와 대출 권수"로 나왔습니다. 뜻은 틀리지 않아 뜻 검사는 같음으로 봤습니다. 미션은 인용에 내용 자체를 쓰라고 하지만, 이번에는 고치지 않았습니다(요점 문장과 인용의 형태는 이번 범위 밖).
- 이 실행들에서는 판단 불가 판정이 나오지 않았고, 수식이 깨지는 문단 `#14.1`을 근거로 한 요점도 없었습니다. 그 문단으로 직접 한 번 호출해 보니(PDF 리더가 "√d_k로 나눈다"를 "a√nd ... divide each by d_k"로 읽음) 판단 불가가 아니라, "d_k로 나눈다"는 같음, "d_k의 제곱근으로 나눈다"는 다름이었습니다. 모델이 깨진 수식을 늘 알아보지는 못합니다. 그 판단은 기호 목록이 아니라 모델에게 맡깁니다(프롬프트는 튜토리얼 5와 같음).
- 전달의 "판정하지 않음" 경로는 논문 실행의 출력으로 손으로 한 번 돌려 확인했습니다(요점 2에 판단 불가 판정을 기록). 콘솔과 메일 본문에 "요점 2: PDF에서 읽은 원문 문단의 글이 깨져 있어, 뜻 검사가 그 인용을 판정하지 않았습니다."가 나왔고, 기록은 뒤에 되돌렸습니다.
- `example_output/`은 바꾸지 않았습니다. 페이지와 분류 결과는 전과 같은 코드로 그립니다.
- 새 플랫폼 문제는 없습니다.
