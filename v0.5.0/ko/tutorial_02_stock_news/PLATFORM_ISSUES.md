# Platform issues found while building tutorial 2

Found with the platform checkout on branch naw-steps (nextop 0.3.0, not published yet). Nothing was worked around by changing the platform.

## 1. The published "nextop 0.2.0" wheel has none of the features this tutorial uses (blocker for readers until 0.3.0 is released)
- Tried: `python -c "import nextop.parts"` with the PyPI wheel (Python 3.11, no PYTHONPATH).
- Happened: `ModuleNotFoundError: No module named 'nextop.parts'`. The parts package, upload `tags` and the `for_each` step exist only on the branch.
- Expected: a release that has them before the tutorial goes on the homepage (README says "nextop 0.3.0 이상").
- Reproduce: the line above.
- Tutorial impact: high until release. The tests fall back to the platform checkout (`NEXTOP_SRC`) for our own development, same as tutorial 1.

## 2. A tool cannot ask a persistent file server what it already holds (dedupe by page address)
- Tried: dedupe news by page address across runs. A tool (`tools/news_search.py`) has `ctx` with `project`, `files_dir`, `run_id`, `block`, and no file server access.
- Happened: the tool reads `file_servers/news/store/items/*.json` and the article files directly. That depends on the store's folder layout, which the guides tell nobody to touch ("do not edit by hand").
- Expected: a supported way to ask "is this `source` already stored?" (a tool helper, or an upload that merges items with the same `source`). Today the store treats the same content under the same title as one item; a page seen again with other words is a new item.
- Reproduce: store an item with `source` X, run a tool that needs to know X is there.
- Tutorial impact: medium. The tool is read-only on the store and the tests cover it, but a layout change would break it silently (every article would look new).

## 3. Replacing a helper module in a test does not reach tools (low)
- Tried: `monkeypatch.setattr(functions._news, "tavily_search", fake)` before `load_project`, and after it.
- Happened: the real search ran (HTTP 401). `load_project` drops the project's imported modules and imports them again for each tool, so the tool holds its own copy of the helper. This is described in the guides (2026-11-24 note) but easy to miss.
- Expected: nothing to fix; a test hint would help ("fake the outside service, not the module").
- Tutorial impact: low. The tests run a small local HTTP server and point `TAVILY_URL` at it, which also tests the real request and answer handling.

## 4. `nextop resume --from <block>` after a share line changed gives the function nothing, without a word (low)
- Tried: added a share line `analyst -> mail_outlook` (the function has `FILES_IN = True`), then `nextop resume <run> --from mail_outlook`.
- Happened: the run finished; `inputs["files/news"]` was empty, so the mail named every article "not found". The analyst had ended before the share line existed, so it never handed its files on. `--from analyst` fixed it.
- Expected: a warning that a share line's sender already ended, or the share being made again on resume.
- Tutorial impact: low (only when editing a finished run).

## 5. A cited address may be a part address (`fs://news/003#p1`); functions must cut it themselves (low)
- Happened: the model often cites `fs://news/001#p3` (the map lists parts). The platform accepts it, but a function that wants the article behind it has to split on `#`.
- Expected: a helper such as `nextop.file_server.base_address()` (or the file record lookup accepting a part address).
- Tutorial impact: low. `functions/mail_outlook.py` does `address.split("#")[0]`.

## Fixed on branch naw-steps
- Issue 2 (tool cannot ask a file server): fixed in 9a63576 (ctx["file_servers"][name].exists_source(url) and more, read-only, same read rule as the worker).
- Issue 3 (helper module replaced in a test): fixed in 9a63576 (unchanged helpers keep identity across load_project).
- Issue 4 (resume --from after a share line changed): fixed in 9a63576 (ended senders share with the new receiver; event share_lines_changed).
- Issue 5 (part address): fixed in 9a63576 (nextop.file_server.record_address; sources.text accepts #p3, #P3, spaces).
- Issue 1 (PyPI 0.2.0): left to the release.

The tutorial now uses these fixes (verified on 9a63576): `tools/news_search.py` asks `ctx["file_servers"]["news"].sources()`, `functions/mail_outlook.py` uses `record_address`, the store-reading helpers and the part-address cutting are gone. No new platform problem found in the real run (2026-11-25).

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)

