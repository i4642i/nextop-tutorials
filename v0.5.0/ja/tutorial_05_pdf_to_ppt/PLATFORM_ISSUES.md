# チュートリアル 5 を作る中で見つけたプラットフォームの問題（日本語版）

PyPI からインストールした nextop 0.3.1 で見つけたものです（新しい venv で `pip install "nextop[pdf,mcp]==0.3.1"`、パスにプラットフォームのチェックアウトなし）。プラットフォームを変えて回避したものはありません。英語版と韓国語版で見つかった問題は `../../en/tutorial_05_pdf_to_ppt/PLATFORM_ISSUES.md` と `../../ko/tutorial_05_pdf_to_ppt/PLATFORM_ISSUES.md` にあります。

## 1.・2. （2026-12-06 に取り下げ）引用の一字一句の一致
- この二つの項目は、引用を一字一句比べていたころのものです。いまは引用を意味で検査し、その検査はこのチュートリアルのコードです（末尾の節）。

## 3. メモ: 言語の検査は各チュートリアルが書く
- チュートリアル 3 の日本語版と同じく、「書いた文が日本語か」はチュートリアルの `checks.py` が検査します（`language_errors`: 仮名のない文、韓国語の文字、cp932 にない漢字）。実際の実行では、しおりの最初の保存の「多头」（4 か所）を差し戻せました。一方、載せなかったもう一回の実行の「巻込み」（畳み込み）や「係り受け解析」（構成素解析）のように、日本語の字で書いた誤訳は文字では見分けられません。

## 問題なし
- doc ファイルサーバーと `pdf_text`（論文: 図 1 と図 2 は元の解像度 911×1343 と 1216×769、キャプション全文。架空の報告書: 本文 7、表 2、図 1、`表1.`・`図1.` のキャプション）、`FILES_IN` / `FILES_OUT`、フローの検査は、実際の実行（2026-11-25、ローカルモデル。論文 2 回、架空の報告書 1 回、すべてメール送信まで）と 23 のテストで説明どおりに動きました。

## Phase 10: real run with the compiled wheel 0.4.0.dev6 and gpt-5.4-mini (2026-11-26)

Fresh venv with only the wheel (`site-packages`, `.pyd`, 0.4.0.dev6). Paper run, basic theme: `C:\Users\SHK\AppData\Local\Temp\claude\61d2a55c1c8ed559\7801ea38-cfcd-4c6c-a551-04091160998b\scratchpad\phase10ja\t05\runs\20261126-234911-6ba7` (11 model calls, 201,444 tokens, 72.3 s; planner 4 calls, writer 7 calls; 12 slides, `.pptx`, mail). No new platform problem found.

- The earlier finding that the writer called `get` 58 times (Korean dev5 run) is fixed: the writer opened 26 nodes. A section up to 8000 characters comes back with its paragraphs and their addresses (`parts`), so the writer cites paragraphs without a second call. Slide sources are paragraph addresses (`fs://pdf/001#6.1`); the first save was refused for sources that were not paragraphs of the slide's parts, and the refusal lists the allowed paragraph addresses, which the writer used.
- The planner needed four saves (13 slides instead of 12, tables too tall or too wide, a figure used twice); every refusal said what to change.
- `Transformer 構成` as a slide title was refused by the tutorial's language check (no kana) and became `トランスフォーマー構成`.
- Bullets came out short (3 per slide) and one bullet of the figure 2 slide is off the figure's content; the program does not check this.

## nextop 0.4.0.dev9 (branch fs-graph, one slide per writer conversation, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `30 passed`, two real runs on the paper with gpt-5.4-mini, Basic theme
(evidence in scratchpad `phase14\realrun\t05_ja_*`).

