"""Lage der ganzen Ekbal-Strasse in Szenenkoordinaten des Nahstuecks: Achse, Grundrisse, Nebenstrassen, Kueste.
s = Meter ab Suedende der Achse (Fahrtrichtung zum Meer), x etwa 149-s; Seite 'O' liegt bei +y, 'W' bei -y (beim Fahren rechts bzw. links)."""
import json,os,math
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union,linemerge
from shapely.geometry.polygon import orient
HG=os.path.dirname(os.path.abspath(__file__)); G=HG+'/../gasse/'
A=json.load(open(G+'achse_ekbal.json')); AX=LineString([(x-2385,-2535-z) for x,z in A['sued']+A['mitte']+A['meer']]); Q0=AX.project(Point(A['mitte'][0][0]-2385,-2535-A['mitte'][0][1]))
_p,_a,_b=(AX.interpolate(Q0+q) for q in(41,55,20)); _l=math.hypot(_b.x-_a.x,_b.y-_a.y); DX,DY=(_b.x-_a.x)/_l,(_b.y-_a.y)/_l
def um(x,y): # gasse-Koordinaten -> Szene
    x-=_p.x; y-=_p.y; return x*DX+y*DY-5.6,-x*DY+y*DX+6.4
def welt(x,z): return um(x-2385,-2535-z)
ACHSE=LineString([um(*c) for c in AX.coords]); L=ACHSE.length
def ort(s): q=ACHSE.interpolate(min(max(s,0),L)); e=max(0,s-L); return q.x-e,q.y
def glatt(s,w=10): P=[ort(s+d) for d in range(-w,w+1,2)]; return sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)
def richt(s): a,b=glatt(s-4),glatt(s+4); l=math.hypot(b[0]-a[0],b[1]-a[1]); return (b[0]-a[0])/l,(b[1]-a[1])/l # Fahrtrichtung
def punkt(s,o): # o>0: Ostseite (rechts der Fahrt)
    x,y=glatt(s); tx,ty=richt(s); return x+ty*o,y-tx*o
def sv(x,y): # Szene -> (s, Abstand mit Vorzeichen)
    s=ACHSE.project(Point(x,y)); a=ort(s); tx,ty=richt(s); return s,(x-a[0])*ty-(y-a[1])*tx
def haeuser(breit=60,s0=165,s1=None):
    r=[]; korr=ACHSE.buffer(breit)
    for q in json.load(open(G+'umrisse_ekbal.json')):
        p=q['p']; pg=Polygon([welt(p[i],p[i+1]) for i in range(0,len(p),2)]).buffer(0); pg=max(getattr(pg,'geoms',[pg]),key=lambda g:g.area) if not pg.is_empty else pg
        if pg.is_empty or not pg.intersects(korr): continue
        s,o=sv(pg.centroid.x,pg.centroid.y); d=pg.distance(ACHSE)
        if s<s0-20: continue
        r.append(dict(pg=orient(pg.simplify(.25),1),h=q['h'],c=q['c'],s=s,o=o,d=d))
    return r
def strassen():
    """[(Linie, Breite, Klasse, Name)] der Nebenstrassen"""
    return [(LineString([welt(e['p'][i],e['p'][i+1]) for i in range(0,len(e['p']),2)]),e['w'],e['c'],e['n']) for e in json.load(open(G+'karte_ekbal.json'))['e'] if len(e['p'])>3]
if __name__=='__main__':
    H=haeuser(); print('L',round(L),len(H)); [print(round(q['s']),round(q['o']),'d',round(q['d'],1),'h',q['h'],'c',q['c'],'A',round(q['pg'].area),'n',len(q['pg'].exterior.coords)) for q in sorted(H,key=lambda q:q['s']) if q['d']<22]
    for l,w,c,n in strassen():
        if l.distance(ACHSE)<9:
            i=l.intersection(ACHSE.buffer(9)); q=i.centroid; s,o=sv(q.x,q.y); a=sv(*l.coords[0]); b=sv(*l.coords[-1]); print('S',round(s),'w',w,'k',c,n,'von',[round(v) for v in a],'bis',[round(v) for v in b])
