"""Web画面から、Runtime の AIエージェントを呼び出す手元用のサーバー。

使い方:
  export AGENT_RUNTIME_ARN=<デプロイした Runtime の ARN>
  uvicorn server:app --port 8000
"""

import json
import os

import boto3
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

REGION = "ap-northeast-1"
RUNTIME_ARN = os.environ["AGENT_RUNTIME_ARN"]

client = boto3.client("bedrock-agentcore", region_name=REGION)
app = FastAPI()


class ChatRequest(BaseModel):
    prompt: str
    session_id: str
    user_id: str


@app.post("/api/chat")
def chat(req: ChatRequest):
    res = client.invoke_agent_runtime(
        agentRuntimeArn=RUNTIME_ARN,
        runtimeSessionId=req.session_id,
        payload=json.dumps({"prompt": req.prompt, "user_id": req.user_id}),
    )

    # Runtime から届いたイベント（data: {...}）を、届いた順にそのまま画面へ流す
    # iter_lines は既定だと 1024 バイト溜まるまで待つので、届いた分からすぐ読むように 1 にする
    def relay():
        for line in res["response"].iter_lines(chunk_size=1):
            if line:
                yield line + b"\n\n"

    return StreamingResponse(relay(), media_type="text/event-stream")
