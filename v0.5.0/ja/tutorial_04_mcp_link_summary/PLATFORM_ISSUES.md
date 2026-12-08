# Platform issues found while building tutorial 4 (Japanese edition)

Found with nextop 0.3.1 installed from PyPI (`pip install "nextop[pdf,mcp]==0.3.1"` in a fresh venv, no platform checkout on the path, no PYTHONPATH). Nothing was worked around by changing the platform. The issues of the earlier editions are in `../../en/tutorial_04_mcp_link_summary/PLATFORM_ISSUES.md` and `../../ko/tutorial_04_mcp_link_summary/PLATFORM_ISSUES.md`.

## No new platform problem
- All three official reference servers (fetch 2026.11.4, time 2026.11.4, filesystem 2.2.0) started on Windows 10 through `mcp_servers` (stdio, `uvx` and `npx`) with the 0.3.1 PyPI build; the flow check said `OK: mcp link summary (workers 2, tools 20, flows 1, file servers 0)`, the 15 tests passed, and the real runs (2026-11-25, local model; the one in the README: run 20261125-212238-1ab6, 7 model calls, about 23 s, mail sent) ended `done`.
- The Japanese language pack (`"language": "ja"`), project `notes` on an MCP tool and the program checks on the saved file worked as documented.

## Notes (not platform problems)
- `nextop check` without a key prints its message in English (`[error] adapter llm.default: API key missing: ...`) also in a `"language": "ja"` project. The language pack is for what workers read; the CLI messages are English in every edition, so the README quotes them as they are.
- In the README run the local model put a Korean word (`위한`) into a Japanese key point twice; the reader's program check (`japanese_errors` in `functions/_links.py`) sent it back both times and the third save was clean. In an earlier run of the same day the writer split one long key point into two bullets; the writer's mission now says one bullet per key point (a mission wording fix, not a platform issue).

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5, 2026-11-26)
- This tutorial has no file server, so the file server rework changed nothing here; only `setup.bat` can now install a
  local nextop wheel (`NEXTOP_WHEEL`, `NEXTOP_EXTRAS=[mcp]`). The guide of 0.4.0 says to start Python MCP servers with
  `uvx --from <package>==<version> <command>` and Node servers with `npx -y <package>@<version>`, as `project.json` does.
- Checked with the compiled wheel 0.4.0.dev5 in the Korean edition's venv: `nextop check` OK and the offline tests
  pass. No real run was made for this Japanese edition. No new platform problem.

## Phase 10: real run with the compiled wheel 0.4.0.dev6 and gpt-5.4-mini (2026-11-26)

Fresh venv with only the wheel (`site-packages`, `.pyd`, 0.4.0.dev6; `nextop[mcp]`, `uv`). Three MCP servers started; the `fetch`, `time` and `filesystem` calls worked. Final run: `C:\Users\SHK\AppData\Local\Temp\claude\61d2a55c1c8ed559\7801ea38-cfcd-4c6c-a551-04091160998b\scratchpad\phase10ja\t04c\runs\20261126-235603-30a0` (5 model calls, 12,351 tokens, 13.1 s). No platform problem found.

- The reader mission now reads at most the first 5000 characters of each page (`fetch__fetch` with `max_length` 5000, no `start_index`). With the first wording (a long sentence that said not to page on) the model still fetched `start_index` 5000 of the Wikipedia page once (`C:\Users\SHK\AppData\Local\Temp\claude\61d2a55c1c8ed559\7801ea38-cfcd-4c6c-a551-04091160998b\scratchpad\phase10ja\t04\runs\20261126-234923-384e`: 6 calls, 17,716 tokens); with "call exactly once ... do not use start_index" it did not (`t04b`, `t04c`). This is mission wording, not the platform.
- The reader copied the page title with its leading `# ` into the report once (`t04b`); the mission now says to leave the `# ` off, and the last run is clean.
- The first 5000 characters of the Wikipedia page are mostly the infobox, so the points for that page are thin (what the page contains, not facts from the text). That is a consequence of the 5000-character limit.

## nextop 0.4.0.dev9 (branch fs-graph, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `15 passed`, one real run with gpt-5.4-mini (evidence in scratchpad
`phase14\realrun\t04_ja`): reader 3 calls (`fetch__fetch` three times: the Wikipedia page again with `start_index` 5000,
although the mission says not to page on; a model mistake, left as it is), writer 3 calls, 17,725 tokens, 21.0 s;
report in Japanese (no Korean letters) and mail made. No tutorial file changed. No new platform problem.

