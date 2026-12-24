import React, { useRef, useState } from 'react'
import {
  Languages,
  Mic,
  MicOff,
  Sparkles,
  BookOpenCheck,
  ArrowRight,
  CheckCircle2,
  Lightbulb,
  Copy,
  Check,
} from 'lucide-react'
import { api } from '../services/api'
import { playChime, speakText, stopSpeaking } from '../services/audio'
import AudioWaveButton from '../components/AudioWaveButton'

export default function TranslatePage({
  languages,
  grades,
  sampleTopics,
  targetLang,
  setTargetLang,
  gradeLevel,
  setGradeLevel,
  onLessonSaved,
  onJumpToTab,
}) {
  const [sourceLang, setSourceLang] = useState('en')
  const [inputText, setInputText] = useState(
    'The sun warms water in rivers and ponds. Water rises as vapor, forms clouds, and falls back as rain to help plants grow.'
  )
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [listening, setListening] = useState(false)
  const [playing, setPlaying] = useState(false)
  const [audioNote, setAudioNote] = useState('')
  const [speechRate, setSpeechRate] = useState(0.85)
  const [copied, setCopied] = useState(false)
  const recognitionRef = useRef(null)

  const currentLang = languages.find((l) => l.code === targetLang) || {
    name: 'Hindi',
    native_name: 'हिन्दी',
    emoji: '🇮🇳',
  }

  const handleTranslate = async (overrideText) => {
    const text = (overrideText ?? inputText).trim()
    if (!text) return
    setLoading(true)
    setError('')
    setAudioNote('')
    try {
      const data = await api.translate({
        text,
        source_language: sourceLang,
        target_language: targetLang,
        grade_level: gradeLevel,
        save_to_db: true,
      })
      setResult(data)
      if (onLessonSaved) onLessonSaved()
    } catch (err) {
      setError(err.message || 'Could not translate right now.')
    } finally {
      setLoading(false)
    }
  }

  const handleMicToggle = () => {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRec) {
      setError('Voice typing is supported in Chrome / Edge browsers. Please type your lesson above!')
      return
    }
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop()
      setListening(false)
      return
    }
    setError('')
    const rec = new SpeechRec()
    rec.lang = sourceLang === 'hi' ? 'hi-IN' : 'en-IN'
    rec.interimResults = false
    rec.maxAlternatives = 1
    rec.onstart = () => setListening(true)
    rec.onresult = (e) => {
      const transcript = e.results?.[0]?.[0]?.transcript || ''
      if (transcript) {
        setInputText((prev) => (prev ? `${prev} ${transcript}` : transcript))
      }
    }
    rec.onerror = () => setListening(false)
    rec.onend = () => setListening(false)
    recognitionRef.current = rec
    rec.start()
  }

  const handleSpeak = async () => {
    if (!result?.translated_text) return
    if (playing) {
      stopSpeaking()
      setPlaying(false)
      return
    }
    setPlaying(true)
    const info = await speakText(
      result.translated_text,
      targetLang,
      result.transliteration || result.source_text,
      speechRate
    )
    setAudioNote(info.note || '')
    setTimeout(() => setPlaying(false), 2200)
  }

  const handleCopy = async () => {
    if (!result?.translated_text) return
    try {
      await navigator.clipboard.writeText(result.translated_text)
      setCopied(true)
      playChime('flip')
      setTimeout(() => setCopied(false), 1800)
    } catch {
      // ignore clipboard errors
    }
  }

  return (
    <div className="space-y-6 animate-pop">
      {/* Quick Starter Topic Chips */}
      <div className="flex flex-wrap items-center gap-2">
        <span className="text-xs font-extrabold uppercase tracking-wider text-orange-600 mr-1">
          ⚡ Try a Lesson:
        </span>
        {sampleTopics.slice(0, 6).map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => {
              setInputText(t.prompt)
              setGradeLevel(t.grade)
              handleTranslate(t.prompt)
            }}
            className="btn-bouncy px-3 py-1.5 rounded-full bg-white border-2 border-amber-200 hover:border-orange-400 text-xs font-bold text-slate-700 flex items-center gap-1.5 shadow-sm cursor-pointer"
          >
            <span>{t.emoji}</span>
            <span>{t.title}</span>
          </button>
        ))}
      </div>

      {/* Side-by-Side Translator Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Teacher Input */}
        <div className="bg-white rounded-[2rem] border-[3px] border-amber-200 shadow-[0_12px_36px_rgba(251,146,60,0.12)] p-6 flex flex-col gap-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-orange-400 to-amber-400 text-white flex items-center justify-center text-xl shadow-md">
                👩‍🏫
              </div>
              <div>
                <h2 className="text-lg font-display font-bold text-slate-800">Teacher Says</h2>
                <p className="text-xs font-bold text-slate-400">Type or speak your lesson</p>
              </div>
            </div>

            <div className="flex items-center gap-1 bg-amber-50 p-1 rounded-2xl border border-amber-200">
              {[
                { code: 'en', label: 'English' },
                { code: 'hi', label: 'हिन्दी' },
              ].map((s) => (
                <button
                  key={s.code}
                  type="button"
                  onClick={() => setSourceLang(s.code)}
                  className={`px-3 py-1 rounded-xl text-xs font-extrabold cursor-pointer transition ${
                    sourceLang === s.code
                      ? 'bg-orange-400 text-white shadow-sm'
                      : 'text-slate-600 hover:bg-amber-100'
                  }`}
                >
                  {s.label}
                </button>
              ))}
            </div>
          </div>

          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            rows={5}
            placeholder="Write a simple sentence for your students... e.g. 'Mango is yellow and sweet!'"
            className="w-full rounded-2xl border-2 border-amber-100 focus:border-orange-400 focus:outline-none bg-amber-50/35 p-4 text-base font-semibold text-slate-800 resize-none leading-relaxed"
          />

          <div className="flex flex-wrap items-center justify-between gap-3">
            <button
              type="button"
              onClick={handleMicToggle}
              className={`btn-bouncy px-4 py-3 rounded-2xl border-2 font-extrabold text-sm flex items-center gap-2 cursor-pointer ${
                listening
                  ? 'bg-rose-500 border-rose-500 text-white animate-pulse shadow-lg shadow-rose-200'
                  : 'bg-rose-50 border-rose-200 text-rose-600 hover:bg-rose-100'
              }`}
            >
              {listening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
              {listening ? 'Listening...' : 'Speak Lesson'}
            </button>

            <button
              type="button"
              onClick={() => handleTranslate()}
              disabled={loading || !inputText.trim()}
              className="btn-bouncy flex-1 sm:flex-none px-7 py-3 rounded-2xl bg-gradient-to-r from-orange-400 via-amber-400 to-yellow-400 hover:from-orange-500 hover:to-amber-500 disabled:opacity-50 text-white font-display font-bold text-base shadow-lg shadow-orange-200 flex items-center justify-center gap-2 cursor-pointer"
            >
              {loading ? (
                <>
                  <Sparkles className="w-5 h-5 animate-spin" /> Translating...
                </>
              ) : (
                <>
                  <Languages className="w-5 h-5" /> Translate to {currentLang.name}
                  <ArrowRight className="w-5 h-5" />
                </>
              )}
            </button>
          </div>

          {error && (
            <div className="text-xs font-bold text-rose-700 bg-rose-50 border border-rose-200 rounded-2xl p-3">
              ⚠️ {error}
            </div>
          )}
        </div>

        {/* Mother-Tongue Output */}
        <div className="bg-gradient-to-br from-emerald-50 via-teal-50/70 to-sky-50 rounded-[2rem] border-[3px] border-emerald-200 shadow-[0_12px_36px_rgba(16,185,129,0.12)] p-6 flex flex-col gap-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-emerald-400 to-teal-400 text-white flex items-center justify-center text-xl shadow-md">
                {currentLang.emoji}
              </div>
              <div>
                <h2 className="text-lg font-display font-bold text-slate-800">
                  Students Hear & Read
                </h2>
                <p className="text-xs font-bold text-emerald-700 indic-text">
                  {currentLang.name} • {currentLang.native_name} • {gradeLevel}
                </p>
              </div>
            </div>

            {result && (
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => setSpeechRate((r) => (r < 0.9 ? 1.0 : 0.78))}
                  className="px-2.5 py-2 rounded-2xl bg-white/90 border-2 border-emerald-200 text-[11px] font-extrabold text-emerald-700 cursor-pointer hover:bg-white"
                  title="Switch reading speed"
                >
                  {speechRate < 0.9 ? '🐢 Slow' : '🐇 Normal'}
                </button>
                <button
                  type="button"
                  onClick={handleCopy}
                  className="btn-bouncy p-2.5 rounded-2xl bg-white/90 border-2 border-emerald-200 text-emerald-700 cursor-pointer hover:bg-white"
                  title="Copy translation"
                >
                  {copied ? <Check className="w-4 h-4 text-emerald-600" /> : <Copy className="w-4 h-4" />}
                </button>
                <AudioWaveButton playing={playing} onClick={handleSpeak} />
              </div>
            )}
          </div>

          {!result ? (
            <div className="flex-1 min-h-[180px] rounded-2xl border-2 border-dashed border-emerald-200 bg-white/60 flex flex-col items-center justify-center text-center p-6 gap-2">
              <div className="text-5xl animate-float">🌈</div>
              <p className="font-display text-lg font-bold text-slate-700">
                Ready for joyful translation!
              </p>
              <p className="text-sm font-semibold text-slate-500 max-w-xs">
                Click <span className="text-orange-500 font-bold">Translate</span> or tap any starter
                lesson above to see it in {currentLang.name}.
              </p>
            </div>
          ) : (
            <div className="space-y-3 flex-1 flex flex-col">
              <div className="bg-white rounded-2xl border-2 border-emerald-100 p-4 shadow-sm">
                <p className="indic-text text-xl font-bold text-slate-800 whitespace-pre-line">
                  {result.translated_text}
                </p>
              </div>

              {result.transliteration && (
                <div className="bg-sky-100/70 rounded-2xl px-4 py-2.5 text-sm font-bold text-sky-900">
                  <span className="uppercase text-[10px] tracking-wider text-sky-700 block mb-0.5">
                    🗣️ Easy Pronunciation Guide
                  </span>
                  {result.transliteration}
                </div>
              )}

              {result.cultural_note && (
                <div className="bg-amber-100/75 rounded-2xl px-4 py-2.5 text-xs font-bold text-amber-900 flex items-start gap-2">
                  <Lightbulb className="w-4 h-4 shrink-0 mt-0.5 text-amber-600" />
                  <span>{result.cultural_note}</span>
                </div>
              )}

              {audioNote && (
                <div className="text-[11px] font-bold text-teal-700 px-1">🔊 {audioNote}</div>
              )}

              <div className="mt-auto pt-2 flex flex-wrap items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 text-xs font-extrabold text-emerald-700 bg-emerald-100 px-3 py-1 rounded-full">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  Saved to DB • {result.provider}
                </span>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => onJumpToTab('story', result.source_text)}
                    className="btn-bouncy px-3 py-1.5 rounded-xl bg-purple-500 hover:bg-purple-600 text-white text-xs font-extrabold cursor-pointer flex items-center gap-1"
                  >
                    <BookOpenCheck className="w-3.5 h-3.5" /> Make Story & Cards
                  </button>
                  <button
                    type="button"
                    onClick={() => onJumpToTab('quiz', result.source_text)}
                    className="btn-bouncy px-3 py-1.5 rounded-xl bg-sky-500 hover:bg-sky-600 text-white text-xs font-extrabold cursor-pointer"
                  >
                    🎮 Play Quiz
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Key Words Strip */}
      {result?.key_words?.length > 0 && (
        <div className="bg-white/90 rounded-3xl border-2 border-purple-100 p-5 shadow-sm">
          <h3 className="text-sm font-display font-bold text-purple-700 mb-3 flex items-center gap-2">
            ✨ Magic Words in {currentLang.name}
          </h3>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3">
            {result.key_words.map((kw, i) => (
              <button
                key={`${kw.english}-${i}`}
                type="button"
                onClick={() => speakText(kw.native, targetLang, kw.transliteration || kw.english)}
                className="btn-bouncy rounded-2xl bg-gradient-to-b from-purple-50 to-white border-2 border-purple-100 hover:border-purple-300 p-3 text-center cursor-pointer shadow-sm"
                title="Tap to hear word!"
              >
                <div className="text-3xl mb-1">{kw.emoji}</div>
                <div className="indic-text text-base font-extrabold text-slate-800">{kw.native}</div>
                <div className="text-xs font-bold text-purple-600">{kw.english}</div>
                <div className="text-[11px] font-semibold text-slate-400 italic">
                  {kw.transliteration}
                </div>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
