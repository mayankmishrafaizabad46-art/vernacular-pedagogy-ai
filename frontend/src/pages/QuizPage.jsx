import React, { useEffect, useState } from 'react'
import confetti from 'canvas-confetti'
import { Sparkles, Volume2, Trophy, RotateCcw, CheckCircle2, XCircle, Play } from 'lucide-react'
import { api } from '../services/api'
import { playChime, speakText } from '../services/audio'

export default function QuizPage({
  languages,
  sampleTopics,
  targetLang,
  gradeLevel,
  initialTopic,
  onQuizSaved,
  soundEnabled = true,
}) {
  const [topic, setTopic] = useState(
    initialTopic || 'Water Cycle & Rain: sun warms water to form clouds and rain'
  )
  const [studentName, setStudentName] = useState('Little Explorer')
  const [questionCount, setQuestionCount] = useState(4)
  const [quiz, setQuiz] = useState(null)
  const [currentIdx, setCurrentIdx] = useState(0)
  const [selected, setSelected] = useState(null)
  const [answers, setAnswers] = useState([])
  const [streak, setStreak] = useState(0)
  const [finished, setFinished] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (initialTopic) setTopic(initialTopic)
  }, [initialTopic])

  const currentLang = languages.find((l) => l.code === targetLang) || {
    name: 'Hindi',
    native_name: 'हिन्दी',
    emoji: '🇮🇳',
  }

  const fireCelebration = (big = false) => {
    confetti({
      particleCount: big ? 130 : 45,
      spread: big ? 90 : 60,
      origin: { y: 0.62 },
      colors: ['#FF8C42', '#FACC15', '#22C55E', '#38BDF8', '#A855F7', '#FB7185'],
    })
  }

  const handleStart = async (overrideTopic) => {
    const q = (overrideTopic ?? topic).trim()
    if (!q) return
    setLoading(true)
    setError('')
    setFinished(null)
    setCurrentIdx(0)
    setSelected(null)
    setAnswers([])
    setStreak(0)
    try {
      const data = await api.generateQuiz({
        topic: q,
        grade_level: gradeLevel,
        target_language: targetLang,
        question_count: questionCount,
      })
      setQuiz(data)
    } catch (err) {
      setError(err.message || 'Could not create quiz.')
    } finally {
      setLoading(false)
    }
  }

  const handleChoose = (optIndex) => {
    if (selected !== null || !quiz) return
    const q = quiz.questions[currentIdx]
    const isCorrect = optIndex === q.correct_index
    setSelected(optIndex)
    if (isCorrect) {
      setStreak((s) => s + 1)
      playChime('success', soundEnabled)
      fireCelebration(false)
    } else {
      setStreak(0)
      playChime('wrong', soundEnabled)
    }
    setAnswers((prev) => [
      ...prev,
      {
        question_id: q.id,
        question: q.question,
        selected_index: optIndex,
        correct_index: q.correct_index,
        is_correct: isCorrect,
        explanation: q.explanation,
      },
    ])
  }

  const handleNext = async () => {
    if (!quiz) return
    if (currentIdx + 1 < quiz.questions.length) {
      setCurrentIdx((i) => i + 1)
      setSelected(null)
    } else {
      try {
        const saved = await api.submitQuiz({
          student_name: studentName.trim() || 'Little Explorer',
          topic: quiz.topic,
          grade_level: gradeLevel,
          target_language: targetLang,
          provider: quiz.provider,
          answers,
        })
        setFinished(saved)
        playChime('celebrate', soundEnabled)
        fireCelebration(true)
        if (onQuizSaved) onQuizSaved()
      } catch (err) {
        setError(err.message || 'Could not save quiz score.')
      }
    }
  }

  const activeQ = quiz?.questions?.[currentIdx]
  const correctSoFar = answers.filter((a) => a.is_correct).length

  return (
    <div className="space-y-6 animate-pop">
      {/* Setup Card */}
      <div className="bg-white rounded-[2rem] border-[3px] border-sky-200 shadow-[0_12px_36px_rgba(56,189,248,0.12)] p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-sky-400 to-blue-500 text-white flex items-center justify-center text-2xl shadow-md">
              🎮
            </div>
            <div>
              <h2 className="text-xl font-display font-bold text-slate-800">
                Playful Micro-Quiz
              </h2>
              <p className="text-xs font-bold text-sky-600">
                Win golden stars & confetti in {currentLang.name} ({gradeLevel})!
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <input
              type="text"
              value={studentName}
              onChange={(e) => setStudentName(e.target.value)}
              placeholder="Student name"
              className="rounded-2xl border-2 border-sky-100 bg-sky-50/50 px-3 py-1.5 text-sm font-bold text-slate-700 w-40 focus:outline-none focus:border-sky-400"
            />
            <div className="flex items-center gap-1.5 bg-sky-50 px-3 py-1.5 rounded-2xl border border-sky-100 text-xs font-extrabold text-sky-800">
              <span>Qs:</span>
              {[3, 4, 5].map((n) => (
                <button
                  key={n}
                  type="button"
                  onClick={() => setQuestionCount(n)}
                  className={`w-7 h-7 rounded-xl cursor-pointer ${
                    questionCount === n ? 'bg-sky-500 text-white shadow-sm' : 'hover:bg-sky-200'
                  }`}
                >
                  {n}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Quiz topic (e.g., Water Cycle, Colors & Fruits, Clean Hands)..."
            className="flex-1 rounded-2xl border-2 border-sky-100 focus:border-sky-400 focus:outline-none bg-sky-50/35 px-4 py-3 text-base font-bold text-slate-800"
          />
          <button
            type="button"
            onClick={() => handleStart()}
            disabled={loading || !topic.trim()}
            className="btn-bouncy px-7 py-3 rounded-2xl bg-gradient-to-r from-sky-400 to-indigo-500 text-white font-display font-bold text-base shadow-lg shadow-sky-200 flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
          >
            {loading ? (
              <>
                <Sparkles className="w-5 h-5 animate-spin" /> Loading Quiz...
              </>
            ) : (
              <>
                <Play className="w-5 h-5 fill-white" /> Start Quiz!
              </>
            )}
          </button>
        </div>

        <div className="flex flex-wrap gap-2">
          {sampleTopics.slice(0, 6).map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => {
                setTopic(t.prompt)
                handleStart(t.prompt)
              }}
              className="btn-bouncy px-3 py-1.5 rounded-full bg-sky-50 border border-sky-200 hover:border-sky-400 text-xs font-bold text-sky-800 flex items-center gap-1 cursor-pointer"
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

      {/* Finished Celebration Card */}
      {finished ? (
        <div className="bg-gradient-to-br from-amber-100 via-yellow-50 to-emerald-100 rounded-[2.5rem] border-[4px] border-amber-300 shadow-2xl p-10 text-center space-y-5 animate-pop">
          <div className="inline-flex w-24 h-24 rounded-full bg-white shadow-lg items-center justify-center text-5xl animate-float">
            <Trophy className="w-12 h-12 text-amber-500" />
          </div>
          <div>
            <h3 className="text-3xl font-display font-bold text-slate-800">
              Yay, {finished.student_name}! You Did Amazing! 🎉
            </h3>
            <p className="text-base font-bold text-slate-600 mt-1">
              You got <strong>{finished.correct_answers}</strong> out of{' '}
              <strong>{finished.total_questions}</strong> right ({finished.score_percent}%)
            </p>
          </div>
          <div className="flex items-center justify-center gap-2 text-4xl">
            {Array.from({ length: finished.stars_earned }).map((_, i) => (
              <span key={i} className="animate-bounce" style={{ animationDelay: `${i * 80}ms` }}>
                ⭐
              </span>
            ))}
          </div>
          <p className="text-xs font-extrabold text-emerald-700 bg-white/80 inline-block px-4 py-1.5 rounded-full">
            ✅ Score & {finished.stars_earned} Stars saved to your Classroom Database!
          </p>
          <div>
            <button
              type="button"
              onClick={() => handleStart()}
              className="btn-bouncy px-8 py-3.5 rounded-2xl bg-gradient-to-r from-orange-400 to-amber-500 text-white font-display font-bold text-lg shadow-lg inline-flex items-center gap-2 cursor-pointer"
            >
              <RotateCcw className="w-5 h-5" /> Play Another Round!
            </button>
          </div>
        </div>
      ) : activeQ ? (
        <div className="bg-white rounded-[2rem] border-[3px] border-amber-200 shadow-xl p-6 sm:p-8 space-y-6">
          {/* Progress Bar */}
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs font-extrabold uppercase tracking-wider bg-amber-100 text-amber-800 px-3 py-1 rounded-full">
              Question {currentIdx + 1} of {quiz.questions.length}
            </span>
            <div className="flex-1 max-w-xs h-3 bg-amber-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-amber-400 to-emerald-400 transition-all duration-300"
                style={{
                  width: `${((currentIdx + (selected !== null ? 1 : 0)) / quiz.questions.length) * 100}%`,
                }}
              />
            </div>
            <span className="text-sm font-extrabold text-amber-600 flex items-center gap-2">
              {streak >= 2 && (
                <span className="px-2.5 py-0.5 rounded-full bg-orange-100 text-orange-600 text-xs font-extrabold animate-bounce">
                  🔥 {streak} Streak!
                </span>
              )}
              <span>⭐ {correctSoFar} Correct</span>
            </span>
          </div>

          {/* Question */}
          <div className="flex items-start justify-between gap-4 bg-gradient-to-r from-amber-50 to-orange-50 rounded-3xl p-5 border-2 border-amber-100">
            <div className="flex items-start gap-3">
              <span className="text-4xl">{activeQ.emoji}</span>
              <div>
                <h3 className="indic-text text-xl sm:text-2xl font-extrabold text-slate-800 leading-snug">
                  {activeQ.question}
                </h3>
                {activeQ.question_english && (
                  <p className="text-xs font-bold text-slate-500 mt-1">
                    Teacher Hint: {activeQ.question_english}
                  </p>
                )}
              </div>
            </div>
            <button
              type="button"
              onClick={() => speakText(activeQ.question, targetLang, activeQ.question_english)}
              className="btn-bouncy shrink-0 p-3 rounded-2xl bg-white border-2 border-amber-200 text-orange-500 shadow-sm cursor-pointer"
              title="Hear question"
            >
              <Volume2 className="w-5 h-5" />
            </button>
          </div>

          {/* Options Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {activeQ.options.map((opt, idx) => {
              const isChosen = selected === idx
              const isRight = idx === activeQ.correct_index
              let styleClass =
                'bg-slate-50 border-slate-200 hover:border-sky-400 hover:bg-sky-50 text-slate-800'
              if (selected !== null) {
                if (isRight) {
                  styleClass = 'bg-emerald-100 border-emerald-500 text-emerald-900 shadow-md'
                } else if (isChosen && !isRight) {
                  styleClass = 'bg-rose-100 border-rose-400 text-rose-900'
                } else {
                  styleClass = 'bg-slate-50 border-slate-100 text-slate-400 opacity-70'
                }
              }

              return (
                <button
                  key={idx}
                  type="button"
                  onClick={() => handleChoose(idx)}
                  disabled={selected !== null}
                  className={`btn-bouncy btn-3d rounded-3xl border-[3px] p-5 text-left flex items-center justify-between gap-3 cursor-pointer transition ${styleClass}`}
                >
                  <div className="flex items-center gap-3">
                    <span className="w-9 h-9 shrink-0 rounded-2xl bg-white border border-slate-200 flex items-center justify-center font-display font-bold text-slate-600">
                      {String.fromCharCode(65 + idx)}
                    </span>
                    <span className="indic-text text-lg font-extrabold">{opt}</span>
                  </div>
                  {selected !== null && isRight && (
                    <CheckCircle2 className="w-7 h-7 text-emerald-600 shrink-0" />
                  )}
                  {selected !== null && isChosen && !isRight && (
                    <XCircle className="w-7 h-7 text-rose-500 shrink-0" />
                  )}
                </button>
              )
            })}
          </div>

          {/* Instant Feedback */}
          {selected !== null && (
            <div
              className={`rounded-2xl p-4 border-2 flex flex-wrap items-center justify-between gap-3 animate-pop ${
                selected === activeQ.correct_index
                  ? 'bg-emerald-50 border-emerald-300 text-emerald-900'
                  : 'bg-amber-50 border-amber-300 text-amber-900'
              }`}
            >
              <div>
                <div className="font-display font-bold text-base">
                  {selected === activeQ.correct_index
                    ? '🌟 Superstar! That is right!'
                    : '💛 Good try! Here is a fun clue:'}
                </div>
                <p className="text-sm font-bold mt-0.5">{activeQ.explanation}</p>
              </div>
              <button
                type="button"
                onClick={handleNext}
                className="btn-bouncy px-6 py-2.5 rounded-2xl bg-gradient-to-r from-emerald-500 to-teal-500 text-white font-display font-bold text-base shadow-md cursor-pointer"
              >
                {currentIdx + 1 < quiz.questions.length ? 'Next Question ➜' : 'See My Stars! 🏆'}
              </button>
            </div>
          )}
        </div>
      ) : (
        <div className="rounded-[2rem] border-2 border-dashed border-sky-200 bg-white/60 p-10 text-center space-y-2">
          <div className="text-6xl animate-float">🎈</div>
          <h3 className="font-display text-xl font-bold text-slate-700">
            Ready to play and collect stars?
          </h3>
          <p className="text-sm font-semibold text-slate-500">
            Pick a topic above and press <strong>Start Quiz!</strong>
          </p>
        </div>
      )}
    </div>
  )
}
