# 08 — Correções no código (src/main.c)

Data: 29-30/10/2026. Só `src/main.c` foi editado (nenhum `.asm`, `tools/`, `gfx/`, `ref/`, `data.asm` ou `gen.h`). A cópia de antes ficou no scratchpad da sessão (`main.c.orig`).
Compilação: `build.sh` sem `assets`, sem avisos. As linhas abaixo são as do `main.c` atual.

## Como testei

- Harness libretro (snes9x) de `revisao/teste/`. Os prints ficam em `revisao/teste/shots/fix/` e os roteiros novos são `v1_*.py` a `v11_*.py`, na mesma pasta.
- **Cuidado ao testar:** enquanto eu trabalhava, a outra pessoa rodou `build.sh assets` várias vezes. Isso troca o `oheroz.sfc` e o `oheroz.sym` no meio do teste, e os save states param de servir (o jogo congela). Por isso:
  - copiei a ROM e o `.sym` para `revisao/teste/rom_fix/`;
  - o `harness.py` agora aceita a variável `OHEROZ_SYM` (mudança de uma linha);
  - `rom_fix/env.sh` liga as duas variáveis: `. rom_fix/env.sh` antes de rodar qualquer roteiro.
- Recriei os states com a ROM corrigida: `st_f1_after_intro.bin`, `st_map_c1.bin`, `st_fx2_*`, `st_fx5_*`, `st_fx6_*`, `st_fx_pai.bin`, `st_fx_virus.bin`. Os `st_st*` antigos continuam inválidos.
- **Fase 1 inteira** com o bot do `t2_fase1_bot.py` (`v3_fase1_inteira.py`, que também continua depois de morrer):
  - terminou até a saída, sem travar (`log_fix_f1.txt`);
  - no caminho houve três mortes no ET, game over e CONTINUAR;
  - a primeira morte cai no mesmo quadro (3440) que no log original (`log_f1b.txt`): o comportamento não mudou.
- **Outras fases com o bot:** Minecraft e Espaço completos (`log_fx5.txt`, `log_fx2.txt`). Matrix completa até o fim com a mãe (`log_fx8.txt`), incluindo os chefes da fase 8 (pai e Vírus).

---

## 1. Globais sem inicialização (HUD quebrado entrando pelo código)
- **O que mudou:**
  - `main.c:7289`, em `main()`: `say_on = 0; vir_cp = 0; dlg_pend = 0; dlg_arrow = 0; msg_pending = 0; vbl_turn = 0; bar_pending = 0; tn_round = 0;`;
  - `main.c:~7287`: zera `hud_zero[]` (a coluna nova do item 9).
- **Verificação:**
  - `v1_intro.py`: `say_on` = 0 logo depois do boot. Antes era `0x5555`.
  - `v2_codigo_hud.py`: código `2973538764` → Escola. O HUD aparece completo, com o X3 e a barra de vida (`shots/fix/v2_escola_hud.png`). `say_on = 0` e `bar_pending = 0`.
- **Pendente:** nada.

## 2. `et_cur = 0xFFFF` sem chefe na tela (pedaços do chefe sobre a aranha, o esqueleto e os ETs)
- **O que mudou:**
  - Nova função `et_inval()` (`main.c:4581`). Ela só invalida o quadro do chefe quando ele pode estar na tela: `phase >= PH_BOSSIN`, área de arena, `kid_mode`, triciclo (`s_auto`) ou abertura da fase 1 (`intro_on`). Fora desses casos faz `et_cur = et_want`. Zera `et_half` sempre.
  - `stage_video()` (`main.c:3843`) e `say()` (`main.c:4260`) chamam `et_inval()` no lugar de `et_cur = 0xFFFF`.
  - Ao entrar na arena (`PH_BOSSIN`, `main.c:5872`): `et_cur = 0xFFFF; et_half = 0;`, para o chefe sempre chegar com o quadro inteiro. Isso vale também para a fase 1, onde a arena fica na mesma área.
  - `minion_draw` (`main.c:321`): `cur_stage == 4` virou `cur_stage >= 4`. O 01_codigo.md confirma a causa: o `build_snes.py` não grava as pernas do `M_HURT` nas fases 4, 6 e 7, e o comentário do build diz "pernas do machucado = as do quadro 0".
