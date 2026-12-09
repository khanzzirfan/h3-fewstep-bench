#!/bin/bash
# Score every clip in <iteration>/box/out that has no metrics yet (one at a time; light on the Mac).
#   bash bench/score_dir.sh runs-out/<name>
# The case comes from the run list (runs.txt column 2). Wrong-face control: Leila for Aisyah/Tex, Aisyah for Habik.
set -uo pipefail
PY=${PY:-/opt/homebrew/bin/python3}  # OpenCV + faster-whisper live here, not in the repo .venv
O=$1/box/out
while read -r name case _; do
  [ -f "$O/$name.mp4" ] || continue
  [ -f "$O/$name/metrics.json" ] && continue
  case $case in aisyah*) cmp=assets/habik/leila.png;; *) cmp=assets/aisyah-tex/aisyah.png;; esac
  $PY bench/score.py --clip "$O/$name.mp4" --case "$case" --compare-ref $cmp --no-sync --out-dir "$O/$name" >/dev/null 2>&1
  $PY - "$O/$name/metrics.json" "$name" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));g=m['grid'];i=m.get('identity',{});s=m.get('speech',{})
ids=' '.join(f"{k}={v.get('p90_cos')}/{v.get('found_share')}" for k,v in i.items())
pr=m.get('product') or {}
prod=' '.join(f"{w['window'][0]}-{w['window'][1]}s={w['best']}/{w['coverage']}" for w in pr.get('windows',[]))
print(sys.argv[2],'seam',g['median_seam'],'open',g['opening_seam'],ids,'lines',s.get('lines_found'),'/',s.get('lines_total'),
      ('product '+prod) if prod else '')
PY
done < "$O/runs.txt"
