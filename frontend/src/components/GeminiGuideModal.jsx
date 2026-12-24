import React from 'react'
import { X, Sparkles, CheckCircle2, KeyRound, Volume2 } from 'lucide-react'

export default function GeminiGuideModal({ open, onClose, providers }) {
  if (!open) return null
  const geminiLive = providers?.gemini_configured

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-900/45 backdrop-blur-sm flex items-center justify-center p-4"
      onClick={onClose}
    >
      <div
        className="animate-pop w-full max-w-lg bg-white rounded-[2rem] border-[3px] border-purple-200 shadow-2xl p-6 space-y-4"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-purple-500 to-fuchsia-500 text-white flex items-center justify-center shadow-md">
              <Sparkles className="w-6 h-6" />
            </div>
            <div>
              <h3 className="font-display text-xl font-bold text-slate-800">
                AI &amp; Voice Engine Status
              </h3>
              <p className="text-xs font-bold text-slate-500">
                Modular Gemini API + Bhashini + IndicTrans2 + Offline Fallback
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

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs font-bold">
          <div className="rounded-2xl bg-purple-50 border border-purple-100 p-3 space-y-1">
            <div className="text-purple-700 uppercase tracking-wider text-[10px]">Text &amp; Pedagogy</div>
            <div className="text-slate-800 text-sm font-extrabold">
              {providers?.active_text_provider || 'local-smart'}
            </div>
            <div className="text-slate-500">Model: {providers?.gemini_text_model || 'gemini-helium'}</div>
          </div>
          <div className="rounded-2xl bg-emerald-50 border border-emerald-100 p-3 space-y-1">
            <div className="text-emerald-700 uppercase tracking-wider text-[10px] flex items-center gap-1">
              <Volume2 className="w-3 h-3" /> Voice (TTS)
            </div>
            <div className="text-slate-800 text-sm font-extrabold">
              {providers?.active_tts_provider || 'gtts (+ browser fallback)'}
            </div>
            <div className="text-slate-500">Model: {providers?.gemini_tts_model || 'gemini-3.8-flash-tts'}</div>
          </div>
        </div>

        {geminiLive ? (
          <div className="rounded-2xl bg-emerald-50 border-2 border-emerald-200 p-4 flex items-center gap-2.5 text-sm font-bold text-emerald-800">
            <CheckCircle2 className="w-5 h-5 shrink-0 text-emerald-600" />
            <span>Live Gemini Helium &amp; Gemini 3.8 Flash TTS are active!</span>
          </div>
        ) : (
          <div className="rounded-2xl bg-amber-50 border-2 border-amber-200 p-4 space-y-2 text-xs font-bold text-amber-900">
            <div className="flex items-center gap-1.5 text-sm font-extrabold">
              <KeyRound className="w-4 h-4 text-amber-600" /> Optional: Unlock Live Gemini AI
            </div>
            <p className="text-amber-800 leading-relaxed">
              Every feature works offline right now via the built-in smart fallback. To enable
              fluent live translation, stories, quizzes &amp; expressive teacher voice:
            </p>
            <ol className="list-decimal list-inside space-y-1 text-slate-700">
              <li>
                Copy <code className="bg-white px-1.5 py-0.5 rounded">.env.example</code> to{' '}
                <code className="bg-white px-1.5 py-0.5 rounded">.env</code> inside{' '}
                <code className="bg-white px-1.5 py-0.5 rounded">D:\vernacular-pedagogy-ai\</code>
              </li>
              <li>
                Add your free key:{' '}
                <code className="bg-white px-1.5 py-0.5 rounded">GEMINI_API_KEY=your_key</code>
              </li>
              <li>Restart the FastAPI backend — the badge turns green automatically!</li>
            </ol>
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="btn-bouncy px-6 py-2.5 rounded-2xl bg-slate-800 hover:bg-slate-900 text-white text-sm font-display font-bold cursor-pointer"
          >
            Got It!
          </button>
        </div>
      </div>
    </div>
  )
}
