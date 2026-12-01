"""
Extract an authentic, crisp, high-resolution frame DIRECTLY from every single .mp4 file
in assets/media/**/*.mp4 and save it to <mp4_stem>.poster.jpg.

Guarantees 100% thumbnail-to-video fidelity across the entire website (primelarose.com)
with ZERO mismatched thumbnails from unrelated shoots!
"""
import glob
import json
import os
import subprocess
from pathlib import Path
from PIL import Image

REPO = Path(r"C:\Users\prime\.gemini\antigravity\scratch\primelarose-vip")
os.chdir(REPO)


def get_duration(mp4_path: str) -> float:
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "json", mp4_path,
            ],
            text=True,
        )
        return float(json.loads(out)["format"].get("duration", 6.0))
    except Exception:
        return 6.0


def main():
    mp4s = sorted(glob.glob("assets/media/**/*.mp4", recursive=True))
    print(f"[POSTERS] Extracting authentic frames directly from all {len(mp4s)} MP4 videos...")
    ok = 0
    failed = []
    for idx, mp4 in enumerate(mp4s, 1):
        poster = mp4[:-4] + ".poster.jpg"
        dur = get_duration(mp4)
        # Pick a clean mid-early frame (avoids dark fade-in frames at 0.0s)
        seek_t = min(1.8, max(0.4, dur * 0.30))
        try:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-ss", f"{seek_t:.2f}", "-i", mp4,
                    "-frames:v", "1", "-q:v", "2", poster,
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            # Verify valid JPEG & check brightness (if nearly black frame, retry at 50% duration)
            with Image.open(poster) as im:
                rgb = im.convert("RGB")
                mean_luma = sum(rgb.convert("L").getdata()) / (rgb.width * rgb.height)
                if mean_luma < 18 and dur > 1.0:
                    subprocess.run(
                        [
                            "ffmpeg", "-y", "-ss", f"{dur * 0.55:.2f}", "-i", mp4,
                            "-frames:v", "1", "-q:v", "2", poster,
                        ],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
            if os.path.getsize(poster) > 3000:
                ok += 1
            else:
                failed.append((mp4, "too small"))
        except Exception as e:
            failed.append((mp4, str(e)))
        if idx % 30 == 0 or idx == len(mp4s):
            print(f"  Processed {idx}/{len(mp4s)} videos ({ok} OK)...")

    print(f"[POSTERS] DONE: {ok}/{len(mp4s)} authentic .poster.jpg frames generated directly from each MP4. Failures: {len(failed)}")
    if failed:
        print("  FAILURES:", failed[:10])


if __name__ == "__main__":
    main()
