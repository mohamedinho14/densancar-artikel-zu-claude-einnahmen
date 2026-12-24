"""python packen.py ZIEL : fasst alle Zwischenergebnisse zu den Dateien der Demo zusammen (web/d/*.bin gepackt mit gzip, meta.json)."""
import sys,os,json,gzip,glob,math,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ND
Z=sys.argv[1]; HD=os.path.dirname(os.path.abspath(__file__)); WEB=HD+'/../web/d'; META={'netze':{},'teile':{},'figuren':{}}
class Bin:
    def __init__(s,n): s.n=n; s.b=[]; s.o=0
    def add(s,a):
        a=np.ascontiguousarray(a); r=[s.o,a.size,a.dtype.str[1:]]; d=a.tobytes(); d+=b'\0'*(-len(d)%4); s.b.append(d); s.o+=len(d); return r
    def zu(s): d=b''.join(s.b); open(f'{WEB}/{s.n}.bin','wb').write(gzip.compress(d,9,mtime=0)); print(s.n,len(d)>>10,'kB ->',os.path.getsize(f'{WEB}/{s.n}.bin')>>10,'kB')
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055); u8=lambda a:(np.clip(a,0,1)*255+.5).astype('u1'); n8=lambda a:np.clip(a*127,-127,127).round().astype('i1')
def verschweissen(teile):
    """gleiche Ecken zusammenlegen; teile = Liste von (n,k)-Feldern"""
    roh=np.concatenate([np.ascontiguousarray(t).view('u1').reshape(len(t),-1) for t in teile],1); v=np.ascontiguousarray(roh).view(np.dtype((np.void,roh.shape[1]))).ravel(); _,i,j=np.unique(v,return_index=True,return_inverse=True); o=np.argsort(np.argsort(np.minimum.reduceat(np.arange(len(v))[np.argsort(j,kind='stable')],np.searchsorted(np.sort(j),np.arange(len(i))))),kind='stable'); inv=np.empty(len(i),'i8'); inv[o]=np.arange(len(i)); return [t[i][inv] for t in teile],o[j].astype('u4')
def netz(B,P,N,C,U=None,X=None,sk=None):
    m=P.mean(0) if sk is None else np.zeros(3); m=(P.min(0)+P.max(0))/2; ext=max(np.abs(P-m).max(),1e-3); sc=max(ext/32700,1e-4); t=[np.c_[np.round((P-m)/sc),X if X is not None else np.zeros(len(P))].astype('i2'),np.c_[n8(N),np.zeros(len(N),'i1')] if N.shape[1]==3 else N,C]
    if U is not None: t.append(np.round(np.clip(U,0,1)*65535).astype('u2'))
    t,i=verschweissen(t); return dict(m=[round(float(x),4) for x in m],s=float(sc),p=B.add(t[0]),n=B.add(t[1]),c=B.add(t[2]),i=B.add(i if len(t[0])>65535 else i.astype('u2')),r=round(float(np.linalg.norm(P-m,axis=1).max()),2),**({'u':B.add(t[3])} if U is not None else {}))
