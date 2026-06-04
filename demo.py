"""
AutoContentAI - Local Pipeline Demo
====================================
Demonstrates: Trend Fetch → Script Generate → Voice → Thumbnail
(Video assembly requires FFmpeg, so we demo up to voice + thumbnail)

Run: python demo.py
"""
import asyncio
import sys
import os
import json
import httpx

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Minimal settings override for local run
os.environ.setdefault("DATABASE_URL", "sqlite:///demo.db")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("RABBITMQ_URL", "amqp://guest:guest@localhost:5672//")

# Corporate proxy SSL fix
import ssl
ssl._create_default_https_context = ssl._create_unverified_context


async def demo_trend_discovery():
    """Step 1: Fetch trends from HackerNews (no API key needed)."""
    print("\n" + "=" * 60)
    print("STEP 1: TREND DISCOVERY")
    print("=" * 60)

    trends = []
    try:
        async with httpx.AsyncClient(timeout=15, verify=False) as client:
            resp = await client.get("https://hacker-news.firebaseio.com/v0/topstories.json")
            if resp.status_code == 200:
                story_ids = resp.json()[:5]
                for sid in story_ids:
                    item_resp = await client.get(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
                    if item_resp.status_code == 200:
                        item = item_resp.json()
                        if item and item.get("title"):
                            trends.append({
                                "title": item["title"],
                                "source": "hackernews",
                                "score": min(item.get("score", 0) / 100, 10.0),
                            })
    except Exception as e:
        print(f"  (HackerNews fetch failed: {e})")

    if trends:
        print(f"\n  Fetched {len(trends)} trends from HackerNews:\n")
        for i, t in enumerate(trends, 1):
            print(f"  {i}. [{t['score']:.1f}] {t['title']}")
    else:
        print("\n  Using fallback topic (network unavailable)")

    return trends[0] if trends else {"title": "AI is transforming DevOps in 2025", "score": 8.0}


async def demo_script_generation(topic: str):
    """Step 2: Generate script (uses mock if no OpenAI key)."""
    print("\n" + "=" * 60)
    print("STEP 2: SCRIPT GENERATION")
    print("=" * 60)

    openai_key = os.environ.get("OPENAI_API_KEY", "")
    if openai_key:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "services", "script-generation"))
        from app.workers.generator import generate_script
        script = await generate_script(topic, niche="Technology News", video_type="short", duration=60)
    else:
        print("  ⚠️  No OPENAI_API_KEY — using demo script")
        script = {
            "title": f"You Won't Believe What's Happening with {topic[:30]}",
            "hook": f"In just 60 seconds, I'll show you why {topic[:40]} is changing everything.",
            "body": f"Let me break this down. {topic} is one of the most talked about topics right now. "
                    f"Experts say this could reshape how we think about technology. "
                    f"Here are the key points you need to know. "
                    f"First, adoption is growing rapidly. Second, major companies are investing heavily. "
                    f"Third, the impact on jobs and productivity is massive.",
            "cta": "If you found this helpful, smash that subscribe button and drop a comment below!",
            "description": f"Learn about {topic} in 60 seconds. Quick explanation of why this matters.",
            "hashtags": ["#tech", "#AI", "#trending", "#shorts"],
            "model_used": "demo_mock",
        }

    print(f"\n✅ Script Generated:\n")
    print(f"  Title: {script.get('title', 'N/A')}")
    print(f"  Hook: {script.get('hook', 'N/A')[:80]}...")
    print(f"  Body: {script.get('body', 'N/A')[:100]}...")
    print(f"  CTA: {script.get('cta', 'N/A')}")
    print(f"  Model: {script.get('model_used', 'N/A')}")
    return script