## nextop 0.5.0（v0.5.0 版、2026-12-06）

0.5.0 のビルドで確かめました。`nextop check` は OK です。このチュートリアルで変わったこと:

- `project.json` `defaults` の `max_calls` が適用されるようになりました（0.4.0 ではすべてのワーカーに 40 回でした）。このチュートリアルの上限は 14 回で、実際の実行は上限内で終わりました。
- `{env:NAME}` で読み `"secrets"` に書いた値は、記録とコンソールで `<hidden>` と表示されます。隠していない `{env:}` の値は、`nextop check` がそのフィールドを示して警告します。
- `nextop run` は `run <id>: done` の後（開始に失敗したときも）`records: <実行フォルダー>` の行を表示します。
- LLM のアドレスを `.env` から読みます。`project.json` の `"base_url": "{env:LLM_BASE_URL}"` と `.env.example` の `LLM_BASE_URL=https://api.openai.com/v1` で、nextop 0.5.0 が作る新しいプロジェクトと同じです。

## nextop 0.5.0、ファイルサーバー権限の再設計後（2026-12-07）

プラットフォームのコミット 9a84ff8（ブランチ naw-fixes-0.4.1）から作ったコンパイル済み 0.5.0 wheel（ファイルサーバーの権限を主体ごとに、`model` のツール一覧、`tools` のない `type.json`、`find`/`mark` なし、組み込みの引用検査なし）で確かめました。このチュートリアルはファイルサーバー、`type.json`、引用検査を使わないので、プラットフォームの変更のために直したファイルはありません。英語版も同じ日に記録を足しただけです。

- 新しいコピーで `setup.bat <wheel>`: nextop 0.5.0 はコンパイル済みの `.pyd` から読み込まれます。`nextop check`: `OK: mcp link summary (workers 2, tools 20, flows 1, file servers 0)`。
- 実際の実行 1（OpenAI gpt-5.4-mini）: MCP サーバー 3 つが起動し、ユイは各ページを 1 回（`max_length` 5000、`start_index` なし）読み、カイは日付（2026-12-07、月、Asia/Seoul）を受け取ってファイル名だけで保存しました。モデル呼び出し 5 回（ユイ 2、カイ 3、上限 14）、12,420 トークン、13.0 秒。ところが要点の 1 つにヒンディー語の単語が混ざりました（`データ स्रोतやツール`、デーヴァナーガリー）。日本語の検査はハングルと簡体字だけを止める一覧だったので通ってしまい、そのまま報告書とメールに入りました。
- モデルはそのステップが持つツールだけを見ました（`fetch__fetch` + `save_output`、`time__get_current_time`、`filesystem__write_file` + `save_output`）。ファイルサーバーのツールの文はありませんでした。
- チュートリアルの修正（言語の検査）: 止める文字を並べるのをやめ、日本語の文に使う文字（かな、漢字、ラテン文字、ギリシャ文字）だけを受け付け、それ以外の文字を差し戻すようにしました。文字の体系は Unicode の文字名から読みます（`functions/_links.py` の `script_of` と `japanese_errors`、2 つの `checks.py` の `RULES`）。簡体字の一覧と「かなが 1 文字もない」検査はそのままです。韓国語版にも同じ隙間（漢字だけを止めていた）があったので同じ形に直しました。
- 修正後の実際の実行 2: モデル呼び出し 6 回（ユイ 3：ページを 1 つずつ読んだため、カイ 3）、14,901 トークン、13.3 秒、2 人とも最初の保存で通り、ほかの言語の文字はありません。件名 `[リンク要約・テスト] ＭＣＰの概要と用途を２ページで要約した報告（リンク2件）`。この実行ではモデルが `MCP`、`AI` を全角（`ＭＣＰ`、`ＡＩ`）で書きました。日本語の表記として読めるので、検査では止めていません。
- 新しいプラットフォームの問題はありません。
- 英語版も同じ形に合わせました（2026-12-07）: 英語版の `cjk_errors` は日中韓の文字だけを止めていたので、デーヴァナーガリーやキリル文字の単語が通っていました。いまは英語の文に使う文字（ラテン文字、ギリシャ文字）だけを受け付ける `english_errors` です。文字の体系を読む `script_of` は 3 つの版で同じコードになりました（日本語版は説明文（docstring）だけが変わり、動作は同じなので再実行していません）。英語版の実際の実行: モデル呼び出し 5 回、10,262 トークン、11.4 秒、2 人とも最初の保存で通り、新しいプラットフォームの問題はありません。
