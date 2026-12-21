import { Amplify } from 'aws-amplify'
import { fetchAuthSession, getCurrentUser, signIn, signOut } from 'aws-amplify/auth'

// Cognito のユーザープールの情報（.env.local に書いておく）
Amplify.configure({
  Auth: {
    Cognito: {
      userPoolId: import.meta.env.VITE_USER_POOL_ID,
      userPoolClientId: import.meta.env.VITE_USER_POOL_CLIENT_ID,
    },
  },
})

// ログインしている人のユーザー名（ログインしていなければ null）
export async function currentUser(): Promise<string | null> {
  try {
    return (await getCurrentUser()).username
  } catch {
    return null
  }
}

export async function login(username: string, password: string) {
  const { nextStep } = await signIn({ username, password })
  if (nextStep.signInStep !== 'DONE') throw new Error(`追加の手続きが必要です: ${nextStep.signInStep}`)
}

export const logout = () => signOut()

// ログインしている人の役割（Cognito のグループ。トークンの cognito:groups に入っている）
export async function currentRoles(): Promise<string[]> {
  const groups = (await fetchAuthSession()).tokens?.accessToken?.payload['cognito:groups']
  return Array.isArray(groups) ? groups.map(String) : []
}

// Runtime に付けて送るアクセストークン
export async function accessToken(): Promise<string> {
  const token = (await fetchAuthSession()).tokens?.accessToken?.toString()
  if (!token) throw new Error('ログインしてください')
  return token
}
