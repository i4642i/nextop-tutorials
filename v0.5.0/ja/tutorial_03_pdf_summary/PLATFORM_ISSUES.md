# チュートリアル 3 を作る中で見つけたプラットフォームの問題（日本語版）

PyPI からインストールした nextop 0.3.1 で見つけたものです（新しい venv で `pip install "nextop[pdf,mcp]==0.3.1"`、パスにプラットフォームのチェックアウトなし）。プラットフォームを変えて回避したものはありません。英語版と韓国語版で見つかった問題は `../../en/tutorial_03_pdf_summary/PLATFORM_ISSUES.md` と `../../ko/tutorial_03_pdf_summary/PLATFORM_ISSUES.md` にあります。

## 1. （2026-12-06 に取り下げ）日本語の行の変わり目での引用の一致
- この項目は、引用を一字一句比べていたころのものです。いまは引用を意味で検査し、その検査はこのチュートリアルのコードです（末尾の節）。

## 2. メモ: 言語の検査は各チュートリアルが書く
- 英語版と韓国語版と同じく、「書いた文がその言語か」はチュートリアルの `checks.py` が検査します。日本語版では、仮名のない文、韓国語の文字、日本語の文字集合（cp932）にない漢字を差し戻します（`language_errors`）。実際の実行ではモデルが中国語を混ぜることが多く（論文で 5 回中 4 回）、`头`、`络` は差し戻せましたが、`網絡`、`首个` のように cp932 にもある字は文字だけでは見分けられませんでした。プラットフォームの問題ではありませんが、日本語の言語パックや公式の検査パーツに「文の言語」の検査があれば、各チュートリアルが書かずに済みます。

## 問題なし
- 日本語の言語パック（`"language": "ja"`）: 検査の差し戻し（`必須項目「title」がありません`）が日本語で出ました。
- `pdf_text` は日本語の PDF を英語版と同じ順番の部分（本文 7、表 2、図 1）に読み、`表1.`、`図1.` のキャプションを表と図に付け、日本語の見出し（`1. 概要`）を本文の部分のタイトルにしました。論文は英語版と同じく本文 43、表 4、図 2 です。
- doc ファイルサーバー、`FILES_IN` / `FILES_OUT`、`record_address`、フローの検査は、実際の実行（2026-11-25、ローカルモデル。論文 5 回、架空の報告書 1 回、すべてメール送信まで）とテストで説明どおりに動きました。
- 日本語の件名（`[PDF要約・テスト] … の A4 要約（本文 7、表 2、図 1）`）と日本語の添付ファイル名（`要約_sample_report.pdf`）は、テストのメールサーバーで送ったとおりに読めました。

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5, 2026-11-26)

The tutorial now uses a file server with type folders: `types/pages/type.json` (pdf, reader `pdf_text`, the example
`paragraphs` splitter copied to `parts/splitter/paragraphs.py`, `route` of figure parts to `types/figures`, an image
type). `classify` reads the PDF's part tree from the FILES_IN row (`parts`: sections, paragraphs, tables with
`columns`/`rows`, figures with `image`/`width`/`height`, `caption`, `pages`); the report lists each section's paragraph
addresses, and a key point cites one paragraph (`fs://pdf/001#3.1`) with a quote of that
paragraph. The splitter cuts at blank lines only, so it works on Japanese paragraphs as it is. Checked with the compiled
wheel 0.4.0.dev5 (no source on the path): `nextop check` OK and the offline tests pass. No real run was made for this
Japanese edition.

- Issue 1 above no longer applies: quotes are now checked by meaning in the tutorial's own code (see the last section).
- Issue 2 (FILES_IN gets doc parts only as files): now the part tree comes as data (`parts`).

### 3. Paragraph text and paragraph addresses do not come together from `get` (medium)
Found in the Korean edition (its issue 8). `get` on a section with more than 3 paragraphs gives paragraph cards without
text, and on a smaller one the joined text without the paragraph addresses. This tutorial puts the paragraph addresses
into the report (`sections[].paragraphs`, by the program), so the worker opens a paragraph by address. A long paper means
many `get` calls. Cause and suggested fix: `nextop/file_server/typed.py` `_open_typed` (`LONG_TEXT_PARTS`): decide by the
length of the text, and give the text as its leaves `[{"address", "text"}]`.

