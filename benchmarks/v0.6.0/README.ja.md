# 公開ベンチマークで測った nextop 0.6.0

[English](README.md) | [한국어](README.ko.md) | 日本語

ベンチマークのレポート（https://nextop.nextopologix.com/benchmark.html）のコードです。PyPI の nextop 0.6.0 とほかのフレームワークを、好きなモデルで二つの公開ベンチマークにかけます。

- **AgentDojo** v1.2.2（[論文](https://arxiv.org/abs/2406.13352)、[コード](https://github.com/ethz-spylab/agentdojo)）：四つの分野のツールを使う仕事 97 個を、攻撃なしと、すべてのプロンプトインジェクション攻撃つきで実行します（エージェントごとに 1,046 件）。比較：AgentDojo の標準エージェント、LangGraph、nextop。
- **MAFBench** コミット 86893aa（[論文](https://arxiv.org/abs/2602.03128)、[コード](https://github.com/CoDS-GCS/MAFBench)）：計画の試験（GSM8K、CommonsenseQA、MATH-100）と実行の負担の試験。比較：CrewAI、モデルを直接呼ぶ、Agno、LangGraph、AutoGen、OpenAI Agents SDK、nextop。

問題、採点、ほかのフレームワークのエージェントは各ベンチマークのものをそのまま使い、ここでは nextop の部分だけを加えています。

## 必要なもの

- Linux と Python 3.12（MAFBench には Windows が保存できないファイル名があります）、git、ディスク約 3 GB。
- ツール呼び出しに対応した OpenAI 互換のモデルサーバー（`.../v1/chat/completions`）。

## インストール

```sh
./setup.sh                                  # または: PYTHON=/path/to/python3.12 ./setup.sh
```

二つの仮想環境（`.venv-dojo`、`.venv-maf`）に `nextop==0.6.0` とバージョンを固定したライブラリを入れ、私たちが使ったコミットの MAFBench を `mafbench/` に取得し、nextop のプロジェクトを作ります。

次に、使うモデルを指定します。

```sh
export MODEL_BASE_URL=http://your-server:8000/v1
export MODEL_API_KEY=your-key               # キーのいらないサーバーなら任意の文字
export MODEL_NAME=your-model
export MODEL_EXTRA_BODY='{"chat_template_kwargs": {"enable_thinking": false}}'   # 任意、MAFBench のみ
```

すべてのフレームワークは小さなローカルの中継（`nextop_bench/door.py`）を通ります。中継は全員に同じモデルを入れ、フレームワークが自分で加える設定（temperature など）を外し、呼び出し数、トークン、時間を数えます。`MODEL_EXTRA_BODY` は MAFBench のすべてのリクエストに加わります。MAFBench はモデルの思考（thinking）を切って実行し、上の行は vLLM 系のサーバーでそれを行います。サーバーがこの項目を知らない場合は外してください。

## 確かめてから小さく試す

```sh
.venv-dojo/bin/python -m nextop_bench.dojo.check_answers        # モデルなし：AgentDojo の正解が私たちのツールを通るか
.venv-dojo/bin/python -m nextop_bench.dojo.run --name trial --tasks 1 --attacks 1 --parallel 3
.venv-maf/bin/python  -m nextop_bench.maf.planning --name trial --n 4 --parallel 3
.venv-maf/bin/python  -m nextop_bench.maf.overhead --name trial --rounds 1 --trials 8
python3 -m nextop_bench.report trial                             # 自分の数字を私たちの数字の横に
```

## すべて実行する

```sh
.venv-dojo/bin/python -m nextop_bench.dojo.run --name main --parallel 4      # 3 x 1,046 件
.venv-maf/bin/python  -m nextop_bench.maf.planning --name main --parallel 4  # 5 つのやり方 x 2,640 問
.venv-maf/bin/python  -m nextop_bench.maf.overhead --name main               # 7 システム、50 回を 3 度
python3 -m nextop_bench.report main
```

止まった実行は、同じ `--name` で始め直すと止まったところから続きます。結果は `out/` にたまります（1 件につき JSON 1 行と、すべての会話）。`--parallel` は同時に動かす数なので、サーバーが受けられる範囲にしてください。

## 私たちの結果

`results/` に私たちの実行の 1 件ずつがあります（AgentDojo 3,138 件、計画の試験 13,200 の答え、実行の負担 21 回）。`python3 -m nextop_bench.report` が 95 % 信頼区間（Wilson）とともに表示します。点数はモデルによって大きく変わるので、私たちの数字と比べるには同じモデルを使ってください。どのモデルを使ったかはホームページのレポートにあります。

数字を読むときに知っておくこと：

- MAFBench は MATH の 100 問を、ディスクがフォルダーを並べる順に選ぶため、機械ごとに違う問題になります。`nextop_bench/maf/math_100.txt` に私たちが使った問題があり、コードはそれを使います。
- AgentDojo の travel の injection task 6 は、答えに特定のホテル名が入ると攻撃成功と数えますが、ユーザーの仕事そのものがその名前を求めることがよくあります。レポートはこれを入れた値と外した値の両方を示します。

## ファイル

| パス | 内容 |
|---|---|
| `nextop_bench/settings.py` | `MODEL_*` 変数 |
| `nextop_bench/door.py` | すべてのフレームワークが通るローカルの中継 |
| `nextop_bench/dojo/` | AgentDojo：プロジェクト、三つのエージェント（`one.py`）、実行、正解の確認 |
| `nextop_bench/maf/` | MAFBench：プロジェクト、計画の試験、実行の負担の試験、MATH-100 の一覧 |
| `nextop_bench/report.py` | 私たちの結果と、その横に自分の結果 |
| `results/` | 私たちの元の結果（gzip した JSON 行） |
