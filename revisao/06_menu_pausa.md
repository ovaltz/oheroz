# 06 — Menu de pausa novo (START)

Revisão de design, 29/10/2026, sobre a v0.32.3. **Nenhum arquivo do jogo foi alterado.** Tudo está em `revisao/menu/`.

Referência de linguagem: a tela de armas do **Mega Man X** (lista com barras de energia, o X vestindo a armadura, sub-tanques, vidas) misturada com o **Katana Zero** (preto e azul-marinho, néon magenta e ciano, glitch de fita VHS, scanline). Nenhuma tela foi copiada.

---

## 0. O que tem na pasta

| Arquivo | O que é |
|---|---|
| `mockup_A_terminal.png` / `_3x.png` | Mockup A: Modo 1 com a fase congelada, painel só no BG3 |
| `mockup_B_fita_vhs.png` / `_3x.png` | Mockup B: Modo 3 com uma imagem cheia nova (como o `pic_sel` de hoje) |
| `mockup_C_dossie_neon.png` / `_3x.png` | Mockup C: Modo 1 com a fase congelada, painel de peças 4bpp no BG2 (**recomendado**) |
| `mockup_C_posjogo_mae.png` / `_3x.png` | C no pós-jogo, com a mãe escolhida ("QUEM JOGA") |
| `animacao_C_abrir.png` | Os 6 momentos da animação de abrir do C |
| `assets_decodificados_3x.png` | Folha com os assets do jogo decodificados (prova de que a leitura está certa) |
| `snesgfx.py`, `assets.py`, `stage_bg.py` | Decodificador de tiles 2/4/8bpp + paletas BGR555, os assets do menu e o quadro da fase 1 montado a partir de `bg1/bg2/lvl_map/sky_map/bg_pal` |
| `mock_lib.py`, `mock_a.py`, `mock_b.py`, `mock_c.py`, `anim_c.py` | Geradores dos mockups. Para refazer: `python mock_c.py` |

**Assets do jogo usados nos mockups (todos decodificados dos `.bin`):**
- ícones 32x32 das roupas: o normal vem do `obj.bin` (tiles 140-143...), mais `tr/pi/mm/db/ch_icon`, cada um com a sua paleta;
- quadro parado (IDLE0) do Dante em cada roupa: `dante`, `dante_tr`, `dante_pi`, `dante_mm`, `dante_db`, `dante_ch`. Cada um usa a **mesma paleta do ícone da roupa**, então o "Dante vestido" não gasta paleta;
- `letters_gfx` (O-D-A-N-T-Z), o coração do `obj.bin` (tile 160), `icon_q16`, `ltr_dim` (apagado);
- `portraits` + `port_pal` (20 retratos 48x48; no B foi usado o `D_CONF`), `mae_icon`/`pai_icon` com `mae_ppal`/`pai_ppal`;
- a fonte `font4` (57 glifos, tinta = cor 1 e sombra = cor 2: **cabe em 2bpp sem perda**).

**O que não existe e foi desenhado no código (provisório):** os 5 ícones dos poderes, os botões X/Y e as molduras. Os prompts da seção 5 trazem a arte de verdade.

Estado de exemplo dos mockups: meio do jogo, com 4 roupas (Mega Man selecionada, energia 6/16), 3 poderes, letras O-D-N, 3 corações, 3 vidas, código `4821 0937 15` e fase já vencida (VOLTAR AO MAPA aparece).

---

## 1. Fatos do hardware e do jogo que mandam no desenho

Conferidos no código e nos `.bin`, não só no documento:

