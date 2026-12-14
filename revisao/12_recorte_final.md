# 12 — Recortes de arte: correção final

Data: 30/10/2026. Só `tools/*.py` foi editado. O `src/main.c` não foi mexido, e nem o `build.sh` nem o `tools/build_snes.py` rodaram na pasta do jogo (`gfx/` e `gen.h` continuam os de antes).

**Como foi validado**
- As funções do tools foram chamadas direto, e as prévias saíram comparando com uma cópia do tools de antes (`recorte_final/_scripts/antes/`).
- Antes de começar, conferi que essa cópia gera exatamente os mesmos bytes do `gfx/` atual (dante, pi, mm, mae, pai).
- No fim, o `build_snes.py` completo rodou numa **cópia isolada**: tools copiado para uma pasta temporária, `ref/` ligado por junção, saídas na própria cópia. Resultado: `ok: 419 arquivos`, sem erro. A cabeça dos pais deu "pixels cortados fora da cabeca: mae 0, pai 0" (antes era 20 e 35).
- Tamanhos: todos os `.bin` de sprite saíram com o **mesmo tamanho** de hoje (os quadros têm tamanho fixo). Só mudam `bg1_*`/`bg2_*`.
- VRAM (BG1 + BG2 ≤ 1248 tiles) em todas as áreas; o pior caso é a Praia `_3`, com 937 + 281 = 1218. Nenhum arquivo de dados de fase passa de 30 KB.
- Fim de linha mantido: `build_snes.py` continua CRLF e os outros continuam LF.

Prévias: `revisao/recorte_final/*.png`. Em cada uma, a linha de cima é **antes** e a de baixo é **depois**, com borda vermelha no quadro que mudou. Os scripts estão em `recorte_final/_scripts/` (`dump.py`, `cmp.py`, `stg.py`, `props_cmp.py`).

> **Aviso para quem compila:**
> - Às 17:0x o `stage2.py` (portão novo `portao_escola`, de outra pessoa) deixou a área `_2` com 936 + 317 = 1253 tiles e o build parava no assert. Às 17:2x já estava com 919 + 317 = 1236, ou seja, foi resolvido por quem mexe nele.
> - O `build_snes.py` tem 2 linhas LF no meio do arquivo CRLF (linhas 33 e 2083, do menu de pausa). Não são minhas.

---

## Ferramentas novas (reaproveitadas em tudo)

| Arquivo:linha | O quê |
|---|---|
| `sheets.py:206` `pose_labels()` | Separa poses **grudadas**: erode a máscara `sep` px até o contato fino sumir, rotula os núcleos e cresce cada um de volta só por dentro da máscara. Tem cache por folha. |
| `sheets.py:260` `cut_clip(..., own=False, sep=6, drop=None)` | Com `own=True`, fica só com os pedaços que têm a maior parte **dentro** da caixa e os pega **inteiros**: some o pedaço da pose vizinha e some o corte reto. Se uma pose não separa, cai no recorte antigo e avisa (`cut_clip own: ... pose sem separar`). `drop=` funciona como no `cut_body`. Sem `own`, o comportamento é idêntico ao de antes. |
| `sheets.py:232` `bg_like()`, `:240` `despill()` | Tira a franja do fundo **sem mexer no alfa**, então a silhueta não muda. Na faixa de 5 px da borda (ou de buraco entre as pernas), o contorno escuro manchado de verde ou magenta perde a mancha. Nos 4 px de fora, o fundo quase puro vira contorno. O verde e o magenta claros de dentro da arte (pistola, luva) ficam. |
| `sheets.py:341` `torso_x()`, `:349` `align_x()` | Alinha os ciclos de corrida pelo tronco, sem deixar nada sair do quadro. |
| `stage1.py:60` `sprite_set(..., despill=False)` | Aplica o `despill` **antes** de montar a paleta. |

---

## 1. Pedaços de pose vizinha e cortes retos (jogáveis)

| Onde | Mudança | Prévia |
|---|---|---|
| Pirata, `outfits.py:125` | `cut_clip(..., own=True)` em todas as caixas. AIRK, BIG e AURA0 se separam pelo contato, sem os cortes retos de 30-60 px. Também saíram o pedaço no topo do SWEEP1, o da direita do SWEEP0 e o do RUN3 dentro do RUN2. | `roupa_pirata_antes_depois.png` |
| Mega Man, `outfits.py:349` | `own=True`: sumiram a linha vertical do jato vizinho no DANCE/AURA e o pedaço na esquerda do BIG. | `roupa_megaman_antes_depois.png` |
| Dante normal, `build_snes.py:244-262` | BIG sem os pontinhos soltos (`min_px=1200`). DASH sem as linhas de vento (`x0 720 -> 757`). Os dois entram pelo `extra=`: a escolha das cores continua contando o BIG e o DASH de antes. | `roupa_dante_antes_depois.png` |
| Mãe, `stage8.py:580` (`mae_cut`) | `own=True`. O arremesso (MAE_THROW) ficou sem o chinelo de energia grudado (exclusão `(588,420,800,640)`), porque o chinelo é o projétil `slipper32`. | `mae_luta_a_antes_depois.png` |
| Mãe, `stage8.py:592` (`slipper32`) | O chinelo de energia ficou sem cabelo e sem mão da pose vizinha: 3 exclusões da revisão. | idem |
| Mãe e pai jogáveis, `stage8.py:644` | `own=True` em todas as poses do `PARENT_SRC`. | `mae_cabeca_*`, `pai_cabeca_*` |

