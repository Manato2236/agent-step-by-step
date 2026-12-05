from datetime import datetime
from zoneinfo import ZoneInfo

from strands import Agent, tool
from strands.models import BedrockModel


@tool
def get_current_datetime() -> str:
    """日本時間の今の日付・曜日・時刻を返す。今日の日付や今の時刻を聞かれたときに使う。"""
    now = datetime.now(ZoneInfo("Asia/Tokyo"))
    weekday = "月火水木金土日"[now.weekday()]
    return now.strftime(f"%Y年%m月%d日（{weekday}）%H時%M分")


model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

agent = Agent(model=model, tools=[get_current_datetime])

if __name__ == "__main__":
    agent("今日は何月何日の何曜日？今は何時？")
    print()
