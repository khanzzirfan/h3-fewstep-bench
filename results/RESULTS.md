# Results log (one row per run; past rows are never edited)

Case aisyah-tex-10s unless noted. One L4 unless noted. Quality from `bench/score.py`
(grid median seam > 6 = leak; identity p90 cosine to the cast sheet; wrong-face control = Leila sheet; lines found by
Whisper). Cost = spot time of the whole box run. From iteration-02: Open = opening-second seam (> 6 = the clip opens on stacked
storyboard panels); Habik rows put LEILA in the AISYAH column and leave TEX empty (wrong face = Aisyah sheet).

| Iteration | Run | Engine / weights | Steps | Render s | DiT s | Peak VRAM MiB | Grid leak (seam) | AISYAH | TEX | Wrong face | Lines | Box cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| h3-tiny iteration-03 | — | ComfyUI H3-Tiny 17B FewStep | 6 | 1260 (wall) | | | no (1.7) | 0.69 | 0.61 | 0.42 | 5/5 | |
| 01-tela-l4 | r2 | tela 0.4.27, Sfumato INT4 W4A8 | 6 | 669 | 590 | 18100 | **yes (15.7)** | 0.77 | 0.58 | 0.45 | 5/5 | $0.48 (4 runs) |
| 01-tela-l4 | r3 | tela 0.4.27, official INT8 | 6 | **596** | 505 | 21972 | no (2.5) | 0.77 | 0.68 | 0.45 | 5/5 | ″ |
| 01-tela-l4 | r4 | r2 + DnA ref cache | 6 | 640 | 561 | 18158 | yes | | | | | ″ |
| 01-tela-l4 | r1 | r2, 5 s | 6 | 330 | 265 | 17228 | yes | | | | | ″ |

## Iteration 02 — free wins (g6.2xlarge, one L4, 32 GB RAM; tela 0.4.27, official INT8, Spark on)

| Run | Case, seed | LoRA | Steps | Render s | DiT s | Enc s | Decode s | Grid (seam) | Open | AISYAH / LEILA | TEX | Wrong face | Lines | Box cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p6-aisyah-s42-repro | aisyah 42 | Pika Flex | 6 | 613 | 513 | 59 | 39 | no (2.0) | **yes (26.6)** | 0.77 | 0.65 | 0.45 | 5/5 | $1.00 (11 runs) |
| p6-aisyah-s7 | aisyah 7 | Pika Flex | 6 | 611 | 514 | 57 | 39 | no (2.0) | no (2.0) | 0.70 | 0.71 | 0.47 | 5/5 | ″ |
| t4-aisyah-s42 | aisyah 42 | Pika Flex Turbo 4-step | 4 | **422** | 323 | 57 | 39 | no (1.9) | no (1.9) | 0.69 | 0.65 | 0.47 | 5/5 | ″ |
| t4-aisyah-s7 | aisyah 7 | Turbo 4-step | 4 | 424 | 325 | 59 | 39 | no (1.7) | no (2.2) | 0.67 | 0.71 | 0.42 | 5/5 | ″ |
| t4-aisyah-s42-spark15 | aisyah 42 | Turbo 4-step, Spark top-k 0.15, warmup 0.12 | 4 | **413** | 314 | 59 | 39 | no (1.8) | no (3.0) | 0.71 | 0.65 | 0.46 | 5/5 | ″ |
| t4-aisyah-s42-taylor | aisyah 42 | Turbo 4-step + step cache taylor | 4 | 419 | 325 | 52 | 39 | no (1.8) | no (2.7) | 0.71 | 0.70 | 0.44 | 5/5 | ″ |
| t2-aisyah-s42 | aisyah 42 | Pika Flex Turbo 2-step draft | 2 | 282 | 191 | 50 | 39 | no (1.7) | no (2.5), **soft collage at frame 0 (by eye)** | 0.64 | 0.63 | 0.44 | 5/5 | ″ |
| p6-habik-s42 | habik 42 | Pika Flex | 6 | 615 | 516 | 59 | 39 | no (2.2) | no (2.6) | 0.72 (found 62 %) | | 0.41 | 3/3 | ″ |
| t4-habik-s42 | habik 42 | Turbo 4-step | 4 | **420** | 326 | 52 | 39 | no (2.1) | no (2.2) | 0.68 (43 %) | | 0.37 | 3/3 | ″ |
| t2-habik-s42 | habik 42 | Turbo 2-step draft | 2 | 288 | 191 | 57 | 39 | no (1.7) | no (1.8) | 0.63 (62 %) | | 0.43 | 3/3 | ″ |
| t4-aisyah-s42-text4 | aisyah 42 | Turbo 4-step + `--quant text=int4` | 4 | killed (exit 137, RSS 30.2 GB of 32) | | | | | | | | | | ″ |

