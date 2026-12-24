"""Prueft die Geschichte und schreibt missions.json, texte_{ar,en,de}.json und GESCHICHTE.md"""
import json,re,sys
from welt import *; from missionen import *
D='../data/poi.json'; L=('ar','en','de'); T={l:{} for l in L}; out=[]; money=0; F=[]
def add(k,t): 
    assert len(t)>=3 and all(t[:3]),k
    for l,v in zip(L,t): T[l][k]=v
for k,v in P.items(): add('place.'+k,v[2:]); (-9000<v[0]<9000 and -8000<v[1]<8000) or F.append(('Ort',k))
for k,v in W.items(): add('who.'+k,v)
for k,v in V.items(): add('veh.'+k,v)
for i,c in enumerate(C): add(f'chapter.{i+1}',c)
def goal(a,n,p,i):
    d=dict(p=P[p][2+i] if p else '',n=n or '',w=W[n][i] if n in W else '',v=V[n][i] if n in V else ''); return (G1 if n=='1' and a in G1 else G)[a][i].format(**d)
ids=set(); prev=None; TOT=0
for ch,id,ti,who,at,st,pay,tx,ln in S:
    if id in ids: F.append(('doppelt',id))
    ids.add(id); add(f'm.{id}.title',ti); add(f'm.{id}.text',tx); add(f'm.{id}.line',ln[1:]); assert who in W and ln[0] in W and at in P,id; steps=[]
    for j,s in enumerate(st.split(';')):
        m=re.fullmatch(r'(\w+)(?::(\w+))?(?:@(\w+))?',s); a,n,p=m.groups(); assert a in G,(id,s); assert p is None or p in P,(id,s)
        if a in('talk','chase','follow','protect'): assert n in W,(id,s)
        if a in('steal','bring'): assert n in V,(id,s)
        if a=='buy':
            if money<int(n): F.append((id,'Geld reicht nicht',money,int(n)))
            money-=int(n)
        add(f'm.{id}.goal{j+1}',tuple(goal(a,n,p,i) for i in range(3))); q=dict(type=a); 
        if n: q['value']=int(n) if n.isdigit() else n
        if p: q['place']=p; q['x'],q['z']=P[p][:2]
        steps.append(q)
    money+=pay; TOT+=pay; out.append(dict(id=id,chapter=ch,giver=who,start=at,x=P[at][0],z=P[at][1],requires=prev,reward=pay,balance_after=money,steps=steps,speaker=ln[0])); prev=id
dead={'bolya':'bolyastod','radwan':'radwansende'}
for w,mm in dead.items():
    i=[o['id'] for o in out].index(mm)
    for o in out[i+1:]:
        if o['giver']==w or o['speaker']==w or any(s.get('value')==w for s in o['steps']): F.append((w,'kommt nach Tod vor',o['id']))
i=[o['id'] for o in out].index('zizosende')
for o in out[i+1:]:
    if o['giver']=='zizo' or any(s.get('value')=='zizo' for s in o['steps']): F.append(('zizo nach Ende',o['id']))
for o in out[[o['id'] for o in out].index('verrat')+1:i]:
    if any(s['type']=='talk' and s.get('value')=='zizo' for s in o['steps']): F.append(('zizo ist Feind',o['id']))
for i,(t,_) in enumerate(ENDEN): add(f'end.{i+1}',t)
for k,t,n,_ in N: add('side.'+k,t)
ar=[k for k,v in T['ar'].items() if not re.search('[\u0600-\u06ff]',v)]; assert not ar,ar
bal={o['id']:o['balance_after'] for o in out}
for k,v in dict(million=10**6,hundert=10**8).items(): bal[k]>=v or F.append((k,'Kontostand passt nicht zum Titel',bal[k]))
print(len(out),'Hauptmissionen,',sum(n[2] for n in N),'Nebenaufgaben,',sum(len(o['steps']) for o in out),'Ziele,',len(P),'Orte; Endstand',money,'EGP; Texte je Sprache',{l:len(T[l]) for l in L}); print('FEHLER',F)
if F: sys.exit(1)
json.dump(dict(title=dict(ar='ملك إسكندرية',en='King of Alexandria',de='König von Alexandria'),start_vehicle='tuktuk',currency='EGP',missions=out,places={k:dict(x=v[0],z=v[1]) for k,v in P.items()},side=[dict(id=k,count=n) for k,_,n,_ in N],endings=3),open('missions.json','w'),ensure_ascii=False,indent=1)
for l in L: json.dump(T[l],open(f'texte_{l}.json','w'),ensure_ascii=False,indent=0)
g=['# König von Alexandria · ملك إسكندرية','','Ein Junge mit einem geliehenen Tuktuk in Gheit El-Enab. Am Ende gehört ihm Qasr El-Montazah. Dazwischen liegen 70 Hauptmissionen und die ganze Stadt.','','Alle Figuren und Ereignisse sind erfunden. „El-Zarqa“ ist eine erfundene Droge. Die Orte sind echt.','','## Figuren','']+[f'- **{v[2]}** ({v[0]}): {v[3]}' for v in W.values()]
for i,c in enumerate(C):
    g+=['',f'## Kapitel {i+1}: {c[2]} · {c[0]}','',c[3],'']
    for o in [o for o in out if o['chapter']==i+1]:
        k=o['id']; g+=[f"**{out.index(o)+1}. {T['de'][f'm.{k}.title']}** · {T['ar'][f'm.{k}.title']}  ",f"{T['de'][f'm.{k}.text']}  ",f"*{T['de']['who.'+o['speaker']]}: „{T['de'][f'm.{k}.line']}“*  ",'Ziele: '+' → '.join(T['de'][f'm.{k}.goal{j+1}'] for j in range(len(o['steps'])))+f"  ",f"Lohn: {o['reward']:,} EGP".replace(',','.'),'']
g+=['## Drei Enden','']+[f'- **{t[2]}** ({t[0]}): {x}' for t,x in ENDEN]+['','## Nebenaufgaben (geplant)','']+[f'- **{t[2]}** ({t[0]}), {n} Stück: {x}' for _,t,n,x in N]
open('GESCHICHTE.md','w').write('\n'.join(g)+'\n')
