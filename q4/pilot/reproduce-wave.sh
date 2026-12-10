#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
if [ "$#" -lt 1 ]; then echo 'usage: reproduce-wave.sh OUTPUT [--full]' >&2; exit 2; fi
mkdir -p "$1"; build=$(cd "$1" && pwd)
mode=${2:---quick}; [[ "$mode" == --quick || "$mode" == --full ]]
timeout 150s bash "$root/reproduce-coverage.sh" "$build"
cd "$build/q4"
mkdir -p coverage/next
cp "$root"/q4/coverage/next/*.{py,cpp,txt,tsv,jsonl,err,sha256,tar.gz} coverage/next/
# The required files below are checked by the subsequent audit.
tar xzf coverage/next/wave_data.tar.gz -C coverage
tar xzf coverage/next/count_logs.tar.gz -C coverage/next
PYTHONPATH=coverage timeout 60s python3 coverage/next/audit_wave.py --wave coverage/wave-new --corpus coverage/cubes_final.tsv --out coverage/next/cubes_wave.tsv --witnesses coverage/next/wave_witnesses.jsonl
timeout 30s python3 coverage/next/audit_sat.py
(cd coverage/next && sha256sum -c corpus.sha256)
# Per-shard coverage checking is independent of the search algorithm.
while read -r i; do timeout 10s coverage/audit_residual coverage/next/cubes_wave.tsv "$i" "coverage/wave-new/$i.open.txt"; done < coverage/next/complete_prefixes.txt
if [[ "$mode" == --full ]]; then
 g++ -O3 -march=native -std=c++17 -pthread coverage/next/cover_index.cpp -o coverage/next/cover_index
 g++ -O3 -march=native -std=c++17 coverage/next/fixed_direct.cpp -o coverage/next/fixed_direct
 for b in 0 1 2 3; do
  timeout 90s coverage/next/cover_index coverage/next/cubes_wave.tsv "$((1024*b))" "$((1024*(b+1)))" 4 > "coverage/next/count-$b.tsv"
  timeout 90s coverage/next/cover_index coverage/next/cubes_wave_sat.tsv "$((1024*b))" "$((1024*(b+1)))" 4 > "coverage/next/sat-count-$b.tsv"
 done
 timeout 20s coverage/next/fixed_direct coverage/next/cubes_wave.tsv >coverage/next/fixed_wave.tsv
 timeout 20s coverage/next/fixed_direct coverage/next/cubes_wave_sat.tsv >coverage/next/fixed_wave_sat.tsv
fi
python3 coverage/next/summarize_wave.py
