#!/usr/bin/env python3
"""bench scorer: quality metrics for one rendered clip of a bench case.

  python3 bench/score.py --clip out.mp4 --case aisyah-tex-10s [--out-dir DIR]
      [--compare-ref other_cast.png] [--no-whisper] [--no-sync]

Metrics (written to DIR/metrics.json, default: next to the clip as <clip>.metrics.json):
- grid_leak: the storyboard grid shows up inside frames (stacked or tiled panels). A frame is flagged when the image
  jumps across a whole row or column at 1/2 or 1/3 of its height or width (seam score = jump at the line / typical
  jump nearby). The clip leaks when the median frame score passes SEAM_LEAK. Measured on iteration-01: leaking
  clips 10-16, clean clips about 2.
- speech: faster-whisper medium.en transcript; recall of each quoted line in the prompt.
- identity: OpenCV YuNet faces + SFace embeddings. Per cast member, the cosine of clip faces to the faces on its
  reference picture (p90 over sampled frames), the share of frames where the member is found (cosine >= FACE_MATCH),
  and drift (std of the per-frame best cosine over frames where found). --compare-ref adds the same p90 against a
  picture of someone else, so right-vs-wrong can be checked.
- sync: a lip-sync ruler (external SyncNet-style ruler, optional) for dialogue cases.
- product: DINOv2 presence of the product reference inside the case's product_windows (product.py).
Face models: ~/.cache/h3-speed/{yunet,sface}.onnx from github.com/opencv/opencv_zoo (Apache-2.0).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CASES = Path(__file__).with_name("cases.json")
MODELS = Path.home() / ".cache/h3-speed"
SYNC_PY = Path.home() / ".venvs/h3-lipsync/bin/python"
SEAM_LEAK = 6.0
FACE_MATCH = 0.5  # SFace cosine. OpenCV suggests 0.363, but generated faces of different people reach 0.45 (iteration-01: Leila vs Aisyah/Tex)
SAMPLE_FPS = 2.0
OPENING_SAMPLES = 2  # first second at SAMPLE_FPS


# ---------- pure functions (tested) ----------

def seam_score(gray: np.ndarray) -> float:
    """Largest jump across a full row/column at 1/2, 1/3 or 2/3 of the frame, relative to nearby rows/columns."""
    g = np.asarray(gray, np.float32)
    best = 0.0
    for img in (g, g.T):
        L = img.shape[0]
        win = max(2, int(0.02 * L))
        for k in (2, 3):
            for j in range(1, k):
                c = int(L * j / k)
                for y in range(max(21, c - win), min(L - 21, c + win)):
                    jump = np.abs(img[y + 1] - img[y - 1]).mean()
                    ref = np.median([np.abs(img[t + 1] - img[t - 1]).mean() for t in range(y - 20, y + 20, 4)])
                    best = max(best, float(jump / (ref + 1e-3)))
    return best


def grid_leak(scores: list[float], threshold: float = SEAM_LEAK, opening: int = OPENING_SAMPLES) -> dict:
    """leak: the grid shows through most of the clip. opening_leak: the clip opens on the stacked storyboard panels
    (iteration-02: the 6-step baseline and the 2-step draft both did, for under a second; the median missed it)."""
    s = np.asarray(scores, float)
    med = float(np.median(s)) if len(s) else 0.0
    head = float(s[:opening].max()) if len(s) else 0.0
    return {"leak": med > threshold, "median_seam": round(med, 2),
            "opening_leak": head > threshold, "opening_seam": round(head, 2),
            "frames_flagged": round(float((s > threshold).mean()) if len(s) else 0.0, 3), "frames": int(len(s))}


def quoted_lines(prompt: str) -> list[str]:
    tagged = re.findall(r"<d>\[[^\]]*\]\s*(.*?)</d>", prompt, re.S)  # MiniMax six-section prompts
    found = tagged or re.findall(r'"([^"]+)"', prompt)
    return [m.strip() for m in found if m.strip()]


_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
        "seventeen eighteen nineteen".split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
NUMBER_WORDS = {w: str(i) for i, w in enumerate(_ONES)} | {w: str(20 + 10 * i) for i, w in enumerate(_TENS)}


def _words(text: str) -> list[str]:
    """Lower-case words with number words mapped to digits (Whisper writes "30 ringgit" for "thirty ringgit")."""
    return [NUMBER_WORDS.get(w, w) for w in re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))]


def line_recall(line: str, transcript: str) -> float:
    """Share of the line's words found, in order, in the transcript (greedy subsequence match)."""
    want, have = _words(line), _words(transcript)
    if not want:
        return 1.0
    i = hit = 0
    for w in want:
        j = i
        while j < len(have) and have[j] != w:
            j += 1
        if j < len(have):
            hit += 1
            i = j + 1
    return hit / len(want)


