"""Schwarz-gelbes Alexandria-Taxi: kantige Stufenheck-Limousine nach den Fotos 3 und 8. Tueren, Haube und Heckklappe gelb, Kotfluegel und
Dach schwarz, Chromstossstangen, breite rote Rueckleuchten. Bauweise wie autos_park, vorn -x, z=0 Fahrbahn. Kennzeichen erfunden, keine Marke."""
from autos_park import *
from autos_park import smin,feld,fertig,stelle,raeder,radkasten,unterbau,sitze,lenkrad,spiegel,wischer,griff,schild,kennzeichen,innenhaut
from autos_nah import smax,sst
class D_:
    VR,HR,RA,ZC=-1.375,1.050,.330,.288
    D=Pch([.1,.2,.30,.42,.60,.735,.765,.86,.93,1.2],[.085,.045,.022,.008,0,.003,.012,.022,.040,.12])
    ZT=Pch([-2.3,-2.05,-1.5,-.80,-.4,1.2,1.8,2.2],[.795,.812,.868,.915,.93,.945,.935,.915])
    XF=staticmethod(lambda y,z:-.735+.98*(z-.90)+.05*(np.abs(y)/.62)**2.4)
    XB=staticmethod(lambda y,z:1.395-.92*(z-.93)-.035*(np.abs(y)/.62)**2.4)
    WG=staticmethod(lambda x,z:.735-.30*(z-.92)-.10*np.maximum(z-.92,0)**2-.014*((x-.3)/1.1)**2)
    Xh=staticmethod(lambda y,z:2.035-.022*(np.abs(y)/.8)**2.6-.05*np.maximum(z-.80,0)-.16*np.maximum(.42-z,0)-.02*sst((.58-z)/.03))
    Xv=staticmethod(lambda y,z:2.035-.030*(np.abs(y)/.8)**2.4+.06*np.maximum(z-.60,0)-.18*np.maximum(.42-z,0))
    @staticmethod
    def F(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; a=np.abs(y); q=np.clip(x,-2.3,2.2); W=.812-.030*np.abs(np.minimum(x+.3,0)/1.8)**2.6-.030*np.abs(np.maximum(x-.3,0)/1.8)**2.6-D_.D(np.clip(z,.1,1.2)); k=smax(smax(a-W,x-D_.Xh(y,z),.030),-x-D_.Xv(y,z),.024)
        falz=.006*sst((.52-a)/.03)*sst((-x-.95)/.05)+.007*sst((.60-a)/.02)*sst((x-1.45)/.05)
        k=smax(k,z-(D_.ZT(q)-.020*(a/.8)**2+falz),.016); k=smax(k,.18+.15*sst((np.abs(x+.05)-1.72)/.22)-z,.02); g=smax(smax(a-D_.WG(x,z),(D_.XF(y,z)-x)*.714,.030),(x-D_.XB(y,z))*.736,.034); g=smax(g,z-(1.418-.020*((x-.32)/.75)**2-.030*(a/.6)**2.6),.040); g=smax(g,.86-z,.01); return smin(k,g,.010)
def werkstoffe_taxi():
    werkstoffe_park()
    if 'tx_gelb' in bpy.data.materials: return
    lack('tx_gelb','#f0a400',staub=.10,unten=.45,rost=.3,c3=None); lack('tx_schwarz','#08080a',staub=.07,unten=.32,rost=.2,ton='#8f8772'); stoff('tx_chrom','#c4c7ca',.14,1.,staub=.16,unten=.3); linse('tx_rot','#c8121a',.2,'#a00a10'); linse('tx_orange','#f0791a',.3,'#d8600c'); stoff('tx_sitz','#3b2a22',.6,staub=.15,unten=0.); stoff('tx_fell','#7c1d1f',.95,staub=.1,unten=0.,korn=260.,Sheen_Weight=.6)
def nummer():
    from autos_nah import schildbild,schildstoff
    p=f'{HG}/tex/au_schild/taxi1.png'
    if 'tx_schild' not in bpy.data.materials: schildbild(p,'taxi','٤٨٢٧','ط ن'); schildstoff('tx_schild',p)
    return 'tx_schild'
def limousine_eckig(h=.0125):
    if 'tx_blech' in bpy.data.meshes: return
    A=D_; w=Wagen(A.F,(-2.2,-.90,.12),(2.2,.90,1.50),h,Beulen(57,[((-1.9,.76,.6),(.2,.2,.12),.010),((.35,-.8,.55),(.25,.3,.12),.006),((1.75,-.75,.62),(.15,.2,.1),.009),((1.7,.2,.93),(.2,.2,.3),.004)])); g_,s_,n='tx_gelb','tx_schwarz',w.netz; seite=lambda p:np.abs(p[:,1])-.50; vk=lambda p:-p[:,0]-1.6; hk=lambda p:p[:,0]-1.6
    for ax in(A.VR,A.HR): w.weg=np.minimum(w.weg,-w.h(lambda p,ax=ax:np.minimum(A.RA-np.hypot(p[:,0]-ax,p[:,2]-A.ZC),np.abs(p[:,1])-.4)))
    w.weg=np.minimum(w.weg,w.p[:,2]-.215); DLO=sg.Polygon(ecken([(-.640,.955),(-.255,1.345),(.90,1.345),(1.255,.960)],.035)); bx=lambda a,b,c=0:sg.Polygon([(a,0),(b,0),(b-c,2),(a-c,2)]); sch=[]
    for q in(bx(-2,-.39),bx(-.365,.215),bx(.275,.90,.0),bx(.925,3)): # Dreiecksfenster vorn und hinten
        q=DLO.intersection(q).buffer(-.014).buffer(.014); u=feld('xz',ring(q),0,seite,False); w.teil(u,'ap_glas',fuge=.0012,r=.002,tief=.012,ab=-.004,saum=(.012,'tx_chrom')); sch.append(u)
    fs=feld('yz1',[(-.655,.945),(0,.935),(.655,.945),(.565,1.345),(0,1.358),(-.565,1.345)],.045,lambda p:-p[:,0]); w.teil(fs,'ap_glas_vorn',fuge=.001,r=.002,ab=.001,saum=(.016,'ap_gummi')); hs=feld('yz1',[(-.640,.985),(0,.978),(.640,.985),(.545,1.335),(0,1.350),(-.545,1.335)],.045,lambda p:p[:,0]-.3); w.teil(hs,'ap_glas_hinten',fuge=.001,r=.002,ab=.001,saum=(.018,'tx_chrom')); sch+=[fs,hs]
    # Haube und Heckklappe gelb
    w.teil(feld('xy',[(-.845,-.1),(-.800,.655),(-2.00,.665),(-2.03,.0),(-2.03,-.1)],.02,lambda p:p[:,2]-.75),g_,fuge=.0028)
    w.teil(feld('xy',[(1.455,-.1),(1.440,.665),(2.4,.655),(2.4,-.1)],.02,lambda p:p[:,2]-.80),g_,fuge=.0028)
    # Rueckleuchten: gerippt, aussen orange, innen rot; Mittelfeld mit Kennzeichen
    la=feld('yz',[(.385,.600),(.765,.600),(.765,.785),(.385,.785)],.012,hk); w.teil(la,'au_reflektor',ab=lambda p:-.03+.008*np.cos(p[:,2]*90),rand=False,fuge=0,nimm=False,fein=1); rip=lambda p:.004+.0022*np.abs(np.sin(p[:,2]*85))
    w.teil(lambda p:np.minimum(la(p),np.abs(p[:,1])-.655),'tx_orange',ab=rip,fuge=.001,r=.003,fein=1); w.teil(lambda p:np.minimum(la(p),.47-np.abs(p[:,1])),'ap_klar',ab=rip,fuge=.001,r=.003,fein=1); w.teil(la,'tx_rot',ab=rip,fuge=.001,r=.003,fein=1)
    w.teil(feld('yz1',[(-.375,.600),(.375,.600),(.375,.785),(-.375,.785)],.006,hk),'ap_plastik',ab=-.010,fuge=.001)
    # Front: schwarze Blende, Rechteckscheinwerfer, senkrechter Chromgrill
    bl=feld('yz1',[(-.765,.565),(.765,.565),(.765,.765),(-.765,.765)],.015,vk); li=feld('yz',[(.375,.585),(.700,.585),(.700,.750),(.375,.750)],.018,vk); bk=feld('yz',[(.708,.585),(.780,.585),(.780,.750),(.708,.750)],.008,vk); gr=feld('yz1',[(-.235,.545),(.235,.545),(.235,.835),(-.235,.835)],.012,vk)
    w.teil(li,'ap_folie',ab=lambda p:-.035-.012*np.cos((np.abs(p[:,1])-.54)*30)*np.cos((p[:,2]-.665)*24),rand=False,fuge=0,fein=1,nimm=False); w.teil(li,'au_glas_lampe',ab=lambda p:.004+.0012*np.sin(p[:,1]*230),fuge=.001,r=.004,tief=.02,fein=1,saum=(.008,'tx_chrom')); w.teil(bk,'tx_orange',ab=.003,fuge=.001,r=.003); w.teil(gr,'tx_chrom',ab=lambda p:.014-.022*(np.sin(p[:,1]*190)>.0),fuge=.001,r=.004,tief=.03,fein=1); w.teil(bl,'ap_grill',ab=lambda p:-.012-.006*np.sign(np.sin(p[:,2]*260)),fuge=.001,r=.004,tief=.03,fein=1)
    # Tueren gelb
    tu=DLO.buffer(.030).union(sg.Polygon([(-.845,.300),(.79,.300),(.965,.62),(1.215,.80),(1.255,.95),(-.80,.95),(-.885,.88)])).difference(sg.Point(A.HR,A.ZC).buffer(A.RA+.050,40)).buffer(-.012).buffer(.024).buffer(-.012)
    unten=lambda p:.925-p[:,2]
    for a,b in((-2,.225),(.225,3)):
        q=feld('xz',ring(tu.intersection(sg.box(a,0,b,2))),0,seite,False); k=lambda p,q=q:np.minimum(q(p),unten(p)); w.teil(k,g_,fuge=.0026); w.teil(q,s_,fuge=.0026)
    w.teil(lambda p:np.minimum(np.minimum(.007-np.abs(p[:,2]-.748),seite(p)),9.),'tx_chrom',fuge=0,r=.002,tief=.008,ab=.004,nimm=False)
    w.rest(s_,fuge=0,r=.004,tief=.02); innenhaut(w,feld('xz',[(-.85,.34),(-.85,.95),(-.20,1.385),(.95,1.385),(1.36,.95),(1.36,.7),(.75,.34)],.01),sch,.965)
    # Stossstangen: Chromprofil mit Gummileiste und Ecken
    for q,F_ in((1,A.Xh),(-1,A.Xv)):
        weg=[(q*(1.62),-.835),(q*1.90,-.838),(q*2.045,-.800),(q*2.10,-.70),(q*2.115,-.35),(q*2.118,0),(q*2.115,.35),(q*2.10,.70),(q*2.045,.800),(q*1.90,.838),(q*1.62,.835)]; W=[(x,y,.485) for x,y in weg]; n.zug(W,[(-.022,-.065),(.012,-.058),(.024,-.030),(.024,.030),(.012,.055),(-.022,.060)],'tx_chrom',knick=.9); n.zug([(x+q*.024*(abs(y)<.8),y+(.024 if y>.8 else -.024 if y<-.8 else 0),z) for x,y,z in W],[(-.006,-.018),(.012,-.016),(.012,.016),(-.006,.018)],'ap_gummi',knick=.9)
        for y in(-.42,.42): n.polster((q*2.135,y,.485),(.022,.028,.085),'ap_gummi',n=(3,4,6),falten=0,seg=(20,20))
    for s in(-1,1): # Regenrinne
        n.zug([(x,s*(float(A.WG(x,1.36))-.004),z) for x,z in((-.70,.945),(-.50,1.150),(-.315,1.345),(-.20,1.372),(.3,1.385),(.86,1.375),(.985,1.345),(1.12,1.19),(1.33,.965))][1:-1],[(-.006,-.006),(.006,-.006),(.006,.006),(-.006,.006)],'tx_chrom')
        for x in(.105,.80): p,q=w.punkt(x,.835,s); n.polster(p+q*.018,(.062,.009,.010),'tx_chrom',n=(4,2.5,2.6),falten=0,seg=(36,12)); n.polster(p+q*.004,(.055,.004,.020),'ap_plastik',n=(3,2,3),falten=0,seg=(20,10))
        spiegel(n,-.60,.835,.985,s,'ap_steg')
    wischer(n,A.XF,((-.48,.04),(.02,.54)),.950); sitze(n,.02,.72,.50,.68,'tx_sitz','tx_sitz'); lenkrad(n,-.38,-.34,.90); n.polster((-.60,0,.905),(.20,.64,.065),'au_vinyl',n=(3,9,2.5),falten=.002); n.polster((-.55,0,.978),(.13,.60,.012),'tx_fell',n=(3,9,2),falten=.004); n.polster((-.23,0,1.28),(.012,.11,.03),'au_plastik',n=(2.5,3,3)); n.polster((1.17,0,.965),(.13,.58,.012),'tx_fell',n=(3,9,2),falten=.004)
    for i in range(7): n.polster((-.235,.0+.004*math.sin(i),1.24-.02*i),(.007,.007,.008),'ap_gelbpack' if i%2 else 'ap_gruen',falten=0,seg=(10,8)) # Gebetskette am Spiegel
    n.rund([(-1.05,.70,.90),(-1.02,.705,1.15),(-.95,.71,1.62)],.0028,'tx_chrom',8) # Antenne
    schild(n,2.050,.692,nummer()); schild(n,-2.146,.470,nummer(),0,-1)
    b=unterbau(n,A.VR,A.HR,-2.0,1.98,.76); b.box(.98,-.60,.93,1.30,.60,.945,'au_vinyl'); b.box(-.90,-.68,.3,-.88,.68,.9,'au_dunkel'); radkasten(n,(A.VR,A.HR),A.RA,A.ZC,.47,.765); fertig('tx',{'blech':n,'boden':b})
def felge():
    """Stahlfelge silbern mit Loechern und kleiner Chromkappe"""
    if 'tx_felge' in bpy.data.meshes: return
    n=Netz(); r=np.concatenate([[0,.015],np.linspace(.03,.178,34)]); a=np.arange(200)/200*2*PI; R_,A=np.meshgrid(r,a); t=np.abs(((A*12/(2*PI))%1)-.5)*2; loch=sst((.42-t)/.12)*sst((R_-.118)/.008)*sst((.150-R_)/.008); y=.045+.030*np.exp(-((R_-.09)/.035)**2)-.03*loch+.018*sst((R_-.165)/.008); G=np.stack([R_*np.cos(A),y,R_*np.sin(A)],-1); n.gitter(G,'ap_kappe',True,knick=2,um=False); q=np.concatenate(n.NN)
    if q[:,1].mean()<0: n.NN=[-w for w in n.NN]; n.F=[f[:,::-1] for f in n.F]
    n.dreh([(.045,.055),(.044,.078),(.034,.088),(0,.092)],'tx_chrom',(0,0,0),seg=32); n.netz('tx_felge')
def taxi(name,ort,dreh=0.,lenk=0.):
    werkstoffe_taxi(); 'au_rad' in bpy.data.meshes or rad().netz('au_rad'); limousine_eckig(); felge(); e=stelle(name,'tx',('blech','boden')); raeder(e,name,'tx_felge',D_.VR,D_.HR,.665,.292,lenk); e.location=ort; e.rotation_euler=(0,0,dreh); return e
def bauen(): # eins faehrt Richtung Meer, eins weiter hinten
    taxi('tx_1',(3.2,7.6,-.14),.03); taxi('tx_2',(-22.5,6.4,-.14),-.02); taxi('tx_3',(31.,8.7,-.14),.0)
if __name__=='__main__': # taxi.py hinten|vorn|seite Breite Hoehe Proben Kerne
    leer(); licht(staerke=5.2,himmel=2.); taxi('t',(0,0,0)); pbr('b','asphalt_04',3.); m=MB(); m.box(-30,-30,-.1,30,30,0,'b'); stell(m,'b',0); a=sys.argv
    for k in a[1].split(','): kamera(*{'hinten':((5.4,-3.6,1.9),(0,-.1,.62)),'vorn':((-5.0,-3.4,1.5),(0,0,.65)),'seite':((.2,-6.2,1.2),(0,0,.7))}[k],42); bild(f'{HG}/out/tx_{k}.png',*map(int,a[2:6]),.2)
