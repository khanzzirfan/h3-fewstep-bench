#!/usr/bin/env python3
"""Fill the six-section (MiniMax Ref2VA guide) templates for portrait and landscape. Only framing words differ."""
from pathlib import Path
HERE = Path(__file__).parent
FILL = {
    "portrait": {
        "FRAME": "composed for a vertical 9:16 portrait frame",
        "WIDE": "The tall frame keeps her full figure centred with the arches rising above her.",
        "MEDIUM": "The tall frame holds the subject centred from the waist up.",
        "CLOSE": "The tall frame is filled by the face and shoulders, centred.",
        "PRODUCT": "The tall frame centres the object with space above it.",
    },
    "landscape": {
        "FRAME": "composed for a horizontal 16:9 landscape frame",
        "WIDE": "The wide frame places her on the left third with the colonnade stretching across the width.",
        "MEDIUM": "The wide frame places the subject on one third with the surroundings visible across the width.",
        "CLOSE": "The wide frame holds the face and shoulders on one third with soft background across the rest.",
        "PRODUCT": "The wide frame places the object on one third with the setting visible beside it.",
    },
}
for t in sorted(HERE.glob("*.tmpl")):
    for orient, fill in FILL.items():
        txt = t.read_text()
        for k, v in fill.items():
            txt = txt.replace("{" + k + "}", v)
        assert "{" not in txt, (t, orient)
        out = HERE / f"{t.stem}-{orient}.txt"
        out.write_text(txt)
        dd = txt.split("detailed_description:")[1].split("overall_soundscape:")[0]
        print(out.name, "detailed_description words:", len(dd.split()))