The tutorial now uses a file server with one type folder (`types/articles/type.json`: md, the example `paragraphs`
splitter copied to `parts/splitter/paragraphs.py`, `first_sentence` map) and the common tools (`upload`, `query`,
`get`). A reason cites one article paragraph (`fs://news/003#1.2`); the program copies that paragraph into the mail
(the worker no longer types a quote), and `checks.py` checks that the address is one body paragraph the worker may read.
Issue 5 above (part addresses) is now the normal case: `normalize_address` / `record_address` and the `parts` of
FILES_IN rows (fs-graph `ba54649`) give the paragraph text to the mail function. Checked with the compiled wheel in a
fresh venv: `nextop check` OK, tests pass, one real run with Tavily and gpt-5.4-mini (run `20261126-224308-b154`:
20 model calls, 72,621 tokens, 54.8 s; the 0.3.0 run had 24 calls, 126,067 tokens, about 102 s).

### 6. A `for_each` conversation can write the items of the other conversations (high)
- Happened: in the judge conversation for SpaceX (the last item), the analyst saved `outlook.items` for all four
  companies. The final output holds 7 items (Samsung, SK hynix and NVIDIA twice); the mail took the last copy of each, so
  the earlier per-company judgments (their own articles opened and read) were replaced by thin ones written in the
  SpaceX conversation.
- Evidence: scratchpad `phase9\realrun\t02\runs\20261126-224308-b154\blocks\analyst\attempt-1\output.json`
  (7 items) and `tools.jsonl` (the last `save_output`, step judge, item SpaceX in `steps.jsonl`).
- Cause: `nextop/steps.py` `focus_widen` (about line 562-590): `mine` takes every item of the narrowed save; only the old
  items whose key is in the focus item's values are dropped, so items of other keys are added again.
- Suggested fix: in a for_each conversation a save may only hold items whose key is one of the focus item's values;
  refuse the others with a sentence the worker can act on ("this conversation is about SpaceX; save only its item").

### 7. `get` gives paragraph text without addresses, or addresses without text (medium)
- Happened: with the paragraph splitter an article is one section `#1` with paragraphs `#1.1 ...`. `get fs://news/001`
  answers one card (`#1`); `get fs://news/001#1` answers the paragraph cards without text (4 paragraphs > 3); a short
  article (3 leaves or fewer) comes as one text with no paragraph addresses. The worker cannot see a paragraph's text
  and its address together except through `query` or by opening every paragraph. In the real run the analyst guessed
  `fs://news/001#2`, `#3`, `#4` after the cards (refused, see 8).
- Evidence: `tools.jsonl` of the run above (steps scan and judge); the program-side test in scratchpad `phase9\exp\t02_get.py`.
- Cause: `nextop/file_server/typed.py` `_open_typed` (about line 213-226): the leaf count (`LONG_TEXT_PARTS` = 3,
  `nextop/file_server/__init__.py:151`) decides between cards and the joined text; the joined text drops the leaf
  addresses; a node with a single child answers that child's card.
- Suggested fix: decide by the length of the text (not the number of leaves), and when the text is given, give it as
  its leaves `[{"address", "text"}]`; a node with one child opens the child.

### 8. A part address that does not exist is answered as "not a file I own" (low)
- Happened: `get fs://news/001#2` (no such part; the unit is readable) answered "'fs://news/001#2'는 내가 소유한 파일이
  아닙니다. 입력에 적힌 파일만 읽을 수 있습니다." The worker cannot tell a wrong part from a missing right.
- Cause: `nextop/file_server/typed.py:206-209`: `node_at` gives None for a missing part of a readable unit too, and the
  answer is `file_server_no_access`.
- Suggested fix: when the unit is readable, say the part does not exist and name its top parts (nothing leaks).

### 9. A test that hands its own adapters gets no default index, and no `query` tool, silently (low)
- Happened: the tutorial tests call `run_flow(..., adapters={"llm": ...})`; the analyst had no `query` tool
  ("'query' 도구는 없습니다"), although `nextop run` gives it (the default `bm25` index part is added only when the adapters
  are built from project.json).
- Cause: `nextop/runtime/flow.py:139` and `:771` use the given adapters as they are; `_index_parts` runs only inside
  `build_adapters` (`flow.py:105`).
- Suggested fix: add the index parts to given adapters too (a part, not an adapter), or `nextop check` / the run says
  which file server has no index. The tests now name `{"index": {"bm25": make_index("bm25", ROOT)}}` (`tests/conftest.py`).

