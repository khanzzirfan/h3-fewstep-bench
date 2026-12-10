"""Unit tests for the pure parts of the bench scorer (no models, no media)."""
import json
from pathlib import Path

import numpy as np

import score

HERE = Path(__file__).parent


def _texture(seed, h, w):
    rng = np.random.default_rng(seed)
    base = rng.normal(128, 30, (h // 16, w // 16)).astype(np.float32)
    import cv2
    return cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)  # smooth inside a panel, like a real image


def test_seam_score_flags_stacked_panels():
    h, w = 336, 192
    stacked = np.vstack([_texture(1, h // 3, w) + 40, _texture(2, h // 3, w) - 40, _texture(3, h - 2 * (h // 3), w)])
    smooth = np.tile(np.linspace(40, 200, h, dtype=np.float32)[:, None], (1, w))
    assert score.seam_score(stacked) > score.SEAM_LEAK
    assert score.seam_score(smooth) < score.SEAM_LEAK


def test_grid_leak_uses_median():
    assert score.grid_leak([10, 12, 1, 15])["leak"] is True
    assert score.grid_leak([1, 2, 20, 1.5])["leak"] is False


def test_grid_opening_leak():
    g = score.grid_leak([14, 2, 1.5, 2, 1.8])
    assert g["leak"] is False and g["opening_leak"] is True and g["opening_seam"] == 14
    assert score.grid_leak([2, 1.5, 14, 2, 1.8])["opening_leak"] is False


def test_quoted_lines_and_recall():
    p = 'TEX says: "Howdy!" HARD CUT. AISYAH says: "Thirty ringgit."'
    assert score.quoted_lines(p) == ["Howdy!", "Thirty ringgit."]
    assert score.line_recall("Thirty ringgit.", "she said thirty ringgit please") == 1.0
    assert score.line_recall("No sir. Thirty!", "no 30") == 2 / 3
    assert score.line_recall("Howdy!", "hello there") == 0.0
    assert score.line_recall("Thirteen? Great price!", "13? Great price.") == 1.0


def test_identity_stats():
    s = score.identity_stats([0.6, None, 0.2, 0.7], match=0.5)
    assert s["found_share"] == 0.5 and s["drift_std"] == 0.05
    assert score.identity_stats([None, None])["p90_cos"] is None


def test_cases_file_is_consistent():
    root = HERE.parent
    cases = json.loads((HERE / "cases.json").read_text())["cases"]
    assert len(cases) == 14 and len({c["id"] for c in cases}) == 14
    for c in cases:
        assert (root / c["prompt"]).is_file(), c["prompt"]
        assert (c["frames"] - 5) % 17 == 0, c["id"]
        if "size" in c:
            w, h = map(int, c["size"].split("x"))
            assert w % 16 == 0 and h % 16 == 0 and {w, h} == {768, 1344}, c["id"]
        n_pictures = len(c["refs"])
        text = (root / c["prompt"]).read_text()
        assert f"<Picture {n_pictures}>" in text and f"<Picture {n_pictures + 1}>" not in text, c["id"]
        for idx in list(c["cast"].values()) + ([c["product"]] if c["product"] is not None else []):
            assert 0 <= idx < n_pictures, c["id"]


def test_duplicate_cast():
    d = score.duplicate_cast([3, 1, 1, 0, 1])
    assert d["opening_dup"] is True and d["dup_share"] == 0.2
    assert score.duplicate_cast([1, 1, 2])["opening_dup"] is False


def test_product_window_boxes_cover_frame():
    import product
    boxes = product.window_boxes(1344, 768)
    assert all(0 <= x0 < x1 <= 768 and 0 <= y0 < y1 <= 1344 and x1 - x0 == y1 - y0 for x0, y0, x1, y1 in boxes)
    for s in product.SCALES:  # each scale reaches the bottom-right corner
        side = int(768 * s)
        assert (768 - side, 1344 - side, 768, 1344) in boxes


def test_product_foreground_crop():
    import product
    img = np.full((100, 60, 3), 250, np.uint8)
    img[20:80, 10:40] = (200, 20, 120)
    out = product.foreground_crop(img)
    assert out.shape == (60, 60, 3)
    assert (out[:, 15:45] == (200, 20, 120)).all() and (out[:, :15] == 250).all()


def test_product_window_stats():
    import product
    times = [0, 0.5, 1, 1.5, 7, 7.5, 8]
    scores = [0.1, 0.4, 0.2, 0.1, 0.8, 0.8, 0.1]
    st = product.window_stats(times, scores, [[0, 2], [6.5, 9.5], [3, 4]], match=0.3)
    assert st["windows_found"] == 2 and st["windows_total"] == 3 and st["frames_found"] == 3
    assert st["windows"][0]["coverage"] == 0.25 and st["windows"][1]["coverage"] == 0.67
    assert st["windows"][2]["best"] is None and st["windows"][2]["found"] is False


def test_product_windows_inside_clip():
    cases = json.loads((HERE / "cases.json").read_text())["cases"]
    for c in cases:
        for t0, t1 in c.get("product_windows", []):
            assert c["product"] is not None and 0 <= t0 < t1 <= c["frames"] / 24 + 0.5, c["id"]


def test_quoted_lines_reads_d_tags():
    p = 'A says, <d>[English] Okay. This is it.</d> B says, <d>[English] No sir. Thirty!</d> "ignored"'
    assert score.quoted_lines(p) == ["Okay. This is it.", "No sir. Thirty!"]
    assert score.quoted_lines('she says: "Howdy!"') == ["Howdy!"]
