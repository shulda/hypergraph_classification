"""Convert archived literal JSONL diagrams to the exact-rule compiler format."""
import json,sys
with open(sys.argv[1]) as f,open(sys.argv[2],'w') as g:
 for i,l in enumerate(f):
  w=json.loads(l)
  print(i,w['mask'],w['n'],*w['a'],*w['b'],*w['t'],file=g)
