import json,sys
from pathlib import Path
d=Path(sys.argv[1]);out=Path(sys.argv[2]);rows=[json.loads(l) for p in sorted((d/'satfull').glob('worker[0-9].jsonl')) for l in p.open()];assert len(rows)==184
with (out/'sources.txt').open('w') as f:
 for i,r in enumerate(rows):f.write(' '.join(map(str,[i,r['mask'],r['n']]+r['a']+r['b']+r['t']))+'\n')
with (out/'sources.jsonl').open('w') as f:
 for r in rows:f.write(json.dumps(r)+'\n')