- **VRAM da fase (words):** OBJ em `0x0000` e `0x1000`; HUD 2bpp em `0x2000-0x21FF`; tiles da fase de `0x2200` até `0x7000` (BG2 encostado no fim); mapas em `0x7000` (BG1 64x32), `0x7800` (BG2) e `0x7C00` (HUD). **A área da fase está cheia.** No pior caso (Praia: 29952 + 8672 bytes) sobram ~650 words. Então o menu sobre a fase congelada **não pode usar nada entre `0x2200` e `0x7BFF`**. Só pode reaproveitar as duas tabelas de OBJ (16 KB), os tiles do HUD e os mapas do BG2/BG3.
- **Isso é possível porque o `stage_video()` já reconstrói tudo pela ROM** (OBJ, HUD, paletas, mapa do céu, colunas, roupa, totem) e o menu de hoje já depende dele.
- **Paletas de BG:** o BG1 de **todas** as áreas usa as paletas **1, 2 e 3** (o `CLAUDE.md` diz "1-2", mas os `lvl_map*.bin` usam a 3 também). O céu (BG2) usa a 0 e de 4 a 7. As paletas 2bpp do BG3 (0-3) são as cores 0-15, as mesmas da paleta 0 de BG.
- **Prioridade:** os mapas `lvl_map_3b` e `lvl_map_5` têm tiles com o bit de prioridade. Por isso o painel não pode confiar só na ordem das camadas: **a janela (window) tira o BG1 de dentro do painel.**
- **Paletas OBJ 4-7 translúcidas:** isso vem do `REG_CGADSUB = 0x50` da fase (o bit de OBJ está ligado). No menu, a soma ou subtração de cor é aplicada só no BG1 e no fundo (bit de OBJ desligado). Assim **as 8 paletas OBJ ficam opacas enquanto o menu está aberto**, e o `stage_video()` devolve o `0x50` ao sair. O menu de hoje já usa as 8 paletas (128-255).
- **Retrato da caixa de fala (colunas 6-11 da 1ª tabela) e texto da caixa (linhas 8-11 da 2ª):** o menu sobrescreve as duas tabelas, mas só abre quando `pause_ok()` deixa (PH_PLAY ou PH_BOSS, fora de sala, sem transformação). START numa caixa aberta passa a página e não abre o menu. **Regra para manter:** nunca abrir o menu com uma caixa aberta, senão o `port_vsave` devolveria lixo.
- **Sprites da fase somem no fundo:** os tiles de OBJ viram os do menu, então o fundo congelado mostra só o cenário (BG1/BG2), sem Dante, inimigos ou chefe. O Mega Man X também apaga a fase. Os mockups já mostram assim.
- **DMA:** o `dmaCopyVramCol` usa o canal 0 (`$4300`). O HDMA do menu deve usar os canais **5, 6 e 7**. *Conferir no fonte do PVSnesLib (não está neste PC) que o NMI não usa esses canais para o OAM.*
- **ROM:** 112 bancos (3.670.016 bytes). Limite de ~124.
- **Banda do VBlank:** uns 5 KB de DMA por VBlank com folga. O menu de hoje desliga a tela (`setScreenOff`) e manda tudo de uma vez.

---

## 2. Os três mockups

### Mockup A — "TERMINAL" (Modo 1, fase congelada, só BG3 + sprites)

![A](menu/mockup_A_terminal_3x.png)

**Ideia:** o painel ocupa quase toda a tela. A lista de roupas segue a tela de armas do MMX: nome + barra de tracinhos e, no fim, VOLTAR AO MAPA como o "EXIT" do MMX. Um **visor** à direita é um buraco no painel: nele aparece a fase escurecida, com o Dante de pé na roupa escolhida numa linha néon (prévia da transformação). Embaixo ficam a descrição do X e do carregado, os poderes (n DE 5), as letras e os corações. O código fica no cabeçalho.

**Hardware:**
- **Modo 1 mantido.** BG1/BG2 ficam como estão (tiles e mapas). O BG3 vira o painel.
- **VRAM:** tiles do BG3 em `0x1000` (região da 2ª tabela de OBJ, 512 tiles 2bpp possíveis, ~85 usados: fonte 57 + moldura ~20 + barra 6). Mapa do BG3 em `0x7C00` (o do HUD; o `draw_hud` refaz). Sprites na 1ª tabela, `0x0000` (256 tiles, ~190 usados: 6 ícones 96, Dante da prévia 36, letras 24, coração 4, "?" 4, poderes 20, cursor 4).
- **CGRAM:** BG3 com 4 paletas de 3 cores (0-15): moldura/texto (marinho, ciano, branco), destaque (magenta escuro, magenta, rosa), apagado (cinzas) e barra (marinho, ciano). Fase intacta em 16-127. OBJ em 128-255, iguais ao menu de hoje: normal, treinador, pirata, diversos (letras, corações, **poderes**), `ltr_dim`, mega man, dragon ball, chapolin.
- **Janela:** W1 = o painel, W2 = o visor. O BG1/BG2 é mascarado em `W1 XOR W2` (`$212A`), então a fase só aparece nas bordas e no visor.
- **Escurecer a fase:** cor fixa em modo **subtrair com metade** (`CGADSUB = 0xC3`: subtrai, metade, BG1+BG2; `COLDATA` R=6, G=4, B=0). O resultado é (fase − cor)/2, um azul-marinho noir. O `dim_bg1()` do título já usa subtração.
- **Scanline:** HDMA no `COLDATA` (`$2132`, modo 2, 2 bytes por linha), alternando a cor fixa entre linhas pares e ímpares. A tabela fica na ROM (~450 bytes). O fundo do painel é a cor 0: um 2º HDMA (modo 3, `$2121`/`$2122`) troca a cor 0 linha sim, linha não (~900 bytes). Nenhum custo de CPU.
- **ROM:** fonte 2bpp (~1 KB) + moldura + barras + tabelas HDMA + 5 ícones de poder (640 B) ≈ **3 KB, nenhum banco novo**.
- **Pontos fracos:** só 4 cores por paleta no BG3. Todas as barras ficam em ciano/magenta (sem a cor de cada roupa). O painel tem cara de "terminal de texto". Na fase 8a, 6 linhas do céu usam a paleta 0, que o BG3 trocou (dá para esconder o BG2 no menu e resolver).

