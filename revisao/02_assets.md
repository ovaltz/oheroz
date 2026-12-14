# 02 — Revisão de recorte e conversão dos assets (oHeroz SNES)

Data: 29/10/2026. Revisor: Claude (só leitura; nada do jogo foi alterado).

**Base da revisão.** Os quadros foram decodificados direto de `oheroz-snes/gfx/*.bin` (4bpp SNES + paletas `*_pal.bin`), ou seja, é o que está na ROM hoje. Os scripts ficam em `revisao/assets/_scripts/` (`snesdec.py`, `dante.py`, `parents.py`, `bosses.py`, `stages.py`, `misc.py`) e podem ser rodados de novo.

Para medir as caixas de recorte, o `build_snes.py` foi rodado **numa cópia em pasta temporária** (tools copiado, `ref/` ligado por junção, saídas em `gfx/` da cópia). O `gfx/` do jogo não foi tocado. Durante essa rodada, `cut_clip` e `cut_boxes` foram instrumentados para registrar cada caixa usada: foram 545 chamadas em 97 folhas.

**Aviso.** Na cópia, `dante.bin`, `dante_x.bin`, `obj.bin` e as `obj_pal*` saíram diferentes do `gfx/` atual (23 de 407 arquivos). O mais provável é a correção da rasteira que o agente principal está fazendo em `build_snes.py`: o tools foi copiado no meio dela. As prévias do Dante abaixo mostram o `gfx/` **antes** dessa correção.

Legenda das pastas de evidência (todas em `revisao/assets/`):
- `dante/`: contato por roupa (`*_contato.png`, fundo xadrez com linhas de pé e centro; `*_magenta.png`), a mesma pose em todas as roupas (`pose_*_todas.png`), cores de fundo destacadas (`*_cores_fundo.png`), cabeça dos pais (`mae_/pai_cabeca_cortada.png`) e `metricas.json`.
- `chefes/`: contato de cada `et_*` e `valtz*`, mais `metricas.json`.
- `inimigos/`: folhas `obj2_*` (128x128) nas paletas 1, 2 e 3.
- `retratos/portraits.png` e `itens_icones/` (ícones do HUD, prêmios, `obj.bin`).
- `recorte_caixas/`: cada folha original com as caixas em amarelo, as exclusões em laranja, os pedaços de outra pose em vermelho e os cortes retos em ciano; mais `casos.json` (566 casos com caixa, chamador, tamanho estimado em pixels de jogo e sugestão).
- `cenarios/`: `faseX_completa.png` (BG2 com parallax aproximado atrás do BG1) e `emenda_bg2X.png` (emenda do fundo).

---

## Lista priorizada (o que mais aparece na tela primeiro)

### 1. Emenda do parallax do BG2: aparece o tempo todo nas fases que rolam  ★★★★★
- **Evidência:** `cenarios/emenda_bg2_3.png` (a Praia é o pior caso: prédios grudados nas árvores), `emenda_bg2.png` (Cidade), `emenda_bg2_2.png`, `_6.png`, `_6b.png`, `_8c.png`, `_8d.png`.
- **Como é montado:**
  - Cada `stageN.build_sky` recorta a arte e redimensiona para **256 px de largura** (ex.: `stage3.py:144-147`, `stage4.py:146`, `stage5.py:143`, `stage6.py:169`, `stage8.py:147`).
  - `build_snes.py:1466-1467` grava o `sky_map` com **32x32 tiles**, e o BG2 repete a cada 256 px.
  - O `main.c` rola com `bg2_x = (cam_x * 9) >> 7` (`main.c:840`, `3871`, `4838`). Com a câmera indo até 1536, o `bg2_x` chega a **108 px**.
