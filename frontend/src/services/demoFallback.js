/**
 * Client-side Interactive Demo Fallback for GitHub Pages.
 *
 * Strictly active ONLY when built with VITE_DEMO_MODE=true (GitHub Pages static hosting).
 * When running locally or with a live FastAPI backend, api.js talks straight to /api.
 */

const STORE_KEY = 'bhashamitra_demo_store_v1'

const LANGUAGES = [
  { code: 'hi', name: 'Hindi', native_name: 'हिन्दी', script: 'Devanagari', speech_lang: 'hi-IN', emoji: '🇮🇳' },
  { code: 'sat', name: 'Santhali', native_name: 'ᱥᱟᱱᱛᱟᱲᱤ', script: 'Ol Chiki', speech_lang: 'hi-IN', emoji: '🌿' },
  { code: 'unr', name: 'Mundari', native_name: 'मुंडारी', script: 'Devanagari', speech_lang: 'hi-IN', emoji: '🌳' },
  { code: 'bho', name: 'Bhojpuri', native_name: 'भोजपुरी', script: 'Devanagari', speech_lang: 'hi-IN', emoji: '🌻' },
  { code: 'bn', name: 'Bengali', native_name: 'বাংলা', script: 'Bengali', speech_lang: 'bn-IN', emoji: '🌺' },
  { code: 'mr', name: 'Marathi', native_name: 'मराठी', script: 'Devanagari', speech_lang: 'mr-IN', emoji: '🧡' },
  { code: 'ta', name: 'Tamil', native_name: 'தமிழ்', script: 'Tamil', speech_lang: 'ta-IN', emoji: '🐘' },
]

const GRADES = [
  { id: 'Nursery', label: 'Nursery', age: '3–4 yrs', emoji: '🐣' },
  { id: 'KG', label: 'KG', age: '4–5 yrs', emoji: '🦋' },
  { id: 'Class 1', label: 'Class 1', age: '6–7 yrs', emoji: '🌱' },
  { id: 'Class 2', label: 'Class 2', age: '7–8 yrs', emoji: '🌻' },
  { id: 'Class 3', label: 'Class 3', age: '8–9 yrs', emoji: '🚀' },
  { id: 'Class 4', label: 'Class 4', age: '9–10 yrs', emoji: '🔬' },
  { id: 'Class 5', label: 'Class 5', age: '10–11 yrs', emoji: '🌟' },
]

const SAMPLE_TOPICS = [
  { id: 'water-cycle', title: 'Water Cycle & Rain', prompt: 'The sun warms water in rivers and ponds. Water rises as vapor, forms clouds, and falls back as rain to help plants grow.', emoji: '🌧️', grade: 'Class 3' },
  { id: 'colors-fruits', title: 'Colors & Fruits', prompt: 'Mango is yellow and sweet. Apple is red and crunchy. Guava is green and full of vitamins.', emoji: '🥭', grade: 'Nursery' },
  { id: 'counting-numbers', title: 'Counting 1 to 5', prompt: 'One sun shines in the sky. Two birds sing on a tree. Three flowers bloom in the garden. Four fish swim in the pond. Five friends play together.', emoji: '🔢', grade: 'KG' },
  { id: 'parts-of-plant', title: 'Parts of a Plant', prompt: 'Roots drink water from the soil. The stem holds the plant straight. Leaves make food using sunlight. Flowers make seeds for new plants.', emoji: '🌿', grade: 'Class 2' },
  { id: 'healthy-habits', title: 'Clean Hands, Happy Kids', prompt: 'Wash your hands with soap before eating and after playing. Brush your teeth every morning and night to stay strong and healthy.', emoji: '🧼', grade: 'Class 1' },
  { id: 'solar-system', title: 'Sun, Earth & Moon', prompt: 'The Earth moves around the Sun once every year. The Moon shines at night by reflecting sunlight. Day and night happen because Earth spins.', emoji: '🌍', grade: 'Class 5' },
]