### Mockup B — "FITA VHS" (Modo 3, imagem cheia nova)

![B](menu/mockup_B_fita_vhs_3x.png)

**Ideia:** a mais rica e a mais próxima de uma tela de MMX: a tela inteira é uma arte nova. Tem a cidade noir ao fundo com scanline e o título "PAUSA" com a separação de cor de fita. À esquerda ficam o **retrato** (48x48, dos `portraits`), a **barra de vida vertical** igual à do HUD, VIDAS, corações e letras. À direita, **6 cartas de roupa** 3x2 (ícone 32x32 + barra com a cor de cada roupa, "?" nas que faltam) e a faixa dos poderes. Embaixo, a descrição com os **botões X (azul) e Y (verde)** desenhados e o código. VOLTAR AO MAPA fica numa aba no alto (o cursor sobe até ela).

**Hardware (igual ao `pic_load` de hoje, com o mapa da VRAM arrumado):**
- **Modo 3:** BG1 8bpp = a imagem; BG2 4bpp = texto e retrato.
- **VRAM:** imagem em `0x0000-0x4FFF` (**até 640 tiles únicos**; a arte deve ter painéis repetidos para caber). Mapa do BG1 em `0x5000`, mapa do BG2 em `0x5400`, fonte + retrato 4bpp em `0x5800` (base do BG2 `0x5000`, tiles 128+). OBJ em `0x6000` (256 tiles, ~190 usados). Hoje o OBJ em `0x6000` cruza com o `pic_map` em `0x6400` (o "128+ é o mapa do texto" do código); neste layout isso acaba.
- **CGRAM:** texto na paleta 0 do BG2 (0-15), retrato na paleta 1 (16-31, o mesmo truque do `pic_say`), imagem com no máximo **96 cores** (32-127), OBJ em 128-255.
- **Cursor:** 4 cantos em sprite 8x8 (um tile, espelhado) em volta da carta, piscando por troca de cor.
- **ROM:** a imagem nova não substitui o `pic_sel`, que continua sendo o fundo do mapa. Imagem ~40 KB + mapa 1,8 KB + paleta = **+2 bancos (114)**.
- **Pontos fracos:** a fase some (tela preta → imagem), igual a hoje, e perde o diferencial do "jogo congelado atrás". É a mais cara em ROM e a que mais depende de uma arte grande e acertada no Nano Banana. Glitch e scanline ficam desenhados na arte (parados); só o brilho do cursor mexe.

### Mockup C — "DOSSIÊ NEON" (Modo 1, fase congelada + painel 4bpp no BG2) — recomendado

![C](menu/mockup_C_dossie_neon_3x.png) ![C pós-jogo](menu/mockup_C_posjogo_mae_3x.png)

