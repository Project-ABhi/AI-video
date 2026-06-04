import httpx
import json
from shared.config.settings import get_settings
from shared.utils.logger import get_logger

settings = get_settings()
logger = get_logger("script.generator")

SCRIPT_PROMPT = """You are an expert content creator for {video_type} videos in the {niche} niche.

Generate a video script for the topic: "{topic}"

Duration: {duration} seconds

Structure your script EXACTLY as JSON:
{{
  "title": "Catchy video title (max 60 chars)",
  "hook": "Opening hook to grab attention (first 5 seconds)",
  "body": "Main content explaining the topic clearly",
  "cta": "Call to action (subscribe, like, comment)",
  "description": "YouTube/Instagram description (150 words max)",
  "hashtags": ["relevant", "hashtags", "5-10 total"],
  "tags": ["SEO", "optimized", "tags"]
}}

Rules:
- Hook must be attention-grabbing and create curiosity
- Body should educate, be concise, use simple language
- Include specific examples or data points
- Total word count for spoken parts: ~{word_count} words
- Tone: energetic, informative, conversational
"""

DURATION_WORDS = {30: 75, 60: 150, 180: 450, 600: 1500}


async def generate_script_openai(topic: str, niche: str, video_type: str = "short", duration: int = 60) -> dict:
    """Generate script using OpenAI API."""
    word_count = DURATION_WORDS.get(duration, 150)
    prompt = SCRIPT_PROMPT.format(topic=topic, niche=niche, video_type=video_type, duration=duration, word_count=word_count)

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}", "Content-Type": "application/json"},
                json={
                    "model": settings.openai_model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.8,
                    "response_format": {"type": "json_object"},
                },
            )
            if resp.status_code == 200:
                content = resp.json()["choices"][0]["message"]["content"]
                return json.loads(content)
            else:
                logger.error(f"OpenAI error {resp.status_code}: {resp.text[:200]}")
                return None
    except Exception as e:
        logger.error(f"OpenAI generation failed: {e}")
        return None


async def generate_script_ollama(topic: str, niche: str, video_type: str = "short", duration: int = 60, model: str = None) -> dict:
    """Generate script using local Ollama model."""
    word_count = DURATION_WORDS.get(duration, 150)
    prompt = SCRIPT_PROMPT.format(topic=topic, niche=niche, video_type=video_type, duration=duration, word_count=word_count)
    model = model or "llama3"

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{settings.ollama_host}/api/generate",
                json={"model": model, "prompt": prompt, "stream": False, "format": "json"},
            )
            if resp.status_code == 200:
                content = resp.json().get("response", "")
                return json.loads(content)
            else:
                logger.error(f"Ollama error: {resp.status_code}")
                return None
    except Exception as e:
        logger.error(f"Ollama generation failed: {e}")
        return None


async def generate_script(topic: str, niche: str, video_type: str = "short", duration: int = 60, use_ollama: bool = False) -> dict:
    """Generate script — tries OpenAI first, falls back to Ollama."""
    if use_ollama:
        result = await generate_script_ollama(topic, niche, video_type, duration)
        if result:
            result["model_used"] = "ollama"
            return result

    if settings.openai_api_key:
        result = await generate_script_openai(topic, niche, video_type, duration)
        if result:
            result["model_used"] = settings.openai_model
            return result

    # Fallback to Ollama if OpenAI fails
    result = await generate_script_ollama(topic, niche, video_type, duration)
    if result:
        result["model_used"] = "ollama_fallback"
    return result
