"""Fassaden-Bauteile. Jedes Bauteil wird einmal gebaut und vielfach verwendet."""
import math, random
from mb import MB
WC=(1.25,2.35); DC=(1.25,2.95); WM=(2.1,1.5); DM=(2.3,2.35); SH=(3.0,3.55)
def reveal(b,w,h,z,mat='plaster',d=.3):
    x=w/2; b.quad((-x,0,z),(-x,0,z+h),(-x,-d,z+h),(-x,-d,z),mat); b.quad((x,0,z),(x,-d,z),(x,-d,z+h),(x,0,z+h),mat); b.quad((-x,0,z+h),(x,0,z+h),(x,-d,z+h),(-x,-d,z+h),mat); b.quad((-x,0,z),(-x,-d,z),(x,-d,z),(x,0,z),'stone')
def room(b,w,h,z,d=.3,cur=1,lit=0):
    X=w/2; y=-d; D=1.7; b.quad((-X-.8,y-D,z-.3),(X+.8,y-D,z-.3),(X+.8,y-D,z+h+.3),(-X-.8,y-D,z+h+.3),'room_lit' if lit else 'room')
    if cur:
        n=9
        for sd in(-1,1):
            ww=w*(.2 if cur==1 else .47); v=[]
            for i in range(n+1):
                x=sd*(X-.02-ww*i/n); yy=y-.1-.03*math.sin(i*2.4); v+=[(x,yy,z+.02),(x,yy,z+h-.02)]
            b.add(v,[(2*i,2*i+2,2*i+3,2*i+1) if sd<0 else (2*i+1,2*i+3,2*i+2,2*i) for i in range(n)],'curtain',True)
def casement(b,w,h,z,y=-.2,mat='wood_white',bars=(.36,.7),solid=0,opened=0):
    X=w/2; f=.055; b.box(-X,y-.05,z,-X+f,y+.05,z+h,mat); b.box(X-f,y-.05,z,X,y+.05,z+h,mat); b.box(-X+f,y-.05,z+h-f,X-f,y+.05,z+h,mat); b.box(-X+f,y-.05,z,X-f,y+.05,z+f*.7,mat)
    for sd in(-1,1):
        x0=0 if sd>0 else -X+f; x1=X-f if sd>0 else 0; s=.05; O=b.M
        if opened and sd>0:
            from mathutils import Matrix
            b.M=O@Matrix.Translation((X-f,y,0))@Matrix.Rotation(-1.25,4,'Z')@Matrix.Translation((-(X-f),-y,0))
        z0=z+f*.7; z1=z+h-f; yy=y+.012; b.box(x0,yy-.022,z0,x0+s,yy+.022,z1,mat); b.box(x1-s,yy-.022,z0,x1,yy+.022,z1,mat); b.box(x0+s,yy-.022,z1-s,x1-s,yy+.022,z1,mat); b.box(x0+s,yy-.022,z0,x1-s,yy+.022,z0+s*1.7,mat)
        if solid: b.box(x0+s,yy-.012,z0+s,x1-s,yy+.012,z0+solid,mat)
        for q in bars: zz=z0+(z1-z0)*q; b.box(x0+s,yy-.014,zz-.013,x1-s,yy+.014,zz+.013,mat)
        b.quad((x0+s,yy,z0+s),(x1-s,yy,z0+s),(x1-s,yy,z1-s),(x0+s,yy,z1-s),'glass'); b.M=O
def shutter(b,x0,x1,z0,z1,y,mat,ang=0,hinge=None,slats=True):
    from mathutils import Matrix
    O=b.M
    if ang: b.M=O@Matrix.Translation((hinge,y,0))@Matrix.Rotation(ang,4,'Z')@Matrix.Translation((-hinge,-y,0))
    s=.065; t=.02; b.box(x0,y-t,z0,x0+s,y+t,z1,mat); b.box(x1-s,y-t,z0,x1,y+t,z1,mat); zm=z0+(z1-z0)*.42
    for a,c in((z0,z0+.11),(zm-.045,zm+.045),(z1-.08,z1)): b.box(x0+s,y-t,a,x1-s,y+t,c,mat)
    for a,c in((z0+.11,zm-.045),(zm+.045,z1-.08)):
        n=int((c-a)/.052)
        for i in range(n): b.cbox((x0+x1)/2,y,a+(i+.5)*(c-a)/n,x1-x0-2*s,.045,.009,mat,rx=-.65)
    b.M=O
