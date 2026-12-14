# 13 — Finalização (arte do lote 5, level design, game design e 3 correções do autor)

Data: 30/10/2026. ROM candidata: `oheroz-claude-code/oheroz_final_candidata.sfc` (build `build.sh assets` completo, sem erro, 131.373 bytes livres, 112 bancos).
Cópias de antes: `main.c.antes13`, `stage2.py.antes13`, `stage4/6/7.py.antes13` no scratchpad da sessão.
Nada do que os relatórios 08, 09, 10 e 11 fizeram foi desfeito (aura, menu, `say_hide`, `et_inval`, HUD da caixa etc. continuam iguais).

Prints em `revisao/finalizacao/` (folhas) e `revisao/teste/shots/k13/` (quadros soltos).

---

## 0. Correções pedidas pelo autor (prioridade alta)

### 0.1 "Você venceu o X!" só depois de o chefe cair
- **Antes:** a caixa abria no mesmo quadro do golpe final, com o chefe ainda de pé.
- **Agora:** o golpe final só guarda a fala (`win_say`). Em `PH_WIN` o chefe cai, saem 5 explosões em cima dele (quadros 1-41) e a caixa abre no quadro 48; o prêmio continua caindo no 60.
- `main.c:235` (`win_say`), `:2695, :2924, :3133, :3285, :3455, :3628, :4874` (os 7 `say(SAY_WINn)` viraram `win_say = ...`), `:6319-6323` (explosões e a fala), `:4999` (zera em `stage_select_data`).
- Teste `k1_fluxo.py` (Sahur): a fala abre 115 quadros do emulador depois do golpe (timer 48). Print: `finalizacao/01_chefe_cai_depois_fala.png`.

### 0.2 Fluxo do fim do Sahur
- **Causa:** depois dos créditos e da casa, o jogo rodava o sequestro na hora (`kidnap_scene()` logo depois de `home_run()`), e o porta-retrato só mostrava a mensagem do pai. Quem já tinha visto o porta-retrato via "créditos → casa → sequestro" de uma vez, e a mensagem vinha solta depois.
- **Agora (sempre o 2º fluxo do autor):** vencer o Sahur → pegar o macarrão → créditos → casa ("Voltei, mamãe!" / "Ué, cadê o papai?") → mapa com o pai sumido. **O sequestro e a mensagem só aparecem no porta-retrato** (sala NÃO ENTRE, com todos os itens, depois do Sahur): falas do porta-retrato → o pai chega na arena e é levado pela sombra → mensagem "Não vou gravar um vídeo pedindo socorro!" → mapa com a fase final liberada.
- Ver o porta-retrato **antes** do Sahur só mostra as falas dele; não libera nada e não pula a casa.
- `main.c:4345` (`photo_update`: marca `kid_req`), `:6623` (`stage_run` sai da fase), `:8194-8201` (laço do mapa: `kidnap_scene()`, `dad_message()`, `fin_unl = 1`; e `home_run()` sozinho depois dos créditos).
- Testes:
  - `k1_fluxo.py`: Sahur vencido com todos os itens → créditos → casa → mapa; `kid_mode 0`, `fin_unl 0` no fim. `finalizacao/02_sahur_creditos_casa_mapa.png`.
  - `k2_retrato.py`: porta-retrato depois do Sahur → sequestro → mensagem → mapa com a Matrix (`fin_unl 1`). `finalizacao/03_retrato_sequestro_mensagem.png`. Antes do Sahur (`beaten` sem o bit 4): só as falas, `fin_unl 0`. `finalizacao/03b_retrato_antes_do_sahur.png`.
- O `PROJETO.md` seção 2 (itens 4 e 5) já descreve assim; só a ordem do código estava errada.

### 0.3 "A sombra saiu dele!" só no 1º chefe possuído
- `main.c:6150-6154` (`fin_win`): `SAY_SOMB1` só com `cur_area == AREA_FIN` (o 67). Nos outros, a sombra sai sem caixa. A fala do pai (`SAY_VP2`) continua.
- Teste `k3_sombra.py`: área 26 abre a fala em `PH_WIN`; área 27 (Bluey) não abre nenhuma. `finalizacao/04_sombra_so_no_primeiro.png`.

