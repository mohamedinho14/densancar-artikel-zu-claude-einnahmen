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
- `tuktuk.py`: das Tuktuk, eigener Entwurf ohne Marke
- `leute.py`: Menschen mit Haltung, Kleidung, Galabeya und Kopftuch
- `gmats.py`: Oberflächen, `schrift.py`: arabische Schriften, `karte.json`: Kartenausschnitt

## Was echt ist und was nicht

- **Echt (Kartendaten):** Verlauf und Namen der Straßen, Grundrisse von 86 Häusern.
- **Ergänzt:** 137 Häuser, weil die Karte hier große Lücken hat.
- **Nachempfunden:** alle Fassaden, Haushöhen, Läden, Fahrzeuge und Leute. Sie folgen der typischen Bauweise (Betonrahmen mit Ziegeln, Balkone, Wäsche), aber kein Haus ist nach einem Foto gebaut.
- Die Ladennamen sind erfunden oder abgewandelt.
- Die Leute stehen still. Es gibt noch keine Bewegungen.

## Quellen

- Kartendaten: © OpenStreetMap-Mitwirkende, Overture Maps Foundation (ODbL), Microsoft, Google
- Texturen und Kleinteile (`models/`, `../corniche/tex/ph`): [Poly Haven](https://polyhaven.com), CC0
- Menschen, Kleidung, Haare: [MakeHuman](http://www.makehumancommunity.org), Grundfigur und Pakete unter CC0
- Schriften Lalezar und Cairo: SIL Open Font License (`../corniche/fonts/`)

## Weitere Orte

`python bauen.py sultan` baut die Faransa-Straße mit demselben Programm, `python bild.py oben,spieler 900 506 10 sultan` macht Bilder davon.
Neue Kartenausschnitte: `node tools/ausschnitt.mjs x0 z0 x1 z1 ziel.json`.

Echt sind dort Straßenverlauf, Straßennamen und 33 Grundrisse aus der Karte. 130 Häuser sind ergänzt, weil sie in der Karte fehlen.
Fassaden, Farben und Läden sind erfunden. 1:1 wird eine Straße erst mit Fotos oder Videos von dort.
