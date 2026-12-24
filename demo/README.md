# Browser-Demo: Ekbal-Straße (Loran, Alexandria)

Kleine spielbare Fassung für Mac, PC und Handy. Läuft im Browser mit three.js, ohne Installation.

## Was echt ist und was nicht
- Aus Kartendaten: Verlauf und Breite der Straße, Kreuzungen, ein Teil der Hausumrisse mit Höhen, Lage und Straßenseite von 25 Läden und Einrichtungen.
- Erfunden: Häuser in den Lücken der Kartendaten, alle Fassaden, die übrigen Ladenschilder. Freie Fotos der Straße liegen bisher nicht vor.
- Marken und Eigennamen auf den Schildern sind abgewandelt, reine Gattungsnamen nicht.

## Bauen
1. `gasse/bauen.py ekbal` baut die Szene (`gasse/out/ekbal.blend`).
2. `demo/bauen/licht.py sonden|boden ZIEL` rechnet das indirekte Licht, `welt.py`, `teile.py GRUPPE`, `figuren.py NAMEN` und `aufstellung.py` rechnen Netze und Texturen, `fern.py` macht vereinfachte Netze für die Ferne.
3. `NUR_WEGE=ZIEL/wege.json gasse/bauen.py ekbal` schreibt Straßen und Hausumrisse.
4. `demo/bauen/packen.py ZIEL` fasst alles in `demo/web/d` zusammen.
5. `demo/web/three` braucht aus three.js r170 `three.module.min.js`, `postprocessing/` und `shaders/` sowie `N8AO.js` aus dem Paket n8ao 2.1.2.

Danach `demo/web` über einen beliebigen Webserver öffnen.

## Quellen
three.js (MIT), n8ao (CC0), MakeHuman (CC0), Poly Haven (CC0), Kartendaten © OpenStreetMap-Mitwirkende, Overture Maps Foundation, Microsoft, Google Open Buildings (CC BY 4.0).

## Geschichte und Kantenglättung

- `web/auftrag.js`: zwei Kapitel mit zwölf Missionen (Gespräche, Fahrgäste, Einsammeln, Liefern, Rennen, Beschatten, Verfolgen, Flucht vor der Polizei), Wegsuche und Speichern im Browser
- `web/story_texte.js`: alle Texte dazu auf Arabisch, Englisch und Deutsch
- `web/taa.js`: zeitliche Kantenglättung
- Mittagshimmel (`corniche/tex/ph/himmel_mittag_2k.hdr`): aus „Kloofendal 48d Partly Cloudy“ von Poly Haven (CC0) abgeleitet
