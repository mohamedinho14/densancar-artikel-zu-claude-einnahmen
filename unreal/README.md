# Mission 1 in Unreal

Bringt die Gasse und die erste Mission „Geliehene Räder“ in die Unreal Engine 5.7.

**Stand: vorbereitet, noch nie in Unreal gestartet.** Hier gibt es kein Unreal. Geprüft ist:

- Die Exportdateien ergeben wieder eingelesen dieselbe Gasse: 444 Netze, 9.174 Kopien, Maße stimmen (`pruefen.py`).
- Alle Befehle im Aufbau-Skript stehen in der offiziellen Python-Doku zu 5.7.
- Der C++-Code hat keine Schreibfehler. Übersetzt gegen das echte Unreal wurde er nicht. Beim ersten Mal sind Fehlermeldungen möglich.

## Was du brauchst

- Windows-PC mit guter Grafikkarte (ab RTX 3070, 32 GB RAM), eigener oder gemieteter Cloud-PC. Ein MacBook Air M1 ist dafür zu schwach.
- Unreal Engine 5.7 (Epic Games Launcher) und Visual Studio 2022 mit „Spieleentwicklung mit C++“
- Python 3.13 und git

## Schritte

1. Dieses Repository klonen und im Hauptordner:

        pip install bpy==5.2.5 shapely pillow
        python gasse/holen.py
        python gasse/schrift.py
        python gasse/bauen.py
        python unreal/export.py

   Danach liegen etwa 160 MB in `unreal/daten`.
2. `unreal/Alexandria/Alexandria.uproject` doppelt anklicken. Die Frage nach dem Neubauen mit Ja beantworten.
3. Im Editor: **Tools → Execute Python Script…** → `unreal/Alexandria/Content/Python/aufbau.py`. Der Aufbau läuft einmal und dauert beim ersten Mal lange, weil Unreal alle Oberflächen vorbereitet.
4. **Play** drücken. Sprache wählen: `1` Arabisch, `2` Englisch, `3` Deutsch.

## Was die Mission kann

- Tuktuk fahren: W A S D oder Gamepad, Leertaste bremst, Maus schaut sich um
- Umm Karim treffen (`E`), dann 3 und 2 Fahrgäste abholen und absetzen, danach 150 EGP Lohn
- Texte und Ziele kommen aus `story/`, dazu kurze Sprüche der Fahrgäste

## Was noch fehlt

- Karmuz und die Sultan-Moschee sind noch nicht gebaut. Die Fahrten bleiben deshalb in der Gasse und ihren Nebenstraßen.
- Karim kann nicht aussteigen, die Leute bewegen sich nicht, andere Fahrzeuge stehen.
- Kein Ton, keine Sprecher, keine Polizei, kein Speichern.

Quellen und Lizenzen: siehe [`../gasse/README.md`](../gasse/README.md) und [`../corniche/README.md`](../corniche/README.md).
