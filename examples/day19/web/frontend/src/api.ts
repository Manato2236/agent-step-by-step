// Runtime の AIエージェントから届くイベント（main.py で yield しているもの）
export type AgentEvent =
  | { type: 'tool'; name: string }
  | { type: 'text'; text: string }

// 質問を送り、届いたイベントを1つずつ onEvent に渡す
export async function chat(
  body: { prompt: string; session_id: string; user_id: string },
  onEvent: (event: AgentEvent) => void,
) {
  const res = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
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
