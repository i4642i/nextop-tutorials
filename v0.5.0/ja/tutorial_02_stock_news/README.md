# チュートリアル 2. 毎朝届く「明日の株価見通し」メール

> **投資の勧誘ではありません · ニュースから作った見通しです**

米国の金融ニュースサイトからエヌビディア、アップル、マイクロン、スペースXの最新記事を集め、会社ごとに次の取引日の方向（上昇・横ばい・下落）と理由を書き、理由ごとに記事の段落を一つ根拠として付けて（段落はプログラムが原文のまま写します）、一通のメールで送るフローです。仕事をするのは二人のワーカー（収集と分析）で、メールはプログラムが書きます。

これは日本語版です。対象は米国株4銘柄だけで、記事は米国のニュースサイトの英語記事、メールは日本語です。根拠の段落は記事の原文（英語）のまま載せ、理由の文は日本語で書きます。色は米国株なので米国の株価ページと同じ（上昇が緑、下落が赤）にしています。英語版（`../../en/tutorial_02_stock_news`）は同じ4銘柄を英語で、韓国語版（`../../ko/tutorial_02_stock_news`）はサムスン電子、SKハイニックス、NVIDIA、SpaceX を韓国語で扱います。

## 最後にできあがるもの

アオイ（ニュース収集担当）は会社ごとにニュースを一回だけ検索し、本当の記事だけを選んでファイルサーバー `news` に上げます（会社名のタグ付き。すでに保存されているアドレスの記事は二度と上げません）。会社ごとにどの記事が保存されているかと状態（ok、thin、none）は、そのタグを見て**プログラム**が書きます（`workers/collector/fill.py`）。前の実行で保存された記事も数え、アオイはアドレスを書き写しません。レン（株価見通しアナリスト）は一社ずつ別々に会話し（その会話の入力には、計画のほかはその会社の記事のカードと、収集の状態の入った下見の結果の一行だけが並びます）、方向と理由を書き、理由ごとに、根拠になる記事の段落のアドレス（`fs://news/003#1.2`）を付けます。レンは引用を書き写しません。段落の本文は**モデルではなくプログラム**が記事から取ってメールに入れ、レンが書いたアドレスが記事全体や見出しだけの部分、日付とURLの行ではなく本文の段落1つであるかどうかも、プログラムが確かめて、違えば差し戻します。二つの理由が同じ段落を根拠にしてもかまいません。そのときメールは段落を一度だけ載せ、「理由 1 と同じ段落です」と書きます。理由の文が日本語になっているか（中国語・韓国語・ロシア語の文字や、名前以外の英単語が混ざっていないか）もプログラムが確かめます。メールはプログラムが書きます。タイトル、日付、アドレスは保存された記事ファイルから読み、モデルが入力したアドレスは信用しません。

スペースXは2026年6月に Nasdaq に上場しました（SPCX）。上場していない会社を加えると、メールには株価がないことが書かれ、方向はニュースの雰囲気だけ（好材料が中心・まちまち・材料少なめ・悪材料が中心）で書かれます。

**実際の実行例（モデル: OpenAI の `gpt-5.4-mini`、nextop 0.5.0）。** 2026-12-07（月）に、空の記事置き場から実際の検索（Tavily）と実際のモデルで作られたメールです。記事とモデルによって毎回変わります。月曜に実行したので、次の取引日は火曜（12月8日）です。

件名: `[株価見通し テスト] 2026-12-08 (火) エヌビディア 下落、アップル 横ばい、マイクロン 横ばい、スペースX 上昇`（`[株価見通し テスト]` はテストモード `MAIL_TEST_MODE=1` のときだけ付きます。メールはテキストと HTML の両方で送られ、同じ内容が `outlooks/2026-12-08.txt` と `.html` に保存されます。）