- Ported from the Korean edition: the writer writes and saves one slide per conversation (split block
  `functions/split_slides.py`, gather keeps the order, a refused slide is redone alone); the planner's check asks a table
  or figure slide to rest on a text part that talks about it (`text_parts`); a slide naming one piece of a section gets
  the whole section; short documents get one section; section pieces carry their slides' topics (`covers`); the
  paragraphs splitter is the new nextop example; tests use the run's default index. The caption label of `text_parts`
  matches `Table|Figure|Fig.|表|図` (Japanese captions are "表1." and "図1."), and since Japanese has no spaces between
  words, a kana or kanji right before "表1" does not stop a match (only a Latin letter or digit does).
- Runs: 1) 29 calls (planner 4, writer 25), 156,438 tokens, 51.1 s; 2) 26 calls (planner 3, writer 23), 123,526 tokens,
  36.5 s. Both made the 12-slide .pptx, the previews and the mail. The writer's refused saves (1 and 2) were redone alone:
  bullet count on a table slide, a cover title in English with no kana (the language check), bullets outside the columns
  of a comparison. Every slide sat in its outline place; slide text in Japanese, no Korean letters (paper terms such as
  "key size" and "dropout" stay in English).
- No new platform problem.

## nextop 0.5.0（v0.5.0 版、2026-12-06）

0.5.0 のビルドで確かめました。`nextop check` は OK です。このチュートリアルで変わったこと:

- `project.json` `defaults` の `max_calls` が適用されるようになりました（0.4.0 ではすべてのワーカーに 40 回でした）。このチュートリアルの上限は 20 回で、実際の実行は上限内で終わりました。
- `{env:NAME}` で読み `"secrets"` に書いた値は、記録とコンソールで `<hidden>` と表示されます。隠していない `{env:}` の値は、`nextop check` がそのフィールドを示して警告します。
- `nextop run` は `run <id>: done` の後（開始に失敗したときも）`records: <実行フォルダー>` の行を表示します。
- LLM のアドレスを `.env` から読みます。`project.json` の `"base_url": "{env:LLM_BASE_URL}"` と `.env.example` の `LLM_BASE_URL=https://api.openai.com/v1` で、nextop 0.5.0 が作る新しいプロジェクトと同じです。

## 意味の検査はこのチュートリアルのコードです（2026-12-06）

- 箇条書きの引用は、しおりが自分の言葉で書いてもよくなりました。文担当の `checks.py` はまずプログラムの検査（個数、アドレス、日本語、括弧、フォントにない文字、枠への収まり）を行い、続けて自分でコーディングした意味の検査（`functions/_meaning.py`）を行います。引用した段落を `sources.text(address)` で読み、スライド一枚のすべての引用（2 列の比較の中も）について、chat-completions の呼び出し一回で「引用がその段落と同じことを言っているか」だけを尋ねます。違う引用は、フィールドと理由とともに差し戻します。
- 発表者のノートの引用は、かぎ括弧なしで「段落の要旨:」の後に出ます。論文の原文そのままと受け取られないようにするためです。
- プラットフォームが用意するのは `checks.py` の場所と `sources` だけです。モデルの呼び出しはチュートリアルの中の標準ライブラリのコードなので、プラットフォームは記録しません。そのトークンは実行の記録になく、`llm_checker_model` も効きません（検査は `worker.json` の文担当のモデルを使います）。
- 呼び出しが失敗すると、検査は一行の理由付きでエラーを出します。プラットフォームは `checks.py` が出したエラーを保存の差し戻しの中の検査器のエラーとして伝えるので、文担当は差し戻され、差し戻しの上限に達すると実行は止まります。

## nextop 0.5.0、ファイルサーバーの権限の作り直し版（ブランチ naw-fixes-0.4.1、2026-12-07）

英語版（`../../en/tutorial_05_pdf_to_ppt/PLATFORM_ISSUES.md`、2026-12-07）の直しを移しました。コンパイル済みの wheel `nextop-0.4.1-cp311-cp311-win_amd64.whl` を `setup.bat` で新しい `.venv` に入れ（nextop はインストールされた `.pyd` から読まれる）、`nextop check` OK、そのあと論文で gpt-5.4-mini の実際の実行を 3 回（ベーシックのテーマ）。

