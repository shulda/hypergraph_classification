#!/usr/bin/env bash
# Complete certificate replay, from the tracked source archives only.
# No network or SAT solver. Requires Linux, C++17, Python3+NumPy, GNU coreutils.
set -euo pipefail
[[ $# == 1 ]] || { echo "usage: $0 NEW_OUTPUT_DIRECTORY" >&2; exit 2; }
root=$(cd "$(dirname "$0")" && pwd)
mkdir "$1"; out=$(cd "$1" && pwd); notes="$root/notes/q4_consolidated"; kernels="$root/notes/ternary_kernels"
mkdir "$out/logs"
# Do not use assertions-disabled Python or C++ builds.
unset PYTHONOPTIMIZE
export LC_ALL=C
stage(){
 local name=$1 seconds=$2;shift 2
 printf 'START %s (cap %ss)\n' "$name" "$seconds"
 if timeout -k 5s "${seconds}s" "$@" >"$out/logs/$name.log" 2>&1;then
  printf 'PASS %s\n' "$name" | tee -a "$out/stages.tsv"
 else
  local rc=$?; printf 'FAIL %s exit=%d\n' "$name" "$rc" | tee -a "$out/stages.tsv" >&2; tail -30 "$out/logs/$name.log" >&2;exit "$rc"
 fi
}
stage early 300 bash "$notes/replay_early.sh" "$out/early"
stage wave3 900 bash "$notes/replay_wave3.sh" "$out/early"
early="$out/early/q4/coverage"
stage independent-compile 45 g++ -O3 -std=c++17 -pthread "$notes/audit_cover.cpp" -o "$out/audit_cover"
for i in {0..7};do stage "cover-$i" 75 "$out/audit_cover" "$early/wave2/cubes_final.tsv" "$early/order.txt" "$early/wave3/pool.bin" "$((512*i))" "$((512*(i+1)))" 4;done
stage wave4 240 bash "$root/q4/pilot/reproduce-wave4.sh" "$early/wave3/remaining_final.bin" "$out/wave4"
stage palettes 120 bash "$kernels/reproduce-palette-kernels.sh" "$out/wave4/b3all/remaining.bin" "$out/palettes"
stage parity 120 bash "$kernels/parity/reproduce.sh" "$out/palettes/remaining.bin" "$out/parity"
stage transfer 120 bash "$kernels/parity_transfer/reproduce.sh" "$out/parity/result/final.bin" "$out/transfer"
stage endgame 240 bash "$kernels/endgame/reproduce.sh" "$out/transfer/final.bin" "$out/endgame"
stage finish 180 bash "$kernels/finish/reproduce.sh" "$out/endgame/after_batch3.bin" "$out/finish"
stage catalogue 90 python3 "$notes/audit_catalogue.py" "$early/wave2/cubes_final.tsv" "$early/wave3/pool.bin" "$out/finish/final.bin"
cat "$out/logs/catalogue.log"
echo 'PASS complete four-colour computer-assisted classification (bounded sector excluded by the uniform finite theorem).'
