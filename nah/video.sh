#!/bin/bash
# Rechnet erst jedes 4., dann jedes 2., dann alle Bilder und startet nach Abbruch neu: video.sh PYTHON ordner B H Proben Kerne  (Laden: SKRIPT=ladenfilm.py N=288)
P=$1; shift; H=$(dirname "$0")
for s in 4 2 1; do
  for i in $(seq 60); do
    [ "$(ls "$H/out/$1" 2>/dev/null | wc -l)" -ge $((${N:-240}/s)) ] && break
    "$P" -u "$H/${SKRIPT:-video.py}" "$@" $s 2>&1 | grep --line-buffered -E "^[0-9]+ [0-9.]+$|^neu|Error:"
  done; echo "Stufe $s fertig"
done
