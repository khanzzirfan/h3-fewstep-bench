# Few-step MiniMax-H3 on one 24 GB GPU: a picture-sheet bench

Bench, scorer, run lists, results log and comparison videos for the paper *Few-Step Multi-Reference Video
Generation on One 24 GB GPU: A Measured Comparison for MiniMax-H3 Picture-Sheet Films* (Irfan Ahmed Khan, 2026).

We ran the public few-step reference-to-video (Ref2VA) adapters for MiniMax-H3 under the same conditions: the same
four-picture sheets, prompts and seeds, a 10 s 768x1344 film with dialogue, one NVIDIA L4 on AWS and one pinned
[tela](https://github.com/sfumato-ai/tela) engine release. For each clip we measured speed, cost, storyboard-grid
leak, identity, spoken lines and whether a hand-held product stays on screen.

[![Five few-step methods, one picture sheet](media/aisyah-five-methods.jpg)](media/aisyah-five-methods.mp4)

*Click for the video with sound (inputs first, then all five methods playing together).*

## Update 2026-12-10: the prompt format changes the AnyFlow result

Yuchao Gu (AnyFlow 2.0) pointed out that our prompts use `<Picture N>` with timed SHOT lines rather than the
six-section structure in MiniMax's official
[Ref2VA prompt guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md),
and that all our clips are portrait (768x1344), while AnyFlow's own evaluation is mostly landscape (1344x768). We reran
AnyFlow 2.0 4-step and UltraFrame 3-step on Habik, Aisyah/Tex and Coffee at seeds 42 and 123, using the six-section
prompt in both sizes. That makes 24 clips, and every one was checked by eye. The pictures, story, lines, weights and
flags did not change. Prompts are in [`bench/prompts/h3guide/`](bench/prompts/h3guide/), and the run lists are
`bench/runs/iteration-07..09`.

| AnyFlow 2.0 4-step, same seed | Our old prompt (768x1344) | Six-section, 768x1344 | Six-section, 1344x768 |
| --- | --- | --- | --- |
| Aisyah/Tex seed 42, grid | panels for the first ~4 s | clean | clean |
| Aisyah/Tex seed 123, grid | panels stacked, whole clip | ghost duplicate for the first ~2 s | clean |
| Habik seed 42, bottle in hand 0-5 s (eye) | ~2/10 frames | ~9/10 | ~8/10 |
| Habik seed 123, bottle in hand 0-5 s (eye) | ~6/10 | ~8/10 | ~9/10 |

With the official format, AnyFlow is clean on 11 of 12 clips, keeps the bottle in hand and hears every line. Its speed
is unchanged (351-359 s). UltraFrame stays clean on all 12. Portrait versus landscape made no consistent difference
here. **The AnyFlow grid-leak and product-loss numbers below were measured with our older prompt format, so read them
as that, not as AnyFlow's ceiling.** Full table: [`results/RESULTS.md`](results/RESULTS.md).

| | |
| --- | --- |
| [![Aisyah s123 prompt format](media/aisyah-s123-prompt-format.jpg)](media/aisyah-s123-prompt-format.mp4) | [![Habik s42 prompt format](media/habik-s42-prompt-format.jpg)](media/habik-s42-prompt-format.mp4) |
| **Grid leak:** old prompt vs six-section, portrait and landscape | **Bottle in hand:** old prompt vs six-section |

## What we found (original prompt format)

| Method (tela v0.5.8, one L4) | Render, 10 s clip | Storyboard grid (Aisyah/Tex sheet) | Bottle in hand (Habik) |
| --- | --- | --- | --- |
| Pika Flex 6-step (baseline) | 503 s | leaks (seed 42) | not measured on v0.5.8 |
| Pika Flex Turbo 4-step | 376-380 s | leaks (seeds 42, 7) | 60 % of frames |
| NVIDIA AnyFlow 2.0 4-step | 379 s | clean at seed 7; leaks at 42 (first 4 s) and 123 | 0-40 % |
| DWD UltraFrame 4-step | 353 s | clean (seed 42 only) | 100 % |
| DWD UltraFrame 3-step | 290 s (258 s with INT4 text encoder) | clean (seed 42 only) | 100 % |

- **Engine releases change pictures, not only speed.** On tela v0.5.8 most LoRA-based clips of one sheet stack its
  storyboard panels in the frame; on v0.4.27 the same settings were clean. Pin the engine and report it.
- **A product in the hand is easy to lose.** AnyFlow 2.0 keeps a large product in the scene but drops a small
  bottle from the speaker's hand, and grid, face and line metrics all call that clip clean.
- **The study is small:** two or three cases and one to three seeds per method. Read the numbers as a measured
  starting point, not a ranking. Every number is a row of [`results/RESULTS.md`](results/RESULTS.md).

## Videos

| | |
| --- | --- |
| [![Product in hand](media/habik-product-in-hand.jpg)](media/habik-product-in-hand.mp4) | [![Engine release](media/engine-version-grid-leak.jpg)](media/engine-version-grid-leak.mp4) |
| **Does the product stay in her hand?** AnyFlow 2.0 at 4 and 6 steps vs UltraFrame 3-step | **Same adapter, same seed, new engine release:** tela v0.4.27 vs v0.5.8 |
| [![Coffee host](media/coffee-three-methods.jpg)](media/coffee-three-methods.mp4) | |
| **A large product in the scene** is kept by every method | |

Each video plays the clips unedited, side by side and in sync, with one clip's sound (marked "audio"). Labels give
the engine's render time and the scorer's result, and red marks a failure. Make your own with
`tools/compare_video.py` (see `tools/example-spec.json`).

## Layout

| Path | What |
| --- | --- |
| `bench/cases.json` | 8 fixed cases: prompt, reference pictures, frames, cast map, product and product windows |
| `bench/prompts/` | One prompt per case (`<Picture N>` addressing) |
| `assets/` | Reference pictures for the cases (one withheld, see below) |
| `bench/runs/*.json` | The run lists used in the paper, one per iteration |
| `bench/make_kit.py` | Turns a run list into a kit (`weights.txt`, `runs.txt`, case folders) |
| `box/tela_bench_box.sh` | Runs a kit on one fresh GPU box: fetches weights and a pinned tela, renders every run, logs time, VRAM and RSS |
| `bench/score.py`, `bench/product.py` | Scorer for one clip |
| `bench/score_dir.sh` | Scores every clip in a results folder |
| `bench/test_score.py` | Unit tests for the scorer (no models, no media) |
| `results/RESULTS.md` | The results log: one row per run, plus the eye-review corrections |
| `tools/compare_video.py` | Labelled side-by-side comparison videos |
| `media/` | The comparison videos and stills above |

## Run

```bash
python3 bench/make_kit.py bench/runs/iteration-03-fewstep-compare.json runs-out/iteration-03
# copy runs-out/iteration-03/kit to a GPU box (Ubuntu 24.04, NVIDIA driver) at /opt/kit, then:
TELA_TAG=v0.5.8 TELA_SHA=012cf4f8fba47cd9c012aa8abaaebfd398bd905094dc2f73922d8b62ef57186a bash /opt/kit/tela_bench_box.sh
```

The box script expects presigned upload URLs (`PUT_RESULTS`, `PUT_BOXLOG`) in `/opt/kit/urls.env`; replace the
`P` helper if you collect results another way.

Score one clip:

```bash
python3 bench/score.py --clip out.mp4 --case habik-leila-10s --no-sync
```

## Scorer

- **Grid leak:** the storyboard grid showing inside frames. A frame is flagged when the image jumps across a whole
  row or column at 1/2 or 1/3 of its size; the clip leaks when the median frame does (opening frames reported too).
  It misses stacks with soft panel borders (three clips in the paper's runs), so look at every clip it calls clean;
  `results/RESULTS.md` lists the corrections.
- **Identity:** YuNet + SFace (OpenCV zoo, Apache-2.0) cosine to each cast picture; p90 and share of frames found.
  Generated faces of different people reach 0.49, so small differences mean nothing.
- **Lines:** faster-whisper medium.en transcript; recall of each quoted line in the prompt. This checks the line is
  spoken, not lip-sync.
- **Product presence:** DINOv2 ViT-S/14 (Apache-2.0) cosine between the cropped product picture and multi-scale
  windows of each sampled frame. A frame counts as found at 0.30; in our runs, frames without the product peaked at
  0.27. Reported per product window (the seconds the shot list puts the product on screen) as best cosine and
  coverage. A product smaller than about 60 px is missed.
- **Sync (optional):** a SyncNet-style lip-sync ruler for one face on screen; skip with `--no-sync`.

## Pictures and the withheld product photo

All people, places and storyboards in `assets/` were generated for this bench, and so was the coffee machine. The
Habik cases use a photo of a real retail perfume (Lattafa Habik). That photo is not ours to redistribute, so
`assets/habik/bottle.jpg` is **not** in this repository. To run the Habik cases, put your own product photo at that
path (a cut-out bottle on a plain background, about 1300x2560 px). Results with another product will differ from the
paper's Habik rows. The Habik video shows generated footage only.

## Licences

- This repository: MIT (see `LICENSE`). It covers the code, prompts, run lists, results log, videos and the
  generated pictures in `assets/`.
- tela: Sfumato Source-Available licence. Read its terms before commercial use.
- MiniMax-H3 weights and Pika Flex Turbo: MiniMax H3 Community License Agreement. Pika Flex: as stated on its model
  card. AnyFlow 2.0 adapters: Apache-2.0. DWD UltraFrame: AGPL-3.0-or-later. The bench downloads these; it does not
  redistribute them.

## Cite

```bibtex
@misc{khan2026fewstepH3,
  title  = {Few-Step Multi-Reference Video Generation on One 24 GB GPU: A Measured Comparison for MiniMax-H3
            Picture-Sheet Films},
  author = {Irfan Ahmed Khan},
  year   = {2026},
  note   = {https://github.com/khanzzirfan/h3-fewstep-bench}
}
```
