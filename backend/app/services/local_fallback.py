"""Rich offline/local vernacular pedagogy engine for all 7 Indian languages.

Guarantees every feature (translation, stories, real-life examples, visual flashcards,
and playful micro-quizzes) works delightfully out-of-the-box without paid API keys.
"""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

from app.config import LANGUAGE_MAP

# Curated primary-school vocabulary dictionary across all 7 mother tongues
# Format: english_lower -> { lang_code: (native_word, transliteration, emoji, meaning_en) }
VOCAB_BANK: Dict[str, Dict[str, Tuple[str, str, str, str]]] = {
    "sun": {
        "hi": ("सूरज", "sooraj", "☀️", "Bright warm star in the sky"),
        "sat": ("ᱥᱤᱧ ᱪᱟᱸᱫᱚ", "sinj chando", "☀️", "Bright warm star in the sky"),
        "unr": ("सिंगि", "singi", "☀️", "Bright warm star in the sky"),
        "bho": ("सूरुज", "sooruj", "☀️", "Bright warm star in the sky"),
        "bn": ("সূর্য", "shurjo", "☀️", "Bright warm star in the sky"),
        "mr": ("सूर्य", "surya", "☀️", "Bright warm star in the sky"),
        "ta": ("சூரியன்", "sooriyan", "☀️", "Bright warm star in the sky"),
    },
    "water": {
        "hi": ("पानी", "paani", "💧", "Cool clear drink that helps life grow"),
        "sat": ("ᱫᱟᱜ", "daag", "💧", "Cool clear drink that helps life grow"),
        "unr": ("दाः", "daah", "💧", "Cool clear drink that helps life grow"),
        "bho": ("पानी", "paani", "💧", "Cool clear drink that helps life grow"),
        "bn": ("জল", "jol", "💧", "Cool clear drink that helps life grow"),
        "mr": ("पाणी", "paani", "💧", "Cool clear drink that helps life grow"),
        "ta": ("தண்ணீர்", "thanneer", "💧", "Cool clear drink that helps life grow"),
    },
    "rain": {
        "hi": ("बारिश", "baarish", "🌧️", "Drops falling from happy clouds"),
        "sat": ("ᱡᱟᱹᱯᱩᱫ", "japud", "🌧️", "Drops falling from happy clouds"),
        "unr": ("गमा", "gama", "🌧️", "Drops falling from happy clouds"),
        "bho": ("बरखा", "barkha", "🌧️", "Drops falling from happy clouds"),
        "bn": ("বৃষ্টি", "brishti", "🌧️", "Drops falling from happy clouds"),
        "mr": ("पाऊस", "paaus", "🌧️", "Drops falling from happy clouds"),
        "ta": ("மழை", "mazhai", "🌧️", "Drops falling from happy clouds"),
    },
    "cloud": {
        "hi": ("बादल", "baadal", "☁️", "Soft fluffy water puffs in the sky"),
        "sat": ("ᱨᱤᱢᱤᱞ", "rimil", "☁️", "Soft fluffy water puffs in the sky"),
        "unr": ("रिमिल", "rimil", "☁️", "Soft fluffy water puffs in the sky"),
        "bho": ("बदरी", "badari", "☁️", "Soft fluffy water puffs in the sky"),
        "bn": ("মেঘ", "megh", "☁️", "Soft fluffy water puffs in the sky"),
        "mr": ("ढग", "dhag", "☁️", "Soft fluffy water puffs in the sky"),
        "ta": ("மேகம்", "megam", "☁️", "Soft fluffy water puffs in the sky"),
    },
    "plant": {
        "hi": ("पौधा", "paudha", "🌱", "Little green living friend"),
        "sat": ("ᱫᱟᱨᱮ", "daare", "🌱", "Little green living friend"),
        "unr": ("दरु", "daru", "🌱", "Little green living friend"),
        "bho": ("पौधा", "paudha", "🌱", "Little green living friend"),
        "bn": ("গাছ", "gaachh", "🌱", "Little green living friend"),
        "mr": ("रोपटे", "ropte", "🌱", "Little green living friend"),
        "ta": ("செடி", "chedi", "🌱", "Little green living friend"),
    },
    "mango": {
        "hi": ("आम", "aam", "🥭", "Sweet yellow king of fruits"),
        "sat": ("ᱩᱞ", "ul", "🥭", "Sweet yellow king of fruits"),
        "unr": ("उलि", "uli", "🥭", "Sweet yellow king of fruits"),
        "bho": ("आम", "aam", "🥭", "Sweet yellow king of fruits"),
        "bn": ("আম", "aam", "🥭", "Sweet yellow king of fruits"),
        "mr": ("आंबा", "aamba", "🥭", "Sweet yellow king of fruits"),
        "ta": ("மாம்பழம்", "maambazham", "🥭", "Sweet yellow king of fruits"),
    },
    "apple": {
        "hi": ("सेब", "seb", "🍎", "Red crunchy tasty fruit"),
        "sat": ("ᱥᱮᱣ", "sew", "🍎", "Red crunchy tasty fruit"),
        "unr": ("सेब", "seb", "🍎", "Red crunchy tasty fruit"),
        "bho": ("सेव", "sev", "🍎", "Red crunchy tasty fruit"),
        "bn": ("আপেল", "aapel", "🍎", "Red crunchy tasty fruit"),
        "mr": ("सफरचंद", "sapharchand", "🍎", "Red crunchy tasty fruit"),
        "ta": ("ஆப்பிள்", "aappil", "🍎", "Red crunchy tasty fruit"),
    },
    "flower": {
        "hi": ("फूल", "phool", "🌸", "Colorful smiling part of a plant"),
        "sat": ("ᱵᱟᱦᱟ", "baha", "🌸", "Colorful smiling part of a plant"),
        "unr": ("बा", "baa", "🌸", "Colorful smiling part of a plant"),
        "bho": ("फूल", "phool", "🌸", "Colorful smiling part of a plant"),
        "bn": ("ফুল", "phul", "🌸", "Colorful smiling part of a plant"),
        "mr": ("फूल", "phool", "🌸", "Colorful smiling part of a plant"),
        "ta": ("மலர்", "malar", "🌸", "Colorful smiling part of a plant"),
    },
    "bird": {
        "hi": ("चिड़िया", "chidiya", "🐦", "Tiny friend that flies and sings"),
        "sat": ("ᱪᱮᱬᱮ", "chene", "🐦", "Tiny friend that flies and sings"),
        "unr": ("चेड़े", "chede", "🐦", "Tiny friend that flies and sings"),
        "bho": ("चिरई", "chirai", "🐦", "Tiny friend that flies and sings"),
        "bn": ("পাখি", "pakhi", "🐦", "Tiny friend that flies and sings"),
        "mr": ("पक्षी", "pakshi", "🐦", "Tiny friend that flies and sings"),
        "ta": ("பறவை", "paravai", "🐦", "Tiny friend that flies and sings"),
    },
    "fish": {
        "hi": ("मछली", "machhli", "🐟", "Shining swimmer in rivers and ponds"),
        "sat": ("ᱦᱟᱹᱠᱩ", "haku", "🐟", "Shining swimmer in rivers and ponds"),
        "unr": ("हकु", "haku", "🐟", "Shining swimmer in rivers and ponds"),
        "bho": ("मछरी", "machhari", "🐟", "Shining swimmer in rivers and ponds"),
        "bn": ("মাছ", "maachh", "🐟", "Shining swimmer in rivers and ponds"),
        "mr": ("मासा", "maasa", "🐟", "Shining swimmer in rivers and ponds"),
        "ta": ("மீன்", "meen", "🐟", "Shining swimmer in rivers and ponds"),
    },
    "friend": {
        "hi": ("दोस्त", "dost", "🤝", "Someone who plays and shares with you"),
        "sat": ("ᱜᱟᱛᱮ", "gate", "🤝", "Someone who plays and shares with you"),
        "unr": ("जोगी", "jogi", "🤝", "Someone who plays and shares with you"),
        "bho": ("संगी", "sangi", "🤝", "Someone who plays and shares with you"),
        "bn": ("বন্ধু", "bondhu", "🤝", "Someone who plays and shares with you"),
        "mr": ("मित्र", "mitra", "🤝", "Someone who plays and shares with you"),
        "ta": ("நண்பன்", "nanban", "🤝", "Someone who plays and shares with you"),
    },
    "moon": {
        "hi": ("चाँद", "chaand", "🌙", "Gentle glowing friend of the night sky"),
        "sat": ("ᱧᱤᱸᱫᱟᱹ ᱪᱟᱸᱫᱚ", "njinda chando", "🌙", "Gentle glowing friend of the night sky"),
        "unr": ("चंदु", "chandu", "🌙", "Gentle glowing friend of the night sky"),
        "bho": ("चान", "chaan", "🌙", "Gentle glowing friend of the night sky"),
        "bn": ("চাঁদ", "chaand", "🌙", "Gentle glowing friend of the night sky"),
        "mr": ("चंद्र", "chandra", "🌙", "Gentle glowing friend of the night sky"),
        "ta": ("நிலா", "nila", "🌙", "Gentle glowing friend of the night sky"),
    },
    "earth": {
        "hi": ("धरती", "dharti", "🌍", "Our big green-and-blue home planet"),
        "sat": ("ᱫᱷᱟᱹᱨᱛᱤ", "dharti", "🌍", "Our big green-and-blue home planet"),
        "unr": ("ओते-दिसुम", "ote-disum", "🌍", "Our big green-and-blue home planet"),
        "bho": ("धरती", "dharti", "🌍", "Our big green-and-blue home planet"),
        "bn": ("পৃথিবী", "prithibi", "🌍", "Our big green-and-blue home planet"),
        "mr": ("पृथ्वी", "prithvi", "🌍", "Our big green-and-blue home planet"),
        "ta": ("பூமி", "boomi", "🌍", "Our big green-and-blue home planet"),
    },
    "hands": {
        "hi": ("हाथ", "haath", "🧼", "Keep them clean with soap and water"),
        "sat": ("ᱛᱤ", "ti", "🧼", "Keep them clean with soap and water"),
        "unr": ("तिइ", "tii", "🧼", "Keep them clean with soap and water"),
        "bho": ("हाथ", "haath", "🧼", "Keep them clean with soap and water"),
        "bn": ("হাত", "haat", "🧼", "Keep them clean with soap and water"),
        "mr": ("हात", "haat", "🧼", "Keep them clean with soap and water"),
        "ta": ("கைகள்", "kaigal", "🧼", "Keep them clean with soap and water"),
    },
    "book": {
        "hi": ("किताब", "kitaab", "📘", "Treasure box full of stories"),
        "sat": ("ᱯᱚᱛᱚᱵ", "potob", "📘", "Treasure box full of stories"),
        "unr": ("पोथी", "pothi", "📘", "Treasure box full of stories"),
        "bho": ("किताब", "kitaab", "📘", "Treasure box full of stories"),
        "bn": ("বই", "boi", "📘", "Treasure box full of stories"),
        "mr": ("पुस्तक", "pustak", "📘", "Treasure box full of stories"),
        "ta": ("புத்தகம்", "puthagam", "📘", "Treasure box full of stories"),
    },
    "leaf": {
        "hi": ("पत्ती", "patti", "🍃", "Green kitchen of the plant"),
        "sat": ("ᱥᱟᱠᱟᱢ", "sakam", "🍃", "Green kitchen of the plant"),
        "unr": ("सकम", "sakam", "🍃", "Green kitchen of the plant"),
        "bho": ("पत्ता", "patta", "🍃", "Green kitchen of the plant"),
        "bn": ("পাতা", "paata", "🍃", "Green kitchen of the plant"),
        "mr": ("पान", "paan", "🍃", "Green kitchen of the plant"),
        "ta": ("இலை", "ilai", "🍃", "Green kitchen of the plant"),
    },
    "root": {
        "hi": ("जड़", "jad", "🫚", "Drinks water from the soil"),
        "sat": ("ᱨᱮᱦᱮᱫ", "rehed", "🫚", "Drinks water from the soil"),
        "unr": ("रेदे", "rede", "🫚", "Drinks water from the soil"),
        "bho": ("जड़ि", "jadi", "🫚", "Drinks water from the soil"),
        "bn": ("শিকড়", "shikor", "🫚", "Drinks water from the soil"),
        "mr": ("मूळ", "mool", "🫚", "Drinks water from the soil"),
        "ta": ("வேர்", "ver", "🫚", "Drinks water from the soil"),
    },
    "river": {
        "hi": ("नदी", "nadi", "🏞️", "Flowing blue ribbon of fresh water"),
        "sat": ("ᱜᱟᱰᱟ", "gada", "🏞️", "Flowing blue ribbon of fresh water"),
        "unr": ("गड़ा", "gada", "🏞️", "Flowing blue ribbon of fresh water"),
        "bho": ("नदी", "nadi", "🏞️", "Flowing blue ribbon of fresh water"),
        "bn": ("নদী", "nodi", "🏞️", "Flowing blue ribbon of fresh water"),
        "mr": ("नदी", "nadi", "🏞️", "Flowing blue ribbon of fresh water"),
        "ta": ("ஆறு", "aaru", "🏞️", "Flowing blue ribbon of fresh water"),
    },
    "tree": {
        "hi": ("पेड़", "ped", "🌳", "Big leafy friend giving shade and air"),
        "sat": ("ᱫᱟᱨᱮ", "daare", "🌳", "Big leafy friend giving shade and air"),
        "unr": ("दरु", "daru", "🌳", "Big leafy friend giving shade and air"),
        "bho": ("गाछ", "gaachh", "🌳", "Big leafy friend giving shade and air"),
        "bn": ("গাছ", "gaachh", "🌳", "Big leafy friend giving shade and air"),
        "mr": ("झाड", "jhaad", "🌳", "Big leafy friend giving shade and air"),
        "ta": ("மரம்", "maram", "🌳", "Big leafy friend giving shade and air"),
    },
    "star": {
        "hi": ("तारा", "taara", "⭐", "Twinkling light in the night sky"),
        "sat": ("ᱤᱯᱤᱞ", "ipil", "⭐", "Twinkling light in the night sky"),
        "unr": ("इपिल", "ipil", "⭐", "Twinkling light in the night sky"),
        "bho": ("तारा", "taara", "⭐", "Twinkling light in the night sky"),
        "bn": ("তারা", "taara", "⭐", "Twinkling light in the night sky"),
        "mr": ("तारा", "taara", "⭐", "Twinkling light in the night sky"),
        "ta": ("நட்சத்திரம்", "natchathiram", "⭐", "Twinkling light in the night sky"),
    },
    "smile": {
        "hi": ("मुस्कान", "muskaan", "😊", "Happy shine on your face"),
        "sat": ("ᱞᱟᱸᱫᱟ", "landa", "😊", "Happy shine on your face"),
        "unr": ("लंदा", "landa", "😊", "Happy shine on your face"),
        "bho": ("मुस्की", "muski", "😊", "Happy shine on your face"),
        "bn": ("হাসি", "haashi", "😊", "Happy shine on your face"),
        "mr": ("हास्य", "haasya", "😊", "Happy shine on your face"),
        "ta": ("புன்னகை", "punnagai", "😊", "Happy shine on your face"),
    },
    "soap": {
        "hi": ("साबुन", "saabun", "🧼", "Bubbly helper that washes away germs"),
        "sat": ("ᱥᱟᱵᱚᱱ", "sabon", "🧼", "Bubbly helper that washes away germs"),
        "unr": ("साबुन", "sabun", "🧼", "Bubbly helper that washes away germs"),
        "bho": ("साबुन", "saabun", "🧼", "Bubbly helper that washes away germs"),
        "bn": ("সাবান", "saaban", "🧼", "Bubbly helper that washes away germs"),
        "mr": ("साबण", "saaban", "🧼", "Bubbly helper that washes away germs"),
        "ta": ("சோப்பு", "soppu", "🧼", "Bubbly helper that washes away germs"),
    },
    "one": {
        "hi": ("एक", "ek", "1️⃣", "Number one"),
        "sat": ("ᱢᱤᱫ", "mid", "1️⃣", "Number one"),
        "unr": ("मियाद", "miyad", "1️⃣", "Number one"),
        "bho": ("एक", "ek", "1️⃣", "Number one"),
        "bn": ("এক", "ek", "1️⃣", "Number one"),
        "mr": ("एक", "ek", "1️⃣", "Number one"),
        "ta": ("ஒன்று", "ondru", "1️⃣", "Number one"),
    },
    "two": {
        "hi": ("दो", "do", "2️⃣", "Number two"),
        "sat": ("ᱵᱟᱨ", "bar", "2️⃣", "Number two"),
        "unr": ("बरिया", "bariya", "2️⃣", "Number two"),
        "bho": ("दू", "doo", "2️⃣", "Number two"),
        "bn": ("দুই", "dui", "2️⃣", "Number two"),
        "mr": ("दोन", "don", "2️⃣", "Number two"),
        "ta": ("இரண்டு", "irandu", "2️⃣", "Number two"),
    },
    "three": {
        "hi": ("तीन", "teen", "3️⃣", "Number three"),
        "sat": ("ᱯᱮ", "pe", "3️⃣", "Number three"),
        "unr": ("अपिया", "apiya", "3️⃣", "Number three"),
        "bho": ("तीन", "teen", "3️⃣", "Number three"),
        "bn": ("তিন", "tin", "3️⃣", "Number three"),
        "mr": ("तीन", "teen", "3️⃣", "Number three"),
        "ta": ("மூன்று", "moondru", "3️⃣", "Number three"),
    },
}

