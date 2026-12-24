"""シフト表の画像を付けてお給料を聞いたとき、Code Interpreter あり／なしで答えが合うかを比べる

お給料の決まりはマニュアル（Gateway のマニュアル検索）から読ませる。違いは run_python があるかどうかだけ。

使い方（Gateway は JWT で受け付けるので、ログインした人のトークンを環境変数で渡す）:
  export GATEWAY_URL=https://<Gateway>/mcp
  export USER_TOKEN=<Cognito のアクセストークン>
  python compare_payroll.py none 10   # コードなし（頭の中で計算）を10回
  python compare_payroll.py ci 10     # コードあり（Code Interpreter）を10回
"""
import json
import os
import re
import sys
import uuid
from datetime import date, datetime
from pathlib import Path

from bedrock_agentcore.tools.code_interpreter_client import code_session
from strands import Agent, tool
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

REGION = "ap-northeast-1"
IMAGE = Path(__file__).with_name("shift-table.png")
QUESTION = "シフト表を付けました。Aさん（私）の12月のお給料はいくらになりますか？最後に「合計：〇〇円」の形で書いてください。"

# 正解（シフト表のAさんの行と、マニュアル pay.md の決まりから計算）
SHIFTS = {2: "17:00-21:30", 5: "10:00-18:00", 6: "13:00-21:30", 9: "11:00-16:00", 11: "17:30-21:30", 13: "9:00-14:30",
          16: "12:00-20:00", 19: "13:30-21:30", 22: "17:00-21:30", 24: "10:00-17:30", 27: "9:30-15:00", 30: "16:00-21:30"}


def truth():
    total = 0.0
    for d, span in SHIFTS.items():
        s, e = (datetime.strptime(x, "%H:%M") for x in span.split("-"))
        minutes = (e - s).seconds // 60
        work = minutes - (45 if minutes >= 300 else 0)          # 5時間以上の日は45分休憩
        wage = (1150 if d < 16 else 1200) + (50 if date(2026, 12, d).weekday() >= 5 else 0)  # 時給アップと土日手当
        total += wage * work / 60
        total += 300 if span.endswith("21:30") else 0           # 閉店手当
        total += 480                                            # 交通費
    return total


@tool
def run_python(code: str) -> str:
    """Python のコードを、隔離された環境（AgentCore Code Interpreter）で実行して結果を返します。"""
    with code_session(REGION) as client:
        for event in client.execute_code(code)["stream"]:
            return json.dumps(event["result"], ensure_ascii=False)


def ask(mode):
    # 14日目の承認ルール（テンポラルポリシー）があるので、Gateway にはセッション ID も付ける
    headers = {"Authorization": f"Bearer {os.environ['USER_TOKEN']}",
               "x-amzn-bedrock-agentcore-policy-session-id": str(uuid.uuid4())}
    gateway = MCPClient(url=os.environ["GATEWAY_URL"], headers=headers, tool_filters={"allowed": ["advent-manual___Retrieve"]})
    system = ("あなたは、アルバイト先のスタッフを手伝うアシスタントです。"
              "お給料の決まり（時給や手当）は、マニュアルを検索して確かめてから計算してください。"
              "マニュアルは、単語を並べず「時給はいくらですか」のような質問の文で検索してください。")
    tools = [gateway]
    if mode == "ci":
        system += "計算が必要なときは、Pythonのコードを書いて実行してから答えてください。"
        tools.append(run_python)
    agent = Agent(model=BedrockModel(model_id="jp.anthropic.claude-haiku-5-5", region_name=REGION),
                  system_prompt=system, tools=tools, callback_handler=None)
    text = str(agent([{"text": QUESTION}, {"image": {"format": "png", "source": {"bytes": IMAGE.read_bytes()}}}]))
    found = re.findall(r"合計[:：]\s*\**\s*([\d,\.]+)\s*円", text)
    return float(found[-1].replace(",", "")) if found else None


if __name__ == "__main__":
    mode, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3
    answer = truth()
    print("正解:", round(answer, 1), "円")
    for i in range(n):
        v = ask(mode)
        print(f"{mode} #{i + 1}: {v} 円（正解との差 {None if v is None else round(v - answer, 1)}）")
