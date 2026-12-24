import React from 'react'
import { Sparkles, Star, BookOpen, Globe2, GraduationCap, ArrowRight } from 'lucide-react'

function PeacockMascot() {
  return (
    <svg
      viewBox="0 0 180 180"
      className="w-28 h-28 sm:w-36 sm:h-36 animate-float drop-shadow-[0_14px_24px_rgba(249,115,22,0.22)]"
      role="img"
      aria-label="Mitra the friendly peacock mascot"
    >
      {/* Colorful feather fan */}
      <g>
        <ellipse cx="90" cy="74" rx="56" ry="48" fill="#0EA5E9" opacity="0.22" />
        {[
          { angle: -64, color: '#10B981', eye: '#FACC15' },
          { angle: -38, color: '#06B6D4', eye: '#F59E0B' },
          { angle: -13, color: '#3B82F6', eye: '#FB7185' },
          { angle: 13, color: '#8B5CF6', eye: '#FDE047' },
          { angle: 38, color: '#06B6D4', eye: '#F59E0B' },
          { angle: 64, color: '#10B981', eye: '#FACC15' },
        ].map((f, i) => (
          <g key={i} transform={`rotate(${f.angle} 90 112)`}>
            <ellipse cx="90" cy="54" rx="15" ry="40" fill={f.color} />
            <circle cx="90" cy="36" r="8" fill={f.eye} />
            <circle cx="90" cy="36" r="4" fill="#1E293B" />
          </g>
        ))}
      </g>
      {/* Body */}
      <ellipse cx="90" cy="118" rx="30" ry="36" fill="url(#bodyGrad)" />
      {/* Belly */}
      <ellipse cx="90" cy="126" rx="19" ry="22" fill="#FEF3C7" />
      {/* Head */}
      <circle cx="90" cy="82" r="22" fill="url(#headGrad)" />
      {/* Crown tufts */}
      <line x1="84" y1="61" x2="80" y2="48" stroke="#F59E0B" strokeWidth="3.5" strokeLinecap="round" />
      <circle cx="80" cy="46" r="4" fill="#FACC15" />
      <line x1="90" y1="60" x2="90" y2="44" stroke="#F59E0B" strokeWidth="3.5" strokeLinecap="round" />
      <circle cx="90" cy="42" r="4.5" fill="#FB7185" />
      <line x1="96" y1="61" x2="100" y2="48" stroke="#F59E0B" strokeWidth="3.5" strokeLinecap="round" />
      <circle cx="100" cy="46" r="4" fill="#FACC15" />
      {/* Eyes */}
      <circle cx="81" cy="80" r="5" fill="#FFFFFF" />
      <circle cx="99" cy="80" r="5" fill="#FFFFFF" />
      <circle cx="82" cy="80" r="2.7" fill="#0F172A" />
      <circle cx="100" cy="80" r="2.7" fill="#0F172A" />
      <circle cx="83" cy="79" r="1" fill="#FFFFFF" />
      <circle cx="101" cy="79" r="1" fill="#FFFFFF" />
      {/* Rosy cheeks */}
      <circle cx="74" cy="87" r="4" fill="#FDA4AF" opacity="0.7" />
      <circle cx="106" cy="87" r="4" fill="#FDA4AF" opacity="0.7" />
      {/* Happy beak */}
      <polygon points="84,86 96,86 90,96" fill="#F59E0B" />
      {/* Little book held in front */}
      <rect x="70" y="122" width="40" height="24" rx="5" fill="#FF6B6B" stroke="#FFFFFF" strokeWidth="2.5" />
      <line x1="90" y1="122" x2="90" y2="146" stroke="#FFFFFF" strokeWidth="2" />
      {/* Cute feet */}
      <path d="M77 152 L73 160 M77 152 L80 160 M103 152 L100 160 M103 152 L107 160" stroke="#F59E0B" strokeWidth="4" strokeLinecap="round" />
      <defs>
        <linearGradient id="bodyGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#0284C7" />
          <stop offset="100%" stopColor="#0D9488" />
        </linearGradient>
        <linearGradient id="headGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#38BDF8" />
          <stop offset="100%" stopColor="#0284C7" />
        </linearGradient>
      </defs>
    </svg>
  )
}

