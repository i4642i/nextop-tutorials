# Platform issues found while building tutorial 2 (Japanese edition)

Found with nextop 0.3.1 installed from PyPI (`pip install "nextop[pdf,mcp]==0.3.1"` in a fresh venv, no platform checkout on the path). Nothing was worked around by changing the platform. The issues of the other editions are in `../../en/tutorial_02_stock_news/PLATFORM_ISSUES.md` and `../../ko/tutorial_02_stock_news/PLATFORM_ISSUES.md`.

## No new platform problem
- The Japanese language pack (`"language": "ja"`), the persistent news file server with tags and expiry, the tool's read-only file server view, `for_each` steps, `record_address` and `FILES_IN` worked as documented in 11 real runs (2026-11-25, local model, mail sent each time) and in the tests (20 passed).

## Notes (not platform problems)
- The `nextop` command line prints English (`OK: stock news outlook (...)`, `[error] adapter llm.default: API key missing ...`) in a Japanese project. The language pack covers what workers read, not the CLI. The README says so.
- The model used for the real runs slips into Chinese, Korean, Russian or English words inside Japanese sentences (for example `之后`, `织み込み`, `언급`, `после`, `foldable`). This is the model, not nextop. The tutorial's own program check (`workers/analyst/checks.py`) sends such sentences back: the sentence must have kana, kanji only from JIS X 0208 (plus a short list of Chinese-only characters that JIS X 0208 has), no Hangul or Cyrillic, and no lower-case English word (names such as NVIDIA, iPhone, HBM stay). In the run shown in the README it sent back 3 saves and the analyst fixed them.

## nextop 0.4.0 (branch fs-graph, wheel 0.4.0.dev5, 2026-11-26)

The tutorial now uses a file server with one type folder (`types/articles/type.json`: md, the example `paragraphs`
splitter copied to `parts/splitter/paragraphs.py`, `first_sentence` map) and the common tools (`upload`, `query`,
`get`). A reason cites one article paragraph (`fs://news/003#1.2`); the program copies that paragraph into the mail
(the worker no longer types a quote), and `checks.py` checks that the address is one body paragraph the worker may read.
The splitter cuts at headings and blank lines only, so it needs no change for Japanese text (the articles of this
edition are English anyway). Checked with the compiled wheel 0.4.0.dev5 (no source on the path): `nextop check` OK and
the offline tests pass. No real run was made for this Japanese edition. Findings 4-7 below come from the real run of the
Korean edition (numbered 6-9 there; same platform code, same tools).

### 4. A `for_each` conversation can write the items of the other conversations (high)
- Happened: in the judge conversation for the last company the analyst saved `outlook.items` for all four companies; the
  final output held duplicates and the mail took the last copy of each, so the earlier per-company judgments were
  replaced by thin ones written in the last conversation.
- Cause: `nextop/steps.py` `focus_widen`: `mine` takes every item of the narrowed save; only the old items whose key is
  in the focus item's values are dropped, so items of other keys are added again.
- Suggested fix: in a for_each conversation a save may only hold items whose key is one of the focus item's values;
  refuse the others with a sentence the worker can act on.

### 5. `get` gives paragraph text without addresses, or addresses without text (medium)
- Happened: with the paragraph splitter an article is one section `#1` with paragraphs `#1.1 ...`. `get fs://news/001`
  answers one card (`#1`); `get fs://news/001#1` answers the paragraph cards without text (more than 3 paragraphs); a
  short article (3 leaves or fewer) comes as one text with no paragraph addresses. The worker cannot see a paragraph's
  text and its address together except through `query` or by opening every paragraph.
- Cause: `nextop/file_server/typed.py` `_open_typed`: the leaf count (`LONG_TEXT_PARTS` = 3) decides between cards and
  the joined text; the joined text drops the leaf addresses; a node with a single child answers that child's card.
- Suggested fix: decide by the length of the text (not the number of leaves), and when the text is given, give it as its
  leaves `[{"address", "text"}]`; a node with one child opens the child.

### 6. A part address that does not exist is answered as "not a file I own" (low)
- Happened: `get fs://news/001#2` (no such part; the unit is readable) is answered as if the file were not the worker's.
  The worker cannot tell a wrong part from a missing right.
- Cause: `nextop/file_server/typed.py` `_open_typed`: `node_at` gives None for a missing part of a readable unit too, and
  the answer is `file_server_no_access`.
