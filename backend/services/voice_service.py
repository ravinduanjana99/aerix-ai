import io
import re
import wave
from typing import Optional

import httpx

from core.config import settings

try:
    from google import genai
    from google.genai import types as genai_types
except ImportError:
    genai = None
    genai_types = None

try:
    import edge_tts
except ImportError:
    edge_tts = None

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

# ElevenLabs English Studio Voices (Sarah, George, River)
ELEVENLABS_VOICES = {
    "female": settings.ELEVENLABS_VOICE_ID or "EXAVITQu4vr4xnSDxMaL",
    "male": "JBFqnCBsd6RMkjVDRZzb",
    "warm": "SAz9YHcvj6GT2YYXdXww",
}

# Gemini TTS Voices for Natural Sinhala Speech
GEMINI_TTS_VOICES = {
    "female": "Aoede",
    "male": "Charon",
    "warm": "Kore",
}
GEMINI_TTS_MODELS = ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts")

# Available State-of-the-Art Neural Voices
VOICES = {
    "si": {
        "female": "si-LK-ThiliniNeural",
        "male": "si-LK-SameeraNeural",
    },
    "en": {
        "female": "en-US-AriaNeural",      # Microsoft's flagship conversational expressive voice
        "male": "en-US-GuyNeural",         # Friendly conversational male voice
        "warm": "en-US-JennyNeural",       # Warm natural female voice
    }
}