# Full-sentence curated translations for popular classroom topics
CURATED_LESSONS: Dict[str, Dict[str, Tuple[str, str, str]]] = {
    "water": {
        "hi": (
            "सूरज नदी और तालाब के पानी को गरम करता है। पानी भाप बनकर ऊपर उड़ता है, बादल बनाता है और बारिश बनकर धरती पर लौट आता है जिससे पौधे बढ़ते हैं।",
            "Sooraj nadi aur taalaab ke paani ko garam karta hai. Paani bhaap bankar oopar udta hai, baadal banaata hai aur baarish bankar dharti par laut aata hai jisse paudhe badhte hain.",
            "Ask children to spot a puddle after rain and watch it shrink in the sunny morning!",
        ),
        "sat": (
            "ᱥᱤᱧ ᱪᱟᱸᱫᱚ ᱜᱟᱰᱟ ᱟᱨ ᱯᱩᱠᱷᱨᱤ ᱨᱮᱭᱟᱜ ᱫᱟᱜ ᱮ ᱞᱚᱞᱚᱭᱟ। ᱫᱟᱜ ᱫᱚ ᱵᱷᱟᱯ ᱵᱮᱱᱟᱣ ᱠᱟᱛᱮ ᱨᱤᱢᱤᱞ ᱛᱮ ᱨᱟᱠᱟᱵ-ᱟ ᱟᱨ ᱡᱟᱹᱯᱩᱫ ᱞᱮᱠᱟᱛᱮ ᱫᱷᱟᱹᱨᱛᱤ ᱛᱮ ᱧᱩᱨᱩᱜ-ᱟ।",
            "Sinj chando gada ar pukhri reyag daag e loloya. Daag do bhap benaw kate rimil te rakab-a ar japud lekate dharti te njurug-a.",
            "Connect 'rimil' (cloud) and 'japud' (rain) to monsoon sowing songs familiar to Santhali families.",
        ),
        "unr": (
            "सिंगि गड़ा अःर बंडि रेयाः दाः के लोलोयअ। दाः भप ते रिमिल बनअः, ओड़ोः गमा ते ओते रे अड़गुना अःर दरु को हरअः।",
            "Singi gada ahr bandi reyah daah ke loloya. Daah bhap te rimil banah, odoh gama te ote re adguna ahr daru ko harah.",
            "Relate the water cycle to local village ponds (bandi) and paddy fields.",
        ),
        "bho": (
            "सूरुज नदी आ पोखरा के पानी के गरम करेला। पानी भाप बनके ऊपर उड़ेला, बदरी बनेला आ बरखा बनके धरती पर गिर के पौधन के बढ़ावेला।",
            "Sooruj nadi aa pokhra ke paani ke garam karela. Paani bhaap banke oopar udela, badari banela aa barkha banke dharti par gir ke paudhan ke badhaawela.",
            "Use familiar words like 'pokhra' (pond) and 'barkha' (rain) so children picture their own village!",
        ),
        "bn": (
            "সূর্য নদী আর পুকুরের জল গরম করে। জল বাষ্প হয়ে উপরে ওঠে, মেঘ তৈরি করে আর বৃষ্টি হয়ে নেমে এসে গাছপালাকে বড় করে।",
            "Shurjo nodi aar pukurer jol gorom kore. Jol baashpo hoye upore othe, megh toiri kore aar brishti hoye neme eshe gaachhpalake boro kore.",
            "Hum a playful Tagore rain rhyme after reading this aloud to keep young learners smiling!",
        ),
        "mr": (
            "सूर्य नदी आणि तलावाचे पाणी गरम करतो। पाणी वाफ होऊन वर जाते, ढग बनते आणि पाऊस होऊन पुन्हा जमिनीवर येते ज्यामुळे रोपे वाढतात।",
            "Surya nadi aani talavache paani garam karto. Paani vaaph hoon var jaate, dhag bante aani paaus hoon punha jaminivar yete jyamule rope vadhtat.",
            "Let kids clap softly on the table like raindrops ('tip-tip paaus') while saying the word 'ढग' (dhag).",
        ),
        "ta": (
            "சூரியன் ஆறு மற்றும் குளத்துத் தண்ணீரைச் சூடாக்குகிறது। நீர் ஆவியாகி மேலே சென்று மேகமாகி, மழையாகப் பெய்து செடிகளை வளர்க்கிறது।",
            "Sooriyan aaru matrum kulathu thanneerai soodaakkugiradhu. Neer aaviyaagi mele sendru megamaagi, mazhaiyaaga peydhu chedigalai valarkkiradhu.",
            "Compare rising vapor to steam rising from hot rice or idli pot in the kitchen!",
        ),
    },
    "mango": {
        "hi": (
            "आम पीला और मीठा होता है। सेब लाल और कुरकुरा होता है। अमरूद हरा और सेहतमंद होता है।",
            "Aam peela aur meetha hota hai. Seb laal aur kurkura hota hai. Amrood hara aur sehatmand hota hai.",
            "Show real fruits or draw colorful circles on the board so Nursery kids match color + fruit!",
        ),
        "sat": (
            "ᱩᱞ ᱫᱚ ᱥᱟᱥᱟᱝ ᱟᱨ ᱦᱮᱲᱮᱢ ᱜᱮᱭᱟ। ᱥᱮᱣ ᱫᱚ ᱟᱨᱟᱜ ᱟᱨ ᱥᱤᱵᱤᱞ ᱜᱮᱭᱟ। ᱟᱢᱨᱩᱫ ᱫᱚ ᱦᱟᱹᱨᱭᱟᱹᱲ ᱟᱨ ᱵᱩᱜᱤ ᱜᱮᱭᱟ।",
            "Ul do sasang ar herem geya. Sew do aarag ar sibil geya. Amrud do haryar ar bugi geya.",
            "Kids love touching yellow, red, and green leaves/objects while saying 'sasang', 'aarag', and 'haryar'.",
        ),
        "unr": (
            "उलि ससङ ओड़ोः सिबिल मिया। सेब अरअः मिया। अमरूद हरियअः ओड़ोः बुगि मिया।",
            "Uli sasang odoh sibil miya. Seb arah miya. Amrood hariyah odoh bugi miya.",
            "Let children clap once when they name a fruit they ate at home this week!",
        ),
        "bho": (
            "आम पियर आ मीठ होला। सेव लाल आ कुरकुरा होला। अमरूद हरियर आ ताकत देवे वाला होला।",
            "Aam piyar aa meeth hola. Sev laal aa kurkura hola. Amrood hariyar aa taakat deve wala hola.",
            "Ask which fruit comes in summer — everyone shouts 'Aam!' with a huge grin.",
        ),
        "bn": (
            "আম হলুদ আর মিষ্টি। আপেল লাল আর মচমচে। পেয়ারা সবুজ আর খুব উপকারী।",
            "Aam holud aar mishti. Aapel laal aar mochmoche. Peyaara shobuj aar khub upokari.",
            "Sing the color words with rhythm: holud-aam, laal-aapel, shobuj-peyaara!",
        ),
        "mr": (
            "आंबा पिवळा आणि गोड असतो। सफरचंद लाल आणि कुरकुरीत असते। पेरू हिरवा आणि आरोग्यदायी असतो।",
            "Aamba pivla aani god asto. Sapharchand laal aani kurkurit aste. Peru hirva aani aarogyadaayi asto.",
            "Mention juicy Ratnagiri/local mangoes so Marathi kids immediately feel excited!",
        ),
        "ta": (
            "மாம்பழம் மஞ்சள் நிறம் மற்றும் இனிப்பானது। ஆப்பிள் சிவப்பு மற்றும் மொறுமொறுப்பானது। கொய்யா பச்சை மற்றும் ஆரோக்கியமானது।",
            "Maambazham manjal niram matrum inippaanadhu. Aappil sivappu matrum morumoruppaanadhu. Koyya pachai matrum aarokkiyamaanadhu.",
            "Play a quick color-point game: teacher says 'manjal', kids point to something yellow!",
        ),
    },
    "plant": {
        "hi": (
            "जड़ें मिट्टी से पानी पीती हैं। तना पौधे को सीधा रखता है। पत्तियाँ धूप से खाना बनाती हैं और फूल नए बीज बनाते हैं।",
            "Jaden mitti se paani peeti hain. Tana paudhe ko seedha rakhta hai. Pattiyaan dhoop se khaana banaati hain aur phool naye beej banaate hain.",
            "Bring one small marigold or tulsi twig to show roots, stem, leaves, and flower live.",
        ),
        "sat": (
            "ᱨᱮᱦᱮᱫ ᱫᱚ ᱦᱟᱥᱟ ᱠᱷᱚᱱ ᱫᱟᱜ ᱮ ᱧᱩᱭᱟ। ᱰᱟᱹᱨ ᱫᱚ ᱫᱟᱨᱮ ᱥᱚᱡᱷᱮ ᱫᱚᱦᱚᱭᱟ। ᱥᱟᱠᱟᱢ ᱫᱚ ᱥᱤᱛᱩᱝ ᱛᱮ ᱡᱚᱢᱟᱜ ᱮ ᱵᱮᱱᱟᱣᱟ।",
            "Rehed do hasa khon daag e njuya. Dar do daare sojhe dohoya. Sakam do situng te jomag e benawa.",
            "Santhali children deeply appreciate nature — take a 2-minute walk outside to greet a tree!",
        ),
        "unr": (
            "रेदे हसअः ते दाः नुयअ। दण्टि दरु के सोझे दोहोयअ। सकम सिंगि-तते जों-अः बनअः ओड़ोः बा नअः बीजि बनअः।",
            "Rede hasah te daah nuya. Danti daru ke sojhe dohoya. Sakam singi-tate jon-ah banah odoh baa nah beeji banah.",
            "Call the green leaf the plant's 'little kitchen' — kids remember it forever!",
        ),
        "bho": (
            "जड़ि माटी से पानी पियेला। डंठल पौधा के सोझ राखेला। पत्ता घाम में खाना बनावेला आ फूल नया बीया बनावेला।",
            "Jadi maati se paani piyela. Danthal paudha ke sojh rakhela. Patta ghaam mein khaana banawela aa phool naya beeya banawela.",
            "Compare roots to straws drinking cool water from the soil.",
        ),
        "bn": (
            "শিকড় মাটি থেকে জল খায়। কাণ্ড গাছকে সোজা রাখে। পাতা রোদের আলোয় খাবার বানায় আর ফুল নতুন বীজ তৈরি করে।",
            "Shikor maati theke jol khay. Kando gaachhke shoja raakhe. Paata roder aaloy khaabar banay aar phul notun beej toiri kore.",
            "Let kids pretend to be growing seeds stretching their hands toward the sun!",
        ),
        "mr": (
            "मुळे मातीतून पाणी पितात। खोड रोपट्याला सरळ उभे ठेवते। पाने सूर्यप्रकाशात अन्न तयार करतात आणि फुले नवीन बिया बनवतात।",
            "Mule maatitoon paani pitat. Khod roptyala saral ubhe thevte. Paane suryaprakashaat anna tayaar kartat aani phule naveen biya banavtat.",
            "Plant one soaked moong bean in a cotton cup and watch its 'मूळ' (root) sprout!",
        ),
        "ta": (
            "வேர்கள் மண்ணிலிருந்து தண்ணீரைக் குடிக்கின்றன। தண்டு செடியை நேராக நிறுத்துகிறது। இலைகள் சூரிய ஒளியில் உணவு தயாரிக்கின்றன।",
            "Vergal mannilirundhu thanneerai kudikkindrana. Thandu chediyai neraaga niruthugiradhu. Ilaigal sooriya oliyil unavu thayarikkindrana.",
            "Act it out: toes are roots, body is stem, raised hands are happy green leaves!",
        ),
    },
    "count": {
        "hi": (
            "एक सूरज आसमान में चमकता है। दो चिड़ियाँ पेड़ पर गाती हैं। तीन फूल बगीचे में खिलते हैं। चार मछलियाँ तालाब में तैरती हैं। पाँच दोस्त साथ खेलते हैं।",
            "Ek sooraj aasmaan mein chamakta hai. Do chidiyaan ped par gaati hain. Teen phool bageeche mein khilte hain. Chaar machhliyaan taalaab mein tairti hain. Paanch dost saath khelte hain.",
            "Count on fingers together — 1, 2, 3, 4, 5 — and end with a joyful high-five!",
        ),
        "sat": (
            "ᱢᱤᱫ ᱥᱤᱧ ᱪᱟᱸᱫᱚ ᱥᱮᱨᱢᱟ ᱨᱮ ᱡᱷᱚᱞᱚᱠ-ᱟ। ᱵᱟᱨ ᱪᱮᱬᱮ ᱫᱟᱨᱮ ᱨᱮ ᱠᱤᱱ ᱥᱮᱨᱮᱧ-ᱟ। ᱯᱮ ᱵᱟᱦᱟ ᱵᱟᱜᱟᱱ ᱨᱮ ᱯᱷᱩᱴᱟᱹᱣ-ᱟ। ᱯᱩᱱ ᱦᱟᱹᱠᱩ ᱯᱩᱠᱷᱨᱤ ᱨᱮ ᱠᱚ ᱯᱟᱭᱨᱟᱜ-ᱟ। ᱢᱚᱬᱮ ᱜᱟᱛᱮ ᱢᱤᱫ ᱥᱟᱶ ᱠᱚ ᱮᱱᱮᱡ-ᱟ।",
            "Mid sinj chando serma re jholok-a. Bar chene daare re kin serenj-a. Pe baha bagan re phutaw-a. Pun haku pukhri re ko payrag-a. Mone gate mid saw ko enej-a.",
            "Use small pebbles or tamarind seeds so children touch and count mid, bar, pe, pun, mone.",
        ),
        "unr": (
            "मियाद सिंगि सिरमा रे जिलिकिया। बरिया चेड़े दरु रे किः सेरेञा। अपिया बा बगीचा रे फुटाः। उपुनिया हकु बंडि रे को ओयारया। मोड़े जोगी मियाद लोः को खेलया।",
            "Miyad singi sirma re jilikiya. Bariya chede daru re kih serenja. Apiya baa bageecha re phutah. Upuniya haku bandi re ko oyarya. Mode jogi miyad loh ko khelya.",
            "Sing the numbers with clapping beats to make KG counting unforgettable!",
        ),
        "bho": (
            "एक सूरुज आसमान में चमकेला। दू चिरई गाछ पर गावेली। तीन फूल बगीचा में खिलेला। चार मछरी पोखरा में तइरेली। पाँच संगी साथे खेलेलें।",
            "Ek sooruj aasmaan mein chamkela. Doo chirai gaachh par gaaweli. Teen phool bageecha mein khilela. Chaar machhari pokhra mein taireli. Paanch sangi saathe khelelein.",
            "Jump once for 1, clap twice for 2, wave three times for 3 — full classroom joy!",
        ),
        "bn": (
            "একটি সূর্য আকাশে হাসে। দুটি পাখি গাছে গান গায়। তিনটি ফুল বাগানে ফোটে। চারটি মাছ পুকুরে সাঁতার কাটে। পাঁচটি বন্ধু একসাথে খেলে।",
            "Ekti shurjo aakashe haashe. Duti pakhi gaachhe gaan gay. Tinti phul bagane phote. Chaarti maachh pukure shaataar kaate. Paanchti bondhu ekshaathe khele.",
            "Trace numbers 1 to 5 in the air with happy big loops!",
        ),
        "mr": (
            "एक सूर्य आकाशात चमकतो। दोन पक्षी झाडावर गातात। तीन फुले बागेत फुलतात। चार मासे तलावात पोहतात। पाच मित्र एकत्र खेळतात।",
            "Ek surya aakaashaat chamakto. Don pakshi jhaadavar gaataat. Teen phule baaget phultaath. Chaar maase talavaat pohtaath. Paach mitra ekatra kheltaat.",
            "Count classmates' raised hands up to five and celebrate every child!",
        ),
        "ta": (
            "ஒரு சூரியன் வானத்தில் ஒளிர்கிறது। இரண்டு பறவைகள் மரத்தில் பாடுகின்றன। மூன்று மலர்கள் தோட்டத்தில் பூக்கின்றன। நான்கு மீன்கள் குளத்தில் நீந்துகின்றன। ஐந்து நண்பர்கள் சேர்ந்து விளையாடுகிறார்கள்।",
            "Oru sooriyan vaanathil olirgiradhu. Irandu paravaigal marathil paadugindrana. Moondru malargal thottathil pookkindrana. Naangu meengal kulathil neendhugindrana. Aindhu nanbargal serndhu vilaiyaadugiraargal.",
            "Have 5 kids stand up one by one as the class counts ondru, irandu, moondru, naangu, aindhu!",
        ),
    },
    "hands": {
        "hi": (
            "खाना खाने से पहले और खेलने के बाद साबुन से हाथ धोएँ। मज़बूत और स्वस्थ रहने के लिए रोज़ सुबह-रात दाँत ब्रश करें।",
            "Khaana khaane se pehle aur khelne ke baad saabun se haath dhoyen. Mazboot aur swasth rehne ke liye roz subah-raat daant brush karen.",
            "Practice the 20-second bubble-rub handwash song right before lunch break!",
        ),
        "sat": (
            "ᱡᱚᱢ ᱞᱟᱦᱟ ᱟᱨ ᱮᱱᱮᱡ ᱛᱟᱭᱚᱢ ᱥᱟᱵᱚᱱ ᱛᱮ ᱛᱤ ᱟᱹᱨᱩᱵ ᱯᱮ। ᱫᱤᱱᱟᱹᱢ ᱥᱮᱛᱟᱜ ᱟᱨ ᱧᱤᱸᱫᱟᱹ ᱰᱟᱴᱟ ᱥᱟᱯᱷᱟᱭ ᱯᱮ।",
            "Jom laha ar enej tayom sabon te ti arub pe. Dinam setag ar njinda data saphay pe.",
            "Pretend to make giant soapy bubbles together while reciting the habit rhyme.",
        ),
        "unr": (
            "जोम लहा अःर खेल तयोम साबुन ते तिइ अड़ुबे पे। दिन-भर बुगि ते तइन लागीद सेतः अःर अयुब दता सफा पे।",
            "Jom laha ahr khel tayom sabun te tii adube pe. Din-bhar bugi te tain laageed setah ahr ayub data safa pe.",
            "Reward clean hands with a shiny golden star sticker on the board!",
        ),
        "bho": (
            "खाना खाए से पहिले आ खेल के बाद साबुन से हाथ धोईं। तंदुरुस्त रहे खातिर रोज़ सबेरे-राति दाँत माँजीं।",
            "Khaana khaaye se pahile aa khel ke baad saabun se haath dhoin. Tandurust rahe khaatir roz sabere-raati daant maanjin.",
            "Kids love miming scrubbing fingers, thumbs, and wrists to a clapping beat.",
        ),
        "bn": (
            "খাওয়ার আগে এবং খেলার পরে সাবান দিয়ে হাত ধোও। সুস্থ ও শক্তিশালী থাকতে প্রতিদিন সকাল-রাতে দাঁত ব্রাশ করো।",
            "Khaawar aage ebong khelaar pore saaban diye haat dhoo. Shustho o shoktishaali thakte protidin shokaal-raate daant brush koro.",
            "Sing 'shukno haat, bheja haat, phnaa-phnaa saaban!' as a cheerful transition cue.",
        ),
        "mr": (
            "जेवण्यापूर्वी आणि खेळल्यानंतर साबणाने हात धुवा। निरोगी आणि मजबूत राहण्यासाठी रोज सकाळी व रात्री दात घासा।",
            "Jevnyapoorvi aani khellyanantar saabnaane haat dhuva. Nirogi aani majboot rahnyasathi roz sakaali va raatri daat ghaasa.",
            "Ask children to show their sparkling clean fingernails after washing!",
        ),
        "ta": (
            "சாப்பிடுவதற்கு முன்பும் விளையாடிய பிறகும் சோப்பு போட்டு கை கழுவுங்கள்। ஆரோக்கியமாக இருக்க தினமும் காலை, இரவு பல் துலக்குங்கள்।",
            "Saappiduvadharku munbum vilaiyaadiya piragum soppu pottu kai kazhuvungal. Aarokkiyamaaga irukka dhinamum kaalai, iravu pal thulakkungal.",
            "Make it a game: rub palms, back of hands, thumbs, and wrists for a full smiley song!",
        ),
    },
    "solar": {
        "hi": (
            "धरती हर साल एक बार सूरज के चारों ओर घूमती है। चाँद सूरज की रोशनी चमकाकर रात में चमकता है। धरती के अपने अक्ष पर घूमने से दिन और रात होते हैं।",
            "Dharti har saal ek baar sooraj ke chaaron or ghoomti hai. Chaand sooraj ki roshni chamkaakar raat mein chamakta hai. Dharti ke apne aksh par ghoomne se din aur raat hote hain.",
            "Use one orange (Earth) and a torch (Sun) in a dim corner to show day & night magically!",
        ),
        "sat": (
            "ᱫᱷᱟᱹᱨᱛᱤ ᱫᱚ ᱥᱮᱨᱢᱟ ᱨᱮ ᱢᱤᱫ ᱫᱷᱟᱣ ᱥᱤᱧ ᱪᱟᱸᱫᱚ ᱵᱮᱲᱦᱟᱭ ᱛᱮ ᱟᱹᱪᱩᱨᱚᱜ-ᱟ। ᱧᱤᱸᱫᱟᱹ ᱪᱟᱸᱫᱚ ᱫᱚ ᱥᱤᱧ ᱪᱟᱸᱫᱚ ᱨᱮᱭᱟᱜ ᱢᱟᱨᱥᱟᱞ ᱛᱮ ᱡᱷᱚᱞᱚᱠ-ᱟ।",
            "Dharti do serma re mid dhaw sinj chando berhay te achurog-a. Njinda chando do sinj chando reyag marsal te jholok-a.",
            "Let two students act as Sun and Earth spinning happily in a circle.",
        ),
        "unr": (
            "ओते-दिसुम साल रे मियाद धाव सिंगि बियुर ते अचुरना। चंदु सिंगि मर्सल ते अयुब रे जिलिकिया।",
            "Ote-disum saal re miyad dhaw singi biyur te achurna. Chandu singi marsal te ayub re jilikiya.",
            "Compare a spinning top (lattu) to how our Earth spins every day.",
        ),
        "bho": (
            "धरती हर साल एक बेर सूरुज के चारो ओर घूमेली। चान सूरुज के रोशनी से राति में चमकेला। धरती के अपना धुरी पर घूमे से दिन आ राति होला।",
            "Dharti har saal ek ber sooruj ke chaaro or ghoomeli. Chaan sooruj ke roshni se raati mein chamkela. Dharti ke apna dhuri par ghoome se din aa raati hola.",
            "Spin a ball slowly to show the sunny daytime side and sleepy nighttime side.",
        ),
        "bn": (
            "পৃথিবী প্রতি বছর একবার সূর্যের চারপাশে ঘোরে। চাঁদ সূর্যের আলো প্রতিফলিত করে রাতে জ্বলজ্বল করে। পৃথিবী নিজের অক্ষে ঘোরে বলেই দিন ও রাত হয়।",
            "Prithibi proti bochor ekbar shurjer chaarpaashe ghore. Chaand shurjer aalo protipholito kore raate joljol kore. Prithibi nijer okkhe ghore bolei din o raat hoy.",
            "Draw a big smiling Sun and tiny spinning Earth with chalk right on the classroom floor!",
        ),
        "mr": (
            "पृथ्वी दरवर्षी एकदा सूर्याभोवती फिरते। चंद्र सूर्याचा प्रकाश परावर्तित करून रात्री चमकतो। पृथ्वी स्वतःभोवती फिरते म्हणून दिवस आणि रात्र होतात।",
            "Prithvi darvarshi ekda suryabhovati phirte. Chandra suryacha prakaash paravartit karoon raatri chamakto. Prithvi swatahbhovati phirte mhanun divas aani raatra hotat.",
            "Try the classic spinning globe/ball demo — Class 5 kids LOVE seeing their town enter sunset!",
        ),
        "ta": (
            "பூமி ஆண்டுக்கு ஒருமுறை சூரியனைச் சுற்றி வருகிறது। நிலா சூரிய ஒளியைப் பிரதிபலித்து இரவில் ஒளிர்கிறது। பூமி தன்னைத்தானே சுற்றுவதால் பகலும் இரவும் ஏற்படுகின்றன।",
            "Boomi aandukku orumurai sooriyanai sutri varugiradhu. Nila sooriya oliyai prathibalithu iravil olirgiradhu. Boomi thannaiththaane sutruvadhaal pagalum iravum erpadugindrana.",
            "Remind students that even while we sleep peacefully, Earth gently spins toward morning!",
        ),
    },
}