```
※ 投資の勧誘ではありません · ニュースから作った見通しです

2026-12-08 (火) の株価見通し（ニュース収集日 2026-12-07 (月)）

▼ エヌビディア: 下落
▶ アップル: 横ばい
▶ マイクロン: 横ばい
▲ スペースX: 上昇

## エヌビディア（Nasdaq: NVDA） · 下落
ニュースの流れ: AI株の売り圧力に加え、対中流出疑惑と10-Q提出遅延、内部統制の弱点が重なって不透明感が強いです。
1. AI関連株の売りが広がり、OpenAIの収益目標未達を受けてエヌビディア株も大きく下落しています。
   記事: Nvidia stock drops amid renewed AI trade jitters - Yahoo Finance（2026-12-04）
   https://finance.yahoo.com/technology/article/nvidia-stock-drops-amid-renewed-ai-trade-jitters-145428155.html
   根拠の段落: "2. Best 0% APR Cards. Nvidia (NVDA) stock fell more than 7% in early trading Friday, following the rest of the AI trade lower on news that OpenAI missed revenue targets for the fou ..."
2. CEOの議会証言を受けて、中国へのチップ流出疑惑への注目が強まり、投資家の警戒感が高まっています。
   記事: NVIDIA shares fall almost 9% after Huang says chips were likely smuggled into China - Yahoo Finance（2026-12-04）
   https://finance.yahoo.com/markets/stocks/articles/nvidia-shares-fall-almost-9-155100618.html
   根拠の段落: "2. Best 0% APR Cards. Jensen Huang, chief executive of Nvidia Corp (NASDAQ:NVDA, XETRA:NVD), told US senators on Thursday that he believed computers containing the company's AI chi ..."
3. 四半期報告の提出遅延と内部統制の重大な弱点が示されており、開示面の不透明感が重なっています。
   記事: Nvidia Delays Quarterly Report Due to Material Weaknesses in Internal Controls - WSJ（2026-12-04）
   https://www.wsj.com/finance/regulation/nvidia-delays-quarterly-report-due-to-material-weaknesses-in-internal-controls-4543b645
   根拠の段落: "Nvidia NVDA -7.81%decrease; down pointing triangle said Friday that it was unable to file its quarterly report with the Securities and Exchange Commission by the intended deadline ..."

## アップル（Nasdaq: AAPL） · 横ばい
ニュースの流れ: AppleはAI時代に向けてiOSやApp Storeの見直しを進める一方、iPhoneの既存路線をどう再設計するかが焦点です。
1. AppleはAI時代に向けてiOSのソフトウェアを作り直す必要があるとされており、iPhoneを置き換える話ではないため、次の取引日に大きく一方向へ動く材料は限定的です。
   記事: Apple Needs to Reinvent iOS for AI, Not Replace the iPhone - Bloomberg.com（2026-12-06）
   https://www.bloomberg.com/news/newsletters/2026-12-06/apple-discusses-ai-agent-app-store-exploring-leather-like-techwoven-replacement
   根拠の段落: "# Apple Needs to Reinvent iOS for AI, Not Replace the iPhone. The company discusses building an App Store for AI agents. This article is for subscribers only. Apple needs to rethin ..."
2. AIエージェント向けのApp Storeを検討している一方で、記事では既存の戦略の見直しが中心で、具体的な業績や出荷改善の情報は示されていません。
   記事: Apple Needs to Reinvent iOS for AI, Not Replace the iPhone - Bloomberg.com（2026-12-06）
   https://www.bloomberg.com/news/newsletters/2026-12-06/apple-discusses-ai-agent-app-store-exploring-leather-like-techwoven-replacement
   根拠の段落: 理由 1 と同じ段落です

## マイクロン（Nasdaq: MU） · 横ばい
ニュースの流れ: メモリ市場の強さを背景に見方は割れる一方で、AI関連の売り圧力や2028年の供給増への懸念が出ています。
1. AI関連のメモリ株が全体的に弱含みで、OpenAIの収益報道をきっかけにMicron株が下落しており、短期の売り圧力が残りそうです。
   記事: A 64-Year-Old Who Bought 1,000 Micron Shares at $234 Just Watched a Report on OpenAI’s Revenue Send It Down 5%. Here’s What’s Left of His $493,000 Gain - Yahoo Finance（2026-12-04）
   https://finance.yahoo.com/markets/stocks/articles/64-old-bought-1-000-185228330.html
   根拠の段落: "# A 64-Year-Old Who Bought 1,000 Micron Shares at $234 Just Watched a Report on OpenAI’s Revenue Send It Down 5%. * Micron (MU) slid 5% to $727 after a report showed OpenAI's reven ..."
2. 一方で、Goldman SachsはMicronをBuyに引き上げており、当面のメモリ市場の追い風は続く見方も示されています。
   記事: Goldman Sachs breaks from Micron’s CEO with a blunt 2028 verdict - Yahoo Finance（2026-12-05）
   https://finance.yahoo.com/markets/stocks/articles/goldman-sachs-breaks-micron-ceo-180700471.html
   根拠の段落: "# Goldman Sachs breaks from Micron’s CEO with a blunt 2028 verdict. After a rough two-month stretch left the memory chipmaker around 39% below its June peak of $1,255, shares shot ..."
3. ただし同じ記事で、2028年に新たな供給が増えて価格が下押しされる懸念も示されており、強弱材料が拮抗しています。
   記事: Goldman Sachs breaks from Micron’s CEO with a blunt 2028 verdict - Yahoo Finance（2026-12-05）
   https://finance.yahoo.com/markets/stocks/articles/goldman-sachs-breaks-micron-ceo-180700471.html
   根拠の段落: "Goldman parted ways with CEO Sanjay Mehrotra over whether fresh industry supply could potentially cool off the memory supercycle in 2028, challenging management's boldest multi-yea ..."

## スペースX（Nasdaq: SPCX） · 上昇
ニュースの流れ: 宇宙向けデータセンター計画が前進しており、事業拡大期待が強まっています。
1. 宇宙向けデータセンターの送付を始める見通しで、事業拡大期待が高まっています。
   記事: SpaceX shares to nearly double as it starts sending data centers to space, says Bernstein - CNBC（2026-12-04）
   https://www.cnbc.com/2026/12/04/spacex-shares-to-double-on-space-data-center-plans-says-bernstein.html
   根拠の段落: "SpaceX is poised to begin sending critical data center infrastructure to space, which may help its shares nearly double, according to Bernstein. The investment firm has an outperfo ..."
2. BernsteinがSpaceXに対して強気評価を示し、株価がほぼ倍増する可能性に言及しています。
   記事: SpaceX shares to nearly double as it starts sending data centers to space, says Bernstein - CNBC（2026-12-04）
   https://www.cnbc.com/2026/12/04/spacex-shares-to-double-on-space-data-center-plans-says-bernstein.html
   根拠の段落: 理由 1 と同じ段落です
3. FCCが宇宙へのオービタルデータセンター計画を認可しており、計画実行への障害が一つ減っています。
   記事: SpaceX shares to nearly double as it starts sending data centers to space, says Bernstein - CNBC（2026-12-04）
   https://www.cnbc.com/2026/12/04/spacex-shares-to-double-on-space-data-center-plans-says-bernstein.html
   根拠の段落: 理由 1 と同じ段落です

※ 投資の勧誘ではありません · ニュースから作った見通しです。根拠の段落は、ワーカーが選んだ記事の段落を、プログラムが原文（英語）のまま写したものです。
```

