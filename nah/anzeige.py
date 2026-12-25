"""Legt Uhr, Geld, Hinweise und den Vermerk "Konzept" ueber den Laden-Film: python anzeige.py rein.mp4 raus.mp4
Zeiten passen zu ladenfilm.py. Schrift Cairo/Changa (OFL)."""
import sys,subprocess,json,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import optiker
def sch(n,g): return ImageFont.truetype(optiker.sf(n),g,layout_engine=ImageFont.Layout.RAQM)
def feld(w,hh,r,farbe,U):
    b=Image.new('RGBA',(w*3,hh*3)); ImageDraw.Draw(b).rounded_rectangle((0,0,w*3-1,hh*3-1),r*3,farbe); return b.resize((w,hh),Image.LANCZOS)
def text(d,xy,t,f,farbe,anker,ar=True): d.text(xy,t,font=f,fill=farbe,anchor=anker,**(dict(direction='rtl',language='ar') if ar else {}))
AR='٠١٢٣٤٥٦٧٨٩'; ziff=lambda s:''.join(AR[int(c)] if c.isdigit() else c for c in s)
def blende(t,a,e,w=.25): return max(0,min(1,(t-a)/w,(e-t)/w))
HINW=[(0.15,1.5,None,'المحل مقفول، بيفتح الساعة ٩'),(4.7,6.7,'E','ادخل المحل'),(10.5,12.1,'E','اتكلم مع البياع')]
def ebene(W,H,t):
    k=H/720; E=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(E); g=lambda v:int(round(v*k)); offen=t>=.9
    p=feld(g(212),g(126),g(14),(10,12,16,165),k); E.alpha_composite(p,(W-g(236),g(24))); f=sch('cairo-arabic-700',g(38)); x=W-g(130); d.text((x-g(9),g(54)),ziff('09' if offen else '08'),font=f,fill='white',anchor='rm'); d.text((x+g(9),g(54)),ziff('00' if offen else '59'),font=f,fill='white',anchor='lm'); [d.ellipse((x-g(3),g(y)-g(3),x+g(3),g(y)+g(3)),fill='white') for y in(49,63)]; text(d,(W-g(130),g(88)),'صباحًا',sch('cairo-arabic-700',g(17)),(214,219,226,255),'mm')
    text(d,(W-g(130),g(124)),ziff('1500')+' جنيه',sch('cairo-arabic-700',g(24)),(143,224,150,255),'mm')
    E.alpha_composite(feld(g(226),g(34),g(10),(10,12,16,150),k),(g(20),g(20))); text(d,(g(32),g(36)),'تصوّر للعبة، مش لعب حقيقي',sch('cairo-arabic-700',g(16)),(255,255,255,205),'lm')
    for a,e,ta,tx in HINW:
        al=blende(t,a,e)
        if al<=0: continue
        f=sch('cairo-arabic-700',g(25)); w=int(d.textlength(tx,font=f,direction='rtl',language='ar')); b=w+g(48)+(g(52) if ta else 0); h_=g(58); q=feld(b,h_,g(14),(10,12,16,175),k); qd=ImageDraw.Draw(q); xr=b-g(24)
        if ta: qd.rounded_rectangle((xr-g(38),g(10),xr,g(48)),g(7),(255,255,255,240)); qd.text((xr-g(19),g(29)),ta,font=sch('poppins-latin-700',g(22)),fill=(16,18,22,255),anchor='mm'); xr-=g(52)
        qd.text((xr,g(29)),tx,font=f,fill=(255,255,255,255),anchor='rm',direction='rtl',language='ar'); q.putalpha(q.getchannel('A').point(lambda v:int(v*al))); E.alpha_composite(q,((W-b)//2,H-g(120)))
    return E
def main():
    rein,raus=sys.argv[1:3]; i=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','json',rein]))['streams'][0]; W,H=i['width'],i['height']
    a=subprocess.Popen(['ffmpeg','-v','error','-i',rein,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); b=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',raus],stdin=subprocess.PIPE); f=0
    while True:
        r=a.stdout.read(W*H*3)
        if len(r)<W*H*3: break
        m=Image.frombytes('RGB',(W,H),r).convert('RGBA'); m.alpha_composite(ebene(W,H,f/24)); b.stdin.write(m.convert('RGB').tobytes()); f+=1
    b.stdin.close(); b.wait(); print(f,'Bilder ->',raus)
if __name__=='__main__': main()
