# H3 few-step Ref2VA bench

The bench, scorer and run lists behind the paper *Few-Step Multi-Reference Video Generation on One 24 GB GPU: A Measured Comparison for MiniMax-H3 Picture-Sheet Films* (Irfan Ahmed Khan, 2026):
every public few-step Ref2VA method for MiniMax H3, run through the same engine ([tela](https://github.com/sfumato-ai/tela))
on one AWS L4. We measure speed, cost per clip, storyboard-grid leak, identity, spoken lines and whether a hand-held
product stays on screen.

## Layout

| Path | What |
| --- | --- |
| `bench/cases.json` | 8 fixed cases: prompt, reference pictures, frames, cast map, product and product windows |
| `bench/prompts/` | One prompt per case (`<Picture N>` addressing) |
| `assets/` | Reference pictures for the cases (one withheld, see below) |
| `results/RESULTS.md` | The results log: one row per run, every number in the paper maps to a row |
| `bench/runs/*.json` | The run lists used in the paper, one per iteration |
| `bench/make_kit.py` | Turns a run list into a kit (`weights.txt`, `runs.txt`, case folders) |
| `box/tela_bench_box.sh` | Runs a kit on one fresh GPU box from user-data: fetches weights and a pinned tela, renders every run, logs time, VRAM and RSS |
| `bench/score.py`, `bench/product.py` | Scorer for one clip |
| `bench/score_dir.sh` | Scores every clip in a results folder |
| `bench/test_score.py` | Unit tests for the scorer (no models, no media) |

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
- **Identity:** YuNet + SFace (OpenCV zoo, Apache-2.0) cosine to each cast picture; p90 and share of frames found.
- **Lines:** faster-whisper medium.en transcript; recall of each quoted line in the prompt.
- **Product presence:** DINOv2 ViT-S/14 (Apache-2.0) cosine between the cropped product picture and multi-scale
  windows of each sampled frame. A frame counts as found at 0.30; frames without the product peak at 0.27. The
  score is reported per product window (the seconds the shot list puts the product on screen) as best cosine and
  coverage. A product smaller than about 60 px is missed.
- **Sync (optional):** a SyncNet-style lip-sync ruler; skip with `--no-sync`.

## Licences

- This code: TODO (owner to choose, e.g. Apache-2.0).
- tela: Sfumato Source-Available licence. Read its terms before commercial use.
- MiniMax H3 weights: the MiniMax H3 licence.
- Adapters measured: Pika Flex (Pika licence), AnyFlow 2.0 (Apache-2.0), DWD UltraFrame (AGPL-3.0), pi-H3.
  The bench downloads them; it does not redistribute them.
- `assets/`: TODO (owner to confirm the pictures can be published).

## Pictures and the withheld product photo

All people, places and storyboards in `assets/` were generated for this bench, and the coffee machine is generated.
The Habik cases use a photo of a real retail perfume (Lattafa Habik). That photo is not ours to redistribute, so
`assets/habik/bottle.jpg` is **not** in this repository. To run the Habik cases, put a product photo of your own at
that path (a cut-out bottle on a plain background, about 1300x2560 px). Results with another product will differ
from the paper's Habik rows.

## Licence

MIT (see `LICENSE`) for the code, prompts, run lists, results log and the generated pictures in `assets/`. The
models and engine the bench runs (MiniMax-H3, tela, the adapters) keep their own licences.
