#!/bin/bash
# DXF -> DWG par ODA File Converter (moteur Open Design Alliance), avec audit.
# usage : dxf2dwg.sh entree.dxf sortie.dwg|sortie.dxf [ACAD2018|ACAD2004]
# ODA = dossier contenant l'executable ODAFileConverter (paquet .deb extrait avec dpkg-deb -x)
# paquets Ubuntu requis : xvfb libopengl0 libegl1 libxcb-cursor0 libxkbcommon-x11-0 libxcb-icccm4 libxcb-keysyms1
set -e
ODA=${ODA:-/tmp/oda/root/usr/bin/ODAFileConverter_27.11.0.0}; T=$(mktemp -d); mkdir "$T/e" "$T/s" "$T/r"; chmod 700 "$T/r"
x=${1##*.}; y=${2##*.}; cp "$1" "$T/e/plan.$x"
LC_ALL=C.UTF-8 LD_LIBRARY_PATH=$ODA QT_PLUGIN_PATH=$ODA/plugins HOME=$T XDG_RUNTIME_DIR=$T/r timeout 90 xvfb-run -a "$ODA/ODAFileConverter" "$T/e" "$T/s" "${3:-ACAD2018}" "${y^^}" 0 1
if [ -f "$T/s/plan.$y.err" ]; then cat "$T/s/plan.$y.err"; exit 1; fi
cp "$T/s/plan.$y" "$2"; rm -rf "$T"
