"""試し用のリポジトリ（~/work/todo-app）を作り、今日のコミットを4つ入れる。

自分のリポジトリで試す場合は、このスクリプトは不要です。
コミットの時刻は、実行した時点の3時間前・2時間前・1時間前・10分前にします。
"""

import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

repo = Path.home() / "work" / "todo-app"
if repo.exists():
    raise SystemExit(f"{repo} はすでにあります。消してから実行するか、別の場所で試してください。")

repo.mkdir(parents=True)
subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
subprocess.run(["git", "config", "user.name", "demo"], cwd=repo, check=True)
subprocess.run(["git", "config", "user.email", "demo@example.com"], cwd=repo, check=True)

now = datetime.now().astimezone()
commits = [
    (timedelta(hours=3), "ログイン画面のレイアウトを作成"),
    (timedelta(hours=2), "パスワードの入力チェックを追加"),
    (timedelta(hours=1), "ログインに失敗したときのエラーメッセージを修正"),
    (timedelta(minutes=10), "READMEにセットアップ手順を追記"),
]
for ago, message in commits:
    with open(repo / "notes.txt", "a", encoding="utf-8") as f:
        f.write(message + "\n")
    when = (now - ago).isoformat()
    env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
    subprocess.run(["git", "add", "notes.txt"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message], cwd=repo, check=True, env=env)

print(f"作成しました: {repo}")
