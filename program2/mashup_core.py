import subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from pydub import AudioSegment


def check_tools():
    subprocess.run(["yt-dlp", "--version"], capture_output=True, text=True, check=True)
    subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, check=True)


def download_audios(singer: str, n: int, audios_dir: Path):
    query = f"ytsearch{n}:{singer} songs"

    cmd = [
        "yt-dlp",
        query,
        "-x",
        "--audio-format", "mp3",
        "--postprocessor-args", "ffmpeg:-c:a mp3_mf -b:a 192k",
        "--no-playlist",
        "--ignore-errors",
        "-o", str(audios_dir / "%(id)s.%(ext)s"),
    ]
    subprocess.run(cmd, check=True)


def find_lyrics_start_ms(audio: AudioSegment) -> int:
    max_scan_ms = min(len(audio), 90_000)
    step_ms = 500
    win_ms = 2000

    thresh_dbfs = -23
    need_streak = 3
    extra_jump_ms = 25_000

    streak = 0
    candidate = 0

    for t in range(0, max_scan_ms - win_ms, step_ms):
        chunk = audio[t:t + win_ms]
        if chunk.dBFS > thresh_dbfs:
            if streak == 0:
                candidate = t
            streak += 1
            if streak >= need_streak:
                start = candidate + extra_jump_ms
                return min(max(0, start), max(0, len(audio) - 5000))
        else:
            streak = 0

    return min(30_000, max(0, len(audio) - 5000))


def make_clip(audio: AudioSegment, duration_sec: int) -> AudioSegment:
    start = find_lyrics_start_ms(audio)
    end = min(len(audio), start + duration_sec * 1000)
    return audio[start:end].fade_in(120).fade_out(220)


def build_mashup(singer: str, n: int, y: int, workdir: Path, output_name: str) -> Path:
    check_tools()

    audios_dir = workdir / "audios"
    clips_dir = workdir / "clips"
    output_dir = workdir / "output"

    audios_dir.mkdir(parents=True, exist_ok=True)
    clips_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    for p in clips_dir.glob("*.mp3"):
        p.unlink(missing_ok=True)

    download_audios(singer, n, audios_dir)

    audio_files = sorted([p for p in audios_dir.iterdir() if p.is_file() and p.suffix.lower() == ".mp3"])
    if not audio_files:
        raise RuntimeError("No mp3 files found after download.")

    clips = []
    for i, path in enumerate(audio_files, start=1):
        try:
            audio = AudioSegment.from_file(path)
            clip = make_clip(audio, y)
            clip_path = clips_dir / f"clip_{i:03d}.mp3"
            clip.export(clip_path, format="mp3", bitrate="192k")
            clips.append(clip_path)
        except Exception:
            continue

    if not clips:
        raise RuntimeError("No clips were created.")

    segments = [AudioSegment.from_file(c) for c in clips]
    combined = segments[0]
    for seg in segments[1:]:
        combined = combined.append(seg, crossfade=250)

    combined = combined.fade_in(200).fade_out(350)

    out_path = output_dir / output_name
    combined.export(out_path, format="mp3", bitrate="192k")
    return out_path


def zip_file(file_path: Path, zip_path: Path):
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(zip_path, "w", ZIP_DEFLATED) as z:
        z.write(file_path, arcname=file_path.name)