### 4. A test that hands its own adapters gets no default index (low)
Found in the Korean edition (its issue 9). `nextop/runtime/flow.py` uses the given adapters as they are; the default
`bm25` index part is added only when the adapters are built from project.json. The tests name the bm25 index part in
`tests/conftest.py`.

## Phase 10: real run with the compiled wheel 0.4.0.dev6 and gpt-5.4-mini (2026-11-26)

Fresh venv with only the wheel (`site-packages`, `.pyd`, 0.4.0.dev6). Paper run: `C:\Users\SHK\AppData\Local\Temp\claude\61d2a55c1c8ed559\7801ea38-cfcd-4c6c-a551-04091160998b\scratchpad\phase10ja\t03\runs\20261126-234910-91ca` (4 model calls, 53,642 tokens, 21.0 s). No new platform problem found; the findings above are updated:

- Issue 3 (`get` gives text or addresses, not both): fixed. The summarizer opened 10 nodes with `get`; a section of up to 8000 characters comes back as `{"card", "parts": [{"address": "fs://pdf/001#3.1", "text": ...}, ...]}` and the key points cite `fs://pdf/001#3.1`, `#23.4`, `#34.1`; the quotes passed (the first save was refused only because the page overflowed).
- Issue 4 (given adapters get no default index): fixed in the platform (tests pass: 21).
- The mission text for `get` was updated for the new shape (parts with `address` and `text` for short sections, the cards below for long ones).

## nextop 0.4.0.dev9 (branch fs-graph, the new paragraphs splitter, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `21 passed`, real runs on the paper with gpt-5.4-mini (evidence in scratchpad
`phase14\realrun\t03_ja` and `t03_ja_hung`).

- Ported from the Korean edition: `parts/splitter/paragraphs.py` is the new nextop example; the tests no longer name the
  index part (the run adds the default bm25 index by itself).
- Run: 4 model calls, 53,458 tokens, 18.2 s; 9 `get` calls; first save past one page by about 358 characters, second
  passed; 3 key points citing paragraphs, every quote passed; no table or figure chosen; mail sent; Japanese only.