（読みやすさのため、根拠の段落は約 180 文字で `...` と縮めています。メールには段落の全文があります。全文は自分で実行したあと `outlooks/` にあります。）

**「根拠の段落:」の行は、レンが書いたのではなく、プログラムが記事から段落を原文（英語）のまま入れたものです。** レンが書いたのは理由の文（`point`）と段落のアドレス（`fs://news/002#1.2` のような `source`）だけで、プログラムがそのアドレスの段落を保存された記事から取って、メールに入れます。書き写しミスはありません。前の理由と同じ段落なら、段落をもう一度載せず「理由 1 と同じ段落です」と書きます。この実行では、アオイが 4 回の検索の結果から 11 本を選んで `news` に上げました（Yahoo Finance、Investor's Business Daily、WSJ、Bloomberg、Barron's、CNBC の記事。どれも `stocks.json` の米国のニュースサイトです）。

このメールで読んで気づいた点（検査では見つけられないものです）:
- 日本語は読みやすく、中国語・韓国語は混ざっていません（英語は会社名、製品名、OpenAI、Goldman Sachs、FCC のような名前だけです）。
- アップルの二つの理由と、スペースXの三つの理由は、それぞれ一つの段落を根拠にしています（メールでは「理由 1 と同じ段落です」）。スペースXには記事が 2 本ありましたが、レンは CNBC の一段落だけを使いました。
- 根拠の段落には、記事の取り込み時に混ざった表示用の文字（「2. Best 0% APR Cards.」など）が残っています。これは検索結果（Tavily）の本文にあったものを、段落としてそのまま写した結果で、レンの間違いではありません。
- アオイがアップルの記事として上げた 2 本のうち 1 本（WSJ「Jensen Huang in the Hot Seat」）はエヌビディアの記事です（どれがその会社の記事かはモデルの判断です）。レンはこの記事を根拠にしませんでした。

