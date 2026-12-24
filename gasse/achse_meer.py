"""Ekbal-Strasse vom Ende von achse_ekbal.json bis zur Corniche verlaengern: Mitte zwischen den echten Hauswaenden, der alte Teil bleibt unveraendert.
Dazu Tramgleise, Corniche-Fahrbahnen und Kuestenlinie in Szenenmetern. Aufruf: python achse_meer.py -> Schluessel 'meer' in achse_ekbal.json"""
import json,os,numpy as np,shapely
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union,linemerge
HG=os.path.dirname(os.path.abspath(__file__)); d=json.load(open(HG+'/karte_ekbal.json')); P=lambda p:[(p[i],p[i+1]) for i in range(0,len(p),2)]; A=json.load(open(HG+'/achse_ekbal.json'))
U=[Polygon(P(u['p'])).buffer(0) for u in json.load(open(HG+'/umrisse_ekbal.json')) if u['h']>2]; u=unary_union(U)
L=linemerge([LineString(P(e['p'])) for e in d['e'] if e['n'][0]=='شارع الاقبال']); q0=np.array(A['mitte'][-1])
S=np.arange(640,L.length+3,5.); O=np.arange(-3,15.1,.25)
def rahmen(s): s=min(s,L.length-7); p,q=np.array(L.interpolate(s-6).coords[0]),np.array(L.interpolate(s+6).coords[0]); t=(q-p)/np.linalg.norm(q-p); return t,np.array((-t[1],t[0]))
def pkt(s,o): t,n=rahmen(s); c=np.array(L.interpolate(min(s,L.length)).coords[0])+t*max(0,s-L.length); return c+n*o
t,n=rahmen(635); o0=float((q0-np.array(L.interpolate(635).coords[0]))@n); K=np.zeros((len(S),len(O))); print('Versatz am Anschluss',round(o0,2),'Achse',round(L.length))
for i,s in enumerate(S):
    t,n=rahmen(s)
    for j,o in enumerate(O):
        a=np.arange(-5.6,5.7,.8); c=pkt(s,o); K[i,j]=sum(u.contains(Point(*(c+n*x+t*k))) for x in a for k in(-2,0,2))/(3*len(a))-.10*sum(u.contains(Point(*(c+n*x))) for x in(-6.9,6.9))
G=[K[0]+.35*np.abs(O-o0)]; V=[]
for i in range(1,len(S)): T=G[-1][None,:]+.35*np.abs(O[:,None]-O[None,:]); v=T.argmin(1); V.append(v); G.append(T.min(1)+K[i])
j=int(G[-1].argmin()); J=[j]
for v in V[::-1]: j=int(v[j]); J.append(j)
off=np.array([O[j] for j in J[::-1]]); off=np.convolve(np.r_[[o0]*4,off,[off[-1]]*4],np.ones(9)/9,'valid'); print('Versatz',off.round(1))
A['meer']=[pkt(s,o).round(2).tolist() for s,o in zip(S,off)]; json.dump(A,open(HG+'/achse_ekbal.json','w'))
M=LineString(A['mitte']+A['meer']); print('Laenge',M.length); W=[]
for s in np.arange(M.length-165,M.length-3,6):
    c=np.array(M.interpolate(s).coords[0]); q=np.array(M.interpolate(s+1).coords[0]); t=q-c; n=np.array((-t[1],t[0])); r=[]
    for g in(1,-1): x=LineString([c,c+n*g*30]).intersection(u); r.append(round(Point(c).distance(x),1) if not x.is_empty else None)
    W.append((round(s),round(c[0]-2385),round(-2535-c[1]),r))
print(W)