- **Por que aparece sempre:** a tela tem 256 px, a mesma largura da imagem. Qualquer `bg2_x > 0` mostra a coluna 255 encostada na coluna 0, na posição de tela `x = 256 - bg2_x`. A emenda entra pela direita assim que a câmera anda e chega a 108 px da borda no fim da área. Por isso **reduzir a velocidade não esconde a emenda**, só a empurra para a borda direita.
- **Medida:** salto de cor na emenda comparado com o salto médio entre colunas vizinhas.

  | Área | Razão | Gravidade |
  |---|---|---|
  | Cidade | 3,7x | visível |
  | Escola (3 áreas) | 3,1x | visível |
  | Praia | 4,8x | pior caso |
  | Shopping | 1,2x | discreta: a arte já é muito "riscada" |
  | Parque e trilha | 2,2x | visível |
  | Minecraft superfície | 5,8x | pior caso |
  | Caverna | 2,9x | visível |
  | Espaço superfície / base | 1,1x / 2,4x | as estrelas já repetem |
  | Matrix 8a / 8b / 8c / 8d / 8e | 2,9x / 1,9x / 5,3x / 4,5x / 1,9x | 8c e 8d são piores casos |

  As arenas e salas (`_q`, `_l`, `8s`, `8v`, `8x`) usam `s_bgfix` (`main.c:4506-4512`) e não rolam, então não têm problema.
- **Opções avaliadas:**
  - (a) **Diminuir a velocidade:** não resolve, pela razão acima.
  - (b) **Mapa de 64x32 (512 px) com arte de 364 px:** a emenda nunca entraria na tela. Mas exige refazer a VRAM: o BG2 em 0x7800 encosta no mapa de 0x7C00, e um mapa de 64 colunas precisa de 0x800 words. Também custa cerca de 40% a mais de tiles no fundo, que já usa 250-670 tiles por área. **Não recomendo.**
  - (c) **Espelhar a imagem inteira** (128 px + o espelho deles): custo zero de tiles, porque o `dedupe_tiles` já reconhece o flip H (`build_snes.py:865-888`). Mas letreiros e a escola ficariam invertidos e a simetria fica óbvia.
  - (d) **Deixar o fundo "dar a volta" sem emenda no build** (recomendado):
    - Criar uma função `seam_wrap(rgb, w=24)` que cada `build_sky` chama **antes** do `quantize_tiles`.
    - Ela troca as últimas `w` colunas por uma mistura das próprias colunas com o espelho das primeiras colunas, com peso que vai de 0 a 1. Assim a coluna 255 fica quase igual à coluna 0.
    - Nas faixas lisas de céu isso não custa nada. Nas silhuetas custa no máximo 3 colunas de tiles x 22 linhas (cerca de 66 tiles; na prática bem menos), e deve caber na sobra de VRAM (a área 8a, por exemplo, tem cerca de 0xF70 words livres entre o fim do BG1 e o BG2). Confirmar área por área no log do build: o `assert` do `build_stage_bg` avisa se estourar.
    - Junto, escolher o `x0` do recorte da arte num ponto em que a esquerda e a direita já combinem. Por exemplo, na Praia começar o recorte na faixa de areia e mar, não nos prédios. Sugestão: procurar o `x0` que minimiza `|col[x0] - col[x0+255]|`.
- **Minha escolha:** (d). Não mexe em VRAM nem em `main.c`, custa poucos tiles e resolve todas as fases com uma função só. No Espaço (`stage7.star_sky`) não precisa, porque o bloco de 64x64 já repete sem emenda.

### 2. Halo magenta e verde do fundo dentro do Dante  ★★★★★
- **Evidência:**
  - Pirata: `dante/dante_pi_cores_fundo.png` (pixel magenta entre as pernas no IDLE0/IDLE1, presente em todo quadro parado; magenta no pé do KICK1; magenta e verde no braço do MED).
  - Mega Man: `dante/dante_mm_cores_fundo.png` (verde (96,176,80) no rosto e no braço do MED e da SWEEP0; roxo nos pés).
  - Loiro: `dante/dante_ssj_cores_fundo.png` (pontas magenta no cabelo loiro).
- **Medida** (pixels em todos os quadros; slots são índices da paleta de 15 cores):

  | Roupa | Cores de fundo na paleta | Pixels |
  |---|---|---|
  | Normal (`obj_pal` 0) | idx 6 (160,16,160), 7 (64,184,64; **0 px, slot vazio**), 10 (88,8,88), 14 (0,40,0) | 2 + 0 + 9 + 29 = 40 |
  | Pirata | idx 5 (184,24,184) + 9 | 71 |
  | Mega Man | idx 6 + 7 (verde) + 13 | 808 |
  | Dragon Ball | idx 4 + 8 | 43 |
  | Loiro | idx 7 + 13 | 213 |
  | Chapolin | 5 + 9 + 14 | 26 |

  Na roupa normal são **4 cores de 15 gastas com o fundo**. No Treinador, o verde (idx 9) é a luva, de verdade.
