#!/bin/zsh
# r.sh [rapido] escenas…
cd "$(dirname "$0")"
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P cuerpo.py -- "$@" 2>&1 | grep -E "HECHO|FALLO|Error|propias.py|SIN" 
