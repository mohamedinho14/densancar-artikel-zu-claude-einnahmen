"""Orte (echte Kartenkoordinaten: x=Ost, z=Sued, Meter), Figuren, Fahrzeuge, Zieltexte. Reihenfolge der Texte: ar, en, de"""
P={
'gheit':(-4246,5242,'غيط العنب','Gheit El-Enab','Gheit El-Enab'),'karmuz':(-4401,5337,'كرموز','Karmuz','Karmuz'),'shoqafa':(-5424,5400,'كوم الشقافة','Kom El-Shoqafa','Kom El-Shoqafa'),'pompey':(-5103,4989,'عمود السواري','Pompey\'s Pillar','Pompeiussäule'),
'sultan':(-4736,4493,'جامع سلطان','Sultan Mosque','Sultan-Moschee'),'ghanam':(-4952,4377,'سوق الغنم','Sheep Market','Schafmarkt'),'gomaa':(-6001,4485,'سوق الجمعة','Friday Market','Freitagsmarkt'),'labban':(-5484,4077,'اللبان','El-Labban','El-Labban'),
'qabbari':(-6785,5810,'القباري','El-Qabbari','El-Qabbari'),'mafrouza':(-7119,5725,'المفروزة','El-Mafrouza','El-Mafrouza'),'wardian':(-7246,6868,'الورديان','El-Wardian','El-Wardian'),'max':(-7726,6641,'المكس','El-Max','El-Max'),
'attarin':(-4779,3872,'العطارين','El-Attarin','El-Attarin'),'misr':(-4146,3843,'محطة مصر','Misr Station','Misr-Bahnhof'),'moharram':(-3144,3907,'محرم بك','Moharram Bek','Moharram Bek'),'court':(-3707,4219,'المحكمة','the courthouse','Gericht'),
'dikka':(-4027,3480,'كوم الدكة','Kom El-Dikka','Kom El-Dikka'),'zanqa':(-5775,3174,'زنقة الستات','Zan\'et El-Settat','Zan\'et El-Settat'),'mansheya':(-5497,3217,'المنشية','El-Mansheya','El-Mansheya'),'zaghloul':(-4817,2916,'ميدان سعد زغلول','Saad Zaghloul Square','Saad-Zaghloul-Platz'),
'raml':(-4654,2892,'محطة الرمل','Raml Station','Raml-Station'),'qaed':(-4389,2686,'جامع القائد إبراهيم','Qaed Ibrahim Mosque','Qaed-Ibrahim-Moschee'),'library':(-3889,2068,'مكتبة الإسكندرية','the Library of Alexandria','Bibliothek von Alexandria'),'shatby':(-3173,3049,'الشاطبي','El-Shatby','El-Shatby'),
'anfushi':(-6422,1913,'الأنفوشي','El-Anfushi','El-Anfushi'),'fish':(-6617,1934,'حلقة السمك','the fish market','Fischmarkt'),'qaitbay':(-6151,1526,'قلعة قايتباي','Qaitbay Citadel','Zitadelle Qaitbay'),'mursi':(-6440,2434,'المرسي أبو العباس','Abu El-Abbas Mosque','Abu-El-Abbas-Moschee'),
'port':(-7042,5222,'الميناء الغربي','the Western Harbour','Westhafen'),'rastin':(-7933,3070,'راس التين','Ras El-Tin','Ras El-Tin'),'marina':(-6350,1764,'مرسى اليخوت','the marina','Yachthafen'),
'prison':(-2607,3355,'سجن الحضرة','El-Hadara Prison','Gefängnis El-Hadara'),'ibrahimiya':(-2409,1690,'الإبراهيمية','Ibrahimiya','Ibrahimiya'),'sidigaber':(-1215,405,'سيدي جابر','Sidi Gaber','Sidi Gaber'),'smouha':(-166,1226,'سموحة','Smouha','Smouha'),
'kafr':(400,244,'كفر عبده','Kafr Abdou','Kafr Abdou'),'stanley':(-105,-790,'كوبري ستانلي','Stanley Bridge','Stanley-Brücke'),'gleem':(695,-1394,'جليم','Gleem','Gleem'),'stefano':(1602,-2005,'سان ستيفانو','San Stefano','San Stefano'),
'bakos':(1768,-694,'باكوس','Bakos','Bakos'),'beshr':(4100,-4071,'سيدي بشر','Sidi Bishr','Sidi Bishr'),'miami':(4218,-4249,'ميامي','Miami (Alexandria)','Miami (Alexandria)'),'asafra':(5389,-4896,'العصافرة','El-Asafra','El-Asafra'),
'mandara':(5964,-5882,'المندرة','El-Mandara','El-Mandara'),'montazah':(6255,-6763,'قصر المنتزه','Qasr El-Montazah','Qasr El-Montazah'),'gate':(5852,-5946,'بوابة المنتزه','Montazah Gate','Montazah-Tor'),'maamoura':(7709,-6743,'المعمورة','El-Maamoura','El-Maamoura'),
'airfield':(442,3221,'مطار النزهة القديم','the old Nozha airfield','alter Flughafen Nozha'),'abis':(842,5399,'أبيس','Abis','Abis'),'khorshid':(5422,2458,'خورشيد','Khorshid','Khorshid')}
W={'karim':('كريم','Karim','Karim','22, aus Gheit El-Enab. Fährt Tuktuk, rechnet schnell, redet wenig. Will nie wieder arm sein.'),
'mama':('أم كريم','Umm Karim','Umm Karim','Seine Mutter. Verkauft Falafel an der Ecke. Merkt alles, sagt es einmal.'),
'hana':('هنا','Hana','Hana','Seine kleine Schwester, studiert Jura. Wird später Staatsanwältin und damit seine größte Gefahr.'),
'bolya':('بُلية','Bolya','Bolya','Bester Freund und Mechaniker. Baut aus Schrott ein Tuktuk, das Taxis abhängt.'),
'shawky':('المعلم شوقي','Boss Shawky','Meister Shawky','Chef der Gassen von Karmuz. Lächelt, wenn er lügt, und er lächelt viel.'),
'zizo':('زيزو','Zizo','Zizo','Shawkys Neffe. Erst Partner, dann Rivale. Will geliebt werden und verkauft dafür jeden.'),
'radwan':('الريس رضوان','Captain Radwan','Kapitän Radwan','Alter Fischer aus Anfushi, kennt jede Schmuggelroute. Karims zweiter Vater.'),
'nour':('نور','Nour','Nour','Wurde bei der Bank gefeuert, weil sie zu gut rechnen konnte. Macht aus Säcken Geld saubere Firmen.'),
'stavros':('ستافروس','Stavros','Stavros','Letzter Grieche der alten Cafés von Raml. Kennt Käufer in ganz Europa.'),
'tarek':('العقيد طارق','Colonel Tarek','Oberst Tarek','Käuflicher Polizist. Sein Preis steigt mit jedem Gespräch.'),
'salma':('النقيب سلمى','Captain Salma','Hauptmann Salma','Unbestechliche Ermittlerin. Jagt Karim ab dem zweiten Kapitel.'),
'pasha':('الباشا فؤاد','Fouad Pasha','Fouad Pascha','Herrscht seit dreißig Jahren von seiner Villa neben dem Montazah-Palast über die Stadt.')}
V={'tuktuk':('التوكتوك','the tuktuk','das Tuktuk'),'moto':('الموتوسيكل','the motorbike','das Motorrad'),'taxi':('التاكسي','the taxi','das Taxi'),'micro':('الميكروباص','the minibus','den Mikrobus'),'truck':('النقل','the truck','den Laster'),'boat':('المركب','the boat','das Boot'),'sedan':('العربية','the sedan','die Limousine'),'sport':('العربية السبور','the sports car','den Sportwagen'),'suv':('الجيب','the SUV','den Geländewagen'),'yacht':('اليخت','the yacht','die Jacht')}
G1={'ride':('وصّل زبون واحد لحد {p}','Take one passenger to: {p}','Bring einen Fahrgast zum Ziel: {p}'),'deliver':('وصّل شنطة واحدة في {p}','Deliver one package: {p}','Liefere ein Paket ab: {p}'),'escape':('اهرب من البوليس (نجمة واحدة)','Lose the police (1 star)','Häng die Polizei ab (1 Stern)')}
G={ # Zielvorlagen {p}=Ort {n}=Zahl {w}=Figur {v}=Fahrzeug
'go':('روح {p}','Go to: {p}','Erreiche: {p}'),'talk':('اتكلم مع {w} في {p}','Talk to {w} ({p})','Sprich mit {w} ({p})'),'ride':('وصّل {n} زباين لحد {p}','Take {n} passengers to: {p}','Bring {n} Fahrgäste zum Ziel: {p}'),
'deliver':('وصّل {n} شنط في {p}','Deliver {n} packages: {p}','Liefere {n} Pakete ab: {p}'),'collect':('لم الحاجة من {n} أماكن في {p}','Collect from {n} spots: {p}','Sammle an {n} Stellen ein: {p}'),'steal':('اسرق {v} من {p}','Steal {v} ({p})','Stiehl {v} ({p})'),
'bring':('رجّع {v} على {p}','Bring {v} to: {p}','Bring {v} zum Ziel: {p}'),'fight':('اتغلب على {n} رجالة في {p}','Take down {n} men: {p}','Schalte {n} Männer aus: {p}'),'chase':('الحق {w} قبل ما يهرب','Catch {w} before they get away','Schnapp {w}, bevor die Flucht gelingt'),
'escape':('اهرب من البوليس ({n} نجوم)','Lose the police ({n} stars)','Häng die Polizei ab ({n} Sterne)'),'race':('اكسب السباق ضد {n} لحد {p}','Beat {n} rivals to: {p}','Gewinne gegen {n} Gegner bis: {p}'),'follow':('راقب {w} لحد {p} من غير ما حد ياخد باله','Tail {w} unseen to: {p}','Verfolge {w} unbemerkt bis: {p}'),
'sneak':('ادخل {p} من غير ما حد يشوفك','Get in unseen: {p}','Schleich dich unbemerkt hinein: {p}'),'photo':('صوّر {n} أدلة في {p}','Photograph {n} pieces of evidence: {p}','Fotografiere {n} Beweise: {p}'),'defend':('احمي {p} لمدة {n} ثانية','Hold for {n} seconds: {p}','Verteidige {n} Sekunden lang: {p}'),
'sail':('اطلع بالمركب لحد {p}','Sail to: {p}','Fahr mit dem Boot zum Ziel: {p}'),'sabotage':('خرّب {n} حاجات في {p}','Sabotage {n} targets: {p}','Zerstöre {n} Ziele: {p}'),'protect':('وصّل {w} بالسلامة لحد {p}','Get {w} safely to: {p}','Bring {w} sicher zum Ziel: {p}'),
'buy':('اشتري {p}','Buy: {p}','Kaufe: {p}'),'choose':('اختار مصيرك','Choose your fate','Triff deine Entscheidung')}
C=[('الحارة','The Alley','Die Gasse','Karim fährt in Gheit El-Enab ein geliehenes Tuktuk. Als die Schulden seines toten Vaters fällig werden, nimmt er ein Paket an, ohne zu fragen, was drin ist.'),
('الخط','The Line','Die Route','Aus einer Fahrt wird eine Route, aus der Route ein Netz. Karim verkauft „El-Zarqa“, die Blaue. Hauptmann Salma sieht zum ersten Mal sein Gesicht.'),
('البحر','The Sea','Das Meer','Kapitän Radwan zeigt ihm, wo die Ware herkommt. Wer den Hafen hat, braucht keinen Meister Shawky mehr.'),
('الكورنيش','The Corniche','Die Corniche','Anzug statt Schlappen. Nour macht das Geld sauber, Stavros öffnet die Türen von Raml. Und Zizo zählt, was ihm nicht gehört.'),
('الحرب','The War','Der Krieg','Zizo verkauft Karim an den Pascha. In einer Nacht verliert Karim fast alles, auch den Menschen, der ihm am nächsten steht.'),
('الملايين','The Millions','Die Millionen','Karim schlägt zurück und nimmt sich Viertel für Viertel. Er wird reich, bekannt und einsam. Hana bekommt ihren ersten großen Fall.'),
('القصر','The Palace','Der Palast','Nur noch der Pascha steht zwischen Karim und Qasr El-Montazah. Der Palast hat einen Preis. Das Geld ist der kleinere Teil davon.')]
