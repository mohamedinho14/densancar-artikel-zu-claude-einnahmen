# densancar-artikel-zu-claude-einnahmen

## Corniche in 3D (aktuell)

Realistisches 3D-Modell der Corniche am Saad-Zaghloul-Platz als Grundlage für Unreal: siehe [`corniche/`](corniche/README.md).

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