### Notes (tutorial changes from the real run, not platform problems)
- The collector copied one long file path wrong (a part of the scratch folder name was dropped) and that article was
  refused. `news_search` now returns the file name only; `upload` finds a relative name in the block's files folder.
- `query` with a Korean question found no paragraph in an English article (bm25 matches words). The mission now says
  to ask in the article's language.
- Articles written on Windows have `\r\n` line ends; the paragraph check first missed a whole section (`#1`) because
  its blank-line rule did not allow `\r`. Fixed in `checks.py` (and a test with `\r\n`).

## nextop 0.4.0.dev6 (branch fs-graph `044087f`, R1-R8 fixed, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev6 in a fresh venv (nextop imported from the installed `.pyd`, no source on the path): `nextop check` OK, tests pass, one real run with gpt-5.4-mini (evidence in scratchpad `phase10ko`).

- 6 (`for_each` writes other items): fixed in `4152c31` (R1), confirmed live. In the Samsung and SK hynix
  conversations the analyst first saved all four companies; the save was refused with "이 대화는 삼성전자만 다룹니다. 그 몫만
  저장하세요. 받지 않음 (저마다 자기 대화가 있습니다): outlook.items: SK하이닉스; ..." and the next save held only that company.
  The output has 4 items, one per company, each with its own 2 reasons and paragraphs (run `20261127-000558-4555`,
  `blocks\analyst\attempt-1\output.json`, `tools.jsonl`).
- 7 (`get` text without addresses): fixed in `ccf42ab` (R3), confirmed: `get fs://news/002` answers `parts` with every
  paragraph's address and text (the article's single section is opened for it). The mission now says so.
- 8 (missing part answered as "not mine"): fixed in `ccf42ab` (R5); no missing part address was used in this run.
- 9 (given adapters without index): fixed in `9f2c9c3` (R6); `tests/conftest.py` no longer names the index; `19 passed`.
- Run: 24 model calls (collector 3, analyst 21), 93,452 tokens, 59.7 s; mail sent; reasons carry program-attached
  paragraphs (README sample replaced with this mail).
- Tutorial change (not platform): Tavily now also returns company profile pages (`https://tavily.com/knowledge/company/...`,
  no date). In the first run of the day the collector uploaded them for NVIDIA and SpaceX (and an unrelated "SPCX Pvt.
  Ltd." profile), and the mail cited profile lines as reasons (scratchpad `phase10ko\realrun\t02_profiles`). `tavily.com`
  is now in `stocks.json` `search.exclude_domains` (sent to Tavily and filtered again by `news_search`).
- Tutorial notes: one article's paragraph holds the site's menu text (the search result content has no blank lines);
  Samsung's two reasons cite the same paragraph (the mission asks for different paragraphs; not checked).
- No new platform problem.

## nextop 0.4.0.dev7 (branch fs-graph, F1-F6 fixed, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev7 in a fresh venv (nextop imported from the installed `.pyd`, version
0.4.0.dev7, no source on the path): `nextop check` OK, `19 passed`, one real run with gpt-5.4-mini and Tavily
(`tavily.com` excluded as before; evidence in scratchpad `phase11ko\realrun\t02`).

- `parts/splitter/paragraphs.py` is the new example (F2): a block over 800 characters is cut at sentence ends into
  paragraphs of about 400 characters, a fragment under 15 characters that ends no sentence joins its neighbour, a "#"
  line over 200 characters is text. On this run's 4 articles: 38 paragraphs, longest 718 characters, none over 800, none
  under 15 (the old splitter on the same files: 40 paragraphs, longest 1,218, one over 800, 3 under 15). On the dev6
  run's articles: longest 1,218 -> 718. The article's first paragraph `#1.1` is still the date and address lines, so
  the paragraph addresses in the tests, mission and checks did not change.
- Run: 26 model calls (collector 4, analyst 22), 98,961 tokens, 61.5 s (dev6: 24, 93,452, 59.7 s); 4 of 9 analyst
  saves refused (another company's part once, 3 reasons for a "thin" company 3 times); mail sent (README sample
  replaced with this mail). Each reason cites a body paragraph of a few sentences; the Samsung paragraph still starts
  with one line of the site's menu (no sentence end between the menu and the article's first sentence).
- Tutorial notes: Samsung's and NVIDIA's two reasons each cite the same paragraph (the mission asks for different
  paragraphs; not checked).
- No new platform problem.

## nextop 0.5.0 (v0.5.0판, 2026-12-06)