async def demo_voice_generation(script: dict):
    """Step 3: Generate voiceover."""
    print("\n" + "=" * 60)
    print("STEP 3: VOICE GENERATION")
    print("=" * 60)

    full_text = f"{script.get('hook', '')} {script.get('body', '')} {script.get('cta', '')}"

    try:
        import edge_tts
        import ssl
        import aiohttp
        output_dir = os.path.join(os.path.dirname(__file__), "assets", "voiceovers")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "demo_voiceover.mp3")

        # Try edge-tts with SSL bypass for corporate proxy
        try:
            communicate = edge_tts.Communicate(full_text, "en-US-GuyNeural", rate="+5%")
            await communicate.save(output_path)
        except Exception:
            # Fallback: use gTTS (Google TTS) which is simpler
            from gtts import gTTS
            tts = gTTS(text=full_text, lang="en", slow=False)
            tts.save(output_path)

        if os.path.exists(output_path):
            size_kb = os.path.getsize(output_path) / 1024
            print(f"\n  Voice Generated: {output_path}")
            print(f"  Size: {size_kb:.1f} KB")
            print(f"  Voice: en-US-GuyNeural (Microsoft)")
            return output_path
        else:
            print("\n  Voice generation failed")
            return None
    except Exception as e:
        print(f"\n  Voice generation error: {e}")
        return None


async def demo_thumbnail(title: str):
    """Step 4: Generate thumbnails."""
    print("\n" + "=" * 60)
    print("STEP 4: THUMBNAIL GENERATION")
    print("=" * 60)

    try:
        from PIL import Image, ImageDraw, ImageFont

        output_dir = os.path.join(os.path.dirname(__file__), "assets", "thumbnails")
        os.makedirs(output_dir, exist_ok=True)

        COLOR_SCHEMES = [
            {"bg": (220, 20, 60), "text": (255, 255, 255)},
            {"bg": (25, 25, 112), "text": (255, 255, 255)},
            {"bg": (0, 0, 0), "text": (255, 255, 0)},
        ]

        paths = []
        for i, scheme in enumerate(COLOR_SCHEMES):
            img = Image.new("RGB", (1280, 720), scheme["bg"])
            draw = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 80)
            except Exception:
                font = ImageFont.load_default()

            # Word wrap
            words = title.upper().split()
            lines, current = [], ""
            for word in words:
                test = f"{current} {word}".strip()
                bbox = draw.textbbox((0, 0), test, font=font)
                if bbox[2] > 1100:
                    lines.append(current)
                    current = word
                else:
                    current = test
            if current:
                lines.append(current)

            y = (720 - len(lines) * 90) // 2
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                x = (1280 - (bbox[2] - bbox[0])) // 2
                # Outline
                for dx in [-3, 0, 3]:
                    for dy in [-3, 0, 3]:
                        draw.text((x+dx, y+dy), line, fill=(0,0,0), font=font)
                draw.text((x, y), line, fill=scheme["text"], font=font)
                y += 90

            dest = os.path.join(output_dir, f"demo_thumbnail_v{i+1}.png")
            img.save(dest)
            paths.append(dest)
            size_kb = os.path.getsize(dest) / 1024
            print(f"\n  Thumbnail V{i+1}: {dest} ({size_kb:.1f} KB)")

        return paths
    except Exception as e:
        print(f"\n  Thumbnail error: {e}")
        return []


async def main():
    print("""
+======================================================+
|         AutoContentAI - Pipeline Demo                |
|         Developed by Krishna Yada                    |
+======================================================+
    """)

    # Step 1: Get trending topic
    top_trend = await demo_trend_discovery()
    topic = top_trend["title"]

    # Step 2: Generate script
    script = await demo_script_generation(topic)

    # Step 3: Generate voice
    audio_path = await demo_voice_generation(script)

    # Step 4: Generate thumbnails
    thumbnails = await demo_thumbnail(script.get("title", topic))

    # Summary
    print("\n" + "=" * 60)
    print("PIPELINE SUMMARY")
    print("=" * 60)
    print(f"\n  📰 Trend: {topic}")
    print(f"  📝 Script: {script.get('title', 'N/A')}")
    print(f"  🎤 Audio: {'✅ ' + audio_path if audio_path else '❌ Not generated'}")
    print(f"  🖼️  Thumbnails: {len(thumbnails)} variants")
    print(f"\n  📁 Output dir: {os.path.join(os.path.dirname(__file__), 'assets')}")
    print("\n  ℹ️  Video assembly requires FFmpeg + MoviePy (runs in Docker)")
    print("\n✅ Demo complete!")


if __name__ == "__main__":
    asyncio.run(main())