Notes: the step cache never skipped (step-to-step change 0.54-0.75 vs threshold 0.22). Same seed is not bit-exact
(repro vs iteration-01 r3 differ; TEX 0.65 vs 0.68), so identity noise is about ±0.04 within a seed and ±0.07 across
seeds. The 6-step baseline at seed 42 opens on stacked panels in both iteration-01 and 02.

## Iteration 03 — few-step comparison on tela v0.5.8 (g6.2xlarge, one L4, 32 GB RAM; official INT8, Spark 0.15, INT8 text encoder unless noted)

Box 2026-12-08 12:23-14:00 UTC, about $1.03 for all 13 runs. Engine render s (excludes model load).

| Run | Case, seed | Method | Render s | DiT s | Enc s | Decode s | Grid (seam) | Open | AISYAH / LEILA | TEX | Wrong face | Lines |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t4-aisyah-s42 | aisyah 42 | Pika Turbo 4-step | 376 | 292 | 45 | 38.2 | **yes (8.8)** | **yes (19.95)** | 0.70 | 0.59 | 0.45 | 5/5 |
| af4-aisyah-s42 | aisyah 42 | AnyFlow 2.0 4-step | 379 | 294 | 46 | 38.2 | no (1.74) | **yes (14.48)** | 0.76 | 0.66 | 0.45 | 5/5 |
| uf4-aisyah-s42 | aisyah 42 | DWD UltraFrame 4-step | 353 | 293 | 46 | 0.6 | no (1.98) | no (1.98) | 0.68 | 0.71 | 0.41 | 5/5 |
| af4-habik-s42 | habik 42 | AnyFlow 2.0 4-step | 379 | 294 | 46 | 38.1 | no (1.94) | no (2.04) | 0.67 (found 67 %) |  | 0.35 | 3/3 |
| t4-habik-s42 | habik 42 | Pika Turbo 4-step | 380 | 295 | 46 | 38.3 | no (1.87) | no (1.91) | 0.69 (found 33 %) |  | 0.33 | 3/3 |
| af4-aisyah-s7 | aisyah 7 | AnyFlow 2.0 4-step | 379 | 294 | 46 | 38.2 | no (1.68) | no (1.85) | 0.78 | 0.71 | 0.49 | 5/5 |
| t4-aisyah-s7 | aisyah 7 | Pika Turbo 4-step | 380 | 295 | 46 | 38.4 | **yes (11.08)** | **yes (21.58)** | 0.69 | 0.61 | 0.44 | 5/5 |
| af4-habik-s7 | habik 7 | AnyFlow 2.0 4-step | 380 | 294 | 46 | 38.3 | no (1.77) | no (2.15) | 0.65 (found 29 %) |  | 0.39 | 3/3 |
| t4-habik-s7 | habik 7 | Pika Turbo 4-step | 380 | 295 | 46 | 37.9 | no (1.87) | no (2.16) | 0.65 (found 38 %) |  | 0.31 | 3/3 |
| uf4-habik-s42 | habik 42 | DWD UltraFrame 4-step | 354 | 294 | 46 | 0.6 | no (1.85) | no (1.58) | 0.69 (found 67 %) |  | 0.40 | 3/3 |
| uf3-aisyah-s42 | aisyah 42 | DWD UltraFrame 3-step | 290 | 231 | 46 | 0.6 | no (2.46) | no (4.06) | 0.70 | 0.70 | 0.44 | 5/5 |
| t4-aisyah-s42-text4 | aisyah 42 | Pika Turbo 4-step + INT4 text encoder | 352 | 295 | 17 | 38.3 | **yes (11.25)** | **yes (24.84)** | 0.70 | 0.62 | 0.44 | 5/5 |
| p6-aisyah-s42 | aisyah 42 | Pika Flex 6-step | 503 | 418 | 46 | 38.2 | no (1.93) | no (2.95) | 0.76 | 0.66 | 0.45 | 5/5 |

