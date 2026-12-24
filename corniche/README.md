# Corniche am Saad-Zaghloul-Platz (Alexandria)

3D-Modell von etwa 700 m Corniche. Die Bilder in `bilder/` sind mit Blender (Cycles) gerendert, **nicht** mit Unreal. Ein spielbares Unreal-Projekt gibt es noch nicht.

## Bauen

    pip install bpy==5.2.5 shapely pillow
    python signs.py                      # Schilder
    python build.py                      # out/corniche.blend (etwa 1 Minute)
    python shot.py strasse,cecil 1920 1080 36   # Bilder nach out/

## Was echt ist und was nicht

- **Echt (Kartendaten):** Straßenverlauf, Küstenlinie, Platz, Grundrisse der Häuser in der Karte, Lage von 32 Läden, Cafés und Hotels.
- **Nach Foto:** das Cecil Hotel (nur die Machart der Fassade; Zahl der Stockwerke und Fenster ist geschätzt).
- **Nachempfunden:** alle anderen Fassaden, Haushöhen, Farben, Palmen, Autos. Die Kartendaten haben Lücken; 45 Häuser sind ergänzt.
- **Namen:** absichtlich abgewandelt, siehe `signs.py`. Schilder sind entweder arabisch oder englisch. Die Zuordnung folgt den Kartendaten und ist nicht vor Ort geprüft.
- `lang/`: erste Texte für Menü und Anzeige auf Arabisch, Englisch und Deutsch.

## Quellen

- Karten- und Ortsdaten: © OpenStreetMap-Mitwirkende, Overture Maps Foundation (ODbL / CDLA Permissive 2.0), Microsoft, Google
- Texturen, Himmel und Kleinteile (`tex/ph`, `models/` außer Auto): [Poly Haven](https://polyhaven.com), CC0
- `models/car_concept.glb`: [Car Concept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept), Khronos Group, nach einem Modell von Unity Fan, CC BY 4.0. Das Lenkrad-Emblem wird beim Bauen entfernt
- Bildvorlage Cecil: [Simon Skidmore, Cecil Hotel Alexandria](https://commons.wikimedia.org/wiki/File:Cecil_Hotel_Alexandria_(6896067741).jpg), CC BY 2.0 (nicht enthalten)
- Schriften Lalezar und Cairo: SIL Open Font License (`fonts/`)
