"""Autos als durchgehende, gerundete Karosserieflaeche (Gitter ueber Laenge x Querschnitt). Eigene Formen, keine Marken."""
import math, numpy as np
from mb import MB
import cars
SPEC={
 # Kontrollkurven: x -> Hoehe Mittellinie, Schulterhoehe, Halbbreite, Dachhalbbreite
 'sedan':dict(L=(-2.2,2.2),W=.86,R=.315,ax=(1.36,-1.3),top=[(-2.2,.9),(-2.05,1.0),(-1.55,1.04),(-1.0,1.36),(-.55,1.445),(.1,1.46),(.45,1.42),(1.15,1.0),(1.7,.9),(2.05,.76),(2.2,.66)],sh=[(-2.2,.84),(-1.6,.95),(-.5,.93),(.9,.89),(1.6,.82),(2.2,.62)],rw=.56,ws=(.5,1.17),rs=(-1.52,-.92),win=[(-1.18,-.92),(-.86,-.12),(-.03,.8)],seam=[.98,-.075,-.98],k=2.6),
 'hatch':dict(L=(-1.88,1.95),W=.85,R=.305,ax=(1.25,-1.2),top=[(-1.88,1.0),(-1.75,1.25),(-1.35,1.47),(-.5,1.52),(.15,1.5),(.4,1.44),(1.05,1.03),(1.5,.92),(1.85,.77),(1.95,.68)],sh=[(-1.88,.92),(-1.2,.96),(-.2,.93),(.9,.9),(1.5,.82),(1.95,.62)],rw=.58,ws=(.44,1.07),rs=(-1.8,-1.42),win=[(-1.45,-1.12),(-1.06,-.2),(-.11,.72)],seam=[.88,-.155,-1.0],k=2.6),
 'taxi':dict(L=(-2.06,2.02),W=.81,R=.3,ax=(1.27,-1.15),top=[(-2.06,.88),(-1.98,.93),(-1.28,.96),(-.88,1.38),(-.75,1.42),(.25,1.42),(.42,1.38),(.88,.98),(1.0,.94),(1.92,.86),(2.02,.8)],sh=[(-2.06,.84),(-1.3,.89),(.9,.88),(1.95,.82),(2.02,.78)],rw=.6,ws=(.44,.92),rs=(-1.26,-.9),win=[(-.8,-.05),(.03,.62)],seam=[.78,-.01,-.92],k=7.),
 'micro':dict(L=(-2.45,2.35),W=.86,R=.33,ax=(1.62,-1.35),top=[(-2.45,1.5),(-2.38,1.9),(-2.1,1.98),(0,2.0),(1.05,1.96),(1.3,1.88),(1.95,1.2),(2.2,1.05),(2.35,.9)],sh=[(-2.45,1.1),(0,1.12),(1.6,1.1),(2.1,1.0),(2.35,.8)],rw=.7,ws=(1.33,1.93),rs=(-2.43,-2.36),win=[(-2.2,-1.42),(-1.34,-.3),(-.22,.62),(.74,1.5)],seam=[1.6,.68,-.26],k=4.)}
def smooth(P,x,s):
    P=np.array(P); d=np.linspace(-3,3,25); w=np.exp(-d*d/2); return sum(np.interp(x+q*s,P[:,0],P[:,1])*v for q,v in zip(d,w))/w.sum()