# ==================================================
# SINHALA PHONETIC LOANWORD & ACRONYM DICTIONARY
# Converts English technical loanwords and acronyms
# into authentic Sri Lankan phonetic pronunciation
# ==================================================
PHONETIC_LOANWORDS = {
    # Brand / System (Pronounced 'Air-ix' -> ඇයිරික්ස්)
    "aerix": "ඇයිරික්ස්",

    # Creator & Engineer (Pronounced natively in Sri Lankan Sinhala with distinct articulation)
    "ravindu anjana": "රවිඳු, අන්ජන",
    "ravindu": "රවිඳු,",
    "anjana": "අන්ජන",
    "engineer": "ඉංජිනේරු",
    "engineers": "ඉංජිනේරුවන්",
    "engineering": "ඉංජිනේරු",
    "fastapi": "ෆාස්ට් ඒ.පී.අයි.",
    "mongodb": "මොන්ගෝ ඩී.බී.",
    "faiss": "ෆෙයිස්",
    "pytorch": "පයිටෝච්",
    "rag": "ආර්.ඒ.ජී.",
    "recruiter": "රිකෲටර්",
    "recruiters": "රිකෲටර්ස්",

    # Common Acronyms
    "api": "ඒ.පී.අයි.",
    "apis": "ඒ.පී.අයි.ස්",
    "ai": "ඒ.අයි.",
    "ui": "යූ.අයි.",
    "ux": "යූ.එක්ස්.",
    "url": "යූ.ආර්.එල්.",
    "urls": "යූ.ආර්.එල්.ස්",
    "pdf": "පී.ඩී.එෆ්.",
    "sim": "සිම්",
    "id": "අයි.ඩී.",
    "html": "එච්.ටී.එම්.එල්.",
    "css": "සී.එස්.එස්.",
    "js": "ජේ.එස්.",
    "sql": "එස්.කිව්.එල්.",
    "os": "ඕ.එස්.",
    "ram": "රැම්",
    "cpu": "සී.පී.යූ.",
    "pc": "පී.සී.",
    "faq": "එෆ්.ඒ.කිව්.",
    "sms": "එස්.එම්.එස්.",
    "gb": "ජී.බී.",
    "mb": "එම්.බී.",
    "kb": "කේ.බී.",
    "mbps": "එම්.බී.පී.එස්.",
    "kbps": "කේ.බී.පී.එස්.",
    "lkr": "රුපියල්",

    # Programming & Tech
    "coding": "කෝඩින්",
    "code": "කෝඩ්",
    "codes": "කෝඩ්ස්",
    "debugging": "ඩීබගින්",
    "debug": "ඩීබග්",
    "bug": "බග්",
    "bugs": "බග්ස්",
    "error": "එරර්",
    "errors": "එරර්ස්",
    "developer": "ඩිවෙලොපර්",
    "developers": "ඩිවෙලොපර්ස්",
    "development": "ඩිවෙලොප්මන්ට්",
    "programming": "ප්‍රෝග්‍රැමින්",
    "program": "ප්‍රෝග්‍රෑම්",
    "programs": "ප්‍රෝග්‍රෑම්ස්",
    "software": "සොෆ්ට්වෙයාර්",
    "hardware": "හාඩ්වෙයාර්",
    "python": "පයිතන්",
    "javascript": "ජාවාස්ක්‍රිප්ට්",
    "java": "ජාවා",
    "react": "රියැක්ට්",
    "angular": "ඇන්ගියුලර්",
    "node": "නෝඩ්",
    "nodejs": "නෝඩ් ජේ.එස්.",
    "git": "ගිට්",
    "github": "ගිට්හබ්",
    "frontend": "ෆ්‍රන්ට් එන්ඩ්",
    "backend": "බැක් එන්ඩ්",
    "fullstack": "ෆුල් ස්ටැක්",
    "database": "ඩේටා බේස්",
    "databases": "ඩේටා බේසස්",
    "server": "සර්වර්",
    "servers": "සර්වර්ස්",
    "cloud": "ක්ලවුඩ්",

    # Computing & Devices
    "computer": "කොම්පියුටර්",
    "computers": "කොම්පියුටර්ස්",
    "laptop": "ලැප්ටොප්",
    "laptops": "ලැප්ටොප්ස්",
    "mobile": "මොබයිල්",
    "phone": "ෆෝන්",
    "phones": "ෆෝන්ස්",
    "android": "ඇන්ඩ්‍රොයිඩ්",
    "ios": "අයි.ඕ.එස්.",
    "windows": "වින්ඩෝස්",
    "linux": "ලිනක්ස්",
    "internet": "ඉන්ටර්නෙට්",
    "wifi": "වයි-ෆයි",
    "wi-fi": "වයි-ෆයි",
    "network": "නෙට්වර්ක්",
    "router": "රවුටරය",
    "routers": "රවුටර්ස්",
    "broadband": "බ්‍රෝඩ්බෑන්ඩ්",
    "package": "පැකේජ්",
    "packages": "පැකේජස්",
    "data": "ඩේටා",
    "speed": "ස්පීඩ්",

    # General Web & Actions
    "app": "ඇප්",
    "apps": "ඇප්ස්",
    "application": "ඇප්ලිකේෂන්",
    "applications": "ඇප්ලිකේෂන්ස්",
    "web": "වෙබ්",
    "website": "වෙබ්සයිට්",
    "websites": "වෙබ්සයිට්ස්",
    "online": "ඔන්ලයින්",
    "offline": "ඕෆ්ලයින්",
    "chat": "චැට්",
    "message": "මැසේජ්",
    "messages": "මැසේජස්",
    "email": "ඊමේල්",
    "gmail": "ජීමේල්",
    "account": "එකවුන්ට්",
    "login": "ලොගින්",
    "logout": "ලොග් අවුට්",
    "password": "පාස්වර්ඩ්",
    "file": "ෆයිල්",
    "files": "ෆයිල්ස්",
    "folder": "ෆෝල්ඩර්",
    "download": "ඩවුන්ලෝඩ්",
    "upload": "අප්ලෝඩ්",
    "install": "ඉන්ස්ටෝල්",
    "update": "අප්ඩේට්",
    "link": "ලින්ක්",
    "links": "ලින්ක්ස්",
    "search": "සර්ච්",
    "test": "ටෙස්ට්",
    "testing": "ටෙස්ටින්",
    "voice": "වොයිස්",
    "assistant": "ඇසිස්ටන්ට්",
    "project": "ප්‍රොජෙක්ට්",
    "system": "සිස්ටම්",
    "model": "මොඩල්",
}


