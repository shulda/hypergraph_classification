#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
# Run in a disposable copy so that the committed source and compact certificates stay intact.
if [ "$#" -gt 0 ]; then mkdir -p "$1"; build=$(cd "$1" && pwd); else build=$(mktemp -d); trap 'rm -rf "$build"' EXIT; fi
cp "$root"/{pilot.cpp,structural_defs.hpp,six_pilot.cpp} "$build/"
mkdir -p "$build/q4/export"
cp "$root"/q4/*.py "$root"/q4/*.cpp "$build/q4/"
cp "$root"/q4/export/*.bin.gz "$build/q4/export/"
cd "$build"
g++ -O3 -std=c++17 six_pilot.cpp -o six_pilot
timeout 20s ./six_pilot | tee six_output.txt
cd q4
timeout 15s python3 unpack_corpus.py
# Check that the input to the sample audit really is the original pilot sample.
python3 - <<'PY'
from learn4 import PERMS,image
import csv
S={min(image(int(r['allowed_mask_decimal']),p) for p in PERMS) for r in csv.DictReader(open('../six_survivors.tsv'),delimiter='\t') if r['q']=='4'}
assert S=={int(r['mask']) for r in csv.DictReader(open('sample.tsv'),delimiter='\t')}
print('Original sample masks matched:',len(S))
PY
timeout 15s python3 audit4.py
timeout 20s python3 learn4.py
timeout 30s python3 audit_cubes.py
python3 local4.py
