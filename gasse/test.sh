#!/bin/sh
# Szene bauen und kleine Testbilder rechnen: ./test.sh kamera1,kamera2 (PY = Python mit bpy)
cd "$(dirname "$0")"; [ -n "$NB" ] || ${PY:-python3} bauen.py 2>&1 | grep -E "Trace|Error|line|fertig|Haeuser"; ${PY:-python3} bild.py $1 ${2:-900} ${3:-506} ${4:-12} 2>&1 | grep -E " s$|rror"
