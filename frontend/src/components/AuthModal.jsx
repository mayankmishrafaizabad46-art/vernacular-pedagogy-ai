import React, { useState } from 'react'
import { X, LogIn, UserPlus, LogOut, GraduationCap } from 'lucide-react'
import { api, setAuthToken } from '../services/api'

export default function AuthModal({ open, onClose, user, onAuthChange }) {
  const [mode, setMode] = useState('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [role, setRole] = useState('teacher')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  if (!open) return null

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const res =
        mode === 'register'
          ? await api.register({ name, email, password, role })
          : await api.login({ email, password })
      setAuthToken(res.access_token)
      onAuthChange(res.user)
      onClose()
      setPassword('')
    } catch (err) {
      setError(err.message || 'Authentication failed.')
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    setAuthToken('')
    onAuthChange(null)
    onClose()
  }

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-900/45 backdrop-blur-sm flex items-center justify-center p-4"
      onClick={onClose}
    >
      <div
        className="animate-pop w-full max-w-md bg-white rounded-[2rem] border-[3px] border-sky-200 shadow-2xl p-6 space-y-4"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-sky-400 to-indigo-500 text-white flex items-center justify-center shadow-md">
              <GraduationCap className="w-6 h-6" />
            </div>
            <div>
              <h3 className="font-display text-xl font-bold text-slate-800">
                {user ? 'Classroom Profile' : mode === 'login' ? 'Sign In' : 'Create Account'}
              </h3>
              <p className="text-xs font-bold text-slate-500">
                Optional JWT auth for teachers &amp; students
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-2 rounded-xl hover:bg-slate-100 text-slate-500 cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {user ? (
          <div className="space-y-4">
            <div className="rounded-2xl bg-sky-50 border-2 border-sky-100 p-4 space-y-1">
              <div className="text-lg font-display font-bold text-slate-800">
                {user.role === 'teacher' ? '👩‍🏫' : '🧒'} {user.name}
              </div>
              <div className="text-xs font-bold text-slate-500">{user.email}</div>
              <span className="inline-block mt-1 px-2.5 py-0.5 rounded-full bg-sky-200 text-sky-900 text-[11px] font-extrabold uppercase">
                {user.role}
              </span>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="btn-bouncy w-full py-3 rounded-2xl bg-rose-500 hover:bg-rose-600 text-white font-display font-bold text-sm flex items-center justify-center gap-2 cursor-pointer"
            >
              <LogOut className="w-4 h-4" /> Sign Out
            </button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-3">
            <div className="grid grid-cols-2 gap-2 bg-slate-100 p-1 rounded-2xl">
              {['login', 'register'].map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => {
                    setMode(m)
                    setError('')
                  }}
                  className={`py-2 rounded-xl text-xs font-extrabold cursor-pointer transition ${
                    mode === m ? 'bg-white text-sky-700 shadow-sm' : 'text-slate-500'
                  }`}
                >
                  {m === 'login' ? 'Sign In' : 'Register'}
                </button>
              ))}
            </div>

            {mode === 'register' && (
              <>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Full name (e.g. Priya Sharma)"
                  className="w-full rounded-2xl border-2 border-slate-200 focus:border-sky-400 focus:outline-none px-4 py-2.5 text-sm font-bold"
                />
                <div className="flex gap-2">
                  {[
                    { id: 'teacher', label: '👩‍🏫 Teacher' },
                    { id: 'student', label: '🧒 Student' },
                  ].map((r) => (
                    <button
                      key={r.id}
                      type="button"
                      onClick={() => setRole(r.id)}
                      className={`flex-1 py-2 rounded-2xl border-2 text-xs font-extrabold cursor-pointer ${
                        role === r.id
                          ? 'bg-sky-100 border-sky-400 text-sky-900'
                          : 'bg-slate-50 border-slate-200 text-slate-600'
                      }`}
                    >
                      {r.label}
                    </button>
                  ))}
                </div>
              </>
            )}

            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Email address"
              className="w-full rounded-2xl border-2 border-slate-200 focus:border-sky-400 focus:outline-none px-4 py-2.5 text-sm font-bold"
            />
            <input
              type="password"
              required
              minLength={mode === 'register' ? 6 : 1}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={mode === 'register' ? 'Password (min 6 chars)' : 'Password'}
              className="w-full rounded-2xl border-2 border-slate-200 focus:border-sky-400 focus:outline-none px-4 py-2.5 text-sm font-bold"
            />

            {error && (
              <div className="text-xs font-bold text-rose-700 bg-rose-50 border border-rose-200 rounded-xl p-2.5">
                ⚠️ {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="btn-bouncy w-full py-3 rounded-2xl bg-gradient-to-r from-sky-500 to-indigo-500 text-white font-display font-bold text-sm flex items-center justify-center gap-2 shadow-md cursor-pointer disabled:opacity-50"
            >
              {mode === 'login' ? <LogIn className="w-4 h-4" /> : <UserPlus className="w-4 h-4" />}
              {loading ? 'Please wait...' : mode === 'login' ? 'Sign In' : 'Create Account'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