0.5.0 빌드로 확인했습니다. `nextop check`는 OK입니다. 이 튜토리얼에서 달라진 것:

- `project.json` `defaults`의 `max_calls`가 이제 적용됩니다(0.4.0은 모든 직원에게 40번을 주었습니다). 이 튜토리얼의 한도는 14번이고, 실제 실행은 한도 안에서 끝났습니다.
- `{env:NAME}`으로 읽고 `"secrets"`에 적은 값은 기록과 콘솔에 `<hidden>`으로 나옵니다. 숨기지 않은 `{env:}` 값은 `nextop check`가 해당 필드를 짚어 경고합니다.
- `nextop run`이 `run <id>: done` 뒤에(시작에 실패했을 때도) `records: <실행 폴더>` 줄을 보여 줍니다.
- LLM 서버 주소를 `.env`에서 읽습니다. `project.json`의 `"base_url": "{env:LLM_BASE_URL}"`와 `.env.example`의 `LLM_BASE_URL=https://api.openai.com/v1`로, nextop 0.5.0이 만드는 새 프로젝트와 같습니다.
- 튜토리얼 수정(플랫폼이 아니라 튜토리얼의 버그이며 v0.4.0에도 있었습니다): 분석가 검사(`workers/analyst/checks.py`의 `paragraph_errors`)가 문단 하나뿐인 섹션의 주소를 거부했습니다. 문단 나누개는 그런 섹션에 자식을 두지 않고 그 글이 제목 줄로 시작하는데, 검사가 이를 빈 줄로 나뉜 섹션으로 보았기 때문입니다. 이제 검사는 빈 줄 검사와 날짜/주소 검사 전에 제목 줄(길이 200자 이하의 `#` 줄, 나누개와 같은 규칙)을 뺍니다. 짧은 유료 기사는 전에는 인용할 수 없어 분석가가 호출 한도를 다 썼습니다.
- 메일의 인용 문단도 같은 방식으로 제목 줄을 뺍니다(`functions/mail_outlook.py`).

## nextop 0.5.0 다시 (브랜치 naw-fixes-0.4.1 컴파일 휠, 영어판 2026-12-07 수정 옮기기, 2026-12-07)

사용자처럼 확인했습니다: 튜토리얼을 `.venv`, runs, 저장소 없이 복사하고 `setup.bat <휠>`(설치된 `.pyd`의 nextop 0.5.0), `nextop check` OK(경고 없음), OpenAI gpt-5.4-mini와 Tavily로 실제 실행 4번, 메일은 `outbox/`에 저장(SMTP 없음).

| 실행 | 시작할 때 저장소 | 모델 호출 | 토큰 | 시간 | 결과 |
|---|---|---|---|---|---|
| 20261207-100305-09c4 | 빈 저장소 | 30 (한결 3, 다온 27) | 129,893 | 70.5초 | 실패: SK하이닉스 대화가 같은 문단을 두 이유에 쓰다가 5번 돌려보내지고 호출 14번을 다 씀 (아래 수정: 검사 문장을 한국어로) |
| 20261207-100645-8484 | 빈 저장소 (수정 뒤) | 30 (한결 3, 다온 27) | 134,439 | 71.5초 | 성공: 기사 4건, README 예시 메일 |
| 20261207-100840-9279 | 앞 실행의 기사 4건 | 30 (한결 6, 다온 24) | 119,943 | 57.5초 | 성공: `skipped_known` 2, 새 기사 4건, 같은 기사 두 번 저장 없음. 다만 한결이 저장된 카드를 수집 결과에 적지 않음 (아래 남은 점 1) |
| 20261207-101734-09f0 | 앞 실행들의 기사 8건 (임무 한 줄 추가 뒤) | 30 (한결 3, 다온 27) | 175,743 | 71.6초 | 성공: `skipped_known` 5, 새 기사 9건, 저장된 출처 17개 모두 다름. 같은 문단 검사는 걸리지 않음. 이번에도 한결이 저장된 카드를 적지 않아 SK하이닉스가 none (남은 점 1) |

직원이 받은 도구(`runs/<id>/file_servers/news/tools.json`): 한결 `upload`, 다온 `get`, `list`, `query`, `grep`. 영어판과 같습니다.

