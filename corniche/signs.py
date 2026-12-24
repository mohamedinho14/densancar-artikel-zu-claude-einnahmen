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
# Echte Orte an der Ekbal-Strasse zwischen Strassenbahn El Saraya und Haus 21 (Overture-Kartendaten, Hausnummern aus Branchenbuch):
# (x, z in Kartenmetern, Strassenseite vom Meer aus, Schild ...). Gattungsnamen bleiben, Marken und Eigennamen sind abgewandelt.
EK_ECHT=[(2312,-2668,'R','بتاع الشوكولاتة','ar','#3b2016','#f2c879'),(2319,-2668,'R','MASTERWOOD FURNITURE','en','#2a2a2a','#e6d3b0'),(2293,-2636,'L','THE BAKERY CORNER','en','#f3e6cf','#5b341c'),(2295,-2639,'L','HANSA BANK','en','#ffffff','#b5121b'),(2315,-2647,'R','أتيليه الإبداع','ar','#4b1238','#f5d6e8'),(2310,-2635,'L','سراي ماركت','ar','#0f6b3a','#ffffff'),(2324,-2626,'R','SPORTIMO','en','#101820','#e9ff3d'),(2325,-2627,'R','CAPRICCIO','en','#f6f0ea','#8a1f3d'),
(2333,-2598,'L','الكنيسة الإنجيلية بالسراي','ar','#ece6d8','#2f3f5c'),(2352,-2574,'L','بنك الإسكندراني','ar','#ffffff','#d4581c'),(2357,-2588,'R','محمصة الرافعي','ar','#6b1f14','#ffd98a'),(2369,-2581,'R','AMMAR TOYS','en','#ffd21f','#c3172c'),(2371,-2575,'R','RED LINE CAFE','en','#a3121c','#ffffff'),(2347,-2542,'L','PIXEL SHOES','en','#111111','#ffffff'),(2366,-2553,'L','ليموزين مطار برج العرب','ar','#0c2f5e','#ffffff'),
(2372,-2526,'L','ZOLA CAFE','en','#20352c','#efd9a7'),(2371,-2526,'L','THE PET SHOP','en','#2aa7a0','#ffffff'),(2378,-2529,'L','BALI SHOES','en','#efe7da','#1d1d1d'),(2376,-2520,'L','SPOONZ','en','#f26a21','#ffffff'),(2414,-2516,'R','مدرسة الإقبال القومية','ar','#1d4f8f','#ffffff'),(2400,-2498,'L','صيدليات المنى','ar','#ffffff','#0a7a45'),(2405,-2494,'L',"MACDAOUD'S",'en','#c8101e','#ffc915'),(2407,-2496,'L','DENTAL CLINIC','en','#f4fbff','#1777b8'),
(2441,-2497,'R','البنك الوطني المصري','ar','#0b5a34','#f3a21b'),(2437,-2487,'R','MANDARIN','en','#111111','#ff7a14'),(2441,-2474,'R','WAFA TIJARI BANK','en','#fbb615','#4a1f10'),(2421,-2452,'L','الحسيناوي للملابس','ar','#1b1b1b','#e8d9b0'),(2436,-2439,'L','FAIRVIEW GUEST HOUSE','en','#e9e2d2','#30543c'),(2456,-2435,'R','VODACALL','en','#e2000f','#ffffff'),(2449,-2423,'L','MERMAIDA','en','#d9eef0','#17606b'),
(2213, -2850, 'R', 'عصائر أبو فراس', 'ar', '#1f7a34', '#fff3b0'),(2202, -2811, 'R', 'LA POMME', 'en', '#7fae3a', '#ffffff'),(2202, -2805, 'R', 'ALLURA', 'en', '#f3ece6', '#2b2b2b'),(2212, -2803, 'R', 'SAIL & SEA', 'en', '#0f3f66', '#ffffff'),(2218, -2794, 'R', 'STELLA CAFE', 'en', '#141414', '#e6c67a'),(2212, -2787, 'R', 'CUENCA COFFEE', 'en', '#5a1c14', '#ffe2b8'),(2212, -2789, 'R', 'مخبوزات قصر رابين', 'ar', '#8f5a1c', '#fff2d8'),(2218, -2788, 'R', 'الخواجة ينّاكي', 'ar', '#143a5c', '#f4e4c0'),(2206, -2785, 'R', 'PAPA CARLO', 'en', '#b3261e', '#ffffff'),(2239, -2765, 'R', 'GLOBUS ENERGY', 'en', '#ffffff', '#1c6b3a'),(2262, -2725, 'R', 'MISTER BREAD', 'en', '#f1d9a6', '#7a3a16'),(2264, -2720, 'R', 'مصاعد مجموعة طارق', 'ar', '#e9e9e9', '#123a7a'),(2283, -2676, 'L', 'GUZELLA', 'en', '#efe3e6', '#8c2546'),(2283, -2676, 'L', 'EASY ENGLISH ACADEMY', 'en', '#ffd400', '#1b2f6b'),(2321, -2687, 'R', 'محطة السراي', 'ar', '#143f7a', '#ffffff'),(2245, -2698, 'L', 'SEDRA TRADE', 'en', '#e5e0d4', '#274b36'),(2247,-2743,'R','SEL ET SUCRE','en','#f4e9dc','#7a3b2e')]
# Strassenseite nach Hausnummer, wo sie bekannt ist: gerade = Osten (True), ungerade = Westen (False)
EK_OST={'سراي ماركت':True,'البنك الوطني المصري':True,"MACDAOUD'S":False,'الكنيسة الإنجيلية بالسراي':False,'MERMAIDA':False,'الحسيناوي للملابس':False}
E1=len(S); S+=[e[3:] for e in EK_ECHT]
# Laeden, die nur in Videos der Strasse zu sehen sind (Namen abgewandelt), dazu Tafeln
E2=len(S); S+=[('CANDY','en','#ffffff','#d6246e'),('TAHONA','en','#6e6a65','#ffffff'),('ELSOGHAIRA','en','#ffffff','#d6246e'),('JOLLY & ROLLY','en','#d9d6cf','#2a2a2a'),('BAZOOMBA','en','#141414','#f2b61c'),('IVANCCI','en','#141414','#e9e4da'),('حلواني','ar','#4d3b2b','#d9b36a'),('للإعلان هنا','ar','#6b1a1c','#f1e6d2'),('مركز لوران التعليمي','ar','#1f6fb0','#ffe14a')]
# Laeden mit Hausnummern aus Branchenverzeichnissen (Namen abgewandelt)
S+=[('CARABOU COFFEE','en','#f3efe6','#1f4f7a'),('ROTTI REPUBLIC','en','#f2c12e','#1d1d1d'),('PREMIERE GYM','en','#111111','#e23b2e'),('SOCCETTA','en','#f6d9e2','#a3245a'),('FLAKKY','en','#f7efe0','#b5441e'),('DIVINA BOUTIQUE','en','#1c1c1c','#e8d3a8'),('JILL','en','#f4f4f2','#1a1a1a'),('صيدليات د. أسامة الطيب','ar','#ffffff','#0b7a55'),('صيدلية الخليلي','ar','#ffffff','#1c5fa8'),('بنك المحروسة','ar','#ffffff','#1d3f8a'),('MOTIVA GYM','en','#1a1a1a','#f2a51e'),('I3 STORES','en','#ffffff','#1b1b1b'),('NOCHA CAFE','en','#2a1c16','#f0dcb4'),('BARBARA BEAUTY CENTER','en','#f7dfe8','#b02a6b')]
IDX=lambda n:next(i for i in range(len(S)-1,-1,-1) if S[i][0]==n)
def run():
    r=random.Random(2)
    for i,(a,la,bg,fg) in enumerate(S):
        im=Image.new('RGB',(1296,288),bg); d=ImageDraw.Draw(im); w=1160; ar=la=='ar'
        path='fonts/LalezarLat.ttf' if not ar else 'fonts/Lalezar.ttf' if i%3 else 'fonts/Cairo.ttf'; k={'direction':'rtl','language':'ar'} if ar else {}
        z=205; f=ImageFont.truetype(path,z)
        while d.textlength(a,font=f,**k)>w or (lambda b:b[3]-b[1]>225)(d.textbbox((0,0),a,font=f,**k)): z-=5; f=ImageFont.truetype(path,z)
        bb=d.textbbox((0,0),a,font=f,**k); d.text((648-(bb[0]+bb[2])/2,144-(bb[1]+bb[3])/2),a,font=f,fill=fg,**k)
        d.rectangle((10,10,1285,277),outline=fg,width=5)
        for _ in range(160): x=r.randrange(1296);y=r.randrange(288);l=r.randrange(5,50);c=im.getpixel((x,y));d.line((x,y,x,min(287,y+l)),fill=tuple(int(q*.95) for q in c),width=1)
        im.save(f'tex/sign_{i:02}.png')