Notes: tela v0.5.8 alone took Pika Turbo 4-step from 413 s (v0.4.27) to 376 s and the 6-step from 613 s to 503 s, and
host RAM from 26 GB to 9 GB. It also changed pictures: Pika Turbo now leaks the storyboard on the Aisyah sheet at both
seeds (clean on v0.4.27; clean on Habik), while the 6-step's seed-42 opening leak is gone. AnyFlow 2.0 opens on panels
at Aisyah seed 42 only. By eye (contact sheets), AnyFlow 2.0 drops the perfume bottle from the hand in the first three
Habik shots; UltraFrame keeps it. Product similarity is not scored yet. DWD UltraFrame runs through `--dwd-adapter`
(decode 0.6 s, no video VAE); its 3-step run is the first under the 300 s stage-1 target with quality intact (one case,
one seed). The prebuilt INT4 text encoder cuts encoding 46 s → 17 s with faces and lines unchanged.

## 2026-12-09 — product presence on iteration-03 (scorer only, $0, Mac)

New signal `bench/product.py` (DINOv2 ViT-S/14, multi-scale windows, match 0.30; no-product frames
peak at 0.27 over all 13 clips). Habik/Leila shot list: bottle in hand 0-5 s, bottle alone about 6.5-9.5 s.
Coverage = share of 2 fps frames in the window at or above 0.30.

| Run | Method | In hand: best | In hand: coverage | Alone: best | Alone: coverage |
|---|---|---|---|---|---|
| uf4-habik-s42 | DWD UltraFrame 4-step | 0.605 | **1.00** | 0.809 | 0.50 |
| t4-habik-s42 | Pika Turbo 4-step | 0.536 | 0.60 | 0.789 | 0.50 |
| t4-habik-s7 | Pika Turbo 4-step | 0.368 | 0.60 | 0.811 | 0.50 |
| af4-habik-s42 | AnyFlow 2.0 4-step | 0.205 | **0.00** | 0.801 | 0.67 |
| af4-habik-s7 | AnyFlow 2.0 4-step | 0.557 | **0.20** | 0.826 | 0.67 |

The scorer confirms the eye check: every method renders the bottle-alone shot; AnyFlow loses the bottle from the hand.
Iteration-04 then tested whether the product loss holds at a third seed and on the coffee case, and whether 6 steps
fix it.

## iteration-04 — AnyFlow 2.0 production check (2026-12-09, tela v0.5.8, g6.2xlarge, $0.62)

All runs with the prebuilt INT4 text encoder (encode 17-18 s). Product = best / coverage in the case's window.

| Run | Case, seed | Method | Render s | DiT s | Decode s | Grid (seam) | Open | Face | Wrong face | Lines | Product |
|---|---|---|---|---|---|---|---|---|---|---|---|
| af4-habik-s42-text4 | habik 42 | AnyFlow 2.0 4-step | 342 | 285 | 38.4 | no (1.79) | no (1.81) | 0.67 | 0.38 | 3/3 | hand 0.19 / **0.00**; alone 0.82 / 0.67 |
| af4-habik-s123-text4 | habik 123 | AnyFlow 2.0 4-step | 343 | 287 | 37.4 | no (2.10) | no (2.37) | 0.69 | 0.38 | 3/3 | hand 0.46 / **0.40**; alone 0.81 / 0.50 |
| af4-coffee-s42-text4 | coffee 42 | AnyFlow 2.0 4-step | 343 | 286 | 38.5 | no (2.00) | no (2.58) | 0.79 | 0.28 | 4/4 | machine 0.74 / 0.88 |
| af4-aisyah-s123-text4 | aisyah 123 | AnyFlow 2.0 4-step | 343 | 288 | 38.1 | no (2.09) | no (2.38) | 0.75 / 0.64 | 0.47 | 5/5 | — |
| af6-habik-s42-text4 | habik 42 | AnyFlow 2.0 6-step | 464 | 407 | 38.5 | no (1.84) | no (1.90) | 0.68 | 0.38 | 3/3 | hand 0.31 / **0.10**; alone 0.81 / 0.67 |
| uf3-habik-s42-text4 | habik 42 | DWD UltraFrame 3-step | **259** | 227 | 0.6 | no (1.94) | no (2.17) | 0.69 | 0.35 | 3/3 | hand 0.64 / **1.00**; alone 0.80 / 0.50 |
| uf3-coffee-s42-text4 | coffee 42 | DWD UltraFrame 3-step | **258** | 226 | 0.6 | no (2.14) | no (2.14) | 0.78 | 0.26 | 4/4 | machine 0.73 / 0.75 |
| p6-coffee-s42-text4 | coffee 42 | Pika Flex 6-step | 466 | 408 | 38.6 | no (2.25) | no (2.25) | 0.79 | 0.28 | 4/4 | machine 0.77 / 1.00 |

