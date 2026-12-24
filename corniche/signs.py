"""Ladenschilder: arabisch/englisch, alle Namen frei erfunden."""
from PIL import Image, ImageDraw, ImageFont
import random
# (Text, Sprache auf dem Schild, Hintergrund, Schrift). Arabische Laeden nur arabisch, englisch beschriftete nur englisch.
S=[('كشري السلطان','ar','#b3201b','#ffe9a8'),('صيدلية المنارة','ar','#0d6b3c','#ffffff'),('مقهى البحر','ar','#3a2415','#f0d9a0'),('NILE COLA','en','#a80f1c','#ffffff'),('مخبز الفنار','ar','#d9a13a','#3b1d0b'),('أسماك أبو قير','ar','#0d4f86','#ffffff'),('MOBILE STAR','en','#f2f2f2','#c2151d'),('مكتبة الإسكندر','ar','#24394f','#e8d9b0'),('عصير الفردوس','ar','#f07d12','#ffffff'),('بصريات الشاطئ','ar','#ffffff','#114a8b'),('حلويات دمنهور','ar','#7b1546','#ffe2ef'),('DELTA BANK','en','#12355b','#e6c15a'),('CLEO FASHION','en','#151515','#e9c878'),('فول وفلافل حميدو','ar','#1e7a3a','#fff27a'),('سوبر ماركت الرمل','ar','#1859a9','#ffdf2e'),('HOTEL CELESTE','en','#e9e0cb','#5a3a17')]
# Echte Orte aus Overture-Kartendaten: (x, y, abgewandelter Name, Schildsprache, Hintergrund, Schrift, Originalkategorie)
SHOPS=[(75,-66,'TRIANOR','en','#1d3b2f','#e8d49a'),(0,-149,'DELISSE','en','#5a1626','#f3dfb0'),(151,45,'ATHENEOS','en','#f3efe2','#1c4f8f'),(92,40,'CALITHEO','en','#1c5fa8','#ffffff'),(136,-63,'KFJ','en','#c4122f','#ffffff'),(138,-114,"MACDOODLE'S",'en','#b3161b','#ffc72c'),(133,-64,'BASKET ROBINS','en','#f7d3e2','#c2186b'),(287,219,'STARBEANS','en','#0a5a3c','#ffffff'),(94,35,'MERMAIDO','en','#0f3d57','#8fe0e6'),(142,-54,'TAVERNO','en','#6b1f14','#ffe6b8'),(168,50,'BAZOOKO','en','#e0301e','#fff200'),(69,-102,'LE METROPOL','en','#e6dcc4','#3a2a14'),(-271,-119,'WINSTON PALACE','en','#1b2340','#dcc58a'),(-118,-45,'AVISTO','en','#c8102e','#ffffff'),(185,-86,'SANDOS CAFE','en','#2a1a12','#e8c89a'),(34,-152,'LINEAPELLO','en','#1a1a1a','#d9d9d9'),(204,-184,'ADIBOS','en','#f5f5f5','#111111'),(296,203,'KRISPO KREMO','en','#0b6b3a','#ffffff'),(-262,-134,'ROMELLO','en','#3b2a56','#f0e0ff'),(172,-17,'حلواني الصعايدة','ar','#8a1c1c','#ffe08a'),(136,-110,'كشري الزعامة','ar','#d4a514','#7a0f0f'),(120,-72,'محمصة مفيدة','ar','#5b2f12','#ffd98a'),(129,-121,'نظارات مصطفى عليوة','ar','#ffffff','#0b4c8c'),(86,-117,'بنك إسكندراني','ar','#0c2f5a','#f0a030'),(276,72,'سينما راديون','ar','#20123a','#ffcf4a'),(144,-103,'سينما ستراندا','ar','#7a0e1a','#ffffff'),(181,-171,'قمرين للساعات','ar','#101820','#d9b65a'),(7,-180,'منشأة العوارف','ar','#24413a','#efe6cf'),(147,-151,'مطعم الطيبين','ar','#0f6a3a','#ffffff'),(-86,-118,'إمبريالي','ar','#4a2b16','#f2d9a4'),(210,128,'دي لابيلا','ar','#13314f','#f5e9d0'),(213,128,'كوفي شوب عمر الخيامي','ar','#3d2413','#f0d9a0'),(322,91,'بيرم وسيدة','ar','#1f5f5b','#ffffff'),(244,-27,'صيدلية خميسة','ar','#0c7a48','#ffffff'),(224,31,'أكتيفو','ar','#e85a1a','#ffffff')]
S+=[t[2:6] for t in SHOPS]
# Schaufenster fuer die Ekbal-Strasse in Loran: Gattungsnamen, erfundene Namen und ein abgewandelter Konditorname
EKBAL=[('صيدلية الإقبال','ar','#0c6b44','#ffffff'),('SUCRE MIEL PATISSERIE','en','#f4e9dc','#7a3b2e'),('لوران للعقارات','ar','#1b2f4a','#e9d39a'),('CAFE EL SARAYA','en','#2b1a12','#ecd2a0'),('بن الإقبال','ar','#5a2f14','#ffdf9c'),('خضروات وفاكهة لوران','ar','#2f7d32','#fff6b0'),('LORAN OPTICS','en','#ffffff','#10407a'),('مغسلة ومكوجي النظافة','ar','#1b77b5','#ffffff'),('بقالة الهدى','ar','#c4281c','#ffe98a'),('PHONE CORNER','en','#141414','#46c4f0'),('جزارة أولاد لوران','ar','#8f1414','#ffffff'),('مكتبة الإقبال','ar','#e8c23a','#1a1a1a'),('LA PLAGE BOUTIQUE','en','#e9e2d6','#1e1e1e'),('مخبز لوران','ar','#c98a2b','#ffffff')]
E0=len(S); S+=EKBAL
def run():
    r=random.Random(2)
    for i,(a,la,bg,fg) in enumerate(S):
        im=Image.new('RGB',(1296,288),bg); d=ImageDraw.Draw(im); w=1160; ar=la=='ar'
        path='fonts/LalezarLat.ttf' if not ar else 'fonts/Lalezar.ttf' if i%3 else 'fonts/Cairo.ttf'; k={'direction':'rtl','language':'ar'} if ar else {}
        z=205; f=ImageFont.truetype(path,z)
        while d.textlength(a,font=f,**k)>w: z-=5; f=ImageFont.truetype(path,z)
        bb=d.textbbox((0,0),a,font=f,**k); d.text((648-(bb[0]+bb[2])/2,144-(bb[1]+bb[3])/2),a,font=f,fill=fg,**k)
        d.rectangle((10,10,1285,277),outline=fg,width=5)
        for _ in range(160): x=r.randrange(1296);y=r.randrange(288);l=r.randrange(5,50);c=im.getpixel((x,y));d.line((x,y,x,min(287,y+l)),fill=tuple(int(q*.95) for q in c),width=1)
        im.save(f'tex/sign_{i:02}.png')
def taxi():
    im=Image.new('RGB',(512,140),'#f6e7a0'); d=ImageDraw.Draw(im); f=ImageFont.truetype('fonts/Lalezar.ttf',112); a='تاكسي'; bb=d.textbbox((0,0),a,font=f,direction='rtl',language='ar'); d.text((256-(bb[0]+bb[2])/2,70-(bb[1]+bb[3])/2),a,font=f,fill='#111',direction='rtl',language='ar'); im.save('tex/taxi.png')
if __name__=='__main__': run(); taxi()
