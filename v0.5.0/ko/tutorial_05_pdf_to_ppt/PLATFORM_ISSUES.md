# Platform problems found while building tutorial 5

Found with the platform checkout on branch naw-steps (nextop 0.3.0, commit 7be49ed, not published yet). Nothing was worked around by changing the platform. Where the tutorial adapts to a problem, it says so below.

## 1. Figure pictures are cut at a fixed 110 dpi: blurry on a slide (medium for this tutorial) Fixed in 4350f1d (nextop pdf_text: a figure that is one raster picture is cut at its own resolution, 150 to 300 dpi, longest side at most 3000 px; Figure 2 is now 1216 x 769, Figure 1 911 x 1343). The example decks were drawn again from the saved plan with the new pictures.
- Tried: the program puts a figure part's picture (`figure.image`) on a 16:9 slide, in a 500 x 330 point card.
- Happened (real run 2026-11-25, Attention paper): Figure 2 is 446 x 282 pixels (`RESOLUTION = 110` in `nextop/parts/reader/pdf_text.py`). On the slide it is drawn about 476 points wide, so a full-screen show (about 2 pixels per point) stretches it about 2x: the small labels of the drawing ("Scaled Dot-Product Attention", "MatMul") look soft. Figure 1 (334 x 492) is drawn near its own size and looks fine.
- Expected: a way to get a sharper picture of a figure part, for example a reader setting for the resolution, or the figure's page and box in the record so a function can cut it again at the size it needs.
- Reproduce: read the paper with `pdf_text`, open the figure part of Figure 2 (page 4) and look at its size.
- Tutorial impact: medium. The figure is readable but not crisp; nothing was changed in the tutorial.

## 2. A caption is cut at the end of its first line (low) Fixed in 4350f1d (the whole caption paragraph is read; the Figure 2 slide now shows the full caption).
- Happened: Figure 2's caption is `Figure 2: (left) Scaled Dot-Product Attention. (right) Multi-Head Attention consists of several` (the paper goes on: "attention layers running in parallel."). The slide shows the caption as the reader gives it, so it ends in the middle of a sentence. Tutorial 3 shows the same caption.
- Expected: the whole caption (all its lines), or the caption line marked as cut.
- Reproduce: read the paper with `pdf_text` and look at `region.caption` of the figure part on page 4.
- Tutorial impact: low (one caption reads unfinished).

## 3. Nothing else
- The doc file server, `pdf_get`, `FILES_IN`/`FILES_OUT` and the flow check worked as documented. Table cells with powers (`2.3 · 10^19`) came through as the reader writes them and are shown that way.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)

The tutorial now uses the same file server as tutorial 3 (type folders `pages` and `figures`, the example `paragraphs`
splitter in `parts/splitter/`); `classify` reads the part tree from the FILES_IN row, the report lists each section's
paragraphs, a bullet cites one paragraph of its slide's parts with a quote of that paragraph; the speaker
notes name the paragraph's section and page (`_deck.compose`). Checked with the compiled wheel in a fresh venv:
`nextop check` OK, `21 passed`, one real run on the paper, basic theme (run `20261126-225146-eaaf`: 9 model calls,
168,541 tokens, 55.9 s; the 0.3.0 runs had 6 to 11 calls, 111,309 to 223,970 tokens). Issues 1 and 2 above stay fixed
(Figure 1 and 2 on their slides are sharp, the Figure 2 caption is whole).

### 3. Paragraph text and paragraph addresses do not come together from `get` (medium)
Same as tutorial 2, issue 7. In the real run the writer made 58 `get` calls (sections, then their paragraphs one by one), cited a
whole section `fs://pdf/001#9` once (its text came joined, without the paragraph addresses) and was sent back with the
list of its paragraphs. Cause and suggested fix: tutorial 2, issue 7 (`nextop/file_server/typed.py` `_open_typed`).

### 4. A test that hands its own adapters gets no default index (low)
Same as tutorial 2, issue 9. The tests name the bm25 index part in `tests/conftest.py`.

### Notes (not platform problems)
- The 2-page sample report gives `slides 7, sections 2`: only one outline fits (cover, agenda, section, content, section,
  content, closing). gpt-5.4-mini missed it 10 times and the planner stopped (run in scratchpad
  `phase9\realrun\t05_sample_failed`, 53,989 tokens). The paper (12 slides) works. A change for later: let intake give
  one section for a short document, or say the one fitting order in the brief.
