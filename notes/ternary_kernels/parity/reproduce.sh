#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
# In repository: notes/ternary_kernels/parity
root=$(cd "$src/../../.." && pwd)
old="$root/q4/pilot/q4/coverage/wave3"
inc="$src/.."
# Optional environment overrides for staging/reproduction outside git checkout.
old=${WAVE3_CODE:-$old}; inc=${PALETTE_CODE:-$inc}
input=$(realpath "$1"); mkdir "$2"; out=$(cd "$2" && pwd);cd "$out"
if [[ "$input" == *.gz ]];then gzip -dc "$input" > input.bin;else cp "$input" input.bin;fi
echo 'd6715e5ed498d740aaae4087ccb912ea333d09401120a772166a2b9e50e261fc  input.bin' | sha256sum -c -
mkdir data;tar xzf "$src/certificates.tar.gz" -C data
mkdir generated
timeout 5s python3 "$src/classify_parity.py" input.bin generated
cmp generated/lemma_witnesses.jsonl data/lemma_witnesses.jsonl
cmp generated/parity_remaining.jsonl data/parity_remaining.jsonl
timeout 5s python3 "$src/ordered_bridge.py" generated/parity_remaining.jsonl generated/ordered_bridge_extra.jsonl
cmp generated/ordered_bridge_extra.jsonl data/ordered_bridge_extra.jsonl
timeout 10s python3 "$src/audit.py" input.bin data result
cmp generated/after_lemmas.bin <(python3 -c 'import struct,json,sys; p=sys.argv[1];r={json.loads(l)["mask"] for l in open(sys.argv[2])};sys.stdout.buffer.write(b"".join(struct.pack("<Q",m[0]) for m in struct.iter_unpack("<Q",open(p,"rb").read()) if m[0] not in r))' input.bin data/lemma_witnesses.jsonl)
python3 "$src/prepare_sources.py" data .
g++ -std=c++17 -O3 "$old/compile_rules.cpp" -o compiler
g++ -std=c++17 -O3 -pthread "$old/filter_rules.cpp" -o filter
timeout 10s ./compiler sources.txt rules.txt
n=$(wc -l < rules.txt)
timeout 10s ./filter result/remaining.bin rules.txt 0 "$n" 4 reasons.bin
timeout 25s python3 "$src/audit_transfer.py" result/remaining.bin . result/final.bin
# Verify the stored sample consists of exactly 500 evenly spaced infinite masks.
python3 - <<'PY'
import numpy as np
m=np.fromfile('result/remaining.bin',dtype='<u8');mono=(1<<0)|(1<<20)|(1<<30)|(1<<34);a=m[(m&mono)!=0];s=a[np.linspace(0,len(a)-1,500,dtype=int)];flags=np.loadtxt('data/pilot3flags.tsv',skiprows=1,usecols=(0,),dtype=np.uint64);assert np.array_equal(s,flags)
PY
g++ -std=c++17 -O3 -I"$inc" "$src/palette_envelope3.cpp" -o env3
timeout 8s ./env3 data/pilot3flags.tsv 0 env3pilot
for ext in flags fails leaves;do cmp "env3pilot.$ext.tsv" "data/env3pilot.$ext.tsv";done
g++ -std=c++17 -O3 "$src/audit_env3.cpp" -o audit_env3
timeout 12s ./audit_env3 env3pilot data/pilot3flags.tsv
sha256sum -c "$src/derived.sha256"
echo PASS
