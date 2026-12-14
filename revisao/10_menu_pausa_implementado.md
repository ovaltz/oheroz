# 10 — Menu de pausa novo ("Dossiê Neon") implementado

Data: 30/10/2026. É o mockup C do `06_menu_pausa.md`, agora dentro do jogo. Ele substitui o menu do START **dentro da fase** (`stage_menu` / `menu_run(1)`) e o do **mapa** (`menu_run(0)`).
O menu mantém tudo o que o antigo fazia:
- troca de roupa, com a transformação ao voltar para a fase;
- letras e corações;
- código de save;
- VOLTAR AO MAPA em fase já vencida;
- QUEM JOGA no pós-jogo.

Ele também passou a mostrar os 5 poderes, a energia de cada roupa e a descrição do X e do carregado.

Build: `build.sh assets` completo, sem erro. ROM com 112 bancos e 138.882 bytes livres. O menu custa ~22 KB de ROM.

## Antes e depois

![antes e depois](menu_impl/01_antes_depois.png)

Em cima, o menu do mapa (antes e depois). Embaixo, o menu dentro da Escola (antes e depois).

## Como funciona (hardware)

- **Dentro da fase**, o cenário (BG1) **continua na tela**, congelado e escurecido. A escuridão vem da subtração de cor com metade, com linhas de scanline feitas por HDMA no `COLDATA`.
- **Quem faz o quê durante o menu:**
  - **BG2** = painel 4bpp. Tiles em `0x1000` (região da 2ª tabela de OBJ) e mapa em `0x7800`. Usa as paletas 4-7.
  - **BG3** = texto. Fonte 2bpp nos tiles 256+ (VRAM `0x0800`) e mapa em `0x7C00`. Usa as cores 0-15.
  - **Sprites** = ícones, nos tiles 0-223 da 1ª tabela. As 8 paletas OBJ ficam opacas, porque não há soma de cor no OBJ durante o menu.
- **Nada entre `0x2000` e `0x7BFF` é tocado** além dos mapas do BG2 e do BG3. Ao fechar, o `stage_video()` de sempre devolve tudo: OBJ, HUD, céu, paletas, `CGADSUB` 0x50 e chefe.
- **Janela 1 por HDMA (canal 4):**
  - o BG1 some dentro do painel;
  - BG2, BG3 e sprites só aparecem dentro dele;
  - o formato tem os dois cantos chanfrados e vem de uma tabela pronta na ROM (`menu_hwin`).
- **Outros canais de HDMA:** o 5 faz a scanline (`menu_hcol`, na ROM) e o 6 faz o glitch no `BG1HOFS`. O 0 e o 7 ficaram de fora: o canal 0 é o DMA comum e o 7 é o OAM do NMI do PVSnesLib (conferi no `libc.obj`).
- **Abrir (~0,3 s):**
  - glitch de 6 quadros com o cenário escurecendo;
  - os gráficos sobem em pedaços de até 2 KB por VBlank, sem tela preta (ícones, fonte, Dante, rostos, paletas e as 228 peças do painel);
  - a janela abre do meio para fora em 5 quadros.

  ![abrir](menu_impl/02_abrir_na_fase.png)
- **Fechar:** a janela fecha até o meio e o `stage_video()` roda como antes.
- **No mapa:** é a mesma tela, com o BG1 desligado (fundo azul-marinho) e tudo enviado de uma vez com a tela apagada.

## Navegação

| Onde | Botão | O que faz |
|---|---|---|
| Lista de roupas | cima/baixo (esquerda/direita também) | anda pela lista |
| | A ou START | veste a roupa |
| | B | volta |
| | A numa roupa que falta | som de dano, não veste |
| Primeiro item da lista | cima | vai para a aba **VOLTAR AO MAPA** (só em fase vencida) |
| | cima (pós-jogo) | vai para a cápsula |
| Cápsula (pós-jogo) | esquerda/direita | troca oDantz, mãe e pai (`unlocks_apply()`, como antes) |

