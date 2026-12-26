import { handleDemoRequest } from './demoFallback'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'
const DEMO_MODE = import.meta.env.VITE_DEMO_MODE === 'true'
const TOKEN_KEY = 'bhashamitra_token'

export function getAuthToken() {
  try {
    return localStorage.getItem(TOKEN_KEY) || ''
  } catch {
    return ''
  }
}

export function setAuthToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token)
    else localStorage.removeItem(TOKEN_KEY)
  } catch {
    // ignore storage errors
  }
}

async function request(path, options = {}) {
  if (DEMO_MODE) {
    return handleDemoRequest(path, options)
  }
  const token = getAuthToken()
  const authHeader = token ? { Authorization: `Bearer ${token}` } : {}
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...authHeader, ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    let msg = `Request failed (${res.status})`
    try {
      const err = await res.json()
      msg = err.detail || msg
    } catch {
      // ignore non-json error body
    }
    throw new Error(msg)
  }
  return res.json()
}

export const api = {
  health: () => request('/health'),
  meta: () => request('/meta'),
  stats: () => request('/stats'),

  translate: (payload) =>
    request('/translate', { method: 'POST', body: JSON.stringify(payload) }),

  simplify: (payload) =>
    request('/simplify', { method: 'POST', body: JSON.stringify(payload) }),

  generateQuiz: (payload) =>
    request('/quiz/generate', { method: 'POST', body: JSON.stringify(payload) }),

  submitQuiz: (payload) =>
    request('/quiz/submit', { method: 'POST', body: JSON.stringify(payload) }),

  tts: (payload) =>
    request('/tts', { method: 'POST', body: JSON.stringify(payload) }),

  listLessons: (params = {}) => {
    const qs = new URLSearchParams()
    Object.entries(params).forEach(([k, v]) => {
      if (v !== '' && v !== null && v !== undefined) qs.set(k, String(v))
    })
    const query = qs.toString()
    return request(`/lessons${query ? `?${query}` : ''}`)
  },
  updateLesson: (id, payload) =>
    request(`/lessons/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteLesson: (id) => request(`/lessons/${id}`, { method: 'DELETE' }),

  listFlashcards: (params = {}) => {
    const qs = new URLSearchParams()
    Object.entries(params).forEach(([k, v]) => {
      if (v !== '' && v !== null && v !== undefined) qs.set(k, String(v))
    })
    const query = qs.toString()
    return request(`/flashcards${query ? `?${query}` : ''}`)
  },
  updateFlashcard: (id, payload) =>
    request(`/flashcards/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteFlashcard: (id) => request(`/flashcards/${id}`, { method: 'DELETE' }),

  listStories: () => request('/stories'),
  deleteStory: (id) => request(`/stories/${id}`, { method: 'DELETE' }),

  listQuizHistory: () => request('/quiz/history'),
  deleteQuizAttempt: (id) => request(`/quiz/history/${id}`, { method: 'DELETE' }),

  register: (payload) =>
    request('/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) =>
    request('/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  me: () => request('/auth/me'),
}