COLOR_THEMES = ["amber", "coral", "mint", "sky", "violet", "peach"]

GREETING_PREFIX = {
    "hi": "बच्चों, आज का मज़ेदार पाठ:",
    "sat": "ᱜᱤᱫᱽᱨᱟᱹ ᱠᱚ, ᱛᱮᱦᱮᱧᱟᱜ ᱨᱟᱹᱥᱠᱟᱹ ᱯᱟᱲᱦᱟᱣ:",
    "unr": "होनको, तिसिङाः रसिअः पाठ:",
    "bho": "बच्चन, आज के मज़ेदार पाठ:",
    "bn": "ছোট্ট বন্ধুরা, আজকের মজার পাঠ:",
    "mr": "मुलांनो, आजचा मजेशीर धडा:",
    "ta": "குழந்தைகளே, இன்றைய சுவாரசியமான பாடம்:",
}


def _detect_topic_key(text: str) -> str:
    low = text.lower()
    if any(w in low for w in ["water cycle", "vapor", "rain", "cloud", "बारिश", "पानी", "बादल"]):
        return "water"
    if any(w in low for w in ["mango", "apple", "fruit", "color", "guava", "आम", "सेब", "फल"]):
        return "mango"
    if any(w in low for w in ["plant", "root", "stem", "leaf", "leaves", "seed", "पौधा", "जड़"]):
        return "plant"
    if any(w in low for w in ["count", "one sun", "two birds", "three flowers", "1 to 5", "गिनती"]):
        return "count"
    if any(w in low for w in ["hand", "soap", "brush", "teeth", "wash", "clean", "साबुन", "हाथ"]):
        return "hands"
    if any(w in low for w in ["solar", "earth", "moon", "spin", "day and night", "धरती", "चाँद"]):
        return "solar"
    return "general"


