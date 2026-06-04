from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import FileResponse
from typing import Optional
from app.core.generator import generate_thumbnail, generate_thumbnails
import tempfile
import os
import zipfile

router = APIRouter(tags=["thumbnails"])


@router.post("/thumbnails/generate")
async def create_thumbnails(
    title: str = Form(...),
    bg_image: Optional[UploadFile] = File(None),
    count: int = Form(3),
):
    """Generate thumbnail variants. Returns ZIP with all variants."""
    bg_path = None
    if bg_image:
        bg_path = tempfile.mktemp(suffix=".png")
        with open(bg_path, "wb") as f:
            f.write(await bg_image.read())

    paths = generate_thumbnails(title, bg_image=bg_path, count=count)

    if bg_path and os.path.exists(bg_path):
        os.unlink(bg_path)

    if not paths:
        return {"error": "Thumbnail generation failed"}

    # If single, return directly
    if len(paths) == 1:
        return FileResponse(paths[0], media_type="image/png", filename="thumbnail.png")

    # Zip all variants
    zip_path = tempfile.mktemp(suffix=".zip")
    with zipfile.ZipFile(zip_path, "w") as zf:
        for i, p in enumerate(paths):
            zf.write(p, f"thumbnail_v{i+1}.png")
            os.unlink(p)

    return FileResponse(zip_path, media_type="application/zip", filename="thumbnails.zip")
