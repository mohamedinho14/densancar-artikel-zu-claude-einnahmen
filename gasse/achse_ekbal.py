"""Ekbal-Strasse einpassen: Die Strassenlinie der Karte liegt etwa 6 m neben der freien Gasse zwischen den echten
Hausumrissen. Hier wird die Mitte zwischen den Hauswaenden gesucht. Aufruf: python achse_ekbal.py -> achse_ekbal.json"""
import json,os,numpy as np,shapely
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,linemerge
from shapely.affinity import translate
HG=os.path.dirname(os.path.abspath(__file__)); d=json.load(open(HG+'/karte_ekbal.json')); P=lambda p:[(p[i],p[i+1]) for i in range(0,len(p),2)]
U=[Polygon(P(u['p'])).buffer(0) for u in json.load(open(HG+'/umrisse_ekbal.json'))]; u=unary_union(U); shapely.prepare(u)
L=linemerge([LineString(P(e['p'])) for e in d['e'] if e['n'][0]=='شارع الاقبال'])
S=np.arange(110,640,5.); O=np.arange(-3,15.1,.25); K=np.zeros((len(S),len(O)))
def rahmen(s): p,q=np.array(L.interpolate(s-6).coords[0]),np.array(L.interpolate(s+6).coords[0]); t=(q-p)/np.linalg.norm(q-p); return np.array(L.interpolate(s).coords[0]),t,np.array((-t[1],t[0]))
for i,s in enumerate(S):
    c,t,n=rahmen(s)
    for j,o in enumerate(O): # Kosten: bebaute Punkte im 10,6 m breiten Streifen um diese Mitte, aussen gewuenscht
        a=np.arange(-5.25,5.3,.75); K[i,j]=sum(u.contains(Point(*(c+n*(o+x)+t*k))) for x in a for k in(-2,0,2))/(3*len(a))
        w=[u.contains(Point(*(c+n*(o+x)))) for x in(-6.6,6.6)]; K[i,j]-=.12*sum(w)
# ruhige Linie durch alle Schnitte (dynamische Programmierung)
G=[K[0]]; V=[]
for i in range(1,len(S)):
    T=G[-1][None,:]+.35*np.abs(O[:,None]-O[None,:]); v=T.argmin(1); V.append(v); G.append(T.min(1)+K[i])
j=int(G[-1].argmin()); J=[j]
for v in V[::-1]: j=int(v[j]); J.append(j)
off=np.array([O[j] for j in J[::-1]]); off=np.convolve(np.pad(off,4,'edge'),np.ones(9)/9,'valid')
M=[]
for s,o in zip(S,off): c,t,n=rahmen(s); M.append((c+n*o).round(2).tolist())
print('Versatz der Mitte',off.min().round(1),np.median(off).round(1),off.max().round(1)); ML=LineString(M)
W=[]
for s in np.arange(5,ML.length-5,4):
    p,q=np.array(ML.interpolate(s-1).coords[0]),np.array(ML.interpolate(s+1).coords[0]); t=(q-p)/np.linalg.norm(q-p); n=np.array((-t[1],t[0])); c=(p+q)/2; r=[]
    for g in(1,-1): x=LineString([c,c+n*g*12]).intersection(u); r.append(ML.distance(x) if not x.is_empty else np.nan)
    W.append(r)
W=np.array(W); b=W.sum(1); b=b[~np.isnan(b)]; print('Wand zu Wand: Schnitte',len(b),'25/50/75 %',np.percentile(b,[25,50,75]).round(1),'Verdeckt',(b<4).sum())
# Nebenstrassen: gemeinsamer Versatz, bei dem sie am wenigsten durch Haeuser laufen
Z=box(2270,-2700,2500,-2400); R=[LineString(P(e['p'])) for e in d['e'] if 3<e['c']<9 and len(e['p'])>3 and e['n'][0]!='شارع الاقبال']; R=unary_union([r for r in R if r.intersects(Z)]).intersection(Z)
best=min((translate(R,x,z).buffer(2).intersection(u).area,abs(x)+abs(z),x,z) for x in range(-4,15,1) for z in range(-8,11,1)); print('Nebenstrassen: Versatz',best[2:],'Ueberdeckung',round(best[0]),'statt',round(R.buffer(2).intersection(u).area),'von',round(R.buffer(2).area))
json.dump({'mitte':M,'neben':best[2:]},open(HG+'/achse_ekbal.json','w'))
