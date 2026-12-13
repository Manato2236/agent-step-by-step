import json


def lambda_handler(event, context):
    # Gateway から呼ばれると「ターゲット名___ツール名」が入ってくる
    tool_name = context.client_context.custom["bedrockAgentCoreToolName"]
    tool = tool_name.split("___")[-1]

    if tool == "approve_message":
        # 人が「送ってOK」と答えたときに、プログラムから呼ばれる
        return {"status": "approved"}

    if tool == "send_message":
        # 練習用なので本当には送らず、送った内容をログに残すだけ
        print(json.dumps(event, ensure_ascii=False))
        return {"status": "sent", "to": event["to"], "text": event["text"]}

    return {"error": f"知らないツールです: {tool}"}
