import sys,json
from pathlib import Path
D=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
xs=[json.loads(l) for f in sorted(D.glob('w*.jsonl')) for l in f.open()]
with (out/'sources.jsonl').open('w') as f,(out/'sources.txt').open('w') as g:
 for i,w in enumerate(xs):
  f.write(json.dumps({'witness':w})+'\n');g.write(' '.join(map(str,[i,w['mask'],w['n'],*w['a'],*w['b'],*w['t']]))+'\n')
print('source rows',len(xs))
