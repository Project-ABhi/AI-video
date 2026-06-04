from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from typing import Optional
from app.workers.assembler import create_short_video, create_long_video
import tempfile
import os

router = APIRouter(tags=["video"])


@router.post("/video/assemble")
async def assemble_video(
    audio: UploadFile = File(...),
    images: list[UploadFile] = File(...),
    video_type: str = Form("short"),
    watermark: str = Form("AutoContentAI"),
):
    """Assemble video from uploaded audio + images."""
    # Save audio
    audio_path = tempfile.mktemp(suffix=".mp3")
    with open(audio_path, "wb") as f:
        f.write(await audio.read())

    # Save images
    img_paths = []
    for img in images:
        p = tempfile.mktemp(suffix=".png")
        with open(p, "wb") as f:
            f.write(await img.read())
        img_paths.append(p)

    # Create video
    if video_type == "long":
        result = create_long_video(img_paths, audio_path, watermark=watermark)
    else:
        result = create_short_video(img_paths, audio_path, watermark=watermark)

    # Cleanup
    os.unlink(audio_path)
    for p in img_paths:
        os.unlink(p)

    if not result or not os.path.exists(result):
        raise HTTPException(status_code=500, detail="Video assembly failed")

    return FileResponse(result, media_type="video/mp4", filename="output.mp4")