## 2. Halo magenta/verde do fundo e cores gastas

- **Roupas:** `outfits.py:42,65,142,356,433,490,535` usam `sprite_set(..., despill=True)`.
- **Pais:** `stage8.py:654`.
- **Dante normal:** `build_snes.py:246,259`. O voto já vai sem a franja, mas a **paleta de trabalho continua saindo do recorte de antes**, então a trava do Dante foi mantida.
- **Resultado em pixels** (`rgbdiff.py`): os quadros do Dante normal ficaram praticamente iguais, com 0-5 pixels por quadro, exceto o BIG e o DASH, que mudaram de propósito.
- **Paleta do Dante:** saíram só as 4 cores de fundo, `(167,18,164)`, `(67,189,65)`, `(94,12,94)` e `(3,38,3)`. No lugar entraram 4 tons escuros de sombra. As 11 outras cores continuam iguais, com diferença de no máximo 6 por canal.

| Roupa | Cores de fundo na paleta, antes → depois |
|---|---|
| Dante | 4 → 0 |
| Pirata | 2 → 0 |
| Dragon Ball | 2 → 0 |
| Chapolin | 3 → 0 |
| Mega Man | 3 → só o verde da pistola, que é da arte |
| Treinador | 3 → só o verde da luva, que é da arte |
| Loiro | 3 → 1 tom vinho `(177,48,95)`, que fica entre o laranja do cabelo e a sombra; não dá para afirmar que é fundo |

## 3. Cabeça da mãe e do pai na caixa 32x16

`stage8.py:651-675` (`build_parent`): o quadro que tem pixel fora das colunas 8-39 nas 16 linhas de cima primeiro desliza até 4 px. Se não der, diminui 5% (só esse quadro) e tenta de novo.

- **Resultado:** 0 pixel cortado, contra 20 e 35 antes. RUN2, BIG e FLIP da mãe e HURT do pai resolveram deslizando.
- **Diminuíram:** o KICK0 da mãe e do pai, porque o cabelo e a perna ocupam a largura toda.
- **Prévias:** `mae_cabeca_antes_depois.png` e `pai_cabeca_antes_depois.png`. Elas mostram o quadro **como o jogo desenha**, com o que fica fora da janela apagado.

## 4. Retratos das falas

`dialog.py:212-214` (`portrait_img`): `SH.despill(rgb, al, band=8)` antes de reduzir. Nos 20 retratos, as cores verde-escuras e magentas de fundo caíram de 1-3 por retrato para **0**, sem o contorno esverdeado. Prévia: `retratos_antes_depois.png`.

O P14 da prévia também muda de pose, mas não por causa desta correção: alguém adicionou `ref/lote5/mae_brava.png` às 17:08.

## 5. Chefes e inimigos

| Onde | Mudança | Prévia |
|---|---|---|
| 67 possuído, `stage8.py:388-389` | `own=True, sep=9`: as 4 poses grudadas se separam inteiras. | `pos67_antes_depois.png` |
| Vírus, `stage8.py:546` | `own=True`. O VX_DEAD perdeu o braço da pose vizinha (cerca de 1000 px de jogo). | `chefe_virus_a_antes_depois.png` |
| Bluey possuído, `stage8.py:411/414` | `own=True`. | `chefe_bluey_p_antes_depois.png` |
| Bluey da Praia (raiva), `stage3.py:288` | DIG com a exclusão `(445,225,597,316)`: sem a pata da pose de cima. | `chefe_bluey_raiva_antes_depois.png` |
| Skibidi, `stage6.py:297` e `stage8.py:479` | `own=True`. IDLE, W0, JUMP e DEAD ficaram sem pedaço do vizinho. TONGUE e LID **não separam** (fallback). | `chefe_skibidi*_antes_depois.png` |
| Raptor e ptero, `stage5.py:314/317` e `stage8.py:360/362` | `own=True`: sem "rabo duplo" e com o rabo e a asa inteiros. | `chefe_raptor_*`, `chefe_enemies5p_*` |
| T-Rex, `stage5.py:300` | `own=True`. | `chefe_trex_antes_depois.png` |
| T-Rex possuído, `stage8.py:462-465` | Pés no chão em todos os quadros: o TR_HURT agora tem o pé em y=63 (era 58). | `chefe_trex_p_antes_depois.png` |
| Sahur a pé, `stage7.py:312` | Escala pela largura `63 -> 59`: o taco fica em x 2-60 (antes 0-62). | `sahur_taco_antes_depois.png` |
| Corrida do Dragon Ball e do loiro, `outfits.py:435/491` | `align_x`. | — |
| Corrida da mãe e do pai, `stage8.py:655` | `align_x`. | — |

