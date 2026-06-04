import re
import tempfile
from shared.utils.logger import get_logger

logger = get_logger("subtitle.engine")


def text_to_srt(text: str, duration: float, output_path: str = None) -> str:
    """Generate SRT subtitle file from text, evenly splitting across duration."""
    if not output_path:
        output_path = tempfile.mktemp(suffix=".srt")

    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [s for s in sentences if s.strip()]

    if not sentences:
        sentences = [text]

    time_per_sentence = duration / len(sentences)
    srt_lines = []

    for i, sentence in enumerate(sentences):
        start = i * time_per_sentence
        end = (i + 1) * time_per_sentence

        # Split long sentences into chunks of ~8 words for readability
        words = sentence.split()
        chunks = []
        for j in range(0, len(words), 8):
            chunks.append(" ".join(words[j:j+8]))

        chunk_duration = time_per_sentence / max(len(chunks), 1)
        for k, chunk in enumerate(chunks):
            chunk_start = start + k * chunk_duration
            chunk_end = start + (k + 1) * chunk_duration
            srt_lines.append(f"{len(srt_lines) + 1}")
            srt_lines.append(f"{_format_time(chunk_start)} --> {_format_time(chunk_end)}")
            srt_lines.append(chunk)
            srt_lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))

    logger.info(f"SRT generated: {output_path} ({len(sentences)} sentences)")
    return output_path


def _format_time(seconds: float) -> str:
    """Format seconds to SRT time format 00:00:00,000."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def burn_subtitles(video_path: str, srt_path: str, output_path: str = None) -> str:
    """Burn subtitles into video using FFmpeg."""
    import subprocess
    if not output_path:
        output_path = tempfile.mktemp(suffix=".mp4")

    try:
        cmd = [
            "ffmpeg", "-y", "-i", video_path,
            "-vf", f"subtitles={srt_path}:force_style='FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2'",
            "-c:a", "copy", output_path,
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=300)
        if result.returncode == 0:
            logger.info(f"Subtitles burned: {output_path}")
            return output_path
        else:
            logger.error(f"FFmpeg error: {result.stderr.decode()[:200]}")
    except Exception as e:
        logger.error(f"Burn subtitles failed: {e}")
    return None