def extract_key_words(text: str, target_lang: str, limit: int = 5) -> List[dict]:
    low = text.lower()
    found = []
    for en_word, translations in VOCAB_BANK.items():
        if re.search(rf"\b{re.escape(en_word)}", low):
            item = translations.get(target_lang) or translations["hi"]
            found.append(
                {
                    "english": en_word.title(),
                    "native": item[0],
                    "transliteration": item[1],
                    "emoji": item[2],
                    "meaning": item[3],
                }
            )
        if len(found) >= limit:
            break
    if not found:
        defaults = ["sun", "water", "plant", "friend", "book"]
        for en_word in defaults[:limit]:
            item = VOCAB_BANK[en_word].get(target_lang) or VOCAB_BANK[en_word]["hi"]
            found.append(
                {
                    "english": en_word.title(),
                    "native": item[0],
                    "transliteration": item[1],
                    "emoji": item[2],
                    "meaning": item[3],
                }
            )
    return found


def local_translate(
    text: str, source_language: str, target_language: str, grade_level: str
) -> dict:
    lang_info = LANGUAGE_MAP.get(target_language, LANGUAGE_MAP["hi"])
    topic_key = _detect_topic_key(text)
    key_words = extract_key_words(text, target_language, limit=5)

    if topic_key in CURATED_LESSONS and target_language in CURATED_LESSONS[topic_key]:
        translated, translit, note = CURATED_LESSONS[topic_key][target_language]
    else:
        # Build a warm word-enriched vernacular adaptation for any custom sentence
        prefix = GREETING_PREFIX.get(target_language, GREETING_PREFIX["hi"])
        glossary_line = " • ".join(f"{w['emoji']} {w['native']} ({w['english']})" for w in key_words[:4])
        translated = (
            f"{prefix} {text.strip()}\n\n"
            f"✨ मुख्य शब्द ({lang_info['native_name']}): {glossary_line}"
        )
        translit = " • ".join(f"{w['transliteration']} = {w['english']}" for w in key_words[:4])
        note = (
            f"Offline Smart Mode active for {lang_info['name']} ({grade_level}). "
            "Add a free GEMINI_API_KEY in .env for full fluent neural translation via Gemini Helium!"
        )

    return {
        "translated_text": translated,
        "transliteration": translit,
        "cultural_note": note,
        "key_words": key_words,
        "provider": "local-smart",
    }