O que a tela mostra:
- **Cursor:** o item escolhido fica magenta, com brilho por troca de cor e os 4 cantos em sprite, que vêm da arte nova. O mini-ícone escolhido sobe e desce.
- **Cápsula:** o Dante de corpo inteiro na roupa do cursor. Roupa que falta aparece como silhueta.
- **Barra de cada roupa:** com a cor da roupa e a energia (`pow_o`, ou `p_pow` na roupa atual). A roupa normal tem a barra cheia.

![navegar e vestir](menu_impl/03_navegar_e_vestir.png)

**Pós-jogo:**
- a cápsula vira o seletor (setas da arte nova piscando);
- com a mãe ou o pai, as roupas ficam apagadas e aparece "OS PAIS NÃO USAM ROUPAS";
- letras e corações dão lugar a "JOGO ZERADO", a mesma regra do menu antigo;
- dá para trocar de personagem dentro da fase também.

![pos-jogo](menu_impl/04_posjogo.png)

## Arte

- O gerador novo é o `tools/menu_assets.py`, chamado pelo `build_snes.py` (4 linhas a mais lá). Também roda sozinho: `python tools/menu_assets.py`.
  - Ele lê `ref/lote5/menu_kit.png`, `menu_poderes.png` e `menu_detalhes.png`.
  - Sem esses arquivos, desenha os provisórios.
- **Kit (painel, cápsula, aba, caixa):**
  - a arte veio fora da grade 4x4: o script mede a grade sozinho (3,60 px da imagem por pixel) e reduz pegando o centro de cada célula;
  - cada peça é esticada em 9 partes até o tamanho do menu;
  - o miolo do painel vira a hachura de período 8, com as duas cores da arte. Sem isso, cada tile sairia diferente: o build do coordenador parou no assert com 691 tiles. Agora são **193 tiles + 35 das barras = 228** (o máximo é 256);
  - as bordas neon (magenta e ciano) são redesenhadas nítidas, no mesmo chanfro da janela.
- **Poderes:** os 5 ícones são separados por colunas, porque os riscos e as faíscas são peças soltas. Cada um é reduzido para 16x16 pela cor mais comum de cada célula, na paleta OBJ "diversos" (a das letras).
- **Detalhes:**
  - o título PAUSA (52x16) entra no painel;
  - os botões X e Y viram 8x8. A letra não sobrevive a 8 px e é redesenhada em branco por cima;
  - o canto do cursor e as setas viram sprites.
- **Peças do kit que não usei:** a barra de seleção magenta e a barrinha de energia. A seleção é troca de paleta (mais barato) e as barras são desenhadas no build, com a cor de cada roupa.

## Testes (snes9x via harness, `revisao/teste/m1_menu.py`)

| Cenário | Resultado |
|---|---|
| Fase normal (Escola vencida), abrir e fechar | A tela depois é igual à de antes, menos o quadro do Dante (o bot estava no meio de um chute). VRAM de OBJ 2ª, HUD, tiles da fase e mapas BG2/BG3 idênticos |
| Fase 8 (matrix), abrir e fechar | **0 pixels diferentes** |
| Luta de chefe: Shin Sonic (área 12) e Skibidi 96x96 (área 20), com a 2ª tabela em uso | Chefe, barra do chefe e HUD voltam inteiros; a luta continua (`phase 3`, vida do chefe igual) |
| Trocar de roupa na fase | Mega Man (não ganho): som de dano. Treinador: fecha, transforma, `outfit = 1` |
| VOLTAR AO MAPA | Volta para a escolha de fases (`stage_done = 1`) |
| Mapa | Navega e veste: `sel_outfit` muda |
| Pós-jogo | Mãe e pai pelo menu do mapa e dentro da fase; ao fechar, a fase segue com o pai (`chr = 2`) |

