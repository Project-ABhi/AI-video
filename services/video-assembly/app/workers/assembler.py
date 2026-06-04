import os
import tempfile
from moviepy.editor import (
    ImageClip, AudioFileClip, CompositeVideoClip,
    TextClip, ColorClip, concatenate_videoclips
)
from shared.utils.logger import get_logger

logger = get_logger("video.assembler")


def create_short_video(
    images: list[str],
    audio_path: str,
    output_path: str = None,
    resolution: tuple = (1080, 1920),
    subtitle_text: str = None,
    watermark: str = "AutoContentAI",
) -> str:
    """Create a short-form video (9:16) from images + audio."""
    if not output_path:
        output_path = tempfile.mktemp(suffix=".mp4")

    try:
        audio = AudioFileClip(audio_path)
        duration = audio.duration
        scene_duration = duration / max(len(images), 1)

        clips = []
        for img_path in images:
            if os.path.exists(img_path):
                clip = (ImageClip(img_path)
                        .set_duration(scene_duration)
                        .resize(resolution)
                        .crossfadein(0.5))
                clips.append(clip)

        if not clips:
            # Fallback: solid color background
            clips = [ColorClip(size=resolution, color=(20, 20, 30)).set_duration(duration)]

        video = concatenate_videoclips(clips, method="compose")
        video = video.set_audio(audio)

        # Add watermark
        if watermark:
            wm = (TextClip(watermark, fontsize=20, color="white", font="Arial")
                   .set_position(("right", "bottom"))
                   .set_duration(duration)
                   .margin(right=10, bottom=10, opacity=0))
            video = CompositeVideoClip([video, wm])

        video.write_videofile(
            output_path, fps=30, codec="libx264",
            audio_codec="aac", preset="fast",
            logger=None,
        )
        audio.close()
        video.close()
        logger.info(f"Video created: {output_path} ({duration:.1f}s)")
        return output_path

    except Exception as e:
        logger.error(f"Video assembly failed: {e}")
        return None


def create_long_video(
    images: list[str],
    audio_path: str,
    output_path: str = None,
    resolution: tuple = (1920, 1080),
    watermark: str = "AutoContentAI",
) -> str:
    """Create a long-form video (16:9) from images + audio."""
    if not output_path:
        output_path = tempfile.mktemp(suffix=".mp4")

    try:
        audio = AudioFileClip(audio_path)
        duration = audio.duration
        scene_duration = duration / max(len(images), 1)

        clips = []
        for img_path in images:
            if os.path.exists(img_path):
                clip = (ImageClip(img_path)
                        .set_duration(scene_duration)
                        .resize(resolution)
                        .crossfadein(0.3))
                clips.append(clip)

        if not clips:
            clips = [ColorClip(size=resolution, color=(20, 20, 30)).set_duration(duration)]

        video = concatenate_videoclips(clips, method="compose")
        video = video.set_audio(audio)

        if watermark:
            wm = (TextClip(watermark, fontsize=24, color="white", font="Arial")
                   .set_position(("right", "bottom"))
                   .set_duration(duration)
                   .margin(right=10, bottom=10, opacity=0))
            video = CompositeVideoClip([video, wm])

        video.write_videofile(
            output_path, fps=30, codec="libx264",
            audio_codec="aac", preset="fast",
            logger=None,
        )
        audio.close()
        video.close()
        logger.info(f"Long video created: {output_path} ({duration:.1f}s)")
        return output_path

    except Exception as e:
        logger.error(f"Long video assembly failed: {e}")
        return None