const VOCAB = {
  sun: { hi: ['सूरज', 'sooraj'], sat: ['ᱥᱤᱧ ᱪᱟᱸᱫᱚ', 'sinj chando'], unr: ['सिंगि', 'singi'], bho: ['सूरुज', 'sooruj'], bn: ['সূর্য', 'shurjo'], mr: ['सूर्य', 'surya'], ta: ['சூரியன்', 'sooriyan'], emoji: '☀️', meaning: 'Bright warm star in the sky' },
  water: { hi: ['पानी', 'paani'], sat: ['ᱫᱟᱜ', 'daag'], unr: ['दाः', 'daah'], bho: ['पानी', 'paani'], bn: ['জল', 'jol'], mr: ['पाणी', 'paani'], ta: ['தண்ணீர்', 'thanneer'], emoji: '💧', meaning: 'Cool clear drink that helps life grow' },
  rain: { hi: ['बारिश', 'baarish'], sat: ['ᱡᱟᱹᱯᱩᱫ', 'japud'], unr: ['गमा', 'gama'], bho: ['बरखा', 'barkha'], bn: ['বৃষ্টি', 'brishti'], mr: ['पाऊस', 'paaus'], ta: ['மழை', 'mazhai'], emoji: '🌧️', meaning: 'Drops falling from happy clouds' },
  cloud: { hi: ['बादल', 'baadal'], sat: ['ᱨᱤᱢᱤᱞ', 'rimil'], unr: ['रिमिल', 'rimil'], bho: ['बदरी', 'badari'], bn: ['মেঘ', 'megh'], mr: ['ढग', 'dhag'], ta: ['மேகம்', 'megam'], emoji: '☁️', meaning: 'Soft fluffy water puffs in the sky' },
  plant: { hi: ['पौधा', 'paudha'], sat: ['ᱫᱟᱨᱮ', 'daare'], unr: ['दरु', 'daru'], bho: ['पौधा', 'paudha'], bn: ['গাছ', 'gaachh'], mr: ['रोपटे', 'ropte'], ta: ['செடி', 'chedi'], emoji: '🌱', meaning: 'Little green living friend' },
  mango: { hi: ['आम', 'aam'], sat: ['ᱩᱞ', 'ul'], unr: ['उलि', 'uli'], bho: ['आम', 'aam'], bn: ['আম', 'aam'], mr: ['आंबा', 'aamba'], ta: ['மாம்பழம்', 'maambazham'], emoji: '🥭', meaning: 'Sweet yellow king of fruits' },
  apple: { hi: ['सेब', 'seb'], sat: ['ᱥᱮᱣ', 'sew'], unr: ['सेब', 'seb'], bho: ['सेव', 'sev'], bn: ['আপেল', 'aapel'], mr: ['सफरचंद', 'sapharchand'], ta: ['ஆப்பிள்', 'aappil'], emoji: '🍎', meaning: 'Red crunchy tasty fruit' },
  flower: { hi: ['फूल', 'phool'], sat: ['ᱵᱟᱦᱟ', 'baha'], unr: ['बा', 'baa'], bho: ['फूल', 'phool'], bn: ['ফুল', 'phul'], mr: ['फूल', 'phool'], ta: ['மலர்', 'malar'], emoji: '🌸', meaning: 'Colorful smiling part of a plant' },
  leaf: { hi: ['पत्ती', 'patti'], sat: ['ᱥᱟᱠᱟᱢ', 'sakam'], unr: ['सकम', 'sakam'], bho: ['पत्ता', 'patta'], bn: ['পাতা', 'paata'], mr: ['पान', 'paan'], ta: ['இலை', 'ilai'], emoji: '🍃', meaning: 'Green kitchen of the plant' },
  root: { hi: ['जड़', 'jad'], sat: ['ᱨᱮᱦᱮᱫ', 'rehed'], unr: ['रेदे', 'rede'], bho: ['जड़ि', 'jadi'], bn: ['শিকড়', 'shikor'], mr: ['मूळ', 'mool'], ta: ['வேர்', 'ver'], emoji: '🫚', meaning: 'Drinks water from the soil' },
  earth: { hi: ['धरती', 'dharti'], sat: ['ᱫᱷᱟᱹᱨᱛᱤ', 'dharti'], unr: ['ओते-दिसुम', 'ote-disum'], bho: ['धरती', 'dharti'], bn: ['পৃথিবী', 'prithibi'], mr: ['पृथ्वी', 'prithvi'], ta: ['பூமி', 'boomi'], emoji: '🌍', meaning: 'Our big green-and-blue home planet' },
  moon: { hi: ['चाँद', 'chaand'], sat: ['ᱧᱤᱸᱫᱟᱹ ᱪᱟᱸᱫᱚ', 'njinda chando'], unr: ['चंदु', 'chandu'], bho: ['चान', 'chaan'], bn: ['চাঁদ', 'chaand'], mr: ['चंद्र', 'chandra'], ta: ['நிலா', 'nila'], emoji: '🌙', meaning: 'Gentle glowing friend of the night sky' },
  soap: { hi: ['साबुन', 'saabun'], sat: ['ᱥᱟᱵᱚᱱ', 'sabon'], unr: ['साबुन', 'sabun'], bho: ['साबुन', 'saabun'], bn: ['সাবান', 'saaban'], mr: ['साबण', 'saaban'], ta: ['சோப்பு', 'soppu'], emoji: '🧼', meaning: 'Bubbly helper that washes germs' },
  hands: { hi: ['हाथ', 'haath'], sat: ['ᱛᱤ', 'ti'], unr: ['तिइ', 'tii'], bho: ['हाथ', 'haath'], bn: ['হাত', 'haat'], mr: ['हात', 'haat'], ta: ['கைகள்', 'kaigal'], emoji: '🖐️', meaning: 'Keep them clean with soap' },
}

