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
