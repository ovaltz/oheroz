ifeq ($(strip $(PVSNESLIB_HOME)),)
$(error "Defina PVSNESLIB_HOME apontando para a pasta do PVSnesLib")
endif

# musica e efeitos (SNESMOD): o modulo de efeitos tem que ser o primeiro
AUDIOFILES := res/sfx.it res/cidade.it res/escola.it res/praia.it res/parque.it res/shopping.it res/minecraft.it res/espaco.it res/chefe.it res/creditos.it res/jantar.it res/matrix.it
export SOUNDBANK := res/soundbank

include ${PVSNESLIB_HOME}/devkitsnes/snes_rules

.PHONY: all clean

export ROMNAME := oheroz

SMCONVFLAGS := -s -o $(SOUNDBANK) -V -b 16
musics: $(SOUNDBANK).obj

all: musics $(ROMNAME).sfc

clean: cleanBuildRes cleanRom