def transliterate_english_loanwords(text: str) -> str:
    """
    Substitutes English loanwords and acronyms with natural Sinhala phonetic equivalents
    so that Sinhala acoustic models pronounce them with native Sri Lankan cadence.
    """
    for eng, sin in PHONETIC_LOANWORDS.items():
        pattern = rf"\b{re.escape(eng)}\b"
        text = re.sub(pattern, sin, text, flags=re.IGNORECASE)
    return text


# ==================================================
# NATURAL DISCOURSE MARKERS & BREATHING PARTICLES
# Injects authentic human breathing pauses into continuous text
# ==================================================
SINHALA_DISCOURSE_MARKERS = [
    "එමෙන්ම", "ඒ නිසා", "නමුත්", "එසේම", "විශේෂයෙන්ම", "උදාහරණයක් ලෙස",
    "ඇත්තටම", "මෙහිදී", "ඒ වගේම", "කෙසේ වෙතත්", "පළමුවෙන්ම", "දෙවනුව",
    "අවසාන වශයෙන්", "මතක තබා ගන්න", "නිසැකවම", "සරලවම කිව්වොත්", "නියමයි"
]

ENGLISH_DISCOURSE_MARKERS = [
    "However", "Therefore", "In addition", "Furthermore", "For example",
    "Actually", "Specifically", "Remember", "First of all", "Simply put",
    "Additionally", "Keep in mind", "Most importantly", "As a result"
]

SINHALA_PARTICLES = {"සඳහා", "මගින්", "වෙත", "ගැන", "අතර", "තුළ", "කර", "වී", "බව", "ලෙස", "විට", "පසු"}
ENGLISH_PARTICLES = {"that", "which", "because", "while", "when", "since", "where", "with", "about", "through"}


def inject_natural_breathing_pauses(text: str, is_sinhala: bool = True) -> str:
    """
    Injects natural breathing pauses (commas) at discourse markers and splits
    long run-on clauses into rhythmic, human-like conversational thought units.
    """
    if is_sinhala:
        for marker in SINHALA_DISCOURSE_MARKERS:
            pattern = rf"(\b{marker}\b)(?!\s*[,.!?։])"
            text = re.sub(pattern, r"\1,", text)
        text = re.sub(r"(\s+)(සහ|හෝ|මෙන්ම)(\s+)", r", \2\3", text)
    else:
        for marker in ENGLISH_DISCOURSE_MARKERS:
            pattern = rf"(\b{marker}\b)(?!\s*[,.!?])"
            text = re.sub(pattern, r"\1,", text, flags=re.IGNORECASE)
        text = re.sub(r"(\s+)(and also|which means|because of this|so that)(\s+)", r", \2\3", text, flags=re.IGNORECASE)

    # Clean double commas and spaces
    text = re.sub(r"\s*,\s*", ", ", text)
    text = re.sub(r",(\s*,)+", ",", text)

    # Split long run-on sentences (> 8 words) at natural syntactic boundaries
    sentences = re.split(r"([.!?։]+)", text)
    processed_sentences = []
    particles = SINHALA_PARTICLES if is_sinhala else ENGLISH_PARTICLES

    for i in range(0, len(sentences), 2):
        sentence = sentences[i].strip()
        sep = sentences[i + 1] if i + 1 < len(sentences) else ""
        if not sentence:
            continue

        clauses = sentence.split(",")
        processed_clauses = []
        for clause in clauses:
            words = clause.strip().split()
            if len(words) > 16:
                mid = len(words) // 2
                best_split = None
                for offset in range(0, max(mid - 2, 1)):
                    for idx in [mid + offset, mid - offset]:
                        if 3 <= idx < len(words) - 2 and words[idx] in particles:
                            best_split = idx + 1
                            break
                    if best_split:
                        break
                if not best_split:
                    best_split = mid
                chunk1 = " ".join(words[:best_split])
                chunk2 = " ".join(words[best_split:])
                processed_clauses.append(f"{chunk1}, {chunk2}")
            else:
                processed_clauses.append(" ".join(words))

        processed_sentences.append(", ".join(processed_clauses) + sep)

    result = " ".join(processed_sentences)
    result = re.sub(r"\s*,\s*", ", ", result)
    result = re.sub(r",(\s*,)+", ",", result)
    result = re.sub(r",\s*\.", ". ", result)
    result = re.sub(r"\s+", " ", result).strip()
    return result