Notes: AnyFlow fails the V-3b product check: a small product in the hand is lost (Habik in-hand coverage over five
clips 0/20/0/40 % at 4 steps, 10 % at 6 steps), while a large product in the scene is kept (coffee 88 %). Everything
else passes (343 s, clean, faces, lines). UltraFrame 3-step + INT4 text measured at 258-259 s (projected 261 s), clean,
bottle in hand 100 %.

## Iteration-06 — size: g7.2xlarge (2026-12-09, about $0.20)

g7.2xlarge spot (RTX PRO 4500 Blackwell 32 GB, 30 GB RAM), Sydney, $1.30/h. tela v0.5.8.

| Run | Case, seed | Method | Render s | DiT s | Peak VRAM | Peak RSS | Grid (seam) | Open | Face | Wrong face | Lines | Product | $/clip |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| uf3-habik-s42-text4 | habik 42 | UltraFrame 3-step, INT8 DiT, INT4 text | **141.6** | 108.4 | 25.6 GB | 4.1 GB | no (1.87) | no (2.10) | 0.72 | 0.37 | 3/3 | hand 0.69 / **0.90**; alone 0.84 / 0.50 | 0.051 |
| uf3-habik-s42-nvfp4, uf3-coffee-s42-nvfp4 | | UltraFrame + NVFP4 DiT/text | failed | | | | | | | | | | |

Notes: 1.83x faster than the L4 (258.6 s) at about the same cost per clip ($0.051 vs $0.046), same quality. NVFP4
fails: tela v0.5.8 folds DWD adapters and refuses to fold into the pre-quantized NVFP4 checkpoint.
Iteration-05 (g6.xlarge, 16 GB RAM) did not run: no Sydney spot capacity in any AZ for 21 min at caps $0.85/$0.98;
nothing billed.

## 2026-12-09 — eye audit of every clip (no new runs, $0)

Every clip in iterations 02, 03, 04 and 06 was viewed as a 1 fps contact sheet. The seam score misses
storyboard stacks with soft panel borders. Corrections (past rows above are left as scored):

| Run | Seam score said | By eye |
|---|---|---|
| p6-aisyah-s42 (iteration-03, v0.5.8) | grid no (1.93), open no | **panels stacked for the whole clip** |
| af4-aisyah-s42 (iteration-03) | grid no (1.74), open yes | **panels for the first ~4 s**, then clean |
| af4-aisyah-s123-text4 (iteration-04) | grid no (2.09), open no | **panels stacked for the whole clip** |

All other verdicts agree with the eye: t4-aisyah s42/s7/s42-text4 on v0.5.8 leak the whole clip; v0.4.27 6-step s42
and 2-step s42 stack for the first ~2 s; every Habik, Coffee, UltraFrame and af4-aisyah-s7 clip is clean. The paper
uses the eye verdicts for its grid columns.

## iterations 07-09 — official six-section prompt, portrait and landscape (2026-12-10, tela v0.5.8, g6.2xlarge, about US$1.70)

Why: Yuchao Gu (AnyFlow 2.0 first author) pointed out on 2026-12-10 that (1) our prompts use `<Picture N>` plus timed
SHOT lines, not the six-section structure of MiniMax's official Ref2VA guide
(huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md), and (2) every bench clip was
portrait 768x1344, while AnyFlow's own Ref2VA evaluation is mostly landscape 1344x768.