### 영어판에서 옮긴 것
- `tools/news_search.py`: 본문이 200자보다 짧은 페이지는 뺍니다(`MIN_TEXT`, "Access Denied" 같은 차단 페이지). 한국어판에는 `include_domains`가 없어서(한국어와 영어 뉴스를 함께 찾음) 그 부분은 옮기지 않았습니다.
- `workers/analyst/checks.py`: 제목 줄만 있는 부분은 본문 문단이 아님, 한 회사의 두 이유가 같은 문단을 쓰지 않음. `workers/analyst/worker.json`: `outlook.items` 설명을 "이 대화가 다루는 회사 하나의 항목만 쓰세요(회사마다 대화가 따로 있습니다)."로.
- `file_servers/news/file_server.json`: 접근 표(`collector`: read all, write, `"model": ["upload"]`; `analyst`, `mail_outlook`: read all)와 공유 선 하나 `collector -> analyst, mail_outlook`. `functions/mail_outlook.py`의 `FILES_IN` 주석.
- `workers/collector`: `coverage.items[].articles`(그 회사의 저장된 기사 주소)와 그것을 `sources.text`로 검사하는 `checks.py`(저장된 기사 전체인가, 두 번 쓰지 않았는가, 상태가 개수에 맞는가). 임무 4단계와 항목 쓰는 법, 수집 결과의 설명(이제 한국어)도 같게 바꿨습니다.
- README: 예시 메일(실행 2), 도구 수, 시간과 비용, 접근 표, 두 번째 실행, `for_each` 대화의 도구는 여전히 모든 기사에 닿는다는 점.

### 한국어판에서 더 고친 것
- `workers/analyst/checks.py`, `workers/collector/checks.py`: 검사 규칙(`RULES`)과 돌려보내는 문장을 한국어로 바꿨습니다(직원이 읽는 글은 판의 언어로; 일본어판은 이미 일본어). 실행 1에서 영어 문장 `two reasons cite ...; ... (with fewer paragraphs, write fewer reasons)`을 받은 모델이 5번 모두 같은 문단 두 개를 다시 냈습니다. 같은 문장에 이 회사의 이유 개수 범위(`이 회사는 1~2개`)를 넣어, 이유를 줄여도 되는지 프로그램이 아는 값을 알려 줍니다. 실행 3에서는 같은 검사가 3번 돌려보낸 뒤 통과했습니다.
- `workers/analyst/mission.md`의 reasons[] 줄에 "한 문단은 이유 하나의 근거입니다. 한 문단에 쓰고 싶은 사실이 둘이면 이유 하나로 묶습니다."를 더했습니다. 검사(같은 문단 두 번 금지)가 가리키는 행동을 임무가 말하지 않았습니다("같은 기사를 두 번 쓰려면 서로 다른 문단을 고릅니다"만 있었음). 모델은 한 문단의 두 사실을 두 이유로 쓰고, 돌려보내져도 같은 두 이유를 다시 냈습니다(실행 1, 일본어판 실행 2에서 한도 14번을 다 씀). 실행 4와 일본어판 실행 3에서는 이 검사가 걸리지 않았습니다. 영어판 임무에는 이 줄이 없습니다.

### 확인한 것
- 언어 섞임 없음: 실행 2와 3 메일의 흐름 문장과 이유 문장에 한자, 일본 글자가 없습니다(근거 문단은 기사 원문이라 영어 기사는 영어).
- 저장된 출처 8개가 모두 다릅니다(중복 저장 없음). 한결은 저장된 기사를 열지 않았습니다(도구가 `upload`뿐).

