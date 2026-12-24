import { api } from './api'

let currentAudio = null
let audioCtx = null

export function stopSpeaking() {
  if (currentAudio) {
    currentAudio.pause()
    currentAudio.currentTime = 0
    currentAudio = null
  }
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel()
  }
}

export async function speakText(text, language = 'hi', fallbackHint = '', rate = 0.88) {
  stopSpeaking()
  const cleanText = (text || '').trim()
  if (!cleanText) return { provider: 'none' }

  try {
    const res = await api.tts({ text: cleanText.slice(0, 1200), language })
    if (res.mode === 'audio' && res.audio_base64) {
      const mime = res.mime_type || 'audio/wav'
      const audio = new Audio(`data:${mime};base64,${res.audio_base64}`)
      audio.playbackRate = Math.max(0.65, Math.min(1.25, rate))
      currentAudio = audio
      await audio.play()
      return { provider: res.provider, note: res.note }
    }
    return playWithBrowser(fallbackHint || cleanText, res.speech_lang || 'hi-IN', res.note, rate)
  } catch {
    return playWithBrowser(fallbackHint || cleanText, 'hi-IN', 'Played with browser voice.', rate)
  }
}

function playWithBrowser(text, lang, note, rate = 0.88) {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
    return { provider: 'unavailable', note: 'Audio playback not supported in this browser.' }
  }
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = lang
  utterance.rate = rate
  utterance.pitch = 1.06
  window.speechSynthesis.speak(utterance)
  return { provider: 'browser-speech-synthesis', note: note || `Spoken in ${lang}` }
}

/** Playful Web Audio API chimes (zero external MP3 dependencies!) */
export function playChime(type = 'success', enabled = true) {
  if (!enabled || typeof window === 'undefined') return
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext
    if (!AudioCtx) return
    if (!audioCtx) audioCtx = new AudioCtx()
    if (audioCtx.state === 'suspended') audioCtx.resume()

    const now = audioCtx.currentTime
    const notes =
      type === 'celebrate'
        ? [523.25, 659.25, 783.99, 1046.5]
        : type === 'success'
        ? [523.25, 659.25, 783.99]
        : type === 'flip'
        ? [440, 587.33]
        : [293.66, 261.63]

    notes.forEach((freq, i) => {
      const osc = audioCtx.createOscillator()
      const gain = audioCtx.createGain()
      osc.type = type === 'wrong' ? 'triangle' : 'sine'
      osc.frequency.setValueAtTime(freq, now + i * 0.085)
      gain.gain.setValueAtTime(0.0001, now + i * 0.085)
      gain.gain.exponentialRampToValueAtTime(0.11, now + i * 0.085 + 0.02)
      gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.085 + 0.28)
      osc.connect(gain)
      gain.connect(audioCtx.destination)
      osc.start(now + i * 0.085)
      osc.stop(now + i * 0.085 + 0.3)
    })
  } catch {
    // AudioContext blocked or unavailable
  }
}
