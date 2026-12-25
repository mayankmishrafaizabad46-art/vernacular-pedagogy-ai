import React, { useCallback, useEffect, useState } from 'react'
import {
  Search,
  Heart,
  Trash2,
  Volume2,
  BookOpen,
  Star,
  Trophy,
  Layers,
  GraduationCap,
} from 'lucide-react'
import { api } from '../services/api'
import { speakText } from '../services/audio'
import FlashcardTile from '../components/FlashcardTile'

export default function SavedLessonsPage({ languages, grades, refreshTick, onStatsChange }) {
  const [subTab, setSubTab] = useState('lessons')
  const [stats, setStats] = useState(null)
  const [lessons, setLessons] = useState([])
  const [flashcards, setFlashcards] = useState([])
  const [stories, setStories] = useState([])
  const [history, setHistory] = useState([])
  const [search, setSearch] = useState('')
  const [filterLang, setFilterLang] = useState('')
  const [filterGrade, setFilterGrade] = useState('')
  const [loading, setLoading] = useState(true)

  const langByCode = Object.fromEntries(languages.map((l) => [l.code, l]))

  const loadAll = useCallback(async () => {
    setLoading(true)
    try {
      const [st, ls, fc, sp, qh] = await Promise.all([
        api.stats(),
        api.listLessons({
          search: search || undefined,
          target_language: filterLang || undefined,
          grade_level: filterGrade || undefined,
        }),
        api.listFlashcards({
          target_language: filterLang || undefined,
          grade_level: filterGrade || undefined,
        }),
        api.listStories(),
        api.listQuizHistory(),
      ])
      setStats(st)
      setLessons(ls)
      setFlashcards(fc)
      setStories(sp)
      setHistory(qh)
      if (onStatsChange) onStatsChange(st)
    } finally {
      setLoading(false)
    }
  }, [search, filterLang, filterGrade, onStatsChange])

  useEffect(() => {
    loadAll()
  }, [loadAll, refreshTick])

  const handleToggleFav = async (lesson) => {
    const updated = await api.updateLesson(lesson.id, { is_favorite: !lesson.is_favorite })
    setLessons((prev) => prev.map((l) => (l.id === updated.id ? updated : l)))
    loadAll()
  }

  const handleDeleteLesson = async (id) => {
    await api.deleteLesson(id)
    setLessons((prev) => prev.filter((l) => l.id !== id))
    loadAll()
  }

  const handleToggleMaster = async (card) => {
    const updated = await api.updateFlashcard(card.id, { mastered: !card.mastered })
    setFlashcards((prev) => prev.map((c) => (c.id === updated.id ? updated : c)))
    loadAll()
  }

  const handleDeleteQuiz = async (id) => {
    await api.deleteQuizAttempt(id)
    setHistory((prev) => prev.filter((h) => h.id !== id))
    loadAll()
  }

  const handleDeleteStory = async (id) => {
    await api.deleteStory(id)
    setStories((prev) => prev.filter((s) => s.id !== id))
    loadAll()
  }

  return (
    <div className="space-y-6 animate-pop">
      {/* Warm KPI Summary Row */}
      {stats && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: 'Saved Lessons', value: stats.total_lessons, emoji: '📚', bg: 'from-orange-100 to-amber-50 border-orange-200' },
            { label: 'Flashcards', value: `${stats.mastered_flashcards}/${stats.total_flashcards}`, emoji: '🃏', bg: 'from-purple-100 to-fuchsia-50 border-purple-200' },
            { label: 'Quizzes Played', value: stats.total_quizzes, emoji: '🎮', bg: 'from-sky-100 to-cyan-50 border-sky-200' },
            { label: 'Stars Earned', value: stats.total_stars, emoji: '⭐', bg: 'from-emerald-100 to-teal-50 border-emerald-200' },
          ].map((k) => (
            <div
              key={k.label}
              className={`rounded-3xl border-2 bg-gradient-to-br ${k.bg} p-4 shadow-sm flex items-center gap-3`}
            >
              <span className="text-3xl">{k.emoji}</span>
              <div>
                <div className="text-2xl font-display font-bold text-slate-800">{k.value}</div>
                <div className="text-xs font-extrabold text-slate-600">{k.label}</div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Filter & Sub-Tabs Bar */}
      <div className="bg-white rounded-3xl border-2 border-amber-100 p-4 shadow-sm flex flex-col lg:flex-row lg:items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {[
            { id: 'lessons', label: `Lessons (${lessons.length})`, icon: BookOpen },
            { id: 'flashcards', label: `Flashcards (${flashcards.length})`, icon: Layers },
            { id: 'stories', label: `Stories (${stories.length})`, icon: GraduationCap },
            { id: 'quizzes', label: `Quiz Scores (${history.length})`, icon: Trophy },
          ].map((t) => {
            const Icon = t.icon
            const active = subTab === t.id
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setSubTab(t.id)}
                className={`btn-bouncy px-4 py-2 rounded-2xl text-sm font-extrabold flex items-center gap-1.5 cursor-pointer ${
                  active
                    ? 'bg-emerald-500 text-white shadow-md shadow-emerald-200'
                    : 'bg-slate-50 text-slate-600 hover:bg-emerald-50'
                }`}
              >
                <Icon className="w-4 h-4" />
                {t.label}
              </button>
            )
          })}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search lessons..."
              className="pl-9 pr-3 py-2 rounded-2xl border-2 border-slate-100 bg-slate-50 text-sm font-bold focus:outline-none focus:border-emerald-400 w-44"
            />
          </div>
          <select
            value={filterLang}
            onChange={(e) => setFilterLang(e.target.value)}
            className="px-3 py-2 rounded-2xl border-2 border-slate-100 bg-slate-50 text-sm font-bold text-slate-700"
          >
            <option value="">All Languages</option>
            {languages.map((l) => (
              <option key={l.code} value={l.code}>
                {l.emoji} {l.name}
              </option>
            ))}
          </select>
          <select
            value={filterGrade}
            onChange={(e) => setFilterGrade(e.target.value)}
            className="px-3 py-2 rounded-2xl border-2 border-slate-100 bg-slate-50 text-sm font-bold text-slate-700"
          >
            <option value="">All Classes</option>
            {grades.map((g) => (
              <option key={g.id} value={g.id}>
                {g.emoji} {g.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Sub-Tab Views */}
      {loading ? (
        <div className="text-center py-12 font-display text-lg text-slate-500">
          Loading classroom treasure chest... ✨
        </div>
      ) : subTab === 'lessons' ? (
        lessons.length === 0 ? (
          <div className="bg-white/70 border-2 border-dashed border-amber-200 rounded-3xl p-10 text-center text-slate-500 font-bold">
            No matching lessons yet — translate something new in Tab 1!
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {lessons.map((lesson) => {
              const lang = langByCode[lesson.target_language]
              return (
                <div
                  key={lesson.id}
                  className="bg-white rounded-3xl border-2 border-amber-100 shadow-sm hover:shadow-md transition p-5 flex flex-col gap-3"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex flex-wrap items-center gap-1.5 mb-1">
                        <span className="text-[11px] font-extrabold bg-orange-100 text-orange-800 px-2.5 py-0.5 rounded-full">
                          {lang?.emoji} {lang?.name || lesson.target_language}
                        </span>
                        <span className="text-[11px] font-extrabold bg-sky-100 text-sky-800 px-2.5 py-0.5 rounded-full">
                          {lesson.grade_level}
                        </span>
                        <span className="text-[11px] font-bold text-slate-400">
                          {lesson.provider}
                        </span>
                      </div>
                      <h3 className="font-display text-lg font-bold text-slate-800">
                        {lesson.title}
                      </h3>
                    </div>
                    <div className="flex items-center gap-1">
                      <button
                        type="button"
                        onClick={() => handleToggleFav(lesson)}
                        className={`p-2 rounded-xl cursor-pointer ${
                          lesson.is_favorite ? 'text-rose-500 bg-rose-50' : 'text-slate-300 hover:text-rose-400'
                        }`}
                        title="Favorite"
                      >
                        <Heart className={`w-4 h-4 ${lesson.is_favorite ? 'fill-rose-500' : ''}`} />
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          speakText(lesson.translated_text, lesson.target_language, lesson.transliteration)
                        }
                        className="p-2 rounded-xl text-emerald-600 bg-emerald-50 hover:bg-emerald-100 cursor-pointer"
                        title="Listen"
                      >
                        <Volume2 className="w-4 h-4" />
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDeleteLesson(lesson.id)}
                        className="p-2 rounded-xl text-slate-400 hover:text-rose-600 hover:bg-rose-50 cursor-pointer"
                        title="Delete lesson"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>

                  <p className="text-xs font-semibold text-slate-500 bg-slate-50 rounded-2xl p-3">
                    {lesson.source_text}
                  </p>
                  <p className="indic-text text-base font-bold text-slate-800 bg-emerald-50/70 rounded-2xl p-3 border border-emerald-100">
                    {lesson.translated_text}
                  </p>
                </div>
              )
            })}
          </div>
        )
      ) : subTab === 'flashcards' ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {flashcards.map((card) => (
            <FlashcardTile key={card.id} card={card} onToggleMastered={handleToggleMaster} />
          ))}
        </div>
      ) : subTab === 'stories' ? (
        <div className="space-y-4">
          {stories.map((sp) => (
            <div key={sp.id} className="bg-white rounded-3xl border-2 border-purple-100 p-5 shadow-sm space-y-2">
              <div className="flex items-center justify-between gap-2">
                <div>
                  <span className="text-[11px] font-extrabold bg-purple-100 text-purple-800 px-2.5 py-0.5 rounded-full mr-2">
                    {sp.grade_level} • {langByCode[sp.target_language]?.name || sp.target_language}
                  </span>
                  <h3 className="font-display text-lg font-bold text-slate-800 inline indic-text">
                    {sp.title}
                  </h3>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    type="button"
                    onClick={() => speakText(sp.story_text, sp.target_language, sp.story_english)}
                    className="btn-bouncy px-3 py-1.5 rounded-xl bg-amber-400 text-white text-xs font-extrabold flex items-center gap-1 cursor-pointer"
                  >
                    <Volume2 className="w-3.5 h-3.5" /> Read
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDeleteStory(sp.id)}
                    className="p-2 rounded-xl text-slate-400 hover:text-rose-600 hover:bg-rose-50 cursor-pointer"
                    title="Delete story"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
              <p className="indic-text text-sm font-bold text-slate-700 whitespace-pre-line bg-purple-50/50 rounded-2xl p-3">
                {sp.story_text}
              </p>
              {sp.moral && (
                <p className="text-xs font-extrabold text-emerald-700">✨ Moral: {sp.moral}</p>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-3xl border-2 border-sky-100 shadow-sm overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-sky-50 text-xs font-extrabold uppercase text-sky-800">
                <th className="p-4">Student</th>
                <th className="p-4">Topic</th>
                <th className="p-4">Class & Language</th>
                <th className="p-4">Score</th>
                <th className="p-4">Stars</th>
                <th className="p-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-sm font-bold">
              {history.map((h) => (
                <tr key={h.id} className="hover:bg-amber-50/40">
                  <td className="p-4 text-slate-800">🧒 {h.student_name}</td>
                  <td className="p-4 text-slate-600">{h.topic}</td>
                  <td className="p-4">
                    <span className="bg-sky-100 text-sky-800 text-xs px-2.5 py-0.5 rounded-full mr-1">
                      {h.grade_level}
                    </span>
                    <span className="bg-orange-100 text-orange-800 text-xs px-2.5 py-0.5 rounded-full">
                      {langByCode[h.target_language]?.name || h.target_language}
                    </span>
                  </td>
                  <td className="p-4 text-emerald-700">
                    {h.correct_answers}/{h.total_questions} ({h.score_percent}%)
                  </td>
                  <td className="p-4 text-amber-500 flex items-center gap-1">
                    <Star className="w-4 h-4 fill-amber-400" /> {h.stars_earned}
                  </td>
                  <td className="p-4 text-right">
                    <button
                      type="button"
                      onClick={() => handleDeleteQuiz(h.id)}
                      className="p-2 rounded-xl text-slate-400 hover:text-rose-500 hover:bg-rose-50 cursor-pointer"
                      title="Delete attempt"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