**Ideia:** um painel chanfrado (canto de cima à esquerda e de baixo à direita cortados, borda magenta à esquerda e ciano à direita, hachura diagonal) por cima da fase congelada e escurecida.
- **Cápsula** à esquerda com o **Dante de corpo inteiro na roupa do cursor** (é o "X vestindo a armadura" do MMX) e VIDAS X3. Embaixo, os **5 poderes** (3 + 2), apagados os que faltam.
- **Lista de armas** à direita: mini-ícone 16x16, nome e barra com a **cor da roupa**. O item escolhido fica numa faixa magenta.
- **Código** no fim da lista, fora do cursor. **VOLTAR AO MAPA** numa aba no cabeçalho, só em fase vencida.
- **Descrição** com os botões X e Y. **Letras e corações** na faixa de baixo.
- **Pós-jogo:** a cápsula vira "QUEM JOGA" (`< MÃE >`, ícone da mãe/pai/Dante). Com os pais, as roupas ficam apagadas e aparece "OS PAIS NÃO USAM ROUPAS". Letras e corações dão lugar a "JOGO ZERADO", que é a regra de hoje.

**Hardware:**
- **Modo 1 mantido.** O BG1 (cenário) fica intacto e escurecido. O **BG2 deixa de ser o céu e vira o painel** 4bpp. O BG3 é o texto e os sprites são os ícones.
- **VRAM (words):**

  | Endereço | Uso no menu | Volta ao sair |
  |---|---|---|
  | `0x0000-0x0BFF` | OBJ, tiles 0-191 (~144 usados) | `stage_video` |
  | `0x0C00-0x0FFF` | BG3 2bpp, base `0x0000`, tiles 384-511 (fonte 57 + ~20) | `stage_video` |
  | `0x1000-0x1FFF` | BG2 4bpp: kit do painel, **até 256 tiles** (o mockup dá 65; meta ≤ 200 com a arte de verdade) | `stage_video` (OBJ 2ª tabela) |
  | `0x2000-0x21FF` | HUD (intocado) | — |
  | `0x2200-0x6FFF` | tiles da fase (intocados) | — |
  | `0x7000` | mapa do BG1 (intocado) | — |
  | `0x7800` | mapa do BG2 = painel | `stage_video` (manda o `sky_map`, 2 KB) |
  | `0x7C00` | mapa do BG3 = texto | `draw_hud` |

- **Sprites (~144 tiles):** 6 mini-ícones 16x16 = 24 (**recortados no build** dos ícones 32x32, linhas 5-20, sem arte nova); Dante da cápsula 36 (1 quadro 48x48 por DMA, 1152 B, ao mover o cursor); letras 24; coração 4; "?" 4; poderes 20; pós-jogo: mãe e pai 32.
  Por linha de tela, no pior caso: 6 letras + 5 corações = 11 sprites 16x16 = 22 fatias de 8 px (o limite é 34).
- **CGRAM:**
  - 0-15: texto do BG3 (4 paletas de 3 cores);
  - 16-63: BG1 da fase (paletas 1-3), **intocado**;
  - 64-127: painel do BG2 (paletas 4-7 = 60 cores, sobra muito);
  - 128-255: as mesmas 8 paletas OBJ do menu atual.

  O Dante de cada roupa usa a paleta do ícone dela, então a cápsula não gasta paleta. No pós-jogo, as roupas apagadas usam a `ltr_dim`, o que libera as paletas 1 e 2 para `mae_ppal`/`pai_ppal`.
- **Janela (HDMA no `$2126/$2127`, modo 1):** W1 tem a forma chanfrada. A tabela fica na ROM: ~44 linhas com entrada própria nos chanfros e um bloco no meio, ~140 bytes. Máscaras: **BG1 escondido dentro** de W1; **BG2, BG3 e OBJ escondidos fora** (W1 invertido). Isso deixa a fase nas bordas e faz o wipe revelar tudo junto.
- **Escurecer:** o mesmo de A, mas só BG1 + fundo (`CGADSUB = 0xE1`). Com o BG2 virando painel, o céu das margens fica azul-marinho chapado, o que deixa a cena ainda mais noir (está assim no mockup). Scanline por HDMA no `COLDATA` (ROM, ~450 B).
- **Do mapa:** o `menu_run(0)` chamado na escolha de fases usa o mesmo código com o BG1 desligado (fundo marinho liso). Uma só tela para os dois lugares.
- **ROM:** kit do painel ≤ 8 KB + mapa do painel 1,8 KB (+ ~0,5 KB de diferenças do pós-jogo) + fonte 2bpp 1 KB + mini-ícones 768 B + poderes 640 B + tabelas HDMA ~1 KB ≈ **13 KB: cabe nas sobras dos bancos atuais e, no pior caso, +1 banco (113)**.

