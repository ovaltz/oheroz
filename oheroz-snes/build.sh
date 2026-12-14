#!/bin/bash
# Build da ROM no Windows (MSYS2). Uso, de qualquer shell:
#   C:\msys64\usr\bin\bash.exe -lc /c/dev/oheroz/build.sh          (so codigo)
#   C:\msys64\usr\bin\bash.exe -lc "/c/dev/oheroz/build.sh assets"  (refaz gfx/ antes)
# C:\dev\oheroz e uma juncao para esta pasta: o 816-tcc quebra com espaco no caminho.
# OS=Windows_NT: o login do MSYS2 nao exporta OS e o snes_rules precisa dele para o linkfile.
set -e
cd /c/dev/oheroz
export PVSNESLIB_HOME=/c/dev/pvsneslib
if [ "$1" = "assets" ]; then
    # o python do Windows (o do MSYS2 nao tem PIL); o login do MSYS2 perde o APPDATA, onde estao numpy/PIL/scipy
    APPDATA="C:\\Users\\Valter Kobayashi\\AppData\\Roaming" /c/Python314/python tools/build_snes.py
    sed -i 's/\r$//' data.asm src/gen.h
fi
touch src/main.c                 # o make nao percebe mudancas no gen.h
rm -f linkfile
make OS=Windows_NT CURDIR=/c/dev/oheroz     # CURDIR: senao o make resolve a juncao e volta o espaco