---

## A. Arte nova (ref/lote5)

### Onde coube na VRAM
- 1ª tabela de OBJ conferida tile a tile (`obj.bin` + todos os uploads do `vbl_game`): os únicos blocos 16x16 que nada desenha são **tiles 202, 232 e 234** (cols 10-11 linha 12, cols 8-9 e 10-11 linha 14).
- Só os gatos 2-3 do carregado do treinador passam por ali. Enquanto eles existem, os efeitos esperam (`fx_ok`); o próximo carregado recarrega os gatos (`cat3_pend`).
- Cada lugar recebe um quadro 16x16 por DMA (128 bytes, no máximo um por VBlank) quando o quadro muda (`fxs_want`/`fxs_cur`).
- Sprites livres usados: OAM 5 (faísca/tink, na frente de tudo), 57 (ícone), 58 (brilho), 59-60 (bloco).
- **Custo:** 2 KB de ROM (`fx_gfx`), 0 tile de VRAM a mais e 0 cópia grande.

### Conversão (tools/fx_assets.py, novo)
- Mede a caixa de cada quadro na folha (fundo magenta), reduz pela média das células e leva para as paletas fixas: 6 (energia, translúcida) na faísca e no brilho; 3 (diversos) nos ícones, tink e bloco.
- A pedra do bloco vai por luminância, com contorno escuro.
- Prévia dos 16 quadros: `finalizacao/00_arte_reduzida_16x16.png`.
- `build_snes.py`: 3 linhas (`:34` import, `:2084` `FXA.build(put)`, `:2099` lista `small`).

### A1. Faísca de impacto
- 4 quadros (16x16), 2 quadros de jogo cada, no ponto do acerto: a frente do Dante dentro da caixa do alvo, ou o soco de energia.
- Vale para inimigos e chefes.
- `main.c:2499-2524` (`punch_hits` guarda `fb_raw` e o ponto; `hit_pt`), `:2390-2392` (inimigos), `:3898-3920` e `:4004` (`fx_update`).
- Print: `finalizacao/06_faisca_zoom.png`.
- **Fica translúcida** (paleta 6, como o soco de energia). Num fundo claro ela aparece pouco. Se o autor quiser mais forte, basta trocar `PAL_ENERGY` por `PAL_FX` em `fx_update` e a paleta da folha para a 3.

### A2. Fraqueza e golpe bloqueado
- **Roupa da fraqueza acerta:** "!" amarelo em cima do chefe por 24 quadros (pisca no fim), som de acerto mais agudo (`sfx_p`, taxa +1), hitstop 6 e o chefe **pisca branco** por 3 quadros (paleta 2 trocada por `flash_pal` e devolvida com `etpal_fix`).
- **Golpe bloqueado** (especial invulnerável, ou o Shin girando): tink de 3 quadros no ponto + escudo rachado em cima do chefe + bipe agudo; 10 quadros de intervalo.
- `main.c:2528-2550` (`boss_take`), `:4004-4020` (som, pausa, flash).
- Teste `k6_excl.py` e `k4_fx.py chefe`: 67 com o Chapolin, dano 4 por golpe. Print: `finalizacao/05_fraqueza_flash_e_escudo.png` (em cima o "!" e o flash branco, embaixo o escudo durante a corrida do 67).

### A3. Brilho da porta secreta
- 4 quadros a cada ~2 s, num de 4 pontos da porta, enquanto o baú da fase está fechado:
  - Escola, Praia, Shopping, Parque e Minecraft;
  - no Espaço, só quando o porta-retrato ainda tem efeito: todos os itens, Sahur vencido e fase final fechada.
- Não aparece com a mãe e o pai nem na Matrix.
- `main.c:3943-3960` (`glint_door`), `:4050-4059`.
- Print: `finalizacao/07_brilho_porta_zoom.png`.