# --- Haeuser und Boden in Felder von 32 m
w=np.load(Z+'/welt.npz'); P,N,C,L,O=(w[k].copy() for k in 'PNCLO')
# duenne dunkle Draehte in der Luft bekommen Schicht 248 (werden in der Ferne verbreitert)
_t=P.reshape(-1,3,3); _k=np.stack([np.linalg.norm(_t[:,i]-_t[:,(i+1)%3],axis=1) for i in range(3)],1); _d=(_k.min(1)<.05)&(_t[:,:,2].min(1)>2.6)&(L.reshape(-1,3)[:,0]==250)&(C.reshape(-1,3,3).max((1,2))<.06); L[np.repeat(_d,3)]=248; print('Draehte',_d.sum())
ce=P.reshape(-1,3,3).mean(1); RA_=[p[1] for p in json.load(open(Z+'/wege.json'))['rand']]; ye,ys=max(RA_),min(RA_); fern=(ce[:,1]<ys-30)|(ce[:,1]>ye+25)|(np.abs(ce[:,0]+.692*ce[:,1])>130); key=np.where(fern,-1,(np.floor((ce[:,0]+200)/36)*1000+np.floor((ce[:,1]+400)/36))).astype(int); B=Bin('welt'); META['welt']=[]
col=np.c_[u8(srgb(C)),L]; nn=np.c_[n8(N),(O//2).astype('i1')]
for k in np.unique(key): s=np.repeat(key==k,3); META['welt'].append(netz(B,P[s],nn[s],col[s]))
print('Welt',len(P)//3,'Dreiecke',len(META['welt']),'Felder'); B.zu()
# --- Bauteile, Fahrzeuge
def grob(t,i,g=.024):
    """einfaches Netz fuer die Ferne: Ecken in 2,4-cm-Zellen zusammenfassen (Naht im Bild bleibt erhalten)"""
    P,N,U=t[0],t[1],t[2]; h=P[:,1].max(); z=np.where(P[:,1:2]>h-.24,.015,g); k=np.c_[np.floor(P/z),np.round(U[:,:2]/65535*24),N[:,3]].astype('i4'); _,v,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); q=v[inv.ravel()][np.asarray(i).reshape(-1,3)]; ok=(q[:,0]!=q[:,1])&(q[:,1]!=q[:,2])&(q[:,0]!=q[:,2]); q=q[ok]; _,a=np.unique(np.sort(q,1),axis=0,return_index=True); q=q[np.sort(a)]; print('  fern',len(np.asarray(i))//3,'->',len(q)); return q.reshape(-1).astype(np.asarray(i).dtype)
def ndi_med(r): return np.median(np.stack([np.roll(r,k) for k in range(-3,4)]),0)*1.02
def rad(P,N,R):
    """Raeder erkennen: Reifen- und Felgendreiecke nach Radmittelpunkt gruppieren; alles innerhalb des Reifens dreht mit"""
    c=P.mean(1); s=R==1
    if not s.any(): return np.zeros(len(P),int),[]
    q=c[s]; aus=np.zeros(len(P),int); M=[]
    lab=np.zeros(len(q),int); k=0; frei=np.ones(len(q),bool)
    from scipy.cluster.hierarchy import fcluster,linkage
    st=q[:: max(1,len(q)//1500)]; l=fcluster(linkage(st,'single'),.12,'distance')
    for g in np.unique(l):
        p=st[l==g]
        if len(p)<20: continue
        lo,hi=p.min(0),p.max(0); r=max(hi[0]-lo[0],hi[2]-lo[2])/2; m=(lo+hi)/2
        if not .12<r<.45 or m[2]>r*1.5: continue
        d=np.hypot(c[:,0]-m[0],c[:,2]-m[2]); t=(d<r*1.03)&(c[:,1]>lo[1]-.06)&(c[:,1]<hi[1]+.06)&(np.hypot(P[:,:,0]-m[0],P[:,:,2]-m[2]).max(1)<r*1.06); 
        if len(M)<4: M.append([round(float(x),3) for x in m]+[round(float(r),3)]); aus[t]=len(M)
    return aus,M
inst={}
for f in sorted(glob.glob(Z+'/teile_*.npz')):
    g=os.path.basename(f)[6:-4]; d=np.load(f); B=Bin('t_'+g); P,N,U,L,T,R=(d[k] for k in 'PNULTR'); META['teile'][g]={}
    j=json.load(open(f'{Z}/inst_{g}.json')) if not g.startswith('auto') else {}
    for i,n in enumerate(d['namen']):
        s=T==i; p,q,u,l,r=P[s],N[s],U[s],L[s],R[s]; W,M=rad(p,q,r) if g.startswith('auto') else (np.zeros(len(p),int),[]); e={}
        if str(n).startswith('SHOP_'): l=np.where((p[:,:,1].max(1)<-.4)&(l==255),246,l) # Innenraum: leuchtet nachts
        for nm,z in(('fest',~np.isin(l,(254,249,247))),('glas',np.isin(l,(254,247))),('laub',l==249)):
            if z.any(): c=np.c_[np.full((z.sum()*3,3),255,'u1'),np.repeat(l[z],3).astype('u1')]; e[nm]=netz(B,p[z].reshape(-1,3),q[z].reshape(-1,3),c,u[z].reshape(-1,2),np.repeat(W[z],3))
        e['rad']=M; e['box']=[round(float(x),3) for x in(*p.reshape(-1,3).min(0),*p.reshape(-1,3).max(0))]; META['teile'][g][str(n)]=e
        if M or g.startswith('auto'): print(n,'Raeder',M,e['box'])
    B.zu()
if os.path.exists(Z+'/fern.npz'):
    d=np.load(Z+'/fern.npz'); B=Bin('fern'); META['fern']={}
    for n in sorted({k.split('|')[0] for k in d.files}): p,q,u,l=(d[f'{n}|{x}'] for x in 'PNUL'); META['fern'][n]=netz(B,p.reshape(-1,3),q.reshape(-1,3),np.c_[np.full((len(p)*3,3),255,'u1'),np.repeat(l,3).astype('u1')],u.reshape(-1,2))
    B.zu()
# --- Aufstellung
import subprocess,math
A=json.load(open(Z+'/aufstellung.json')); B=Bin('orte'); META['orte']={}
STEHT=dict(P_mama='kocht',P_verkaeufer='kocht',P_mann2='steht',P_mann3='sitzt',P_mann5='sitzt',P_mann4='handy',P_frau2='steht',P_bolya='huefte'); META['steher']=[]
for n,l in A.items():
    if n.startswith('P_'):
        if n in STEHT: META['steher']+=[[dict(P_mann5='mann1',P_verkaeufer='mann2').get(n,n[2:]),STEHT[n],*[round(float(q),3) for q in (m[3],m[7],m[11],math.atan2(m[4],m[0]))]] for m in np.array(l,'f').reshape(-1,15)]
        continue
    a=np.array(l,'f').reshape(-1,15); a[:,12:15]=srgb(a[:,12:15]); META['orte'][n]=B.add(a)
B.zu()
# --- Lichtsonden: 6 Richtungen, tote Sonden (in Haeusern) aus den Nachbarn fuellen
GI=json.load(open(Z+'/gitter.json')); META['scher']=GI['scher']
def sonden(x_):
    s=(np.load(Z+f'/sonden{x_}_INDIRECT.npy').astype('f')+np.load(Z+f'/sonden{x_}_DIRECT.npy')); lum=s.sum((3,4)); tot=(lum<(.0025 if x_ else .05)); print('Sonden',s.shape,'tot',tot.mean().round(3),'Mittel',s[~tot].mean((0,)).round(3).tolist())
    v=np.where(tot[...,None,None],0,s); g=(~tot).astype('f')
    for _ in range(5):
        k=np.ones((3,3,3)); gn=ND.convolve(g,k,mode='constant'); vn=np.stack([np.stack([ND.convolve(v[...,a,b],k,mode='constant') for b in range(3)],-1) for a in range(6)],-2); neu=(g==0)&(gn>0); v[neu]=(vn/np.maximum(gn,1)[...,None,None])[neu]; g[neu]=1
    # leicht glaetten gegen Rauschen
    v=np.stack([np.stack([ND.gaussian_filter(v[...,a,b],(.45,.45,.3)) for b in range(3)],-1) for a in range(6)],-2); nx,ny,nz=v.shape[:3]; t=np.ones((6*nz,ny,nx,4),'f2'); 
    for a in range(6): t[a*nz:(a+1)*nz,:,:,:3]=v[:,:,:,a].transpose(2,1,0,3)
    B=Bin('licht'+x_); META['licht'+x_]=dict(d=B.add(t),n=[nx,ny,nz],x0=GI['x0'],y0=GI['y0'],schritt=2.); B.zu()
sonden('')
if os.path.exists(Z+'/sonden_n_DIRECT.npy'): sonden('_n'); META['lampen']=[[round(q,3) for q in l] for l in json.load(open(Z+'/lampen.json'))]
# --- Bodenlicht
for x_,mx_ in(('',3.),('_n',2.)):
    if not os.path.exists(Z+f'/boden{x_}_DIRECT.npy'): continue
    b=np.load(Z+f'/boden{x_}_INDIRECT.npy').astype('f')+np.load(Z+f'/boden{x_}_DIRECT.npy'); m=b.sum(2)<(.0004 if x_ else .004); g_=lambda sg:(lambda w_:(np.stack([ND.gaussian_filter(np.where(m,0,b[...,i]),sg)/np.maximum(w_,.02) for i in range(3)],2),w_[...,None]))(ND.gaussian_filter((~m).astype('f'),sg)); f_,w_=g_(4.5 if x_ else 1.3); f2,w2=g_(16.); t_=np.clip(w_*2-.4,0,1); b=f_*t_+f2*(1-t_); print('Boden',b.mean((0,1)),np.percentile(b,99.5)); Image.fromarray(u8(np.sqrt(b/mx_))[::-1]).save(WEB+f'/boden{x_}.jpg',quality=93); META['boden'+x_]=[*GI['boden'],mx_]
# --- Karte: Abstand zu Waenden, Gehwegkante, Wege
H=json.load(open(Z+'/wege.json')); x0,y0,x1,y1=H['frei']; r=.25; W_,H_=int((x1-x0)/r),int((y1-y0)/r); im=Image.new('L',(W_,H_),0); d=ImageDraw.Draw(im); q=lambda p:[((x-x0)/r,(y-y0)/r) for x,y in p]
for p in H['haus']: d.polygon(q(p),fill=1)
for n,l in A.items():
    k=.22 if n.startswith(('BAUM','MAST','EK_LAMPE')) else .55 if n=='EK_BANK' else 1.1 if n=='FALAFEL' else .5 if n=='TEETISCH' else 1. if n in('EK_FEIGEN','EK_MUETZEN') else .15 if n in('EK_TAFEL','EK_HALT') else 0
    if k:
        for i in l: x,y=(i[3]-x0)/r,(i[7]-y0)/r; d.ellipse((x-k/r,y-k/r,x+k/r,y+k/r),fill=1)
for p in H.get('mauern',[]): d.line(q(p),fill=1,width=2)
if 'ufer' in H: # Ufermauer, Bahnsteige, Saftbude; ausserhalb des Baufelds ist Schluss
    d.line(q(H['ufer']),fill=1,width=4)
    def kasten(x,y,a,l,b): c_,s_=math.cos(a),math.sin(a); d.polygon(q([(x+u*c_-v*s_,y+u*s_+v*c_) for u,v in((-l,-b),(l,-b),(l,b),(-l,b))]),fill=1)
    for x,y,a in H['station']: kasten(x,y,a,17,1.35)
    kasten(*H['bude'][:2],H['bude'][2],2.95,2.35)
    r_=Image.new('L',(W_,H_),1); ImageDraw.Draw(r_).polygon(q(H['rand']),fill=0); im=Image.fromarray(np.maximum(np.array(im),np.array(r_))); d=ImageDraw.Draw(im)
    META['meer']={k:[[round(float(v),2) for v in p] for p in H[k]] for k in('ufer','ufer_lang','strand','station')}|{k:[[[round(float(v),2) for v in p] for p in l] for l in H[k]] for k in('gleise','corniche')}|dict(kreuz=[round(v,2) for v in H['kreuz']],bude=[round(v,2) for v in H['bude']]); META['rand']=[[round(v,1) for v in p] for p in H['rand']]; META['s0']=round(H['B0']-461,2)
fest=np.array(im)>0; dist=np.where(fest,-ND.distance_transform_edt(fest),ND.distance_transform_edt(~fest))*r; ge=Image.new('L',(W_,H_),0); d=ImageDraw.Draw(ge); w=np.load(Z+'/welt.npz'); s=w['L'].reshape(-1,3)[:,0]==7
for t_ in w['P'].reshape(-1,3,3)[s]: d.polygon(q(t_[:,:2]),fill=1)
B=Bin('karte'); META['karte']=dict(x0=x0,y0=y0,r=r,w=W_,h=H_,ab=B.add(u8((dist+1)/8.)),geh=B.add(np.array(ge).astype('u1')),ra=B.add(u8(ND.distance_transform_edt(np.array(ge)==0)*r/6.))); B.zu(); META['wege']=[[[round(v,2) for v in p] for p in w_] for w_ in H['wege']+H.get('quer',[])]; META['haus']=[[[round(v,1) for v in p] for p in w_] for w_ in H['haus']]
# --- Figuren
for f in sorted(glob.glob(Z+'/fig_*.npz')):
    n=os.path.basename(f)[4:-4]; d=np.load(f); B=Bin('fig_'+n); P=d['P'].reshape(-1,3).astype('f').copy(); N_=d['N'].reshape(-1,3); M_=d['M'].reshape(-1)
    # Kleidungsstuecke trennen; was unter dem Oberteil liegt (Hosenbund), etwas nach innen
    import scipy.sparse as SP; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    _,iv=np.unique(np.round(P,4),axis=0,return_inverse=True); iv=iv.ravel(); tri=iv.reshape(-1,3); nv=iv.max()+1; _,lab=connected_components(SP.coo_matrix((np.ones(len(tri)*2),(np.r_[tri[:,0],tri[:,1]],np.r_[tri[:,1],tri[:,2]])),(nv,nv))); la=lab[iv]; hoch=1 # y ist oben
    st=[(k,(la==k).sum(),P[la==k][:,hoch]) for k in np.unique(la[M_==0])]; ob=max([x for x in st if x[1]>1500],key=lambda x:x[2].max())
    if len(st)>1 and ob[2].min()<.3:
        st=[x for x in st if x[0]==ob[0] or x[2].min()<ob[2].min()+.03]
        for un in[x for x in st if x[0]!=ob[0] and x[2].max()>ob[2].min()]:
            s=np.where(la==un[0])[0]; o_=np.where(la==ob[0])[0]; vn=np.zeros((nv,3)); np.add.at(vn,iv,N_); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9; T=cKDTree(P[o_]); e,k=T.query(P[s],k=6); w=1/(e+1e-4); w/=w.sum(1,keepdims=True); sp_=(P[o_][k]*w[...,None]).sum(1); sn=(vn[iv[o_]][k]*w[...,None]).sum(1); sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-9
            tief=((P[s]-sp_)*sn).sum(1); m_=(e[:,0]<.07)&(P[s][:,hoch]>sp_[:,hoch]-.012)&(tief>-.016); P[s[m_]]-=(sn*(tief+.016)[:,None])[m_].astype('f'); print('  eingerueckt',m_.sum())
        if ob[2].min()<.3:   # Hose unter dem Oberteil ganz weglassen
            sh=P[la==ob[0]]; c0=np.array([0,sh[sh[:,hoch]<ob[2].min()+.1][:,2].mean()]); wi=lambda p:((np.arctan2(p[:,2]-c0[1],p[:,0]-c0[0])/(2*np.pi)+.5)*24).astype(int)%24; ws=wi(sh); sa=np.array([sh[(ws==b)&(np.hypot(sh[:,0],sh[:,2]-c0[1])<.3)][:,hoch].min(initial=9) for b in range(24)]); hem=sa[wi(P)]; un_=np.isin(la,[x[0] for x in st if x[0]!=ob[0]]); weg=(un_&(P[:,hoch]>hem+.075)).reshape(-1,3).all(1)
            haut_=(M_==2)&(P[:,hoch]>ob[2].min()-.16)&(P[:,hoch]<ob[2].min()+.2)&(np.abs(P[:,0])<.2); weg|=haut_.reshape(-1,3).all(1); z_=un_&(P[:,hoch]>hem-.004)&~np.repeat(weg,3); P[z_,0]*=.93; P[z_,2]=c0[1]+(P[z_,2]-c0[1])*.93; u2=un_&(la!=max([x for x in st if x[0]!=ob[0]],key=lambda x:x[1])[0])&(P[:,hoch]>ob[2].min()-.05); weg|=u2.reshape(-1,3).all(1); beh=np.repeat(~weg,3); P=P[beh]; M_=M_[beh]; la=la[beh]; hq=un_[beh]; d={k:d[k] for k in d.files}; 
            for q_ in 'NUJWM': d[q_]=d[q_][~weg]
            print('  verdeckt',weg.sum())
            # Bund: geschlossenes Band unter dem Saum, damit zwischen Hemd und Hose nichts durchscheint
            Q=np.where(hq)[0]; wq=np.arctan2(P[Q,2]-c0[1],P[Q,0]-c0[0]); rq=np.hypot(P[Q,0]-c0[0],P[Q,2]-c0[1]); m_=48; th=(np.arange(m_)+.5)/m_*2*np.pi-np.pi; he=np.array([sa[int((t_/(2*np.pi)+.5)*24)%24] for t_ in th]); ra=np.full(m_,np.nan); vi=np.zeros(m_,int)
            for i_,t_ in enumerate(th):
                n_=(np.abs((wq-t_+np.pi)%(2*np.pi)-np.pi)<.16)&(P[Q,hoch]>he[i_]-.075)&(P[Q,hoch]<he[i_]-.006)&(rq<.26)
                if n_.any(): z=np.where(n_)[0]; b_=z[rq[z].argmax()]; ra[i_]=rq[b_]; vi[i_]=Q[b_]
            ok_=~np.isnan(ra)
            if ok_.sum()>24:
                ra=np.interp(np.arange(m_),np.where(ok_)[0],ra[ok_],period=m_); nb_=np.where(ok_)[0]; vi=vi[nb_[np.abs((np.arange(m_)[:,None]-nb_[None]+m_//2)%m_-m_//2).argmin(1)]]; ra=np.minimum(ra,ndi_med(ra)); hu=np.minimum.reduce([np.roll(he,k_) for k_ in(-2,-1,0,1,2)])
                wh=np.arctan2(sh[:,2]-c0[1],sh[:,0]-c0[0]); rh=np.hypot(sh[:,0]-c0[0],sh[:,2]-c0[1]); rs=np.array([rh[(np.abs((wh-t_+np.pi)%(2*np.pi)-np.pi)<.2)&(sh[:,hoch]<h_+.09)&(rh<.3)].min(initial=9) for t_,h_ in zip(th,he)]); rs=np.where(rs>1,ra,rs)
                ring=lambda r_,z_: np.c_[c0[0]+np.cos(th)*r_,z_,c0[1]+np.sin(th)*r_]; rm=np.minimum(ra*.97,rs*.95); pu=ring(ra*.985,hu-.055); pm_=ring(rm,he-.006); po=ring(np.minimum(rm,rs*.93),he+.05); nr_=np.c_[np.cos(th),0*th,np.sin(th)]; pp=np.r_[pu,pm_,po]; iq=np.r_[vi,vi,vi]; nn_=np.r_[nr_,nr_,nr_]; a_=np.arange(m_); b_=(a_+1)%m_; tr=np.r_[np.c_[a_,a_+m_,b_+m_],np.c_[a_,b_+m_,b_],np.c_[a_+m_,a_+2*m_,b_+2*m_],np.c_[a_+m_,b_+2*m_,b_+m_]].reshape(-1)
                alt_={q_:d[q_].reshape(len(P),-1) for q_ in 'NUJWM'}; neu_={q_:alt_[q_][iq[tr]] for q_ in 'UJWM'}; neu_['N']=nn_[tr].astype(alt_['N'].dtype)
                for q_ in 'NUJWM': f_=d[q_].shape[1:]; d[q_]=np.concatenate([alt_[q_],neu_[q_]]).reshape(-1,*f_)
                P=np.r_[P,pp[tr].astype('f')]; M_=np.r_[M_,M_[iq[tr]]]; la=np.r_[la,la[iq[tr]]]; print('  Bund',int(ok_.sum()))
    kopf=np.zeros(len(P),'u1')
    if 'HL' in d:
        wu=np.r_[0,np.cumsum(d['HL'])[:-1]].astype(int); lg=np.linalg.norm(d['HP'][np.minimum(wu+d['HL'].astype(int)-1,len(d['HP'])-1)]-d['HP'][wu],axis=1) if len(wu) else np.zeros(1); wu=wu[d['HA']] if 'HA' in d else wu; D=cKDTree(d['HP'][wu]) if len(wu) else cKDTree([[99.,99.,99.]]); mass=1. if P[:,hoch].max()<5 else 10.; k_=np.array([len(x) for x in D.query_ball_point(P,.011*mass)]); kopf=(np.clip(k_/7.,0,1)*255).astype('u1'); kopf[M_!=2]=0; print('  Kopfhaut',(kopf>128).mean().round(3),'Strang',lg.mean())
    t=[P.astype('f'),np.c_[n8(d['N'].reshape(-1,3)),d['M'].reshape(-1).astype('i1')],np.round(np.clip(d['U'].reshape(-1,2),0,1)*65535).astype('u2'),d['J'].reshape(-1,4).astype('u1'),u8(d['W'].reshape(-1,4)),np.c_[kopf,kopf,kopf,kopf]]; t,i=verschweissen(t); e=dict(zip('pnujwc',(B.add(x) for x in t)),i=B.add(i)); e['i2']=B.add(grob(t,i)); e['i3']=B.add(grob(t,i,.052)); K=d['K']; e['k']=B.add(K.reshape(len(K),-1,12).astype('f2' if 0 else 'f')); e['bilder']=len(K); e['knochen']=K.shape[1]
    if 'HL' in d: e.update(hp=B.add(d['HP'].astype('f')),hr=B.add(d['HR'].astype('f')),hl=B.add(d['HL'].astype('u1')),hj=B.add(d['HJ'].astype('u1')),hw=B.add(u8(d['HW'])))
    META['figuren'][n]=e; B.zu()
META['clips']=json.load(open(Z+'/clips.json')); j=json.load(open(Z+'/welt.json')); META['groesse']=j['groesse']; META['schichten']=j['schichten']; META.update(json.load(open(Z+'/sonne.json')))
META['bytes']=sum(os.path.getsize(x) for x in glob.glob(WEB+'/*') if not x.endswith('meta.json')); json.dump(META,open(WEB+'/meta.json','w'),separators=(',',':')); print('meta',os.path.getsize(WEB+'/meta.json')>>10,'kB; zusammen',sum(os.path.getsize(x) for x in glob.glob(WEB+'/*'))>>20,'MB')
