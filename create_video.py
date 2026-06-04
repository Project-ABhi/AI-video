"""Create a demo video combining thumbnails + voiceover."""
import os
os.environ["IMAGEIO_FFMPEG_EXE"] = r"C:\Users\Krishna.yada\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\LocalCache\local-packages\Python313\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"

from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

BASE = r"C:\Users\Krishna.yada\AutoContentAI"
AUDIO = os.path.join(BASE, "assets", "voiceovers", "demo_voiceover.mp3")
IMAGES = [
    os.path.join(BASE, "assets", "thumbnails", "demo_thumbnail_v1.png"),
    os.path.join(BASE, "assets", "thumbnails", "demo_thumbnail_v2.png"),
    os.path.join(BASE, "assets", "thumbnails", "demo_thumbnail_v3.png"),
]
OUTPUT = os.path.join(BASE, "assets", "videos", "demo_video.mp4")
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

print("Loading audio...")
audio = AudioFileClip(AUDIO)
duration = audio.duration
print(f"Audio duration: {duration:.1f}s")

scene_dur = duration / len(IMAGES)
print(f"Scene duration: {scene_dur:.1f}s per image")

print("Creating video clips...")
clips = []
for img_path in IMAGES:
    clip = ImageClip(img_path, duration=scene_dur).resized((1920, 1080))
    clips.append(clip)

print("Concatenating...")
video = concatenate_videoclips(clips)
video = video.with_audio(audio)

print(f"Writing video to: {OUTPUT}")
video.write_videofile(OUTPUT, fps=24, codec="libx264", audio_codec="aac", preset="ultrafast", logger=None)

size_mb = os.path.getsize(OUTPUT) / (1024 * 1024)
print(f"\nVideo created: {OUTPUT}")
print(f"Size: {size_mb:.1f} MB")
print(f"Duration: {duration:.1f}s")
print(f"Resolution: 1920x1080 (16:9)")
