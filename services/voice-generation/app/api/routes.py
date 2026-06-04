from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from app.workers.tts_engine import generate_voice, VOICES
from shared.utils.logger import get_logger
import os

logger = get_logger("voice.api")
router = APIRouter(tags=["voice"])


class VoiceRequest(BaseModel):
    text: str
    voice: str = "en_male"  # en_male, en_female, hi_male, hi_female, ta_male, te_male
    output_format: str = "mp3"


@router.post("/voice/generate")
async def create_voice(req: VoiceRequest):
    """Generate voiceover from text."""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    output_path = f"/tmp/voice_{hash(req.text[:50])}.mp3"
    result = await generate_voice(req.text, req.voice, output_path)
    if not result or not os.path.exists(result):
        raise HTTPException(status_code=500, detail="Voice generation failed")

    file_size = os.path.getsize(result)
    logger.info(f"Voice ready: {file_size} bytes, voice={req.voice}")
    return FileResponse(result, media_type="audio/mpeg", filename="voiceover.mp3")


@router.get("/voice/voices")
async def list_voices():
    """List available voices."""
    return {"voices": VOICES}