**レンのツールの使い方**（`tools.jsonl`）: レンのモデル呼び出し 14 回で、`get` を 18 回、`query` を 4 回使いました（`query` には記事のアドレスと記事の言語の質問）。記事を `get` で開くと、段落がアドレスと本文の組で返ります（`fs://news/003#1.2` など）。この実行では差し戻された保存はありませんでした。ほかの実行では、モデルが一社の会話で他社の見通しも一度に保存しようとすると、プログラムが「この会話は エヌビディア だけを扱います。その分だけを保存してください」のように差し戻します（そのあと正しく保存します）。

**アオイのツールの使い方。** アオイのモデルがニュースファイルサーバーで使えるのは `upload` だけです（`file_servers/news/file_server.json` のアクセス表 `access`。下の「しくみ」を参照）。アオイは検索し、選んだ記事を会社名のタグ付きで上げ、`coverage` に会社ごとの一文（`note`）を書きます。会社ごとの記事のアドレス（`articles`）と状態（`status`）は自動の項目（auto field、`workers/collector/worker.json` の `"auto": "fill"`）です。アオイのモデルには見えず、保存のたびに `workers/collector/fill.py` が、タグがその会社名の保存済みの記事（今回上げたものと前の実行で保存されたもの）を書き、本数から状態を決めます（2 本以上 ok、1 本 thin、0 本 none）。今回上げた記事のタグに計画の会社名がなければ、プログラムは数えられないのでアオイに差し戻します（同じファイルを同じタイトルでもう一度上げると、タグが加わります）。アオイが選んだのに上げなかった記事は保存されていないので、数に入りません。

**プログラムが根拠の段落をどう確かめるか。** 理由の `source` が記事全体（`fs://news/001`）、見出しだけの部分、日付とURLの行だったりすると、チェック（`workers/analyst/checks.py`）は差し戻します。たとえば記事全体のアドレスなら、次のようになります:

```
エヌビディア: source「fs://news/001」は記事全体です。記事の段落を1つ選んでください（query や get の結果にある fs://news/003#1.2 のようなアドレスです）
```

段落は、`parts/splitter/paragraphs.py`（nextop の例の分割パーツをこのプロジェクトに置いたもの）が、見出しごとのセクションと、空行で区切った段落に分けたものです。検索（Tavily）の本文には空行がないことが多いので、800 文字を超えるかたまりは文の終わりで約 400 文字ずつに分けます（文は切りません）。200 文字を超える「#」の行は見出しではなく本文として扱います。段落の中に空行はありません。アナリストのチェックは、空行の入った根拠を記事全体かセクションとして差し戻すからです。そのため、空行にはさまれた短いかたまり（相場ページの数字一つ、「24.46%」など）も、そのまま一つの段落です。文の終わりは「. ! ?」のほかに「。！？」も見るので、日本語の記事にもそのまま使えます（この例の記事は英語です）。分け方は記事の書き方で決まるので、プラットフォームには入れず、プロジェクトに置いてあります。

収集の状態に合わない理由の数や、日本語になっていない文も差し戻します。

**かかった時間**（`gpt-5.4-mini`、OpenAI の API と Tavily の検索、2026-12-07、nextop 0.5.0、空の記事置き場。環境によって大きく変わります。数字は `runs/<run>/cost.json` から）:

| 仕事 | 回数・時間 |
|---|---|
| アオイ: 検索4回 + 記事の選択 + 11本のアップロード | モデル呼び出し 3回（13,548 トークン） |
| レン: 下見 + 会社ごとの見通し（`get` 18 回、`query` 4 回、保存 5 回: 差し戻し 0 回。一社の会話でいちばん多くて 5 回、上限 14 回） | モデル呼び出し 14回（67,938 トークン） |
| 実行全体 | モデル呼び出し 17回、81,486 トークン、41.7秒 |

## 時間と必要なもの

およそ1時間です。できあがったプロジェクトを読み、設定を入れて実行します。

