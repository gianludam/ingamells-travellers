import csv,re
from pathlib import Path

B = Path(__file__).resolve().parent.parent
O = B / "outputs"
D = B / "data" / "processed"

O.mkdir(parents=True, exist_ok=True)
D.mkdir(parents=True, exist_ok=True)

S = B / "data" / "raw" / "travellers_full_v6.csv"

def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rows,fields):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
if __name__=='__main__':
 out=[]
 for i,r in enumerate(read(S),1):
  d,t,n=r['italy_dates'],r['itinerary'],r['name']; flags=[]
  for k,v in [('missing_name',not n),('missing_dates',not d),('missing_itinerary',not t),('short_name',bool(re.fullmatch(r'[A-Z]\.?',n))),('segment_mismatch',len(d.split('|'))!=len(t.split('|'))),('unbalanced_parentheses',t.count('(')!=t.count(')')),('unbalanced_brackets',t.count('[')!=t.count(']')),('split_word',re.search(r'\w-\s+[a-z]',t)),('ocr_suspect',re.search(r'\]an\.|\]ul\.|\b1[67J](?=[\dJSoO]{2}\b)(?=[\dJSoO]*[JSoO])[\dJSoO]{2}\b|\b17\d\s+\d\b',t+d)),('cross_reference',re.search(r'\bsee\b',t,re.I)),('qualified_date',re.search(r'\b(?:by|after|before|circa|spring|summer|winter|autumn)\b',t,re.I)),('possible_prose',re.search(r'\b(?:wrote|arrived|working|travelling|accompanied)\b',t,re.I))]:
   if v:flags.append(k)
  for k in flags:out.append(dict(entry_id=i,issue=k,**r))
 write(O/'quality_report.csv',out,['entry_id','issue','surname','name','italy_dates','itinerary','volume_page'])
 from collections import Counter
 print(len(out),Counter(r['issue'] for r in out))