### A4. Portão único da Escola
- `stage2.py`:
  - `:23` (`PROPS['portao_escola']`);
  - `:43` (`WALLS`);
  - `:49` (o portão de x=880 virou o novo);
  - `:64-67` (`prop_img` chama `fx_assets.portao_escola()`).
- Recorte: o portão com o batente, a placa e a luz azul embaixo, sem as paredes pichadas (`fx_assets.PORTAO_BOX`). Fica com 92 px de altura e ~86 de largura.
- **VRAM:** a rua da Escola tinha só 4 tiles livres. Com 96 px estourava por 5. Para caber:
  - o portão cinza de x=0 (o "igual" que confundia) virou um `mural` (`stage2.py:47`), que reaproveita os tiles do mural de x=160;
  - o novo ficou com 92 px.
  - Resultado: 919 tiles (limite 931).
- `ROOM_COLS` e `DOOR_X0/X1` continuam certos: o portão novo está dentro das colunas 109-122 e da faixa 898-950. Dentro da sala aparece o portão novo.
- Prints: `finalizacao/08_portao_escola_zoom.png`, `09_rua_portao_novo.png`, `10_sala_secreta_portao.png`.

### A5. Bloco rachado (Minecraft)
- Dois blocos empilhados na entrada da caverna (área 19, x=160). São **sólidos**: o `flags_at` devolve parede, então dá para subir neles.
- Soco, chute e voadora fazem tink + escudo. O **pisão** (no ar, baixo + Y; onda de 72 px) racha o bloco (12 quadros tremendo) e ele vira entulho, com um **milk shake** que cai.
- Volta inteiro ao entrar de novo na área.
- `main.c:326-327` (`BK_*`), `flags_at` (`:990-992`), `:3962-4002` (`block_update`), `:5248` (reinicia).
- Teste `k4_fx.py bloco`: anda contra e para em px=137 (borda em 159); o soco não quebra (`bk_st 0`); o pisão quebra (`bk_st 2`) e sai o item tipo 1 (milk shake). Print: `finalizacao/11_bloco_tink_pisao_milkshake.png`.

**O que não coube:** nada ficou de fora.
- A faísca ficou em 16x16 (a arte é de 32x32), porque só há blocos 16x16 livres.
- O ícone, o brilho e o bloco também são 16x16.

---

## B. Level design e game design

| Item | Onde | Teste |
|---|---|---|
| Campo de energia 80 → 64 px de colisão (a arte continua com 96) | `stage7.py:131` (só o código 9; as esteiras ficam iguais) | `coll_7b`: campos em 432-496, 1008-1072 e 1504-1568 (antes 424-504) |
| CONTINUAR da Matrix recomeça na área atual, no último checkpoint (o Vírus continua no Vírus) | `main.c:6773-6774` | `k7_continuar.py`: game over no Bluey (27) → CONTINUAR → área 27, 3 vidas. `finalizacao/12_continuar_matrix_e_roupa.png` |
| Corações: Praia 1460, Shopping 620, Minecraft 1240 (x do 05, conferidos lá com a simulação) | `main.c:1314-1315` | o bot passou pela areia da Praia sem travar. **Não** testei o pulo duplo até eles no emulador |
| Inimigos longe da volta das salas: Escola (1010,990,1080), Shopping (820,780,880), Minecraft (1360,1320,1420), disco do Espaço (1400,1340,1460) | `stage2.py:54`, `stage4.py:221`, `stage6.py:246`, `stage7.py:239` | build ok |
| Aranhas fora do pouso da lava: (560,520,620) e (1030,990,1090) | `stage6.py:254` | build ok; o bot passou a caverna |
| Combo nos chefes: dá para bater também no "machucado"; proteção de 8 quadros contando em todo quadro (era 14 + o tempo do machucado, ~28). Sem dano de encostar enquanto ele está machucado | `boss_take` (`main.c:2528`), condições em `:2673, :2904, :3103, :3264, :3435, :3608, :6047`, Sahur `:4847`, guardas de encostar | `k4_fx.py chefe`: acertos de 22-23 quadros do emulador (~11 do jogo) em sequência, e depois do 3º vem o especial |
| Combo nos inimigos: proteção 12 → 6, jab empurra 2 px x 4 e o chute 4 px x 10; minion com 3 de vida (jab 1 + jab 1 + chute 2) | `main.c:2212`, `:2348-2355`, `:2377`, `:2390` | `k4_fx.py escola`: o 2º golpe entra no mesmo inimigo |
| Carga: médio em 15 quadros (0,5 s), grande em 45 (1,5 s); aura com a resistência em `AURA_FULL` 90 (3 s, igual) | `main.c:117-119`, `:1715` | `k4_fx.py carga`: soco grande sai em 45. `finalizacao/13_carga.png` |
| Brilho e som da carga: bipe no médio, "check" no grande (roupa normal); o fantasma pisca carregando (a roupa normal só tinha o da resistência) | `main.c:1713-1714`, `:1796-1797`, `:2098` | prints do brilho em `13_carga.png` |
| Morrer mantém a roupa vestida (também no CONTINUAR) | `main.c:5239`, `:6768` | `k4_fx.py roupa`: Chapolin → morre → volta de Chapolin |