What changed: only the prompt text and `--size`. Same reference pictures (the storyboards are still portrait sheets),
same story, quoted lines, seeds, weights, INT4 text encoder and flags as iteration-04. Prompts:
`bench/prompts/h3guide/` (one template per case; portrait and landscape differ only in the framing
words). The scorer now also reads `<d>[English] ...</d>` dialogue. 24 clips: AnyFlow 2.0 4-step and UltraFrame 3-step x
Habik / Aisyah / Coffee 10 s x seeds 42, 123 x portrait, landscape. Iterations 07 and 08 ran in parallel and
were stopped early after 8 clips each; iteration-09 ran the 8 seed-123 Aisyah/Coffee clips left over.

Every clip was viewed at 1 fps. Seam scores of 3.7-7.0 on the landscape Aisyah clips are the
ticket-window glass posts, not panels (checked at full size).

| Run | Case, seed | Size | Method | Render s | Seam / open | Grid (eye) | Face p90 | Lines | Product best / coverage |
|---|---|---|---|---|---|---|---|---|---|
| af4-aisyah-s42-h3g-land | aisyah 42 | 1344x768 | AnyFlow 4 | 359 | 1.79 / 2.45 | clean | 0.719 / 0.654 | 5/5 | — |
| uf3-aisyah-s42-h3g-land | aisyah 42 | 1344x768 | UltraFrame 3 | 270 | 3.71 / 7.01 | clean | 0.749 / 0.71 | 5/5 | — |
| af4-aisyah-s42-h3g-port | aisyah 42 | 768x1344 | AnyFlow 4 | 356 | 1.81 / 3.01 | clean | 0.739 / 0.717 | 5/5 | — |
| uf3-aisyah-s42-h3g-port | aisyah 42 | 768x1344 | UltraFrame 3 | 265 | 1.6 / 1.84 | clean | 0.728 / 0.695 | 5/5 | — |
| af4-aisyah-s123-h3g-land | aisyah 123 | 1344x768 | AnyFlow 4 | 352 | 1.81 / 4.19 | clean | 0.743 / 0.664 | 5/5 | — |
| uf3-aisyah-s123-h3g-land | aisyah 123 | 1344x768 | UltraFrame 3 | 264 | 3.78 / 4.33 | clean | 0.724 / 0.642 | 5/5 | — |
| af4-aisyah-s123-h3g-port | aisyah 123 | 768x1344 | AnyFlow 4 | 351 | 1.47 / 1.37 | **part** (ghost Tex ~2 s) | 0.753 / 0.656 | 5/5 | — |
| uf3-aisyah-s123-h3g-port | aisyah 123 | 768x1344 | UltraFrame 3 | 262 | 1.85 / 2.66 | clean | 0.742 / 0.719 | 5/5 | — |
| af4-coffee-s42-h3g-land | coffee 42 | 1344x768 | AnyFlow 4 | 358 | 1.82 / 1.65 | clean | 0.786 | 4/4 | 2-6 s 0.77 / 1.00 |
| uf3-coffee-s42-h3g-land | coffee 42 | 1344x768 | UltraFrame 3 | 271 | 1.66 / 1.42 | clean | 0.792 | 4/4 | 2-6 s 0.76 / 1.00 |
| af4-coffee-s42-h3g-port | coffee 42 | 768x1344 | AnyFlow 4 | 352 | 2.2 / 2.2 | clean | 0.789 | 4/4 | 2-6 s 0.75 / 0.88 |
| uf3-coffee-s42-h3g-port | coffee 42 | 768x1344 | UltraFrame 3 | 265 | 1.92 / 1.92 | clean | 0.797 | 4/4 | 2-6 s 0.74 / 0.88 |
| af4-coffee-s123-h3g-land | coffee 123 | 1344x768 | AnyFlow 4 | 352 | 1.83 / 1.91 | clean | 0.795 | 4/4 | 2-6 s 0.78 / 1.00 |
| uf3-coffee-s123-h3g-land | coffee 123 | 1344x768 | UltraFrame 3 | 264 | 1.78 / 2.14 | clean | 0.808 | 4/4 | 2-6 s 0.72 / 1.00 |
| af4-coffee-s123-h3g-port | coffee 123 | 768x1344 | AnyFlow 4 | 354 | 2.03 / 2.41 | clean | 0.785 | 4/4 | 2-6 s 0.77 / 0.88 |
| uf3-coffee-s123-h3g-port | coffee 123 | 768x1344 | UltraFrame 3 | 263 | 2.39 / 1.96 | clean | 0.778 | 4/4 | 2-6 s 0.73 / 0.88 |
| af4-habik-s42-h3g-land | habik 42 | 1344x768 | AnyFlow 4 | 359 | 1.93 / 1.76 | clean | 0.69 | 3/3 | 0-5 s 0.57 / 0.50; 6.5-9.5 s 0.79 / 0.50 |
| uf3-habik-s42-h3g-land | habik 42 | 1344x768 | UltraFrame 3 | 271 | 1.76 / 1.66 | clean | 0.674 | 3/3 | 0-5 s 0.66 / 0.90; 6.5-9.5 s 0.76 / 0.67 |
| af4-habik-s42-h3g-port | habik 42 | 768x1344 | AnyFlow 4 | 353 | 2.14 / 2.91 | clean | 0.675 | 3/3 | 0-5 s 0.51 / 0.40; 6.5-9.5 s 0.82 / 0.67 |
| uf3-habik-s42-h3g-port | habik 42 | 768x1344 | UltraFrame 3 | 267 | 1.81 / 2.21 | clean | 0.684 | 3/3 | 0-5 s 0.59 / 1.00; 6.5-9.5 s 0.83 / 0.67 |
| af4-habik-s123-h3g-land | habik 123 | 1344x768 | AnyFlow 4 | 359 | 1.83 / 2.0 | clean | 0.714 | 3/3 | 0-5 s 0.57 / 0.40; 6.5-9.5 s 0.82 / 0.67 |
| uf3-habik-s123-h3g-land | habik 123 | 1344x768 | UltraFrame 3 | 269 | 2.0 / 1.81 | clean | 0.669 | 3/3 | 0-5 s 0.69 / 0.90; 6.5-9.5 s 0.78 / 0.83 |
| af4-habik-s123-h3g-port | habik 123 | 768x1344 | AnyFlow 4 | 353 | 2.51 / 2.77 | clean | 0.684 | 3/3 | 0-5 s 0.54 / 0.40; 6.5-9.5 s 0.85 / 0.67 |
| uf3-habik-s123-h3g-port | habik 123 | 768x1344 | UltraFrame 3 | 267 | 1.94 / 2.31 | clean | 0.706 | 3/3 | 0-5 s 0.77 / 0.80; 6.5-9.5 s 0.79 / 0.83 |

