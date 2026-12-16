#!/usr/bin/env python3
"""
Extract sampled frames from CCTV recordings for labelling.

Samples 1 frame every N seconds (not every frame) from one video or a folder
of videos, and writes them as JPEGs ready to upload to CVAT.

Usage:
    python scripts/extract_frames.py --input recording.mp4 --out frames/ --every 3
    python scripts/extract_frames.py --input downloads/ --out frames/ --every 5

ffmpeg is required. The script uses the system `ffmpeg` if present, otherwise
the binary bundled with the `imageio-ffmpeg` pip package.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv", ".dav"}


def find_ffmpeg() -> str:
    """Return a path to an ffmpeg executable, or exit with a helpful message."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg  # type: ignore
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit(
            "ffmpeg not found. Install it (https://ffmpeg.org) or run:\n"
            "    pip install imageio-ffmpeg"
        )


def iter_videos(input_path: Path):
    if input_path.is_dir():
        for p in sorted(input_path.iterdir()):
            if p.suffix.lower() in VIDEO_EXTS:
                yield p
    elif input_path.suffix.lower() in VIDEO_EXTS:
        yield input_path
    else:
        sys.exit(f"Not a video or folder of videos: {input_path}")


def extract(ffmpeg: str, video: Path, out_dir: Path, every: float, quality: int) -> int:
    """Extract 1 frame every `every` seconds. Returns number of frames written."""
    stem = video.stem.replace(" ", "_")
    out_dir.mkdir(parents=True, exist_ok=True)
    pattern = str(out_dir / f"{stem}_%05d.jpg")
    fps = 1.0 / every
    cmd = [
        ffmpeg, "-hide_banner", "-loglevel", "error",
        "-i", str(video),
        "-vf", f"fps={fps}",
        "-qscale:v", str(quality),   # 2 = high quality, 31 = low
        pattern,
    ]
    print(f"  -> {video.name}  (1 frame / {every}s)")
    subprocess.run(cmd, check=True)
    return len(list(out_dir.glob(f"{stem}_*.jpg")))


def main():
    ap = argparse.ArgumentParser(description="Sample frames from CCTV recordings for labelling.")
    ap.add_argument("--input", required=True, help="Video file or folder of videos.")
    ap.add_argument("--out", default="frames", help="Output folder (default: frames/).")
    ap.add_argument("--every", type=float, default=3.0, help="Seconds between frames (default: 3).")
    ap.add_argument("--quality", type=int, default=2, help="JPEG quality 2 (best) .. 31 (worst). Default 2.")
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    input_path = Path(args.input)
    out_dir = Path(args.out)

    videos = list(iter_videos(input_path))
    if not videos:
        sys.exit(f"No videos found at: {input_path}")

    print(f"ffmpeg: {ffmpeg}")
    print(f"Extracting from {len(videos)} video(s) -> {out_dir}/\n")

    total = 0
    for v in videos:
        total = len(list(out_dir.glob('*.jpg')))  # running count across all videos
        extract(ffmpeg, v, out_dir, args.every, args.quality)

    final = len(list(out_dir.glob("*.jpg")))
    print(f"\nDone. {final} frames in {out_dir}/")
    print("Next: upload these to CVAT and start labelling (see docs/labelling-guide.md).")


if __name__ == "__main__":
    main()