def surround(b,w,h,z,sill=True,hood=0):
    X=w/2; a=.17
    for sd in(-1,1):
        x=sd*(X+a/2); b.box(x-a/2,0,z,x+a/2,.055,z+h+a,'trim'); b.box(x-a/2+(.11 if sd>0 else 0),.055,z,x+a/2-(.11 if sd<0 else 0),.085,z+h+a,'trim')
    b.box(-X,0,z+h,X,.055,z+h+a,'trim'); b.box(-X-.06,.055,z+h+.11,X+.06,.085,z+h+a,'trim')
    if sill: b.prism([(0,z-.15),(.05,z-.15),(.09,z-.09),(.17,z-.08),(.19,z-.01),(0,z)],-X-.24,X+.24,'trim'); [b.prism([(0,z-.38),(.03,z-.38),(.11,z-.2),(.12,z-.15),(0,z-.15)],sd*(X+.02)-.06,sd*(X+.02)+.06,'trim') for sd in(-1,1)]
    H=z+h+a
    if hood:
        b.box(-X-.12,0,H,X+.12,.04,H+.16,'trim')
        for sd in(-1,1): x=sd*(X+.09); b.prism([(0,H-.22),(.04,H-.22),(.1,H-.12),(.09,H-.02),(.19,H+.09),(.19,H+.16),(0,H+.16)],x-.07,x+.07,'trim')
        P=[(0,H+.16),(.1,H+.16),(.13,H+.21),(.22,H+.23),(.27,H+.29),(.27,H+.325),(0,H+.34)]; b.prism(P,-X-.3,X+.3,'trim')
        if hood==2:
            W=X+.3; t=.62; z0=H+.33; b.add([(-W,.02,z0),(W,.02,z0),(0,.02,z0+t)],[(0,1,2)][::-1],'trim'); b.add([(-W,.02,z0),(W,.02,z0),(0,.02,z0+t)],[(0,2,1)],'trim')
            for sd in(-1,1):
                L=math.hypot(W,t); an=math.atan2(t,W); O=b.M
                from mathutils import Matrix
                b.M=O@Matrix.Translation((sd*-W,0,z0))@Matrix.Rotation(-an if sd>0 else math.pi+an,4,'Y'); 
                q=[(0,-.0),(.09,.0),(.13,.05),(.24,.07),(.27,.13),(0,.14)]; q=q if sd>0 else [(y,-zz) for y,zz in q]; b.prism(q,0,L+.02,'trim'); b.M=O
            b.lathe([(0,0),(.13,.0),(.1,.05),(0,.06)],'trim',14,(0,0,0)) if 0 else None
        if hood==3: b.prismy([(-.12,H-.17),(.12,H-.17),(.17,H+.2),(-.17,H+.2)],0,.16,'trim')
def scrollrail(b,w,d,h,z,mat='iron'):
    """Schmiedeeisernes Gelaender"""
    x=w/2; r=.0085
    for zz,rr in((z+.07,.012),(z+h*.8,.01),(z+h,.02)): b.tube([(-x,0,zz),(-x,d,zz)],rr,mat,6); b.tube([(x,0,zz),(x,d,zz)],rr,mat,6); b.tube([(-x,d,zz),(x,d,zz)],rr,mat,6)
    n=round(w/.115)
    for i in range(n+1): xx=-x+w*i/n; b.tube([(xx,d,z),(xx,d,z+h)],r if 0<i<n else .017,mat,5)
    m=round(d/.115)
    for sd in(-1,1):
        for i in range(1,m): b.tube([(sd*x,d*i/m,z),(sd*x,d*i/m,z+h)],r,mat,5)
    k=round(w/.23)
    for i in range(k):
        cx=-x+w*(i+.5)/k; c=h*.9+z; b.tube([(cx+.05*math.cos(a),d,c+.05*math.sin(a)) for a in [j/10*math.tau for j in range(11)]],.006,mat,4)
