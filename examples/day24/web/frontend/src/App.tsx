import { useEffect, useRef, useState } from 'react'
import Markdown from 'react-markdown'
import remarkCjkFriendly from 'remark-cjk-friendly'
import remarkGfm from 'remark-gfm'
import { chat, type AgentEvent, type ChatBody, type ImageInput } from './api'
import { currentRoles, currentUser, logout } from './auth'
import Login from './Login'
import './App.css'

// ツールの名前を、画面に出す言葉に置き換える
const TOOL_LABELS: Record<string, string> = {
  'advent-manual___Retrieve': 'マニュアルを検索',
  'advent-web-search___WebSearch': 'Webで検索',
  'advent-slack___send_message': 'Slackに連絡',
  run_python: 'コードを書いて計算',
  'advent-staff___get_staff_contact': 'スタッフの連絡先を検索',
}

const ROLE_LABELS: Record<string, string> = { manager: '店長', staff: 'スタッフ' }

const EXAMPLES = [
  'まかないっていくら？',
  '明日閉店まで入るんだけど、閉店時間とその時間の東京の天気を教えて',
  '来月のシフト希望を出したいんだけど、気をつけることある？',
]

// AIの返事は、届いた順に「文章」と「ツールを使ったこと」を並べて持つ
type Part =
  | { kind: 'text'; text: string }
  | { kind: 'tool'; name: string; done: boolean }
  | { kind: 'confirm'; id: string; text: string; answer?: 'y' | 'n' }
  | { kind: 'code'; code: string }
type Message =
  | { role: 'user'; text: string; imageUrl?: string }
  | { role: 'assistant'; parts: Part[]; done: boolean; error?: string }
type AssistantMessage = Extract<Message, { role: 'assistant' }>

const newSessionId = () => `${crypto.randomUUID()}-${Date.now()}`

// 添付した画像（送る用の base64 と、画面に出す用の URL）
type Attached = { name: string; url: string; image: ImageInput }
const FORMATS: Record<string, ImageInput['format']> = {
  'image/png': 'png',
  'image/jpeg': 'jpeg',
  'image/webp': 'webp',
  'image/gif': 'gif',
}

function readImage(file: File): Promise<Attached> {
  return new Promise((resolve, reject) => {
    const format = FORMATS[file.type]
    if (!format) return reject(new Error('PNG・JPEG・WebP・GIF の画像を選んでください'))
    if (file.size > 3 * 1024 * 1024) return reject(new Error('画像は3MBまでにしてください'))
    const reader = new FileReader()
    reader.onload = () => {
      const url = reader.result as string
      resolve({ name: file.name, url, image: { format, data: url.slice(url.indexOf(',') + 1) } })
    }
    reader.onerror = () => reject(reader.error)
    reader.readAsDataURL(file)
  })
}

// 届いたイベントを、返事の中身に足す
function addEvent(parts: Part[], event: AgentEvent): Part[] {
  // 次の動きが届いたら、それまでのツールは終わったとみなす
  const next = parts.map((p) => (p.kind === 'tool' ? { ...p, done: true } : p))
  if (event.type === 'tool') return [...next, { kind: 'tool', name: event.name, done: false }]
  // AIが書いたコードは、ツールの表示はそのままにして後ろに足す
  if (event.type === 'code') return [...parts, { kind: 'code', code: event.code }]
  if (event.type === 'confirm') {
    // 送る前で止まったので、「Slackに連絡しました」の表示は消して確認を出す
    const withoutSend = parts.filter((p) => !(p.kind === 'tool' && !p.done && p.name === 'advent-slack___send_message'))
    return [...withoutSend, { kind: 'confirm', id: event.id, text: event.text }]
  }
  const last = next[next.length - 1]
  if (last?.kind === 'text') return [...next.slice(0, -1), { kind: 'text', text: last.text + event.text }]
  return [...next, { kind: 'text', text: event.text }]
}

