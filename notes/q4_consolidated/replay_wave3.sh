#!/usr/bin/env bash
# From freshly generated cube corpus, regenerate and audit every residual.
set -euo pipefail
src=$(cd "$(dirname "$0")/../../q4/pilot/q4/coverage/wave3" && pwd)
[[ $# == 1 ]]; build=$(cd "$1" && pwd); cd "$build/q4"
echo 'e88b83fb88891af2898636850b36c4ddddb4dabfa1b5e2685219299c3d42063e  coverage/wave2/cubes_final.tsv' | sha256sum -c -
D=coverage/wave3; mkdir -p "$D/pool"
for f in "$src"/*.{cpp,py,sha256,tsv}; do [[ -e "$f" ]] && cp "$f" "$D/"; done
for t in extract compile_rules filter_rules audit_reasons compile_small filter_small audit_small audit_small_reasons audit_orbits; do timeout 45s g++ -O3 -std=c++17 -pthread -I. -I.. "$D/$t.cpp" -o "$D/$t"; done
for i in {0..7}; do timeout 60s "$D/extract" coverage/wave2/cubes_final.tsv "$((512*i))" "$((512*(i+1)))" 4 "$D/pool" >"$D/extract-$i.tsv"; echo "PASS extraction block $i"; done
timeout 30s python3 "$D/assemble_pool.py" "$D" coverage/wave2
timeout 15s "$D/audit_orbits" "$D/pool.bin"
timeout 15s python3 "$D/prepare_sources.py" "$D"
timeout 20s "$D/compile_rules" "$D/sources.txt" "$D/rules.txt"
for i in 0 1 2 3; do a=$((320*i));b=$((a+320));if ((b>1279));then b=1279;fi;timeout 40s python3 "$D/audit_rules.py" "$D" "$a" "$b"; done
prev=(); for i in {0..7}; do a=$((4096*i)); b=$((a+4096));if ((b>30684));then b=30684;fi;timeout 40s "$D/filter_rules" "$D/pool.bin" "$D/rules.txt" "$a" "$b" 4 "$D/reasons-$i.bin" "${prev[@]}";prev=("$D/reasons-$i.bin");done
timeout 20s "$D/audit_reasons" "$D/pool.bin" "$D/rules.txt" "$D/reasons-7.bin" "$D/remaining.bin"
timeout 20s "$D/compile_small" "$D/small-rules.txt" 0
timeout 10s python3 "$D/burnside_small.py"
timeout 30s "$D/audit_small" "$D/small-rules.txt" 0 2126
timeout 40s "$D/filter_small" "$D/remaining.bin" "$D/small-rules.txt" 0 82 4 "$D/small-reasons-opt.bin"
prev="$D/small-reasons-opt.bin"; a=82;while ((a<2126));do b=$((a+128));if ((b>2126));then b=2126;fi;timeout 60s "$D/filter_small" "$D/remaining.bin" "$D/small-rules.txt" "$a" "$b" 4 "$D/small-reasons-$b.bin" "$prev";prev="$D/small-reasons-$b.bin";a=$b;done
timeout 20s "$D/audit_small_reasons" "$D/remaining.bin" "$D/small-rules.txt" "$D/small-reasons-2126.bin" "$D/remaining_final.bin"
(cd "$D" && sha256sum -c corpus.sha256)
timeout 15s "$D/audit_orbits" "$D/remaining_final.bin"
echo 'PASS complete wave-3 extraction and exact finite-rule audit'