def balcony(b,w,d,kind,z=0):
    x=w/2; P=[(-.02,z-.3),(d*.86,z-.3),(d*.9,z-.24),(d*.93,z-.2),(d,z-.14),(d+.04,z-.1),(d+.04,z-.02),(0,z)]; 
    b.prism([(0,z-.22),(d-.02,z-.22),(d+.02,z-.15),(d+.05,z-.11),(d+.05,z-.03),(d+.03,z),(0,z)],-x-.05,x+.05,'trim')
    for sd in(-1,1):
        c=sd*(x-.28); pts=[(0,z-1.0),(.05,z-1.0),(.12,z-.93),(.13,z-.82),(.1,z-.72),(.16,z-.62),(.34,z-.5),(.52,z-.42),(d*.75,z-.38),(d*.8,z-.3),(d*.8,z-.22),(0,z-.22)]; b.prism(pts,c-.09,c+.09,'trim'); b.prism([(0,z-.3),(d*.84,z-.3),(d*.84,z-.22),(0,z-.22)],c-.12,c+.12,'trim')
    if kind=='bal':
        pr=[(.045,0),(.045,.05),(.028,.07),(.03,.1),(.062,.2),(.066,.26),(.05,.34),(.027,.45),(.025,.52),(.036,.545),(.028,.565),(.045,.58),(.045,.62)]
        def run(p,q):
            L=math.dist(p,q); n=max(1,round(L/.175))
            for i in range(n): t=(i+.5)/n; b.lathe(pr,'trim',10,(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,z+.1))
        y=d-.08; run((-x+.12,y),(x-.12,y)); run((-x+.02,.05),(-x+.02,y-.12)); run((x-.02,.05),(x-.02,y-.12))
        for a in((-x-.07,y-.1,-x+.13,y+.1),(x-.13,y-.1,x+.07,y+.1)): b.box(a[0],a[1],z,a[2],a[3],z+.94,'trim'); b.box(a[0]-.03,a[1]-.03,z+.86,a[2]+.03,a[3]+.03,z+.97,'trim')
        for q,zz in((.09,z),(.1,z+.72)):
            h=.1 if zz==z else .13; b.box(-x+.13,y-q,zz,x-.13,y+q,zz+h,'trim'); [b.box(sd*(x-.02)-q*.8,0,zz,sd*(x-.02)+q*.8,y-.1,zz+h,'trim') for sd in(-1,1)]
    else: scrollrail(b,w-.06,d-.06,.98,z)
def fan(b,x,y,z,r):
    for i in range(1,6): b.tube([(x+r*i/5*math.cos(a),y,z+r*i/5*math.sin(a)) for a in [j/16*math.tau for j in range(17)]],.004,'alu_dark',4)
def arch(b,w,h,z,cols=2,lat=1,shut=0,ogee=0,mat='plaster_fuge',H=None):
    '''Maurisches Fenster nach Foto vom Cecil: schmale Bogenfelder mit Gitter-Oberlicht. Oeffnung w x h.'''
    X=w/2; cw=w/cols; reveal(b,w,h,z,mat,.28); room(b,w,h,z,d=.28,cur=2 if not shut else 0); n=10; y0=0.
    for c in range(cols):
        cx=-X+cw*(c+.5); r=cw/2-.05; zs=z+h-r-.09
        # Bogen-Fuellung
        pts=[(cx+r*math.cos(a)*(1),zs+r*math.sin(a)*(1+(.22*math.sin(a)**6 if ogee else 0))) for a in [math.pi*i/n for i in range(n+1)]]; O=[(cx+cw/2,z+h),(cx-cw/2,z+h)]
        for i in range(n):
            (x0,z0),(x1,z1)=pts[i],pts[i+1]; t0=cx+cw/2-cw*i/n; t1=cx+cw/2-cw*(i+1)/n; b.add([(x0,-.03,z0),(t0,-.03,z+h),(t1,-.03,z+h),(x1,-.03,z1)],[(0,1,2,3)],'trim'); b.add([(x0,-.03,z0),(x1,-.03,z1),(x1,-.26,z1),(x0,-.26,z0)],[(0,1,2,3)],'trim')
        for sd in(-1,1): xe=cx+sd*r; xo=cx+sd*cw/2; b.box(min(xe,xo),-.26,z,max(xe,xo),-.03,zs,'trim')
        b.tube([(p[0]*1+(p[0]-cx)*.12,.0,p[1]+(p[1]-zs)*.1) for p in pts],.03,'trim',6)
        # Gitter im Oberlicht
        if lat:
            for k in range(-4,5):
                for sg in(-1,1):
                    q=[]; 
                    for t in range(13):
                        u=-r+2*r*t/12; xx=cx+u; zz=zs+.02+(u*sg+k*.13)+r*.5
                        if zz>zs and (xx-cx)**2+(zz-zs)**2<(r*.98)**2: q.append((xx,-.12,zz))
                    if len(q)>1: b.tube([q[0],q[-1]],.012,'trim',4)
        b.box(cx-r,-.17,zs-.03,cx+r,-.09,zs+.04,'trim')
        if shut:
            shutter(b,cx-r,cx,z+.03,zs-.04,-.12,'wood_white'); shutter(b,cx,cx+r,z+.03,zs-.04,-.12,'wood_white')
        else:
            O2=b.M
            from mathutils import Matrix
            b.M=O2@Matrix.Translation((cx,0,0)); casement(b,2*r,zs-z-.04,z,y=-.17,bars=(.4,.75)); b.M=O2
