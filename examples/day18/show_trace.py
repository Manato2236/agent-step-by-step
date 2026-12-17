"""Runtime に残ったトレースから、1回の質問で AI エージェントが何をしたかを表示する。

使い方:
  python show_trace.py <ロググループ名> <セッションID>
  例: python show_trace.py /aws/bedrock-agentcore/runtimes/<Runtime ID>-DEFAULT my-session-0001
"""

import json
import sys

import boto3

REGION = "ap-northeast-1"
log_group, session_id = sys.argv[1], sys.argv[2]

# Runtime のロググループの spans ストリームから、このセッションの記録だけを集める
logs = boto3.client("logs", region_name=REGION)
spans = []
for page in logs.get_paginator("filter_log_events").paginate(
    logGroupName=log_group, logStreamNames=["spans"], filterPattern=f'"{session_id}"'
):
    for event in page["events"]:
        span = json.loads(event["message"])
        if span.get("attributes", {}).get("session.id") == session_id:
            spans.append(span)

# 質問ごと（トレースごと）に、時間の順に並べて表示する
traces = {}
for span in spans:
    traces.setdefault(span["traceId"], []).append(span)

for trace in sorted(traces.values(), key=lambda t: min(int(s["startTimeUnixNano"]) for s in t)):
    trace.sort(key=lambda s: int(s["startTimeUnixNano"]))
    t0 = int(trace[0]["startTimeUnixNano"])
    shown_memory = shown_context = False
    for span in trace:
        name, attrs = span["name"], span.get("attributes", {})
        at = f"[{(int(span['startTimeUnixNano']) - t0) / 1e9:4.1f}秒]"
        took = f"{span['durationNano'] / 1e9:.1f}秒"
        if name == "POST /invocations":
            print(f"{at} 質問を受け取った（合計 {took}）")
        elif name == "Bedrock AgentCore.RetrieveMemoryRecords" and not shown_memory:
            print(f"{at} Memory から覚えていることを取り出す {took}")
            shown_memory = True
        elif name == "chat":
            print(f"{at} AI が考える {took}  入力 {attrs.get('gen_ai.usage.input_tokens')}"
                  f" / 出力 {attrs.get('gen_ai.usage.output_tokens')} トークン")
            # 1回目だけ、Memory から AI に渡された内容（<user_context>）を表示する
            for e in span.get("events", []):
                text = e["attributes"].get("content", "") if e["name"] == "gen_ai.user.message" else ""
                if "<user_context>" in text and not shown_context:
                    print("         AI に渡された記憶:", json.loads(text)[0]["text"])
                    shown_context = True
        elif name.startswith("execute_tool"):
            tool_input = next((e["attributes"]["content"] for e in span.get("events", [])
                               if e["name"] == "gen_ai.tool.message"), "")
            print(f"{at} ツール {attrs.get('gen_ai.tool.name')} {took}  {tool_input}")
            # ツールが失敗したときは、その理由も表示する
            if attrs.get("gen_ai.tool.status") == "error":
                result = next((e["attributes"]["message"] for e in span.get("events", [])
                               if e["name"] == "gen_ai.choice"), "")
                print("         → 失敗:", json.loads(result)[0]["text"])
    print()