Regras do 816-tcc seguidas: nada de `&&` com `||` na mesma condição nas linhas novas (foram usados `if` aninhados), declarações no começo dos blocos e globais novas zeradas em `main()` ou em `fx_reset()`/`stage_init`.

## Testes (snes9x pelo harness, ROM em `revisao/teste/rom_13/` e `rom_13/final/`)
- Roteiros novos: `k1_fluxo.py`, `k2_retrato.py`, `k3_sombra.py`, `k4_fx.py` (escola, chefe, bloco, carga, roupa), `k5_portao.py`, `k6_excl.py`, `k7_continuar.py` e `oam_scan.py` (sprites livres). Saída em `log_k13_testes.txt`.
- O bot completou com a ROM final:
  - Escola inteira com o 67 (`log_k13fe.txt`);
  - Espaço inteiro com o Sahur (`log_k13fs.txt`; a luta caiu de ~5.400 para ~4.950 quadros);
  - Praia até a arena (`log_k13fp.txt`);
  - Minecraft até a arena (`log_k13c.txt`);
  - Matrix até o Bluey (`log_k13m.txt`).
- **Cuidado:** os states `st_k13*` só servem na ROM de `rom_13/`. Qualquer build novo do `main.c` muda os endereços, e os states antigos congelam.

## Pendências
1. **Só snes9x.** O upload dos efeitos é pequeno (128 bytes) e vem antes da cópia grande do VBlank, mas não rodei no bsnes.
2. **A faísca é translúcida** (A1) e some em fundo claro. É fácil deixá-la opaca, se o autor preferir.
3. **Corações novos:** a altura é a do 05, que foi simulada lá. Não fiz um teste de pulo duplo até cada um.
4. **O portão novo ficou 4 px mais baixo que o antigo** (92 x ~86) e o portão cinza de x=0 saiu, ambos por falta de VRAM na rua. Para usar a arte inteira, com as paredes pichadas, a rua precisaria de outros tiles a menos.
5. **Treinador:** se um efeito acontece com os gatos 2-3 correndo (carregado), o efeito não aparece naquele momento (é o preço de dividir os tiles).
6. **Ficaram de fora** (mudança grande ou fora da lista): checkpoint invisível da Praia em diante, plataformas nas arenas, bola na frente das portas, fala do pai ensinando as portas, Parque com 5 raptors e Escola mais curta (05); tremor de tela, telegrafia dos chefes, save em SRAM e Modo Dante (07).
7. A Escola (stage2) tem outra pessoa mexendo. Minhas linhas lá são só as do portão e do inimigo da porta. Se o build dela regerar a rua, conferir a linha `fase_2: tiles fase 919` (limite 931).
