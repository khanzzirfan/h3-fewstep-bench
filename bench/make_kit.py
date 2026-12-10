#!/usr/bin/env python3
"""Build a box kit for a tela bench run list.

  python3 bench/make_kit.py bench/runs/<list>.json runs-out/<name>

Writes <run-dir>/kit/data/: one folder per case (p1.png.. and prompt.txt), weights.txt ("repo path dest" per line)
and runs.txt ("name case args..." per line, in run-list order). tela_bench_box.sh reads them on the box.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = Path(__file__).with_name("cases.json")


def run_args(spec: dict, run: dict, case: dict, defaults: dict) -> list[str]:
    cid = case["id"]
    refs = []
    for i, ref in enumerate(case["refs"], 1):
        refs += ["--ref", f"$DATA/{cid}/p{i}{Path(ref).suffix}:{defaults['ref_size']}"]
    sched = ["--knots", spec["knots"][run["knots"]]] if run.get("knots") else []  # else: sampler flags in "extra"
    base = spec["bases"][run["base"]] if run.get("base") else spec["base"]  # per-run base, e.g. an NVFP4 checkpoint
    args = list(base) + ["--lora", spec["loras"][run["lora"]]] + sched + ["--size", case.get("size", defaults["size"]), "--frames", str(case["frames"]),
                                 "--seed", str(run.get("seed", defaults["seed"])),
                                 "--prompt", f"@$DATA/{cid}/prompt.txt"] + refs + list(run.get("extra", []))
    bad = [a for a in args if any(c.isspace() for c in a)]
    if bad:
        raise SystemExit(f"run {run['name']}: arguments must not contain spaces: {bad}")
    return args


def main() -> None:
    spec_path, run_dir = Path(sys.argv[1]), Path(sys.argv[2])
    spec = json.loads(spec_path.read_text())
    cases_doc = json.loads(CASES.read_text())
    cases = {c["id"]: c for c in cases_doc["cases"]}
    data = run_dir / "kit" / "data"
    if data.exists():
        shutil.rmtree(data)
    data.mkdir(parents=True)
    names = [r["name"] for r in spec["runs"]]
    if len(set(names)) != len(names):
        raise SystemExit("duplicate run names")
    lines = []
    for run in spec["runs"]:
        case = cases[run["case"]]
        cdir = data / case["id"]
        if not cdir.exists():
            cdir.mkdir()
            for i, ref in enumerate(case["refs"], 1):
                shutil.copy(ROOT / ref, cdir / f"p{i}{Path(ref).suffix}")
            shutil.copy(ROOT / case["prompt"], cdir / "prompt.txt")
        lines.append(" ".join([run["name"], case["id"]] + run_args(spec, run, case, cases_doc["defaults"])))
    (data / "runs.txt").write_text("\n".join(lines) + "\n")
    (data / "weights.txt").write_text("\n".join(" ".join(w) for w in spec["weights"]) + "\n")
    shutil.copy(spec_path, run_dir / "runs.json")
    print(f"{len(lines)} runs, {len(spec['weights'])} weight files -> {data}")


if __name__ == "__main__":
    main()