- **Verificação:** `v5_caverna_start.py`. Ele abre o START com o inimigo na tela, fecha o menu e depois simula o comportamento antigo (`et_cur = 0xFFFF`) para comparar.
  - Caverna (área 19): com a correção, o esqueleto fica igual ao de antes do menu. Com o comportamento antigo, aparece um borrão laranja e vermelho no tronco.
  - Lua (área 22): com o comportamento antigo, o ET verde some e sobra só a perna. Com a correção, ele fica inteiro.
  - Prints: `shots/fix/_sheet_start_sem_chefe.png`, `shots/fix/_z_cav_esqueleto.png`, `shots/fix/cav/`, `shots/fix/lua/`.
  - Fora da área do chefe (colunas 0-7, linhas 0-5), a 2ª tabela de OBJ fica byte a byte igual antes e depois do START. Com o comportamento antigo, 2198 a 2794 bytes mudavam.
  - Os chefes continuam certos depois das falas: ET da fase 1 (`shots/fix/_sheet_f1_falas.png`), Skibidi (`shots/fix/_sheet_skibidi.png`) e Matrix inteira.
- **Pendente:** a troca de pernas do 1.1.e foi conferida só no código e no build, não em print.

## 3. Projéteis invisíveis na fase 8
- **O que mudou:**
  - `et_draw` (`main.c:3619`): `if (cur_stage == 8) { dad_draw(); pr_draw(); }`;
  - nos ramos 96x96 e `cur_stage >= 3` (`3624`, `3644`): `spr_hide(S_RAY)` só quando `cur_stage != 8`;
  - o ramo `ES_TENT` não esconde mais o `S_RAY`.
- **Verificação:**
  - punho verde do pai: `shots/fix/pai/punho_000670.png`;
  - bloco vermelho do Vírus caindo: `shots/fix/fx8/fx8_proj_b96_1_k4_038005.png`.
- **Pendente:** nada.

## 4. Morte no Vírus recomeçava na luta do pai
- **O que mudou:**
  - nova global `vir_cp` (`main.c:230`), zerada em `main()`;
  - `fin_win` (`main.c:5741`): o Vírus nasce, então `vir_cp = 1`;
  - `stage_select_data` (`4610`): na área 32 com `vir_cp`, `b96 = 1` e `dad_x = ARENA_X + 40`;
  - o mesmo ramo (`4652`): `s_et = et_8xa` e `boss_max = HP_VX`;
  - `stage_init` (`4992`): paleta `vx_pal_a`;
  - `play_stage`: `vir_cp = 0` no começo (`6332`) e no CONTINUAR do game over (`6369`).
- **Blocos na cena da mãe:**
  - em `pr_update` (`2525`), o bloco ou a bomba só dá dano com `phase == PH_BOSS`;
  - no golpe final (`fin_hit`, `5335`), `pr_on[0] = pr_on[1] = 0`.
- **Verificação:** `v8_morte_virus.py`, a partir de `st_fx_virus.bin`.
  - Ao morrer, o Dante volta na área 32 com `b96 = 1`, `et_bar = 2` e `et_hp = 48` (HP do Vírus), e o pai continua caído no chão.
  - A sombra sai dele, o Vírus aparece com a paleta certa e a luta recomeça. Prints: `shots/fix/_sheet_virus_volta.png` e `shots/fix/virus/`.
  - A cena da mãe e o fim (`fin_end`) continuam funcionando (`log_fx8.txt`).
- **Pendente:**
  - o dano do bloco na cena da mãe foi conferido só no código (o bot não morreu ali);
  - CONTINUAR do game over na fase final ainda volta para a área 26. É decisão de design, não mexi.

## 5. `totem_pend` nas fases 3-7
- **O que mudou:** nas três linhas (`3847`, `4265`, `4936`), `if (cur_stage == 8)` virou `if (cur_stage >= 3) totem_pend = 0;`. Isso continua cobrindo a sala final.
- **Verificação:** na arena do Skibidi (`checkpoint = 2`), depois da fala `BOSS6`, as linhas 10-15 / colunas 12-15 da 2ª tabela ficam iguais às de antes da fala, e `totem_pend = 0`. Roteiro inline, a partir de `st_fx5_a20.bin`.
- **Pendente:** nada.

## 6. Soco carregado saindo sozinho ao fechar a caixa
- **O que mudou:** no fim de `say()` (`main.c:4269`): `p_charge = 0; if (p_mode == M_AURA) p_mode = M_NORMAL;`.
- **Verificação:** `v10_y_segurado.py`.
  - A caixa abre com `p_charge = 200` e `M_AURA`, com o Y segurado. Depois solta o Y e fecha com A.
  - Resultado: `p_charge = 0` e nenhum golpe nos 30 quadros seguintes.
  - Controle: o mesmo estado sem o zero dispara o soco (`p_atk = 14`).
