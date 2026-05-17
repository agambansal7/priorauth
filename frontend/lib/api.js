const BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'
const API_KEY = process.env.NEXT_PUBLIC_API_KEY || 'dev-secret-key'

export async function apiRequest(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      'x-api-key': API_KEY,
      ...(options.headers || {}),
    },
  })
  let payload = null
  try { payload = await res.json() } catch (_) {}
  if (!res.ok) {
    const msg = payload?.message || payload?.detail || `Request failed: ${res.status}`
    throw new Error(msg)
  }
  return payload?.data ?? payload
}

export function getClientRole() {
  const raw = (process.env.NEXT_PUBLIC_USER_ROLE || 'admin').toLowerCase()
  if (['admin', 'ops', 'clinician'].includes(raw)) return raw
  return 'admin'
}