---

## 3. Animação de abrir/fechar e cursor (vale para A e C; o B só usa o fade)

![abrir](menu/animacao_C_abrir.png)

Abrir, a 60 Hz (~0,22 s, curto para criança não achar que travou):

| Quadros | Efeito | Como |
|---|---|---|
| Q1-4 | **glitch**: 3-4 faixas da fase deslizam com tom magenta | HDMA no `BG1HOFS` (`$210D`, modo 2), tabela de ~8 entradas na RAM sorteada a cada quadro; tom pelo mesmo HDMA do `COLDATA`. Opcional: 1 quadro de mosaico (`$2106`, já usado no jogo) |
| Q5-8 | **escurece** em 4 passos | sobe a cor fixa 0 → 6 (só 2 escritas por quadro) |
| Q1-8 | **upload invisível** | esconde os sprites da fase no Q1 e manda ~2,5 KB por VBlank: OBJ 4,6 KB, BG3 2 KB, kit 8 KB, paletas. A janela está fechada, então nada aparece pela metade. **Sem tela preta** |
| Q9-10 | **faixa** de 16 linhas no meio, com fio magenta em cima e ciano embaixo | troca o mapa do BG2 (2 KB) e liga a janela num retângulo de 3 entradas (RAM) |
| Q11-12 | **abre** para cima e para baixo | só muda 2 números da tabela da janela |
| Q13 | troca para a tabela chanfrada da ROM | pronto + `SFX_BIPE` |

**Fechar:** a janela fecha até virar uma linha (4 quadros), entra 1 quadro de glitch e o `stage_video()` de hoje roda (tela apagada ~2-3 quadros + `FADE_IN`). Na 1ª versão, usar o `stage_video` sem mexer, porque ele já é testado. Depois dá para trocar por um "restaura só o que o menu sujou" (~19 KB em 4 VBlanks, sem tela preta).

**Cursor:**
- **Faixa magenta** do item escolhido: no C é a paleta do trecho do mapa do BG2 (reescreve 2 linhas de mapa, 128 B, ao mover); no A é a paleta 1 do BG3.
- **Brilho:** a cor da borda da faixa cicla magenta → rosa → branco → rosa a cada 4 quadros (1 cor = 2 bytes de CGRAM por VBlank).
- **Dante na cápsula:** troca de quadro e paleta ao mover (1152 + 32 B). Pode alternar IDLE0/IDLE1 a cada 15 quadros, como respiração. O `bob[]` que já existe sobe e desce o mini-ícone escolhido 1-2 px.
- **Roupa não ganha:** ao apertar A, sai `SFX_DANO` e a linha treme 2 px por 6 quadros (HDMA no `BG2HOFS` só nessas linhas, ou mudando o mapa).
- **Navegação:** cima/baixo na lista (para a tela de armas, vertical é mais natural que o esquerda/direita de hoje). Cima no 1º item vai para VOLTAR AO MAPA, se existir. No pós-jogo, esquerda/direita na cápsula troca quem joga. A/START veste, B volta, como hoje.

CPU: tudo isso é tabela de HDMA + 1 cor por quadro + DMAs pequenos. O laço do menu pode até rodar a 60 Hz, porque a fase está parada.

---

## 4. Recomendação: **C (Dossiê Neon)**

1. **Mantém a fase congelada atrás**, que é o diferencial pedido e a assinatura do Katana Zero. O B perde isso, e no A a fase só aparece por um visor.
2. **É o único com arte de verdade sem estourar nada.** O BG2 4bpp dá 15 cores por paleta (o BG3 do A dá 3) e cabe num kit de ≤ 256 tiles na região das tabelas de OBJ, que o `stage_video` já sabe restaurar. Nenhum byte da área da fase é tocado.
3. **Barato:** ~13 KB de ROM (0 ou 1 banco a mais), contra +2 bancos do B. A CPU fica parada: o efeito todo é HDMA.
4. **Usa o que o jogo já tem:** os quadros do Dante em cada roupa viram a cápsula do MMX (a criança vê a roupa antes de vestir), os ícones 32x32 viram mini-ícones no build, letras, coração, `ltr_dim`, `mae/pai_icon`, fonte. Arte nova só para o kit do painel e os 5 poderes.
5. **Uma tela só** para a fase e para o mapa.