const CURATED = {
  water: {
    hi: ['सूरज नदी और तालाब के पानी को गरम करता है। पानी भाप बनकर ऊपर उड़ता है, बादल बनाता है और बारिश बनकर धरती पर लौट आता है।', 'Sooraj nadi aur taalaab ke paani ko garam karta hai. Paani bhaap bankar baadal banaata hai aur baarish bankar laut aata hai.'],
    sat: ['ᱥᱤᱧ ᱪᱟᱸᱫᱚ ᱜᱟᱰᱟ ᱟᱨ ᱯᱩᱠᱷᱨᱤ ᱨᱮᱭᱟᱜ ᱫᱟᱜ ᱮ ᱞᱚᱞᱚᱭᱟ। ᱫᱟᱜ ᱫᱚ ᱨᱤᱢᱤᱞ ᱵᱮᱱᱟᱣ ᱠᱟᱛᱮ ᱡᱟᱹᱯᱩᱫ ᱞᱮᱠᱟᱛᱮ ᱧᱩᱨᱩᱜ-ᱟ।', 'Sinj chando gada ar pukhri reyag daag e loloya. Rimil benaw kate japud lekate njurug-a.'],
    unr: ['सिंगि गड़ा अःर बंडि रेयाः दाः के लोलोयअ। दाः रिमिल बनअः ओड़ोः गमा ते ओते रे अड़गुना।', 'Singi gada ahr bandi reyah daah ke loloya. Daah rimil banah odoh gama te ote re adguna.'],
    bho: ['सूरुज नदी आ पोखरा के पानी के गरम करेला। पानी भाप बनके बदरी बनेला आ बरखा बनके धरती पर गिर जाला।', 'Sooruj nadi aa pokhra ke paani garam karela. Badari banela aa barkha banke dharti par gir jaala.'],
    bn: ['সূর্য নদী আর পুকুরের জল গরম করে। জল বাষ্প হয়ে মেঘ তৈরি করে আর বৃষ্টি হয়ে নেমে আসে।', 'Shurjo nodi aar pukurer jol gorom kore. Megh toiri kore aar brishti hoye neme aashe.'],
    mr: ['सूर्य नदी आणि तलावाचे पाणी गरम करतो। पाणी वाफ होऊन ढग बनते आणि पाऊस होऊन पुन्हा जमिनीवर येते।', 'Surya nadi aani talavache paani garam karto. Dhag bante aani paaus hoon jaminivar yete.'],
    ta: ['சூரியன் ஆறு மற்றும் குளத்துத் தண்ணீரைச் சூடாக்குகிறது। நீர் ஆவியாகி மேகமாகி மழையாகப் பெய்கிறது।', 'Sooriyan aaru thanneerai soodaakkugiradhu. Megamaagi mazhaiyaaga peygiradhu.'],
  },
  mango: {
    hi: ['आम पीला और मीठा होता है। सेब लाल और कुरकुरा होता है। अमरूद हरा और सेहतमंद होता है।', 'Aam peela aur meetha hota hai. Seb laal aur kurkura hota hai.'],
    sat: ['ᱩᱞ ᱫᱚ ᱥᱟᱥᱟᱝ ᱟᱨ ᱦᱮᱲᱮᱢ ᱜᱮᱭᱟ। ᱥᱮᱣ ᱫᱚ ᱟᱨᱟᱜ ᱟᱨ ᱥᱤᱵᱤᱞ ᱜᱮᱭᱟ।', 'Ul do sasang ar herem geya. Sew do aarag ar sibil geya.'],
    unr: ['उलि ससङ ओड़ोः सिबिल मिया। सेब अरअः मिया।', 'Uli sasang odoh sibil miya. Seb arah miya.'],
    bho: ['आम पियर आ मीठ होला। सेव लाल आ कुरकुरा होला।', 'Aam piyar aa meeth hola. Sev laal aa kurkura hola.'],
    bn: ['আম হলুদ আর মিষ্টি। আপেল লাল আর মচমচে।', 'Aam holud aar mishti. Aapel laal aar mochmoche.'],
    mr: ['आंबा पिवळा आणि गोड असतो। सफरचंद लाल आणि कुरकुरीत असते।', 'Aamba pivla aani god asto. Sapharchand laal aani kurkurit aste.'],
    ta: ['மாம்பழம் மஞ்சள் நிறம் மற்றும் இனிப்பானது। ஆப்பிள் சிவப்பு மற்றும் மொறுமொறுப்பானது।', 'Maambazham manjal niram inippaanadhu. Aappil sivappu.'],
  },
}

