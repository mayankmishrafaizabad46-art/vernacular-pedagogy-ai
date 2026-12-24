import React, { useEffect, useState } from 'react'
import { Sparkles, Volume2, BookHeart, Lightbulb, Wand2, HeartHandshake, Printer } from 'lucide-react'
import { api } from '../services/api'
import { speakText } from '../services/audio'
import FlashcardTile from '../components/FlashcardTile'

export default function StoryFlashcardsPage({
  languages,
  sampleTopics,
  targetLang,
  gradeLevel,
  initialTopic,
  onUpdated,
}) {
  const [topic, setTopic] = useState(
    initialTopic || 'Water Cycle & Rain: how the sun warms water to make clouds and rain'
  )
  const [cardCount, setCardCount] = useState(4)
  const [pack, setPack] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [showEnglish, setShowEnglish] = useState(true)

  useEffect(() => {
    if (initialTopic) {
      setTopic(initialTopic)
    }
  }, [initialTopic])

  const currentLang = languages.find((l) => l.code === targetLang) || {
    name: 'Hindi',
    native_name: 'हिन्दी',
    emoji: '🇮🇳',
  }

  const handleGenerate = async (overrideTopic) => {
    const q = (overrideTopic ?? topic).trim()
    if (!q) return
    setLoading(true)
    setError('')
    try {
      const res = await api.simplify({
        topic: q,
        grade_level: gradeLevel,
        target_language: targetLang,
        flashcard_count: cardCount,
        save_to_db: true,
      })
      setPack(res)
      if (onUpdated) onUpdated()
    } catch (err) {
      setError(err.message || 'Could not generate story pack.')
    } finally {
      setLoading(false)
    }
  }

  const handleToggleMastered = async (card) => {
    try {
      const updated = await api.updateFlashcard(card.id, { mastered: !card.mastered })
      setPack((prev) =>
        prev
          ? {
              ...prev,
              flashcards: prev.flashcards.map((c) => (c.id === updated.id ? updated : c)),
            }
          : prev
      )
      if (onUpdated) onUpdated()
    } catch {
      // ignore silently
    }
  }

  return (
    <div className="space-y-6 animate-pop">
      {/* Prompt Builder */}
      <div className="bg-white rounded-[2rem] border-[3px] border-purple-200 shadow-[0_12px_36px_rgba(168,85,247,0.12)] p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-purple-400 to-fuchsia-500 text-white flex items-center justify-center text-2xl shadow-md">
              📖
            </div>
            <div>
              <h2 className="text-xl font-display font-bold text-slate-800">
                Gemini Story Studio & Visual Flashcards
              </h2>
              <p className="text-xs font-bold text-purple-600">
                Turns any lesson into a {gradeLevel} story, real-life examples & 3D flip cards in{' '}
                {currentLang.name}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 text-xs font-extrabold text-slate-600 bg-purple-50 px-3 py-2 rounded-2xl border border-purple-100">
            <span>Cards:</span>
            {[3, 4, 5, 6].map((n) => (
              <button
                key={n}
                type="button"
                onClick={() => setCardCount(n)}
                className={`w-7 h-7 rounded-xl cursor-pointer transition ${
                  cardCount === n ? 'bg-purple-500 text-white shadow-sm' : 'hover:bg-purple-200'
                }`}
              >
                {n}
              </button>
            ))}
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Enter a lesson topic (e.g., Parts of a Plant, Counting 1 to 5, Solar System)..."
            className="flex-1 rounded-2xl border-2 border-purple-100 focus:border-purple-400 focus:outline-none bg-purple-50/35 px-4 py-3.5 text-base font-bold text-slate-800"
          />
          <button
            type="button"
            onClick={() => handleGenerate()}
            disabled={loading || !topic.trim()}
            className="btn-bouncy px-7 py-3.5 rounded-2xl bg-gradient-to-r from-purple-500 via-fuchsia-500 to-pink-500 text-white font-display font-bold text-base shadow-lg shadow-purple-200 flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
          >
            {loading ? (
              <>
                <Sparkles className="w-5 h-5 animate-spin" /> Creating Magic...
              </>
            ) : (
              <>
                <Wand2 className="w-5 h-5" /> Create Story & Cards
              </>
            )}
          </button>
        </div>

        <div className="flex flex-wrap gap-2">
          {sampleTopics.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => {
                setTopic(t.prompt)
                handleGenerate(t.prompt)
              }}
              className="btn-bouncy px-3 py-1.5 rounded-full bg-purple-50 border border-purple-200 hover:border-purple-400 text-xs font-bold text-purple-800 flex items-center gap-1 cursor-pointer"
            >
              <span>{t.emoji}</span>
              <span>{t.title}</span>
            </button>
          ))}
        </div>

        {error && (
          <div className="text-xs font-bold text-rose-700 bg-rose-50 border border-rose-200 rounded-2xl p-3">
            ⚠️ {error}
          </div>
        )}
      </div>

      {/* Generated Story Pack */}
      {!pack ? (
        <div className="rounded-[2rem] border-2 border-dashed border-purple-200 bg-white/60 p-10 text-center space-y-2">
          <div className="text-6xl animate-float">🧚</div>
          <h3 className="font-display text-xl font-bold text-slate-700">
            Let&apos;s turn a lesson into a joyful story!
          </h3>
          <p className="text-sm font-semibold text-slate-500 max-w-md mx-auto">
            Click <strong>Create Story & Cards</strong> above to generate a custom tale, 3
            everyday village examples, and colorful flippable flashcards!
          </p>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Story Card */}
            <div className="lg:col-span-2 bg-gradient-to-br from-amber-50 via-white to-rose-50 rounded-[2rem] border-[3px] border-amber-200 p-6 shadow-lg space-y-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <span className="inline-flex items-center gap-1 text-[11px] font-extrabold uppercase tracking-wider bg-amber-200/70 text-amber-900 px-3 py-1 rounded-full mb-2">
                    <BookHeart className="w-3.5 h-3.5" /> {pack.grade_level} • {pack.provider}
                  </span>
                  <h3 className="text-2xl font-display font-bold text-slate-800 indic-text">
                    {pack.title}
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={() => speakText(pack.story_text, targetLang, pack.story_english)}
                  className="btn-bouncy px-4 py-2.5 rounded-2xl bg-amber-400 hover:bg-amber-500 text-white font-extrabold text-sm flex items-center gap-2 shadow-md cursor-pointer"
                >
                  <Volume2 className="w-4 h-4" /> Read Aloud
                </button>
              </div>

              <p className="indic-text text-lg font-bold text-slate-800 whitespace-pre-line bg-white/80 rounded-2xl p-4 border border-amber-100">
                {pack.story_text}
              </p>

              {pack.story_english && (
                <div>
                  <button
                    type="button"
                    onClick={() => setShowEnglish((v) => !v)}
                    className="text-xs font-extrabold text-sky-600 hover:underline cursor-pointer mb-2"
                  >
                    {showEnglish ? 'Hide' : 'Show'} Teacher English Reference
                  </button>
                  {showEnglish && (
                    <p className="text-sm font-semibold text-slate-600 bg-sky-50/80 rounded-2xl p-3 border border-sky-100">
                      {pack.story_english}
                    </p>
                  )}
                </div>
              )}

              {pack.moral && (
                <div className="bg-emerald-100/80 border border-emerald-200 rounded-2xl px-4 py-3 flex items-center gap-2.5 text-sm font-extrabold text-emerald-900">
                  <HeartHandshake className="w-5 h-5 shrink-0 text-emerald-600" />
                  <span>Moral: {pack.moral}</span>
                </div>
              )}
            </div>

            {/* Real-Life Examples Card */}
            <div className="bg-gradient-to-br from-sky-50 to-cyan-50 rounded-[2rem] border-[3px] border-sky-200 p-6 shadow-lg space-y-4">
              <h3 className="text-lg font-display font-bold text-sky-900 flex items-center gap-2">
                <Lightbulb className="w-5 h-5 text-amber-500" /> Real-Life Examples
              </h3>
              <p className="text-xs font-bold text-sky-700">
                Simple classroom & home activities to make it click!
              </p>
              <div className="space-y-3">
                {pack.real_life_examples.map((ex, i) => (
                  <div
                    key={i}
                    className="bg-white rounded-2xl p-4 border-2 border-sky-100 shadow-sm flex items-start gap-3"
                  >
                    <span className="w-7 h-7 shrink-0 rounded-full bg-gradient-to-br from-sky-400 to-cyan-400 text-white text-xs font-extrabold flex items-center justify-center">
                      {i + 1}
                    </span>
                    <p className="text-sm font-bold text-slate-700 leading-relaxed">{ex}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Interactive 3D Flip Flashcards */}
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-xl font-display font-bold text-slate-800 flex items-center gap-2">
                🃏 Interactive Visual Flashcards ({pack.flashcards.length})
              </h3>
              <div className="flex items-center gap-3">
                <span className="text-xs font-bold text-slate-500 hidden sm:inline">
                  Tap any card to flip • Tap speaker to hear
                </span>
                <button
                  type="button"
                  onClick={() => window.print()}
                  className="no-print btn-bouncy px-3.5 py-2 rounded-2xl bg-white border-2 border-purple-200 hover:border-purple-400 text-xs font-extrabold text-purple-700 flex items-center gap-1.5 shadow-sm cursor-pointer"
                >
                  <Printer className="w-3.5 h-3.5" /> Print Cards
                </button>
              </div>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {pack.flashcards.map((card) => (
                <FlashcardTile
                  key={card.id}
                  card={card}
                  onToggleMastered={handleToggleMastered}
                />
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
