# Platform issues found while building tutorial 4

Found with the platform checkout on branch naw-steps (nextop 0.3.0, not published yet). Nothing was worked around by changing the platform.

All three official reference servers (fetch 2026.11.4, time 2026.11.4, filesystem 2.2.0) started and worked on Windows 10 through `project.json` `mcp_servers` (stdio, `uvx` and `npx`). None was dropped.

## 1. The published "nextop 0.2.0" wheel has no MCP servers (blocker for readers until 0.3.0 is released)
- Tried: `python -c "import nextop.mcp_servers"` with the PyPI wheel (Python 3.11, no PYTHONPATH).
- Happened: `ModuleNotFoundError: No module named 'nextop.mcp_servers'`. `mcp_servers` in project.json and the `<server>__<tool>` tools exist only on the branch.
- Expected: a release that has them before the tutorial goes on the homepage (README says "nextop 0.3.0 이상", `pip install "nextop[mcp]"`).
- Reproduce: the line above.
- Tutorial impact: high until release. The tests fall back to the platform checkout (`NEXTOP_SRC`), same as tutorials 1-3.

## 2. The official Python reference servers need a newer `mcp` than nextop's floor (low, a guide hint)
- Tried: `pip download --no-deps mcp-server-fetch==2026.11.4 mcp-server-time==2026.11.4` and read their requirements.
- Happened: both need `mcp>=2.3,<3`; `nextop[mcp]` asks for `mcp>=2.2,<3`, and this computer had mcp 2.2.0. `pip install mcp-server-fetch` into nextop's Python would upgrade the `mcp` that nextop itself uses (still inside nextop's range, so not wrong, but it changes nextop's environment as a side effect).
- Expected: the MCP guide (tools/README.md "MCP tools", manual tools/mcp) could say: run Python servers with `uvx --from <package>==<version> <command>` (or `npx -y <package>@<version>` for Node servers) so each server gets its own environment and an exact version. That is what this tutorial does.
- Reproduce: the line above.
- Tutorial impact: low. project.json starts the Python servers with `uvx`; nothing is installed into nextop's Python.

## Notes (not platform problems)
- The filesystem server resolves a relative path inside its allowed folder: `reports/x.md` becomes `reports/reports/x.md` and fails. In the first real run the writer tried that once, read the error and wrote the bare file name. A project note (`mcp_servers.filesystem.notes.write_file`) now says so, and the second real run wrote it right the first time. The platform's notes feature was enough.
- None of the three servers sends `instructions`, so only the tool descriptions (and the note above) reach the workers.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5 at c9a3cf3, 2026-11-26)
- Issue 2 (the guide did not say to run Python MCP servers with `uvx`): fixed in `f2f5206` (tools/README.md "MCP tools"
  and the manual's MCP unit say to start Python servers with `uvx --from <package>==<version> <command>` and Node servers
  with `npx -y <package>@<version>`); `fs-graph` has it.
- This tutorial has no file server, so the file server rework changed nothing here. Checked with the compiled wheel in a
  fresh venv: `nextop check` OK (`tools 20`, `file servers 0`), tests pass, one real run with gpt-5.4-mini (run
  `20261126-225130-2ecf`: the three MCP servers started, 8 model calls, 30,380 tokens, 28.7 s; the 0.3.0 run had 6 calls,
  16,968 tokens, 15.2 s; the reader made 5 calls this time). No new platform problem.

## nextop 0.4.0.dev6 (branch fs-graph `044087f`, R1-R8 fixed, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev6 in a fresh venv (nextop imported from the installed `.pyd`, no source on the path): `nextop check` OK, tests pass, one real run with gpt-5.4-mini (evidence in scratchpad `phase10ko`).

- No R-item concerns this tutorial (no file server).
- Mission change (owner agreed): the reader fetches each page once with `max_length` 5000 and does not follow
  `start_index`. Run: 5 model calls (reader 2, writer 3), 11,371 tokens, 13.9 s (dev5: 8 calls, 30,380 tokens, 28.7 s,
  the Wikipedia page read in four 5,000-character pieces); report and mail OK (run `20261126-235248-90b9`).
- No new platform problem.

## nextop 0.5.0 (v0.5.0판, 2026-12-06)

0.5.0 빌드로 확인했습니다. `nextop check`는 OK입니다. 이 튜토리얼에서 달라진 것:

