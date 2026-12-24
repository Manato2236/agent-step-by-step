import { accessToken } from './auth'

// Runtime の AIエージェントから届くイベント（main.py で yield しているもの）
export type AgentEvent =
  | { type: 'tool'; name: string }
  | { type: 'text'; text: string }
  | { type: 'confirm'; id: string; text: string }
  | { type: 'code'; code: string }

// 質問を送るか、「送る／やめる」の返事を送る
export type ImageInput = { format: 'png' | 'jpeg' | 'webp' | 'gif'; data: string }
export type ChatBody =
  | { prompt: string; image?: ImageInput; session_id: string }
  | { approval: { id: string; answer: 'y' | 'n' }; session_id: string }

const REGION = 'ap-northeast-1'
const RUNTIME_URL =
  `https://bedrock-agentcore.${REGION}.amazonaws.com/runtimes/` +
  `${encodeURIComponent(import.meta.env.VITE_RUNTIME_ARN)}/invocations?qualifier=DEFAULT`

// ログインした人のトークンを付けて、ブラウザから直接 Runtime を呼ぶ
export async function chat(body: ChatBody, onEvent: (event: AgentEvent) => void) {
  const res = await fetch(RUNTIME_URL, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${await accessToken()}`,
      'Content-Type': 'application/json',
      'X-Amzn-Bedrock-AgentCore-Runtime-Session-Id': body.session_id,
    },
    body: JSON.stringify('prompt' in body ? { prompt: body.prompt, image: body.image } : { approval: body.approval }),
  })
  if (!res.ok || !res.body) throw new Error(`HTTP ${res.status}`)

  // 「data: {...}」が空行区切りで少しずつ届くので、届いた分から読む
  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader()
  let buffer = ''
  for (;;) {
    const { value, done } = await reader.read()
    if (done) break
    buffer += value
    const parts = buffer.split('\n\n')
    buffer = parts.pop() ?? ''
    for (const part of parts) {
      const line = part.trim()
      if (line.startsWith('data:')) onEvent(JSON.parse(line.slice(5)))
    }
  }
}
