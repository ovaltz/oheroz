# 14 — Cenários e recortes, rodada 2 (prints 30-44 da ROM v0.33)

Só editei `tools/*.py`. Não mexi em `main.c`, `dialog.py` nem `menu_assets.py`, e não rodei `build.sh`/`build_snes.py` na pasta do jogo.
Validei com prévias montadas como o SNES desenha a tela (BG2 com parallax atrás do BG1), usando `_scripts/prev.py`, `room.py` e `spr.py`.
Comparei com a cópia do tools de antes (`rodada2/_scripts/antes/`). Nas prévias `*_antes_depois.png`, o **antes fica em cima** e o **depois embaixo**.
A da sala do baú e a do caranguejo têm antes à esquerda e depois à direita. Os fins de linha foram mantidos (`build_snes.py` CRLF, o resto LF).
**O build completo numa cópia isolada não foi rodado nesta rodada.** Ele precisa ser rodado antes de gravar a ROM.

## Tiles (BG1+BG2 ≤ 1248) depois das mudanças
| Área | Antes | Depois |
|---|---|---|
| Fase 1 | 1247 | 1244 |
| `_2` | 1236 | 1242 |
| `_2b` | — | 1145 |
| `_2c` | — | 1182 |
| `_2q` | 659 | 706 |
| `_3b` | 1191 | 1098 |
| `_5` | 1182 | 1187 |
| `_6b` | 702 | 668 |
| `_7` | 937 | 934 |
| `_7b` | — | 1063 |
| `_7q` | 550 | 499 |
| `_7l` | — | 650 |

Áreas que já estavam no limite, sem mudança minha: `_4` = **1248** (Shopping, no limite exato) e `_3` = 1218. A fase final (`_8*`) passou sem erro, com no máximo 1003.

## 1. Fase 1: faixa preta entre o chão e o fundo
- **Causa:** a imagem da cidade ocupava só 17 linhas de tile (até y=136). Até a calçada (y=168) era neblina escura lisa.
- **Mudança:** `stage1.py:339` (`SKY_DROP = 4`) e `build_sky`, que monta `pad + top + fog`. A imagem desce 32 px e a base dela encosta na calçada. Em cima entra céu liso, na cor do topo, em degradê.
- **Prévia:** `rodada2/fase1_fundo_antes_depois.png`.
- **Pendência:** o topo do poste de luz agora começa em y=32, porque a arte não tem nada acima dele. Tentei prolongar o poste, mas isso levava o fundo a 1248 tiles e desisti.

## 2. Espaço (Dun Dun)
- **Faixa preta no fundo da fase e da arena:** as artes `fundo_lua` e `fundo_lua_b` têm uma base escura, e o recorte pegava ela. Mudei o recorte para subir, em `stage7.py:212` (y0 250→190) e `stage7.py:221` (y0=70). Prévias: `espaco_props_antes_depois.png` e `espaco_arena_antes_depois.png`.
- **Props sem encostar no chão:** `stage7.py:90` `FREE` (cúpula, garagem, torre, lojinha/cozinha, antena, torre2, parabólica) agora usa a base em GROUND (linha dos pés), e não mais WALK_TOP. Além disso, `F.trim_bottom` (`stage1.py:186`, usado em `stage7.py:119`) corta a linha vazia de baixo de painel, tubo e "NÃO ENTRE".
- **Recortes:** `stage7.py:109` usa `own=True` em todos os props. Isso tirou o "espeto" solto ao lado da antena (pedaço do vizinho na folha `props_d`) e a lava vizinha da Lojinha. Em `GLOW` (`stage7.py:89`), o brilho ciano que fica **fora** do contorno da antena e da parabólica sai; o ciano de dentro fica.
- **Pendência:** sobra uma linha escura de 1-2 px em cima do chão da lua. Ela é o contorno da própria faixa `chao_lua`.

## 3. Sprites
- **Caranguejo (Praia):** `stage3.py:335-347`. Agora fica só o maior pedaço de cada pose (sai a pinça da pose vizinha no M_W2). Com `fit=True`, a pose mais larga que 32 px diminui em vez de ter a pinça cortada na borda (M_W0 e M_HURT). Prévia: `praia_caranguejo_antes_depois.png`.
- **Shin morto e T-Rex morto: não é recorte.** Os quadros `SN_DEAD` e `TR_DEAD` que o tools gera estão inteiros (conferi com `spr.py`). Minha hipótese é que o problema vem da **caixa de fala da vitória** (v0.32.2): o retrato usa a paleta OBJ 3 e as colunas 6-11 da 1ª tabela de sprites. Isso combina com o que os prints mostram:
  - o Shin caído aparece com as cores trocadas (só os sapatos e as luvas certos);
  - o T-Rex aparece cortado num bloco.

  A correção é no `main.c`, que não posso editar: por exemplo, não sobrepor a paleta e os tiles do chefe enquanto a caixa de vitória estiver aberta. **Fica para quem mexe no main.c.**
