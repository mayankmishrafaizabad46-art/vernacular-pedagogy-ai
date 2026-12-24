import React from 'react'

export default function SelectorBar({
  languages = [],
  grades = [],
  targetLang,
  setTargetLang,
  gradeLevel,
  setGradeLevel,
  compact = false,
}) {
  return (
    <div className="bg-white/90 backdrop-blur-sm border-2 border-amber-100 rounded-3xl p-4 shadow-[0_8px_30px_rgba(255,166,0,0.08)] space-y-4">
      {/* Target Mother Tongue Pills */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-extrabold uppercase tracking-wider text-amber-700">
            🗣️ Choose Mother Tongue
          </span>
          <span className="text-xs font-bold text-slate-400">7 Indian Languages</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {languages.map((lang) => {
            const active = targetLang === lang.code
            return (
              <button
                key={lang.code}
                type="button"
                onClick={() => setTargetLang(lang.code)}
                className={`btn-bouncy px-3.5 py-2 rounded-2xl border-2 text-sm font-bold flex items-center gap-1.5 cursor-pointer ${
                  active
                    ? 'bg-gradient-to-r from-orange-400 to-amber-400 border-orange-400 text-white shadow-md shadow-orange-200'
                    : 'bg-amber-50/60 border-amber-100 text-slate-700 hover:border-orange-300 hover:bg-orange-50'
                }`}
              >
                <span className="text-base">{lang.emoji}</span>
                <span>{lang.name}</span>
                <span className={`indic-text text-xs ${active ? 'text-amber-50' : 'text-slate-500'}`}>
                  ({lang.native_name})
                </span>
              </button>
            )
          })}
        </div>
      </div>

      {/* Grade Level Pills */}
      {!compact && (
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-extrabold uppercase tracking-wider text-sky-700">
              🎒 Choose Class Level
            </span>
            <span className="text-xs font-bold text-slate-400">Nursery to Class 5</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {grades.map((g) => {
              const active = gradeLevel === g.id
              return (
                <button
                  key={g.id}
                  type="button"
                  onClick={() => setGradeLevel(g.id)}
                  className={`btn-bouncy px-3.5 py-1.5 rounded-2xl border-2 text-sm font-bold flex items-center gap-1.5 cursor-pointer ${
                    active
                      ? 'bg-gradient-to-r from-sky-400 to-cyan-400 border-sky-400 text-white shadow-md shadow-sky-200'
                      : 'bg-sky-50/60 border-sky-100 text-slate-700 hover:border-sky-300 hover:bg-sky-50'
                  }`}
                >
                  <span>{g.emoji}</span>
                  <span>{g.label}</span>
                  <span className={`text-[11px] ${active ? 'text-sky-50' : 'text-slate-400'}`}>
                    {g.age}
                  </span>
                </button>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
