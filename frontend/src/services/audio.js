import { api } from './api'

let currentAudio = null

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

export async function speakText(text, language = 'hi', fallbackHint = '') {
  stopSpeaking()
  const cleanText = (text || '').trim()
  if (!cleanText) return { provider: 'none' }

  try {
    const res = await api.tts({ text: cleanText.slice(0, 1200), language })
    if (res.mode === 'audio' && res.audio_base64) {
      const mime = res.mime_type || 'audio/wav'
      const audio = new Audio(`data:${mime};base64,${res.audio_base64}`)
      currentAudio = audio
      await audio.play()
      return { provider: res.provider, note: res.note }
    }
    // Graceful browser SpeechSynthesis fallback
    return playWithBrowser(fallbackHint || cleanText, res.speech_lang || 'hi-IN', res.note)
  } catch {
    return playWithBrowser(fallbackHint || cleanText, 'hi-IN', 'Played with browser voice.')
  }
}

function playWithBrowser(text, lang, note) {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
    return { provider: 'unavailable', note: 'Audio playback not supported in this browser.' }
  }
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = lang
  utterance.rate = 0.88
  utterance.pitch = 1.08
  window.speechSynthesis.speak(utterance)
  return { provider: 'browser-speech-synthesis', note: note || `Spoken in ${lang}` }
}