### 남은 점 (플랫폼 문제가 아님)
1. 두 번째 실행(실행 3)에서 한결이 입력의 저장된 카드(001 삼성전자, 002-003 SK하이닉스, 004 NVIDIA)를 수집 결과의 articles에 적지 않았습니다. 그래서 삼성전자의 상태가 none이 되어 다온이 근거 없이 보합으로 썼습니다. 실행 4에서도 저장된 카드 8건을 하나도 적지 않아 SK하이닉스(저장 4건, `skipped_known` 3)가 none이 됐습니다. 일본어판에서는 두 번 중 한 번 모두 빠졌고 한 번은 모두 적었습니다. 영어판의 두 번째 실행에서도 저장된 NVIDIA 기사 하나가 빠졌습니다. 검사는 적힌 주소만 보고 빠진 주소는 모릅니다. 저장된 기사의 개수는 프로그램이 아는 값이므로, 예를 들어 `news_search`가 결과에 그 회사의 저장된 기사 주소를 함께 돌려주면 한결이 올리기 결과처럼 도구 결과에서 고를 수 있습니다. 세 판에 같이 들어갈 설계 변경이라 이번에는 바꾸지 않았습니다.
2. 같은 문단 검사가 통과하려고 모델이 이유를 보여 주지 않는 문단을 고를 수 있습니다. 실행 3의 SK하이닉스 두 번째 이유("장중 고점에서 12% 넘게 급락")는 그 내용이 있는 `#1.3` 대신 코스피 이야기인 `#1.4`를 근거로 썼습니다(상태가 ok라 이유를 1개로 줄일 수 없었음). 이유와 근거의 뜻이 맞는지는 프로그램이 판단할 수 없습니다.
3. 무엇이 그 회사 기사인지는 모델의 판단입니다. 실행 2에서 한결이 SK AX(SK그룹의 다른 회사) 기사를 SK하이닉스 기사로 올렸고, 다온이 그것을 이유로 썼습니다.
4. 첫 대화에서 모델이 네 회사 몫을 한꺼번에 저장하는 일이 여전히 있습니다(대화당 많아야 2번). 삼성전자 대화는 그것과 thin인데 이유 3개가 번갈아 돌려보내져 한도 14번 중 13번을 썼습니다.

### 플랫폼 문제
- 새 플랫폼 문제는 없습니다. 다음 버전으로 미룬 문제는 전과 같이 보였고 돌아가지 않았습니다: `for_each` 대화의 읽기 도구가 다른 회사 기사에 닿습니다(실행 2의 삼성전자 대화에서 다온이 `get fs://news/002..004`로 다른 회사 기사를 열었음).

## 두 번째 수정 (같은 휠, 브랜치 naw-fixes-0.4.1 9a84ff8, 2026-12-07)

이번 수정의 주인 결정: 프로그램이 아는 값은 프로그램이 옮기고(저장된 기사 주소를 모델이 옮겨 적거나 고르지 않음), "한 회사의 두 이유가 같은 문단을 쓰지 않는다" 규칙은 없앱니다. 사용자처럼 확인했습니다: 튜토리얼을 `.venv`, runs, 저장소 없이 복사하고 `setup.bat <휠>`(설치된 `.pyd`의 nextop 0.5.0), `nextop check` OK, OpenAI gpt-5.4-mini와 Tavily로 실제 실행 3번, 메일은 `outbox/`에 저장(SMTP 없음). 증거: 스크래치패드 `tut_runs\ko_tutorial_02_stock_news_fix2`.

| 실행 | 시작할 때 저장소 | 모델 호출 | 토큰 | 시간 | 결과 |
|---|---|---|---|---|---|
| 20261207-113204-f114 | 빈 저장소 | 26 (한결 3, 다온 23) | 131,439 | 51.9초 | 실패: 수집 결과는 맞음(기사 6건, 회사마다 태그로 셈). SK하이닉스(thin) 대화가 다른 회사 기사까지 `get` 13번으로 열고, 네 회사 몫을 한꺼번에 저장하려다 돌려보내진 뒤 호출 14번을 다 씀(아래 남은 점 1) |
| 20261207-113505-8705 | 실행 1의 기사 6건 | 14 (한결 3, 다온 11) | 60,182 | 36.7초 | 성공: `skipped_known` 2, 1, 2, 0, 새 기사 5건, 저장된 기사가 모두 세짐(삼성전자 3, SK하이닉스 1, NVIDIA 5, SpaceX 2), 같은 기사 두 번 저장 없음 |
| 20261207-113626-b2fe | 빈 저장소(실행 2의 저장소는 옆으로 옮김) | 16 (한결 3, 다온 13) | 70,250 | 37.2초 | 성공: 기사 11건, README 예시 메일 |

실행 1은 아래의 태그 검사를 넣기 전의 `fill.py`(목록과 상태만)로 돌았고, 실행 2와 3에는 태그 검사가 들어 있습니다.

