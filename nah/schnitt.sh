#!/bin/bash
# Einzelbilder -> Video: schnitt.sh ordner Schritt ziel.mp4 (fehlende Zwischenbilder werden berechnet)
H=$(dirname "$0"); T=$(mktemp -d); i=0
for f in $(seq 0 "$2" $((${N:-240}-1))); do q=$(printf "$H/out/$1/%04d.png" $f); [ -f "$q" ] || break; ln -s "$(realpath "$q")" "$T/$(printf %04d $i).png"; i=$((i+1)); done
V="unsharp=5:5:.3,noise=alls=3:allf=t"; [ "$2" -gt 1 ] && V="minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,$V"
nice ffmpeg -v error -y -framerate $((24/$2)) -i "$T/%04d.png" -vf "$V" -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -movflags +faststart "$3"; rm -r "$T"; echo "$i Bilder -> $3"
