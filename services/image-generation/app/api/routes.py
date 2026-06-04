from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from app.workers.image_engine import generate_image
import os

router = APIRouter(tags=["images"])


class ImageRequest(BaseModel):
    prompt: str
    width: int = 1920
    height: int = 1080
    aspect: str = "16:9"  # 16:9 or 9:16


@router.post("/images/generate")
async def create_image(req: ImageRequest):
    """Generate an image from prompt."""
    w, h = (1920, 1080) if req.aspect == "16:9" else (1080, 1920)
    result = await generate_image(req.prompt, w, h)
    if not result or not os.path.exists(result):
        raise HTTPException(status_code=500, detail="Image generation failed")
    return FileResponse(result, media_type="image/png", filename="scene.png")
