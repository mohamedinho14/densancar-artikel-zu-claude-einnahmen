# densancar-artikel-zu-claude-einnahmen

## Browser-Demo: Ekbal-Straße (aktuell)

Spielbare Demo der Ekbal-Straße in Alexandria für den Browser, mit 16 Missionen, Tag und Nacht, Corniche und Geschäften, die man kaufen kann: siehe [`demo/`](demo/).

## Corniche in 3D

Realistisches 3D-Modell der Corniche am Saad-Zaghloul-Platz als Grundlage für Unreal: siehe [`corniche/`](corniche/README.md).

## Karims Gasse und Mission 1 (aktuell)

- [`gasse/`](gasse/README.md): die Gasse in Gheit El-Enab in 3D, mit Tuktuk, Falafel-Stand und Leuten
- [`unreal/`](unreal/README.md): Unreal-Projekt mit Mission 1 in drei Sprachen. **Vorbereitet, aber noch nicht in Unreal gestartet.**

## Geschichte: König von Alexandria (aktuell)

70 Hauptmissionen in 7 Kapiteln mit drei Enden, vom geliehenen Tuktuk bis Qasr El-Montazah: siehe [`story/GESCHICHTE.md`](story/GESCHICHTE.md).

- `story/missions.json`: Missionen mit Zielen, Lohn und echten Kartenkoordinaten, als Daten für die spätere Unreal-Version. **Noch nicht spielbar.**
- `story/texte_ar.json`, `texte_en.json`, `texte_de.json`: alle Missionstexte in drei Sprachen
- `story/haltepunkte.json`: nächster Punkt auf der Straße für jeden Ort
- Ändern in `welt.py` und `missionen.py`, danach im Ordner `story` `python bauen.py` und `python strassen_pruefen.py` starten
- Die 80 Nebenaufgaben sind bisher nur als Arten und Stückzahl geplant.

## Iskenderia

Prototyp eines 3D-Open-World-Spiels im echten Stadtplan von Alexandria (Ägypten). Läuft im Browser mit Three.js, ohne Build-Schritt.

**Stand: gestoppter Prototyp.** Die Grafik ist einfach gehalten und nicht realistisch. Für realistische Grafik ist ein Neubau in der Unreal Engine 5 angedacht. Die Kartendaten in `data/` lassen sich dafür weiterverwenden.

### Starten

    cd test && npm install && node srv.js

Danach http://localhost:8123 öffnen. Three.js und die Schriften kommen aus dem Internet.

### Inhalt

- `index.html`, `css/`, `js/`: das Spiel (Stadt, Fahrzeuge, Personen, Polizei, 12 Aufträge, Ton, Oberfläche)
- `data/`: 89.343 Gebäude, 71.522 Straßenabschnitte, Orte und Stadtteile. x = Osten, z = Süden, in Metern ab 31,2275° N, 29,95° O
- `tools/`: `fetch.py` und `fetch_divisions.py` laden die Rohdaten nach `raw/`, `pack.py` macht daraus `data/`. Alle drei im Hauptordner starten; nötig sind Python-Pakete wie pyarrow und shapely
- `test/`: `srv.js` ist der Server, `smoke.js` ein Starttest, `bot.js` spielt Aufträge automatisch durch, `drv.js` testet das Fahren (braucht Playwright)

### Bekannte Fehler

- In engen Straßen gehen Fahrzeuge zu schnell kaputt. Der automatische Fahrer scheitert deshalb an „Zurück in Alex“, „Koshary Express“ und „Samira“.
- Noch nicht auf einem echten Handy getestet.

### Kartendaten

© OpenStreetMap-Mitwirkende, Overture Maps Foundation (Release 2026-12-16.0), Microsoft, Google. Die Daten in `data/` stehen unter der [ODbL](https://opendatacommons.org/licenses/odbl/).