- **Causa:**
  - O recorte por limiar (`sheets.py:205-207`, `|a - bg| > 110`) mantém a franja de JPEG misturada com o fundo. A "ilha" de fundo presa entre as pernas também passa, porque nada preenche buraco fechado.
  - Depois, `R.source_palette` (`ref_sprites.py:113`) dá cor própria a essa franja.
  - `drop_bg_colors` (`build_snes.py:136-142`) só zera os pixels **verdes**, e só **depois** da paleta pronta: o slot continua gasto, e o magenta não é tratado.
  - As roupas (`stage1.sprite_set`, `stage1.py:60-71`) nem chamam `drop_bg_colors`.
- **Correção:**
  - Antes de `source_palette`, tirar do alfa os pixels com cara de fundo: `(r>150 & b>150 & g<100)` para magenta, `(g>r+40 & g>b+40)` para verde, e as variantes escuras (roxo e verde-escuro com `max(r,b) > 2*g`, ou o contrário).
  - Ou "despill" na borda: na faixa de 2 px da silhueta, limitar `g <= max(r,b)` e `min(r,b) <= g + 20`.
  - Aplicar em `sprite_set` e em `build_dante`. Isso libera de 2 a 4 cores por roupa para o sombreado.

### 3. Pedaços de pose vizinha e cortes retos nas folhas recortadas por caixa  ★★★★
Medido na máscara da folha original, com o mesmo limiar e a mesma abertura do recorte. Lista completa em `recorte_caixas/casos.json`.

Os tipos de caso:
- **Pedaço de outra pose:** a parte pertence a um componente cuja maior parte está noutra caixa.
- **Ilha solta:** um componente pequeno separado do corpo (quase sempre faísca ou poeira do efeito).
- **Corte reto:** a silhueta do próprio corpo encosta na borda da caixa e continua do lado de fora.

"px jogo" é uma estimativa: pixels da folha multiplicados pela escala ao quadrado (corte: pixels que passam multiplicados pela escala).

**Causa geral no código:**
- `SH.cut_clip` (`sheets.py:203-222`) guarda **todo** componente com 150 px ou mais dentro da caixa, venha de onde vier.
- `SH.cut_boxes` (`sheets.py:225-250`) corta reto na borda da caixa.
- `SH.vote` (`sheets.py:68-73`) **descarta sem aviso** o que passa do quadro WxH.

**Melhoria sugerida no `cut_clip`:**
1. Rotular a máscara da folha **inteira** e, em cada caixa, descartar componentes cujo maior pedaço esteja noutra caixa da mesma folha.
2. Avisar (`print`) quando um componente do corpo encosta na borda e continua fora.
3. Em `vote`, contar os pixels que caem fora do quadro e avisar.

Os casos mais visíveis (personagens jogáveis primeiro). A rasteira do `dante_chutes` ficou de fora, porque já está em correção:

| Folha (`ref/...`) | Quadro / caixa atual | Problema | px jogo | Correção sugerida |
|---|---|---|---|---|
| `f9/ssj_base.jpg` | JAB `(880,470,1085,748)` (`outfits.py:351`) | o Kamehameha entra pela esquerda e é cortado reto (397 px de raio passam da caixa) | ~70 | recortar com `drop=SH.cyan_px` (só o corpo; o raio já sai do `db_fx`), ou exclusão `(880,470,960,700)` |
| `f9/ssj_base.jpg` | BIG `(245,445,420,750)` | toco do raio cortado na direita (97 px passam) | ~15 | o mesmo: tirar o efeito ciano, ou `x1 420 -> 400` com exclusão do raio |
| `f9/ssj_base.jpg` | DANCE/AURA `(1130,430,1350,752)` | chama da aura cortada no topo (56 px) e à esquerda (43 px); no jogo é T28 (cabelo e aura "chapados" no topo) | ~8 | `y0 430 -> 371`, `x0 1130 -> 1084`, e reduzir a escala desse quadro (ele já encosta no topo do 48x48) |
| `f5/roupa_dragonball.jpg` | MED `(241,446,412,753)` | raio de ki cortado reto na direita (103 px) | ~11 | `drop=SH.cyan_px` nesse quadro |
| `f5/roupa_dragonball.jpg` | BIG `(477,446,650,753)` | pedaço vermelho do raio do MED à esquerda (1358 px na folha); raio cortado na direita | ~33 + ~39 | exclusão `(474,563,518,641)` + `drop=SH.cyan_px` |
| `f5/roupa_dragonball.jpg` | DANCE `(1105,369,1349,754)` | 4 ilhas soltas (chamas vermelhas) | 3-10 cada | exclusões `(1317,587,1345,648)`, `(1250,387,1269,429)`, `(1110,495,1129,540)`, `(1108,601,1129,630)` |
| `f4/roupa_megaman.jpg` | caixas `(470,463,722,768)`, `(884,493,1168,768)` e `(1143,462,1350,768)` (`outfits.py:191`) | pedaço do jato de água vizinho na borda: `(701,667,722,724)`, `(1147,526,1168,601)`, `(1143,581,1160,689)` | 25 / 22 / 31 | `x1 722 -> 699`; exclusão `(1144,523,1171,604)`; `x0 1143 -> 1162` |
| `f4/roupa_megaman.jpg` | `(884,493,1168,768)` | 5 gotas soltas do jato | 5-9 cada | `drop` para o azul do jato, ou exclusões (em `casos.json`) |
| `lote2/org/pirata_extra_b.jpg` | AIRK `(642,105,905,408)`, BIG `(858,210,1138,545)`, AURA0 `(1118,130,1350,545)` (`outfits.py:103-110`) | as três poses estão **grudadas** (um só componente na máscara): cortes retos de 30-60 px de jogo nas bordas de cada caixa | 30-60 | cortar pelo vale entre as poses (como `split_wide`) ou exclusões manuais; o vale fica perto de x≈905-1000 e x≈1112-1135 (ver `recorte_caixas/lote2_org_pirata_extra_b.png`) |
| `lote2/org/pirata_extra_b.jpg` | SWEEP1 `(488,215,706,545,(680,110,720,400))` | pedaço de outra pose no topo `(645,215,680,236)` | ~14 | ampliar a exclusão para `(642,110,720,400)` |
| `lote2/org/pirata_extra_b.jpg` | SWEEP0 `(262,255,495,545)` | pedaço na direita `(483,487,495,533)` | ~11 | `x1 495 -> 481` |
| `lote2/org/roupa_onepiece.jpg` | MED `(300,430,645,768)` | 4 ilhas (faíscas do soco esticado) | 3-17 | exclusões `(571,516,620,561)`, `(496,541,584,567)`, `(577,622,624,664)` |
| `lote2/org/roupa_onepiece.jpg` | RUN2 `(595,10,780,300)` | pedaço do RUN3 na direita `(770,223,780,259)` | ~8 | `x1 780 -> 768` |
| `lote2/org/dante_combate_b.jpg` | BIG `(470,200,700,560)` (`build_snes.py:172`) | 3 ilhas (resto do efeito depois do `cyan_px`): `(657,344,683,384)`, `(625,390,654,423)`, `(641,422,693,444)`. São os pontinhos soltos do BIG em `dante/dante_contato.png` | 5-17 | exclusões nessas áreas, ou subir o `min_px` desta caixa para ~1200 |
| `lote2/org/dante_combate_b.jpg` | DASH `(720,240,950,560)` | ilha `(720,318,754,429)`: as "linhas de vento" soltas atrás do DASH (`dante_contato.png`, 6 pixels soltos) | ~12 | `x0 720 -> 757` |
| `lote2/org/dante_derrotado_a.jpg` | DIZZY `(690,360,910,560)` | estrelinhas `(823,389,859,418)` e `(770,389,790,408)` viram ilhas sem contorno | 36-74 | é efeito proposital: aceitar, ou desenhar as estrelas à mão |
| `f2/boss67_extra_b.jpg` | B_DANCE1 `(240,190,478,550)` (`stage2.py:168`) | pedaço do B_DANCE0 na esquerda `(240,255,252,299)` | ~7 | `x0 240 -> 254` |
| `f8/mae_luta_a.jpg` | `(574,446,786,620)` e `(336,416,586,756)` (`stage8.py:574/585`) | poses grudadas; 3 ilhas grandes `(574,451,618,479)`, `(649,454,671,473)`, `(744,472,768,503)` (cabelo e mão da pose vizinha); corte reto na direita da `(336,…)` | 26-52 | exclusões nessas 3 áreas e, na `(336,416,586,756)`, exclusão `(549,445,589,469)` |
| `f8/mae_poses.jpg` | ícone `(60,40,210,210)` (`stage8.py:653`) | corte reto na base, de propósito (ícone de rosto) | — | ok (busto) |
| `f8/mae_luta_d.jpg` | `(640,400,1010,760)` | ilha na direita `(988,701,1010,736)` | ~19 | `x1 1010 -> 986` |
| `f8/pos_67.jpg` | as 4 caixas `(466…1376, 130, …, 565)` | as 4 poses formam **um componente só** (grudadas): cada borda corta reto 30-65 px de jogo | 30-65 | cortar pelo vale de pixels entre elas (`split_wide`) em vez de caixas fixas |
| `f8/pos_67_extra.jpg` | `(456,150,702,560)` | ilha grande `(630,447,697,530)` (a bola?) e 3 pedaços do vizinho | ~75 | exclusão `(627,444,700,533)` se não for a bola; `x1 702 -> 691` |
| `f8/pos_skibidi.jpg` / `f6/skibidi.jpg` | todas | poses grudadas; os pedaços do vizinho na direita e na esquerda (`(1100,250,1177,422)`, `(2240,692,2323,746)`, `(2189,979,2240,1062)`) entram no quadro 96x96 | 40-490 | exclusões listadas em `casos.json`; ver `recorte_caixas/f6_skibidi.png` e `f8_pos_skibidi.png` |
| `f8/virus_a.jpg` / `f8/virus_b.jpg` | VX_SUMMON `(1040,336,1366,712)` etc. | pedaço de outra pose `(1040,336,1153,608)` (~1000 px de jogo, um braço inteiro do vizinho) e muitas partículas | até 1000 | exclusão `(1037,333,1156,611)` |
| `f8/pos_bluey_a/b.jpg` | `(920,100,1316,545)`, `(230,60,600,500)`, `(440,230,780,545)` | pedaços do quadro vizinho `(920,140,1042,362)`, `(453,279,600,500)`, `(440,230,594,314)` | 230-320 | exclusões nessas áreas |
| `f3/bluey_ataques_b.jpg` | `(448,228,772,545)` (`stage3.py:283`) | pedaço `(448,228,594,313)` da pose de cima | ~270 | exclusão `(445,225,597,316)` |
| `f5/trex_b.jpg` | `(1660,500,2290,1060)` e `(2100,740,2745,1060)` | pedaços do T-Rex vizinho `(2110,830,2290,1049)` e `(2100,740,2242,821)` | 330-400 | exclusões ou `x1 2290 -> 2107` |
| `f5/raptor.jpg` / `f8/pos_raptor.jpg` / `f5/ptero.jpg` / `f8/pos_ptero.jpg` | quase todas | rabo e asa cortados reto nas duas bordas (35-80 px) **e** o rabo do vizinho entra na borda oposta: o raptor tem "rabo duplo"/toco | 40-170 | aumentar o espaço: cortar por vale, ou caixas com exclusão do rabo do vizinho (ver `recorte_caixas/f5_raptor.png`) |
| `f5/triciclo_b.jpg` | `(241,…,472)`, `(466,…,696)`, `(912,…,1140)`, `(1136,…,1371)` | poses do triciclo grudadas duas a duas e ilhas (fumaça) | 40-70 | exclusões `(661,282,699,337)`, `(1315,268,1366,342)` |
| `f8/pos_minion.jpg`, `pos_esqueleto`, `pos_tubarao_caranguejo_a`, `pos_ballerina_carrinho`, `pos_bomba` | várias | poses grudadas; pedaços do vizinho de 30-190 px de jogo (`pos_bomba (880,280,907,458)`, `pos_esqueleto (1110,270,1165,450)`) | 30-190 | `pos_bomba x0 880 -> 909`; o resto está em `casos.json` |

