"""Schriftbilder: Aufkleber am Tuktuk, Strassenschilder (echte Namen aus der Karte), Wandschriften"""
from PIL import Image,ImageDraw,ImageFont
import json,os,random
HG=os.path.dirname(os.path.abspath(__file__)); F=HG+'/../corniche/fonts/'
def txt(d,box,s,font,fill,mx=400,stroke=0,sf=None):
    x0,y0,x1,y1=box; z=mx; k=dict(direction='rtl',language='ar') if any('\u0600'<=c<='\u06ff' for c in s) else {}
    while True:
        f=ImageFont.truetype(F+font,z); b=d.textbbox((0,0),s,font=f,stroke_width=stroke,**k)
        if (b[2]-b[0]<=x1-x0 and b[3]-b[1]<=y1-y0) or z<12: break
        z-=3
    d.text(((x0+x1)/2-(b[0]+b[2])/2,(y0+y1)/2-(b[1]+b[3])/2),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sf,**k)
def run():
    os.makedirs(HG+'/tex',exist_ok=True)
    im=Image.new('RGB',(1680,400),'#101010'); d=ImageDraw.Draw(im); d.rectangle((14,14,1665,385),outline='#e3b21c',width=9); txt(d,(60,28,1620,205),'ما تبصليش بعين رضية','Lalezar.ttf','#ffd23a',stroke=5,sf='#a3160f'); txt(d,(60,212,1620,375),'بص للي اندفع فيا','Lalezar.ttf','#ffffff',stroke=5,sf='#0c4ea2'); im.save(HG+'/tex/heck.png')
    im=Image.new('RGB',(1880,180),'#0b3f8f'); d=ImageDraw.Draw(im); txt(d,(60,12,1820,168),'★ ما شاء الله ★'.replace('★','').strip(),'Lalezar.ttf','#ffe27a',stroke=3,sf='#7a0f0f'); im.save(HG+'/tex/front.png')
NAMEN=['شارع الكروم','شارع سيدى كريم','حارة يوسف','حارة الجزارين','شارع الكوم','شارع الفواكه','شارع النخيل','حارة المخللاتى','شارع الطابيه','شارع القرنفل','شارع عبد الحليم شاهين','شارع المعارف','حارة محفوظ','حارة همام','شارع الغدير','شارع راغب باشا','شارع الرياض','حارة ماضي','شارع الوتيرى']
for _o in('sultan','ekbal'):
    for _e in json.load(open(f'{HG}/karte_{_o}.json'))['e']:
        if _e['n'] and _e['n'][0].startswith(('شارع','حارة','زقاق')) and _e['n'][0] not in NAMEN: NAMEN.append(_e['n'][0])
WAND=['ممنوع إلقاء القمامة','صلِّ على النبي','للإيجار','مبروك يا عروسة']
def gasse():
    for i,n in enumerate(NAMEN): im=Image.new('RGB',(640,240),'#123f86'); d=ImageDraw.Draw(im); d.rectangle((10,10,629,229),outline='#f4f4ee',width=7); txt(d,(40,34,600,206),n,'Cairo.ttf','#f8f8f2',200,3,'#f8f8f2'); im.save(f'{HG}/tex/name_{i:02}.png')
    r=random.Random(3)
    for i,n in enumerate(WAND):
        c=('#9c1f16','#14532d','#1a1a1a','#a01c5a')[i]; im=Image.new('RGBA',(1200,300),c+'00'); d=ImageDraw.Draw(im); txt(d,(30,20,1170,280),n,'Lalezar.ttf',c,260); px=im.load()
        for _ in range(26000): x,y=r.randrange(1200),r.randrange(300); a=px[x,y]; px[x,y]=a[:3]+(a[3]//3,)
        im.save(f'{HG}/tex/wand_{i}.png')
if __name__=='__main__': run(); gasse()
