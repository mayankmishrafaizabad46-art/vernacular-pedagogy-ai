import React, { useState } from 'react'
import confetti from 'canvas-confetti'
import { Volume2, RotateCw, Star, CheckCircle2 } from 'lucide-react'
import { playChime, speakText } from '../services/audio'

const THEME_STYLES = {
  amber: {
    front: 'from-amber-100 to-yellow-50 border-amber-300',
    back: 'from-amber-400 to-orange-400 border-amber-500 text-white',
    badge: 'bg-amber-200/80 text-amber-900',
  },
  coral: {
    front: 'from-rose-100 to-orange-50 border-rose-300',
    back: 'from-rose-400 to-pink-500 border-rose-500 text-white',
    badge: 'bg-rose-200/80 text-rose-900',
  },
  mint: {
    front: 'from-emerald-100 to-teal-50 border-emerald-300',
    back: 'from-emerald-400 to-teal-500 border-emerald-500 text-white',
    badge: 'bg-emerald-200/80 text-emerald-900',
  },
  sky: {
    front: 'from-sky-100 to-cyan-50 border-sky-300',
    back: 'from-sky-400 to-blue-500 border-sky-500 text-white',
    badge: 'bg-sky-200/80 text-sky-900',
  },
  violet: {
    front: 'from-purple-100 to-fuchsia-50 border-purple-300',
    back: 'from-purple-400 to-violet-500 border-purple-500 text-white',
    badge: 'bg-purple-200/80 text-purple-900',
  },
  peach: {
    front: 'from-orange-100 to-amber-50 border-orange-300',
    back: 'from-orange-400 to-amber-500 border-orange-500 text-white',
    badge: 'bg-orange-200/80 text-orange-900',
  },
}

export default function FlashcardTile({ card, onToggleMastered }) {
  const [flipped, setFlipped] = useState(false)
  const [speaking, setSpeaking] = useState(false)
  const style = THEME_STYLES[card.color_theme] || THEME_STYLES.amber

  const handleListen = async (e) => {
    e.stopPropagation()
    setSpeaking(true)
    await speakText(
      card.word_native,
      card.target_language || 'hi',
      `${card.transliteration || card.word_english}`
    )
    setTimeout(() => setSpeaking(false), 900)
  }

  const handleMaster = (e) => {
    e.stopPropagation()
    if (onToggleMastered && card.id > 0) {
      if (!card.mastered) {
        playChime('success')
        confetti({
          particleCount: 28,
          spread: 50,
          origin: { y: 0.65 },
          colors: ['#FACC15', '#22C55E', '#38BDF8', '#FB7185'],
        })
      }
      onToggleMastered(card)
    }
  }

  return (
    <div
      className="flashcard-scene h-64 cursor-pointer select-none"
      onClick={() => {
        playChime('flip')
        setFlipped((f) => !f)
      }}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault()
          setFlipped((f) => !f)
        }
      }}
      aria-label={`Flashcard for ${card.word_english}. Click to flip.`}
    >
      <div className={`flashcard-inner ${flipped ? 'is-flipped' : ''}`}>
        {/* Front Face */}
        <div
          className={`flashcard-face rounded-3xl border-[3px] bg-gradient-to-br ${style.front} p-5 flex flex-col justify-between shadow-lg`}
        >
          <div className="flex items-center justify-between">
            <span className={`text-[11px] font-extrabold px-2.5 py-1 rounded-full ${style.badge}`}>
              {card.grade_level || 'Card'}
            </span>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={handleListen}
                className={`p-2 rounded-full bg-white/90 hover:bg-white text-slate-700 shadow-sm cursor-pointer ${
                  speaking ? 'ring-2 ring-orange-400 animate-pulse' : ''
                }`}
                title="Listen"
              >
                <Volume2 className="w-4 h-4" />
              </button>
              {card.id > 0 && onToggleMastered && (
                <button
                  type="button"
                  onClick={handleMaster}
                  className={`p-2 rounded-full shadow-sm cursor-pointer ${
                    card.mastered
                      ? 'bg-amber-400 text-white'
                      : 'bg-white/90 hover:bg-white text-slate-400'
                  }`}
                  title={card.mastered ? 'Mastered!' : 'Mark as learned'}
                >
                  <Star className={`w-4 h-4 ${card.mastered ? 'fill-white' : ''}`} />
                </button>
              )}
            </div>
          </div>

          <div className="text-center my-auto">
            <div className="text-6xl mb-2 animate-float">{card.emoji || '⭐'}</div>
            <div className="indic-text text-2xl font-extrabold text-slate-800 leading-snug">
              {card.word_native}
            </div>
            {card.transliteration && (
              <div className="text-xs font-bold text-slate-500 mt-1 italic">
                “{card.transliteration}”
              </div>
            )}
          </div>

          <div className="flex items-center justify-center gap-1 text-[11px] font-extrabold text-slate-500">
            <RotateCw className="w-3.5 h-3.5" />
            <span>Tap to flip!</span>
          </div>
        </div>

        {/* Back Face */}
        <div
          className={`flashcard-face flashcard-back rounded-3xl border-[3px] bg-gradient-to-br ${style.back} p-5 flex flex-col justify-between shadow-xl`}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-extrabold uppercase tracking-wider bg-white/25 px-2.5 py-1 rounded-full">
              Meaning
            </span>
            {card.mastered && (
              <span className="flex items-center gap-1 text-xs font-extrabold bg-white/25 px-2.5 py-1 rounded-full">
                <CheckCircle2 className="w-3.5 h-3.5" /> Learned!
              </span>
            )}
          </div>

          <div className="text-center my-auto space-y-2">
            <div className="text-3xl font-display font-bold">{card.word_english}</div>
            <p className="text-sm font-bold text-white/95 leading-snug">
              {card.simple_meaning}
            </p>
            {card.example_sentence && (
              <p className="text-xs font-semibold bg-white/20 rounded-2xl p-2.5 leading-relaxed">
                {card.example_sentence}
              </p>
            )}
          </div>

          <div className="flex items-center justify-center gap-2 flex-nowrap">
            <button
              type="button"
              onClick={handleListen}
              className="px-2.5 py-1.5 rounded-full bg-white text-slate-800 text-[11px] font-extrabold flex items-center gap-1 shadow-sm cursor-pointer whitespace-nowrap"
            >
              <Volume2 className="w-3.5 h-3.5 shrink-0" /> Listen
            </button>
            {card.id > 0 && onToggleMastered && (
              <button
                type="button"
                onClick={handleMaster}
                className="px-2.5 py-1.5 rounded-full bg-white/25 hover:bg-white/35 text-white text-[11px] font-extrabold flex items-center gap-1 cursor-pointer whitespace-nowrap"
              >
                <Star className={`w-3.5 h-3.5 shrink-0 ${card.mastered ? 'fill-white' : ''}`} />
                {card.mastered ? 'Got It!' : 'I Know This'}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