**Custos e riscos de C:**
- É mais delicado que o menu de hoje: janela, 3 canais HDMA, a VRAM dividida entre BG3 e OBJ, o upload em vários quadros.
- Precisa de testes nos três lugares: fase normal, luta de chefe (tabela 2 em uso) e fase 8 (paletas especiais).
- Se faltar tempo, o **A é o plano B natural**: o mesmo esqueleto (janela + HDMA + fase escurecida) sem a arte do BG2. Dá para fazer o A primeiro e "vestir" com o kit do C depois.

**Ordem sugerida para o Claude Code implementar:**
1. Kit e fonte 2bpp no `build_snes.py`. A fonte é só remapear `font4`: tinta 1→3, sombra 2→1. Junto vão os mini-ícones e as tabelas HDMA.
2. `menu_open()`: escurece, faz o upload em quadros e liga a janela.
3. Novo `menu_run` com cima/baixo, a cápsula e a descrição. Os textos curtos (≤ 25 caracteres) vão numa tabela, como o `of_name`.
4. Fechar com o `stage_video()`.
5. Testar com bot: abrir/fechar 50x em cada fase, na luta de cada chefe e com 0/6 roupas. Conferir o `port_vsave` (abrir logo depois de uma fala) e as roupas no pós-jogo.

---

## 5. Prompts para o Nano Banana

**Imagens a anexar (nesta ordem):**
1. `oheroz-snes/ref/mood.jpg`: só estilo e cor (é a "primeira imagem" do bloco STYLE);
2. `revisao/menu/mockup_C_dossie_neon_3x.png` (ou `mockup_B_fita_vhs_3x.png` no prompt 3): **só como guia de layout**, porque os prompts dizem para não copiar o texto nem os ícones dele.

Todos pedem pixels grandes (cada pixel do SNES = um bloco 4x4) para o conversor reduzir 4x sem borrar. Também pedem fundo magenta chapado para recortar (o prompt 3 é a exceção, porque é tela cheia). O conversor quantiza para as paletas descritas na seção 2.

### Prompt 1 — Kit do painel do menu (C; também serve para "vestir" o A)
> Pixel art UI kit sheet for a retro 16-bit console pause menu, on a flat solid magenta #FF00FF background (no shadows on the background, nothing else magenta in the art). Canvas 1024x768 (4:3). Every art pixel must be a crisp 4x4 block, so the sheet reads as 256x192 real pixels. Separate the pieces by at least 8 real pixels of magenta. Pieces, each drawn empty with no text and no icons inside:
> (1) a large panel 228x198 real pixels with the top-left and bottom-right corners cut at 45 degrees (22 px chamfer), a 2 px neon magenta edge on the left and top, a 2 px neon cyan edge on the right and bottom, small dotted tick marks along the top and bottom edges, and an interior of near-black navy with a thin regular diagonal hatch line exactly every 8 pixels;
> (2) a character capsule frame 78x76 with cut corners, cyan rim, thin vertical light bars inside like a sci-fi charging pod, and a glowing cyan floor line near the bottom;
> (3) a wide text box 214x30 with cut corners, dark navy fill and a thin muted blue rim;
> (4) a small header tab 118x13 with cut corners;
> (5) a selection bar 128x18: dark magenta fill with a brighter 2 px magenta stripe on its left end;
> (6) an empty horizontal energy bar 102x5 with a dark frame.
> Use at most 12 colors in total: black, 3 navy blues, 2 magentas, 2 cyans, 1 pink, white, 2 grays. Flat colors only, keep large areas plain, and repeat the same patterns so the pieces tile on an 8 px grid.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

### Prompt 2 — Ícones dos 5 poderes (16x16)
> Five tiny pixel art power-up icons for a 16-bit console game menu, in one row on a flat solid magenta #FF00FF background. Canvas 1280x256 (5:1), five equal square cells of 256x256. Each icon is exactly 16x16 real pixels, drawn as crisp 4x4 blocks (64x64 on the canvas) and centered in its cell, with a 1 px dark outline. Left to right: (1) "Six Seven" aura power: the number 67 with small golden aura flames above it; (2) Dash: a sneaker with cyan speed lines behind it; (3) Double jump: two stacked upward chevrons with a small burst under them; (4) Head stomp: a sneaker sole coming down onto a round enemy head, with a small bounce star; (5) Ground pound: a big down arrow hitting the ground with two shockwave arcs going left and right. Read clearly at 16x16, bold silhouettes, no text except the 67. Use only these colors: #000000, #F8F8F8, #F8E860, #F89030, #905830, #502818, #3050C0, #A0C0F0, #48C050, #187030, #E83038, #F8F0C0, #281828, #A82030, #F89090, #9098A8 (the game's item palette).
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

