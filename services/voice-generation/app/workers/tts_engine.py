import os
import tempfile
import edge_tts
import asyncio

try:
    from shared.utils.logger import get_logger
    logger = get_logger("voice.generator")
except ImportError:
    import logging
    logger = logging.getLogger("voice.generator")

# Available voices
VOICES = {
    "en_male": "en-US-GuyNeural",
    "en_female": "en-US-JennyNeural",
    "en_male_uk": "en-GB-RyanNeural",
    "hi_male": "hi-IN-MadhurNeural",
    "hi_female": "hi-IN-SwaraNeural",
    "ta_male": "ta-IN-ValluvarNeural",
    "ta_female": "ta-IN-PallaviNeural",
    "te_male": "te-IN-MohanNeural",
    "te_female": "te-IN-ShrutiNeural",
}


async def generate_voice_edge(text: str, voice: str = "en_male", output_path: str = None) -> str:
    """Generate voice using Microsoft Edge TTS (free, high quality)."""
    voice_id = VOICES.get(voice, VOICES["en_male"])
    if not output_path:
        output_path = tempfile.mktemp(suffix=".mp3")

    try:
        communicate = edge_tts.Communicate(text, voice_id, rate="+5%")
        await communicate.save(output_path)
        logger.info(f"Voice generated: {output_path} (voice: {voice_id})")
        return output_path
    except Exception as e:
        logger.error(f"Edge TTS failed: {e}")
        return None


async def generate_voice_gtts(text: str, lang: str = "en", output_path: str = None) -> str:
    """Fallback: Google TTS (lower quality but always works)."""
    from gtts import gTTS
    if not output_path:
        output_path = tempfile.mktemp(suffix=".mp3")

    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(output_path)
        logger.info(f"gTTS voice generated: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"gTTS failed: {e}")
        return None


async def generate_voice(text: str, voice: str = "en_male", output_path: str = None) -> str:
    """Generate voice - tries Edge TTS first, falls back to gTTS."""
    result = await generate_voice_edge(text, voice, output_path)
    if result:
        return result

    # Fallback
    lang = "en"
    if voice.startswith("hi"):
        lang = "hi"
    elif voice.startswith("ta"):
        lang = "ta"
    elif voice.startswith("te"):
        lang = "te"
    return await generate_voice_gtts(text, lang, output_path)