def _story_age_suffix(grade_level: str) -> str:
    if grade_level in ("Nursery", "KG"):
        return "Clap twice and say it with a big smile! 👏😊"
    if grade_level in ("Class 1", "Class 2"):
        return "Tell this tiny story to a friend or your family tonight! 🌟"
    return "Try explaining this idea to a younger sibling using one home example! 🚀"


def local_simplify(
    topic: str, grade_level: str, target_language: str, flashcard_count: int = 4
) -> dict:
    lang_info = LANGUAGE_MAP.get(target_language, LANGUAGE_MAP["hi"])
    topic_key = _detect_topic_key(topic)
    key_words = extract_key_words(topic, target_language, limit=max(4, flashcard_count))

    story_bank = {
        "water": {
            "title": f"Little Droplet's Sky Adventure ({lang_info['native_name']})",
            "en": (
                "Once upon a sunny morning, tiny droplet Boond was resting in a village pond. "
                "The warm Sun tickled Boond gently! She turned light as a feather and floated up "
                "to join her puffy cloud friends. Soon the cloud grew heavy with giggling droplets "
                "and showered cool rain over mango trees and green fields. Boond cheered, "
                "'Yay! We helped the plants drink and grow!'"
            ),
            "moral": "Every tiny drop of water is precious — let us save water and respect rain!",
            "examples": [
                "Steam rising from a warm cooking pot or hot cup of milk is like evaporation.",
                "Tiny water droplets sitting on a cool steel plate show condensation (clouds!).",
                "Rainwater filling village ponds and soaking fields brings the cycle back home.",
            ],
            "cards": ["water", "sun", "cloud", "rain", "river", "plant"],
        },
        "mango": {
            "title": f"The Rainbow Fruit Basket ({lang_info['native_name']})",
            "en": (
                "On market day, little Meera opened her bamboo basket. Inside sat a bright yellow mango "
                "shining like the sun, a crunchy red apple waving hello, and a fresh green guava smelling "
                "sweet! Each fruit brought a happy color and a superpower to help children run, jump, "
                "and learn with sparkling eyes."
            ),
            "moral": "Colorful fruits keep our bodies strong and our smiles bright!",
            "examples": [
                "Look at your lunch plate and count how many colors you can see.",
                "Wash every fruit cleanly with water before taking a big crunchy bite.",
                "Point to yellow, red, and green things right inside your classroom.",
            ],
            "cards": ["mango", "apple", "flower", "sun", "tree", "smile"],
        },
        "plant": {
            "title": f"Munna the Brave Little Sprout ({lang_info['native_name']})",
            "en": (
                "Deep inside cozy brown soil slept a tiny seed named Munna. One rainy morning, Munna "
                "stretched tiny roots downward to sip cool water. Then a strong green stem peeked out "
                "to greet the Sun! Two happy leaves opened wide like solar kitchens, cooking yummy food. "
                "Soon a bright smiling flower blossomed and thanked the rain and sun."
            ),
            "moral": "Plants are living friends — water them daily and never pluck leaves needlessly.",
            "examples": [
                "Check a potted tulsi or flower plant near your house to spot its stem and leaves.",
                "Put a wet bean on cotton in a cup and watch roots appear in 3 days!",
                "Big shady trees near school give us cool breeze and fresh air.",
            ],
            "cards": ["plant", "root", "leaf", "flower", "sun", "water"],
        },
        "count": {
            "title": f"Five Happy Friends in the Garden ({lang_info['native_name']})",
            "en": (
                "Early in the morning, ONE golden Sun woke up the garden. TWO cheerful birds began singing "
                "on a neem branch. THREE colorful flowers stretched their petals open. In the sparkling pond, "
                "FOUR shiny fish zoomed in circles. And FIVE laughing friends arrived to count together!"
            ),
            "moral": "Numbers live everywhere around us — counting makes learning a happy game!",
            "examples": [
                "Count the five fingers on one hand while hopping gently.",
                "Count 1 to 5 steps from the classroom door to your seat.",
                "Share 3 pencils or 4 pebbles with your desk partner and count again.",
            ],
            "cards": ["one", "two", "three", "bird", "fish", "friend"],
        },
        "hands": {
            "title": f"Captain Bubble vs. Tiny Germs ({lang_info['native_name']})",
            "en": (
                "After a fun game of tag in the playground, Raju noticed invisible mischievous germs "
                "hiding on his palms. Whoosh! Enter Captain Bubble with foamy soap and cool water! "
                "Together they swirled, scrubbed between every finger, and rinsed the germs away. "
                "Raju's hands sparkled clean, ready for a yummy meal!"
            ),
            "moral": "Clean hands and shiny teeth keep us healthy and ready to play every day!",
            "examples": [
                "Always rub palms, thumbs, and nails with soap for 20 happy seconds before eating.",
                "Brush teeth every morning after waking up and every night before sleeping.",
                "Use a clean napkin after washing your hands.",
            ],
            "cards": ["hands", "soap", "water", "smile", "friend", "star"],
        },
        "solar": {
            "title": f"Our Spinning Blue Home ({lang_info['native_name']})",
            "en": (
                "Imagine our Earth as a joyful blue-and-green marble dancing gently around the bright Sun! "
                "As Earth spins like a top, the side facing the Sun wakes up to warm morning light, while "
                "the other side curls up for peaceful night. Up above, the Moon smiles gently using "
                "borrowed sunlight like a silver mirror."
            ),
            "moral": "Earth is our one special home — let us care for its water, air, and trees!",
            "examples": [
                "Point a torch at a ball and spin it slowly to see day turn into night.",
                "Notice how shadows look long in the morning and short at noon.",
                "Watch the Moon's shape change from a thin crescent to a bright full circle.",
            ],
            "cards": ["earth", "sun", "moon", "star", "cloud", "tree"],
        },
    }

    pack = story_bank.get(topic_key)
    if pack:
        native_intro = local_translate(topic, "en", target_language, grade_level)["translated_text"]
        story_native = f"{native_intro}\n\n📖 {pack['en']}\n\n{_story_age_suffix(grade_level)}"
        title = pack["title"]
        story_en = pack["en"]
        moral = pack["moral"]
        examples = pack["examples"]
        card_keys = pack["cards"][:flashcard_count]
    else:
        native_intro = local_translate(topic, "en", target_language, grade_level)["translated_text"]
        title = f"Story Time: {topic[:42]} ({lang_info['native_name']})"
        story_en = (
            f"Today our curious friends explored '{topic}'! They asked smart questions, observed "
            f"things right outside their school gate, and cheered every time they discovered something new."
        )
        story_native = f"{native_intro}\n\n📖 {story_en}\n\n{_story_age_suffix(grade_level)}"
        moral = "Curiosity and asking 'why?' turns every lesson into an exciting adventure!"
        examples = [
            f"Spot one example of '{topic[:32]}' at home or on your walk to school.",
            f"Draw a colorful picture showing what '{topic[:32]}' looks like to you.",
            "Say the new mother-tongue words aloud three times with your friends!",
        ]
        card_keys = [k for k in VOCAB_BANK.keys()][:flashcard_count]

    flashcards = []
    for idx, key in enumerate(card_keys):
        if key not in VOCAB_BANK:
            continue
        tmap = VOCAB_BANK[key]
        native_word, translit, emoji, meaning = tmap.get(target_language) or tmap["hi"]
        flashcards.append(
            {
                "word_native": native_word,
                "word_english": key.title(),
                "transliteration": translit,
                "simple_meaning": meaning,
                "example_sentence": f"Say aloud: {native_word} ({translit}) — {meaning}.",
                "emoji": emoji,
                "color_theme": COLOR_THEMES[idx % len(COLOR_THEMES)],
            }
        )

    return {
        "title": title,
        "story_text": story_native,
        "story_english": story_en,
        "moral": moral,
        "real_life_examples": examples,
        "flashcards": flashcards,
        "provider": "local-smart",
    }


