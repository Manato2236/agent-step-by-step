import json

from main import agent

# モデルに渡っているツールの情報を表示する
print(json.dumps(agent.tool_registry.get_all_tools_config(), ensure_ascii=False, indent=2))
