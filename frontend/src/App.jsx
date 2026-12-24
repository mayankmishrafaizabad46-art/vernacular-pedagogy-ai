import React, { useEffect, useState } from 'react'
import { Sparkles, Languages, BookHeart, Gamepad2, LibraryBig, Star } from 'lucide-react'
import { api } from './services/api'
import SelectorBar from './components/SelectorBar'
import TranslatePage from './pages/TranslatePage'
import StoryFlashcardsPage from './pages/StoryFlashcardsPage'
import QuizPage from './pages/QuizPage'
import SavedLessonsPage from './pages/SavedLessonsPage'

const TABS = [
  {
    id: 'translate',
    title: 'Translate & Listen',
    subtitle: 'Side-by-side + voice',
    emoji: '🌐',
    icon: Languages,
    activeClass: 'from-orange-400 to-amber-400 text-white border-orange-400 shadow-orange-200',
  },
  {
    id: 'story',
    title: 'Story & Flashcards',
    subtitle: 'Tales & 3D flip cards',
    emoji: '📖',
    icon: BookHeart,
    activeClass: 'from-purple-500 to-fuchsia-500 text-white border-purple-500 shadow-purple-200',
  },
  {
    id: 'quiz',
    title: 'Play Quiz',
    subtitle: 'Confetti & star rewards',
    emoji: '🎮',
    icon: Gamepad2,
    activeClass: 'from-sky-400 to-blue-500 text-white border-sky-400 shadow-sky-200',
  },
  {
    id: 'saved',
    title: 'Saved Lessons',
    subtitle: 'History & scoreboard',
    emoji: '📚',
    icon: LibraryBig,
    activeClass: 'from-emerald-400 to-teal-500 text-white border-emerald-400 shadow-emerald-200',
  },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('translate')
  const [meta, setMeta] = useState({
    languages: [],
    grades: [],
    sample_topics: [],
    providers: null,
  })
  const [targetLang, setTargetLang] = useState('hi')
  const [gradeLevel, setGradeLevel] = useState('Class 2')
  const [sharedTopic, setSharedTopic] = useState('')
  const [stats, setStats] = useState({ total_stars: 0, total_lessons: 0 })
  const [refreshTick, setRefreshTick] = useState(0)
  const [backendError, setBackendError] = useState('')

  const fetchStats = () => {
    api
      .stats()
      .then((s) => setStats(s))
      .catch(() => {})
  }

  useEffect(() => {
    Promise.all([api.meta(), api.stats()])
      .then(([m, s]) => {
        setMeta(m)
        setStats(s)
        setBackendError('')
      })
      .catch((err) => {
        setBackendError(
          `Backend not reachable yet (${err.message}). Make sure FastAPI is running on http://127.0.0.1:8000.`
        )
      })
  }, [])

  const bumpRefresh = () => {
    setRefreshTick((t) => t + 1)
    fetchStats()
  }

  const jumpToTab = (tabId, topicText) => {
    if (topicText) setSharedTopic(topicText)
    setActiveTab(tabId)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const geminiReady = meta.providers?.gemini_configured

  return (
    <div className="min-h-screen pb-14">
      {/* Header */}
      <header className="sticky top-0 z-30 backdrop-blur-md bg-[#fffbf2]/85 border-b-2 border-amber-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-orange-400 via-amber-400 to-yellow-300 shadow-lg shadow-orange-200 flex items-center justify-center text-2xl">
              🦚
            </div>
            <div>
              <h1 className="text-xl sm:text-2xl font-display font-bold leading-tight text-slate-800">
                BhashaMitra <span className="text-orange-500">AI</span>
              </h1>
              <p className="text-[11px] sm:text-xs font-bold text-slate-500">
                Mother-Tongue Classroom Studio • Nursery to Class 5
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <div
              className={`hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-extrabold border-2 ${
                geminiReady
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                  : 'bg-amber-50 border-amber-200 text-amber-800'
              }`}
              title={
                geminiReady
                  ? `Active: ${meta.providers?.active_text_provider} + ${meta.providers?.active_tts_provider}`
                  : 'Offline smart mode active. Add GEMINI_API_KEY in .env for Gemini Helium + 3.8 Flash TTS!'
              }
            >
              <Sparkles className="w-3.5 h-3.5" />
              {geminiReady ? 'Gemini API Live' : 'Smart Local Mode'}
            </div>
            <div className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-gradient-to-r from-amber-400 to-orange-400 text-white text-sm font-display font-bold shadow-md shadow-amber-200">
              <Star className="w-4 h-4 fill-white" />
              <span>{stats.total_stars ?? 0} Stars</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 pt-6 space-y-6">
        {backendError && (
          <div className="bg-rose-50 border-2 border-rose-200 text-rose-700 rounded-3xl p-4 text-sm font-bold">
            ⚠️ {backendError}
          </div>
        )}

        {/* 4 Big Visual Navigation Cards */}
        <nav className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4" aria-label="Main navigation">
          {TABS.map((tab) => {
            const active = activeTab === tab.id
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`btn-bouncy rounded-3xl border-[3px] p-3 sm:p-3.5 text-left flex items-center gap-2.5 cursor-pointer transition shadow-md ${
                  active
                    ? `bg-gradient-to-br ${tab.activeClass} shadow-lg`
                    : 'bg-white border-amber-100 text-slate-700 hover:border-orange-200 hover:bg-orange-50/40 shadow-sm'
                }`}
              >
                <div
                  className={`w-10 h-10 sm:w-11 sm:h-11 shrink-0 rounded-2xl flex items-center justify-center text-xl sm:text-2xl ${
                    active ? 'bg-white/25' : 'bg-amber-50'
                  }`}
                >
                  {tab.emoji}
                </div>
                <div className="min-w-0">
                  <div className="font-display font-bold text-sm leading-tight">
                    {tab.title}
                  </div>
                  <div
                    className={`text-[11px] font-bold truncate ${
                      active ? 'text-white/90' : 'text-slate-400'
                    }`}
                  >
                    {tab.subtitle}
                  </div>
                </div>
              </button>
            )
          })}
        </nav>

        {/* Shared Mother Tongue & Class Selector */}
        {activeTab !== 'saved' && meta.languages.length > 0 && (
          <SelectorBar
            languages={meta.languages}
            grades={meta.grades}
            targetLang={targetLang}
            setTargetLang={setTargetLang}
            gradeLevel={gradeLevel}
            setGradeLevel={setGradeLevel}
          />
        )}

        {/* Active Page */}
        {activeTab === 'translate' && (
          <TranslatePage
            languages={meta.languages}
            grades={meta.grades}
            sampleTopics={meta.sample_topics}
            targetLang={targetLang}
            setTargetLang={setTargetLang}
            gradeLevel={gradeLevel}
            setGradeLevel={setGradeLevel}
            onLessonSaved={bumpRefresh}
            onJumpToTab={jumpToTab}
          />
        )}
        {activeTab === 'story' && (
          <StoryFlashcardsPage
            languages={meta.languages}
            sampleTopics={meta.sample_topics}
            targetLang={targetLang}
            gradeLevel={gradeLevel}
            initialTopic={sharedTopic}
            onUpdated={bumpRefresh}
          />
        )}
        {activeTab === 'quiz' && (
          <QuizPage
            languages={meta.languages}
            sampleTopics={meta.sample_topics}
            targetLang={targetLang}
            gradeLevel={gradeLevel}
            initialTopic={sharedTopic}
            onQuizSaved={bumpRefresh}
          />
        )}
        {activeTab === 'saved' && (
          <SavedLessonsPage
            languages={meta.languages}
            grades={meta.grades}
            refreshTick={refreshTick}
            onStatsChange={setStats}
          />
        )}
      </main>

      <footer className="max-w-7xl mx-auto px-4 sm:px-6 mt-12 text-center text-xs font-bold text-slate-400">
        Built with ❤️ for Mother Tongue-Based Primary Education (NEP 2020) • Modular Gemini API
        (Helium &amp; 3.8 Flash TTS) + Bhashini + IndicTrans2 + Offline Smart Fallback
      </footer>
    </div>
  )
}