Sobre a corrida:
- **Dragon Ball e loiro:** medindo pelo tronco, o RUN3 já estava a 1 px dos outros. O "14 px" da revisão era o pé de trás, que é a própria pose.
- **Mãe:** o tronco variava 21,9-26,3 e agora fica em 23,6-25,4.

**Vírus A (cores quase iguais):** o par mais próximo da paleta passou de 8 para 18 (soma RGB). O resto é o degradê roxo da própria arte, e mexer mais exigiria escolher cores à mão. Ficou assim.

## 6. Cenário: Praia e Parque

| Onde | Mudança | Prévia |
|---|---|---|
| Praia, `stage3.py:51-60` | `despill` em todos os props e `own` na folha `silh_a`. O coqueiro ficou sem a borda magenta e sem a folha solta (pedaço das placas). Placas, mastro, quiosque e jangada também perderam a borda rosa. | `praia_props_antes_depois.png` |
| Parque, `stage5.py:57-59` | `own` na `silh_a`. O **mato do triciclo** ficou sem a emenda vertical dura (a caixa cortava reto em x=821 e pegava o pé do poste). | `parque_props_antes_depois.png`, `parque_trilha_mato_antes_depois.png` |

## Extra (pedido do autor): árvores do Minecraft

`stage6.py:81-104`:
- **Buracos:** o `K_clean` apagava todo **verde vivo** `(g>170, r<120, b<120)`, achando que era fundo verde. Só que as folhas de `ref/f6` são de fundo **magenta**, então o filtro furava as folhas: 18.503 pixels só na folha `arvores`. Agora ele só vale em folha de fundo verde.
- **Caixas sobrepostas:** carvalho x pinheiro x bétula x arbusto. Agora `own=True` para `TREES`, e cada árvore sai inteira, sem a ponta da vizinha.
- **Prévias:** `minecraft_arvores_antes_depois.png` (os 5 props) e `minecraft_area6_zoom_antes_depois.png` (a área 6 inteira).
- **Outros props:** casa, torre, portal e os demais saíram iguais ou só ganharam a grama de volta (`minecraft_outros_props_antes_depois.png`).
- **Tiles:** a área `_6` ficou com 508 + 357 (antes 522).

`stage7.py:92-100` tinha **o mesmo filtro**, também em folhas magenta: as telas do computador e do gerador, as janelas da torre e a bandeira viravam buraco. Corrigi do mesmo jeito (`espaco_props_antes_depois.png`). A área `_7b` ficou com 826 + 248.

---

## Pendente

1. **Skibidi TONGUE e LID** (`f6/skibidi.jpg` e `f8/pos_skibidi.jpg`): as poses ficam grudadas mesmo com 18 px de erosão (a língua encosta na vizinha). Continuam cortadas na caixa, como antes. Dá para resolver à mão com exclusões do `casos.json` ou com arte nova.
2. **Lago do Parque (área `_5`):** é um retângulo de barranco com água colado embaixo do chão. É a imagem `lago_a` inteira, sem forma, e só se resolve com arte nova (prompt abaixo).
3. **Mega Man BIG:** as gotas vermelhas do próprio jato ficaram (fazem parte do tiro). Se for melhor o quadro sem o jato, já que o jogo desenha o tiro à parte, é só passar `drop=` no `cut_clip` dessa caixa.
4. **KICK0 da mãe e do pai:** ficou uns 10-15% menor para caber a cabeça em 32x16. O jeito sem perda seria uma cabeça 48x16, o que exige mexer no `main.c`.
5. **Ilhas de efeito** (faíscas soltas do MED do pirata, estrelinhas do DIZZY): o `own` não remove de propósito, porque são efeitos da própria pose.

### Prompt para o Nano Banana (lago do Parque)

> A side-view cross-section of a small park pond for a 2D platformer level, 1376x450 px, on a flat pure magenta (#FF00FF) background. The pond is a rounded basin dug into a dirt path: a curved earth bank on the left and right that slopes down into calm dark-teal water, with grass tufts and a few small stones on the rim. The top edge of the left and right banks is perfectly flat and level with the image top so it joins a walking path seamlessly; the outer left and right edges fade into the same dirt texture so the piece can be pasted between path tiles without hard vertical seams. No sky, no trees, no characters, no text.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