- Python 3.11〜3.13 と nextop 0.5.0: 下の 0 の `setup.bat` がすべてインストールします（手動なら `pip install -r requirements.txt`）。このチュートリアルは nextop 0.5.0 のファイルサーバー（タイプフォルダー、共通ツール）で書かれています。`requirements.txt` は nextop 0.5.0 に固定し、`project.json` の `"nextop": ">=0.5,<0.6"` がこのプロジェクトに必要なバージョンを示します（別のバージョンだと `nextop check` が直し方を知らせます）。すでに別の nextop が入っている場合は `setup.bat` が 0.5.0 に入れ替え、最後にインストールされたバージョンを表示します。
- OpenAI API のキー（既定。ほかの OpenAI 互換 API でも動きます。下の設定を参照）
- Web 検索のキー: [Tavily](https://tavily.com) の `TAVILY_API_KEY`（1回の実行で4回検索します）
- メールアカウントの SMTP 設定（任意。なければメールは `outbox/` に .eml ファイルとして保存され、見通しは `outlooks/` に残ります）

手順 0〜1 はモデルも検索キーもなしですぐにできます。このチュートリアルにはキーが 2 つ必要です: OpenAI API のキー（`LLM_API_KEY`）と Tavily の検索キー（`TAVILY_API_KEY`）。どちらかがないとプログラムは動きません。これは正常な動きです。

## ここで学べる nextop の機能

- 二人のワーカー（アオイ、レン）とプログラムのブロック（`plan`、`mail_outlook`）を組み合わせたフロー
- ツールで外から取ってくる: Web 検索はファイルサーバーではなくプロジェクトのツール（`news_search`）で、ワーカーは選んだ記事だけを上げます
- 残るファイルサーバー（`lifetime: project`）とタグ・有効期限（`expire_after`）: 記事は7日間保存され、会社名がタグになります
- タイプフォルダーと分割パーツ: `types/articles/type.json`（md の記事、段落で分ける、最初の一文を地図にする）と、プロジェクトの `parts/splitter/paragraphs.py`
- 共通ツール `upload`、`query`、`get`: アオイは `upload` で記事を上げ、レンは `query` で記事の段落を探し、段落のアドレスを理由に付けます
- ステップと `for_each`: レンはまず全社のニュースを下見し（scan）、そのあと会社ごとに別々に会話します（judge）。一つの会話の入力に並ぶのはその会社の記事のカードと下見の結果の一行だけです。全社の記事のアドレスが入った収集結果（`coverage`）は受け取りません（ただし読むツールは、レンが読めるすべての記事に届きます）
- アクセス表（`file_server.json` の `access`）: だれがニュースファイルサーバーを読み書きできるか、ワーカーのモデルがどのツールを受け取るか（`model`）を決めます。アオイのモデルは `upload` だけを受け取り、アオイの検索ツールは保存済みのページのアドレスを読めます。レン（`get`、`list`、`query`、`grep`）とメールの関数は読むだけです
- 自動の項目（auto field、`"auto": "fill"`）と `fill.py`: 会社ごとの保存済みの記事と状態（レンの下見の結果に写す状態も）のように、プログラムが知っている値はプログラムが書き、モデルは判断が要るものだけを書きます
- プログラムのチェック（`checks.py`）: 理由の `source` が本文の段落1つのアドレスかを、モデルなしで確かめます
- 日本語の言語パック（`"language": "ja"`）: nextop がワーカーに渡す文やチェックの差し戻し文が日本語になります
- ファイルを受け取る関数（`FILES_IN`）: メールの関数が読める記事ファイルと段落（`parts`）を自分で読み、タイトル、アドレス、根拠の段落を取ります
- 同じ記事を二度保存しない（ページのアドレスで重複を除く）

## 手順

このフォルダー（`ja/tutorial_02_stock_news`）で PowerShell を開きます。

### 0. インストール: setup.bat を実行する

このフォルダーの `setup.bat` をダブルクリックするか、PowerShell で `.\setup.bat` を実行します。最初の 1 回で、このチュートリアルに必要なものをすべて自動でインストールします。

- Python 3.11〜3.13 を探します。なければ winget で Python 3.12 をインストールします（そのあと新しいターミナルを開いて `setup.bat` をもう一度実行）
- このフォルダーに仮想環境 `.venv` を作り、`requirements.txt`（nextop など）をインストールします。`setup.bat C:\ダウンロード\nextop-0.5.0...whl` のように wheel ファイルのパスを渡すと（または環境変数 `NEXTOP_WHEEL`）、nextop だけをそのファイルでインストールします。wheel は Python のバージョンに合っている必要があります（`cp311` なら Python 3.11）
- `.env` がなければ `.env.example` をコピーして作り、記入する名前だけを表示します。キーの値は自分で `.env` に書きます

何度実行しても大丈夫です（すでにある `.venv` と `.env` はそのまま残します）。以下のコマンドは仮想環境を有効にしてから実行します。

```powershell
.venv\Scripts\activate
```

手動でインストールする場合:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 1. フォルダーを見る

```
project.json          プロジェクトの設定（LLM の接続、言語 ja）
stocks.json           4社（名前、ティッカー、上場かどうか、検索語）と検索の設定
workers/collector     アオイ: ニュース検索、記事の選択、アップロード（fill.py: 会社ごとの保存済みの記事と状態）
workers/analyst       レン: 会社ごとの方向と理由（段落チェックと日本語チェック付き、fill.py: 下見の結果に会社ごとの状態）
tools/news_search.py  Web 検索ツール（Tavily）。新しい記事だけをファイルに保存して一覧を返します
functions/plan.py     最初のブロック: 見通しの対象日（週末のあとは月曜）と会社
functions/mail_outlook.py   最後のブロック: メール（テキスト + HTML）を作って送ります
functions/_news.py    設定、検索、メール（補助）
file_servers/news     記事の保管場所（7日間保存）: file_server.json（だれが何をできるか）+ types/articles/type.json
parts/splitter/paragraphs.py   記事を見出しと段落に分ける分割パーツ（例のコピー）
flows/daily_outlook.json    plan -> アオイ -> レン -> メール
```

### 2. 設定を入れる

```powershell
copy .env.example .env
```

（メモ帳で `.env` を作るときは「UTF-8」で保存してください。）そのあと下の「設定」のとおりに入れます。

### 3. フローを確かめる

```powershell
nextop check
```

`OK: stock news outlook (workers 2, tools 1, flows 1, file servers 1)` と出ます（nextop のコマンドの表示は英語です）。

### 4. 実行する

キーがないと、最初のモデル呼び出しで `API key missing: set LLM_API_KEY in the environment or .env` と出て止まります。

```powershell
nextop run --flow daily_outlook
```

1〜2分後に `run <id>: done` と出ます。最初は `MAIL_TEST_MODE=1` なので、メールは `OFFICE_EMAIL` にだけ届きます。

### 5. 結果を見る

- `OFFICE_EMAIL` の受信箱: 上のようなメール（件名は `[株価見通し テスト]` で始まります）
- `outlooks/<日付>.txt` と `.html`: 同じ内容。ファイル名は見通しの対象日なので、同じ対象日でもう一度実行すると上書きされます（メールは実行ごとにメールボックスか `outbox/` に残ります）
- `outbox/mail_<時刻>.eml`: SMTP を設定していないときのメール（メールソフトで開けます）
- `file_servers/news/store/`: 保存された記事（`items/` が記録、`files/` が記事の本文）。会社名のタグ付き
- `runs/<run id>/`: フローの記録。どのブロックにも `inputs.md`（モデルが受け取ったもの）、`calls.jsonl`（モデルの呼び出し）、`tools.jsonl`（ツールの呼び出しとチェックが差し戻した文）があります。チェックが差し戻したものは、`tools.jsonl` の `save_output` の行に `refused_by: program` として残ります

もう一度実行してみてください。アドレスがすでに保存されている記事はツールが外し（`skipped_known`）、新しい記事だけが上がります。アオイの入力には保存済みの記事のカード（タイトル、アドレス、タグ）が並びます。アオイはそれをもう一度上げず（アオイのモデルは `upload` しか持たないので、保存済みの記事を開けません）、プログラムがタグを見てその会社の記事として数えます。1回の実行で検索は4回（会社ごとに1回）です。2026-12-07 の 2 回目の実行（記事 11 本が保存済み）では、ツールが保存済みの記事 9 本を外し（`skipped_known`: エヌビディア 2、アップル 2、マイクロン 3、スペースX 2）、アオイは新しい記事を上げませんでしたが、保存済みの記事はすべて会社ごとに数えられ（エヌビディア 4、アップル 2、マイクロン 3、スペースX 2）、同じ記事が二度保存されることはありませんでした。

### 6. 自分で変えてみる

- `stocks.json` の会社を変えたり加えたりする（名前、ティッカー、上場かどうか、検索語）と、アオイとレンはそれを扱います。ツールとワーカーはそのままです
- `stocks.json` の `search.include_domains` でニュースサイトを変える（検索はそのサイトだけを対象にし、ツールはほかのサイトのページを外します）
- `workers/analyst/mission.md` でレンの基準（上昇と横ばいの分かれ目など）を変える

## しくみ

```
plan（プログラム）  今日、次の取引日（週末のあとは月曜）、会社
   |
   +--> アオイ（collector）  <-- ツール: news_search（Tavily、会社ごとに1回、米国ニュースサイトだけ、新しい記事をファイルに保存）
   |        本当の記事だけをニュースファイルサーバーに上げる（upload、タグ: 会社名）
   |        fill.py（プログラム）: 会社ごとにタグで見つけた保存済みの記事と、その本数から ok / thin / none
   |        v   coverage: 会社ごとに一文（アオイ）+ 記事アドレス + 状態（プログラム）
   +--> レン（analyst）     <-- アオイが上げた記事（news）
   |        ステップ 1 scan: 会社ごとのニュースの大きな流れ（fill.py が coverage から会社ごとの状態を写す）
   |        ステップ 2 judge（for_each）: 会社ごとに一つの会話、入力には計画のほかはその会社だけ（記事のカード、下見の結果の一行。coverage は受け取らない）
   |             記事ごとに query で段落を探す -> 方向 + 理由（根拠の段落のアドレス）
   |             checks.py: source が本文の段落1つ（paragraph_errors）、理由の数、日本語の文
   |        v   outlook
   +--> mail_outlook（プログラム）  記事ファイルからタイトル、日付、アドレス、根拠の段落を読んでメールを書く --> 送る
```

- アオイがツールに渡すのは会社名だけです。検索語（英語）とニュースサイトは `stocks.json` にあり、アオイは結果を読んで選ぶだけです。
- 記事ファイル（タイトル、日付、アドレス、本文）はツールが書きます。アオイはそれを変えずに上げます。120 文字を超えるタイトルは、長い見出しでも、本文全体をタイトルとして返すページでも、語の切れ目で切って「...」を付け、タイトルのないページはアドレスをタイトルにします。
- 本文が 200 文字に満たないページはツールが外します（「Access Denied」のようなブロックやエラーのページ。根拠にできる段落がありません）。
- すでに保存されているアドレスはツールが外します。ツールは保管フォルダーを開かず、ファイルサーバーのビュー（`ctx["file_servers"]["news"].sources()`）に尋ねます。同じ記事のアドレスが、追跡用のパラメーター（`utm_...`、`fbclid`、`gclid`）、`#...` の部分、末尾の `/` だけ違うときは、一つのアドレスです。そのほかのパラメーターはサイトによって別のページを指すので残します。そのため、別のパラメーターが付いたアドレス（たとえば `?eafs_enabled=false`）で同じ記事が来ると、もう一度保存されます。
- だれが何をできるかは `file_servers/news/file_server.json` のアクセス表（`access`）が決めます。アオイはすべて読めて書けますが、`"model": ["upload"]` なので、アオイのモデルが受け取るのは `upload` だけで、アオイのツール（手）はアオイの読む権利で保存済みのアドレスを読みます。レンと `mail_outlook` はすべて読めます。`model` の一覧がないとアオイのモデルにも `get` が渡り、2 回目の実行で保存済みの記事を開いて自分で打ち直した写しを上げたことがありました（英語版、2026-12-07）。共有の線 `collector -> analyst, mail_outlook` はフローの順番のために残してあり、アクセス表があるときは権利を与えません。
- 会社ごとの保存済み記事のアドレスと状態は、プログラムが `coverage` に書きます（`workers/collector/fill.py`、自動の項目）。タグがその会社名の記事を、今回の実行と前の実行の両方から探します。置き場の事実なので、モデルは書き写しも選びもしません。アオイが付けたタグが唯一の参照なので、今回上げた記事のタグに計画の会社名がなければ差し戻します。
- レンは理由ごとに、根拠になる段落のアドレスを付けます（`query` や `get` の結果にあるアドレスをそのまま写します）。プログラムがそのアドレスを確かめ、記事全体、見出しだけの部分、日付とURLの行なら差し戻します。一社の二つの理由が同じ段落を使ってもかまいません（段落が理由を示しているかはモデルの判断で、これを禁じる規則があったときは、理由を示さない段落を選ぶことがありました）。そのときメールは段落を繰り返さず、前の理由を指します。モデルが判断するチェックはありません。質問（`query` の `question`）は記事の言語（ここでは英語）で書きます。検索は言葉が合う段落を探すからです。
- 日本語チェックもプログラムです。理由の文と「ニュースの流れ」にかながあるか、漢字が日本語の漢字（JIS X 0208）か、ハングルやキリル文字がないか、名前以外の小文字の英単語がないかを見ます。英語の根拠の段落は見ません。
- メールの記事タイトル、日付、アドレス、根拠の段落は、プログラムが記事ファイルとそのファイルの段落（`parts`）から読みます。モデルが入力したアドレスや文は使いません。
- 一回の実行で、モデルの入力に並ぶのは一度に一社だけです（`for_each`）。入力が小さく保たれます。nextop が絞るのは記事のカードの一覧（タグで）と下見の結果（会社で）で、線で受け取る入力は絞りません。そのため judge のステップは `coverage` を受け取らず（`workers/analyst/worker.json` の `"inputs": ["brief"]`）、理由の数に要る状態は `workers/analyst/fill.py` が下見の結果の会社ごとに写しておきます。レンの読むツールは他社の記事にも届きます（会話ごとの読む範囲は次の nextop のバージョンで入ります）。

## 設定

### LLM（`project.json`、`workers/*/worker.json`、`.env`）

既定は OpenAI API です。`.env` の `LLM_BASE_URL` は `https://api.openai.com/v1`（`project.json` が `"base_url": "{env:LLM_BASE_URL}"` で読みます）、各 `workers/*/worker.json` の `"model"` は `gpt-5.4-mini` です。`.env` の `LLM_API_KEY=` のあとに OpenAI API のキーを入れてください。ほかの OpenAI 互換 API でも動きます。`.env` の `LLM_BASE_URL` とモデル名を変えてください。

`nextop check` が `OK` と言えば完了です。

### Web 検索（Tavily）

`.env` の `TAVILY_API_KEY=` のあとにキーを入れます。1回の実行で4回検索するので、キーの残りクレジットをときどき確かめてください。検索の設定（何日前までか、会社ごとの結果数、対象にするニュースサイトと外すサイト）は `stocks.json` の `search` にあります。

### メール（SMTP）

`SMTP_HOST` が空の間（既定）は、実際には送らず、メールを `outbox/mail_<時刻>.eml` に保存します（メールソフトで開けます）。実際に送るには、`.env` に `SMTP_HOST`、`SMTP_PORT`、`SMTP_USER`、`SMTP_PASS` を入れます。`MAIL_MODE=outbox` はいつも保存、`MAIL_MODE=smtp` はいつも送信です（空なら `SMTP_HOST` で決まります）。ポート 587 は STARTTLS、465 は SSL を使います（それ以外のポートは暗号化なしで送るので、自分のコンピューターのテスト用サーバーだけに使ってください）。

- `MAIL_TEST_MODE=1`（既定）: メールは `OFFICE_EMAIL` にだけ届き、件名は `[株価見通し テスト]` で始まります。最初はこのままにしてください。
- 本番: `MAIL_TEST_MODE=0` にして `MAIL_TO=a@example.com,b@example.com`（複数はカンマ区切り）を入れます。件名は `[株価見通し]` で始まります。

パスワードとキーは `.env` にだけ入れます。`.env` はコミットも共有もしないでください（`.gitignore` に入っています）。

### 会社（`stocks.json`）

- `name`: メールに出る名前で、タグと照合のキーにもなります（エヌビディア、アップル、マイクロン、スペースX）。`query` は検索語で、英語の米国ニュースを探すため英語のままです。
- `listed`: `false` にすると、メールに株価がないことが書かれ、方向は「好材料が中心 / まちまち・材料少なめ / 悪材料が中心」で書かれます。スペースXは2026年6月に上場したので `listed: true`、`Nasdaq: SPCX` です。上場していない会社には `listed: false` を使ってください。
- 次の取引日は週末だけを飛ばします。米国市場の祝日（感謝祭など）は知りません。たとえば 2026-11-26 (木) は感謝祭で、米国市場は休みでした。
- 米国市場の取引時間は日本時間の夜（23:30〜翌6:00、夏時間は 22:30〜翌5:00）です。

## 次に試すこと

- 毎日同じ時刻に受け取る: Windows のタスク スケジューラ（または cron）に `nextop run --flow daily_outlook` を登録します。米国市場が閉まったあと（日本時間の朝）がおすすめです
- 会社を加える（`stocks.json`）: 同じフローがそのまま動きます
- 昨日の見通しと今日の値動きを比べる: `outlooks/` と実際の値動きを読む別のフロー
- 記事の全文を読む: 記事の全文を取ってくるツールがあれば、根拠にできる段落が増えます（各サイトの利用規約を確かめてください）
- 読者ごとに自分の会社だけを送る: メールの関数で `MAIL_TO` ごとに分けます