- **Raptor:** inimigo comum não tem quadro de morto (vira "poof" no `main.c`). O dinossauro do print 38 é o T-Rex do item anterior.

## 4. Caverna: recorte no teto
- **Causa 1:** a caixa da `estalactite` (`silh_a`) pegava a trave de cima da `escora`. **Mudança:** `stage6.py:84` (`OWN`) e `stage6.py:93`, que zera a região da trave.
- **Causa 2:** o teto do BG2 repetia o mesmo bloco de 32 linhas, com emenda reta entre as faixas. **Mudança:** `stage6.py:198` espelha o bloco a cada repetição. Os tiles espelhados não gastam tile novo.
- **Prévia:** `caverna_teto_antes_depois.png`.

## 5. Parque
- **Props flutuando:** `stage5.py:54` `FREE` (coreto, lanchonete, arco, tenda, ipê, poste) agora usa a base na linha dos pés, em cima do meio-fio, e não atrás dele. Também usa `trim_bottom` (`stage5.py:69`). Prévia: `parque_props_antes_depois.png`.
- **Água do lago:** a bacia nova (168 px) continuava usando o `water_mask` da Praia, feito para um buraco de 224 px com margem de 48. Por isso só 72 px do meio do lago tinham prioridade, e nas pontas da água as pernas apareciam por cima. **Mudança:** `stage5.py:252` `lago_mask`, ligado em `stage5.py:266`. Ele dá prioridade a todos os tiles da bacia, da linha 176 para baixo: a água começa em y=172 e o Dante afunda 18 px. A máscara segue a forma da bacia e cobre a colisão de água inteira (x 592-704). Prévia do cenário: `parque_lago_antes_depois.png` (a máscara de prioridade não aparece na imagem).

## 6. Praia: emenda seca da poça
- **Causa:** a poça era a arte `agua_a` inteira. Os barrancos de areia tinham outra textura e terminavam em corte reto dos dois lados, mais uma faixa marrom embaixo.
- **Mudança:** em `stage3.py:96-110` (`agua_img`) entra só a água: o maior pedaço azul, preenchido linha a linha, com a espuma e o contorno. Ela fica direto na areia do chão.
- **Prévia:** `praia_poca_antes_depois.png`.
- **Pendência:** a faixa de areia (`areia_strip`) ainda pode mostrar uma emenda fraca do próprio período de repetição.

## 7. Escola
- **Elementos sem tocar o chão:** `stage2.py:45` `FREE` (árvore, cesta/quadra, portão, portão da sala) agora usa a base na linha dos pés. Para caber no limite de tiles, a árvore baixou de 120 para 112 px (`stage2.py:24`). O vaso (`planta`) e o bebedouro já usavam GROUND. Prévia: `escola_rua_antes_depois.png`.
- **Fundo preto da sala do baú:** o `main.c` desliga o BG2 na sala (`bgSetDisable(1)`). Para resolver sem tocar no `main.c`, criei `stage2.py:64` `room_fill`. Ele troca o vazio das colunas da sala por tiles lisos que a área já tem (parede bege e teto escuro), então **nenhum tile novo** é gasto. Isso foi ligado no `build_snes.py:1514` (linha CRLF). Prévia: `escola_sala_bau_antes_depois.png`.
- **Pendência da sala:** os pixels transparentes **dentro** dos tiles dos props (as bordas do portão e do mural) continuam pretos, porque mostram a cor de fundo (backdrop). Para sumir, seria preciso religar o BG2 na sala (no `main.c`) ou trocar a cor 0 da paleta de BG da área `_2`.
- **Arena da quadra:** `stage2.py:347` (`img_h` 150→168). A arte da arquibancada vai até o alto da tela, sem a faixa escura de teto. Prévia: `escola_quadra_antes_depois.png`.

## Pendências gerais
1. Rodar o `build_snes.py` completo numa cópia isolada antes de gravar a ROM. Nesta rodada só as funções foram conferidas.
2. Shin e T-Rex mortos: corrigir no `main.c` (caixa de fala da vitória × paleta/tiles do chefe).
3. A área `_4` (Shopping) está em 1248 tiles (limite exato). A fase 1 tem 1244 e a `_2` tem 1242: qualquer arte nova nelas precisa economizar tiles em outro lugar.
4. Não precisei de arte nova nesta rodada.