def prepare_text_for_speech(text: str, is_sinhala: bool = True) -> str:
    """
    Refines text specifically for speech synthesis:
    - Transliterates English loanwords into authentic Sinhala phonetics when in Sinhala mode.
    - Injects commas at discourse markers and long run-on clauses for natural human breathing pauses.
    - Ensures every sentence, list item, or paragraph ends with a full stop for breath pauses.
    - Strips code fences, raw markdown syntax, and URLs.
    """
    if not text:
        return ""

    # 1. Strip URLs, markdown links, and email addresses
    t = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", text)
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"\S+@\S+", "", t)

    # 2. Strip Mermaid diagrams, markdown tables, code blocks, inline backticks, and headers
    t = re.sub(r"```mermaid[\s\S]*?```", "", t, flags=re.IGNORECASE)
    t = re.sub(r"^\s*\|.*\|\s*$", "", t, flags=re.MULTILINE)
    code_sub = "කේත කොටසකි." if is_sinhala else "code block."
    t = re.sub(r"```[\s\S]*?```", code_sub, t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    t = re.sub(r"#+\s*", "", t)

    # 3. Strip bold/italics and turn bold section titles into natural pauses
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1, ", t)
    t = re.sub(r"\*([^*]+)\*", r"\1, ", t)

    # 4. Clean numbered list markers (1. , 2. ) and bullet points at line starts
    t = re.sub(r"^\s*(\d+[\.\)]|\-|\*|•)\s*", "", t, flags=re.MULTILINE)

    # 5. Exclude bracketed/parenthetical content and format colons to comma pauses
    t = re.sub(r"\([^)]*\)|\[[^\]]*\]|\{[^}]*\}", " ", t)
    t = re.sub(r"[\(\)\[\]\{\}]", " ", t)
    t = re.sub(r":\s*", ", ", t)

    # 6. Ensure every line or bullet point ends with a full stop for a natural breath pause
    lines = [line.strip() for line in t.split("\n") if line.strip()]
    punctuated_lines = []
    for line in lines:
        if not re.search(r"[.!?։,]$", line):
            line += "."
        punctuated_lines.append(line)
    t = " ".join(punctuated_lines)

    # 7. Inject natural breathing pauses at discourse markers and long run-on clauses
    t = inject_natural_breathing_pauses(t, is_sinhala=is_sinhala)

    # 8. Clean duplicate punctuation and whitespace
    t = re.sub(r"\s*,\s*", ", ", t)
    t = re.sub(r"\s*\.\s*", ". ", t)
    t = re.sub(r",(\s*,)+", ",", t)
    t = re.sub(r"\.(\s*\.)+", ".", t)
    t = re.sub(r",\s*\.", ". ", t)
    t = re.sub(r"\s+", " ", t).strip()

    # 9. Brand & Identity Pronunciation Normalization (AERIX -> Airix in English / ඇයිරික්ස් in Sinhala)
    if is_sinhala:
        t = re.sub(r"\b(aerix|a-e-r-i-x|ඒරික්ස්)\b", "ඇයිරික්ස්", t, flags=re.IGNORECASE)
        t = transliterate_english_loanwords(t)
        # Crystal-clear native Sri Lankan pronunciation for creator's name:
        # Micro-pause and dental nasal 'න්' prevent vowel hiatus slurring and ensure crisp articulation of "රවිඳු, අන්ජන"
        t = re.sub(r"(?:රවිඳු|රවිදු)\s*(?:අංජන|අන්ජන)", "රවිඳු, අන්ජන", t)
        t = re.sub(r"(?<![^\s])(?:රවිඳු|රවිදු)(?!\s*[,.!?])", "රවිඳු,", t)
        t = re.sub(r"(?<![^\s])අංජන(?![^\s])", "අන්ජන", t)
    else:
        # In English, prevent TTS from spelling out all-caps 'A-E-R-I-X'
        t = re.sub(r"\b(aerix|a-e-r-i-x)\b", "Airix", t, flags=re.IGNORECASE)
        # Crystal-clear articulation of creator's name in English:
        # "Rah-vindu, Anjana" gives the authentic open 'Rah' vowel and breathing space between first and last name
        t = re.sub(r"\bravindu\s+anjana\b", "Rah-vindu, Anjana", t, flags=re.IGNORECASE)
        t = re.sub(r"\bravindu\b", "Rah-vindu", t, flags=re.IGNORECASE)
        # If Sinhala script was included in English mode, transliterate phonetically for Aria
        t = re.sub(r"(?:රවිඳු|රවිදු)\s*(?:අංජන|අන්ජන)", "Rah-vindu, Anjana", t)
        t = re.sub(r"(?<![^\s])(?:රවිඳු|රවිදු)", "Rah-vindu", t)
        t = re.sub(r"(?<![^\s])(?:අංජන|අන්ජන)", "Anjana", t)

    # 10. Final punctuation & comma cleanup
    t = re.sub(r"\s*,\s*", ", ", t)
    t = re.sub(r",(\s*,)+", ",", t)
    t = re.sub(r",\s*\.", ". ", t)
    t = re.sub(r"\s+", " ", t).strip()

    return t


def _pcm_to_wav(pcm_bytes: bytes, sample_rate: int = 24000) -> bytes:
    """Wrap raw 16-bit mono PCM audio in a standard WAV container."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


async def synthesize_gemini_tts(text: str, gender: str = "female") -> bytes:
    """Synthesize natural Sinhala speech via Google Gemini TTS."""
    api_key = settings.GEMINI_API_KEY
    if not api_key or genai is None or genai_types is None:
        return b""

    voice_name = GEMINI_TTS_VOICES.get(gender, GEMINI_TTS_VOICES["female"])
    prompt = f"Speak in a warm, natural, conversational Sri Lankan Sinhala voice:\n{text}"
    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

    last_err = None
    for model_id in GEMINI_TTS_MODELS:
        try:
            resp = await client.aio.models.generate_content(
                model=model_id,
                contents=prompt,
                config=genai_types.GenerateContentConfig(
                    response_modalities=["AUDIO"],
                    speech_config=genai_types.SpeechConfig(
                        voice_config=genai_types.VoiceConfig(
                            prebuilt_voice_config=genai_types.PrebuiltVoiceConfig(
                                voice_name=voice_name
                            )
                        )
                    ),
                ),
            )
            candidates = getattr(resp, "candidates", None) or []
            if not candidates or not candidates[0].content or not candidates[0].content.parts:
                continue

            inline_data = candidates[0].content.parts[0].inline_data
            if not inline_data or not inline_data.data:
                continue

            audio_bytes = inline_data.data
            mime_type = (inline_data.mime_type or "").lower()
            if audio_bytes[:4] == b"RIFF" or "wav" in mime_type:
                return audio_bytes
            return _pcm_to_wav(audio_bytes)
        except Exception as err:
            last_err = err
            print(f"[Gemini TTS] {model_id} failed: {err}")
            continue

    if last_err:
        raise last_err
    return b""


async def synthesize_elevenlabs(text: str, voice_id: str) -> bytes:
    """Synthesize English speech via ElevenLabs low-latency API."""
    api_key = settings.ELEVENLABS_API_KEY
    if not api_key:
        return b""

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": text,
        "model_id": settings.ELEVENLABS_MODEL_ID or "eleven_flash_v2_5",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.78,
            "style": 0.2,
            "use_speaker_boost": True,
        },
    }
    params = {"output_format": "mp3_44100_128"}

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(url, headers=headers, json=payload, params=params)
        resp.raise_for_status()
        return resp.content


async def synthesize_speech(
    text: str,
    lang: str = "si",
    gender: str = "female",
    speed: Optional[str] = None
) -> bytes:
    """
    Synthesizes speech using hybrid neural routing:
    - English: ElevenLabs (eleven_flash_v2_5) primary, falling back to Microsoft Neural (edge-tts) -> gTTS.
    - Sinhala: Google Gemini TTS primary, falling back to Microsoft Neural (edge-tts) -> gTTS.
    """
    # Strict language determination:
    # If lang is explicitly requested as English ('en', 'en-US', etc.) -> English voice model.
    # If lang is explicitly requested as Sinhala ('si', 'si-LK') -> Sinhala voice model.
    # Otherwise auto-detect based on Sinhala Unicode script.
    if lang and lang.lower().startswith("en"):
        is_sinhala = False
        lang_key = "en"
    elif lang and lang.lower().startswith("si"):
        is_sinhala = True
        lang_key = "si"
    else:
        has_sinhala = bool(re.search(r"[\u0D80-\u0DFF]", text))
        is_sinhala = has_sinhala
        lang_key = "si" if has_sinhala else "en"

    cleaned_text = prepare_text_for_speech(text, is_sinhala=is_sinhala)
    if not cleaned_text:
        cleaned_text = text[:100]

    # Limit maximum characters cleanly at a sentence boundary for concise, natural speech
    max_chars = 420
    if len(cleaned_text) > max_chars:
        snippet = cleaned_text[:max_chars]
        last_end = max(snippet.rfind("."), snippet.rfind("!"), snippet.rfind("?"), snippet.rfind("։"))
        spoken_chunk = snippet[: last_end + 1].strip() if last_end > 60 else snippet.rsplit(" ", 1)[0].strip()
    else:
        spoken_chunk = cleaned_text

    gender_key = "male" if gender.lower() == "male" else ("warm" if gender.lower() == "warm" else "female")

    # 1. Primary for English: ElevenLabs (ultra-realistic neural voice)
    if not is_sinhala and settings.ELEVENLABS_API_KEY:
        el_voice_id = ELEVENLABS_VOICES.get(gender_key, ELEVENLABS_VOICES["female"])
        try:
            audio_bytes = await synthesize_elevenlabs(spoken_chunk, el_voice_id)
            if audio_bytes:
                return audio_bytes
        except Exception as err:
            print(f"[ElevenLabs Voice Service] Falling back to edge-tts: {err}")

    # 1b. Primary for Sinhala: Google Gemini TTS (natural conversational prosody)
    if is_sinhala and settings.GEMINI_API_KEY:
        try:
            audio_bytes = await synthesize_gemini_tts(spoken_chunk, gender_key)
            if audio_bytes:
                return audio_bytes
        except Exception as err:
            print(f"[Gemini Voice Service] Falling back to edge-tts: {err}")

    voice = VOICES[lang_key].get(gender_key, VOICES[lang_key]["female"])

    # Natural Native Tone & Pitch Calibration:
    # +0Hz for Sinhala keeps the authentic, warm Sri Lankan natural vocal resonance
    # +1Hz for English gives Aria an engaging, articulate explanatory tone
    pitch = "+0Hz" if is_sinhala else "+1Hz"

    # Calibrated tempo: natural, articulate native cadence (+0% for both Sinhala and English)
    if not speed:
        rate = "+0%"
    else:
        rate = speed

    # 2. Primary for Sinhala / Fallback for English: Microsoft Neural Voice Engine
    if edge_tts is not None:
        try:
            comm = edge_tts.Communicate(spoken_chunk, voice, rate=rate, pitch=pitch)
            audio_data = bytearray()
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    audio_data.extend(chunk["data"])

            if audio_data:
                return bytes(audio_data)
        except Exception as err:
            print(f"[Neural Voice Service] edge-tts error, falling back to gTTS: {err}")

    # 3. Final Fallback: gTTS
    if gTTS:
        try:
            tts = gTTS(text=spoken_chunk, lang="si" if is_sinhala else "en", slow=False)
            buffer = io.BytesIO()
            tts.write_to_fp(buffer)
            buffer.seek(0)
            return buffer.getvalue()
        except Exception as e:
            print(f"[Voice Service] gTTS fallback failed: {e}")

    return b""