Same seed, old prompt vs six-section (AnyFlow 2.0 4-step; old rows from iterations 03/04, all 768x1344):

| Case, seed | Old prompt (768x1344) | Six-section 768x1344 | Six-section 1344x768 |
|---|---|---|---|
| Aisyah 42 grid | panels for the first ~4 s | clean | clean |
| Aisyah 123 grid | **panels stacked, whole clip** | ghost duplicate for the first ~2 s | clean |
| Habik 42 bottle in hand, 0-5 s | scorer 0.00 (it04) · eye ~2/10 | scorer 0.40 · eye ~9/10 | scorer 0.50 · eye ~8/10 |
| Habik 123 bottle in hand, 0-5 s | scorer 0.40 · eye ~6/10 | scorer 0.40 · eye ~8/10 | scorer 0.40 · eye ~9/10 |

Eye = half-second frames over 0-5 s with the bottle visible in her hand. The visible
difference is the spray close-up (shot 2): with our old prompt AnyFlow sprays from a bottle out of frame in all four old
clips; with the six-section prompt the bottle is in her hand in frame at both seeds and both sizes. The DINOv2 coverage
under-counts small or angled bottles in the wide opening shot, so it moves less than the eye count.

Reading: the prompt format, not the aspect ratio, is the main factor. With the official format AnyFlow is clean on 11
of 12 clips (one 2 s ghost) and keeps the bottle in hand; the old-prompt AnyFlow grid leaks and product loss in the
paper are at least partly caused by our prompt format, so they must be reported as "with our prompt format" or redone.
UltraFrame stays clean on all 12 and keeps the bottle (coverage 0.80-1.00). Landscape vs portrait makes no consistent
difference on these 3 cases x 2 seeds. Speed is unchanged by the longer prompt (AnyFlow 351-359 s, UltraFrame 262-271 s
total; encode 17-18 s). Limits: two seeds, three cases, one engine version; portrait storyboard sheets were reused for
landscape. Comparison videos: `media/*-prompt-format.mp4`.
