import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field
from strands import Agent, tool
from strands.models import BedrockModel


@tool
def get_current_datetime() -> str:
    """日本時間の今の日付・曜日・時刻を返す。今日の日付や今の時刻を聞かれたときに使う。"""
    now = datetime.now(ZoneInfo("Asia/Tokyo"))
    weekday = "月火水木金土日"[now.weekday()]
    return now.strftime(f"%Y年%m月%d日（{weekday}）%H時%M分")


@tool
def get_git_commits(repo_path: str, date: str) -> str:
    """指定した日に、gitのリポジトリへ入ったコミットの一覧を返す。日報や週報を書くときに使う。

    Args:
        repo_path: gitのリポジトリのフォルダの場所
        date: 調べる日付（YYYY-MM-DD の形。例：2026-12-06）
    """
    path = Path(repo_path).expanduser()
    if not path.is_dir():
        raise ValueError(f"フォルダが見つかりません: {repo_path}")

    try:
        day = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"日付は YYYY-MM-DD の形で指定してください: {date}")

    result = subprocess.run(
        [
            "git", "-C", str(path), "log",
            f"--since={day}T00:00:00+09:00",
            f"--until={day}T23:59:59+09:00",
            "--date=format:%H:%M",
            "--pretty=format:%ad %s",
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ValueError(f"gitのリポジトリではありません: {repo_path}")

    if not result.stdout.strip():
        return f"{day} のコミットはありません。"
    return result.stdout


class DailyReport(BaseModel):
    """エンジニアの1日分の日報。"""

    date: str = Field(description="日報の日付（YYYY-MM-DD の形）")
    done: list[str] = Field(description="やったこと。コミット1つにつき1行で短く書く")
    todo: list[str] = Field(description="次にやること。コミットから分からなければ空のリストにする")


model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

agent = Agent(
    model=model,
    system_prompt="あなたはエンジニアの日報作成を手伝うアシスタントです。",
    tools=[get_current_datetime, get_git_commits],
)

if __name__ == "__main__":
    result = agent(
        "~/work/todo-app の今日の日報を書いて",
        structured_output_model=DailyReport,
    )
    print()

    report = result.structured_output
    print(report.model_dump_json(indent=2))
