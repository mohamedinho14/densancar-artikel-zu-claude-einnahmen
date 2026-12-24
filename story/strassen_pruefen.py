"""Prueft: liegt jeder Ort an einer befahrbaren Strasse, und haengen alle Orte am selben Strassennetz? (ohne Einbahnregeln)"""
import json,base64,struct,math
from welt import P
b=base64.b64decode(next(r['edges'] for r in json.load(open('../data/roads.json')) if 'edges' in r)); o=0; E=[]; par={}
def find(a):
    par.setdefault(a,a)
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
while o<len(b):
    n,c=b[o],b[o+1]; o+=6; v=struct.unpack_from('<%dh'%(2*n),b,o); o+=4*n
    if c<=9: p=[(v[i]/4,v[i+1]/4) for i in range(0,2*n,2)]; E.append(p); par[find(p[0])]=find(p[-1])
from collections import Counter; big=Counter(find(p[0]) for p in E).most_common(1)[0][0]
out={}
for k,(x,z,*_) in P.items():
    best=(9e9,)
    for p in E:
        if find(p[0])!=big: continue
        for (ax,az),(bx,bz) in zip(p,p[1:]):
            dx,dz=bx-ax,bz-az; t=max(0,min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz or 1))); q=(ax+dx*t,az+dz*t); d=math.dist(q,(x,z))
            if d<best[0]: best=(d,)+q
    out[k]=best
print(len(E),'Strassenabschnitte;',len(out),'Orte; weiter als 60 m vom Hauptnetz:',{k:round(v[0]) for k,v in out.items() if v[0]>60})
json.dump({k:dict(x=round(v[1],1),z=round(v[2],1)) for k,v in out.items()},open('haltepunkte.json','w'),indent=0)
