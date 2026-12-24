# agent-step-by-step

Qiitaの一人アドカレ「[AIエージェントくん育成しちゃうぞ Advent Calendar 2026](https://qiita.com/advent-calendar/2026/agent-step-by-step)」のサンプルコードです。

1日1機能ずつ、AIエージェントにできることを増やしていきます。記事の公開に合わせて、その日のコードを `examples/dayNN/` に追加していきます。

## 必要なもの

- Python 3.10以上
- AWSアカウントと認証情報（AWS CLIのプロファイルなど）
- Amazon Bedrockを呼び出せるIAM権限

## 動かし方

```bash
cd examples/day02
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

AWSのプロファイルを指定するときは `AWS_PROFILE=プロファイル名 python main.py` のように実行します。

## 日ごとのコード

| Day | 記事 | コード |
|---|---|---|
| 02 | [PythonからAmazon BedrockのAIモデルを呼び出してみる](https://qiita.com/manaty/items/ad886e0c0a4af5099f7f) | [examples/day02](examples/day02) |
| 03 | [Strands AgentsではじめてのAIエージェントを作ってみよう！](https://qiita.com/manaty/items/6a900c6e0b6e55bc72bc) | [examples/day03](examples/day03) |
| 04 | [システムプロンプトでAIエージェントの役割や話し方を変えてみる](https://qiita.com/manaty/items/666d7925f72f2a3616ef) | [examples/day04](examples/day04) |
| 05 | [@toolでAIエージェントにツールを持たせてみる](https://qiita.com/manaty/items/73ce9f6861e8ee743eef) | [examples/day05](examples/day05) |
| 06 | [gitのコミットからAIエージェントに日報を書いてもらってみた](https://qiita.com/manaty/items/bb3fa7fc5d07b38f7a7e) | [examples/day06](examples/day06) |
| 07 | [構造化出力でAIエージェントの出力をJSONで受け取ってみる](https://qiita.com/manaty/items/fe7ec757492e873a222e) | [examples/day07](examples/day07) |
| 08 | [RAGでAIエージェントにマニュアルを調べてから答えてもらう](https://qiita.com/manaty/items/39e27399f7b8832b9cbb) | [examples/day08](examples/day08) |
| 09 | [会話履歴でAIエージェントと続けて話せるチャットにしてみる](https://qiita.com/manaty/items/790b0c61e22a5c496b70) | [examples/day09](examples/day09) |
| 10 | [自作ツールをMCPサーバーにしてClaude Codeからも使ってみる](https://qiita.com/manaty/items/179933e357e8b1d9952d) | [examples/day10](examples/day10) |
| 11 | [AgentCore Gatewayを使ってAWSの上のツールをAIエージェントにつないでみる](https://qiita.com/manaty/items/4611eab88ff020632c70) | [examples/day11](examples/day11) |
| 12 | [AgentCore GatewayでナレッジベースとWeb検索を組み合わせてみた話](https://qiita.com/manaty/items/e675854d58fb5370fce1) | [examples/day12](examples/day12) |
| 13 | [守護ってみせるッ…！AgentCore Policyでプロンプトインジェクションからな…！](https://qiita.com/manaty/items/4ca0012caf95456e2901) | [examples/day13](examples/day13) |
| 14 | [テンポラルポリシーで承認なしの操作を止めてみようよという話](https://qiita.com/manaty/items/97a46a4a08e10892e9b2) | [examples/day14](examples/day14) |
| 15 | [AgentCore EvaluationsでAIエージェントの動きをテストしてみた](https://qiita.com/manaty/items/9f4a80d7bf21f31f6554) | [examples/day15](examples/day15) |
| 16 | [手元のAIエージェントをAgentCore Runtimeに引っ越してみた](https://qiita.com/manaty/items/25d3fa77ad730e567117) | [examples/day16](examples/day16) |
| 17 | [忘れないで…！！AgentCore MemoryでAIエージェントくんに記憶を授けてみた話](https://qiita.com/manaty/items/a824fc71150962e21549) | [examples/day17](examples/day17) |
| 18 | [さっき何してたの？AgentCore ObservabilityでAIエージェントの動きを観察してみた](https://qiita.com/manaty/items/b60680775d1cfaf992fb) | [examples/day18](examples/day18) |
| 19 | [AgentCore RuntimeからAIエージェントの動きをストリーミングで返してみた話](https://qiita.com/manaty/items/cfc2d3fc76af2fcbff38) | [examples/day19](examples/day19) |
| 20 | [AgentCore IdentityとCognitoでなりすましを止めてみた話](https://qiita.com/manaty/items/e3e7a84eb295033bb99e) | [examples/day20](examples/day20) |
| 21 | [AgentCore Policyでログインユーザーの役割に応じたツール制御を実装してみた話](https://qiita.com/manaty/items/79be8fe02bbf5b9c2812) | [examples/day21](examples/day21) |
| 22 | [AgentCore IdentityにSlackのトークンを預けてAIエージェントから連絡してみた](https://qiita.com/manaty/items/30503a43c85d9c756148) | [examples/day22](examples/day22) |
| 24 | [AIエージェントの公開で見落としがちな3つのリスクを検証してみた](https://qiita.com/manaty/items/89a0124506606e131f82) | [examples/day24](examples/day24) |
| 23 | [AIエージェントの計算ミスはCode Interpreterで減らせるのか？](https://qiita.com/manaty/items/7487000e21b0638735aa) | [examples/day23](examples/day23) |

## 注意

- 学習用のサンプルです。本番環境で使うときは、権限やセキュリティを別途検討してください。
- AWSの利用料金がかかる場合があります。作ったリソースは、試し終わったら削除してください。

## ライセンス

[MIT](LICENSE)
