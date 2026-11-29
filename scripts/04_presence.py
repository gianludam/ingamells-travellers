import runpy,re
from pathlib import Path
q=runpy.run_path(str(Path(__file__).with_name('02_quality_check.py')))
read,write,O,D=[q[k] for k in ('read','write','O','D')]
M='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); MR=r'\b('+'|'.join(M)+r')\b'
Y=r'\b(1[678]\d{2})\b'
def period(s):
 m=re.search(r'\b(1[678]\d{2})(?:\s*-\s*(\d{1,4}))?',s)
 if not m:return None
 a=int(m[1]); b=a
 if m[2]:
  n=len(m[2]); b=a//10**n*10**n+int(m[2]); b+=10**n if b<a else 0
 return (a,b) if b-a<100 else None
# Explicit gazetteer; unmatched fragments go to review, not silently discarded.
alias={x:x for x in 'Venice Rome Florence Naples Turin Milan Genoa Pisa Padua Verona Mantua Bologna Vicenza Brescia Siena Lucca Parma Modena Ferrara Perugia Ancona Livorno Ravenna Pavia Cremona Bergamo Como Trento Trieste Palermo Messina Catania Syracuse Salerno Caserta Capua Pozzuoli Portici Herculaneum Pompeii Paestum Sorrento Amalfi Tivoli Frascati Viterbo Terni Narni Spoleto Assisi Foligno Loreto Pesaro Rimini Faenza Forli Cesena Imola Arezzo Cortona Pistoia Prato Cento Lodi Piacenza Tortona Alessandria Asti Novara Vercelli Cuneo Nice Savona Sanremo Massa Carrara Sarzana Chioggia Treviso Udine Gorizia Bassano Feltre Belluno Rovigo Orvieto Gubbio Urbino Fano Senigallia Jesi Fabriano Macerata Recanati Ascoli Teramo Aquila Sulmona Bari Brindisi Lecce Taranto Otranto Foggia Benevento Avellino Cosenza Reggio Agrigento Trapani Marsala Taormina Noto Cagliari Sassari'.split()}
alias.update({'Leghorn':'Livorno','Venezia':'Venice','Roma':'Rome','Firenze':'Florence','Napoli':'Naples','Mantova':'Mantua','Padova':'Padua','Genova':'Genoa','Milano':'Milan','Isola Bella':'Isola Bella','Italy':'Italy','northern Italy':'Northern Italy','Sicily':'Sicily','Tuscany':'Tuscany','Lombardy':'Lombardy','Piedmont':'Piedmont','Sardinia':'Sardinia'})
areas={'Italy','Northern Italy','Sicily','Tuscany','Lombardy','Piedmont','Sardinia'}
pat=re.compile(r'^('+ '|'.join(map(re.escape,sorted(alias,key=len,reverse=True)))+r')\b',re.I); lookup={k.lower():v for k,v in alias.items()}
rows=[];review=[]
for r in read(D/'travellers_clean.csv'):
 ds=r['italy_dates_clean'].split('|'); ts=r['itinerary_clean'].split('|'); base={k:r[k] for k in ('entry_id','surname','name','volume_page')}
 def issue(reason,fragment):review.append(dict(**base,reason=reason,fragment=fragment))
 if len(ds)!=len(ts):issue('segment mismatch',r['itinerary']);continue
 for d,t in zip(ds,ts):
  p=period(d)
  if not p:continue
  a,b=p; current=a if a==b else None
  t=re.sub(r'\[[^\]]*\]',' ',t); t=re.sub(r'\bwith visits? to\b','; VISIT ',t,flags=re.I)
  # Split at top-level separators; preserve dates and notes inside parentheses.
  parts=[];depth=0;start=0
  for j,c in enumerate(t):
   if c=='(':depth+=1
   elif c==')':depth=max(0,depth-1)
   elif c in ',;' and depth==0:parts.append(t[start:j]);start=j+1
  parts.append(t[start:]); local=[]
  for part in parts:
   part=part.strip(' .-'); visit=part.startswith('VISIT ');part=part.removeprefix('VISIT ')
   m=pat.match(part)
   if not m:
    if part:issue('unrecognized fragment',part)
    continue
   place=lookup[m[0].lower()]; rest=part[m.end():].strip(); dm=re.match(r'\(([^)]*)\)',rest); date=dm[1].split(';')[0].split(':')[0] if dm else ''
   if rest and not dm:issue('unparsed place suffix',part)
   ys=[int(y) for y in re.findall(Y,date)]; ms=list(re.finditer(MR,date,re.I)); mons=[M.index(x[0].title())+1 for x in ms]; lo=hi=''; ev='undated'; year=''; qual=bool(re.search(r'\b(by|after|before|c\.|late|early)\b',date,re.I)); rng=len(ms)>=2 and '-' in date[ms[0].end():ms[-1].start()]
   if ys:current=ys[-1]
   if mons:
    if rng and len(ys)>=2 and not qual:
     lo=f'{ys[0]}-{mons[0]:02}';hi=f'{ys[-1]}-{mons[-1]:02}';ev='explicit_interval'
    elif rng and len(ys)==1 and not qual and mons[0]<=mons[-1]:
     lo=f'{ys[0]}-{mons[0]:02}';hi=f'{ys[0]}-{mons[-1]:02}';ev='inferred_interval'
    elif rng and not ys and a==b and mons[0]<=mons[-1] and not qual:
     lo=f'{a}-{mons[0]:02}';hi=f'{a}-{mons[-1]:02}';ev='inferred_interval'
    elif len(mons)==1 and (ys or current):
     y=ys[0] if ys else current;lo=hi=f'{y}-{mons[0]:02}';ev='qualified_date' if qual else ('explicit_month' if ys else 'inferred_year')
    else:ev='unresolved_date'
   elif ys:year=str(ys[0]);ev='year_only'
   elif a==b:year=str(a);ev='year_only'
   if lo and (lo>hi or int(lo[:4])<a-1 or int(hi[:4])>b+1):issue('date outside period or reversed',part);lo=hi='';ev='unresolved_date'
   local.append(dict(**base,place=place,geography='area' if place in areas else 'city',period=d.strip(),period_start=a,period_end=b,local_date=date,start_month=lo,end_month=hi,year=year,evidence=ev,role='visit' if visit else 'unspecified',fragment=part,itinerary_original=r['itinerary']))
  # Undated stops bounded by adjacent dated stops: a possible window, not continuous presence.
  for j,v in enumerate(local):
   if v['local_date'] or v['start_month']:continue
   prev=next((x for x in reversed(local[:j]) if x['end_month'] and x['evidence']!='qualified_date'),None); nxt=next((x for x in local[j+1:] if x['start_month'] and x['evidence']!='qualified_date'),None)
   if prev and nxt and prev['end_month']<=nxt['start_month']:
    v.update(start_month=prev['end_month'],end_month=nxt['start_month'],evidence='possible_window',year='')
  rows.extend(local)
write(D/'presence.csv',rows,list(rows[0]));write(O/'presence_review.csv',review,['entry_id','surname','name','volume_page','reason','fragment']);print('Presence records',len(rows),'Review fragments',len(review))
