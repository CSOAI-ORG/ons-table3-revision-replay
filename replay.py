import argparse,csv,hashlib,io,re,sys
from decimal import Decimal
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={'original':'3b01341747da1fc5963bd3d9648f8d6baa7a29c1a1bfaba2f31b36475a6d0c7c','corrected':'63a18711d4b4acfd96a0315e2ce83c6605100612913bec7334030d2b6f322d65'}
Q=['Q1 2025','Q2 2025','Q3 2025','Q4 2025','Q1 2026']
M=['gross_million_gbp','alignment_million_gbp','gross_ex_alignment_million_gbp','reported_growth_percent']
def reject(why): raise ValueError(why)
def read(raw):
 rows=list(csv.reader(io.StringIO(raw.decode('utf8'),newline='')))
 if not rows or rows[0]!=['quarter','metric','value']:reject('WRONG_HEADER')
 out={}
 for row in rows[1:]:
  if len(row)!=3:reject('WRONG_WIDTH')
  q,m,v=row
  if q not in Q or m not in M or (q,m) in out:reject('UNKNOWN_OR_DUPLICATE_CELL')
  if not re.fullmatch('-?[0-9]+(?:\\.[0-9]+)?',v):reject('WRONG_LITERAL')
  if m!=M[-1] and not re.fullmatch('-?[0-9]+',v):reject('WRONG_UNIT_VALUE')
  out[(q,m)]=Decimal(v)
 if len(out)!=len(Q)*len(M):reject('MISSING_CELL')
 return out
def delta(d):
 if not d:return '0'
 q=format(d,'f');return q.rstrip('0').rstrip('.') if '.' in q else q
def replay(paths):
 by={}
 for f in paths:
  raw=f.read_bytes()
  role=next((k for k,v in PINS.items() if H(raw)==v),None)
  if role is None:reject('UNKNOWN_INPUT_DIGEST')
  if role in by:reject('DUPLICATE_EDITION')
  by[role]=read(raw)
 if set(by)!=set(PINS):reject('MISSING_EDITION')
 v=io.StringIO(newline='');w=csv.writer(v,lineterminator='\n')
 w.writerow(('quarter','metric','original','corrected','difference','changed'))
 for key in ((q,m) for q in Q for m in M):
  a=by['original'][key];b=by['corrected'][key]
  w.writerow((*key,delta(a),delta(b),delta(b-a),'true' if b!=a else 'false'))
 return v.getvalue().encode()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('inputs',nargs='*',type=Path);a=p.parse_args()
 try:
  out=replay(a.inputs or [Path('inputs/original.csv'),Path('inputs/corrected.csv')])
  f=Path('results/table3-diff.csv');f.parent.mkdir(exist_ok=True)
  if f.exists():reject('OUTPUT_EXISTS_USE_CLEAN_DIRECTORY')
  with f.open('xb') as target: target.write(out)
 except (ValueError,OSError) as e:
  print(e,file=sys.stderr);raise SystemExit(2)
