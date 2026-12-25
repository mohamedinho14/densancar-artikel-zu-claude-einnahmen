#!/bin/bash
# Startet video.py so lange neu, bis alle Bilder da sind: video.sh PYTHON ordner B H Proben Kerne Schritt
P=$1; shift; H=$(dirname "$0"); Z=$((240/${6:-1}))
for i in $(seq 80); do
  "$P" -u "$H/video.py" "$@" 2>&1 | grep --line-buffered -E "^[0-9]+ [0-9.]+$|^neu|Error:"
  [ "$(ls "$H/out/$1" | wc -l)" -ge "$Z" ] && break
done