As folhas de cenário (fachadas, prédios, props, silhuetas e água) também aparecem em `casos.json`. Ali o corte reto quase sempre é de propósito (base de prédio), então ficam com prioridade baixa.

### 4. Membros, chapéu e cabelo cortados na borda do quadro 48x48 (roupas)  ★★★★
O `vote` descarta o que sai do quadro (`sheets.py:68-73`). Fica escondido porque a escala é escolhida pela pose parada (`outfits.py:124`, `sc = 46/altura do IDLE0`), e as poses abertas não cabem. O contorno é refeito depois (`R.outline`), então a borda cortada ganha contorno e parece de propósito.

| Roupa / quadro | Encosta em (px de silhueta na borda) | Evidência |
|---|---|---|
| Pirata MED | esquerda 22, direita 10, topo 17 (chapéu e soco esticado cortados) | `dante/dante_pi_contato.png` |
| Pirata KICK1 | esquerda 5, direita 11, topo 24 (chapéu e pé) | idem |
| Pirata JAB / DANCE | topo 17 / 27 (chapéu e punho) | idem |
| Pirata AURA0-5 | topo 11 | idem |
| Dragon Ball AURA0-5 e DANCE | topo 29 (chama da aura chapada) | `dante/dante_db_contato.png` |
| Dragon Ball JAB / MED / BIG | topo 17-18 (black power achatado) | idem |
| Loiro AURA / DANCE | topo 28; KICK0/KICK1 topo 15 | `dante/dante_ssj_contato.png` |
| Mega Man KICK0 / KICK1 / JUMP / FLIP | topo 13 / 8 / 7 / 7 | `dante/dante_mm_contato.png` |
| Treinador DANCE | topo 17; AURA topo 9 | `dante/dante_tr_contato.png` |
| Dante normal JUMP | topo 15 (a mão do pulo) | `dante/dante_contato.png` |