- **Pendente:** nada.

## 7. "Meu macarrããão!!" repetido
- **O que mudou:**
  - `intro_update` (`main.c:5174`): saiu o `say(SAY_SHOUT)` do momento em que o ET pega o pote. Fica só o do `intro_end`, quando o Dante levanta, que é a ordem do PROJETO.md e também vale quando a abertura é pulada com START;
  - `stage_init` (`4987`): saiu o `say_req = SAY_SHOUT + 1` do recomeço da fase 1. Isso vale para o CONTINUAR e também para morrer antes do totem.
- **Verificação:**
  - `v1_intro.py`: uma fala só na abertura (quadro 695), com o Dante de pé (`shots/fix/v1_fala_000740.png`);
  - fase 1 com game over e CONTINUAR (`log_fix_f1.txt`): a fase recomeça sem caixa de fala.
- **Pendente:** nada.

## 8. Sprites com pedaços do retrato ou do texto
- **O que mudou:**
  - Nova `say_hide()` (`main.c:4155`), chamada no começo de `say()` (`4203`). Ela esconde o que usa as colunas 6-11 da 1ª tabela:
    - a mãe (`S_MOM..+3`), o chinelo (`S_SLIP`) e a sombra (`sh_spr..+3`);
    - o prêmio e o pote (`S_AWARD`);
    - `S_FX`, `S_BIGFIST` e as bolas/gatos 63-66.
  - Tudo isso é redesenhado pelo laço no quadro seguinte. Os `#define S_MOM` e `S_SLIP` subiram para a linha 264.
  - **Chefes 96x96:** a fileira de baixo já ficava escondida (`S_SHIP+0..2`).
    - Em `vbl_game` (`~718`), a cópia do Skibidi ou do Vírus não roda com a caixa aberta (`w96 == 2`). Antes, a 3ª parte podia escrever por cima do texto, nas linhas 8-11. Era o caso do `SAY_VP2`, logo depois de `et_cur = 0xFFFF`.
    - Ao fechar, `et_sync96()` (`4140`) devolve o quadro inteiro antes de a fase continuar. Antes eram 3 VBlanks com o quadro errado.
  - **`port_vsave`:** antes de ler, espera as cópias pendentes (`vram_busy()`, `4109`) e desliga o `vbl_game` durante a leitura. É a correção 3.2 do 01_codigo.md.
- **Verificação:**
  - MAE1, MAE2 e MAE3 sem a mãe com retrato embaralhado: `shots/fix/_sheet_fase8.png` (a mãe some enquanto a caixa está aberta e volta depois);
  - Skibidi inteiro logo depois de fechar: `shots/fix/_sheet_skibidi.png`;
  - todas as falas da Matrix: `shots/fix/fx8/fx8_fala*.png`.
- **Pendente:**
  - a paleta 3 do retrato continua recolorindo o baú, as explosões e o lámen enquanto a caixa está aberta. Ficou fora do escopo deste pedido;
  - o `port_vsave` só faz diferença em bsnes ou no hardware: no snes9x os dois jeitos deram o mesmo resultado.

## 9. Barras do HUD virando fonte durante as falas
- **O que mudou:**
  - Ao abrir a caixa (`vbl_game`, `main.c:669-671`, mesmo VBlank da troca de base do BG3), as colunas 2, 3 e 29 das linhas 5-22 recebem `hud_zero`.
  - `msg_keep_bars()` (`793`) não copia as barras enquanto `say_on`. Antes o aviso as trazia de volta nas linhas 11-12.
  - O `draw_hud()` do fim de `say()` redesenha tudo. Vale também para a conversa `PH_TALK` da fase 1.
- **Verificação:**
  - antes, havia "1/" e tracinhos à esquerda (`shots/f1b_old/f1_004321.png`, print do teste antigo). Depois, limpo (`shots/fix/f1/f1_fala01_004069.png`);
  - todas as falas da fase 1: `shots/fix/_sheet_f1_falas.png`;
  - conversa final da fase 1: `shots/fix/_sheet_f1_conversa.png`.
- **Pendente:** nada.

