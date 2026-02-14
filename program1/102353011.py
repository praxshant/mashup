import sys
import subprocess
from pathlib import Path
from pydub import AudioSegment


def usage():
    print('Usage: python 102353011.py "<SingerName>" <NumberOfVideos> <AudioDurationSec> <OutputFileName>')
    print('Example: python 102353011.py "Juice WRLD" 12 30 102353011-output.mp3')


def to_int(name: str, val: str) -> int:
    try:
        return int(val)
    except Exception:
        raise ValueError(f"{name} must be an integer.")


def check_tools():
    subprocess.run(["yt-dlp", "--version"], capture_output=True, text=True, check=True)
    subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, check=True)


def download_audios(singer: str, n: int, audios_dir: Path):
    query = f'ytsearch{n}:{singer} songs'
    print(f"Searching and downloading: {query}")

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


def main():
    if len(sys.argv) != 5:
        print("Wrong number of arguments.")
        usage()
        sys.exit(1)

    singer = sys.argv[1].strip()
    n = to_int("NumberOfVideos", sys.argv[2])
    y = to_int("AudioDurationSec", sys.argv[3])
    out_name = sys.argv[4].strip()

    if n <= 10:
        print("NumberOfVideos must be greater than 10.")
        sys.exit(1)
    if y <= 20:
        print("AudioDurationSec must be greater than 20.")
        sys.exit(1)
    if not out_name.lower().endswith(".mp3"):
        print("OutputFileName must end with .mp3")
        sys.exit(1)

    try:
        check_tools()
    except Exception:
        print("Missing tools. Install: pip install yt-dlp  and  conda install -c conda-forge ffmpeg -y")
        sys.exit(1)

    base = Path(__file__).parent
    audios_dir = base / "audios"
    clips_dir = base / "clips"
    output_dir = base / "output"

    audios_dir.mkdir(parents=True, exist_ok=True)
    clips_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    for p in clips_dir.glob("*.mp3"):
        p.unlink(missing_ok=True)

    download_audios(singer, n, audios_dir)

    audio_files = sorted([p for p in audios_dir.iterdir() if p.is_file() and p.suffix.lower() == ".mp3"])
    if not audio_files:
        print("No mp3 files found after download.")
        sys.exit(1)

    print(f"Found {len(audio_files)} mp3 files. Creating clips...")

    clips = []
    for i, path in enumerate(audio_files, start=1):
        try:
            audio = AudioSegment.from_file(path)
            clip = make_clip(audio, y)
            clip_path = clips_dir / f"clip_{i:03d}.mp3"
            clip.export(clip_path, format="mp3", bitrate="192k")
            clips.append(clip_path)
            print(f"Created {clip_path.name}")
        except Exception as e:
            print(f"Skipped {path.name}: {e}")

    if not clips:
        print("No clips were created.")
        sys.exit(1)

    print("Merging clips...")

    segments = [AudioSegment.from_file(c) for c in clips]

    crossfade_ms = 250
    combined = segments[0]
    for seg in segments[1:]:
        combined = combined.append(seg, crossfade=crossfade_ms)

    combined = combined.fade_in(200).fade_out(350)

    out_path = output_dir / out_name
    combined.export(out_path, format="mp3", bitrate="192k")

    print("Done")
    print(out_path.resolve())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        usage()
        sys.exit(1)