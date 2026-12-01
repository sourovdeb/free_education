"""Read SRT cues or sample a finished video for visual review."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw

STAMP = r"(\d{2,}:\d{2}:\d{2}[,.]\d{3})"


def seconds(stamp):
    hours, minutes, remainder = stamp.replace(",", ".").split(":")
    return round(int(hours) * 3600 + int(minutes) * 60 + float(remainder), 3)


def cues(path):
    raw = path.read_bytes()
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    text = raw.decode(encoding).replace("\r\n", "\n").replace("\r", "\n")
    for block in re.split(r"\n[ \t]*\n", text.strip()):
        match = re.search(STAMP + r"\s*-->\s*" + STAMP + r"[^\n]*\n", block)
        if match:
            subtitle = re.sub(r"<[^>]*>", "", block[match.end():])
            yield {"start_seconds": seconds(match[1]), "end_seconds": seconds(match[2]),
                   "text": " ".join(subtitle.split())}


def command(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout


def sample(video, out, requested, ffmpeg, ffprobe):
    length = float(command(ffprobe, "-v", "error", "-show_entries", "format=duration",
                           "-of", "default=nw=1:nk=1", str(video)).strip())
    if not math.isfinite(length) or length <= 0:
        raise ValueError("Video duration unavailable.")
    if any(not math.isfinite(time) or not 0 <= time < length for time in requested):
        raise ValueError(f"Frame offsets must fall within the {length:.3f}-second video.")
    offsets = sorted(set(requested or [length * fraction for fraction in (0.08, .23, .42, .62, .80, .93)]))
    out.mkdir(parents=True, exist_ok=True)
    rows = math.ceil(len(offsets) / 3)
    sheet = Image.new("RGB", (960, rows * 206), "#11151B")
    draw = ImageDraw.Draw(sheet)
    frames = []
    skipped = []
    for index, timestamp in enumerate(offsets):
        frame = out / f"frame-{index + 1:02d}-{timestamp:.3f}s.png"
        frame.unlink(missing_ok=True)
        command(ffmpeg, "-nostdin", "-v", "error", "-y", "-ss", f"{timestamp:.6f}",
                "-i", str(video), "-map", "0:V:0", "-frames:v", "1", str(frame))
        if not frame.is_file():
            skipped.append(round(timestamp, 3))
            continue
        x, y = 320 * (index % 3), 206 * (index // 3)
        with Image.open(frame) as still:
            still.thumbnail((312, 176))
            sheet.paste(still, (x + (320 - still.width) // 2, y))
        draw.text((x + 10, y + 181), f"{index + 1:02d}   {timestamp:.3f}s", fill="white")
        frames.append({"path": str(frame.resolve()), "seek_seconds": round(timestamp, 3)})
    if not frames:
        raise ValueError("No stills were extracted.")
    sheet.save(out / "contact-sheet.jpg", quality=88)
    return {"source": str(video.resolve()), "frames": frames, "skipped_seconds": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    srt = sub.add_parser("cues")
    srt.add_argument("srt", type=Path)
    frames = sub.add_parser("frames")
    frames.add_argument("video", type=Path)
    frames.add_argument("--out", type=Path, required=True)
    frames.add_argument("--at", type=float, action="append", default=[], help="Seconds from export start. Repeat as needed.")
    frames.add_argument("--ffmpeg", default="ffmpeg")
    frames.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()
    try:
        if args.action == "cues":
            result = list(cues(args.srt))
            if not result:
                raise ValueError("No subtitle cues found.")
        else:
            if len(args.at) > 12:
                raise ValueError("Use at most 12 offsets per contact sheet.")
            result = sample(args.video, args.out, args.at, args.ffmpeg, args.ffprobe)
        print(json.dumps(result, indent=2, ensure_ascii=True))
    except subprocess.CalledProcessError as error:
        parser.exit(2, error.stderr.strip() + "\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
