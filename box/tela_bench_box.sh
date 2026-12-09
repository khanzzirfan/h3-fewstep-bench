#!/bin/bash
# bench box: run a tela run list on one spot box from user-data (no ssh, no Mac).
# Kit (from bench/make_kit.py): /opt/kit/data/{weights.txt, runs.txt, <case>/p*.png, prompt.txt}.
# Each run's clip, log and GPU trace are PUT as it lands, so a hard-cap stop keeps what finished.
# tela: sfumato-ai/tela (Sfumato Source-Available licence; check its terms). Pin TELA_TAG/TELA_SHA.
set -uo pipefail
source /opt/kit/urls.env
export HOME=/root PATH=/usr/local/bin:/root/.local/bin:$PATH
P() { curl -sf --retry 3 -X PUT -T "$1" "$2" >/dev/null; }
log() { echo "[box $(date -u +%H:%M:%S)] $*"; }
(while sleep 90; do P /root/box.log "$PUT_BOXLOG"; done) &
pack() { tar -czf /opt/results.tgz -C /opt out && P /opt/results.tgz "$PUT_RESULTS"; }
finish() { log "finish: $1"; pack; P /root/box.log "$PUT_BOXLOG"; shutdown -h now; exit 0; }

TELA_TAG=${TELA_TAG:-v0.4.27}
TELA_SHA=${TELA_SHA:-c84c9c07ee1d1d702994b6fbab223c5682028f2896cdd6f824b9bbc5792f2caf}
MODELS=/opt/models; DATA=/opt/kit/data; OUT=/opt/out
mkdir -p $OUT $MODELS/{diffusion_models,text_encoders,vae,loras} /opt/dl
log "start $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader) ram $(free -g | awk '/Mem/{print $2}') GB"
nvidia-smi > $OUT/nvidia-smi.txt 2>&1; free -g > $OUT/free.txt

apt-get -o DPkg::Lock::Timeout=300 -qq update && DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=300 -qq \
  install -y ffmpeg python3-venv time >/root/apt.log 2>&1 || { tail -5 /root/apt.log; finish "apt failed"; }
python3 -m venv /opt/hfv && /opt/hfv/bin/pip install -q huggingface_hub hf_xet || finish "hf cli failed"
HF=/opt/hfv/bin/hf

# Weights in the background while the engine is fetched and checked. One download per repo.
t_dl=$(date +%s)
(
  rc=0
  for repo in $(awk '{print $1}' $DATA/weights.txt | sort -u); do
    files=$(awk -v r="$repo" '$1==r{print $2}' $DATA/weights.txt)
    $HF download "$repo" $files --local-dir /opt/dl/$repo >>/root/dl.log 2>&1 || rc=1
  done
  while read -r repo path dest; do
    [ -n "$repo" ] && { mv /opt/dl/$repo/$path $MODELS/$dest/ || rc=1; }
  done < $DATA/weights.txt
  echo "dl rc=$rc"
) > /root/dl.rc &
DL=$!

cd /opt && curl -sfL --retry 5 -o tela.tgz https://github.com/sfumato-ai/tela/releases/download/$TELA_TAG/tela-linux-x86_64.tar.gz \
  || finish "tela download failed"
echo "$TELA_SHA  tela.tgz" | sha256sum -c - || finish "tela checksum mismatch"
mkdir -p /opt/tela && tar -xzf tela.tgz -C /opt/tela || finish "tela extract failed"
TELA=$(find /opt/tela -type f -name tela -perm -u+x | head -1); [ -n "$TELA" ] || finish "no tela binary in tarball"
export PATH=$(dirname "$TELA"):$PATH TELA_MODELS=$MODELS TELA_OVERWRITE=1 NO_COLOR=1
tela --version > $OUT/tela-version.txt 2>&1
tela doctor > $OUT/doctor.txt 2>&1; log "doctor rc=$?"

wait $DL; cat /root/dl.rc; log "weights in $(( $(date +%s) - t_dl )) s"
grep -q 'rc=0' /root/dl.rc || { tail -20 /root/dl.log; finish "weights failed"; }
find $MODELS -name '*.safetensors' -exec ls -la {} + > $OUT/models.txt
cp $DATA/runs.txt $OUT/; pack

run() {
  local name=$1; shift
  log "run $name: tela render $*"
  nvidia-smi --query-gpu=memory.used,utilization.gpu,power.draw --format=csv,noheader,nounits -lms 1000 < /dev/null > $OUT/$name.gpu.csv &
  local nv=$! t0=$(date +%s)
  /usr/bin/time -v tela render "$@" -o $OUT/$name.mp4 < /dev/null > $OUT/$name.log 2>&1; local rc=$?
  local wall=$(( $(date +%s) - t0 )); kill $nv 2>/dev/null
  local vram=$(cut -d, -f1 $OUT/$name.gpu.csv | sort -n | tail -1)
  local rss=$(awk -F': ' '/Maximum resident/{print $2}' $OUT/$name.log)
  local perf=$(grep -o 'enc=[0-9.]*s dit=[0-9.]*s vae=[0-9.]*s total=[0-9.]*s' $OUT/$name.log | tail -1)
  echo "$name rc=$rc wall_s=$wall peak_vram_mib=$vram peak_rss_kb=$rss $perf" | tee -a $OUT/summary.txt
  [ $rc -ne 0 ] && tail -15 $OUT/$name.log
  pack; P /root/box.log "$PUT_BOXLOG"
}

while read -r name case rest; do
  [ -z "$name" ] && continue
  run "$name" ${rest//\$DATA/$DATA}
done < $DATA/runs.txt
finish "all runs done"
