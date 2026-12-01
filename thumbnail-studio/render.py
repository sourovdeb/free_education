"""Compose a thumbnail from a local agent's reviewed JSON and stills."""
import argparse
import io
import json
import os
from pathlib import Path
import tempfile

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

SIZE = (1280, 720)
INK = "#10151C"
PAPER = "#FFF9EC"
MOBILE = (320, 180)
MAX_BYTES = 2_000_000


def font(size, serif=False):
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    fonts = (
        (windows / "georgiab.ttf", "DejaVuSerif-Bold.ttf")
        if serif else (windows / "arialbd.ttf", "DejaVuSans-Bold.ttf")
    )
    for path in fonts:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            pass
    raise ValueError("Install Georgia/Arial or DejaVu fonts.")


def fit_lines(draw, value, width, max_size, min_size, *, serif=False):
    words = value.split()
    if not words:
        raise ValueError("Provide text to render.")
    splits = [[value]]
    splits.extend([" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words)))
    splits.extend([value[:i + 1], value[i + 1:]] for i, char in enumerate(value[:-1]) if char == "-")
    for size in range(max_size, min_size - 1, -2):
        face = font(size, serif)
        for lines in splits:
            if all(draw.textlength(line, font=face) <= width for line in lines):
                return lines, face
    raise ValueError(f"Shorten text for the thumbnail: {value!r}")


def text_block(draw, xy, lines, face):
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=face, fill=PAPER, anchor="lt")
        y += round(face.size * 1.05)
    return y


def load_still(base, spec):
    with Image.open(base / spec["path"]) as opened:
        still = ImageOps.exif_transpose(opened).convert("RGB")
    if "crop" in spec:
        left, top, right, bottom = spec["crop"]
        if not (0 <= left < right <= still.width and 0 <= top < bottom <= still.height):
            raise ValueError(f"Crop falls outside {spec['path']}.")
        still = still.crop((left, top, right, bottom))
    return still


def framed(base, spec, size):
    return ImageOps.fit(
        load_still(base, spec), size, Image.Resampling.LANCZOS,
        centering=tuple(spec.get("center", [0.5, 0.5])),
    )


def chip(canvas, x, y, label, fill, *, dark=True):
    draw = ImageDraw.Draw(canvas)
    face = font(27)
    width = round(draw.textlength(label, font=face)) + 36
    draw.rounded_rectangle((x, y, x + width, y + 46), 11, fill=fill)
    draw.text((x + 18, y + 23), label, font=face, fill=INK if dark else PAPER, anchor="lm")


def product_lockup(canvas, base, products, accent):
    if not 1 <= len(products) <= 2:
        raise ValueError("Tutorials need one product, or two for a comparison.")
    draw = ImageDraw.Draw(canvas)
    for row, product in enumerate(products):
        y = 55 + row * 64
        icon = product.get("logo")
        if icon:
            with Image.open(base / icon) as opened:
                logo = opened.convert("RGBA")
            bounds = logo.getbbox()
            if bounds is None:
                raise ValueError(f"Empty logo: {icon}")
            logo = ImageOps.contain(logo.crop(bounds), (52, 48), Image.Resampling.LANCZOS)
            canvas.paste(logo, (54 + (52 - logo.width) // 2, y + (48 - logo.height) // 2), logo)
        left = 120 if icon else 55
        lines, face = fit_lines(draw, product["name"], 410 - left, 36, 26)
        draw.multiline_text((left, y + 3), "\n".join(lines), font=face, fill=accent, spacing=0)
        if len(lines) > 1 and len(products) > 1:
            raise ValueError("Use shorter product names for a two-product comparison.")
    return 125 + (len(products) - 1) * 64


def tutorial(base, job, accent):
    canvas = Image.new("RGB", SIZE, INK)
    draw = ImageDraw.Draw(canvas)
    frames = job["frames"]
    result = framed(base, frames["result"], (830, 720))
    canvas.paste(result, (450, 0))
    draw.rectangle((446, 0, 450, 720), fill=accent)

    y = product_lockup(canvas, base, job["products"], accent)
    lines, face = fit_lines(draw, job["headline"], 365, 94, 58)
    bottom = text_block(draw, (53, y + 12), lines, face)
    if "reference" in frames:
        reference = frames["reference"]
        if bottom > 415:
            raise ValueError("Shorten the headline to leave room for the comparison.")
        inset = framed(base, reference, (344, 225))
        canvas.paste(inset, (53, 430))
        draw.rectangle((52, 429, 397, 655), outline=accent, width=2)
        chip(canvas, 62, 440, reference["label"], INK, dark=False)
        chip(canvas, 472, 45, frames["result"]["label"], accent)
        draw.line(((409, 548), (476, 548)), fill=accent, width=5)
        draw.polygon(((480, 548), (466, 538), (466, 558)), fill=accent)
    elif "control" in frames:
        control = frames["control"]
        inset = framed(base, control, (344, 157))
        canvas.paste(inset, (53, 515))
        draw.rounded_rectangle((52, 514, 397, 672), radius=3, outline=accent, width=2)
        if control.get("label"):
            chip(canvas, 62, 524, control["label"], INK, dark=False)
    return canvas


def travel(base, job, accent):
    frame = job["frames"]["scene"]
    photo = framed(base, frame, SIZE)
    side = job.get("text_side", "left")
    if side not in ("left", "right"):
        raise ValueError("text_side must be left or right.")
    mask = Image.new("L", (SIZE[0], 1))
    mask.putdata([round(217 * max(0, 1 - x / 1000) ** 1.3) for x in range(SIZE[0])])
    if side == "right":
        mask = ImageOps.mirror(mask)
    canvas = Image.composite(Image.new("RGB", SIZE, "#11191C"), photo, mask.resize(SIZE))
    draw = ImageDraw.Draw(canvas)
    # Right placement starts above YouTube's duration overlay.
    x = 58 if side == "left" else 610
    place = job["place"]
    label = place["country"].upper()
    label_face = font(33)
    lines, face = fit_lines(draw, place["city"].upper(), 590, 148, 78, serif=True)
    y = 552 - len(lines) * round(face.size * 1.05)
    draw.rectangle((x, y - 70, x + 47, y - 65), fill=accent)
    draw.text((x, y - 49), label, font=label_face, fill=accent, anchor="lt")
    text_block(draw, (x, y), lines, face)
    return canvas


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
            handle.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def jpeg_bytes(canvas):
    for quality in (94, 88, 82, 76):
        buffer = io.BytesIO()
        canvas.save(buffer, "JPEG", quality=quality, optimize=True, subsampling=0)
        if buffer.tell() < MAX_BYTES:
            return buffer.getvalue()
    raise ValueError("JPEG exceeds the 2 MB export target.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="Output JPG path.")
    args = parser.parse_args()
    base = args.job.resolve().parent
    try:
        job = json.loads(args.job.read_text(encoding="utf-8-sig"))
        if job["status"] not in ("ready_to_render", "reference_only"):
            raise ValueError(f"Resolve the job status before rendering: {job['status']}")
        if args.out.suffix.lower() not in (".jpg", ".jpeg"):
            raise ValueError("--out must end in .jpg or .jpeg.")
        out = args.out.resolve()
        mobile = out.with_name(out.stem + "-mobile.jpg")
        inputs = {args.job.resolve()}
        inputs.update((base / frame["path"]).resolve() for frame in job["frames"].values())
        inputs.update((base / product["logo"]).resolve() for product in job.get("products", []) if product.get("logo"))
        if {out, mobile} & inputs:
            raise ValueError("Choose output filenames that differ from the inputs.")
        accent = ImageColor.getrgb(job.get("accent", "#8FE8F0"))
        category = job["category"]
        if category not in ("tutorial", "travel"):
            raise ValueError("category must be tutorial or travel.")
        compose = tutorial if category == "tutorial" else travel
        canvas = compose(base, job, accent)
        full_bytes = jpeg_bytes(canvas)
        mobile_bytes = jpeg_bytes(canvas.resize(MOBILE, Image.Resampling.LANCZOS))
        atomic_write(out, full_bytes)
        atomic_write(mobile, mobile_bytes)
        print(json.dumps({"status": "needs_review", "thumbnail": str(out), "mobile": str(mobile)}))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