**Correção:**
- Em `sprite_set` e `build_dante`, calcular por quadro uma escala máxima que caiba: `min(sc, (DW-1)/h, (DW-1)/w)`. Para as poses de ataque, é melhor ancorar pelo pé (`'foot'`) e deixar o braço esticado passar só para o lado da frente.
- Ou trocar a escala só dessas poses (como já é feito com o `0.89` do `PX`, `outfits.py:125`).
- Nos quadros das roupas, a diferença de altura vista em `dante/pose_*_todas.png` (DB JAB/MED/BIG maiores que o IDLE) vem da mesma escala única aplicada a folhas de tamanhos diferentes.

### 5. Cabeça da mãe e do pai cortada na caixa 32x16  ★★★
- **Evidência:** `dante/mae_cabeca_cortada.png`.
  - RUN2: o rosto e o nariz são cortados por uma linha vertical em x=40.
  - FLIP: a mão.
  - BIG: a mão com o chinelo.
  - KICK0: o cabelo em x=8.
- Pai: JUMP (13 px na direita), HURT, KICK0. O próprio build avisa: "pixels cortados fora da cabeça: mãe 20, pai 35".
- **Causa:** `build_snes.py:1848`, `kfr[n][0:16, 8:40]`. Só a faixa central de 32 px das 16 linhas de cima vai para a ROM, e o que sobra nas laterais some.
- **Correção:**
  - Deslocar a janela da cabeça por quadro: guardar um `hx` (0 a 16) por pose em `gen.h` e posicionar o OBJ 32x16 com esse deslocamento.
  - Ou encolher só esses 7 quadros até caberem.
  - Ou usar 48x16 (3 OBJ de 16x16) na linha de cima.

### 6. Retratos das caixas de fala com franja verde  ★★★
- **Evidência:** `retratos/portraits.png`. Cada retrato do Dante, do pai e da mãe gasta **2 a 3 das 15 cores** com tons verde-escuros, de (0,16,0) a (16,56,16), em cerca de 50-110 pixels da borda do cabelo e do ombro. Dá para ver um contorno esverdeado sobre o azul da caixa.
- **Causa:** `dialog.py:211-228` (`portrait_img`) reduz com `Image.BOX`, usa `A > 0.5` e desfaz a pré-multiplicação. A franja de JPEG do fundo verde entra, e `quantize_portrait` (`dialog.py:231`) dá cor própria a ela.
- **Correção:**
  - Erodir o alfa em 1-2 px antes da redução, ou aplicar o mesmo despill do item 2.
  - Ou trocar as cores com `g > max(r,b)+12` e `max < 70` pela cor de contorno.