def identity_stats(per_frame_best: list[float | None], match: float = FACE_MATCH) -> dict:
    vals = np.array([v for v in per_frame_best if v is not None], float)
    n = len(per_frame_best)
    found = vals[vals >= match] if len(vals) else vals
    return {"p90_cos": round(float(np.percentile(vals, 90)), 3) if len(vals) else None,
            "found_share": round(len(found) / n, 3) if n else 0.0,
            "drift_std": round(float(found.std()), 3) if len(found) > 1 else None}


def duplicate_cast(per_frame_counts: list[int], opening: int = OPENING_SAMPLES) -> dict:
    """A cast member matched two or more times in one frame: a collage leak of the sheet (soft blends have no seam).
    iteration-02: the 2-step draft opens with Aisyah three times in one frame."""
    c = np.asarray(per_frame_counts, int)
    return {"dup_share": round(float((c >= 2).mean()), 3) if len(c) else 0.0,
            "opening_dup": bool((c[:opening] >= 2).any()) if len(c) else False}


# ---------- media ----------

def sample_frames(clip: Path, fps: float = SAMPLE_FPS) -> list[np.ndarray]:
    import cv2
    cap = cv2.VideoCapture(str(clip))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, int(round(src_fps / fps)))
    frames = []
    for i in range(0, n, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    return frames


class Faces:
    def __init__(self) -> None:
        import cv2
        self.cv2 = cv2
        self.det = cv2.FaceDetectorYN.create(str(MODELS / "yunet.onnx"), "", (320, 320), 0.8)
        self.rec = cv2.FaceRecognizerSF.create(str(MODELS / "sface.onnx"), "")

    def embed(self, img: np.ndarray, min_px: int = 40) -> list[np.ndarray]:
        h, w = img.shape[:2]
        s = min(1.0, 1600 / max(h, w))
        if s < 1.0:
            img = self.cv2.resize(img, (int(w * s), int(h * s)))
        self.det.setInputSize((img.shape[1], img.shape[0]))
        _, faces = self.det.detect(img)
        out = []
        for f in faces if faces is not None else []:
            if min(f[2], f[3]) < min_px:
                continue
            e = self.rec.feature(self.rec.alignCrop(img, f)).ravel()
            out.append(e / (np.linalg.norm(e) + 1e-9))
        return out

    def ref(self, path: Path) -> np.ndarray | None:
        embs = self.embed(self.cv2.imread(str(path)))
        if not embs:
            return None
        m = np.mean(embs, 0)
        return m / (np.linalg.norm(m) + 1e-9)


def per_frame_count(frame_embs: list[list[np.ndarray]], ref: np.ndarray, match: float = FACE_MATCH) -> list[int]:
    return [sum(float(e @ ref) >= match for e in embs) for embs in frame_embs]


def per_frame_best(frame_embs: list[list[np.ndarray]], ref: np.ndarray) -> list[float | None]:
    return [max(float(e @ ref) for e in embs) if embs else None for embs in frame_embs]


def transcribe(clip: Path) -> str:
    from faster_whisper import WhisperModel
    model = WhisperModel("medium.en", compute_type="int8")
    segs, _ = model.transcribe(str(clip), language="en")
    return " ".join(s.text.strip() for s in segs)


def run_sync(clip: Path, out_dir: Path) -> dict | None:
    if not SYNC_PY.exists():
        return {"error": f"missing {SYNC_PY}"}
    d = out_dir / "sync"
    r = subprocess.run([str(SYNC_PY), str(ROOT / "scripts/h3-lipsync/eval_sync.py"), "--video", str(clip),
                        "--out-dir", str(d)], capture_output=True, text=True)
    if r.returncode != 0:
        return {"error": (r.stderr or r.stdout).strip().splitlines()[-1:]}
    m = json.loads((d / "metrics.json").read_text())
    return {k: m.get(k) for k in ("sync_score", "peak_lag", "windows_in_sync", "motion_share", "silent_motion")}


def score(clip: Path, case: dict, compare_ref: Path | None, whisper: bool, sync: bool, out_dir: Path,
          product: bool = True) -> dict:
    import cv2
    frames = sample_frames(clip)
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    out: dict = {"clip": str(clip), "case": case["id"], "grid": grid_leak([seam_score(g) for g in grays])}

    if case.get("cast"):
        faces = Faces()
        frame_embs = [faces.embed(f) for f in frames]
        ident = {}
        for name, idx in case["cast"].items():
            ref = faces.ref(ROOT / case["refs"][idx])
            ident[name] = (identity_stats(per_frame_best(frame_embs, ref))
                           | duplicate_cast(per_frame_count(frame_embs, ref))) if ref is not None else {"error": "no face on ref"}
        if compare_ref:
            other = faces.ref(compare_ref)
            ident["_compare_ref"] = identity_stats(per_frame_best(frame_embs, other)) if other is not None else {"error": "no face"}
            ident["_compare_ref"]["path"] = str(compare_ref)
        out["identity"] = ident

    lines = quoted_lines((ROOT / case["prompt"]).read_text())
    if lines and whisper:
        text = transcribe(clip)
        rec = [round(line_recall(l, text), 3) for l in lines]
        out["speech"] = {"transcript": text, "lines": lines, "recall": rec,
                         "lines_found": sum(r >= 0.6 for r in rec), "lines_total": len(lines)}
    if lines and sync:
        out["sync"] = run_sync(clip, out_dir)
    if case.get("product") is not None and product:
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from product import embedder, window_stats
        emb = embedder()
        ref = emb.ref(ROOT / case["refs"][case["product"]])
        scores = [emb.frame_score(f, ref) for f in frames]
        times = [i / SAMPLE_FPS for i in range(len(frames))]
        out["product"] = window_stats(times, scores, case.get("product_windows") or [[0.0, 1e9]]) | {
            "per_frame": [round(s, 3) for s in scores]}
    else:
        out["product"] = None
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True, type=Path)
    ap.add_argument("--case", required=True)
    ap.add_argument("--cases", type=Path, default=CASES)
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--compare-ref", type=Path)
    ap.add_argument("--no-whisper", action="store_true")
    ap.add_argument("--no-sync", action="store_true")
    ap.add_argument("--no-product", action="store_true")
    a = ap.parse_args()
    cases = {c["id"]: c for c in json.loads(a.cases.read_text())["cases"]}
    case = cases[a.case]
    out_dir = a.out_dir or a.clip.with_suffix("")
    out_dir.mkdir(parents=True, exist_ok=True)
    m = score(a.clip.resolve(), case, a.compare_ref, not a.no_whisper, not a.no_sync, out_dir,
              not a.no_product)
    (out_dir / "metrics.json").write_text(json.dumps(m, indent=2))
    print(json.dumps({k: v for k, v in m.items() if k not in ("speech", "product")} | (
        {"speech": {k: m["speech"][k] for k in ("recall", "lines_found", "lines_total")}} if "speech" in m else {}),
        indent=1))
    if m.get("product"):
        print(json.dumps({"product": {k: v for k, v in m["product"].items() if k != "per_frame"}}, indent=1))


if __name__ == "__main__":
    main()