def polybal(b,w=2.7,d=1.15,z=0):
    '''Vieleckiger Balkon: Mitte Balustrade, Ecken schraeg, Gitterfelder'''
    x=w/2; c=.55; P=[(-x,0),(-x+.0,d-c),(-x+c,d),(x-c,d),(x,d-c),(x,0)]
    top=[(p[0],p[1],z) for p in P]; bot=[(p[0]*.97,p[1]*.96,z-.26) for p in P]; k=len(P); b.add(top+bot,[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,i+1,k+i+1,k+i) for i in range(k-1)],'trim')
    for sd in(-1,1): X=sd*(x-.42); b.prism([(0,z-1.35),(.07,z-1.35),(.14,z-1.2),(.13,z-1.0),(.26,z-.8),(.3,z-.66),(.48,z-.55),(.62,z-.42),(.9,z-.34),(.95,z-.26),(0,z-.26)],X-.13,X+.13,'trim'); b.prism([(0,z-1.45),(.1,z-1.45),(.1,z-1.35),(0,z-1.35)],X-.16,X+.16,'trim')
    pr=[(.045,0),(.045,.05),(.028,.07),(.03,.1),(.06,.2),(.064,.26),(.05,.34),(.027,.45),(.025,.52),(.036,.545),(.045,.58),(.045,.6)]
    from mathutils import Matrix
    for i in range(k-1):
        (xa,ya),(xb,yb)=P[i],P[i+1]; L=math.dist(P[i],P[i+1]); a=math.atan2(yb-ya,xb-xa); O=b.M; b.M=O@Matrix.Translation(((xa+xb)/2,(ya+yb)/2,0))@Matrix.Rotation(a,4,'Z'); b.box(-L/2-.05,-.09,z,L/2+.05,.07,z+.13,'trim'); b.box(-L/2-.06,-.11,z+.8,L/2+.06,.09,z+.93,'trim'); b.box(-L/2-.07,-.1,z,-L/2+.09,.08,z+.96,'trim')
        if i in(1,3):
            for t in range(-3,5): 
                for sg in(-1,1): p0=(-L/2+.08,z+.47+t*.17-sg*.3); p1=(L/2-.08,z+.47+t*.17+sg*.3); q=[(p0[0]+(p1[0]-p0[0])*u/10,-.01,p0[1]+(p1[1]-p0[1])*u/10) for u in range(11)]; q=[e for e in q if z+.12<e[2]<z+.81]; b.tube([q[0],q[-1]],.016,'trim',4) if len(q)>1 else None
        else: n=max(1,round((L-.15)/.18)); [b.lathe(pr,'trim',9,(-L/2+.08+(L-.16)*(j+.5)/n,-.01,z+.13+.0)) for j in range(n)]
        b.M=O
def bogen(b,w=2.5,h=3.2):
    '''Erdgeschossbogen'''
    arch(b,w*.62,h*.8,.3,2,0); X=w*.31+.02
    for rr in(.0,.12): b.tube([((X+.1+rr)*math.cos(a),.03,.3+h*.8-.75+(X+.1+rr)*math.sin(a)*1.08) for a in [math.pi*i/20 for i in range(21)]],.05,'trim',7); [b.box(sd*(X+.1+rr)-.05,-.02,.1,sd*(X+.1+rr)+.05,.08,.3+h*.8-.75,'trim') for sd in(-1,1)]