- Suggested fix: when the unit is readable, say the part does not exist and name its top parts (nothing leaks).

### 7. A test that hands its own adapters gets no default index, and no `query` tool, silently (low)
- Happened: tests that call `run_flow(..., adapters={"llm": ...})` leave the analyst without a `query` tool, although
  `nextop run` gives it (the default `bm25` index part is added only when the adapters are built from project.json).
- Cause: `nextop/runtime/flow.py` uses the given adapters as they are; `_index_parts` runs only inside `build_adapters`.
- Suggested fix: add the index parts to given adapters too, or have `nextop check` / the run say which file server has no
  index. The tests now name `{"index": {"bm25": make_index("bm25", ROOT)}}` (`tests/conftest.py`).

### Notes (tutorial changes, not platform problems)
- `news_search` returns the file name only (a long path was copied wrong by a model in the Korean run); `upload` finds a
  relative name in the block's files folder.
- `query` matches words: the analyst mission says to ask in the article's language (English here).
- Articles written on Windows have `\r\n` line ends; the paragraph check allows them (`\n\s*\n`).

## Phase 10: real run with the compiled wheel 0.4.0.dev6 and gpt-5.4-mini (2026-11-26)

Fresh venv with only the wheel (loads from `site-packages`, `.pyd`, 0.4.0.dev6), real Tavily search, local test SMTP. Records: `C:\Users\SHK\AppData\Local\Temp\claude\61d2a55c1c8ed559\7801ea38-cfcd-4c6c-a551-04091160998b\scratchpad\phase10ja\t02\runs\20261126-234911-4d1b` (18 model calls, 87,346 tokens, 60.6 s; the 0.4.0.dev5 Korean run had 20 calls and 72,621 tokens).

Status of the earlier items:
- Item 4 (`for_each` conversation writes the other items): fixed. The SpaceX conversation tried to save all four companies and the program refused it: `この会話は スペースX だけを扱います。その分だけを保存してください。...` (`blocks/analyst/attempt-1/tools.jsonl`); the next save held only SpaceX, and the mail has four companies with their own reasons.
- Item 5 (`get` text without addresses): fixed. `get fs://news/001` returns `{"card", "parts": [{"address": "fs://news/001#1.1", "text": ...}, ...]}`; the reasons cite paragraph addresses such as `fs://news/002#1.2` and the program copies the paragraph into the mail.
- Item 6 (missing part answered as "not a file I own"): not exercised in this run.
- Item 7 (no default `query` for given adapters): fixed in the platform; the tests pass (20).

New observations (not platform bugs):
- `query` with a Japanese question over an English article can return nothing (`passages: []`, "この索引には質問に合うものがありません。推測しないでください。"; three Micron articles) while the same kind of question found paragraphs for the SpaceX articles. The mission already asks for the question in the article's language; the model wrote Japanese anyway. The note in the answer is good: it made the model open the article with `get` instead.
- A cited paragraph can be page furniture that the search service put into the article text (`2. Best 0% APR Cards.`, `increase; green up pointing triangle`). The program copies it as it is. Cleaning articles belongs to `news_search` or the splitter of this project, not to the platform.
- The mission says to use different paragraphs when one article is used twice; for Apple (one article) both reasons cite `fs://news/010#1.2` and nothing refused it. Not checked by the program on purpose (no extra checks).

## nextop 0.4.0.dev9 (branch fs-graph, the new paragraphs splitter, 2026-11-27)

