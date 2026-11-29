import runpy,html,collections
from pathlib import Path
q=runpy.run_path(str(Path(__file__).with_name('02_quality_check.py')))
read,O,D,B=[q[k] for k in ('read','O','D','B')]
esc=html.escape
cols=[f'{y}-{m:02}' for y in range(1782,1786) for m in range(1,13)]+[f'{y}-?' for y in range(1782,1786)]+['Unresolved']
rows=read(D/'presence.csv'); cells=collections.defaultdict(dict); strict={'explicit_month','explicit_interval'}
for r in rows:
 if int(r['period_start'])>1785 or int(r['period_end'])<1782:continue
 if r['start_month']: slots=[c for c in cols[:48] if r['start_month']<=c<=r['end_month']]
 elif r['year']:slots=[r['year']+'-?'] if r['year']+'-?' in cols else []
 else:slots=['Unresolved']
 for c in slots:cells[r['place'],c].setdefault(r['entry_id'],[]).append(r)
places=sorted({p for p,c in cells},key=lambda p:(-sum(len(cells[p,c]) for c in cols),p))
head='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Travellers 1782–1785</title><style>body{font:14px system-ui;margin:20px;color:#203040}main{display:grid;grid-template-columns:minmax(0,3fr) minmax(280px,1fr);gap:16px}.scroll{overflow:auto;max-height:78vh}table{border-collapse:separate;border-spacing:2px}th{position:sticky;top:0;background:white;z-index:2;font-size:11px}th:first-child,td:first-child{position:sticky;left:0;background:white;min-width:100px;z-index:1}td{text-align:center;min-width:30px;height:28px;background:#f2f4f6}a{display:block;text-decoration:none;color:inherit;padding:5px}aside{height:78vh;overflow:auto;border-left:1px solid #ccc;padding:12px}.panel{display:none}.panel:target{display:block}summary{cursor:pointer;padding:6px}p{line-height:1.5}.strong{background:#225680;color:white}.mixed{background:#a9c7dd}.weak{background:#e8dfc5}small{color:#555}</style><h1>Travellers in Italy · 1782–1785</h1><p>Each cell counts distinct entries, not verified unique people. Dark blue: explicit month or interval; light blue: mixed evidence; beige: inferred, qualified or unresolved evidence only. Possible windows are not continuous stays. Click a cell, then a name. Year-only and unresolved columns are at the right.</p><main><div class="scroll"><table><thead><tr><th>Place</th>'''
head+=''.join('<th>'+esc(c)+'</th>' for c in cols)+'</tr></thead><tbody>'; panels=[]
for i,p in enumerate(places):
 head+='<tr><td>'+esc(p)+'</td>'
 for j,c in enumerate(cols):
  group=cells[p,c]; n=len(group)
  if not n:head+='<td></td>';continue
  k=sum(any(r['evidence'] in strict for r in rr) for rr in group.values()); cls='strong' if k==n else 'mixed' if k else 'weak'; id=f'c{i}-{j}'
  head+=f'<td class="{cls}"><a href="#{id}" title="{k} explicit / {n} total">{n}</a></td>'
  panel=f'<section class="panel" id="{id}"><h2>{esc(p)} · {esc(c)}</h2><p>{n} entries; {k} explicit</p>'
  for rr in sorted(group.values(),key=lambda rr:(rr[0]['surname'],rr[0]['name'])):
   r=rr[0];panel+='<details><summary>'+esc(r['surname']+', '+r['name']+' · p. '+r['volume_page'])+'</summary>'
   for v in rr:panel+='<p><b>'+esc(v['evidence'])+'</b> · '+esc(v['fragment'])+' · '+esc(v['period'])+'</p>'
   panel+='<p>'+esc(r['itinerary_original'])+'</p></details>'
  panels.append(panel+'</section>')
 head+='</tr>'
(B/'docs'/'heatmap_1782_1785.html').write_text(head+'</tbody></table></div><aside><p>Select a cell to inspect evidence.</p>'+''.join(panels)+'</aside></main></html>',encoding='utf-8');print('Locations',len(places),'Nonempty cells',len(panels))