### 고친 것 (세 판 같음)
- `workers/collector`: `coverage.items[].articles`와 `status`를 자동 칸(`worker.json`의 `"auto": "fill"`)으로 바꾸고 새 `fill.py`가 씁니다. 한결의 파일 서버 보기(`ctx["file_servers"]["news"].get("fs://news")`, 쪽마다)로 저장된 기사 카드를 읽어, 회사마다 태그에 그 회사 이름이 있는 기사를 적고 개수로 상태를 정합니다. 앞 수정의 남은 점 1(두 번째 실행에서 한결이 저장된 카드를 적지 않아 상태가 none이 됨)이 이것으로 풀렸습니다. `checks.py`에는 "회사마다 한 번씩"만 남겼습니다(전에 검사하던 값은 이제 프로그램이 씁니다). 임무와 설명도 한결은 note만 쓰고 나머지는 프로그램이 쓴다고 바꿨습니다.
- `workers/collector/fill.py`는 이번 실행에서 올렸는데 태그에 계획의 회사 이름이 없는 기사를 돌려보냅니다. 이제 태그가 한결의 유일한 참조이므로 허용된 이름이어야 합니다. 영어판 실행 2(이 검사 전)에서 Apple 검색이 찾은 NVIDIA 기사 2건이 태그 없이 저장됐습니다. 태그 없는 기사는 어느 회사에도 세지지 않고, 다온의 모든 `for_each` 대화 목록에 나옵니다. 이번 실행의 기사는 검색 도구가 이번 실행에 준 페이지 주소(블록 파일 폴더의 `offered_urls.json`, `view.by_source`)로 찾습니다. 같은 파일을 같은 제목으로 다시 올리면 태그가 더해집니다(플랫폼 저장소가 태그를 합침). 실제 실행에서는 이 경우가 나오지 않았고, 작은 대역 보기로 `fill`을 직접 불러 확인했습니다(목록, 상태, 돌려보내는 문장).
- `workers/analyst/checks.py`: 같은 문단 금지 규칙을 없앴습니다(코드와 `RULES`). 근거 문단은 여전히 있어야 하고, 다온이 읽을 수 있어야 하고, 본문 문단이어야 합니다(제목 줄만, 날짜·주소 줄, 여러 문단이 든 부분은 안 됨). 앞 수정의 남은 점 2(규칙을 피하려고 이유를 보여 주지 않는 문단을 고름)와 실행 1의 호출 한도 소진이 이 규칙에서 왔습니다.
- `functions/mail_outlook.py`: 앞선 이유와 같은 문단을 쓴 이유는 `근거 문단: 이유 1의 근거 문단과 같습니다`로 싣습니다(글자판과 HTML). 프로그램이 정규화한 주소를 비교합니다.
- `workers/analyst/mission.md`: "같은 기사를 두 번 쓰려면 서로 다른 문단을 고릅니다. 한 문단은 이유 하나의 근거입니다. 한 문단에 쓰고 싶은 사실이 둘이면 이유 하나로 묶습니다."를 "이유마다 그 이유를 실제로 보여 주는 문단을 근거로 씁니다. 다른 이유와 같은 문단이어도 됩니다."로 바꿨습니다(없앤 규칙 때문에 있던 문장).

### 확인한 것
- 옮겨 친 기사 없음: 한결의 올리기는 모두 `file`로만 했습니다. 저장된 출처가 모두 다릅니다(실행 2 뒤 11개, 실행 3 11개).
- 언어 섞임 없음: 실행 2, 3 메일의 흐름 문장과 이유 문장에 한자, 일본 글자가 없습니다(근거 문단은 기사 원문).
- 돌려보내진 저장: 실행 1의 "이 대화는 SK하이닉스만 다룹니다" 1번뿐. 실행 2, 3은 0번.

### 남은 점 (플랫폼 문제가 아님)
1. 실행 1의 SK하이닉스 대화(기사 1건, thin)에서 모델이 다른 회사 기사 5건과 문단 7개를 `get`으로 연 뒤 네 회사 몫을 저장하려다 호출 14번을 다 썼습니다. 다른 회사 기사에 닿는 것은 다음 버전으로 미룬 플랫폼 문제 (a)이고, 네 회사 몫 저장은 전부터 있던 모델 버릇입니다. 이번 수정과는 관계가 없습니다.
2. 무엇이 그 회사 기사인지, 문단이 이유를 보여 주는지는 모델의 판단입니다. 실행 2에서 한결이 삼성SDI 협력사 수상 기사를 삼성전자 기사로 올렸고, 실행 3의 삼성전자 두 번째 이유는 사이트 메뉴 글이 든 문단을 근거로 썼습니다.

### 플랫폼 문제
- 새 플랫폼 문제는 없습니다. 다음 버전으로 미룬 문제 (a)는 전과 같이 보였고 돌아가지 않았습니다.