移したもの:
- `functions/_meaning.py`: 英語版と同じファイル。（引用, 段落）の組ごとに true か false を一つ、組の順に受け取ります（`{"same": [...], "reasons": [...]}`）。
- 文担当の `worker.json`: 箇条書きの項目の順を `source`、`quote`、`text` に。quote は get が返した段落の本文から箇条書きの根拠になる要点を一つ、text は quote が述べていることだけ。
- 文担当の `mission.md`: 段落を選び、要点を一つ取り出し、それから文。数式や記号で崩れた本文を根拠にしない。セクションの名前は covers から、番号なしで。
- 文担当の `checks.py`: 表紙のサブタイトルが文書のタイトルと同じ単語なら差し戻す（プログラムの検査）+ RULES の一行。
- 構成担当の `mission.md`: 表の行は、このスライドの topic が述べていることを示す行。
- `requirements.txt`: lxml 6.2.1 を固定。

この版だけでさらに直したもの: 文担当の `mission.md` からセクション名の例（「モデルの構造」）を外しました。韓国語版の実行で、例がそのままセクション名として保存されました（内容と合わない）。英語版の mission にも同じ例（"Model architecture"）があります。

### 実行（gpt-5.4-mini、scratch のコピー、2026-12-07）
1. failed: `writer@7` が `fs://pdf/001#14.1` の引用で 10 回差し戻されて停止。モデル呼び出し 44 回、284,249 トークン、57.2 秒。
2. failed: `writer@8`（2 列の比較）が `#14.1` と `#14.4` の引用で 10 回差し戻されて停止。42 回、287,735 トークン、70.7 秒。
3. failed: `writer@6` が `#14.1` の引用で 10 回差し戻されて停止。39 回、271,558 トークン、62.7 秒。
3 回とも `.pptx` はできていません。ほかのスライドの文（記録の `blocks/writer@N/attempt-1/output.json`）は日本語で、セクション名は covers に合い（「学習設定と結果」など）、韓国語や中国語だけの文字はありませんでした。「トランスフォーマー」と「Transformer」はスライドごとに混ざります。

### `#14.1`（3.2.1 Scaled Dot-Product Attention）と意味の検査（チュートリアル側、未解決）
- PDF の読み取りで √ が「a√nd values ... divide each by d_k」のように別の単語の中に入ります（既知の限界、追わない）。意味の検査のモデルは同じ崩れた本文を保存のたびに違って読みます:「d_k で割る」は「段落は √d_k」、「√d_k で割る」は「段落は d_k」として差し戻します。しおりがその点を引用すると合わせられる答えがなく、差し戻しの上限（10 回）まで行きます。この版では 3 回とも、日本語の箇条書きが割り算そのものを要点にしていました。
- 判定と理由が食い違う答えもありました: 実行 2 で `false` の理由が「1/√d_k は段落のスケーリングと合っている」、実行 1 の `writer@10` で理由の中に「same meaning? ... Hmm」と迷いが書かれたまま `false`。`{"same": [...], "reasons": [...]}` では理由より先に判定を並べるので、判定が理由を見ずに決まります。
- 構造的な原因は、チュートリアルの意味の検査（`functions/_meaning.py`、三つの版で共通のコード）が、あいまいな本文を相手にモデルで判定するので固定点がないことです。直すには三つの版を一緒に変える必要があるので、この版だけでは変えていません（残る決定）。

## 意味の検査: 理由を先に、三つ目の判定（2026-12-07、二回目の修正）

同じコンパイル済み wheel（`nextop-0.4.1-cp311-cp311-win_amd64.whl`、naw-fixes-0.4.1）、`setup.bat` で新しく作った `.venv`、インストールされた `.pyd` から nextop を読み込み、`nextop check` OK。新しいプラットフォームの問題はありません。

