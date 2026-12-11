#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
input=$(realpath "$1"); mkdir -p "$2"; out=$(cd "$2" && pwd)
cd "$out"
if [[ "$input" == *.gz ]]; then gzip -dc "$input" > pool.bin; else cp "$input" pool.bin; fi
printf '896037adc5a92acabf2a653515e4d055a1667cc5f7dcc5a3a059ab7bca834a61  pool.bin\n' | sha256sum -c -
tar -xzf "$root/certificates.tar.gz"
# Prior immutable code reused from the tracked wave-3 sources.
old=$(cd "$root/../../../q4/pilot/q4/coverage/wave3" && pwd)
g++ -O3 -std=c++17 -pthread "$old/filter_rules.cpp" -o filter
g++ -O3 -std=c++17 "$old/compile_rules.cpp" -o compiler
g++ -O3 -std=c++17 "$root/deep_filter.cpp" -o deep_filter
g++ -O3 -std=c++17 "$root/nonmono_checker.cpp" -o nonmono_checker
timeout 10s python3 "$root/blocks.py"
timeout 10s ./filter pool.bin block_rules.txt 0 "$(wc -l < block_rules.txt)" 4 block_reasons.bin
timeout 15s python3 "$root/audit_blocks.py" .
timeout 10s python3 "$root/checkerboard.py"
timeout 10s ./filter after_blocks.bin checker_rules.txt 0 "$(wc -l < checker_rules.txt)" 4 checker_reasons.bin
timeout 15s python3 "$root/audit_checker.py" .
timeout 10s ./deep_filter after_checker.bin deep_sources.txt deep_reasons.tsv
timeout 15s python3 "$root/audit_finite.py" .
timeout 12s ./nonmono_checker after_deep.bin nonmono_reasons.tsv 10 10000
timeout 10s python3 "$root/audit_nonmono.py" .
mkdir -p final_rules
python3 - <<'PY'
import json
from pathlib import Path
rs=[json.loads(l) for f in ('new_sat_sources.jsonl','minimized.jsonl') for l in open(f)]
with open('final_rules/sources.jsonl','w') as f,open('final_rules/sources.txt','w') as g:
 for i,r in enumerate(rs):f.write(json.dumps(r)+'\n');g.write(' '.join(map(str,[i,r['mask'],r['n']]+r['a']+r['b']+r['t']))+'\n')
PY
timeout 10s ./compiler final_rules/sources.txt final_rules/rules.txt
timeout 10s ./filter after_nonmono.bin final_rules/rules.txt 0 "$(wc -l < final_rules/rules.txt)" 4 final_rules/reasons.bin
timeout 25s python3 "$root/../parity/audit_transfer.py" after_nonmono.bin final_rules final.bin
sha256sum -c "$root/derived.sha256"
python3 - <<'PY' > results_final.tsv
import numpy as np
from itertools import combinations_with_replacement as CR
T=list(CR(range(4),4));M=sum(1<<T.index((c,)*4) for c in range(4));p=np.fromfile('final.bin',dtype='<u8');n=len(p);k=int(np.count_nonzero(p&M));assert n==395412 and k==26115
print('category\torbits\nSAP\t5594095\nNON_AP\t'+str(1432772864-5594095-n)+'\nOPEN_UNBOUNDED\t'+str(k)+'\nOPEN_BOUNDED\t'+str(n-k)+'\nTOTAL\t1432772864')
PY
diff -u "$root/results_final.tsv" results_final.tsv
printf 'PASS: reproducible parity-free block and finite transfer census\n'