def local_quiz(
    topic: str, grade_level: str, target_language: str, question_count: int = 4
) -> dict:
    lang_info = LANGUAGE_MAP.get(target_language, LANGUAGE_MAP["hi"])
    topic_key = _detect_topic_key(topic)

    def w(key: str) -> str:
        tmap = VOCAB_BANK[key]
        native, translit, emoji, _ = tmap.get(target_language) or tmap["hi"]
        return f"{emoji} {native} ({translit})"

    if topic_key == "water":
        pool = [
            {
                "id": "q1",
                "emoji": "☀️",
                "question": f"[{lang_info['native_name']}] Who warms water in rivers and ponds to start the water cycle?",
                "question_english": "Who warms water in rivers and ponds?",
                "options": [w("sun"), w("moon"), w("book"), w("fish")],
                "correct_index": 0,
                "explanation": "The warm Sun turns liquid water into light rising vapor!",
            },
            {
                "id": "q2",
                "emoji": "☁️",
                "question": f"[{lang_info['native_name']}] What does rising water vapor form high up in the sky?",
                "question_english": "What does water vapor form in the sky?",
                "options": [w("apple"), w("cloud"), w("root"), w("soap")],
                "correct_index": 1,
                "explanation": "Cooling vapor gathers into soft fluffy clouds!",
            },
            {
                "id": "q3",
                "emoji": "🌧️",
                "question": f"[{lang_info['native_name']}] What falls back from heavy clouds to help plants grow?",
                "question_english": "What falls from clouds?",
                "options": [w("star"), w("book"), w("rain"), w("bird")],
                "correct_index": 2,
                "explanation": "Rain brings fresh water straight back to trees, crops, and ponds!",
            },
            {
                "id": "q4",
                "emoji": "🌱",
                "question": f"[{lang_info['native_name']}] Which living friend gets happy and green after rain?",
                "question_english": "Who grows happily after rain?",
                "options": [w("plant"), w("soap"), w("book"), w("star")],
                "correct_index": 0,
                "explanation": "Plants drink rainwater through their roots and grow tall!",
            },
            {
                "id": "q5",
                "emoji": "🏞️",
                "question": f"[{lang_info['native_name']}] Where does rainwater collect and flow joyfully?",
                "question_english": "Where does rainwater flow?",
                "options": [w("river"), w("moon"), w("mango"), w("apple")],
                "correct_index": 0,
                "explanation": "Rivers and ponds hold fresh rainwater for fish, animals, and farms!",
            },
        ]
    elif topic_key == "mango":
        pool = [
            {
                "id": "q1",
                "emoji": "🥭",
                "question": f"[{lang_info['native_name']}] Which fruit is yellow and sweet?",
                "question_english": "Which fruit is yellow and sweet?",
                "options": [w("mango"), w("cloud"), w("fish"), w("soap")],
                "correct_index": 0,
                "explanation": "Mango is juicy, yellow, and called the king of fruits!",
            },
            {
                "id": "q2",
                "emoji": "🍎",
                "question": f"[{lang_info['native_name']}] Which fruit is red and crunchy?",
                "question_english": "Which fruit is red and crunchy?",
                "options": [w("river"), w("apple"), w("moon"), w("root")],
                "correct_index": 1,
                "explanation": "Apples are crisp, red, and full of healthy energy!",
            },
            {
                "id": "q3",
                "emoji": "🌳",
                "question": f"[{lang_info['native_name']}] Where do tasty fruits grow?",
                "question_english": "Where do fruits grow?",
                "options": [w("tree"), w("book"), w("star"), w("soap")],
                "correct_index": 0,
                "explanation": "Trees and plants give us delicious fruits with sunlight and rain!",
            },
            {
                "id": "q4",
                "emoji": "😊",
                "question": f"[{lang_info['native_name']}] Eating healthy fruits gives us a bright...",
                "question_english": "Fruits give us a bright...",
                "options": [w("cloud"), w("rain"), w("smile"), w("river")],
                "correct_index": 2,
                "explanation": "Healthy snacks keep you strong, active, and smiling!",
            },
        ]
    elif topic_key == "plant":
        pool = [
            {
                "id": "q1",
                "emoji": "🫚",
                "question": f"[{lang_info['native_name']}] Which part drinks water from the soil?",
                "question_english": "Which part drinks water?",
                "options": [w("root"), w("bird"), w("moon"), w("soap")],
                "correct_index": 0,
                "explanation": "Roots sip water like tiny straws under the ground!",
            },
            {
                "id": "q2",
                "emoji": "🍃",
                "question": f"[{lang_info['native_name']}] Which green part cooks food using sunlight?",
                "question_english": "Which part makes food?",
                "options": [w("fish"), w("leaf"), w("cloud"), w("book")],
                "correct_index": 1,
                "explanation": "Leaves are the plant's green solar kitchen!",
            },
            {
                "id": "q3",
                "emoji": "🌸",
                "question": f"[{lang_info['native_name']}] Which colorful part makes seeds for new plants?",
                "question_english": "Which part makes seeds?",
                "options": [w("flower"), w("soap"), w("river"), w("star")],
                "correct_index": 0,
                "explanation": "Pretty flowers turn into fruits and seeds to grow new friends!",
            },
            {
                "id": "q4",
                "emoji": "☀️",
                "question": f"[{lang_info['native_name']}] What bright sky friend helps leaves make food?",
                "question_english": "What helps leaves make food?",
                "options": [w("moon"), w("sun"), w("fish"), w("book")],
                "correct_index": 1,
                "explanation": "Sunlight gives plants energy to cook their green food!",
            },
        ]
    elif topic_key == "hands":
        pool = [
            {
                "id": "q1",
                "emoji": "🧼",
                "question": f"[{lang_info['native_name']}] What should we use with water to wash away germs?",
                "question_english": "What washes away germs?",
                "options": [w("soap"), w("book"), w("star"), w("cloud")],
                "correct_index": 0,
                "explanation": "Soap bubbles trap germs and wash them straight off!",
            },
            {
                "id": "q2",
                "emoji": "🖐️",
                "question": f"[{lang_info['native_name']}] What must we wash before eating and after playing?",
                "question_english": "What should we wash?",
                "options": [w("hands"), w("moon"), w("river"), w("bird")],
                "correct_index": 0,
                "explanation": "Clean hands keep your tummy happy and strong!",
            },
            {
                "id": "q3",
                "emoji": "💧",
                "question": f"[{lang_info['native_name']}] What helps rinse away soap bubbles?",
                "question_english": "What rinses away soap?",
                "options": [w("water"), w("mango"), w("flower"), w("star")],
                "correct_index": 0,
                "explanation": "Clean running water leaves your hands sparkling fresh!",
            },
            {
                "id": "q4",
                "emoji": "😊",
                "question": f"[{lang_info['native_name']}] Healthy habits give every child a big...",
                "question_english": "Healthy habits bring a...",
                "options": [w("cloud"), w("smile"), w("root"), w("fish")],
                "correct_index": 1,
                "explanation": "Staying clean keeps us joyful and ready to learn!",
            },
        ]
    elif topic_key == "solar":
        pool = [
            {
                "id": "q1",
                "emoji": "🌍",
                "question": f"[{lang_info['native_name']}] Which planet spins around the Sun once every year?",
                "question_english": "Which planet orbits the Sun?",
                "options": [w("earth"), w("apple"), w("soap"), w("fish")],
                "correct_index": 0,
                "explanation": "Earth is our spinning blue-green home planet!",
            },
            {
                "id": "q2",
                "emoji": "🌙",
                "question": f"[{lang_info['native_name']}] Which night friend reflects sunlight?",
                "question_english": "Which reflects sunlight at night?",
                "options": [w("mango"), w("moon"), w("leaf"), w("river")],
                "correct_index": 1,
                "explanation": "The Moon shines like a gentle mirror using sunlight!",
            },
            {
                "id": "q3",
                "emoji": "☀️",
                "question": f"[{lang_info['native_name']}] Which bright star gives us warm daytime light?",
                "question_english": "Which star gives daytime light?",
                "options": [w("sun"), w("book"), w("root"), w("bird")],
                "correct_index": 0,
                "explanation": "The Sun warms Earth and helps every plant grow!",
            },
            {
                "id": "q4",
                "emoji": "⭐",
                "question": f"[{lang_info['native_name']}] What twinkles high in the dark night sky?",
                "question_english": "What twinkles at night?",
                "options": [w("star"), w("mango"), w("soap"), w("plant")],
                "correct_index": 0,
                "explanation": "Stars are faraway glowing suns twinkling above us!",
            },
        ]
    else:
        pool = [
            {
                "id": "q1",
                "emoji": "☀️",
                "question": f"[{lang_info['native_name']}] Match the mother-tongue word for 'Sun' ({grade_level}):",
                "question_english": "Which word means Sun?",
                "options": [w("sun"), w("fish"), w("book"), w("soap")],
                "correct_index": 0,
                "explanation": "Great job! That is the mother-tongue word for the bright Sun!",
            },
            {
                "id": "q2",
                "emoji": "💧",
                "question": f"[{lang_info['native_name']}] Which word means cool, clear 'Water'?",
                "question_english": "Which word means Water?",
                "options": [w("bird"), w("water"), w("star"), w("apple")],
                "correct_index": 1,
                "explanation": "Yay! Water helps every plant, animal, and child live!",
            },
            {
                "id": "q3",
                "emoji": "🤝",
                "question": f"[{lang_info['native_name']}] Who shares toys, smiles, and learns with you?",
                "question_english": "Who shares and plays with you?",
                "options": [w("cloud"), w("root"), w("friend"), w("rain")],
                "correct_index": 2,
                "explanation": "A good friend makes school joyful every single day!",
            },
            {
                "id": "q4",
                "emoji": "📘",
                "question": f"[{lang_info['native_name']}] Which word means 'Book' (full of stories)?",
                "question_english": "Which word means Book?",
                "options": [w("book"), w("river"), w("moon"), w("mango")],
                "correct_index": 0,
                "explanation": "Books open magical doors to stories and learning!",
            },
        ]

    return {
        "questions": pool[:question_count],
        "provider": "local-smart",
    }