export default function App() {
  // undefined: 確認中、null: ログインしていない
  const [user, setUser] = useState<string | null | undefined>(undefined)
  const [roles, setRoles] = useState<string[]>([])
  const [sessionId, setSessionId] = useState(newSessionId)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [attached, setAttached] = useState<Attached | null>(null)
  const fileInput = useRef<HTMLInputElement>(null)
  const bottom = useRef<HTMLDivElement>(null)

  useEffect(() => {
    currentUser().then(setUser)
  }, [])
  useEffect(() => {
    if (user) currentRoles().then(setRoles)
  }, [user])
  useEffect(() => bottom.current?.scrollIntoView({ behavior: 'smooth' }), [messages])

  // 最後のメッセージ（AIの返事）だけを書き換える
  const updateLast = (fn: (m: AssistantMessage) => AssistantMessage) =>
    setMessages((prev) => [...prev.slice(0, -1), fn(prev[prev.length - 1] as AssistantMessage)])

  // AIエージェントを呼んで、返事を新しいメッセージとして表示する
  const run = async (body: ChatBody, newMessages: Message[]) => {
    setBusy(true)
    setMessages((prev) => [...prev, ...newMessages, { role: 'assistant', parts: [], done: false }])
    try {
      await chat(body, (event) =>
        updateLast((m) => ({ ...m, parts: addEvent(m.parts, event) })),
      )
    } catch (e) {
      updateLast((m) => ({ ...m, error: String(e) }))
    } finally {
      updateLast((m) => ({ ...m, done: true, parts: m.parts.map((p) => (p.kind === 'tool' ? { ...p, done: true } : p)) }))
      setBusy(false)
    }
  }

  const send = (prompt: string) => {
    if (!prompt.trim() || busy) return
    setInput('')
    setAttached(null)
    run({ prompt, image: attached?.image, session_id: sessionId }, [
      { role: 'user', text: prompt, imageUrl: attached?.url },
    ])
  }

  const attach = async (file: File | undefined) => {
    if (!file) return
    try {
      setAttached(await readImage(file))
    } catch (e) {
      alert(String(e instanceof Error ? e.message : e))
    }
  }

  // 「送る／やめる」を押したら、返事を記録して AIエージェントを再開する
  const answer = (id: string, value: 'y' | 'n') => {
    if (busy) return
    setMessages((prev) =>
      prev.map((m) =>
        m.role === 'assistant'
          ? { ...m, parts: m.parts.map((p) => (p.kind === 'confirm' && p.id === id ? { ...p, answer: value } : p)) }
          : m,
      ),
    )
    run({ approval: { id, answer: value }, session_id: sessionId }, [])
  }

  const reset = () => {
    setSessionId(newSessionId())
    setMessages([])
  }

  const signOut = async () => {
    await logout()
    reset()
    setRoles([])
    setUser(null)
  }

  if (user === undefined) return null
  if (user === null) return <Login onLogin={() => currentUser().then(setUser)} />

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <span className="logo">☕</span>
          <div>
            <div className="title">アルバイトのアシスタント</div>
            <div className="subtitle">AgentCore Runtime の AIエージェント</div>
          </div>
        </div>
        <div className="controls">
          <span className="who">
            {user}
            {roles.length > 0 && `（${roles.map((r) => ROLE_LABELS[r] ?? r).join('・')}）`} でログイン中
          </span>
          <button className="ghost" onClick={reset} disabled={busy}>
            新しい会話
          </button>
          <button className="ghost" onClick={signOut} disabled={busy}>
            ログアウト
          </button>
        </div>
      </header>

      <main className="messages">
        {messages.length === 0 && (
          <div className="empty">
            <div className="empty-logo">☕</div>
            <p>お店のルールやシフトのこと、なんでも聞いてください</p>
            <div className="examples">
              {EXAMPLES.map((q) => (
                <button key={q} onClick={() => send(q)}>
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, i) =>
          m.role === 'user' ? (
            <div key={i} className="row user">
              <div className="bubble">
                {m.imageUrl && <img className="sent-image" src={m.imageUrl} alt="添付した画像" />}
                {m.text}
              </div>
            </div>
          ) : (
            <div key={i} className="row assistant">
              <div className="avatar">☕</div>
              <div className="bubble">
                {m.parts.map((p, j) =>
                  p.kind === 'tool' ? (
                    <div key={j} className={`step ${p.done ? 'finished' : 'running'}`}>
                      <span className="icon">{p.done ? '✓' : <span className="spinner" />}</span>
                      {TOOL_LABELS[p.name] ?? p.name}
                      {p.done ? 'しました' : 'しています…'}
                    </div>
                  ) : p.kind === 'code' ? (
                    <details key={j} className="code">
                      <summary>AIが書いたコード</summary>
                      <pre>{p.code.trim()}</pre>
                    </details>
                  ) : p.kind === 'confirm' ? (
                    <div key={j} className="confirm">
                      <div className="confirm-title">この内容でSlackに送りますか？</div>
                      <div className="confirm-text">{p.text}</div>
                      {p.answer ? (
                        <div className="confirm-result">{p.answer === 'y' ? '「送る」を選びました' : '「やめる」を選びました'}</div>
                      ) : (
                        <div className="confirm-buttons">
                          <button onClick={() => answer(p.id, 'y')} disabled={busy}>
                            送る
                          </button>
                          <button className="ghost" onClick={() => answer(p.id, 'n')} disabled={busy}>
                            やめる
                          </button>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div key={j} className="markdown">
                      {/* AIの返事の画像は表示しない（外のURLに情報を付けて送られないように、代わりの文字だけ出す） */}
                      <Markdown
                        remarkPlugins={[remarkGfm, remarkCjkFriendly]}
                        components={{ img: ({ alt }) => <span className="img-blocked">［画像：{alt || 'なし'}］</span> }}
                      >
                        {p.text}
                      </Markdown>
                    </div>
                  ),
                )}
                {!m.done && m.parts.length === 0 && (
                  <div className="thinking">
                    考えています<span className="dots" />
                  </div>
                )}
                {m.error && <div className="error">エラー：{m.error}</div>}
              </div>
            </div>
          ),
        )}
        <div ref={bottom} />
      </main>

      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault()
          send(input)
        }}
      >
        {attached && (
          <div className="attached">
            <img src={attached.url} alt="" />
            <span>{attached.name}</span>
            <button type="button" className="ghost" onClick={() => setAttached(null)} aria-label="添付をやめる">
              ×
            </button>
          </div>
        )}
        <input
          ref={fileInput}
          type="file"
          accept="image/png,image/jpeg,image/webp,image/gif"
          hidden
          onChange={(e) => {
            attach(e.target.files?.[0])
            e.target.value = ''
          }}
        />
        <button type="button" className="ghost attach" onClick={() => fileInput.current?.click()} disabled={busy}>
          画像
        </button>
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="メッセージを入力" disabled={busy} />
        <button type="submit" disabled={busy || !input.trim()}>
          送信
        </button>
      </form>
    </div>
  )
}