### Prompt 3 — Fundo de tela cheia (só se escolher o B)
> Full-screen pixel art background for a 16-bit console pause menu screen, canvas 1024x896 (8:7), every art pixel a crisp 4x4 block (256x224 real pixels). Exception to the magenta rule: this is a full-bleed screen, so no magenta. A night city skyline silhouette in deep navy and black with a few magenta and cyan neon signs, under faint horizontal scanlines, behind empty UI frames laid out like the second attached image: a tall panel on the left (92x128 px) with a portrait window and a thin vertical life gauge slot, six small cards in a 3x2 grid on the right (44x48 px each), a thin strip below the cards, a wide text box along the bottom, and a pill-shaped tab at the top right. A thick neon magenta line runs across the screen under the top 26 px. No text, no icons and no characters inside the frames. At most 90 colors, big flat areas, and repeated frame pieces so the image has few unique 8x8 tiles.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

### Prompt 4 — Detalhes: cursor, botões e o título "PAUSA"
> Small pixel art UI details sheet for a 16-bit console menu on a flat solid magenta #FF00FF background. Canvas 1024x256 (4:1), every art pixel a crisp 4x4 block (256x64 real pixels), pieces separated by 8 real pixels of magenta: (1) one 8x8 cursor corner bracket in white and pink (it will be mirrored for the other corners); (2) a 10x10 round SNES-style controller button in blue with a white letter X, and another in green with a white letter Y; (3) the word PAUSA in bold blocky capital letters, 80x16 px, white, with a VHS color-split effect (a cyan copy shifted 2 px left and a magenta copy shifted 2 px right) and one thin horizontal glitch slice cut through it; (4) a small left arrow and a right arrow, 8x8, in magenta. Max 8 colors.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

**Não precisa de arte nova:** os ícones das roupas, o Dante em cada roupa, as letras, o coração, o "?", a mãe e o pai, os retratos e a fonte. Os mini-ícones 16x16 saem dos 32x32 no build.

---

## 6. Resumo (10 linhas)

1. Três mockups 256x224 (+3x) em `revisao/menu/`, feitos com os assets reais decodificados dos `.bin` (ícones, Dante em cada roupa, letras, coração, retratos, fonte, fase 1).
2. **A "Terminal"**: Modo 1 com a fase congelada, painel só no BG3 2bpp, lista de armas estilo MMX + visor com a fase. ~3 KB, 0 bancos.
3. **B "Fita VHS"**: Modo 3 com imagem cheia nova, retrato + cartas 3x2. É a mais rica, mas a fase some e custa +2 bancos.
4. **C "Dossiê Neon"** (recomendado): fase congelada e escurecida + painel 4bpp no BG2 + texto no BG3 + cápsula com o Dante na roupa escolhida. ~13 KB, 0-1 banco.
5. O menu não pode tocar `0x2200-0x7BFF` (fase cheia). Pode usar as duas tabelas de OBJ e os mapas do BG2/BG3, que o `stage_video()` já restaura.
6. O BG1 das fases usa as paletas 1-3 (o `CLAUDE.md` diz 1-2). O painel do C fica nas 4-7 e o texto em 0-15.
7. Sem soma de cor no OBJ durante o menu, as 8 paletas OBJ ficam opacas. O `stage_video` devolve o `0x50`.
8. Efeitos só por HDMA (canais 5-7): janela chanfrada com wipe, scanline no `COLDATA`, glitch no `BG1HOFS`. Upload em 8 quadros sem tela preta e brilho do cursor por troca de 1 cor.
9. Regras: nunca abrir com caixa de fala aberta (`port_vsave`); os sprites da fase somem no fundo; testar na luta de chefe e na fase 8.
10. Quatro prompts prontos para o Nano Banana (kit do painel, 5 poderes, fundo do B, cursor/botões/PAUSA), anexando `ref/mood.jpg` como estilo e o mockup como guia de layout.