### 7. Quadros repetidos por fallback (animação "parada")  ★★
Quadros idênticos detectados (lista completa em `dante/metricas.json` e `chefes/metricas.json`):
- **Roupas:**
  - `AURA0-5` iguais em pirata, Mega Man, Dragon Ball, loiro, Chapolin, mãe e pai.
  - `DANCE == AURA` em Mega Man, Dragon Ball, loiro e Chapolin.
  - `HURT == KNOCK == KO == DIZZY` em todas as roupas: no KO a roupa especial aparece **em pé** machucada, em vez de deitada.
  - `RUN1 == RUN3` no Mega Man (corrida de 3 quadros).
  - `JAB == DASH` no loiro.
- **Pais:** `SLIDE == SWEEP0 == SWEEP1`, `KICK1 == AIRK`.
- **Chefes:**
  - Bluey normal: LAUGH, POUNCE, DIG, MOUND e BURST são cópia do IDLE. É de propósito se a forma normal não usa essas poses.
  - Sahur a pé possuído: W0 == IDLE e W1 == HURT == X (anda sem animar).
  - Shin: W1 == IDLE.
  - Sahur no avião: IDLE == JUMP, W0 == X.
- **Causa:** os `*_FALLBACK` de `outfits.py` (linhas 28, 112, 198, 285, 356, 394) e o `.get(n, frames['IDLE0'])` em `build_snes.py:1516-1570`.
- **Sugestão:** o KO deitado é o que mais chama atenção. Usar `KO` com o `HURT` girado 90° e apoiado no chão já melhora, sem arte nova.

### 8. Âncora do pé e centro horizontal pulando  ★★
- **Dante normal:** o pé fica sempre em y=47, ok. O centro do pé muda 6 px entre RUN1 (28,5) e RUN2 (22,5). É natural de corrida, mas como a âncora é a **cabeça** (`vote(anchor='head')`, `sheets.py:59-63`), o corpo balança para os lados.
- **Dragon Ball RUN3** (e o loiro, que deriva dele): centro do pé em 13,5 contra 28-30 nos outros 3 quadros. O pé de trás fica muito à esquerda, e o quadro dá um "tranco" no ciclo (`dante/dante_db_contato.png`).
- **Mãe:** RUN0 com centro em 38,5 e RUN3 em 7,5; DASH em 1,5 (`dante/dante_mae_contato.png`). A corrida dela é das mais instáveis.
- **Chefes:** o pé fica sempre na base (y=47, 63 ou 95). Os saltos de `cx` são de pose (bote, investida) e não parecem erro. A exceção é o T-Rex possuído TR_HURT, com o pé em y=58 (flutua 5 px; `chefes/et_5p_contato.png`).
- **Correção:**
  - Para os ciclos de corrida, ancorar o X pelo **quadril** (centro da faixa entre 55% e 70% da altura) em vez da cabeça.
  - Ou aplicar um `dx` por quadro, medido aqui: RUN3 do Dragon Ball +14 px.
  - TR_HURT: `anchor='foot'`.

### 9. Bordas cortadas nos chefes  ★★
- **Sahur a pé** (`et_7b`): o taco encosta na borda esquerda do quadro 64x64 em W0, W1, ATK e DEAD (largura de 63 px; `chefes/et_7b_contato.png`).
- **Shin:** SN_LUNGE e SN_DEAD encostam na borda esquerda (L6/L4).
- **oValtz:** VZ_JUMP encosta no topo (T6).
- **Bluey:** BL_ATK e BL_DEAD com 50-53 de largura cabem.
- **Correção:** diminuir 5-8% a escala dessas poses em `stage7.sahur()` e `stage4` (`SHIN` em `frames_box`).