- `functions/_meaning.py`（英語版、韓国語版と同じファイル）: モデルは（引用, 段落）の組ごとに、組の順に、まず理由を書き、そのあとで判定を書きます: `{"pairs": [{"reason": "...", "verdict": "same" | "differs" | "unreadable"}, ...]}`。前は判定が先で（`{"same": [...], "reasons": [...]}`）、理由と判定が食い違う答えがありました（上の実行 2）。
- 判定できない（`unreadable`）: 引用が頼る段落の部分が PDF を読むときに崩れていて、本文だけでは引用が正しいか分からない。モデルが本文を見て決めます（プロンプトは PDF リーダーが数式をどう崩すかだけを言い、記号の一覧はありません）。この引用は差し戻しません。判定はすべて `meaning_checks/` に記録され（引用したアドレスと引用ごとにファイル一つ、いちばん新しい判定が残る、`.gitignore` にある）、`_deck.compose` がその箇条書きに印を付け、発表者のノートに「意味の検査なし: PDF から読んだ元の段落の本文が崩れていて ...」の行が付き、送付（`deliver`）がいくつで、どのスライドかを出力します（`console.log`）。保存ごとに呼び出し一回、標準ライブラリの `urllib`、組ごとに三つの判定のどれか一つを返さない答えなら `MeaningCheckError` は変わりません。
- プロンプトは、段落の要点を一つだけ言う引用も同じ意味だと言います（しおりの引用は箇条書きに要るものだけを持ちます）。
- 判定できない経路を gpt-5.4-mini で直接確かめました: 数式がはっきり崩れた作った段落で判定 `unreadable`、`not_judged` が理由を返し、発表者のノートの行が出ました。ほかの二組は `same` と `differs` で、正しく出ました。

### 実行（gpt-5.4-mini、scratch のコピー `ja_tutorial_05_pdf_to_ppt_fix2`）
1. `20261207-110944-c2e2`: 完了、呼び出し 28 回、173,735 トークン、40.0 秒（前は 3 回とも止まった）。構成担当の保存 4 回、文担当は 10 枚が最初の保存で通過、スライド 11 は 3 回（`columns` を一番上に置いた、括弧で二重に書いた語）、スライド 6 は 2 回（箇条書きの数）。意味の検査の差し戻しなし。スライド 5 は「query と key の内積に softmax をかける」で、ノートの要旨は「d_k で割って」。セクション名「第1部の導入」に番号が入りました（mission は番号を付けないと言う）。
2. `20261207-111122-7f92`: 完了、呼び出し 30 回、184,886 トークン、48.8 秒。スライド 11 は 5 回（`columns` の位置、箇条書きの数、`#42.2` の意味の検査 2 回: 「RNN Grammar を除く既報を上回った」に合わせる差し戻しで、2 回目の理由「ほとんどより良い、ではない」は厳しすぎ）、スライド 7 は 2 回。スライド 6 に「クエリとキーの内積を d_k で割り、重みを求める」（論文は √d_k）。セクション名「第2部の学習と検証」にも番号。箱からはみ出す文字、括弧の二重書きはなし（最終的な保存で）。

### `#14.1` は今も「d_k で割る」と読まれる（チュートリアル側、未解決）
- 2 回とも意味の検査は `#14.1` に `same` か `differs` を返し、`unreadable` は一度もありませんでした。PDF リーダーの本文は「... keys of dimension d_k, a√nd values ... divide each by d_k ...」で、gpt-5.4-mini は「divide each by d_k」を段落の主張として読みます。プロンプトの言い方をいくつか変え、reasoning effort low と medium でも試しましたが、「a√nd」の √ は数式の一部ではないと答えました。理由を先に書かせてから読み方は毎回同じになり（前は d_k と √d_k の間で揺れた）、同じスライドを差し戻し続けることはなくなりましたが、字面どおりの読みがスライドかノートに入ります。
- 直す場所はこのチュートリアルの検査の外です: PDF リーダーが数式を保って読むこと（プラットフォームのリーダー部品）、または意味の検査により強いモデル。ここではしていません。
