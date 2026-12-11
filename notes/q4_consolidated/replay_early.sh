#!/usr/bin/env bash
# Regenerate the audited cube corpus from the tracked certificate archives.
# Historical per-shard discovery completeness and historical count logs are
# not needed here. Later coverage independently checks the entire universe.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../q4/pilot" && pwd)
[[ $# == 1 ]]; mkdir -p "$1"; build=$(cd "$1" && pwd)
timeout 50s bash "$root/reproduce4.sh" "$build"
mkdir -p "$build/q4/local_census" "$build/q4/coverage"
cp "$root"/q4/local_census/{census.py,strategies.jsonl,resume.jsonl,audit.py,audit_relative.py,positive.jsonl,audit_resume.py} "$build/q4/local_census/"
cp "$root"/q4/coverage/*.{py,cpp,tar.gz,sha256} "$build/q4/coverage/"
cd "$build/q4"
tar -xzf coverage/pilot_data.tar.gz -C coverage
tar -xzf coverage/count_logs.tar.gz -C coverage
timeout 20s python3 local_census/audit_resume.py
(cd local_census && timeout 15s python3 audit.py && timeout 15s python3 audit_relative.py)
timeout 30s python3 coverage/export_cubes.py
timeout 15s python3 coverage/mono_cubes.py
timeout 20s python3 coverage/compress_mono.py
timeout 25s python3 coverage/audit_mono.py
timeout 20s python3 coverage/audit_adaptive.py
timeout 15s python3 coverage/audit_target.py
python3 coverage/assemble.py
sha256sum -c coverage/corpus.sha256
mkdir -p coverage/next
cp "$root"/q4/coverage/next/*.{py,cpp,txt,tsv,jsonl,err,sha256,tar.gz} coverage/next/
tar xzf coverage/next/wave_data.tar.gz -C coverage
tar xzf coverage/next/count_logs.tar.gz -C coverage/next
PYTHONPATH=coverage timeout 60s python3 coverage/next/audit_wave.py --wave coverage/wave-new --corpus coverage/cubes_final.tsv --out coverage/next/cubes_wave.tsv --witnesses coverage/next/wave_witnesses.jsonl
timeout 30s python3 coverage/next/audit_sat.py
(cd coverage/next && sha256sum -c corpus.sha256)
D=coverage/wave2; src="$root/q4/coverage/wave2"; mkdir -p "$D"
for f in "$src"/*.{py,tar.gz,sha256}; do [[ -e "$f" ]] && cp "$f" "$D/"; done
for t in ap6 sat count; do tar xzf "$D/wave2-$t.tar.gz" -C "$D"; done
PYTHONPATH=coverage timeout 60s python3 coverage/next/audit_wave.py --wave "$D/all" --corpus coverage/next/cubes_wave_sat.tsv --out "$D/cubes_ap6.tsv" --witnesses "$D/ap6_witnesses.jsonl"
timeout 60s python3 "$D/audit_new.py" "$D/cubes_ap6.tsv" "$D/cubes_final.tsv" "$D/reuse.jsonl" "$D"/sat[0-3].jsonl "$D/hard.jsonl" "$D"/par_*.jsonl
(cd "$D" && sha256sum -c corpus.sha256)
echo 'PASS early audited corpus regenerated'
