import React, { useEffect, useState } from 'react'
import {
  Sparkles,
  Languages,
  BookHeart,
  Gamepad2,
  LibraryBig,
  Star,
  Volume2,
  VolumeX,
  Presentation,
  UserCircle2,
} from 'lucide-react'
import { api, getAuthToken } from './services/api'
import AuthModal from './components/AuthModal'
import HeroBanner from './components/HeroBanner'
import GeminiGuideModal from './components/GeminiGuideModal'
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
  const [stats, setStats] = useState({ total_stars: 0, total_lessons: 0, languages_used: 7 })
  const [refreshTick, setRefreshTick] = useState(0)
  const [backendError, setBackendError] = useState('')
  const [projectorMode, setProjectorMode] = useState(false)
  const [soundEnabled, setSoundEnabled] = useState(true)
  const [showGuide, setShowGuide] = useState(false)
  const [showAuth, setShowAuth] = useState(false)
  const [user, setUser] = useState(null)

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
    if (getAuthToken()) {
      api
        .me()
        .then((u) => setUser(u))
        .catch(() => setUser(null))
    }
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
    <div className={`min-h-screen pb-14 transition-all ${projectorMode ? 'projector-mode' : ''}`}>
      {/* Header */}
      <header className="sticky top-0 z-30 backdrop-blur-md bg-[#fffaf0]/88 border-b-2 border-amber-100/90">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-orange-400 via-amber-400 to-yellow-300 shadow-lg shadow-orange-200 flex items-center justify-center text-2xl">
              🦚
            </div>
            <div>
              <h1 className="text-xl sm:text-2xl font-display font-bold leading-tight text-slate-800">
                BhashaMitra <span className="text-orange-500">AI</span>
              </h1>
              <p className="text-[11px] font-bold text-slate-500">
                Mother-Tongue Classroom Studio • Nursery to Class 5
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Classroom Projector Mode Toggle */}
            <button
              type="button"
              onClick={() => setProjectorMode((p) => !p)}
              className={`btn-bouncy px-3 py-1.5 rounded-full text-xs font-extrabold border-2 inline-flex items-center gap-1.5 cursor-pointer ${
                projectorMode
                  ? 'bg-sky-500 border-sky-500 text-white shadow-md'
                  : 'bg-white border-sky-200 text-sky-700 hover:bg-sky-50'
              }`}
              title="Toggle larger fonts for classroom smartboards & projectors"
            >
              <Presentation className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Projector</span>
            </button>

            {/* Quiz Sound Chimes Toggle */}
            <button
              type="button"
              onClick={() => setSoundEnabled((s) => !s)}
              className={`btn-bouncy p-2 rounded-full border-2 cursor-pointer ${
                soundEnabled
                  ? 'bg-white border-amber-200 text-amber-600 hover:bg-amber-50'
                  : 'bg-slate-100 border-slate-200 text-slate-400'
              }`}
              title={soundEnabled ? 'Mute celebration chimes' : 'Enable celebration chimes'}
            >
              {soundEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
            </button>

            {/* AI Provider Status Pill (opens guide modal) */}
            <button
              type="button"
              onClick={() => setShowGuide(true)}
              className={`btn-bouncy hidden md:flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-extrabold border-2 cursor-pointer ${
                geminiReady
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                  : 'bg-amber-50 border-amber-200 text-amber-800 hover:bg-amber-100'
              }`}
            >
              <Sparkles className="w-3.5 h-3.5" />
              {geminiReady ? 'Gemini API Live' : 'Smart Local Mode'}
            </button>

            <div className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-gradient-to-r from-amber-400 to-orange-400 text-white text-sm font-display font-bold shadow-md shadow-amber-200">
              <Star className="w-4 h-4 fill-white" />
              <span>{stats.total_stars ?? 0} Stars</span>
            </div>

            <button
              type="button"
              onClick={() => setShowAuth(true)}
              className="btn-bouncy px-3 py-1.5 rounded-full bg-white border-2 border-slate-200 hover:border-sky-400 text-slate-700 text-xs font-extrabold inline-flex items-center gap-1.5 cursor-pointer"
              title="Optional Teacher / Student sign-in"
            >
              <UserCircle2 className="w-4 h-4 text-sky-500" />
              <span className="hidden sm:inline">{user ? user.name.split(' ')[0] : 'Sign In'}</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 pt-5 space-y-6">
        {backendError && (
          <div className="bg-rose-50 border-2 border-rose-200 text-rose-700 rounded-3xl p-4 text-sm font-bold">
            ⚠️ {backendError}
          </div>
        )}

        {/* Flagship Hero Banner (shown on Translate tab for instant classroom delight) */}
        {activeTab === 'translate' && (
          <HeroBanner
            stats={stats}
            geminiReady={geminiReady}
            onStartTranslate={() => {
              const el = document.getElementById('workspace-anchor')
              if (el) el.scrollIntoView({ behavior: 'smooth' })
            }}
            onOpenGuide={() => setShowGuide(true)}
          />
        )}

        {/* 4 Big Visual Navigation Cards */}
        <nav
          id="workspace-anchor"
          className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4"
          aria-label="Main navigation"
        >
          {TABS.map((tab) => {
            const active = activeTab === tab.id
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`btn-bouncy btn-3d rounded-3xl border-[3px] p-3 sm:p-4 text-left flex items-center gap-2.5 sm:gap-3 cursor-pointer transition ${
                  active
                    ? `bg-gradient-to-br ${tab.activeClass}`
                    : 'glass-card border-amber-100 text-slate-700 hover:border-orange-200 hover:bg-white'
                }`}
              >
                <div
                  className={`w-10 h-10 sm:w-12 sm:h-12 shrink-0 rounded-2xl flex items-center justify-center text-xl sm:text-2xl ${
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
                    className={`text-[11px] font-bold leading-tight mt-0.5 ${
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
            soundEnabled={soundEnabled}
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

      <GeminiGuideModal
        open={showGuide}
        onClose={() => setShowGuide(false)}
        providers={meta.providers}
      />
      <AuthModal
        open={showAuth}
        onClose={() => setShowAuth(false)}
        user={user}
        onAuthChange={setUser}
      />
    </div>
  )
}