export default function HeroBanner({ stats, onStartTranslate, onOpenGuide, geminiReady }) {
  return (
    <section className="no-print relative overflow-hidden rounded-[2.25rem] border-[3px] border-white bg-gradient-to-br from-amber-100 via-orange-50 to-sky-100 shadow-[0_18px_50px_rgba(249,115,22,0.14)] p-5 sm:p-7">
      {/* Decorative soft bubbles */}
      <div className="pointer-events-none absolute -top-10 -right-10 w-44 h-44 rounded-full bg-sky-300/25 blur-2xl" />
      <div className="pointer-events-none absolute -bottom-12 -left-10 w-48 h-48 rounded-full bg-amber-300/30 blur-2xl" />

      <div className="relative flex flex-col md:flex-row items-center justify-between gap-6">
        <div className="space-y-3 text-center md:text-left max-w-2xl">
          <div className="inline-flex flex-wrap items-center justify-center md:justify-start gap-2">
            <span className="px-3 py-1 rounded-full bg-white/85 border border-amber-200 text-xs font-extrabold text-amber-800 shadow-sm inline-flex items-center gap-1.5">
              <GraduationCap className="w-3.5 h-3.5 text-orange-500" /> NEP 2020 • Nursery to Class 5
            </span>
            <button
              type="button"
              onClick={onOpenGuide}
              className={`px-3 py-1 rounded-full text-xs font-extrabold border shadow-sm inline-flex items-center gap-1.5 cursor-pointer transition hover:scale-105 ${
                geminiReady
                  ? 'bg-emerald-500 border-emerald-500 text-white'
                  : 'bg-white/90 border-purple-200 text-purple-700 hover:bg-purple-50'
              }`}
            >
              <Sparkles className="w-3.5 h-3.5" />
              {geminiReady ? 'Gemini Helium + 3.8 TTS Live' : 'Gemini Ready • Local Mode Active'}
            </button>
          </div>

          <h2 className="text-2xl sm:text-4xl font-display font-bold text-slate-800 leading-tight">
            Every Child Learns Best in Their{' '}
            <span className="bg-gradient-to-r from-orange-500 via-rose-500 to-purple-600 bg-clip-text text-transparent">
              Mother Tongue!
            </span>
          </h2>
          <p className="text-sm sm:text-base font-bold text-slate-600 leading-relaxed">
            Teach in Hindi or English while kids hear warm voice audio, flip colorful flashcards,
            enjoy village stories, and win stars in 7 Indian languages.
          </p>

          <div className="flex flex-wrap items-center justify-center md:justify-start gap-2.5 pt-1">
            <button
              type="button"
              onClick={onStartTranslate}
              className="btn-bouncy btn-3d px-5 py-2.5 rounded-2xl bg-gradient-to-r from-orange-400 via-amber-400 to-yellow-400 text-white font-display font-bold text-sm inline-flex items-center gap-2 cursor-pointer"
            >
              Start Teaching Now <ArrowRight className="w-4 h-4" />
            </button>

            <div className="flex flex-wrap items-center justify-center gap-2">
              <span className="px-3 py-1.5 rounded-2xl bg-white/80 border border-white text-xs font-extrabold text-slate-700 inline-flex items-center gap-1 shadow-sm">
                <Globe2 className="w-3.5 h-3.5 text-sky-500" /> {stats.languages_used || 7} Languages
              </span>
              <span className="px-3 py-1.5 rounded-2xl bg-white/80 border border-white text-xs font-extrabold text-slate-700 inline-flex items-center gap-1 shadow-sm">
                <BookOpen className="w-3.5 h-3.5 text-orange-500" /> {stats.total_lessons || 0} Lessons
              </span>
              <span className="px-3 py-1.5 rounded-2xl bg-white/80 border border-white text-xs font-extrabold text-amber-600 inline-flex items-center gap-1 shadow-sm">
                <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" /> {stats.total_stars || 0} Stars
              </span>
            </div>
          </div>
        </div>

        <div className="shrink-0 flex flex-col items-center">
          <PeacockMascot />
          <span className="mt-1 px-3 py-0.5 rounded-full bg-white/85 text-[11px] font-extrabold text-teal-700 shadow-sm">
            Hi! I&apos;m Mitra ✨
          </span>
        </div>
      </div>
    </section>
  )
}