const THEMES = ['amber', 'coral', 'mint', 'sky', 'violet', 'peach']

function langInfo(code) {
  return LANGUAGES.find((l) => l.code === code) || LANGUAGES[0]
}

function topicKey(text) {
  const low = (text || '').toLowerCase()
  if (low.includes('water') || low.includes('rain') || low.includes('cloud')) return 'water'
  if (low.includes('mango') || low.includes('apple') || low.includes('fruit')) return 'mango'
  if (low.includes('plant') || low.includes('root') || low.includes('leaf')) return 'plant'
  if (low.includes('hand') || low.includes('soap')) return 'hands'
  if (low.includes('earth') || low.includes('moon') || low.includes('solar')) return 'solar'
  return 'water'
}

function extractWords(text, lang, limit = 5) {
  const low = (text || '').toLowerCase()
  const out = []
  for (const [en, entry] of Object.entries(VOCAB)) {
    if (low.includes(en)) {
      const [native, transliteration] = entry[lang] || entry.hi
      out.push({ english: en[0].toUpperCase() + en.slice(1), native, transliteration, emoji: entry.emoji, meaning: entry.meaning })
    }
    if (out.length >= limit) break
  }
  if (!out.length) {
    for (const en of ['sun', 'water', 'rain', 'cloud', 'plant'].slice(0, limit)) {
      const entry = VOCAB[en]
      const [native, transliteration] = entry[lang] || entry.hi
      out.push({ english: en[0].toUpperCase() + en.slice(1), native, transliteration, emoji: entry.emoji, meaning: entry.meaning })
    }
  }
  return out
}