## 10. Pote de macarrão do Sahur virando bloco de pixels
- **Causa encontrada:**
  - o pote (`award_lamen`) é copiado para o tile 6 (colunas 6-9, linhas 0-3 da 1ª tabela), que é o lugar dos **socos de energia**;
  - na fase 7 não há troca de roupa depois de pegar o pote, então nada devolvia esses tiles. Depois de pegar o pote, o soco de energia e o "brilho" passavam a desenhar o que estivesse ali: o pote ou o conteúdo devolvido pelo `port_vsave` da fala SHOUT;
  - o bloco translúcido de ~32x32 de `_z6.png` é o soco de energia (paleta translúcida) desenhando esses tiles;
  - a VRAM do pote **não muda** enquanto ele cai: conferido quadro a quadro com `v6_pote_sahur.py`.
- **O que mudou:**
  - ao pegar o pote na fase 7, e também com a mãe ou o pai, `fx_pend = 1` (`main.c:5953` e logo abaixo), que devolve os socos;
  - `say_hide()` esconde o `S_AWARD` durante o SHOUT;
  - `port_vsave` só lê a VRAM sem cópias pendentes (item 8).
- **Verificação:** `shots/fix/pote_fix/` e `shots/fix/_sheet_pote_fix_pos.png`, sem bloco depois de pegar o pote.
- **Pendente:**
  - **enquanto o pote cai**, o soco de energia do Dante desenha o pote em azul translúcido, porque os dois usam os mesmos tiles (`shots/fix/_sheet_pote.png`, quadros 4154/4274/4514). Isso não é lixo, mas é estranho;
  - para resolver, uma opção é esconder `S_FX` enquanto `award_st == 1`; outra é pôr o prêmio em outros tiles. Fica para decisão do autor;
  - não consegui reproduzir no snes9x a leitura "rasgada" do `port_vsave` antigo: uma variante sem a espera deu o mesmo resultado.

## 11. Retratos e nomes errados nas falas
- **O que mudou no main.c:**
  - `say_noname()` e `say_pp()` (`main.c:4167` e `4185`): no pós-jogo com a mãe ou o pai, as páginas de **narração sem nome** mostram o rosto de quem joga. São elas: AURA, WIN2-7, MAC, VIT, SOMB1, SOMB2 e VP2;
  - o rosto da mãe é o `dlg_port[6]` (M_HAPPY) e o do pai é o `say_port[SAY_VALTZ]` (V_TALK). Os dois vêm dos próprios dados, sem índice fixo;
  - no Espaço, com a mãe ou o pai, o `SAY_SHOUT` ("Dante / Meu macarrããão!!") não é mostrado ao pegar o pote (`5949`). Fica só "Recuperou o macarrão!", que agora sai com o rosto de quem joga.
- **Verificação:** `v11_mae.py` (Escola com `chr = 1`): "Você venceu o 67!" e "Vitória da família!" saem com o rosto da mãe (`shots/fix/_sheet_mae_falas.png`).
- **Pendente no `tools/dialog.py` (NÃO editei):**
  - as falas **com nome** "Dante" (BOSS1-6, TRIKE, RAGE7, SHOUT, VP1, VX1, VX3) têm o nome desenhado na própria página. Para o pós-jogo, é preciso criar variantes sem nome ou com o nome de quem joga. Com isso, `say_pp` pode trocar o retrato delas também;
  - FOTO1 está sem nome (`('FOTO1', 'g', 'D_CONF', '', ...)`): pôr `'Dante'`, como em FOTO2 e FOTO3;
  - continua o problema do 01_codigo.md 2.7: a mãe ou o pai podem entrar na fase final (main.c, `j == 8`), e as falas da Matrix saem com o Dante. Não estava na lista, não mexi.

---

## Arquivos
- `oheroz-snes/src/main.c` (único arquivo do jogo alterado).
- `revisao/teste/harness.py`: `SYM` lê `OHEROZ_SYM` (opcional).
- Novos em `revisao/teste/`:
  - `rom_fix/` (ROM e `.sym` testados, mais o `env.sh`);
  - roteiros `v1_intro.py`, `v2_codigo_hud.py`, `v3_fase1_inteira.py`, `v4_falas.py`, `v5_caverna_start.py`, `v6_pote_sahur.py`, `v6b_port_save.py`, `v7_matrix.py`, `v8_morte_virus.py`, `v9_pai_punho.py`, `v10_y_segurado.py`, `v11_mae.py`;
  - prints em `shots/fix/`.