def car(kind):
    S=SPEC[kind]; b=MB(); x0,x1=S['L']; W=S['W']; box=kind=='taxi'; bus=kind=='micro'; sg=.02 if box else .045
    xs=set(np.round(np.arange(x0,x1+.001,.034),4)); ed=[S['ws'][0],S['ws'][1],S['rs'][0],S['rs'][1]]+[q for w in S['win'] for q in w]
    for q in ed+[a+d for a in S['seam'] for d in(-.012,-.005,.005,.012)]: xs={t for t in xs if abs(t-q)>.007}|{q}
    xs=np.array(sorted(xs)); n=len(xs); top=smooth(S['top'],xs,sg); sh=smooth(S['sh'],xs,sg*1.3); c=(x0+x1)/2; t=np.abs(xs-c)/((x1-x0)/2)
    half=W*(1-(.2 if not box else .07)*t**(6 if not bus else 9)); sill=.2+.09*np.clip((t-.72)/.28,0,1)**1.5; NA,NB,NC=26,12,14; J=NA+NB+NC+1
    cab=np.clip((top-sh-.05)/.42,0,1); V=np.zeros((n,J,3))
    for i in range(n):
        h,z0,zs,zt=half[i],sill[i],sh[i],top[i]; zs=min(zs,zt-.035); yr=h-.075-(h-S['rw']-.075)*cab[i]**.8; zr=zs+(zt-zs)*(.86 if cab[i]>.5 else .55+.31*cab[i]*2)
        for j in range(NA+1):
            q=j/NA; z=z0+(zs-z0)*q; mid=.56; d=(z-mid)/(.4 if z>mid else .42); y=h*(1-(.045 if not box else .015)*d*d); y-=.055*max(0,1-q*9)**2+(.05 if not box else .025)*max(0,(q-.88)/.12)**2.2; y+=.007*math.exp(-((z-(zs-.13))/.02)**2) if not bus else 0; V[i,j]=(xs[i],y,z)
        ys=V[i,NA,1]
        for j in range(1,NB+1): q=j/NB; V[i,NA+j]=(xs[i],ys+(yr-ys)*q+.03*math.sin(math.pi*q)*(cab[i]>.2),zs+(zr-zs)*q)
        for j in range(1,NC+1): q=j/NC; a=q*math.pi/2; V[i,NA+NB+j]=(xs[i],yr*(1-q),zr+(zt-zr)*math.sin(a)**(.75))
    for a in S['seam']:
        i=int(np.argmin(abs(xs-a))); 
        for k in range(i-3,i+4):
            if abs(xs[k]-a)<.006: V[k,3:NA+1,1]-=.012
    # Radausschnitte: Punkte auf den Kreis ziehen
    R=S['R']; ra=R*1.17; ins=np.zeros((n,J),bool); on=np.zeros((n,J),bool); D=np.full((n,J),9.); 
    for ax in S['ax']:
        dx=V[:,:NA,0]-ax; dz=V[:,:NA,2]-R; r=np.hypot(dx,dz); I=r<ra
        for i in range(n):
            for j in range(NA):
                if I[i,j]:
                    nb=[(i+a,j+e) for a,e in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)) if 0<=i+a<n and 0<=j+e<NA]
                    if any(not I[p] for p in nb) or j==0 and r[i,j]>ra*.9: f=ra/max(r[i,j],1e-6); V[i,j,0]=ax+dx[i,j]*f; V[i,j,2]=max(.17,R+dz[i,j]*f); on[i,j]=True
                    else: ins[i,j]=True
    xf,xr=x1,x0; inw=lambda x,w:w[0]-1e-6<=x<=w[1]+1e-6
    def mat(i,j):
        x=(xs[i]+xs[i+1])/2; z=(V[i,j,2]+V[i+1,j+1,2])/2
        if j<NA:
            if j<2: return 'black'
            if x>xf-(.34 if not box else .0) and lz[0]+(xf-x)*.12<z<lz[1]+(xf-x)*.16: return 'headlight'
            if x<xr+(.2 if not box else .05) and tz[0]<z<tz[1]: return 'taillight'
            if box and .47<z<.53: return 'chrome'
            return 'paint_y' if box and (abs(x-1.5)<.52 or x<-1.32) and False else 'paint_c'
        if j<NA+NB:
            if any(inw(x,w) for w in S['win']) and NA<j<NA+NB-1: return 'carglass'
            return 'black' if (cab[i]>.6 and S['win'][0][0]<x<S['win'][-1][1]) else 'paint_c'
        k=j-NA-NB
        if inw(x,S['ws']) and k>0 or inw(x,S['rs']) and k>1: return 'carglass'
        return 'paint_c'
    zf=top[-1]; lz=(zf-.17,zf-.045) if not bus else (.72,.9); tz=(.68,.86) if not bus else (.75,1.12); lz=(.58,.74) if box else lz; tz=(.6,.76) if box else tz
    yel=lambda x:box and (x>.95 or x<-1.2)
    for sd in(1,-1):
        G={}
        for i in range(n-1):
            for j in range(J-1):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if any(ins[p] for p in q) or all(on[p] for p in q): continue
                m=mat(i,j); m='paint_y' if m=='paint_c' and yel((xs[i]+xs[i+1])/2) else m; G.setdefault(m,[]).append([a*J+e for a,e in(q if sd<0 else q[::-1])])
        vv=V.reshape(-1,3)*np.array([1,sd,1]); 
        o=len(b.v); b.v+=[tuple(p) for p in vv]
        for m,fs in G.items(): k=b.mat(m); b.f+=[[o+a for a in f] for f in fs]; b.m+=[k]*len(fs); b.sm+=[True]*len(fs)
        # Front- und Heckflaeche
        for e,s_ in((n-1,1),(0,-1)):
            K=22; ring=V[e]; g=[]; zc=np.interp(np.linspace(0,1,J),[0,1],[ring[0,2],ring[-1,2]]); hw=ring[:,1].max()
            for j in range(J):
                for k in range(K+1): q=k/K; y=ring[j,1]*(1-q); z=ring[j,2]*(1-q)+zc[j]*q if j>NA else ring[j,2]; bl=(.085 if not box else .02)*(1-(y/hw)**2)*(1 if bus or box else 1); bl+=(.035 if not box else .0)*math.exp(-((z-.42)/.11)**2)*(1-(y/hw)**4); bl*=min(1,q*4)*(2-min(1,q*4)) if j>NA-3 else 1; g.append((ring[j,0]+s_*bl,sd*y,z))
            o=len(b.v); b.v+=g
            for j in range(J-1):
                for k in range(K):
                    p=[j*(K+1)+k,j*(K+1)+k+1,(j+1)*(K+1)+k+1,(j+1)*(K+1)+k]; y=abs(g[p[0]][1]+g[p[2]][1])/2; z=(g[p[0]][2]+g[p[2]][2])/2; m='paint_y' if box else 'paint_c'
                    if e and lz[0]<z<lz[1] and y>(.42 if not box else .5): m='headlight'
                    elif e and y<(.36 if not box else .5) and (lz[0]-.02 if not bus else .7)<z<lz[1]: m='black'
                    elif e and y<.6 and .27<z<.37: m='black'
                    elif not e and tz[0]<z<tz[1] and y>(.45 if not bus else .74): m='taillight'
                    elif not e and z<.33: m='black'
                    elif not e and bus and 1.2<z<1.82 and y<.66: m='carglass'
                    if .3<z<.33 and False: m='black'
                    b.f.append([o+a for a in (p if (s_*sd<0) else p[::-1])]); b.m.append(b.mat(m)); b.sm.append(True)
    fx=x1+(.12 if not box else .03); rx=x0-(.12 if not box else .03)
    # Kleinteile
    for x,s_ in((fx,1),(rx,-1)):
        zz=.42 if s_>0 or not bus else .55; b.cbox(x+.006*s_,0,zz,.014,.36,.11,'plate'); b.cbox(x+.012*s_,0,zz+.04,.008,.35,.028,'plate_top')
    if box:
        for x in(x1+.05,x0-.05): b.cbox(x,0,.47,.09,W*2+.02,.1,'chrome'); b.cbox(x+math.copysign(.04,x),0,.47,.02,W*2-.1,.04,'black')
        for i in range(8): b.cbox(x1+.026,0,.585+i*.018,.012,.98,.006,'chrome')
        for sd in(-1,1): [ (b.M.identity(),b.lathe([(.068,0),(.06,.014),(.03,.02),(0,.022)],'headlight',20)) if 0 else b.cbox(x1+.03,sd*(.58+i*.145),.66,.02,.125,.125,'chrome') for i in(0,1)]; [b.cbox(x1+.042,sd*(.58+i*.145),.66,.012,.105,.105,'headlight') for i in(0,1)]
    else:
        for i in range(5): b.cbox(x1+.092,0,lz[0]+i*.03,.01,.68,.007,'chrome')
        b.cbox(x1+.09,0,(lz[0]+lz[1])/2,.02,.12,.035,'chrome')
    wi=S['win']; hz=float(np.interp(0,xs,sh))
    for sd in(-1,1):
        for w in wi[-2:] if not bus else wi[-1:]: 
            xh=w[0]+.1; i=int(np.argmin(abs(xs-xh))); b.cbox(xh+.02,sd*(V[i,NA-5,1]+.014),V[i,NA-5,2],.17,.02,.022,'paint_c' if not box else 'chrome')
        xm=S['win'][-1][1]-.03; i=int(np.argmin(abs(xs-xm))); y=V[i,NA,1]; z=V[i,NA,2]
        from mathutils import Matrix
        O=b.M; b.M=O@Matrix.Translation((xm+.02,sd*(y+.1),z+.1))@Matrix.Diagonal((.45,.85,.6,1)); b.lathe([(.0,-.1),(.06,-.09),(.09,-.05),(.1,0),(.09,.05),(.06,.09),(0,.1)],'paint_c' if not box else 'chrome',16); b.M=O; b.cbox(xm+.02,sd*(y+.02),z+.05,.05,.09,.03,'black'); b.cbox(xm-.035,sd*(y+.1),z+.1,.01,.13,.09,'chrome')
        for ax in S['ax']:
            hw=float(np.interp(ax,xs,half)); cars.wheel(b,ax,sd*(hw-.115),R,.2,sd,'alu' if not(box or bus) else 'chrome')
            for q in range(18):  # Radhaus
                a0,a1=[math.pi*(-.12+1.24*k/18) for k in(q,q+1)]; P=lambda a,yy:(ax+ra*math.cos(a),sd*yy,R+ra*math.sin(a)); f=[P(a0,hw-.02),P(a1,hw-.02),P(a1,hw-.36),P(a0,hw-.36)]; b.quad(*(f),'black'); 
    b.box(x0+.35,-W+.16,.2,x1-.5,W-.16,.34,'black'); b.cbox(S['ws'][1]-.12,0,hz-.03,.5,W*2-.3,.1,'interior')
    for x in ((.12,-.72) if not bus else (1.05,.2,-.65,-1.5)):
        for y in(-.37,.37): b.cbox(x,y,.52 if not bus else .78,.5,.5,.18,'interior'); b.cbox(x-.27,y,.84 if not bus else 1.12,.13,.48,.62,'interior',ry=-.22); b.cbox(x-.35,y,1.2 if not bus else 1.5,.08,.25,.15,'interior',ry=-.2)
    # Fahrer
    dx=.02 if not bus else .95; dz=.0 if not bus else .3; b.lathe([(.0,.62),(.17,.64),(.2,.8),(.21,.98),(.15,1.08),(.06,1.12)],'cloth2',14,(dx-.08,.37,dz-.02)); b.lathe([(.05,1.08),(.06,1.13),(.088,1.19),(.095,1.25),(.08,1.32),(.04,1.355),(0,1.36)],'skin',14,(dx-.06,.37,dz-.03)); b.lathe([(.097,1.25),(.098,1.3),(.07,1.35),(0,1.375)],'black',14,(dx-.075,.37,dz-.03))
    b.tube([(dx+.36-.06*math.sin(a),.37+.17*math.cos(a),dz+.9+.15*math.sin(a)) for a in [j/16*math.tau for j in range(17)]],.013,'black',6)
    if box:
        z=1.43; b.box(-.4,-.27,z,-.2,.27,z+.15,'taxisign'); b.quad((-.19,-.25,z+.01),(-.19,.25,z+.01),(-.19,.25,z+.14),(-.19,-.25,z+.14),'taxi_txt')
        for x in(-.62,.18): b.tube([(x,-.6,z-.04),(x,-.6,z+.09),(x,.6,z+.09),(x,.6,z-.04)],.012,'black',6)
        for i in range(7): y=-.55+i*.183; b.tube([(-.72,y,z+.1),(.28,y,z+.1)],.009,'black',5)
    return b
