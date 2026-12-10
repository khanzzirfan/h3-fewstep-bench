#!/usr/bin/env python3
"""Labelled side-by-side comparison video: an inputs card, then N clips in one frame with a stat line each.

    python3 tools/compare_video.py spec.json out.mp4

spec.json:
{
  "title": "...", "subtitle": "...", "footer": "...",
  "inputs": {"seconds": 3, "title": "Inputs", "items": [{"image": "a.png", "label": "<Picture 1> storyboard"}],
             "note": "prompt excerpt"},
  "panels": [{"clip": "a.mp4", "label": "Pika Flex 6-step", "stats": "503 s render", "badge": "grid leak",
              "ok": true, "audio": false}],
  "times": [0.5, 2.5]            # optional: also write one still per time as out-tNN.jpg (for papers)
}
A panel with "ok": false gets a red badge. The audio panel ("audio": true) gives the sound track; its label says so.
Needs ffmpeg and Pillow. Fonts: Helvetica on macOS, DejaVu elsewhere.
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (13, 17, 23)
FG = (240, 242, 245)
MUTED = (139, 148, 158)
OK = (46, 160, 67)
BAD = (218, 54, 51)
CHIP = (33, 38, 45)
ACCENT = (88, 166, 255)


def font(size, bold=False):
    for path, idx in (("/System/Library/Fonts/HelveticaNeue.ttc", 1 if bold else 0),
                      ("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), 0)):
        if os.path.exists(path):
            return ImageFont.truetype(path, size, index=idx)
    return ImageFont.load_default()


def layout(n, top=150, bottom=70, margin=60, gap=24, chip=46, stats=70, aspect=768 / 1344):
    """Panel boxes (x, y, w, h) for n portrait clips, centred."""
    avail_h = H - top - bottom - chip - stats
    w = min((W - 2 * margin - gap * (n - 1)) / n, avail_h * aspect)
    w = int(w) // 2 * 2
    h = int(w / aspect) // 2 * 2
    total = n * w + (n - 1) * gap
    x0 = (W - total) // 2
    return [(x0 + i * (w + gap), top + chip, w, h) for i in range(n)]


def text_w(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def header(d, spec):
    d.text((60, 40), spec["title"], fill=FG, font=font(44, True))
    if spec.get("subtitle"):
        d.text((60, 98), spec["subtitle"], fill=MUTED, font=font(24))
    if spec.get("footer"):
        f = font(20)
        d.text((W - 60 - text_w(d, spec["footer"], f), H - 44), spec["footer"], fill=MUTED, font=f)


def frame_card(spec, boxes):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    header(d, spec)
    for p, (x, y, w, h) in zip(spec["panels"], boxes):
        d.rounded_rectangle((x, y - 46, x + w, y - 6), 8, fill=CHIP)
        label = p["label"] + ("  ·  audio" if p.get("audio") else "")
        f = font(22, True)
        while text_w(d, label, f) > w - 20 and f.size > 14:
            f = font(f.size - 1, True)
        d.text((x + 10, y - 40), label, fill=ACCENT if p.get("audio") else FG, font=f)
        d.rectangle((x - 2, y - 2, x + w + 1, y + h + 1), outline=OK if p.get("ok", True) else BAD, width=3)
        fs = font(20)
        d.text((x, y + h + 10), p.get("stats", ""), fill=FG, font=fs)
        if p.get("badge"):
            fb = font(19, True)
            bw = text_w(d, p["badge"], fb) + 20
            d.rounded_rectangle((x, y + h + 38, x + bw, y + h + 66), 6, fill=OK if p.get("ok", True) else BAD)
            d.text((x + 10, y + h + 41), p["badge"], fill=(255, 255, 255), font=fb)
    return img


def inputs_card(spec):
    inp = spec["inputs"]
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    header(d, {**spec, "title": inp.get("title", "Inputs")})
    items = inp["items"]
    gap, top, max_h = 30, 190, 640
    thumbs = []
    for it in items:
        im = Image.open(it["image"]).convert("RGB")
        im.thumbnail((10_000, max_h))
        thumbs.append(im)
    scale = min(1.0, (W - 120 - gap * (len(items) - 1)) / sum(t.width for t in thumbs))
    thumbs = [t.resize((int(t.width * scale), int(t.height * scale))) for t in thumbs]
    x = (W - sum(t.width for t in thumbs) - gap * (len(items) - 1)) // 2
    for it, t in zip(items, thumbs):
        img.paste(t, (x, top))
        d.text((x, top + t.height + 12), it["label"], fill=FG, font=font(24, True))
        x += t.width + gap
    if inp.get("note"):
        d.text((60, H - 130), inp["note"], fill=MUTED, font=font(24))
    return img


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(clip):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip],
                         check=True, capture_output=True, text=True).stdout
    return float(out.strip())


def main(spec_path, out):
    spec = json.load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    path = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    for p in spec["panels"]:
        p["clip"] = path(p["clip"])
    for it in spec.get("inputs", {}).get("items", []):
        it["image"] = path(it["image"])
    boxes = layout(len(spec["panels"]))
    dur = min(duration(p["clip"]) for p in spec["panels"])
    audio = next((i for i, p in enumerate(spec["panels"]) if p.get("audio")), None)
    with tempfile.TemporaryDirectory() as tmp:
        card = os.path.join(tmp, "card.png")
        frame_card(spec, boxes).save(card)
        cmd = ["ffmpeg", "-y", "-loop", "1", "-framerate", "24", "-i", card]
        for p in spec["panels"]:
            cmd += ["-i", p["clip"]]
        chain, last = [], "0:v"
        for i, (x, y, w, h) in enumerate(boxes):
            # Letterbox: a landscape clip keeps its shape inside a portrait panel box (portrait clips fill it).
            chain.append(f"[{i + 1}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
                         f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x0d1117,setsar=1[p{i}]")
            chain.append(f"[{last}][p{i}]overlay={x}:{y}:shortest=0[o{i}]")
            last = f"o{i}"
        grid = os.path.join(tmp, "grid.mp4")
        cmd += ["-filter_complex", ";".join(chain), "-map", f"[{last}]"]
        cmd += ["-map", f"{audio + 1}:a"] if audio is not None else ["-an"]
        cmd += ["-t", f"{dur:.3f}", "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-c:a", "aac", "-b:a", "160k", grid]
        run(cmd)
        parts = [grid]
        if spec.get("inputs"):
            icard = os.path.join(tmp, "inputs.png")
            inputs_card(spec).save(icard)
            intro = os.path.join(tmp, "intro.mp4")
            run(["ffmpeg", "-y", "-loop", "1", "-framerate", "24", "-i", icard, "-f", "lavfi", "-i",
                 "anullsrc=r=48000:cl=stereo", "-t", str(spec["inputs"].get("seconds", 3)), "-c:v", "libx264",
                 "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "160k", "-shortest", intro])
            parts = [intro, grid]
        if len(parts) == 1:
            os.replace(grid, out)
        else:
            run(["ffmpeg", "-y", "-i", parts[0], "-i", parts[1], "-filter_complex",
                 "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                 "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
        for t in spec.get("times", []):
            run(["ffmpeg", "-y", "-ss", str(t + spec.get("inputs", {}).get("seconds", 3) * bool(spec.get("inputs"))),
                 "-i", out, "-frames:v", "1", "-q:v", "2", out[:-4] + f"-t{int(t * 10):03d}.jpg"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
