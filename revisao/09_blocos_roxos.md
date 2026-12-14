# 09 — Blocos roxos/rosa por cima da caixa de fala

Data: 30/10/2026. Só `src/main.c` foi editado. Nada em `tools/`, `gfx/`, `data.asm` ou `gen.h`, e o `build.sh` rodou sem `assets`.
Cópia do `main.c` de antes: `main.c.antes09`, no scratchpad da sessão.

## Sintoma
Na conversa do fim da fase 1 ("TRIIIM! TRIIIM!") aparecem dois retângulos lisos roxos/rosa na caixa:
- um logo abaixo do retrato, em x 16-31 e y 56-63;
- outro dentro do canto direito da caixa de texto, em x 232-239 e y 40-63.

## Causa
Não eram sprites. Eram **buracos na própria caixa**, e o que aparece por eles é o céu do cenário (por isso a cor é lisa).

- A caixa é desenhada no BG3, nas linhas 1-7 do mapa (`DLG_ROW = 1`):
  - a moldura do retrato fica nas colunas 1-7;
  - o texto, nas colunas 9-29;
  - a borda direita, na coluna 30.
- A correção 9 de ontem (08_correcoes_codigo.md, "barras do HUD virando fonte") limpava as colunas das barras do HUD (2, 3 e 29) a partir da linha `HUD_COL_ROW = 5`, com o tile 0. Isso acontecia no mesmo VBlank em que o mapa da caixa era escrito.
- As linhas 5, 6 e 7 já são da caixa. Por isso a limpeza apagava:
  - a borda de baixo do retrato nas colunas 2-3 (linha 7): é o bloco da esquerda;
  - a última coluna do texto nas linhas 5-6 e a borda de baixo na coluna 29: é o bloco da direita. Além do buraco, isso cortava a última letra das linhas 4 e 5 do texto.
- O mapa do BG3 lido da VRAM confirma. Antes, a linha 7 era `177 000 000 172 ... 172 000 178`, e devia ser `177 172 172 172 ... 172 172 178`.

**Acontecia em todas as caixas de fala dentro das fases.** O código de abertura da caixa é o mesmo para a conversa `PH_TALK` e para o `say()`. No harness, as 5 falas da fase 1 e as 8 páginas da conversa tinham os 9 buracos. As falas sobre imagem (casa, cozinha, sequestro) usam outra caixa (`pb_map`, Modo 3) e não têm esse defeito.

## Mudanças (`src/main.c`)
1. **`main.c:199-200`:** novos `HUD_ZERO_ROW (DLG_ROW + 7)` e `HUD_ZERO_N`. A limpeza começa na 1ª linha abaixo da caixa (linha 8) e vai até a linha 22. As linhas de cima já recebem o `dlgmap`, que cobre as linhas 0-9 inteiras.
2. **`main.c:671-676`** (`vbl_game`, abertura da caixa): as três cópias do `hud_zero` passaram a usar `HUD_ZERO_ROW` e `HUD_ZERO_N`.
3. **`main.c:7294`** (`main()`): o `hud_zero` passou a ser `DLG_BLANK` (o tile vazio da caixa, em 0x1800) no lugar do tile 0.
   - Com a base 0x1000, o tile 0 do BG3 é o tile 0 da 2ª tabela de OBJ, que as cópias do chefe e do oValtz podem reescrever.
   - Nos testes ele estava vazio, então esta mudança é só uma prevenção.
4. **Prevenção na conversa da fase 1** (`PH_TALK`, que roda sem `say_on`):
   - `main.c:779`: o redesenho do HUD (`bar_pending`) espera também com `phase == PH_TALK`. Sem isso, um `draw_hud()` no meio da conversa reescreveria as linhas 1-3 e as colunas das barras por cima da caixa.
   - `main.c:799`: o `msg_keep_bars()` não copia as barras com `phase == PH_TALK`. Antes, o `msg_hide()` do fim da nave-mãe punha o tile `0x2413` da barra na linha 11, coluna 2, e com a base trocada esse tile aponta para a 2ª tabela de OBJ. No print não chegou a aparecer, mas era lixo em potencial.

## Como testei
- **ROMs separadas:** `revisao/teste/rom_09/antes/` (ROM de 07:08, sem a correção) e `rom_09/depois/` (com a correção). Para usar uma delas: `OHEROZ_ROM` e `OHEROZ_SYM` apontando para a pasta.
- **Roteiros novos** em `revisao/teste/`:
  - `w1_ate_conversa.py <tag>`: liga o jogo, COMEÇAR, e o bot do `Bot` joga a fase 1 até a conversa. Grava `st_w1_intro_<tag>.bin` (fala da abertura aberta) e `st_w1_talk_<tag>.bin` (início do `PH_TALK`). Os states antigos não serviam.
  - `w2_paginas.py <tag>`: print das 8 páginas da conversa e mapa do BG3 (linhas 0-8) de cada uma.
  - `w3_say.py <tag>` e `w4_raw.py`: mapa do BG3 com a fala da abertura (`say()`) e as palavras cruas do mapa e dos tiles 0 e 256.
  - `w5_falas_f1.py <tag>`: todas as falas `say()` da fase 1, com print e procura de buracos (tile 0) nas linhas 1-7, colunas 2, 3 e 29.
- **Resultado:**
  - Antes: 9 buracos em cada uma das 5 falas da fase 1 e nas 8 páginas da conversa.
  - Depois: 0 buracos em todas.
  - A conversa termina, o HUD volta completo (retrato, X3 e barra) e o jogo segue para a escolha de fases.

## Prints (`revisao/teste/shots/w1/`)
- `_antes_depois.png`: comparação lado a lado. Em cima, "TRIIIM! TRIIIM!"; embaixo, "Meu macarrããão!!" (`say()`).
- `_z_antes_pg2.png` e `_z_depois_pg2.png`: a caixa do TRIIIM ampliada 4x.
- `_sheet_antes.png` e `_sheet_depois.png`: as 8 páginas da conversa e o quadro depois dela.
- `_sheet_falas_f1_antes.png` e `_sheet_falas_f1_depois.png`: as falas da fase 1 (ET quer briga, Passinho, Sahur, Sai daqui Sahur, O macarrão escapou).
- `_depois_saida.png`: HUD de volta depois da conversa, e o mapa de fases.
- Prints individuais: `antes/` e `depois/`.

## Pendências e observações
- **Outras fases:** não rodei o bot nelas. Todas usam o mesmo trecho de abertura da caixa (`vbl_game`, `dlg_pend & 1`), que agora não toca nas linhas 1-7. A verificação vale para todas.
- **Detalhe visto no código, sem mexer:** o `pic_say_run` (`main.c:~6981`) tem `(t > 40 && ...) || (auto_t && ...)`, que mistura `&&` com `||`, o padrão que o PROJETO.md manda evitar no 816-tcc. As cenas da casa e da cozinha funcionaram no teste geral (04), então só fica o registro.