- Platform finding (medium): the first run of the day (`runs/20261127-111749-9dbb` of the copy `t03_ja_hung`) hung in
  the summarizer: three model calls came back in about 1 s each, the fourth request never answered, and after more than
  12 minutes the run still showed `running` (no event, no retry, no error) until it was killed. The OpenAI adapter has no
  time limit unless the project sets one (`nextop/adapters/openai_compat.py`: `timeout` None, "no time limit unless the
  project sets one"; `urllib.request.urlopen(req, timeout=self.timeout)`), so one stalled HTTP request stops a flow
  forever. Suggested: a default request timeout (a few minutes) with the existing retry, or `nextop check` / the run
  saying that no timeout is set. Not worked around in the tutorial (the rerun passed).

## nextop 0.5.0（v0.5.0 版、2026-12-06）

0.5.0 のビルドで確かめました。`nextop check` は OK です。このチュートリアルで変わったこと:

- `project.json` `defaults` の `max_calls` が適用されるようになりました（0.4.0 ではすべてのワーカーに 40 回でした）。このチュートリアルの上限は 20 回で、実際の実行は上限内で終わりました。
- `project.json` の `defaults.max_calls` を 14 から 20 に上げました。論文でまとめ役は最大 11 回使ったため、遅い・小さいモデルには 14 では余裕がありません。
- `{env:NAME}` で読み `"secrets"` に書いた値は、記録とコンソールで `<hidden>` と表示されます。隠していない `{env:}` の値は、`nextop check` がそのフィールドを示して警告します。
- `nextop run` は `run <id>: done` の後（開始に失敗したときも）`records: <実行フォルダー>` の行を表示します。
- LLM のアドレスを `.env` から読みます。`project.json` の `"base_url": "{env:LLM_BASE_URL}"` と `.env.example` の `LLM_BASE_URL=https://api.openai.com/v1` で、nextop 0.5.0 が作る新しいプロジェクトと同じです。

## 意味の検査はこのチュートリアルのコードです（2026-12-06）

- 要点の引用は、そらが自分の言葉で書いてもよくなりました。`checks.py` はまずプログラムの検査（アドレス、表と図、日本語、A4 一枚）を行い、続けて自分でコーディングした意味の検査（`functions/_meaning.py`）を行います。引用した段落を `sources.text(address)` で読み、その保存のすべての引用について、chat-completions の呼び出し一回で「引用がその段落と同じことを言っているか」だけを尋ねます。違う引用は、フィールドと理由とともに差し戻します。
- プラットフォームが用意するのは `checks.py` の場所と `sources` だけです。モデルの呼び出しはチュートリアルの中の標準ライブラリのコードなので、プラットフォームは記録しません。そのトークンは実行の記録になく、`llm_checker_model` も効きません（検査は `worker.json` のワーカーのモデルを使います）。
- 呼び出しが失敗すると、検査は一行の理由付きでエラーを出します。プラットフォームは `checks.py` が出したエラーを保存の差し戻しの中の検査器のエラーとして伝えるので、ワーカーは差し戻され、差し戻しの上限に達すると実行は止まります。

## ファイルサーバーの権限を作り直した nextop 0.5.0（ブランチ naw-fixes-0.4.1、2026-12-07）

コンパイル済みの wheel `nextop-0.4.1-cp311-cp311-win_amd64.whl` を `setup.bat` で新しい `.venv` に入れて（nextop はインストールされた `.pyd` から読まれます）確かめました。`nextop check` は OK で、`gpt-5.4-mini` で実際の実行を 3 回（論文 2 回、架空の報告書 1 回）行いました。

- なくなった名前はこのチュートリアルにありませんでした。`access` 表はなく（PDF は `intake` からの共有線でそらに届きます）、type.json の `"tools"` もなく、表のタイプもないので（`put`、`find`、`mark`、表への `get` はなし）そのまま動きます。`checks.py` は、なくなったプラットフォームの引用検査（`check_part("quotes")`）ではなく、自分でコーディングした意味の検査を使っています。
- 共有線を受け取るそらのモデルには `get`、`list`、`query`、`grep` が渡されます。そらは論文で `get` を 12 回と 15 回、架空の報告書で `get` を 7 回と、表の部分（`fs://pdf/001#4`、`#8`）に `list` を 2 回使いました（ツールの説明どおり表の行が返ります）。
- 英語版に合わせて移したこと: 意味の検査は（引用, 段落）の組ごとに true か false を一つずつ、組の順に尋ねます（`{"same": [...], "reasons": [...]}`。組ごとに真偽値が一つない答えは `MeaningCheckError`）。`functions/_meaning.py` は英語版と同じファイルです。
- 英語版に合わせて移したこと（チュートリアル側）: 要約ページは引用を「段落の要旨:」の後に印字するので、出力の形とミッションに、引用は段落についての文ではなく述べている内容そのものを書くように書きました。表を出典にした引用は「表の要旨:」の後に印字します（`functions/_pdf.py` の `cite()`）。架空の報告書の実行では二つの要点が表を出典にし、「表の要旨:」で印字されました。引用はどれも内容そのもので、「この段落は…」の形はありませんでした。
- 気づいたこと（チュートリアル側、プラットフォームの問題ではありません）: 論文の 1 回目の実行で、段落 `#23.2`（比べる観点の一つ目と二つ目）を出典にした引用に、次の段落 `#23.3` の三つ目の観点が入っていました。意味の検査が差し戻したこと自体は正しいのですが、最初の数回の理由は「段落は三つの観点を挙げているのに引用は三つ目を落としている」という逆の説明で、そらは同じ引用を 5 回保存し直しました（モデル呼び出し 11 回、199,969 トークン、50.9 秒。上限 20 回の内）。最後に通った引用は段落どおりでしたが、検査されない要点の文が「二つで比べる」になり、論文とずれました。理由の文は意味の検査のモデル（`gpt-5.4-mini`、温度 0）が書くもので、プロンプトは英語版と同じです。英語版でも、段落の一部しか言っていない引用が差し戻された例があります（プロンプトは「短い引用は同じ」としています）。省略を違いとみなすかどうかは英語版を含めて決めることなので、ここでは変えていません。
- 新しいプラットフォームの問題はありません。表 1 の二行の見出し（"Sequential Operations"）が見出し行と "Operations" の行に分かれて読まれるのは、PDF の読み取りパーツ側の既知の限界のままです。

## 意味の検査は理由を先に書き、判定が三つになりました（ブランチ naw-fixes-0.4.1 の 9a84ff8、2026-12-07）

コンパイル済みの wheel `nextop-0.4.1-cp311-cp311-win_amd64.whl` を `setup.bat` で新しい `.venv` に入れて（nextop はインストールされた `.pyd` から読まれます）確かめました。`nextop check` は OK で、`gpt-5.4-mini` で論文と架空の報告書を一回ずつ実際に動かしました。

- `functions/_meaning.py` はチュートリアル 5 のファイルと同じになりました（読み込みの一行だけ違い、`ROOT` と `setting` を `functions/_pdf.py` から読みます）。en、ko、ja の三版も同じファイルです。モデルは（引用, 段落）の組ごとに理由を先に書き、そのあと三つの判定の一つを書きます: 同じ（`same`）、違う（`differs`）、判定できない（`unreadable`。引用が拠る部分が PDF を読むときに崩れている。モデルが文字を見て決め、プログラムは記号の一覧を持ちません）。答えの形は `{"same": [...], "reasons": [...]}` から `{"pairs": [{"reason": ..., "verdict": ...}]}` に変わりました。判定できない引用は差し戻さず `meaning_checks/` に記録し（`.gitignore` に追加）、届け（`deliver`）がその要点の番号をコンソールとメール本文に書きます。
- 変えた理由: 実行 `20261207-094131-ffe9` で、意味の検査は `#23.2` の引用を 8 回差し戻しました。差し戻し自体は正しかったのですが（引用に `#23.3` にある三つ目の観点が入っていた）、何回かの理由は逆に「段落は三つの観点を挙げているのに引用は三つ目を落としている」で、そらは同じ引用を何度も保存し直しました。同じ引用と段落を新しい検査でもう一度判定させると（呼び出し 2 回）、理由は 2 回とも正しく（"... it adds a third item about maximum path length for long-range dependencies that is not in the paragraph"）、二つだけを言う引用は同じでした。
- 論文、実行 `20261207-111928-e7e2`: モデル呼び出し 5 回（上限 20 回）、97,079 トークン、27.5 秒。保存: 一ページ超え、次に `#39.1` の引用が差し戻され（「実験で一般化できることを確かめた」と書いたが、段落は確かめるために実験したと言うだけ。理由は正しい）、そのあと通過。表 1（6 行中 5 行）と図 1、要点四つ。今回は要点 2 が `#23.3`（最長経路が短いほど長距離依存を学びやすい）を正しく出典にしました。ただし要点 2 の文（検査されない文）は「少ない逐次計算で扱える」で、`#23.3` の経路の長さの話とは少しずれています。文字はすべて日本語で、韓国語の字や日本語で使わない漢字はありませんでした。
- 架空の報告書、実行 `20261207-112030-e022`: モデル呼び出し 4 回（表に `list` を 2 回）、25,084 トークン、10.5 秒、最初の保存で通過。図 1、要点五つ。表は二つとも行を選び（表 1 は 5 行中 4 行で第 4 四半期がなく、表 2 は 4 行中 3 行）、ページは「表の一部」と表示しました。行を減らす必要はありませんでしたが、選び方はそらの判断で、プログラムの検査の対象ではありません。
- これらの実行では判定できないという判定は出ず、数式が崩れる段落 `#14.1` を出典にした要点もありませんでした。その段落で直接一回呼んでみると（PDF の読み取りが「√d_k で割る」を "a√nd ... divide each by d_k" と読む）、判定できないではなく、「d_k で割る」は同じ、「d_k の平方根で割る」は違うでした。モデルは崩れた数式をいつも見抜けるわけではありません。その判断は記号の一覧ではなくモデルに任せます（プロンプトはチュートリアル 5 と同じ）。
- 届けの「判定していない」の経路は、論文の実行の出力で手で一回動かして確かめました（要点 2 に判定できないを記録）。コンソールとメール本文に「要点 2: PDF から読んだ元の段落の文字が崩れていたため、意味の検査はその引用を判定していません。」が出て、記録はあとで元に戻しました。
- `example_output/` は替えていません。ページと分類結果は前と同じコードで描きます。
- 新しいプラットフォームの問題はありません。