EINR=None # andere Ladeneinrichtung (gasse/leben.py)
def build(rng=random.Random(4)):
    M={}
    def mk(n,f,bv=.008): b=MB(); f(b); M[n]=(b,bv)
    # --- klassisch
    for col in('green','brown','blue'):
        mt='shut_'+col
        def op(b): reveal(b,*WC,0); casement(b,*WC,0); room(b,*WC,0,cur=1); [shutter(b,*((sd*WC[0]/2,sd*WC[0]/2+sd*.62) if sd>0 else (-WC[0]/2-.62,-WC[0]/2)),.02,WC[1]-.02,.115,mt,ang=sd*.09,hinge=sd*WC[0]/2) for sd in(-1,1)]
        def cl(b): reveal(b,*WC,0); shutter(b,-.61,-.005,.02,2.33,-.1,mt); shutter(b,.005,.61,.02,2.33,-.1,mt); b.quad((-.62,-.29,0),(.62,-.29,0),(.62,-.29,2.35),(-.62,-.29,2.35),'room')
        def ha(b): reveal(b,*WC,0); casement(b,*WC,0,opened=1); room(b,*WC,0,cur=2); shutter(b,-.61,-.005,.02,2.33,-.06,mt,ang=-.5,hinge=-.61); shutter(b,.625,1.245,.02,2.33,.115,mt,ang=.12,hinge=.625)
        def do(b): reveal(b,*DC,0); casement(b,*DC,0,solid=.75,bars=(.5,.75)); room(b,*DC,0,cur=1); [shutter(b,*((.625,1.245) if sd>0 else (-1.245,-.625)),.02,DC[1]-.02,.115,mt,ang=sd*.12,hinge=sd*.625) for sd in(-1,1)]
        def dc(b): reveal(b,*DC,0); shutter(b,-.61,-.005,.02,2.93,-.1,mt); shutter(b,.005,.61,.02,2.93,-.1,mt); b.quad((-.62,-.29,0),(.62,-.29,0),(.62,-.29,2.95),(-.62,-.29,2.95),'room')
        mk('WC_open_'+col,op,0); mk('WC_closed_'+col,cl,0); mk('WC_half_'+col,ha,0); mk('DC_open_'+col,do,0); mk('DC_closed_'+col,dc,0)
    for i in range(4): mk(f'SUR_W{i}',lambda b,i=i: surround(b,*WC,0,True,i)); mk(f'SUR_D{i}',lambda b,i=i: surround(b,*DC,0,False,i))
    mk('BAL_stone',lambda b: balcony(b,2.5,1.0,'bal')); mk('BAL_iron',lambda b: balcony(b,2.5,1.0,'iron')); mk('BAL_iron_long',lambda b: balcony(b,5.6,1.05,'iron'))
    mk('CEC_WIN',lambda b: arch(b,1.55,2.75,0,2,1,0),0); mk('CEC_SHUT',lambda b: arch(b,1.55,2.75,0,2,1,1),0); mk('CEC_OGEE',lambda b: arch(b,2.4,2.9,0,3,0,0,1),0); mk('CEC_BAL',polybal,0); mk('CEC_BOGEN',bogen,0)
    # --- modern
    def wm(b,cur=1,sh=0):
        w,h=WM; reveal(b,w,h,0,d=.2); X=w/2; f=.045; y=-.13; a='alu'
        for bx in((-X,0,-X+f,h),(X-f,0,X,h),(-X+f,h-f,X-f,h),(-X+f,0,X-f,f)): b.box(bx[0],y-.05,bx[1],bx[2],y+.05,bx[3],a)
        for sd,yy in((-1,y-.018),(1,y+.018)):
            x0,x1=(-X+f,.03) if sd<0 else(-.03,X-f); b.box(x0,yy-.014,f,x0+.05,yy+.014,h-f,a); b.box(x1-.05,yy-.014,f,x1,yy+.014,h-f,a); b.box(x0+.05,yy-.014,f,x1-.05,yy+.014,f+.06,a); b.box(x0+.05,yy-.014,h-f-.05,x1-.05,yy+.014,h-f,a); b.quad((x0+.05,yy,f+.05),(x1-.05,yy,f+.05),(x1-.05,yy,h-f-.04),(x0+.05,yy,h-f-.04),'glass')
        room(b,w,h,0,d=.2,cur=cur); b.box(-X-.08,0,-.07,X+.08,.09,0,'concrete')
        if sh:
            for i in range(int(h*sh/.055)): b.box(-X,-.04,h-(i+1)*.055+.004,X,-.022,h-i*.055,'pvc')
            b.box(-X,-.1,h-.02,X,.02,h+.18,'pvc')
    mk('WM_a',lambda b: wm(b,1)); mk('WM_b',lambda b: wm(b,2)); mk('WM_c',lambda b: wm(b,1,.45)); mk('WM_d',lambda b: wm(b,1,1.))
    def dm(b,open_=0):
        w,h=DM; reveal(b,w,h,0,d=.2); X=w/2; y=-.12; a='alu'; f=.05
        for bx in((-X,0,-X+f,h),(X-f,0,X,h),(-X+f,h-f,X-f,h)): b.box(bx[0],y-.05,bx[1],bx[2],y+.05,bx[3],a)
        for i in range(2 if not open_ else 1): x0=-X+f+i*(w-2*f)/2; x1=x0+(w-2*f)/2+.02; b.box(x0,y-.015,.02,x0+.06,y+.015,h-f,a); b.box(x1-.06,y-.015,.02,x1,y+.015,h-f,a); b.box(x0+.06,y-.015,.02,x1-.06,y+.015,.12,a); b.box(x0+.06,y-.015,h-f-.06,x1-.06,y+.015,h-f,a); b.quad((x0+.06,y,.1),(x1-.06,y,.1),(x1-.06,y,h-f-.05),(x0+.06,y,h-f-.05),'glass')
        room(b,w,h,0,d=.2,cur=1)
    mk('DM_a',dm); mk('DM_b',lambda b: dm(b,1))
    def bm(b,kind):
        w,d=3.3,1.35; X=w/2; b.box(-X,0,-.16,X,d,0,'concrete'); b.box(-X,d-.03,-.3,X,d+.05,.05,'plaster')
        if kind=='wall': b.box(-X,d-.07,.05,X,d+.05,.98,'plaster'); b.box(-X,0,0,-X+.1,d-.07,.98,'plaster'); b.box(X-.1,0,0,X,d-.07,.98,'plaster'); b.box(-X-.03,d-.11,.98,X+.03,d+.09,1.04,'trim')
        if kind=='rail':
            for sx in(-X+.03,X-.03): b.tube([(sx,0,1.0),(sx,d-.03,1.0)],.022,'iron',6)
            for zz in(.18,.45,.72,1.0): b.tube([(-X+.03,d-.03,zz),(X-.03,d-.03,zz)],.014 if zz<1 else .025,'iron',6); [b.tube([(sx,0,zz),(sx,d-.03,zz)],.014,'iron',5) for sx in(-X+.03,X-.03)]
            for i in range(6): xx=-X+.03+(w-.06)*i/5; b.tube([(xx,d-.03,0),(xx,d-.03,1.0)],.017,'iron',6)
        if kind=='box':
            b.box(-X,d-.07,.05,X,d+.05,.92,'plaster'); [b.box(sx-.05,0,0,sx+.05,d-.07,.92,'plaster') for sx in(-X+.05,X-.05)]; h=2.92; n=4
            for i in range(n+1): xx=-X+.03+(w-.06)*i/n; b.box(xx-.03,d-.05,.92,xx+.03,d+.01,h,'alu')
            for zz in(.92,h-.06,h-.62): b.box(-X,d-.05,zz,X,d+.01,zz+.05,'alu'); [b.box(sx-.03,0,zz,sx+.03,d-.05,zz+.05,'alu') for sx in(-X+.03,X-.03)]
            b.quad((-X,d-.02,.95),(X,d-.02,.95),(X,d-.02,h),(-X,d-.02,h),'glass_dirty'); [b.quad(*((sx,0,.95),(sx,d,.95),(sx,d,h),(sx,0,h))[::k],'glass_dirty') for sx,k in((X-.03,-1),(-X+.03,1))]
            for i in(0,2): x0=-X+.06+(w-.06)*i/n; b.add([p for j in range(9) for p in((x0+j*.085,d-.12-.03*(j%2),.95),(x0+j*.085,d-.12-.03*(j%2),h))],[(2*j,2*j+2,2*j+3,2*j+1) for j in range(8)],'curtain',True)
    for k in('wall','rail','box'): mk('BM_'+k,lambda b,k=k: bm(b,k))
    def wash(b):
        r=random.Random(7); w,d=3.0,1.45
        for q in range(3): b.tube([(-w/2,d+q*.12,.95),(0,d+q*.12,.92),(w/2,d+q*.12,.95)],.004,'pvc',4)
        for sx in(-w/2,w/2): b.tube([(sx,d-.15,.95),(sx,d+.3,.95)],.012,'iron',5)
        x=-w/2+.1
        while x<w/2-.4:
            ww=r.uniform(.3,.75); hh=r.uniform(.5,.95); y=d+.12*r.randrange(3); n=6; v=[]
            for i in range(n+1):
                xx=x+ww*i/n; v+=[(xx,y+.01,.93),(xx,y+.035*math.sin(i*1.7+x*3),.93-hh*.5),(xx,y+.06*math.sin(i*1.3+x*5),.93-hh+.02*math.sin(i*2))]
            b.add(v,[f for i in range(n) for f in((3*i+1,3*i+4,3*i+3,3*i),(3*i+2,3*i+5,3*i+4,3*i+1))],'cloth%d'%r.randrange(4),True); x+=ww+r.uniform(.05,.3)
    mk('WASH',wash,0)
    def ac(b):
        b.box(-.4,.14,.0,.4,.44,.56,'pvc'); fan(b,-.12,.45,.28,.21); b.lathe([(.22,0),(.22,.012),(.0,.012)],'alu_dark',18,(0,0,0)) if 0 else None
        v=[(-.12+.215*math.cos(a),.443,.28+.215*math.sin(a)) for a in [j/20*math.tau for j in range(20)]]; b.add(v[::-1],[tuple(range(20))],'alu_dark')
        for sx in(-.3,.3): b.box(sx-.02,0,-.05,sx+.02,.42,-.01,'iron'); b.box(sx-.02,0,-.35,sx+.02,.03,-.01,'iron')
        b.tube([(.38,.3,.1),(.46,.28,.08),(.47,.06,.05),(.46,.02,-.3),(.45,.02,-1.4)],.016,'pvc',6)
    mk('AC',ac,.012)
    def dish(b):
        from mathutils import Matrix
        b.tube([(0,0,0),(0,0,.9)],.025,'alu',7); O=b.M; b.M=O@Matrix.Translation((0,0,.95))@Matrix.Rotation(1.0,4,'X'); pr=[(.02,0)]+[(r,.35*r*r) for r in(.1,.2,.3,.4,.5,.55)]; b.lathe(pr+[(r-.004,z+.008) for r,z in pr[::-1]],'pvc',22); b.tube([(0,-.5,.1),(0,-.1,.55)],.012,'alu',5); b.cbox(0,-.06,.58,.07,.07,.14,'pvc'); b.M=O
    mk('DISH',dish,0)
    def tank(b): b.lathe([(.55,.35),(.62,.4),(.62,1.6),(.55,1.72),(.2,1.85),(.18,1.92),(0,1.92)],'tank',22); [b.box(sx-.04,sy-.04,0,sx+.04,sy+.04,.36,'concrete') for sx in(-.4,.4) for sy in(-.4,.4)]
    mk('TANK',tank,0)
    # --- Laeden
    def shop(b,kind):
        w,h=SH; X=w/2; d=.35; reveal(b,w,h,0,'stone',d); y=-d+.05
        if kind=='roll':
            pts=[]; n=int(h/.075)
            for i in range(n): z=i*h/n; pts+=[(y,z),(y+.018,z+.02),(y+.018,z+.05)]
            v=[(x,a,z) for x in(-X,X) for a,z in pts+[(y,h)]]; k=len(pts)+1; b.add(v,[(k+i,k+i+1,i+1,i) for i in range(k-1)],'roller'); b.box(-X,y-.02,0,X,y+.05,.09,'iron'); return
        f='alu_dark' if kind!='cafe' else 'wood_dark'; dz=2.65; cols=[-X,-.55,.55,X]
        for x in cols: b.box(max(-X,x-.04),y-.04,0,min(X,x+.04),y+.04,h,f)
        for z in(dz,h-.07): b.box(-X,y-.04,z,X,y+.04,z+.07,f)
        for a,c in((-X,-.55),(.55,X)): b.box(a,y-.05,0,c,y+.06,.42,'stone'); b.quad((a,y,.42),(c,y,.42),(c,y,dz),(a,y,dz),'glass')
        b.quad((-X,y,dz),(X,y,dz),(X,y,h),(-X,y,h),'glass'); b.box(-.5,y-.02,.0,-.42,y+.02,dz,f); b.box(.42,y-.02,0,.5,y+.02,dz,f); b.box(-.42,y-.02,0,.42,y+.02,.12,f); b.box(-.42,y-.02,dz-.1,.42,y+.02,dz,f); b.quad((-.42,y,.12),(.42,y,.12),(.42,y,dz),(-.42,y,dz),'glass'); b.tube([(.34,y+.05,.9),(.34,y+.05,1.4)],.015,'alu',6)
        D=y-3.2; b.quad((-X-.3,D,0),(X+.3,D,0),(X+.3,D,h),(-X-.3,D,h),'shop_back'); b.quad((-X-.3,y,0.01),(X+.3,y,.01),(X+.3,D,.01),(-X-.3,D,.01),'shop_floor'); b.quad((-X-.3,D,h-.05),(X+.3,D,h-.05),(X+.3,y,h-.05),(-X-.3,y,h-.05),'shop_ceil'); [b.quad((sx,D,0),(sx,y,0),(sx,y,h),(sx,D,h),'shop_back') if sx<0 else b.quad((sx,y,0),(sx,D,0),(sx,D,h),(sx,y,h),'shop_back') for sx in(-X-.3,X+.3)]
        for i in range(3): b.box(-X+.4+i*.9,y-2.2,h-.12,-X+1.0+i*.9,y-.9,h-.08,'lamp')
        if EINR: EINR(b,kind,X,y); return
        r=random.Random(3 if kind=='glass' else 5)
        for sd in(-1,1):
            for sh in range(4):
                zz=.45+sh*.55; b.box(sd*1.0-.42,y-.55,zz,sd*1.0+.42,y-.15,zz+.03,'wood_brown'); q=-.36
                while q<.3: ww=r.uniform(.07,.2); hh=r.uniform(.12,.36); b.box(sd*1.0+q,y-.45,zz+.03,sd*1.0+q+ww,y-.25,zz+.03+hh,'cloth%d'%r.randrange(4)); q+=ww+.03
    for k in('glass','roll','cafe'): mk('SHOP_'+k,lambda b,k=k: shop(b,k),.006)
    import signs
    for i in range(len(signs.S)): mk(f'SIGN_{i:02}',lambda b,i=i:(b.box(-1.62,.02,0,1.62,.16,.72,'sign_side','f'),b.add([(1.62,.16,0),(-1.62,.16,0),(-1.62,.16,.72),(1.62,.16,.72)],[(0,1,2,3)],f'sign_{i:02}')),0)
    def awn(b,mt):
        n=8; v=[]
        for i in range(n+1): a=i/n*1.25; v+=[(-1.7,.05+1.35*math.sin(a)/math.sin(1.25),-1.05*(1-math.cos(a))/(1-math.cos(1.25))),(1.7,.05+1.35*math.sin(a)/math.sin(1.25),-1.05*(1-math.cos(a))/(1-math.cos(1.25)))]
        b.add(v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],mt,True); b.quad((1.7,1.4,-1.05),(-1.7,1.4,-1.05),(-1.7,1.4,-1.28),(1.7,1.4,-1.28),mt); [b.tube([(sx,.05,-1.0),(sx,1.38,-1.05)],.014,'iron',5) for sx in(-1.66,1.66)]
    for i in range(2): mk(f'AWN_{i}',lambda b,i=i: awn(b,f'awning{i}'),0)
    # --- Gesims-Konsole, Quader, Balustrade
    mk('DENT',lambda b: b.prism([(0,0),(.08,0),(.16,.1),(.17,.2),(.34,.27),(.5,.3),(.5,.4),(0,.4)],-.11,.11,'trim'))
    mk('QUOIN_a',lambda b: b.box(-.42,-.05,.015,.42,.06,.485,'trim','k'),.018); mk('QUOIN_b',lambda b: b.box(-.27,-.05,.015,.27,.06,.485,'trim','k'),.018)
    def balu(b):
        pr=[(.06,0),(.06,.05),(.036,.08),(.04,.12),(.085,.25),(.088,.32),(.06,.45),(.035,.58),(.05,.62),(.06,.64),(.06,.7)]; [b.lathe(pr,'trim',10,((i-2)*.24,-.18,.12)) for i in range(5)]
    mk('PARAPET',balu,0)
    return M
