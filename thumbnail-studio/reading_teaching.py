"""Render a book reading or lesson thumbnail from a local JSON job."""
import argparse
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from render import MOBILE, SIZE, atomic_write, fit_lines, font as load_font, framed, jpeg_bytes

PAPER = "#FFF6E7"
CANVAS = {"reading": "#251E19", "teaching": "#152D26"}


class Layout:
    """Keep the geometry and type shared by JPEG and Canva imports."""

    def __init__(self, background):
        self.background = background
        self.image = Image.new("RGB", SIZE, background)
        self.draw = ImageDraw.Draw(self.image)
        self.items = []

    def rect(self, name, xywh, color):
        x, y, w, h = xywh
        self.draw.rectangle((x, y, x + w - 1, y + h - 1), fill=color)
        self.items.append(("rect", name, xywh, color))

    def picture(self, name, xywh, picture):
        self.image.paste(picture, xywh[:2])
        self.items.append(("image", name, xywh, picture))

    def text(self, name, value, x, y, width, color, size, minimum, *,
             serif=False, max_lines=1, vertical_center=False):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} needs text.")
        value = " ".join(value.split())
        lines, font = fit_lines(self.draw, value, width, size, minimum, serif=serif)
        if max_lines == 1 and len(lines) > 1:
            for single_size in range(font.size, minimum - 1, -2):
                font = load_font(single_size, serif)
                if self.draw.textlength(value, font=font) <= width:
                    lines = [value]
                    break
            else:
                raise ValueError(f"Shorten {name}: {value!r}")
        line_height = round(font.size * 1.18)
        if vertical_center:
            y -= (len(lines) * line_height) // 2
        for line in lines:
            self.draw.text((x, y), line, font=font, fill=color, anchor="lt")
            self.items.append(("text", name, (x, y, width, line_height),
                               (line, font.size, serif, color)))
            y += line_height


def reading(base, job):
    layout = Layout(CANVAS["reading"])
    photo_box = (580, 150, 642, 420)
    frame = job.get("frame")
    if frame:
        layout.picture("Reading still", photo_box, framed(base, frame, photo_box[2:]))
    elif job["status"] == "reference_only":
        layout.rect("Replace with reading still", photo_box, "#493B30")
        layout.text("Placeholder", "ADD READING STILL", 712, 342, 360, PAPER, 30, 26)
    else:
        raise ValueError("Provide a still from the reading.")
    gold = "#E8BA82"
    layout.text("Author", job["author"].upper(), 70, 182, 480, gold, 32, 24)
    layout.text("Book title", job["book"], 66, 346, 477, PAPER, 98, 50,
                serif=True, max_lines=2, vertical_center=True)
    layout.text("Chapter or scene", job["section"], 70, 489, 480, gold, 44, 28)
    return layout


def teaching(job):
    layout = Layout(CANVAS["teaching"])
    mint = "#BCE5D3"
    dark = "#153128"
    layout.text("Lesson topic", job["topic"].upper(), 70, 182, 506, mint, 30, 24)
    layout.text("Lesson headline", job["headline"], 66, 365, 502, PAPER, 94, 58,
                max_lines=2, vertical_center=True)
    examples = job["examples"]
    if len(examples) not in (1, 2):
        raise ValueError("Use one or two examples.")
    layout.rect("Example panel", (606, 126, 616, 468), "#EDF7EF")
    if len(examples) == 2:
        layout.rect("Example separator", (656, 357, 516, 2), "#97B5A7")
        rows = (181, 406)
    else:
        rows = (276,)
    for example, y in zip(examples, rows):
        layout.text("Example label", example["label"].upper(), 655, y, 517,
                    "#355A4B", 29, 22)
        layout.text("Example text", example["text"], 651, y + 51, 521,
                    dark, 72, 39)
    return layout


def canva_deck(layout):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR
    from pptx.util import Inches, Pt

    def unit(px):
        return Inches(px / 96)

    def rgb(value):
        return RGBColor.from_string(value.removeprefix("#"))

    presentation = Presentation()
    presentation.slide_width, presentation.slide_height = map(unit, SIZE)
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(layout.background)
    for kind, name, xywh, payload in layout.items:
        box = list(map(unit, xywh))
        if kind == "rect":
            shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *box)
            shape.fill.solid()
            shape.fill.fore_color.rgb = rgb(payload)
            shape.line.fill.background()
        elif kind == "image":
            bitmap = io.BytesIO()
            payload.save(bitmap, "JPEG", quality=94)
            bitmap.seek(0)
            shape = slide.shapes.add_picture(bitmap, *box)
        else:
            line, size, serif, color = payload
            # Office positions text by its line box. Pillow uses the ink bounds.
            box[1] -= unit(round(size * 0.12))
            shape = slide.shapes.add_textbox(*box)
            frame = shape.text_frame
            frame.margin_left = frame.margin_right = 0
            frame.margin_top = frame.margin_bottom = 0
            frame.word_wrap = False
            frame.vertical_anchor = MSO_ANCHOR.TOP
            run = frame.paragraphs[0].add_run()
            run.text = line
            run.font.name = "Georgia" if serif else "Arial"
            run.font.size = Pt(size * 0.75)
            run.font.bold = True
            run.font.color.rgb = rgb(color)
        shape.name = name
    output = io.BytesIO()
    presentation.save(output)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="Output JPG path.")
    parser.add_argument("--pptx", type=Path, help="Optional editable Canva import.")
    args = parser.parse_args()
    try:
        job_path = args.job.resolve()
        job = json.loads(job_path.read_text(encoding="utf-8-sig"))
        if job["status"] not in ("ready_to_render", "reference_only"):
            raise ValueError(f"Resolve job status first: {job['status']}")
        out = args.out.resolve()
        mobile = out.with_name(out.stem + "-mobile.jpg")
        deck = args.pptx.resolve() if args.pptx else None
        outputs = {out, mobile}
        inputs = {job_path}
        if job.get("frame"):
            inputs.add((job_path.parent / job["frame"]["path"]).resolve())
        if out.suffix.lower() not in (".jpg", ".jpeg") or (deck and deck.suffix.lower() != ".pptx"):
            raise ValueError("Use .jpg for --out and .pptx for --pptx.")
        if deck:
            outputs.add(deck)
        if outputs & inputs:
            raise ValueError("Output paths must differ from inputs.")
        if job["category"] == "reading":
            layout = reading(job_path.parent, job)
        elif job["category"] == "teaching":
            layout = teaching(job)
        else:
            raise ValueError("category must be reading or teaching.")
        deck_bytes = canva_deck(layout) if deck else None
        atomic_write(out, jpeg_bytes(layout.image))
        atomic_write(mobile, jpeg_bytes(layout.image.resize(MOBILE, Image.Resampling.LANCZOS)))
        if deck:
            atomic_write(deck, deck_bytes)
        result = {"status": "needs_review", "thumbnail": str(out), "mobile": str(mobile)}
        if deck:
            result["pptx"] = str(deck)
        print(json.dumps(result))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"{error}\n")
    except ModuleNotFoundError as error:
        if error.name != "pptx":
            raise
        parser.exit(2, "Install python-pptx to create a Canva import deck.\n")


if __name__ == "__main__":
    main()
