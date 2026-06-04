import httpx
import os
import tempfile
from shared.config.settings import get_settings
from shared.utils.logger import get_logger

settings = get_settings()
logger = get_logger("image.generator")


async def generate_image_sd(prompt: str, width: int = 1920, height: int = 1080, output_path: str = None) -> str:
    """Generate image using Stable Diffusion API (local or remote)."""
    sd_url = os.getenv("SD_API_URL", "http://localhost:7860")
    if not output_path:
        output_path = tempfile.mktemp(suffix=".png")

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(f"{sd_url}/sdapi/v1/txt2img", json={
                "prompt": prompt,
                "negative_prompt": "blurry, low quality, text, watermark",
                "width": width,
                "height": height,
                "steps": 25,
                "cfg_scale": 7,
            })
            if resp.status_code == 200:
                import base64
                img_data = base64.b64decode(resp.json()["images"][0])
                with open(output_path, "wb") as f:
                    f.write(img_data)
                logger.info(f"SD image generated: {output_path}")
                return output_path
    except Exception as e:
        logger.warning(f"Stable Diffusion unavailable: {e}")
    return None


async def fetch_pexels_image(query: str, orientation: str = "landscape", output_path: str = None) -> str:
    """Fetch free stock image from Pexels."""
    api_key = os.getenv("PEXELS_API_KEY", "")
    if not api_key:
        logger.warning("No Pexels API key, trying Pixabay")
        return await fetch_pixabay_image(query, orientation, output_path)

    if not output_path:
        output_path = tempfile.mktemp(suffix=".jpg")

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                "https://api.pexels.com/v1/search",
                headers={"Authorization": api_key},
                params={"query": query, "orientation": orientation, "per_page": 1},
            )
            if resp.status_code == 200:
                photos = resp.json().get("photos", [])
                if photos:
                    img_url = photos[0]["src"]["large2x"]
                    img_resp = await client.get(img_url)
                    if img_resp.status_code == 200:
                        with open(output_path, "wb") as f:
                            f.write(img_resp.content)
                        logger.info(f"Pexels image saved: {output_path}")
                        return output_path
    except Exception as e:
        logger.error(f"Pexels fetch failed: {e}")
    return None


async def fetch_pixabay_image(query: str, orientation: str = "horizontal", output_path: str = None) -> str:
    """Fetch free stock image from Pixabay."""
    api_key = os.getenv("PIXABAY_API_KEY", "")
    if not api_key:
        return None

    if not output_path:
        output_path = tempfile.mktemp(suffix=".jpg")

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get("https://pixabay.com/api/", params={
                "key": api_key, "q": query, "orientation": orientation,
                "image_type": "photo", "per_page": 3,
            })
            if resp.status_code == 200:
                hits = resp.json().get("hits", [])
                if hits:
                    img_url = hits[0]["largeImageURL"]
                    img_resp = await client.get(img_url)
                    if img_resp.status_code == 200:
                        with open(output_path, "wb") as f:
                            f.write(img_resp.content)
                        return output_path
    except Exception as e:
        logger.error(f"Pixabay fetch failed: {e}")
    return None


async def generate_image(prompt: str, width: int = 1920, height: int = 1080, output_path: str = None) -> str:
    """Generate image - tries SD first, falls back to Pexels/Pixabay."""
    result = await generate_image_sd(prompt, width, height, output_path)
    if result:
        return result

    # Fallback to stock images
    orientation = "landscape" if width > height else "portrait"
    result = await fetch_pexels_image(prompt, orientation, output_path)
    if result:
        return result

    return await fetch_pixabay_image(prompt, orientation, output_path)