function seedStore() {
  const now = new Date().toISOString()
  return {
    nextId: 100,
    lessons: [
      { id: 1, title: 'Water Cycle & Rain', topic: 'Water Cycle & Rain', grade_level: 'Class 3', source_language: 'en', target_language: 'hi', source_text: SAMPLE_TOPICS[0].prompt, translated_text: CURATED.water.hi[0], transliteration: CURATED.water.hi[1], cultural_note: 'Ask kids to spot a puddle after rain!', provider: 'demo-local', is_favorite: true, created_at: now, updated_at: now },
      { id: 2, title: 'Colors & Sweet Fruits', topic: 'Colors & Fruits', grade_level: 'Nursery', source_language: 'en', target_language: 'sat', source_text: SAMPLE_TOPICS[1].prompt, translated_text: CURATED.mango.sat[0], transliteration: CURATED.mango.sat[1], cultural_note: 'Match yellow, red, and green objects in class!', provider: 'demo-local', is_favorite: true, created_at: now, updated_at: now },
      { id: 3, title: 'Water Cycle in Bengali', topic: 'Water Cycle & Rain', grade_level: 'Class 2', source_language: 'en', target_language: 'bn', source_text: SAMPLE_TOPICS[0].prompt, translated_text: CURATED.water.bn[0], transliteration: CURATED.water.bn[1], cultural_note: 'Hum a joyful rain rhyme together!', provider: 'demo-local', is_favorite: true, created_at: now, updated_at: now },
    ],
    flashcards: ['sun', 'water', 'cloud', 'rain'].map((k, i) => ({
      id: i + 1,
      grade_level: 'Class 2',
      target_language: 'hi',
      word_native: VOCAB[k].hi[0],
      word_english: k[0].toUpperCase() + k.slice(1),
      transliteration: VOCAB[k].hi[1],
      simple_meaning: VOCAB[k].meaning,
      example_sentence: `Say aloud: ${VOCAB[k].hi[0]} (${VOCAB[k].hi[1]})`,
      emoji: VOCAB[k].emoji,
      color_theme: THEMES[i],
      mastered: i === 0,
      created_at: now,
    })),
    stories: [
      { id: 1, topic: 'Water Cycle & Rain', grade_level: 'Class 2', target_language: 'hi', title: "Little Droplet's Sky Adventure (हिन्दी)", story_text: CURATED.water.hi[0], story_english: 'Tiny droplet Boond floats up with warm sunshine, joins puffy clouds, and falls as cool rain to help mango trees grow!', moral: 'Every tiny drop of water is precious — let us save water!', real_life_examples: ['Watch steam rise from hot rice or milk.', 'Spot droplets on a cool steel lid.', 'Notice how village ponds fill during monsoon.'], provider: 'demo-local', created_at: now },
    ],
    quizzes: [
      { id: 1, student_name: 'Aarav', topic: 'Water Cycle & Rain', grade_level: 'Class 3', target_language: 'bn', total_questions: 4, correct_answers: 4, score_percent: 100, stars_earned: 5, provider: 'demo-local', created_at: now },
      { id: 2, student_name: 'Sanvi', topic: 'Colors & Fruits', grade_level: 'Nursery', target_language: 'sat', total_questions: 4, correct_answers: 3, score_percent: 75, stars_earned: 4, provider: 'demo-local', created_at: now },
      { id: 3, student_name: 'Rohan', topic: 'Clean Hands, Happy Kids', grade_level: 'Class 1', target_language: 'hi', total_questions: 4, correct_answers: 4, score_percent: 100, stars_earned: 5, provider: 'demo-local', created_at: now },
    ],
  }
}

function loadStore() {
  try {
    const raw = localStorage.getItem(STORE_KEY)
    if (raw) return JSON.parse(raw)
  } catch {
    // ignore
  }
  const s = seedStore()
  saveStore(s)
  return s
}

function saveStore(s) {
  try {
    localStorage.setItem(STORE_KEY, JSON.stringify(s))
  } catch {
    // ignore
  }
}

function makeStats(s) {
  const langs = new Set(s.lessons.map((l) => l.target_language))
  const totalStars = s.quizzes.reduce((acc, q) => acc + (q.stars_earned || 0), 0)
  const avg = s.quizzes.length ? s.quizzes.reduce((acc, q) => acc + q.score_percent, 0) / s.quizzes.length : 0
  return {
    total_lessons: s.lessons.length,
    favorite_lessons: s.lessons.filter((l) => l.is_favorite).length,
    total_flashcards: s.flashcards.length,
    mastered_flashcards: s.flashcards.filter((c) => c.mastered).length,
    total_stories: s.stories.length,
    total_quizzes: s.quizzes.length,
    total_stars: totalStars,
    average_score: Math.round(avg * 10) / 10,
    languages_used: Math.max(langs.size, 7),
  }
}

const PROVIDERS = {
  active_text_provider: 'interactive-demo (browser)',
  active_tts_provider: 'browser-speech-synthesis',
  gemini_configured: false,
  gemini_text_model: 'gemini-helium',
  gemini_tts_model: 'gemini-3.8-flash-tts',
  bhashini_configured: false,
  indictrans2_configured: false,
  rate_limit_per_minute: 120,
  tts_cache: { enabled: true, entries: 0 },
  auth_enabled: true,
  offline_ready: true,
  demo_mode: true,
}