![fase volta intacta](menu_impl/05_fase_volta_intacta.png)
![chefes](menu_impl/06_chefes.png)

Nos dois quadros de chefe, o "depois" muda só onde o Dante e a faísca estão: ele pisca quando toma dano.

Os 951 bytes diferentes no mapa do BG1 são colunas fora da tela. O `stage_video()` remonta só as 36 em volta da câmera, e o menu antigo fazia igual.

## Arquivos mudados

- `src/main.c`:
  - o bloco do menu antigo (`menu_run`, `of_name`, `ltr_tile`) foi trocado pelo novo, com as funções `mn_*`;
  - o `stage_menu` não carrega mais o `pic_sel`;
  - regras do 816-tcc seguidas: nada de `&&` com `||` juntos e declarações no começo dos blocos.
- `src/vram.asm`: `hdmaSet` (prepara um canal de HDMA com a tabela na ROM ou na RAM) e `dmaCopyRam` (DMA para a WRAM, inclusive para encher com um byte da ROM).
- `tools/menu_assets.py` (novo) e `tools/build_snes.py` (import, chamada, lista `small` e `gen.h`).
- Gerados: `gfx/menu_*.bin`, `data.asm` e `src/gen.h` (`MK_*`, `MN_*`).
- Testes em `revisao/teste/`: `m1_menu.py` (cenários), `m0_dbg*.py`, `m2_antes.py` (prints do menu antigo com a ROM de `rom_fix/`), `pwgen.py` (gera códigos de save), `rom_10/` (ROM testada) e prints em `shots/menu/`.
- `revisao/menu_impl/`: folhas de prints e `prev_kit.py` (prévia do painel a partir dos `.bin`).

## Pendências e cuidados

1. **Só testado no snes9x.**
   - O tempo dos uploads no VBlank (≤ 2 KB por quadro, DMA sempre logo depois do VBlank) e o HDMA ligado só no VBlank foram pensados para o hardware, mas não rodei no bsnes.
   - Uma versão anterior que ligava o HDMA no meio do quadro dava 1 quadro de lixo. Isso foi corrigido.
2. **Toque muito curto** (1-2 quadros) pode passar despercebido logo depois de trocar quem joga: a remontagem do menu leva ~6 quadros. Segurando o botão normalmente, funciona.
3. **As paletas translúcidas** (OBJ 4-7) voltam pelo `stage_video()`, que repõe `CGADSUB = 0x50`. Isso foi conferido no código e no print (as faíscas do soco voltam normais), mas o harness não lê a CGRAM.
4. **VOLTAR AO MAPA aparece na fase final** quando a Escola já foi vencida. A fase 8 usa `cur_stage = 2` no começo, e o `stage_bit()` acha que é a Escola. O menu antigo fazia o mesmo, então só registrei. Decisão do autor.
5. **Dados que ficaram sem uso:**
   - `chr_icons8` e `chr_ipal` (~3 KB) não são mais usados pelo menu. Dá para tirar do `build_snes.py` se precisar de espaço;
   - a barra de seleção e a barrinha de energia do `menu_kit.png` não entraram.
6. **Os save states antigos (`st_*.bin`) não servem nesta ROM**, porque o código mudou de lugar. Os novos são `st_m10a_boss.bin` (Shin Sonic) e `st_m10b_boss.bin` (Skibidi). Com outra ROM, rode o `run_stage.py` de novo.
7. **A cópia do `main.c` de antes** ficou no scratchpad da sessão, que foi apagado no meio do trabalho. A versão anterior ao menu existe só em `teste/rom_fix/` (ROM) e no histórico deste relatório. As mudanças estão concentradas no bloco "MENU DO START" e no `stage_menu`.
8. O `PROJETO.md` e o `CLAUDE.md` ainda descrevem o menu antigo (seção 7, "Menu do START"), e o `CLAUDE.md` diz "paletas BG 1-2 da fase" (na verdade são 1-3). Atualizar quando o autor aprovar.