Checked with the compiled wheel 0.4.0.dev9 in a fresh venv (nextop from the installed `.pyd`, no source on the path):
`nextop check` OK on all 15 tutorials, `20 passed`, one real run with gpt-5.4-mini and Tavily (the key from the Korean
tutorial's `.env`, in the process only; evidence in scratchpad `phase14\realrun\t02_ja`).

- Ported from the Korean edition: `parts/splitter/paragraphs.py` is the new nextop example; the tests no longer name the
  index part (the run adds the default bm25 index by itself); the analyst mission says `get` on an article gives all its
  paragraphs with addresses. On this run's 6 articles: 19 paragraphs, longest 659 characters, none over 800, none under
  15.
- The Korean edition's `tavily.com` exclusion is not needed here: `search.include_domains` keeps the search to the US news
  sites of `stocks.json`, and `news_search` drops any other site.
- Run: 27 model calls (collector 4, analyst 23), 120,713 tokens, 56.5 s; 4 analyst saves refused (another company's
  items 3 times, 3 reasons for a "thin" company once); mail sent in Japanese (no Korean letters; the cited paragraphs are
  the English articles' own text). README sample replaced with this mail.
- Tutorial notes (not platform): each company's two reasons often cite the same paragraph (Apple, Micron; the mission
  asks for different paragraphs, not checked).
- No new platform problem.

## nextop 0.5.0（v0.5.0 版、2026-12-06）

0.5.0 のビルドで確かめました。`nextop check` は OK です。このチュートリアルで変わったこと:

- `project.json` `defaults` の `max_calls` が適用されるようになりました（0.4.0 ではすべてのワーカーに 40 回でした）。このチュートリアルの上限は 14 回で、実際の実行は上限内で終わりました。
- `{env:NAME}` で読み `"secrets"` に書いた値は、記録とコンソールで `<hidden>` と表示されます。隠していない `{env:}` の値は、`nextop check` がそのフィールドを示して警告します。
- `nextop run` は `run <id>: done` の後（開始に失敗したときも）`records: <実行フォルダー>` の行を表示します。
- LLM のアドレスを `.env` から読みます。`project.json` の `"base_url": "{env:LLM_BASE_URL}"` と `.env.example` の `LLM_BASE_URL=https://api.openai.com/v1` で、nextop 0.5.0 が作る新しいプロジェクトと同じです。
- チュートリアルの修正（プラットフォームではなくチュートリアルのバグで、v0.4.0 にもありました）: アナリストのチェック（`workers/analyst/checks.py` の `paragraph_errors`）が、段落が 1 つだけのセクションのアドレスを拒否していました。段落分割パーツはそのようなセクションに子を作らず、その文は見出し行で始まるため、チェックが空行で区切られたセクションと見なしたからです。チェックは空行と日付/URL の判定の前に見出し行（200 文字以下の `#` 行。分割パーツと同じ規則）を取り除くようになりました。短い有料記事は以前は引用できず、アナリストが呼び出し上限を使い切りました。
- メールの引用段落も同じように見出し行を取り除きます（`functions/mail_outlook.py`）。

## nextop 0.5.0 再確認（ブランチ naw-fixes-0.4.1 のコンパイル済み wheel、英語版の 2026-12-07 の修正の移植、2026-12-07）

利用者と同じ手順で確かめました: チュートリアルを `.venv`、runs、置き場なしでコピーし、`setup.bat <wheel>`（インストールされた `.pyd` の nextop 0.5.0）、`nextop check` OK（警告なし）、OpenAI gpt-5.4-mini と Tavily で実際の実行 3 回、メールは `outbox/` に保存（SMTP なし）。

| 実行 | 開始時の置き場 | モデル呼び出し | トークン | 時間 | 結果 |
|---|---|---|---|---|---|
| 20261207-101320-e0a4 | 空 | 20（アオイ 3、レン 17） | 91,095 | 49.5 秒 | 成功: 記事 6 本、README の例のメール |
| 20261207-101420-e1bf | 前の実行の 6 本 | 30（アオイ 3、レン 27） | 152,837 | 68.3 秒 | 失敗: スペースXの会話が同じ段落を二つの理由に使い、4 回差し戻されて上限 14 回を使い切った（下の修正: ミッションに一行）。アオイは保存済みのカード 6 本を `coverage` に書かなかった（残る点 1） |
| 20261207-101627-dfdb | 前の実行までの 14 本（ミッション修正のあと） | 15（アオイ 3、レン 12） | 83,810 | 45.0 秒 | 成功: `skipped_known` 10、新しい記事 4 本、保存済みのカードもすべて `coverage` に書いた。保存された出典 18 個はすべて別 |

ワーカーが受け取ったツール（`runs/<id>/file_servers/news/tools.json`）: アオイ `upload`、レン `get`、`list`、`query`、`grep`。英語版と同じです。

### 英語版から移したもの
- `tools/news_search.py`: 本文が 200 文字に満たないページを外す（`MIN_TEXT`、「Access Denied」のようなブロックのページ）。
- `workers/analyst/checks.py`: 見出しだけの部分は本文の段落ではない、一社の二つの理由が同じ段落を使わない（差し戻し文は日本語。その会社の理由の数の範囲も入れた）。`workers/analyst/worker.json`: `outlook.items` の説明を「この会話が扱う会社一社の項目だけを書きます（会社ごとに別の会話があります）。」に。
- `file_servers/news/file_server.json`: アクセス表（`collector`: read all、write、`"model": ["upload"]`。`analyst`、`mail_outlook`: read all）と共有の線一本 `collector -> analyst, mail_outlook`。`functions/mail_outlook.py` の `FILES_IN` のコメント。
- `workers/collector`: `coverage.items[].articles`（その会社の保存済み記事のアドレス）と、それを `sources.text` で確かめる `checks.py`（保存された記事全体か、二度書いていないか、状態が本数に合っているか。差し戻し文は日本語）。ミッションの手順 4、項目の書き方、スキーマの説明も同じように変えた。
- README: 例のメール（実行 1）、ツールの回数、時間、アクセス表、2 回目の実行、`for_each` の会話のツールはすべての記事に届くこと。

### 日本語版でさらに直したもの
- `workers/analyst/mission.md` の reasons[] の行に「一つの段落は一つの理由の根拠です。一つの段落に使いたい事実が二つあれば、一つの理由にまとめます。」を加えた。チェック（同じ段落の二度使い禁止）が求める行動を、ミッションが言っていなかった（「同じ記事を二度使うときは別々の段落を選びます」だけ）。実行 2 でモデルは一つの段落の二つの事実を二つの理由にし、差し戻されても同じ二つの理由を出し続けた（韓国語版の実行 1 も同じ）。実行 3 と韓国語版の実行 4 では、このチェックはかからなかった。英語版のミッションにはこの行がない。

### 確かめたこと
- 言語の混ざり: 実行 1 と 3 のメールの「ニュースの流れ」と理由の文に、ハングル、キリル文字、JIS X 0208 にない漢字はない。小文字の英単語は英語の根拠の段落の中だけ。
- アオイは保存済みの記事を開いていない（ツールは `upload` だけ）。

### 残る点（プラットフォームの問題ではない）
1. 2 回目の実行でアオイが入力の保存済みカードを `coverage` に書かず、本数が少なく数えられた（実行 2。実行 3 ではすべて書いた。韓国語版では 2 回とも抜けた）。チェックは書かれたアドレスだけを見て、抜けたアドレスには気づけない。保存済みの本数はプログラムが知っている値なので、たとえば `news_search` がその会社の保存済み記事のアドレスも結果に返せば、アオイはアップロードの結果と同じようにツールの結果から選べる。三つの版に共通する設計の変更なので、今回は変えていない。
2. 理由と根拠の段落の意味が合っているかはプログラムには判断できない（実行 1 のスペースXの 1 つ目の理由は、段落が理由を十分に示していないと自分で書いている）。

### プラットフォームの問題
- 新しいプラットフォームの問題はない。次のバージョンに回された問題は前と同じように見え、回避していない: `for_each` の会話の読むツールが他社の記事に届く（実行 1 のエヌビディアの会話で、レンが `get fs://news/003`（アップル）と `fs://news/006`（スペースX）を開いた）。

## 二回目の修正（同じ wheel、ブランチ naw-fixes-0.4.1 の 9a84ff8、2026-12-07）

この修正でのオーナーの決定: プログラムが知っている値はプログラムが運び（保存済みの記事のアドレスをモデルが書き写したり選んだりしない）、「一社の二つの理由が同じ段落を根拠にしない」規則はなくす。利用者と同じ手順で確かめました: チュートリアルを `.venv`、runs、置き場なしでコピーし、`setup.bat <wheel>`（インストールされた `.pyd` の nextop 0.5.0）、`nextop check` OK、OpenAI gpt-5.4-mini と Tavily で実際の実行 2 回、メールは `outbox/` に保存（SMTP なし）。証拠: スクラッチパッド `tut_runs\ja_tutorial_02_stock_news_fix2`。

| 実行 | 開始時の置き場 | モデル呼び出し | トークン | 時間 | 結果 |
|---|---|---|---|---|---|
| 20261207-113204-4114 | 空 | 17（アオイ 3、レン 14） | 81,486 | 41.7 秒 | 成功: 記事 11 本、会社ごとにタグで数えた。アップルとスペースXで同じ段落を使い、メールは「理由 1 と同じ段落です」。README の例のメール |
| 20261207-113505-7322 | 実行 1 の 11 本 | 13（アオイ 2、レン 11） | 59,954 | 20.5 秒 | 成功: `skipped_known` 2、2、3、2、新しい記事 0 本、保存済みの記事はすべて数えられた（エヌビディア 4、アップル 2、マイクロン 3、スペースX 2）、同じ記事の二重保存なし |

実行 1 は下のタグのチェックを加える前の `fill.py`（一覧と状態だけ）で動き、実行 2 にはタグのチェックが入っています。タグのチェックは差し戻しを足すだけでメールを変えないので、実行 1 を README の例に使いました。

### 直したもの（三つの版で同じ）
- `workers/collector`: `coverage.items[].articles` と `status` を自動の項目（`worker.json` の `"auto": "fill"`）にし、新しい `fill.py` が書きます。アオイのファイルサーバーのビュー（`ctx["file_servers"]["news"].get("fs://news")`、ページごと）で保存済みの記事のカードを読み、会社ごとにタグにその会社名がある記事を並べ、本数から状態を決めます。前の修正の残る点 1（2 回目の実行でアオイが保存済みのカードを書かず、本数が少なく数えられた）はこれで解けました。`checks.py` には「会社ごとにちょうど一回」だけを残しました（前に確かめていた値は、今はプログラムが書きます）。ミッションと説明も、アオイは note だけを書き、残りはプログラムが書くと変えました。
- `workers/collector/fill.py` は、今回の実行で上げたのにタグに計画の会社名がない記事を差し戻します。タグがアオイの唯一の参照になったので、許された名前でなければなりません。英語版の実行 2（このチェックの前）で、Apple の検索が見つけた NVIDIA の記事 2 本がタグなしで保存されました。タグのない記事はどの会社にも数えられず、レンのすべての `for_each` の会話の一覧に出ます。今回の実行の記事は、検索ツールが今回の実行で出したページのアドレス（ブロックのファイルフォルダーの `offered_urls.json`、`view.by_source`）で見つけます。同じファイルを同じタイトルでもう一度上げるとタグが加わります（プラットフォームの置き場がタグをまとめる）。実際の実行ではこの場合は起きず、小さな代わりのビューで `fill` を直接呼んで確かめました（一覧、状態、差し戻しの文）。
- `workers/analyst/checks.py`: 同じ段落の二度使いを禁じる規則をなくしました（コードと `RULES`）。根拠の段落はこれまでどおり、存在し、レンが読めて、本文の段落でなければなりません（見出しだけ、日付とURLの行、いくつもの段落を含む部分は不可）。前の修正の実行 2 で上限 14 回を使い切ったのは、この規則のためでした。
- `functions/mail_outlook.py`: 前の理由と同じ段落を使う理由は `根拠の段落: 理由 1 と同じ段落です` と載せます（テキストと HTML）。プログラムが正規化したアドレスを比べます。
- `workers/analyst/mission.md`: 「同じ記事を二度使うときは別々の段落を選びます。一つの段落は一つの理由の根拠です。一つの段落に使いたい事実が二つあれば、一つの理由にまとめます。」を「理由ごとに、その理由を実際に示している段落を根拠にします。ほかの理由と同じ段落でもかまいません。」に変えました（なくした規則のためにあった文）。
- `tools/news_search.py`: エラーの文で、アオイに状態を none にするよう言わなくなりました（状態はプログラムが決める）。

### 確かめたこと
- 書き写した記事なし: アオイのアップロードはすべて `file` だけ。保存された出典 11 個はすべて別。
- 言語の混ざり: 実行 1 と 2 のメールの「ニュースの流れ」と理由の文に、ハングルやキリル文字はない（根拠の段落は英語の原文）。
- 差し戻された保存: 2 回の実行で 0 回。

### 残る点（プラットフォームの問題ではない）
1. どれがその会社の記事か、段落が理由を示しているかはモデルの判断です。実行 1 でアオイは WSJ の「Jensen Huang in the Hot Seat」（エヌビディアの記事）をアップルの記事として上げました（レンは根拠にしなかった）。スペースXの三つの理由はすべて一つの段落を根拠にしました（記事は 2 本あった）。
2. 実行 2 でアオイは新しい記事を 1 本も上げませんでした（エヌビディアは保存済み 4 本で、ミッションの「一社につき最大 4 本」に合う。マイクロンには新しい本当の記事が 2 本あった）。保存済みの記事は数えられているので、メールは作られました。

### プラットフォームの問題
- 新しいプラットフォームの問題はない。次のバージョンに回された問題 (a) は前と同じように見え、回避していない。