export async function handleDemoRequest(path, options = {}) {
  const method = (options.method || 'GET').toUpperCase()
  const body = options.body ? JSON.parse(options.body) : null
  const [cleanPath, queryStr] = path.split('?')
  const params = new URLSearchParams(queryStr || '')
  const store = loadStore()
  const now = new Date().toISOString()

  if (cleanPath === '/health') return { status: 'ok', database: 'localStorage-demo', providers: PROVIDERS }
  if (cleanPath === '/meta') return { languages: LANGUAGES, source_languages: [{ code: 'en', name: 'English' }, { code: 'hi', name: 'Hindi' }], grades: GRADES, sample_topics: SAMPLE_TOPICS, providers: PROVIDERS }
  if (cleanPath === '/stats') return makeStats(store)

  if (cleanPath === '/translate' && method === 'POST') {
    const lang = langInfo(body.target_language)
    const key = topicKey(body.text)
    const words = extractWords(body.text, body.target_language, 5)
    const curated = CURATED[key]?.[body.target_language]
    const translated_text = curated
      ? curated[0]
      : `${body.text}\n\n✨ ${lang.native_name} Key Words: ${words.map((w) => `${w.emoji} ${w.native}`).join(' • ')}`
    const transliteration = curated ? curated[1] : words.map((w) => `${w.transliteration} = ${w.english}`).join(' • ')
    const title = (body.text || '').slice(0, 48)
    let lesson_id = null
    if (body.save_to_db) {
      lesson_id = store.nextId++
      store.lessons.unshift({ id: lesson_id, title, topic: title, grade_level: body.grade_level, source_language: body.source_language, target_language: body.target_language, source_text: body.text, translated_text, transliteration, cultural_note: 'Interactive GitHub Pages Demo! Run the FastAPI backend locally with GEMINI_API_KEY for live neural translation.', provider: 'demo-local', is_favorite: false, created_at: now, updated_at: now })
      saveStore(store)
    }
    return { lesson_id, title, source_language: body.source_language, target_language: body.target_language, target_language_name: lang.name, target_native_name: lang.native_name, grade_level: body.grade_level, source_text: body.text, translated_text, transliteration, cultural_note: 'Interactive GitHub Pages Demo — try Listen Aloud, Story Studio & Quiz! Clone & run backend locally for SQLite + Gemini API.', key_words: words, provider: 'demo-local' }
  }

  if (cleanPath === '/simplify' && method === 'POST') {
    const lang = langInfo(body.target_language)
    const words = extractWords(body.topic, body.target_language, body.flashcard_count || 4)
    const key = topicKey(body.topic)
    const storyText = CURATED[key]?.[body.target_language]?.[0] || `Let's explore "${body.topic}" in ${lang.native_name}!`
    const spId = store.nextId++
    const flashcards = words.map((w, i) => ({
      id: store.nextId++,
      lesson_id: null,
      story_pack_id: spId,
      grade_level: body.grade_level,
      target_language: body.target_language,
      word_native: w.native,
      word_english: w.english,
      transliteration: w.transliteration,
      simple_meaning: w.meaning,
      example_sentence: `Say aloud: ${w.native} (${w.transliteration}) — ${w.meaning}.`,
      emoji: w.emoji,
      color_theme: THEMES[i % THEMES.length],
      mastered: false,
      created_at: now,
    }))
    const story = {
      id: spId,
      topic: body.topic,
      grade_level: body.grade_level,
      target_language: body.target_language,
      title: `Story Time: ${body.topic.slice(0, 32)} (${lang.native_name})`,
      story_text: storyText,
      story_english: `Today our curious friends explored "${body.topic}" right outside their classroom! They asked fun questions, spotted real-life clues at home, and learned every new word joyfully.`,
      moral: 'Curiosity and mother-tongue learning make every lesson an exciting adventure!',
      real_life_examples: ['Spot one real example at home or on your walk to school.', 'Draw a colorful picture of this topic in your notebook.', `Say the new ${lang.name} words aloud three times with friends!`],
      provider: 'demo-local',
      created_at: now,
    }
    store.stories.unshift(story)
    store.flashcards.unshift(...flashcards)
    saveStore(store)
    return { ...story, story_pack_id: spId, flashcards }
  }

  if (cleanPath === '/quiz/generate' && method === 'POST') {
    const lang = langInfo(body.target_language)
    const keys = ['sun', 'water', 'rain', 'cloud', 'plant', 'mango'].slice(0, body.question_count || 4)
    const opt = (k) => {
      const e = VOCAB[k]
      const [n, tr] = e[body.target_language] || e.hi
      return `${e.emoji} ${n} (${tr})`
    }
    const questions = keys.map((k, i) => ({
      id: `q${i + 1}`,
      emoji: VOCAB[k].emoji,
      question: `[${lang.native_name}] Which word means "${k[0].toUpperCase() + k.slice(1)}"?`,
      question_english: `Find the ${lang.name} word for ${k}`,
      options: [opt(k), opt('soap'), opt('earth'), opt('moon')].sort(() => (i % 2 === 0 ? 1 : -1)),
      correct_index: 0,
      explanation: `${VOCAB[k].emoji} ${VOCAB[k].meaning}!`,
    }))
    questions.forEach((q, i) => {
      q.correct_index = q.options.indexOf(opt(keys[i]))
    })
    return { topic: body.topic, grade_level: body.grade_level, target_language: body.target_language, questions, provider: 'demo-local' }
  }

  if (cleanPath === '/quiz/submit' && method === 'POST') {
    const total = body.answers.length
    const correct = body.answers.filter((a) => a.is_correct).length
    const attempt = {
      id: store.nextId++,
      student_name: body.student_name || 'Little Explorer',
      topic: body.topic,
      grade_level: body.grade_level,
      target_language: body.target_language,
      total_questions: total,
      correct_answers: correct,
      score_percent: Math.round((correct / total) * 1000) / 10,
      stars_earned: Math.max(1, correct + (correct === total ? 1 : 0)),
      provider: 'demo-local',
      created_at: now,
    }
    store.quizzes.unshift(attempt)
    saveStore(store)
    return attempt
  }

  if (cleanPath === '/tts') {
    return { mode: 'browser', provider: 'browser-speech-synthesis', speech_lang: langInfo(body.language).speech_lang, note: 'Playing via browser voice (GitHub Pages interactive demo).' }
  }

  if (cleanPath === '/lessons' && method === 'GET') {
    return store.lessons.filter((l) => {
      if (params.get('target_language') && l.target_language !== params.get('target_language')) return false
      if (params.get('grade_level') && l.grade_level !== params.get('grade_level')) return false
      if (params.get('search') && !`${l.title} ${l.source_text} ${l.translated_text}`.toLowerCase().includes(params.get('search').toLowerCase())) return false
      return true
    })
  }
  const lessonMatch = cleanPath.match(/^\/lessons\/(\d+)$/)
  if (lessonMatch) {
    const id = Number(lessonMatch[1])
    if (method === 'PUT') {
      const idx = store.lessons.findIndex((l) => l.id === id)
      if (idx >= 0) {
        store.lessons[idx] = { ...store.lessons[idx], ...body }
        saveStore(store)
        return store.lessons[idx]
      }
    }
    if (method === 'DELETE') {
      store.lessons = store.lessons.filter((l) => l.id !== id)
      saveStore(store)
      return { deleted: true, id }
    }
  }

  if (cleanPath === '/flashcards' && method === 'GET') {
    return store.flashcards.filter((c) => {
      if (params.get('target_language') && c.target_language !== params.get('target_language')) return false
      if (params.get('grade_level') && c.grade_level !== params.get('grade_level')) return false
      return true
    })
  }
  const cardMatch = cleanPath.match(/^\/flashcards\/(\d+)$/)
  if (cardMatch && method === 'PATCH') {
    const id = Number(cardMatch[1])
    const idx = store.flashcards.findIndex((c) => c.id === id)
    if (idx >= 0) {
      store.flashcards[idx] = { ...store.flashcards[idx], ...body }
      saveStore(store)
      return store.flashcards[idx]
    }
  }

  if (cleanPath === '/stories' && method === 'GET') return store.stories
  const storyMatch = cleanPath.match(/^\/stories\/(\d+)$/)
  if (storyMatch && method === 'DELETE') {
    const id = Number(storyMatch[1])
    store.stories = store.stories.filter((s) => s.id !== id)
    saveStore(store)
    return { deleted: true, id }
  }

  if (cleanPath === '/quiz/history' && method === 'GET') return store.quizzes
  const quizMatch = cleanPath.match(/^\/quiz\/history\/(\d+)$/)
  if (quizMatch && method === 'DELETE') {
    const id = Number(quizMatch[1])
    store.quizzes = store.quizzes.filter((q) => q.id !== id)
    saveStore(store)
    return { deleted: true, id }
  }

  if (cleanPath.startsWith('/auth/')) {
    if (cleanPath === '/auth/me') throw new Error('Sign-in requires the live FastAPI backend.')
    const demoUser = { id: 1, name: body?.name || 'Demo Teacher', email: body?.email || 'demo@bhashamitra.in', role: body?.role || 'teacher', preferred_language: 'hi', created_at: now }
    return { access_token: 'demo-token', token_type: 'bearer', user: demoUser }
  }

  return {}
}
