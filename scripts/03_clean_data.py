import runpy,re
from pathlib import Path

q=runpy.run_path(str(Path(__file__).with_name('02_quality_check.py')))
read,write,S,O,D=[q[k] for k in ('read','write','S','O','D')]
# Conservative, explicit substitutions only; no global guessing of damaged years.
fixes={'Flo- rence':'Florence','Leg- horn':'Leghorn','Mod- ena':'Modena',']an.':'Jan.',']ul.':'Jul.','1J8J':'1783','0ct.':'Oct.'}
rows=[];log=[]
for i,r in enumerate(read(S),1):
 a=dict(entry_id=i,**r)
 for field in ('italy_dates','itinerary'):
  old=r[field];new=old
  for x,y in fixes.items():new=new.replace(x,y)
  new=re.sub(r'\b(17\d)\s+(\d)\b',r'\1\2',new)
  if new!=old:log.append(dict(entry_id=i,field=field,original=old,normalized=new))
  a[field+'_clean']=new
 rows.append(a)
write(D/'travellers_clean.csv',rows,list(rows[0]));write(O/'cleaning_log.csv',log,['entry_id','field','original','normalized']);print('Changed fields:',len(log))