### 10. Paletas com cores quase iguais  ★
- `et_8xa` (Vírus A) tem 10 pares de cores a no máximo 24 de distância (soma RGB). Na prática são umas 6 cores úteis de 15. O mesmo vale, em menor grau, para `et_7b` (3 pares) e `et_5` (1 par).
- **Causa:** `reduce_palette` (`ref_sprites.py:152`) junta por distância × contagem, e cores de pouca área mas parecidas sobrevivem.
- **Correção:** depois do `reduce_palette`, juntar pares com distância < 24 e usar os slots liberados para tons de sombra; ou baixar o `ncol` dessas folhas e reservar as cores.

### 11. Cenários: tetos e recortes  ★★
- **Caverna (6b)** e **Shopping (4/4b):** o "teto" é feito repetindo as linhas de cima da arte (decisão registrada no CLAUDE.md). Fica uma faixa com riscos verticais (as pontas das estalactites repetidas viram listras): `cenarios/zoom_6b.png` (topo até cerca de y=120) e `cenarios/fase_4_completa.png` (faixa do teto de vidro). Sugestão: espelhar na vertical as últimas 2-3 linhas de tiles em vez de repeti-las, ou usar um gradiente escuro liso (fica mais "fundo de caverna" e economiza tiles).
- **Dentro da base (7b):** o fundo é o céu estrelado aberto, sem parede nem teto, e no canto de cima à esquerda aparece um pedaço de nebulosa cortada em linha reta (`cenarios/zoom_7b.png`). Sugestão: usar `seam_wrap` (item 1) ou recortar a nebulosa antes do `star_sky`.
- **Shopping:** a fachada que repete a cada cerca de 480 px dá para notar (Celulares → Sorveteria → Pastelaria se repetindo 3x). Isso foi aceito por VRAM e é prioridade baixa.
- As prévias completas de todas as áreas ficam em `cenarios/fase*_completa.png`. O parallax ali é aproximado: o fundo é desenhado em fatias de 8 px com o `bg2_x` da câmera centrada naquela coluna, só para julgar a composição.

### 12. Itens e ícones  ★
`itens_icones/icones.png` e `obj_folha_principal.png` não mostram defeito de recorte relevante. Os ícones das roupas são cortados por `cut_boxes` com caixas largas e cabem nos 32x32.

---

## Resumo (10 linhas)
1. **A emenda do BG2 aparece em todas as fases que rolam:** a imagem de 256 px dá a volta dentro da tela de 256 px. Diminuir a velocidade não resolve; recomendo uma função `seam_wrap` (crossfade com espelho de cerca de 24 px) no `build_sky` de cada fase, mais escolher um `x0` do recorte que combine.
2. **Halo magenta e verde do fundo dentro das roupas** (pirata entre as pernas, Mega Man no rosto, pontas do loiro): ocupa de 2 a 4 das 15 cores; tirar a franja do alfa antes do `source_palette`.
3. **Pedaços de pose vizinha e cortes retos:** 566 casos medidos em `recorte_caixas/casos.json`. Os piores entre os jogáveis são o raio dentro do JAB e do BIG do loiro e do MED e BIG do Dragon Ball (usar `drop=cyan_px`), os jatos do Mega Man e as poses grudadas do pirata.
4. **`cut_clip` aceita qualquer componente dentro da caixa:** rotular a folha inteira e descartar o que é de outra caixa resolve a maior parte dos pedaços soltos de uma vez.
5. **O `vote` corta sem avisar o que passa do 48x48:** pirata MED e KICK1, auras do Dragon Ball e do loiro, chapéus; escala por quadro ou âncora pelo pé.
6. **A cabeça 32x16 dos pais corta rosto e mãos** (RUN2, FLIP, BIG, KICK0, JUMP): usar janela com deslocamento por quadro ou 48x16.
7. **Os retratos de fala têm franja verde** e gastam 2-3 cores; erodir ou fazer despill no `portrait_img`.
8. **Fallbacks deixam KO "em pé"**, auras paradas e passos repetidos; o KO deitado é o mais visível.
9. **Ciclos de corrida tremem para os lados** por causa da âncora na cabeça (RUN3 do Dragon Ball +14 px, corrida da mãe); o T-Rex possuído HURT flutua 5 px.
10. **Tetos da caverna e do shopping** viraram listras verticais por repetir linhas; espelhar ou usar gradiente. Paletas do Vírus A com cores duplicadas.
