# Karims Gasse in Gheit El-Enab

3D-Szene der Gasse, in der die Geschichte anfängt: etwa 170 × 230 m mit 223 Häusern, Karims blauem Tuktuk und dem Falafel-Wagen von Umm Karim. Die Bilder in `bilder/` sind mit Blender (Cycles) gerendert, **nicht** mit Unreal. Der Weg nach Unreal steht in [`../unreal/`](../unreal/README.md).

## Bauen

    pip install bpy==5.2.5 shapely pillow
    python holen.py                      # Menschen-Daten nach mh/, etwa 500 MB, braucht git
    python schrift.py                    # Straßenschilder, Aufkleber, Wandschriften
    python bauen.py                      # out/gasse.blend (etwa 30 Sekunden)
    python bild.py oben,spieler,umm_karim,tuktuk 1920 1080 40

## Dateien

- `bauen.py`: Straßen, Häuser, Kabel, Wimpel, Verkehr, Leute, Licht
- `tuktuk2.py`: das Tuktuk nach Fotos, ohne Marke; `tuktuk.py`: Hilfsfunktionen dazu
- `leute.py`: Menschen mit Haltung, Kleidung, Galabeya und Kopftuch
- `gmats.py`: Oberflächen, `schrift.py`: arabische Schriften, `karte.json`: Kartenausschnitt

## Was echt ist und was nicht

- **Echt (Kartendaten):** Verlauf und Namen der Straßen, Grundrisse von 86 Häusern.
- **Ergänzt:** 137 Häuser, weil die Karte hier große Lücken hat.
- **Nachempfunden:** alle Fassaden, Haushöhen, Läden, Fahrzeuge und Leute. Sie folgen der typischen Bauweise (Betonrahmen mit Ziegeln, Balkone, Wäsche), aber kein Haus ist nach einem Foto gebaut.
- Die Ladennamen sind erfunden oder abgewandelt.
- Die Leute stehen still. Es gibt noch keine Bewegungen.

## Quellen

- Hausumrisse und Höhen: Google Open Buildings v3 und 2.5D Temporal (2023), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), umgerechnet und zugeschnitten
- Kartendaten: © OpenStreetMap-Mitwirkende, Overture Maps Foundation (ODbL), Microsoft, Google
- Texturen und Kleinteile (`models/`, `../corniche/tex/ph`): [Poly Haven](https://polyhaven.com), CC0
- Menschen, Kleidung, Haare: [MakeHuman](http://www.makehumancommunity.org), Grundfigur und Pakete unter CC0
- Schriften Lalezar und Cairo: SIL Open Font License (`../corniche/fonts/`)

## Weitere Orte

`python bauen.py sultan` baut die Faransa-Straße mit demselben Programm, `python bild.py oben,spieler 900 506 10 sultan` macht Bilder davon.
Neue Kartenausschnitte: `node tools/ausschnitt.mjs x0 z0 x1 z1 ziel.json`.

Echt sind an beiden Orten Straßenverlauf und Straßennamen sowie Umrisse und Höhen der meisten Häuser:

| Ort | Echte Umrisse | Ergänzt, weil in den Daten eine Lücke ist |
|---|---|---|
| Gheit El-Enab | 210 | 74 |
| Faransa-Straße | 181 | 92 |

Die Höhen sind aus Satellitenbildern geschätzt. Fassaden, Farben und Läden sind erfunden, bis es freie Fotos davon gibt. Die Bilder `oben` und `spieler` zeigen noch den Stand vor den echten Umrissen und der neuen Grafik.
Neu holen: `python tools/umrisse.py`.

## Fotorealistische Schicht (`echt.py`)

- Wände, Beton, Ziegel und Boden aus gescannten Oberflächen (Poly Haven, CC0) mit Relief, abgeplatztem Putz und Schmutz
- runde, abgestoßene Kanten, Staub und Rost auf allen Teilen
- Dunst nach Entfernung, Überstrahlung, Tiefenschärfe, leichtes Bildkorn

Diese Schicht gilt für die Blender-Bilder. Für Unreal ist sie noch nicht neu exportiert und geprüft.

## Echte Häuser nach Foto (`akkad.py`)

`python akkad.py` baut zwei Häuser der Abbas-El-Akkad-Straße (شارع عباس محمود العقاد) nach, `python bild.py foto04,foto03 1000 750 14 akkad` macht Bilder aus derselben Kameraposition wie auf den Fotos.

- Vorlage: „Abbas Mahmoud El-Akad Street 03“ und „04“, Marsupium, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Abbas_Mahmoud_El-Akad_Street_04.jpg), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Nachgebaut als 3D-Modell, die Fotos selbst sind nicht im Spiel.
- Allgemeine Namen stehen wie im Original auf den Schildern. Logos, Marken und Namen von Privatpersonen sind nicht übernommen.
- Maße sind aus den Fotos geschätzt.
- Schriften Aref Ruqaa und Amiri: SIL Open Font License, Texte in `../corniche/fonts`.

## Tuktuk, zweite Fassung (`tuktuk2.py`)

Neu gebaut nach Fotos der in Ägypten üblichen Bauart, ohne Marke und Logo: gewölbte Frontschale, Scheibe mit Spiegelung, Kunstlederdach auf Bügeln, Stahlfelgen, Lack mit Kratzern, Beulen und Straßendreck. Das Kennzeichen ist erfunden. `tuktuk.py` liefert nur noch Hilfsfunktionen.

- Formvorlage: „Bajaj RE 4S CNG – Three-wheeler – New Delhi 2014-05-06 0889“, Biswarup Ganguly, Wikimedia Commons, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Das Foto selbst ist nicht im Spiel.
- `python bild.py sonne1,sonne2 1500 1000 26` stellt das Tuktuk für das Bild an die sonnige Ecke.
- Noch nicht nach Unreal übertragen.

## Autos aus Blechen (`autos.py`, `autorund.py`)

Jedes Blech ist ein eigenes, gewölbtes Teil mit umgelegter Kante, dadurch entstehen echte Spalten. Dazu Dichtungen, Leuchten mit Reflektor, Innenraum, Beulen, Rost, Grundierung, Staub mit freigewischter Scheibe.

- `autos.py`: kantige Limousine, in Alexandria das klassische schwarz-gelbe Taxi. Formvorlage: Fotos von Trop86 (CC0) und Le Anh Tuan (gemeinfrei) auf Wikimedia Commons.
- `autorund.py`: runde Limousine der 90er. Formvorlage: gemeinfreie Fotos von OSX und Bull-Doser auf Wikimedia Commons.
- Keine Marken, keine Logos, Grill eigener Entwurf, Kennzeichen erfunden.
- `python sonnenplatz.py sultan CAR_` sucht Autos in der Sonne und trägt die Kameras `platz1` bis `platz4` ein, danach `python bild.py platz3 1500 940 26 sultan`.
- Noch nicht nach Unreal übertragen.
