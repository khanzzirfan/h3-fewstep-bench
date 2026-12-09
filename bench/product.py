"""Product presence for the bench: is the reference product on screen when the shot list says it should be?

DINOv2 ViT-S/14 (Apache-2.0, torch.hub, ~90 MB, runs on Apple MPS or CPU). The product photo is cropped to its
foreground and embedded once. Each sampled frame is cut into square windows at a few scales; the frame's score is
the best cosine between the product and any window. A case lists the seconds where the product must appear
(`product_windows`); a window passes when its best frame clears PRODUCT_MATCH, and its coverage is the share of its
frames that clear it.

Calibrated 2026-12-09 on the 13 iteration-03 clips: frames with no bottle (all Aisyah clips, AnyFlow s42 early shots)
peak at 0.27; bottle in hand scores 0.30-0.60; the bottle-alone shot 0.76-0.83. Limit: a tiny, simplified bottle
(Turbo s7 at 1 s, about 60 px) scores 0.14 and is missed.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

PRODUCT_MATCH = 0.30  # DINOv2 CLS cosine; no-product frames peak at 0.27 (iteration-03)
SCALES = (0.18, 0.3, 0.45, 0.65, 0.9)  # window side as a share of the frame's short side
STRIDE = 0.5  # window step as a share of the window side
INPUT = 224


def window_boxes(h: int, w: int, scales=SCALES, stride=STRIDE) -> list[tuple[int, int, int, int]]:
    """Square windows (x0, y0, x1, y1) covering the frame at each scale, last row/column flush with the edge."""
    boxes = []
    short = min(h, w)
    for s in scales:
        side = max(16, int(short * s))
        step = max(1, int(side * stride))
        xs = list(range(0, max(1, w - side + 1), step))
        ys = list(range(0, max(1, h - side + 1), step))
        if xs[-1] != w - side:
            xs.append(max(0, w - side))
        if ys[-1] != h - side:
            ys.append(max(0, h - side))
        boxes += [(x, y, x + side, y + side) for y in ys for x in xs]
    return boxes


def foreground_crop(img: np.ndarray, bg_tol: int = 18) -> np.ndarray:
    """Crop a product photo to its non-background box (background = the median corner colour) and pad it square."""
    corners = np.stack([img[0, 0], img[0, -1], img[-1, 0], img[-1, -1]]).astype(int)
    bg = np.median(corners, axis=0)
    mask = np.abs(img.astype(int) - bg).max(axis=2) > bg_tol
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return img
    crop = img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape[:2]
    side = max(h, w)
    out = np.empty((side, side, 3), dtype=img.dtype)
    out[:] = bg.astype(img.dtype)
    out[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = crop
    return out


def window_stats(times: list[float], frame_scores: list[float], windows: list[list[float]],
                 match: float = PRODUCT_MATCH) -> dict:
    """Per expected window: best score of the frames inside it and pass/fail; plus the clip-wide numbers."""
    per = []
    for t0, t1 in windows:
        inside = [s for t, s in zip(times, frame_scores) if t0 <= t < t1]
        best = max(inside) if inside else None
        per.append({"window": [t0, t1], "best": None if best is None else round(best, 3),
                    "found": best is not None and best >= match,
                    "coverage": round(sum(s >= match for s in inside) / len(inside), 2) if inside else None})
    return {"max": round(max(frame_scores), 3) if frame_scores else None,
            "frames_found": sum(s >= match for s in frame_scores), "frames": len(frame_scores),
            "windows_found": sum(p["found"] for p in per), "windows_total": len(per), "windows": per,
            "match": match}


class ProductEmbedder:
    def __init__(self) -> None:
        import torch
        self.torch = torch
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.model = torch.hub.load("facebookresearch/dinov2", "dinov2_vits14", trust_repo=True).to(self.device).eval()
        self.mean = torch.tensor([0.485, 0.456, 0.406], device=self.device).view(1, 3, 1, 1)
        self.std = torch.tensor([0.229, 0.224, 0.225], device=self.device).view(1, 3, 1, 1)

    def embed(self, rgb_crops: list[np.ndarray], batch: int = 64) -> np.ndarray:
        import cv2
        torch = self.torch
        outs = []
        for i in range(0, len(rgb_crops), batch):
            arr = np.stack([cv2.resize(c, (INPUT, INPUT), interpolation=cv2.INTER_AREA) for c in rgb_crops[i:i + batch]])
            x = torch.from_numpy(arr).to(self.device).permute(0, 3, 1, 2).float() / 255.0
            with torch.no_grad():
                e = self.model((x - self.mean) / self.std)
            outs.append(torch.nn.functional.normalize(e, dim=-1).cpu().numpy())
        return np.concatenate(outs)

    def ref(self, path: Path) -> np.ndarray:
        import cv2
        img = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
        return self.embed([foreground_crop(img)])[0]

    def frame_score(self, bgr: np.ndarray, ref: np.ndarray) -> float:
        import cv2
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        crops = [rgb[y0:y1, x0:x1] for x0, y0, x1, y1 in window_boxes(*rgb.shape[:2])]
        return float((self.embed(crops) @ ref).max())


@lru_cache(maxsize=1)
def embedder() -> ProductEmbedder:
    return ProductEmbedder()