def echt():
    """Nur fuer die private Vorschau: echte Ladennamen aus echte_namen.json (nicht im Repo) nach tex_echt/. Vor einer Veroeffentlichung beides loeschen."""
    import json,os,re
    if not os.path.exists('echte_namen.json'): return
    N=json.load(open('echte_namen.json')); os.makedirs('tex_echt',exist_ok=True)
    for i,e in enumerate(S):
        if i<E1 or e[0] not in N: continue
        t,_,bg,fg=N[e[0]]; T=[x for x in re.split(' {2,}',t) if x]; ar=[bool(re.search('[\u0600-\u06ff]',x)) for x in T]; F=lambda a,z:ImageFont.truetype('fonts/Lalezar.ttf' if a else 'fonts/LalezarLat.ttf',z); K=lambda a:{'direction':'rtl','language':'ar'} if a else {}
        im=Image.new('RGB',(1296,288),bg); d=ImageDraw.Draw(im); z=200
        while sum(d.textlength(x,font=F(a,z),**K(a)) for x,a in zip(T,ar))+70*(len(T)-1)>1180: z-=5
        W=[d.textlength(x,font=F(a,z),**K(a)) for x,a in zip(T,ar)]; x0=648-(sum(W)+70*(len(T)-1))/2
        for x,a,w in zip(T,ar,W): bb=d.textbbox((0,0),x,font=F(a,z),**K(a)); d.text((x0-bb[0],144-(bb[1]+bb[3])/2),x,font=F(a,z),fill=fg,**K(a)); x0+=w+70
        im.save(f'tex_echt/sign_{i:02}.png')
def taxi():
    im=Image.new('RGB',(512,140),'#f6e7a0'); d=ImageDraw.Draw(im); f=ImageFont.truetype('fonts/Lalezar.ttf',112); a='تاكسي'; bb=d.textbbox((0,0),a,font=f,direction='rtl',language='ar'); d.text((256-(bb[0]+bb[2])/2,70-(bb[1]+bb[3])/2),a,font=f,fill='#111',direction='rtl',language='ar'); im.save('tex/taxi.png')
if __name__=='__main__': run(); echt(); taxi()