- After a refusal ("not a paragraph of this slide's parts") the writer once kept its point and moved the citation to a
  paragraph of the slide that does not say it (slide 7, bullet 3 "포지셔널 인코딩은 순서 정보를 넣습니다" cites "Motivating our use
  of self-attention we consider three desiderata."). The checks compare the quote with its paragraph, not the bullet
  with the quote.

## nextop 0.4.0.dev6 (branch fs-graph `044087f`, R1-R8 fixed, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev6 in a fresh venv (nextop imported from the installed `.pyd`, no source on the path): `nextop check` OK, tests pass, one real run with gpt-5.4-mini (evidence in scratchpad `phase10ko`).

- 3 (`get` text and addresses not together): fixed in `ccf42ab` (R3), confirmed: a part's `get` answers its paragraphs
  with address and text. In the passing run the writer opened 69 paragraph addresses in one turn and saved once: writer
  2 model calls, 36,335 tokens (dev5: 6 calls, 135,534 tokens, 58 `get`).
- 4 (given adapters without index): fixed in `9f2c9c3` (R6); `tests/conftest.py` no longer names the index.
- Run (paper, basic theme): 5 model calls (planner 3, writer 2), 68,984 tokens, 41.3 s; 12-slide .pptx, previews and
  mail OK (run `20261127-000306-42e1`).
- Three runs before it stopped in the writer (tutorial task problems, fixed in the tutorial): a skipped slide shifted
  the rest by one (`t05_failed_shift`); 9 of 12 slides written again and again (`t05_failed_nine`); the planner gave the
  pieces of one section (6.2, cut at a page break into `#35`, `#36`, `#38`) to two slides, so the writer could not cite
  the paragraphs it needed (`t05_failed_parts`). Now each written slide carries its outline number `no` (a missing number
  is named with its layout and topic), and a bullet may cite any piece of the same section as its slide's parts.

### New: a run that ends on nudges names only the nudges, not the refused saves (low)
- Happened (writer): 9 saves were refused by the program checks; between them the model answered 4 times with text
  only ("저장에 실패했습니다 ..."). The 4th text-only answer ended the work with "the LLM did not call any tool"; the reason
  does not say that 9 saves were refused or what was still wrong.
- Evidence: scratchpad `phase10ko\realrun\t05_failed_nine\runs\20261126-235649-4147\blocks\writer\attempt-1\status.json`
  and `calls.jsonl` (calls 11, 15, 17, 19 have no tool call; each came after a refused save).
- Cause: `nextop/runtime/react.py:271` (`nudges = 0` once per run, never reset after a tool call) and `:333-335` (the
  failure reason).
- Suggested fix: count text-only answers in a row (reset after any tool call), and when the work stops on nudges after
  refused saves, add the refusal count and the last problems to the reason (as the check_limits failure at `:388` does).

### New: a save that is the same as the refused one gets the same answer, with no word that nothing changed (low)
- Happened (writer): saves 6 and 7, 10 and 12, 13 and 14 were the same as the save just refused; each got the same
  problem list, and the 10 refusals ran out.
- Evidence: scratchpad `phase10ko\realrun\t05_failed_shift\runs\20261126-235350-f583\blocks\writer\attempt-1\tools.jsonl`
  (`save_output` arguments of those calls are equal).
- Cause: `nextop/runtime/react.py:385-397` (the refusal path sends `not_saved` + problems only).
- Suggested fix: when a save equals the previous refused save, say so in the answer ("this save is the same as the one
  refused before: change the fields named below"), so the model does not spend its refusals on repeats.

## nextop 0.4.0.dev7 (branch fs-graph, F1-F6 fixed, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev7 in a fresh venv (nextop imported from the installed `.pyd`, version
0.4.0.dev7, no source on the path): `nextop check` OK, `22 passed`, three real runs with gpt-5.4-mini on the paper,
basic theme (evidence in scratchpad `phase11ko\realrun`).

- `parts/splitter/paragraphs.py` is the new example (F2) and `pdf_text` drops page numbers and running heads (F3): in
  the classification report no text part is a page number any more; the only part under 15 characters is `#33`
  "6 Results" (a heading-only section, 11 characters); the first part's title is its first words ("Provided proper
  attribution is provided, Google hereby") instead of "(no title)". Table parts give `columns` + `rows` (F4); the
  report's tables keep their header row and row counts (tests pass unchanged).
- Run 3 (`t05`): passed. 9 model calls (planner 2, writer 7), 164,852 tokens, 56.1 s; 12 slides, previews and mail
  OK; 4 writer saves (3 refused: bullets citing paragraphs outside the slide's parts, one quote not in the paragraph),
  every quote in the final deck found in its paragraph (dev6 passing run: 5 calls, 68,984 tokens, 41.3 s).
- Run 1 (`t05_failed_parts`, writer stopped after 10 refused saves, 424,011 tokens): the planner gave the Table 1
  slide (layer complexity) the part `#14` (3.2.1 Scaled Dot-Product Attention) instead of `#23`/`#24` (4 Why
  Self-Attention, the section that discusses Table 1), so the writer could not cite the paragraphs it needed; it also
  put bullets on a section slide. Tutorial task problem (planner part choice), not platform.
- Run 2 (`t05_failed_shift`, stopped after 10 refused saves, 515,465 tokens): the writer's content was shifted by one
  slide from slide 6 on (each `no` present 1-12, but slide 6 had the section slide's empty bullets and slide 7 the
  table slide's bullets). The `no` field from phase 10 catches a missing number, not shifted content. Tutorial task
  problem (one save for 12 slides), not platform.
- F5 (nudges in a row) and F6 (unchanged save) were not met: no run ended on text-only answers, and no save repeated
  the refused one.
- No new platform problem.

## Writer reliability: one slide per conversation (2026-11-27, nextop 0.4.0.dev7) - handled in the tutorial

The writer stops of phases 10 and 11 (`t05_failed_shift`, `t05_failed_nine`, `t05_failed_parts`, and the two dev7
failures above) are **handled**. They were tutorial task problems, not platform problems: one save held all 12 slides,
so one wrong slide refused all of them and the model rewrote everything; and a planner mistake (the Table 1 slide on
`#14`) reached the writer, who cannot change the outline.

- Why it showed up in 0.4.0 and not (visibly) in 0.3.x: 0.4.0 made bullets cite paragraph addresses inside the
  slide's own sections (0.3.x accepted a section address), and the new paragraph splitter plus page-break handling cut
  one section into several pieces (for example `#35`, `#36`, `#38`). Both are intended changes, but together they made
  the one-save-for-12-slides design fail much more often (dev5: sample failed; dev6: 3 failures before a pass; dev7: 2
  failures before a pass). How many 0.3.x runs failed is not recorded; the README only kept successful runs.
- The flow is now `intake -> classify -> planner -> split -> writer (one copy per slide) -> gather -> deliver`. The
  split function `functions/split_slides.py` (`KIND = "split"`, terminal `slide`) cuts the outline into one piece per
  slide; each writer copy writes and saves one slide with its own checks; a refused slide is redone alone; `gather`
  gives the slides back in outline order. Platform features used as documented (manual, "Parallel sections: split and
  gather"); nothing was worked around.
- The planner's check refuses a table or figure slide whose parts do not include one of the text parts that talk about
  it (`report.tables[].text_parts`, found by `classify`). A slide that names one piece of a section cut at a page break,
  table or figure gets the whole section (`report.sections[].pieces`, `_deck.whole_sections`). A first version refused
  the planner until it named every piece; in run 2 the planner failed to fix that one point 7 saves in a row, so the
  program now adds the pieces.
- Short documents get one section (`_deck.amounts`): the 2-page sample now passes (the earlier "Notes" item).
- Runs (gpt-5.4-mini, scratchpad `t05split`): paper, basic theme, 5 of 5 passed (the last 3 on the final code: 31,
  31, 36 calls; 162,155 / 133,814 / 163,833 tokens; 45.4 / 34.2 / 36.1 s); sample report, dark theme, passed (13
  calls, 39,946 tokens, 12.2 s). Before the one-section change the sample stopped in the planner after 10 refused
  saves (`t05_sample_failed`).
- No new platform problem was found. Each copy's records are in `runs/<id>/blocks/writer@<n>/`, and `cost.json` lists
  the copies one by one as documented.
- Checks: `nextop check` OK (`OK: pdf to ppt (workers 2, tools 0, flows 1, file servers 1)`), tests `29 passed`
  (compiled wheel 0.4.0.dev7 in a venv).

## nextop 0.5.0 (v0.5.0판, 2026-12-06)

0.5.0 빌드로 확인했습니다. `nextop check`는 OK입니다. 이 튜토리얼에서 달라진 것:

- `project.json` `defaults`의 `max_calls`가 이제 적용됩니다(0.4.0은 모든 직원에게 40번을 주었습니다). 이 튜토리얼의 한도는 20번이고, 실제 실행은 한도 안에서 끝났습니다.
- `{env:NAME}`으로 읽고 `"secrets"`에 적은 값은 기록과 콘솔에 `<hidden>`으로 나옵니다. 숨기지 않은 `{env:}` 값은 `nextop check`가 해당 필드를 짚어 경고합니다.
- `nextop run`이 `run <id>: done` 뒤에(시작에 실패했을 때도) `records: <실행 폴더>` 줄을 보여 줍니다.
- LLM 서버 주소를 `.env`에서 읽습니다. `project.json`의 `"base_url": "{env:LLM_BASE_URL}"`와 `.env.example`의 `LLM_BASE_URL=https://api.openai.com/v1`로, nextop 0.5.0이 만드는 새 프로젝트와 같습니다.

## 뜻 검사는 이 튜토리얼의 코드입니다 (2026-12-06)

- 글머리표의 인용은 이제 새롬이 자기 말로 써도 됩니다. 작성 담당 `checks.py`는 먼저 프로그램 검사(개수, 주소, 한자, 괄호, 글꼴에 없는 글자, 상자 맞춤)를 하고, 그다음 직접 코딩한 뜻 검사(`functions/_meaning.py`)를 합니다. 인용한 문단을 `sources.text(address)`로 읽고, 슬라이드 한 장의 모든 인용(두 단 비교의 것까지)을 chat-completions 호출 한 번으로 "인용이 그 문단과 같은 말을 하는가"만 묻습니다. 다른 인용은 필드와 이유와 함께 돌려보냅니다.
- 발표자 메모의 인용은 따옴표 없이 "문단 요지:" 뒤에 나옵니다. 논문의 원문 그대로로 읽히지 않게 하려는 것입니다.
- 이 위의 기록에서 인용을 글자 그대로 비교하던 검사에 관한 내용은 지난 기록입니다.
- 플랫폼은 `checks.py` 자리와 `sources`만 줍니다. 모델 호출은 튜토리얼 안의 표준 라이브러리 코드라서 플랫폼이 기록하지 않습니다. 그 토큰은 실행 기록에 없고, `llm_checker_model`도 적용되지 않습니다(검사는 `worker.json`의 작성 담당 모델을 씁니다).
- 호출이 실패하면 검사가 한 줄 이유와 함께 오류를 냅니다. 플랫폼은 `checks.py`가 낸 오류를 저장 거절의 검사기 오류로 알리므로, 작성 담당이 돌려보내지고 거절 한도에 닿으면 실행이 멈춥니다.

## nextop 0.5.0, 파일 서버 권한 재설계 판 (브랜치 naw-fixes-0.4.1, 2026-12-07)

영어판(`../../en/tutorial_05_pdf_to_ppt/PLATFORM_ISSUES.md`, 2026-12-07)의 고침을 옮겼습니다. 컴파일 휠 `nextop-0.4.1-cp311-cp311-win_amd64.whl`을 `setup.bat`으로 새 `.venv`에 설치(nextop은 설치된 `.pyd`에서 읽힘), `nextop check` OK, 그다음 논문으로 gpt-5.4-mini 실제 실행 3번(기본 테마).

옮긴 것:
- `functions/_meaning.py`: 영어판과 같은 파일. (인용, 문단) 쌍마다 참 거짓 하나를 쌍 순서대로 받습니다(`{"same": [...], "reasons": [...]}`).
- 작성 담당 `worker.json`: 글머리표 필드 순서를 `source`, `quote`, `text`로. quote는 get이 준 문단 글에서 글머리표의 근거가 되는 요점 하나, text는 quote가 말하는 것만.
- 작성 담당 `mission.md`: 문단을 고르고, 요점 하나를 뽑고, 그다음 문장. 수식이나 기호로 깨진 글을 근거로 삼지 않음. 구역 표지는 covers에서 번호 없이 이름 짓기.
- 작성 담당 `checks.py`: 표지 부제가 문서 제목과 같은 단어면 돌려보냄(프로그램 검사) + RULES 한 줄.
- 구성 담당 `mission.md`: 표의 행은 이 슬라이드의 topic이 말하는 것을 보여 주는 행.
- `requirements.txt`: lxml 6.2.1 고정.

이 판에서만 더 고친 것: 작성 담당 `mission.md`의 구역 이름 예시("모델 구조")를 뺐습니다. 실행 1에서 둘째 구역(번역 결과와 모델 변형을 다룸)의 이름이 예시 그대로 "모델 구조"로 저장됐습니다. 영어판 mission에도 같은 예시("Model architecture")가 있습니다.

### 실행 (gpt-5.4-mini, scratch 복사본, 2026-12-07)
1. done, 모델 호출 32번, 167,017 토큰, 38.7초. 슬라이드 5의 글머리표가 "쿼리와 모든 키의 내적을 d_k로 나눈 뒤"로 논문(√d_k)과 다름(아래). 둘째 구역 이름이 예시 복사("모델 구조").
2. failed: `writer@6`이 `fs://pdf/001#14.1`의 인용으로 10번 거절되어 멈춤. 50번, 303,643 토큰, 64.6초.
3. done, 37번(구성 4, 작성 1~4), 201,828 토큰, 43.2초. 12장, 레이아웃 7가지(두 단 비교 없음), `.pptx`, PNG 12장, 모음 그림, `outbox/` 메일. `#14.1`은 입력(쿼리, 키, 값)만 인용해 거절 없음. 표 2는 topic대로 기본 Transformer 행을 보여 줌. `render_deck.py ... dark`도 됨. 남은 것: 둘째 구역 이름 "자기어텐션의 장점과 실험 결과"의 앞부분은 covers가 아니라 topic에서 옴. "트랜스포머"와 "Transformer"가 슬라이드마다 섞임(대화가 슬라이드마다 따로라 맞춰지지 않음). 상자를 넘는 글, 한자, 괄호 겹쳐 쓰기는 없음.

### `#14.1`(3.2.1 Scaled Dot-Product Attention)과 뜻 검사 (튜토리얼 쪽, 해결 안 됨)
- PDF 읽기에서 √가 "a√nd values ... divide each by d_k"처럼 다른 단어 안에 들어갑니다(알려진 한계, 쫓지 않음). 뜻 검사 모델은 같은 깨진 글을 저장마다 다르게 읽습니다: "d_k로 나눈다"는 "문단은 √d_k"라며, "√d_k로 나눈다"는 "문단은 d_k"라며 돌려보냅니다. 새롬이 그 점을 인용하면 맞출 수 있는 답이 없어 거절 한도(10번)까지 가거나(실행 2), 마지막에 통과한 쪽("d_k")이 화면에 남습니다(실행 1).
- 실행 1에서 처음 거절은 수식 없는 좁은 인용("내적으로 가중치를 만든다")이었는데, 이유가 "나누기가 빠졌다"였습니다. 거절 이유가 √d_k를 말하니 새롬이 수식을 넣고, 그다음부터 뒤집힙니다. mission의 "깨진 글을 근거로 삼지 않음" 규칙만으로는 막지 못했습니다(영어판은 실행 3, 4에서 통과, 이 판은 3번 중 2번 이 점에 걸림).
- 구조적 원인은 튜토리얼의 뜻 검사(`functions/_meaning.py`, 세 판 공통 코드)가 모호한 원문을 두고 모델 판정을 하므로 고정점이 없다는 것입니다. 고치려면 세 판을 함께 바꿔야 해서 이 판에서만 바꾸지 않았습니다(남은 결정).

## 뜻 검사: 이유 먼저, 세 번째 판정 (2026-12-07, 두 번째 수정)

같은 컴파일 wheel(`nextop-0.4.1-cp311-cp311-win_amd64.whl`, naw-fixes-0.4.1), `setup.bat`으로 새로 만든 `.venv`, 설치된 `.pyd`에서 nextop을 읽음, `nextop check` OK. 새 플랫폼 문제는 없습니다.

- `functions/_meaning.py`(영어판, 일본어판과 같은 파일): 모델이 (인용, 문단) 쌍마다, 쌍의 순서대로, 이유를 먼저 쓰고 판정을 나중에 씁니다: `{"pairs": [{"reason": "...", "verdict": "same" | "differs" | "unreadable"}, ...]}`. 전에는 판정이 먼저였고(`{"same": [...], "reasons": [...]}`) 이유가 판정과 어긋나는 답이 있었습니다.
- 판단 불가(`unreadable`): 인용이 기대는 문단의 부분이 PDF를 읽을 때 깨져서 글만으로는 인용이 맞는지 알 수 없음. 모델이 글을 보고 정합니다(프롬프트는 PDF 리더가 수식을 어떻게 깨뜨리는지만 말하고, 기호 목록은 없습니다). 이 인용은 거절하지 않습니다. 모든 판정은 `meaning_checks/`에 기록되고(인용한 주소와 인용마다 파일 하나, 가장 새 판정이 남음, `.gitignore`에 있음), `_deck.compose`가 그 글머리표에 표시를 하고, 발표자 메모에 "뜻 검사 안 함: PDF에서 읽은 원문 문단의 글이 깨져 있어 ..." 줄이 붙고, 전달(`deliver`)이 몇 개이고 어느 슬라이드인지 출력합니다(`console.log`). 저장마다 호출 한 번, 표준 라이브러리 `urllib`, 쌍마다 세 판정 중 하나를 주지 않는 답이면 `MeaningCheckError`는 그대로입니다.
- 프롬프트는 문단의 요점 하나만 말하는 인용도 같은 뜻이라고 말합니다(새롬의 인용은 글머리표에 필요한 것만 담습니다).
- 판단 불가 경로를 gpt-5.4-mini로 직접 확인: 수식이 눈에 띄게 깨진 지어낸 문단에서 판정 `unreadable`, `not_judged`가 이유를 돌려주고, 발표자 메모 줄이 나왔습니다. 다른 두 쌍은 `same`, `differs`로 맞게 나왔습니다.

### 실행 (gpt-5.4-mini, scratch 복사본 `ko_tutorial_05_pdf_to_ppt_fix2`)
1. `20261207-110944-b7d0`: 완료, 호출 24번, 126,786 토큰, 30.9초. 구성 담당 저장 3번, 작성은 12장 모두 첫 저장에 통과(뜻 검사 거절 없음). 슬라이드 5에 "쿼리와 키의 내적을 d_k로 나눈 뒤 softmax를 적용한다"(논문은 √d_k).
2. `20261207-111122-5099`: 완료, 호출 25번, 122,928 토큰, 33.3초. 구성 담당 저장 2번, 작성은 모두 첫 저장에 통과. 슬라이드 6은 "쿼리와 키의 내적을 나눈 뒤 소프트맥스로 가중치를 구한다"(무엇으로 나누는지 빠짐), 메모의 요지는 "키 차원으로 나누고". 첫 구역 이름 "트랜스포머의 첫 등장"은 구조를 다루는 슬라이드들과 잘 맞지 않습니다. 용어가 슬라이드마다 섞입니다("자기 주의", "self-attention"). 상자를 넘는 글, 한자, 괄호 겹쳐 쓰기는 없음.

### `#14.1`은 여전히 "d_k로 나눈다"로 읽힘 (튜토리얼 쪽, 남은 문제)
- 두 실행 모두 뜻 검사는 `#14.1`에 `same`이나 `differs`를 주었고 `unreadable`은 한 번도 없었습니다. PDF 리더의 글은 "... keys of dimension d_k, a√nd values ... divide each by d_k ..."이고, gpt-5.4-mini는 "divide each by d_k"를 문단의 주장으로 읽습니다. 프롬프트 표현을 여러 가지로 바꾸고 reasoning effort low, medium으로 시험해도 "a√nd"의 √는 수식의 일부가 아니라고 답했습니다. 이유를 먼저 쓰게 한 뒤로 읽기는 매번 같아서(전에는 d_k와 √d_k 사이를 오감) 같은 슬라이드를 계속 돌려보내는 일은 없어졌지만, 글자 그대로의 읽기가 슬라이드나 메모에 들어갑니다.
- 고칠 곳은 이 튜토리얼의 검사 밖입니다: PDF 리더가 수식을 살려 읽는 것(플랫폼의 리더 부품), 또는 뜻 검사에 더 강한 모델. 여기서는 하지 않았습니다.