- `project.json` `defaults`의 `max_calls`가 이제 적용됩니다(0.4.0은 모든 직원에게 40번을 주었습니다). 이 튜토리얼의 한도는 14번이고, 실제 실행은 한도 안에서 끝났습니다.
- `{env:NAME}`으로 읽고 `"secrets"`에 적은 값은 기록과 콘솔에 `<hidden>`으로 나옵니다. 숨기지 않은 `{env:}` 값은 `nextop check`가 해당 필드를 짚어 경고합니다.
- `nextop run`이 `run <id>: done` 뒤에(시작에 실패했을 때도) `records: <실행 폴더>` 줄을 보여 줍니다.
- LLM 서버 주소를 `.env`에서 읽습니다. `project.json`의 `"base_url": "{env:LLM_BASE_URL}"`와 `.env.example`의 `LLM_BASE_URL=https://api.openai.com/v1`로, nextop 0.5.0이 만드는 새 프로젝트와 같습니다.

## nextop 0.5.0, 파일 서버 권한 재설계 반영 (2026-12-07)

플랫폼 커밋 9a84ff8(브랜치 naw-fixes-0.4.1)에서 만든 컴파일 0.5.0 휠(파일 서버 권한을 주체마다, `model` 도구 목록, `tools` 없는 `type.json`, `find`/`mark` 없음, 내장 인용 검사 없음)로 확인했습니다. 이 튜토리얼은 파일 서버, `type.json`, 인용 검사를 쓰지 않아 플랫폼 변화 때문에 고친 파일은 없습니다. 영어판도 같은 날 고친 파일 없이 기록만 더했습니다.

- 새 복사본에서 `setup.bat <휠>`: nextop 0.5.0을 컴파일된 `.pyd`에서 불러옵니다. `nextop check`: `OK: mcp link summary (workers 2, tools 20, flows 1, file servers 0)`.
- 실제 실행 1 (OpenAI gpt-5.4-mini): MCP 서버 세 개가 떴고, 누리는 페이지마다 한 번(`max_length` 5000, `start_index` 없음) 가져와 첫 저장에 통과, 가람은 날짜(2026-12-07, 월, Asia/Seoul)를 받고 파일 이름만으로 저장해 첫 저장에 통과했습니다. 모델 호출 5번(누리 2, 가람 3, 한도 14), 11,255 토큰, 14.1초. 보고서에 주소 두 개가 글자 그대로, 오늘 날짜가 있고, `outbox/`의 메일에 첨부됐습니다.
- 모델은 그 단계가 가진 도구만 봤습니다(`fetch__fetch` + `save_output`; `time__get_current_time`, `filesystem__write_file` + `save_output`). 파일 서버 도구 글은 없었습니다.
- 튜토리얼 수정(언어 검사): 같은 날 일본어판 실행에서 모델이 요점에 힌디어 낱말(데바나가리 `स्रोत`)을 섞었는데, 일본어 검사가 한글과 간체자만 막는 목록이라 그대로 통과해 메일까지 갔습니다. 한국어판 검사도 한자만 막아서 같은 틈이 있었습니다(임무는 "한자나 중국어, 일본어를 섞지 않습니다"인데 일본 글자는 검사하지 않음). 막을 글자를 나열하는 대신, 한국어 글에 쓰는 글자(한글, 로마자, 그리스 문자)만 받고 나머지 글자를 돌려보내게 바꿨습니다: `functions/_links.py`의 `korean_errors`(`han_errors` 대신, 글자의 유니코드 이름에서 문자 체계를 읽음), 두 `checks.py`의 `RULES`. 바꾼 뒤 실제 실행 2: 모델 호출 5번(누리 2, 가람 3), 11,193 토큰, 12.9초, 두 직원 모두 첫 저장에 통과, 다른 언어 글자 없음, 메일 제목 `[링크 요약·시험] MCP의 개념과 외부 시스템 연결 방식을 두 페이지로 정리 (링크 2개)`.
- 새 플랫폼 문제는 없습니다.
- 영어판도 같은 방식으로 맞췄습니다(2026-12-07): 영어판 `cjk_errors`는 한중일 글자만 막아서 데바나가리나 키릴 문자 낱말이 통과했습니다. 이제 영어 글에 쓰는 글자(로마자, 그리스 문자)만 받는 `english_errors`입니다. 문자 체계를 읽는 `script_of`는 세 판에서 같은 코드가 되었습니다(한국어판은 설명 문장(docstring)만 바뀌고 동작은 같아서 다시 실행하지 않았습니다). 영어판 실제 실행: 모델 호출 5번, 10,262 토큰, 11.4초, 두 직원 모두 첫 저장에 통과, 새 플랫폼 문제 없음.
