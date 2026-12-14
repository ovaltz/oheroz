# Revisão de código: oHeroz SNES (v0.32.3)

Revisor: Claude (só leitura; nenhum arquivo do jogo foi alterado).
Escopo: `src/main.c` (7221 linhas), `src/vram.asm`, `Makefile`, `src/gen.h` (referência), e, quando foi preciso para confirmar a causa, `tools/build_snes.py`, `tools/stage6.py`, `tools/outfits.py` e os binários em `gfx/`.
As linhas citadas são as de `src/main.c` lidas em 29/10/2026.

Legenda: **Gravidade** alta/média/baixa · **Confiança** alta (verificado no código ou nos dados), média (o código indica, falta ver no emulador), baixa (suposição).

---

## 1. Pendências conhecidas

### 1.1 Aranha do Minecraft (área 19): "bug visual"

Não existe print. Encontrei **quatro defeitos reais** que afetam a aranha. O primeiro é o mais visível e o mais provável de ser o que foi visto.

#### 1.1.a Abrir o START na caverna joga pedaços do Skibidi em cima da aranha e do esqueleto. Gravidade alta, confiança alta.
- `main.c:3828-3829` (`stage_video`) e `main.c:4172-4173` (`say`) fazem `et_cur = 0xFFFF` sempre, até em área sem chefe.
- Em `vbl_game` (`main.c:709-719`), `et_want (0) != et_cur` dispara a cópia do quadro 0 do chefe. Com `cur_stage == 6`, esse quadro é o Skibidi 96x96, copiado em 3 partes para as **linhas 0-11, colunas 0-11 da 2ª tabela**.
- Na `obj2_6b`, essa região guarda o seguinte (conferido renderizando `gfx/obj2_6b.bin`):
  - topo do esqueleto andando (tile 264) e machucado (tile 328);
  - flecha (tile 356);
  - pernas do machucado (tiles 352/354);
  - **metade de cima dos quadros 64x64 da aranha** (tiles 384/392, linhas 8-11).
- A arte da aranha ocupa só os ~20 px de baixo do quadro 64x64. Depois do START, a parte de cima do quadro passa a ter a base do Skibidi pintada com a paleta do inimigo: um "borrão" em cima da aranha, e o esqueleto com o tronco trocado em um dos dois passos.
- **O mesmo acontece no Espaço (áreas 22/23):**
  - `stage_select_data` liga `s7_air = 1` em todas as áreas da fase 7;
  - a cópia do Bombardiro (128x64) ocupa as linhas 0-7 da 2ª tabela inteira e apaga os ETs verdes (tiles 264/268/328/332/364).
- Também afeta a área 30 (Minecraft possuído).
- Não afeta as fases 1-5: os minions ficam nas colunas 8-15, e a cópia 64x64 ou 64x48 só escreve nas colunas 0-7.
- **Correção:** só invalidar o quadro do chefe quando há chefe.
  ```c
  /* stage_video() (linha ~3829) e say() (linha ~4172), no lugar de et_cur = 0xFFFF; */
  if (phase >= PH_BOSSIN || arena_area(cur_area) || kid_mode) { et_cur = 0xFFFF; et_half = 0; }
  else et_cur = et_want;      /* a 2a tabela acabou de voltar inteira da ROM (s_obj2) */
  ```
  Com isso, o triciclo (área 15) deixa de reenviar o `et_5t` depois da caixa. Para manter esse caso, somar `|| s_auto` à condição.

#### 1.1.b Caixa de dano e de "pulo na cabeça" ~26 px acima da aranha. Gravidade média, confiança alta.
- `main.c:2186`: inimigo grande usa a caixa `bx0 = ex+14 .. ex+50`, `by0 = ey+18 .. ey+64`.
- Pela folha (`stage6.py:323`, 30 px de largura, âncora `foot`) e pela renderização, a aranha visível ocupa só `y ≈ ey+43 .. ey+61`.
- Efeitos:
  - o Dante toma dano encostando no "ar" acima dela;
  - o pisão na cabeça (`stomp_hits`, que testa os pés entre `by0-2` e `by0+16`) quica uns 10-25 px acima da aranha;
  - os socos acertam o vazio acima dela.
- **Correção:** caixa própria para a aranha.
  ```c
  if (big) { bx0 = ex + 14; bx1 = ex + 50; by0 = ey + 18; by1 = ey + 64; }
  else     { bx0 = ex + 4;  bx1 = ex + 28; by0 = ey + 2;  by1 = ey + 32; }
  if (big && cur_stage == 6 && cur_area == 19) { bx0 = ex + 16; bx1 = ex + 48; by0 = ey + 40; }   /* aranha: so os 24 px de baixo */
  ```

#### 1.1.c Acertada no ar, ela "teleporta" para o chão e depois escorrega 80 px. Gravidade baixa, confiança alta.
- `main.c:2218`: `if (st == E_HOP) ey = d[...+1];` faz a queda instantânea.
- `main.c:2168`: o deslize do casco da tartaruga vale para **todo** inimigo com bit `kind` (tubarão, carrinho, bomba, raptor, disco, aranha). São 4 px por quadro durante 20 quadros.
- **Correção:**
  - restringir o deslize a `cur_stage == 2 && !big`;
  - na aranha, deixar cair com gravidade: um novo estado `E_FALLK` que reaproveita o ramo `E_HOP` sem o avanço horizontal.

#### 1.1.d Sem quadro de pulo. Gravidade baixa, confiança alta.
- No pulo, ela usa a animação de andar (`main.c:2238`).
- A folha `aranha_b.jpg` tem 5 quadros (`SPIDER_BOX`), e só os índices 1 e 2 são usados. O 4º quadro, mais alto (824,241-1114,491), parece ser um pulo.
- **Sugestão:** gerar `SH_J` no `obj2_6b`. Não há espaço livre nas linhas 8-15; usaria o lugar do quadro W1 durante `E_HOP`, ou outra região.

#### 1.1.e Achado vizinho: pernas do esqueleto e do ET verde machucados são lixo. Gravidade média, confiança alta.
- `minion_draw` (`main.c:315`) só troca as pernas do quadro machucado (`f == 2`) na fase 4.
- Nas fases 6 e 7 (e nas possuídas), o build **não grava** as pernas do `M_HURT` (`build_snes.py:1659`, `if n != 'M_HURT'`).
- Os tiles 352/354 contêm o que estiver ali: o pé do Skibidi na folha da fase 6 (visível na renderização), ou o quadro do chefe.
- **Correção:**
  ```c
  if (cur_stage >= 4 && f == 2) f = 0;      /* machucado usa as pernas do quadro 0 (so as fases 1 e 2 tem pernas proprias) */
  ```

### 1.2 Créditos do Sahur: barras roxas no fundo. Gravidade média, confiança alta (verificado nos dados)

- **Causa: a própria imagem.** O recorte de `ref/f7/cofre_sala.jpg` (`build_snes.py:2005`, `crop((176, 0, 1200, 768))`) inclui a borda **magenta** da arte.
- Ao renderizar `gfx/pic_cofre_til.bin` com a paleta `pic_cofre_pal.bin`:
  - as linhas 0-9 e 182-191 da imagem (256 px de largura) são 100% cores (248,0,248);
  - nenhuma outra imagem tem isso (conferi as 13 `pic_*`).
- No jogo elas ficam nas linhas 16-25 e 198-207 da tela.
- `credits_run` chama `dim_bg1(1)`, que subtrai a cor fixa (17,17,17), ou seja 136 em 8 bits. O magenta vira (112,0,112): **roxo**. Por isso "barras roxas".
- Não é BG/HDMA/CGRAM: o mapa, a paleta e os registradores de `pic_load` estão corretos.
- **Correção no build** (fora do `main.c`), uma das duas opções:
  ```python
  # a) recortar sem a borda (10 px da imagem final = ~40 px da original)
  ('pic_cofre', Image.open('ref/f7/cofre_sala.jpg').convert('RGB').crop((176, 40, 1200, 728)).resize((256, 192), Image.LANCZOS)),
  # b) ou, antes de quantizar, trocar magenta por preto em encode_picture():
  a = np.array(im); m = (a[...,0] > 180) & (a[...,1] < 80) & (a[...,2] > 180); a[m] = 0; im = Image.fromarray(a)
  ```
- **Melhoria extra (`main.c:6314`, `dim_bg1`):** a subtração de 136 também muda o tom da imagem (tudo puxa para azul ou roxo). Para escurecer sem mudar a cor, usar "soma com metade" e cor fixa preta:
  ```c
  if (on) { REG_CGADSUB = 0x41; REG_COLDATA = 0xE0; }   /* (cor + preto) / 2 = metade do brilho, sem mudar o tom */
  ```
  Vale também para o título e os créditos finais. Precisa de conferência visual: pode ficar mais claro que hoje.

### 1.3 Morte no Vírus recomeça na luta do pai. Gravidade alta (frustra criança), confiança alta

- **Causa:**
  - `play_stage` (`main.c:6248`) chama `stage_select_data(cur_area)` ao morrer;
  - `stage_select_data` (`main.c:4499`) zera `b96` e põe `s_et = et_8v` e `boss_max = HP_VP`;
  - `stage_init` (`main.c:4816`) põe `et_bar = 1`.
  - O resultado é o pai possuído de novo.
- **Proposta: checkpoint `vir_cp`.**
  ```c
  u16 vir_cp;                                   /* global; main(): vir_cp = 0; */

  /* fin_win(), no bloco "cur_stage == 8 && timer == 30" (linha ~5629, onde b96 = 1): */
  vir_cp = 1;

  /* stage_select_data(), linha 4499: */
  b96 = (n == AREA_FVAZ && vir_cp) ? 1 : 0;
  dad_x = b96 ? ARENA_X + 40 : -200;            /* o pai caido continua no chao */
  /* ... e no else de fin_on (linha 4540): */
  else { s_et = b96 ? (u8 *)&et_8xa : (u8 *)&et_8v; s_obj2 = (u8 *)&obj2_8; s_objpal = (u8 *)&obj_pal_8; boss_max = b96 ? HP_VX : HP_VP; }

  /* stage_init(), DEPOIS da linha 4880 (etpal_pend = 0;): */
  if (b96) { etpal_src = (u8 *)&vx_pal_a; etpal_pend = 1; }

  /* play_stage(): no inicio (junto de checkpoint = 0) e no CONTINUAR do game over: */
  vir_cp = 0;
  ```
- Com isso, `stage_init` mantém `et_bar = 2` (a linha 4816 só vale para `!b96`), e `et_hp = HP_VX`.
- Ao chegar na arena (`checkpoint == 2`), o `PH_BOSSIN` põe o Vírus em `ES_FALL`, e o ramo `b96` de `boss8_update` refaz a sombra saindo do pai e a fala `SAY_VX1`. São uns 6 s de introdução: aceitável e coerente.
- `etpal_fix` já cobre a paleta do Vírus no START.
- **Problema relacionado (gravidade média, confiança alta):**
  - os blocos do Vírus (`pr_k == 4`) continuam caindo e dando dano depois do golpe final;
  - `pr_update` (`main.c:2511`) não testa a fase, e o golpe final não limpa os projéteis (`main.c:5222-5236`);
  - durante a cena da mãe (`PH_WIN`), um bloco pode matar o Dante e mandar de volta à luta.
  - **Correção:** em `fin_hit`, no bloco do golpe final, `pr_on[0] = 0; pr_on[1] = 0;`, e em `pr_update` só dar dano com `phase == PH_BOSS` (como já fazem os outros tipos).
- **Sugestão de design:** CONTINUAR do game over na fase final volta para a área 26, e o jogador refaz 5 chefes, o Sahur, o pai e o Vírus. Para o filho, talvez `stage_select_data(fin_on ? cur_area : n)`. Decisão do autor.

### 1.4 Arte do Dragon Ball loiro sem uso (`ssj_transforma`, `ssj_soco`). Confiança alta

- **Situação:**
  - existem só `ref/f9/ssj_transforma.jpg` e `ssj_soco.jpg`;
  - **não há símbolo no `gen.h`**: só `dante_ssj`, `dante_ssj_x`, `ssj_pal` e `ssj_icon`;
  - `OF.build_ssj` (`outfits.py:361`) lê só `ssj_base` e `ssj_chutes`.
- **Onde ligar:**
  - **Transformação** (`ssj_transforma`). Reaproveitar o mecanismo da troca de roupa (`tf_t`, quadros `F_TF0+`):
    - build: gerar `ssj_tf` com `N_TF` quadros de 48x48 (1152 bytes cada), na paleta `ssj_pal`, e somar à lista `small`;
    - C:
    ```c
    u8 *tf_src; u16 tf_ssj;                       /* main(): tf_src = (u8 *)&dante_tf; tf_ssj = 0; */
    /* vbl_game, linha 694: */
    if (dante_want >= F_TF0) p = tf_src + (dante_want - F_TF0) * 1152;
    /* player_update, linha 1669 (no lugar da ativacao imediata): */
    if (p_charge >= CH_MED && p_pow >= 3 && !ssj_t && !tf_t) {
        p_pow -= 3; tf_t = 1; tf_ssj = 1; tf_src = (u8 *)&ssj_tf;
        dpal_src = (u8 *)&ssj_pal; pal_pend |= 1; sfx(SFX_PODER);
    }
    /* fim da transformacao, linha 1523: */
    if (tf_t >= N_TF * 3) { tf_t = 0; if (tf_ssj) { tf_ssj = 0; tf_src = (u8 *)&dante_tf; ssj_start(); } else apply_outfit(tf_to); ... }
    /* ssj_start() = o bloco atual das linhas 1671-1679. L/R, stage_menu e stage_init: tf_src = (u8 *)&dante_tf; */
    ```
  - **Soco dourado** (`ssj_soco`). Duas opções:
    1. Projétil. Gerar `ssj_fx` (bloco de 64x64 no formato do `mm_fx`/`db_fx`, com os punhos nas posições T_FIST0/1/2/3). Ao virar loiro, `fx_src = (u8 *)&ssj_fx; fx_pend = 1;`; ao acabar, `fx_src = 0; fx_pend = 1;`. Hoje a paleta dourada (`gold_epal`) já pinta o punho normal.
    2. Quadros de soco. Usar a arte como `JAB`/`MED`/`BIG` no `SSJ_BOX` de `build_ssj` (hoje vêm do `ssj_base`). Não mexe no C.
- **Bug relacionado (gravidade baixa, confiança alta):** abrir o START no loiro cancela o loiro e gasta a energia. `stage_video` chama `apply_outfit`, que zera `ssj_t` (`main.c:987`). Para manter, guardar e devolver `ssj_t` em `stage_video` (e reaplicar `dante_ssj`, `ssj_pal`, `ssj_icon`).

---

## 2. Caça a bugs (armadilhas do 816-tcc e estado)

### 2.1 Projéteis do pai possuído e do Vírus são invisíveis. Gravidade alta, confiança alta (código)
- `pr_draw()` só é chamado em `et_draw` para `cur_stage == 7` (`main.c:3614`) e `== 2` (`main.c:3635`).
- No `cur_stage == 8`:
  - o pai cai no ramo `cur_stage >= 3` (`main.c:3627-3631`);
  - o Vírus cai no ramo `b96` (`main.c:3607-3611`);
  - os dois retornam com `spr_hide(S_RAY)`.
- Por isso o punho verde (`pr_k 3`, T8_FIST) e a chuva de blocos (`pr_k 4`, T8_CUBE) andam e dão dano **sem aparecer**.
- **Correção:**
  ```c
  if (cur_stage == 8) { dad_draw(); pr_draw(); }          /* linha 3605 */
  /* e nos ramos b96 / cur_stage>=3 / ES_TENT: so esconder S_RAY quando cur_stage != 8 */
  if (cur_stage != 8) spr_hide(S_RAY);
  ```
- Os tiles 268/332 ficam nas colunas 12-15 da 2ª tabela, longe do pai (colunas 0-7) e do Vírus (colunas 0-11). Não há conflito.

### 2.2 `say_on` não é inicializado em `main()`. Gravidade alta se a RAM não começar zerada, confiança alta
- `say_on` é lido por `vbl_game`:
  - `bar_pending && !say_on` (`main.c:761`);
  - destino do retrato (`main.c:668`);
  - seta (`main.c:684`).
- Só é escrito dentro de `say()`.
- Se a RAM vier com lixo diferente de zero:
  - o HUD não é desenhado até a 1ª fala (entrando por código direto numa fase, a fase inteira fica sem HUD);
  - na conversa do fim da fase 1, o retrato vai para o lugar errado.
- **Correção:** somar `say_on = 0; dlg_pend = 0; msg_pending = 0; vbl_turn = 0;` na linha de inicialização de `main()`.
- O restante das globais foi conferido por script: todas são escritas antes de serem lidas. As exceções são `tn_round` (nunca usada) e `vbl_turn` (inofensiva).

### 2.3 Condições que misturam `&&` com `||`. Gravidade média (risco), confiança média
- Nenhuma está comprovadamente errada hoje, porque os testes de bot passaram. Mas é exatamente o padrão que já gerou código errado (v0.13 e v0.14).
- Ordem de prioridade para refatorar com `if`s simples ou funções auxiliares:

| Linha | Onde | Risco se errar |
|---|---|---|
| 2197-2203 | acerto em inimigo: `t && (... \|\| (dmg = f()) != 0 \|\| ... \|\| (atk_on && ... && (dmg = melee_dmg())))` com **atribuição dentro da condição** | o pior caso: dano errado ou acerto fantasma. Trocar por `dmg = enemy_hit(bx0,bx1,by0,by1)` com ifs em sequência |
| 1813 | chão e plataforma de mão única: `(f & 1) \|\| ((f & 2) && ...)` | cair pelo chão |
| 1737 | dash: `((A) \|\| k) && dash_ok && ... && (p_ground \|\| (p_airdash && airdash_unlocked))` | dash no ar sem o poder |
| 2222-2223 | dano de contato do inimigo | dano fantasma |
| 2168 | deslize no atordoamento (ver 1.1.c) | — |
| 1314-1315 | chute da bola | — |
| 6106-6107, 6115, 6130 | `stage_run`: quem atualiza em cada fase | travar a cena |
| 2795, 2831, 2899, 3024, 3606, 3628, 5447, 5457, 5540, 6854, 684, 693, 1780, 2007, 2232, 2239 | condições menores de IA ou desenho | baixo |

### 2.4 Declaração fora do começo do bloco. Gravidade baixa, confiança alta
- `main.c:832-834` (`camera_update`): `if (in_room) {...}` vem antes de `s16 tx; u16 col, c;`. É a única do arquivo (conferido por script que ignora strings e comentários).
- **Correção:** mover o `if (in_room)` para depois das declarações.

### 2.5 Ponteiros de bancos diferentes. Sem achado
- Não há comparação `ptr == ptr`. Só testes de nulo (`if (fx_src)`, `if (icon_src)`, `if (head_src)`, `if (award_pal)`), seguros porque os dados de ROM ficam em `$8000-$FFFF`.
- Toda aritmética de ponteiro fica dentro de um objeto de até 32 KB (maior: `et_7a`/`et_7ap` = 32768 exatos; `say_pages`/`say_pages2` = 30240).

### 2.6 Arrays fora do limite e contadores u8. Sem achado grave
- Conferidos:
  - `fb_pos[34]` (área até 32), `fin_stage[8]`, `ltr_tab`/`ltr_txt`, `hrt_tab`;
  - `str_spr[6]` (n chega a 5), `tmap` (linha máxima 27), `msgbuf`, `port_save[576]`, `dlgmap`.
- Não há contadores `u8`: todos são `u16`. `frame` (u16) volta a zero depois de ~36 min, sem efeito visível.
- `e_timer[i] = r16` (`main.c:2141`) grava distância negativa num `u16`. Hoje o valor não é lido em `E_HOP`, mas o comentário engana: trocar por `e_timer[i] = 0`.

### 2.7 Estado entre fases, game over e personagens
- **Pais podem entrar na fase final no pós-jogo. Gravidade média, confiança alta.**
  - `main.c:7212-7216` não testa `chr`. Com a mãe jogando, a cena final mostra duas mães: o chinelo da mãe da cena e o do jogador usam os mesmos tiles dos socos (cols 6-13).
  - As falas também ficam erradas ("Pai?! Sou eu, o Dante!").
  - **Correção:** `if (j == 8) { if (chr) { chr = 0; unlocks_apply(); } fin_end = 0; ... }`.
- **Vírus ao trocar de barra** (`main.c:5513`): troca `s_et` sem `et_half = 0`. Se a troca cair no meio de uma cópia em 3 partes, o terço de cima fica com o quadro antigo até a próxima troca. Gravidade baixa, confiança alta. **Correção:** somar `et_half = 0;`.
- **Linkfile com `src/main.obj` duas vezes.** O `main.asm` gerado entra também como fonte `.asm`. Hoje funciona, mas ao dividir em vários `.c` cada `.asm` gerado vai duplicar. Ver item 4.
- **Fala na luta com chefe 96x96 (Skibidi, Vírus):** `say()` esconde S_SHIP+0..2, e a fileira de baixo do chefe some durante a caixa. É intencional, porque o texto usa as linhas 8-11 da 2ª tabela.
- Resets ao reentrar numa fase: `stage_init` reinicia praticamente tudo que importa (conferido variável por variável). Ficam de fora `p_str`/`p_strhit`, `st_safe` e `p_wj`, que se esgotam sozinhos: sem efeito prático.

---

## 3. VRAM e OAM compartilhadas

### 3.1 Barras do HUD viram lixo durante a caixa de fala. Gravidade média, confiança média-alta (falta ver no emulador)
- Ao abrir a caixa, `REG_BG34NBA = 0x01` (`main.c:663`) muda a base de tiles do BG3 de 0x2000 para 0x1000.
- O `dlgmap` só cobre as linhas 0-9 do mapa. As barras verticais (colunas 2, 3 e 29, linhas 5-22) continuam apontando para os tiles 17-21 (`HUD_VBAR`), que com a base nova são **dados da 2ª tabela de sprites** (0x1088 = tile 264, minion/oValtz) lidos como 2bpp.
- As linhas 11-12 do aviso também, por causa de `msg_keep_bars`.
- **Correção** (em `say()`, antes de `say_on = 1`):
  ```c
  for (i = 0; i < HUD_COL_N; i++) { hcol[0][i] = 0; hcol[1][i] = 0; hcol[2][i] = 0; }
  bar_pending = 1;
  WaitForVBlank(); WaitForVBlank();      /* o HUD vazio sobe antes da troca de base; draw_hud() no fim devolve tudo */
  ```
- O tile 0 da base nova já é limpo (`vram_fill(VR_OBJ2, 0, 16)`).
- O mesmo vale para a conversa `PH_TALK` da fase 1 (`main.c:6037`).

### 3.2 `port_vsave` pode ler a VRAM fora do VBlank. Gravidade média, confiança média
- `main.c:4095-4107` lê 48 words por VBlank em C, **com `vbl_on` ainda ligado**.
- Se no mesmo VBlank o `vbl_game` fizer uma cópia grande, a leitura passa do fim do VBlank. Exemplos de cópia grande:
  - `fx_pend` de 2048 bytes, logo antes de `say()` em `fin_win:5645` e `kidnap_update:5138`;
  - quadro do Dante (1152 bytes).
- Fora do VBlank, a leitura de `$2139` devolve lixo, e esse lixo é "devolvido" às colunas 6-11 da 1ª tabela ao fechar a caixa. É o mesmo tipo de quadrado de glitch da v0.32.3.
- O snes9x costuma tolerar; bsnes e hardware real, não.
- **Correção:** esvaziar as cópias pendentes e desligar o `vbl_game` durante a leitura.
  ```c
  void port_vsave(void)
  {
      ...
      while (fx_pend || award_pend || ship_pend || icon_pend || dante_want != dante_cur) WaitForVBlank();
      vbl_on = 0;                               /* so o OAM no NMI: sobra VBlank para ler */
      ... (laco atual) ...
      vbl_on = 1;
  }
  ```
  Alternativa mais segura: `REG_INIDISP = 0x80` (tela apagada) durante as 12 leituras. São 12 quadros de tela preta antes da caixa; dá para trocar por 24 words por VBlank.

### 3.3 Mapa do que a caixa de fala sobrescreve (2ª tabela, linhas 8-11)
- O texto vai de 0x1808 a 0x1B50 e a moldura de 0x1B80 a 0x1BD0.
- Escondidos de propósito: o avião da fase 1 e o croc.
- **Não escondidos**, mostram lixo se estiverem na tela durante a caixa:

| O quê | Tile | Quando aparece |
|---|---|---|
| raio do ET | 396 | fase 1 |
| bomba do Sahur e bola do 67 | `T2_BALL` 398 | fala `SAY_RAGE7` com bomba no ar |
| totem | 428, linhas 10-11 | fases 1-2 |
| tartaruga | 384-392 | — |
| inimigos grandes 64x64 | 384/392 | — |

- Tudo volta ao fechar (`main.c:4160-4163`). Hoje nenhuma fala acontece com esses objetos na tela, exceto a bomba em `SAY_RAGE7`. Gravidade baixa.

### 3.4 Totem copiado em arena das fases 3-7. Gravidade baixa, confiança média
- `totem_pend = (checkpoint != 0)` (`main.c:3833`, `4174`, `4823`) também vale com `checkpoint == 2` nas fases 3-7.
- A cópia vai para as linhas 10-15, colunas 12-15 da 2ª tabela, que nas fases 3-7 é a metade direita do quadro W1 do inimigo grande.
- Hoje não aparece: não há inimigo na arena e `draw_totem` esconde. Mas é escrita desnecessária.
- **Correção:** `totem_pend = (checkpoint != 0 && cur_stage < 3);`.

---

## 4. Plano de organização do `main.c` (só plano, não executar)

### 4.1 Blocos atuais (linhas aproximadas)

| Linhas | Assunto | Arquivo proposto |
|---|---|---|
| 1-325 | `#define`, globais, protótipos, tabelas | `game.h` (defines + `extern` + protótipos) e `globals.c` (definições) |
| 326-541 | som, `spr`, `draw_dante`, HUD (`bar_col`, `draw_hud`), ufo/ET/avião/oValtz | `sprites.c`, `hud.c` |
| 542-852 | VRAM, `vbl_game`, avisos (`msg_*`), `flags_at`, câmera | `video.c` |
| 854-1121 | golpes, carga, tiros, `apply_outfit`, soco esticado, gatos | `player_atk.c` |
| 1122-1442, 1954-2017 | bola, letras, corações, marreta, bolas/gatos, itens | `items.c` |
| 1443-1952 | `player_hurt`, `player_update`, `player_draw` | `player.c` |
| 2018-2347 | inimigos, bomba, `punch_hits`, `touches_dante` | `enemies.c` |
| 2349-3419 | chefes 1-6 (+ `pr_*`) | `boss1_3.c`, `boss4_6.c` |
| 3420-3583 | triciclo e pterodátilo | `trike.c` |
| 3584-3656 | `et_draw`, explosão | `boss_common.c` |
| 3657-3747 | telas de imagem, título, intro antiga | `screens.c` |
| 3748-3970 | totem, `stage_video`, salas, baús, porta-retrato | `stage.c` |
| 3972-4181 | nave, raio, retrato, caixa de fala (`say`, `port_vsave`) | `dialog.c` |
| 4183-4406 | chefe 7 (Sahur) | `boss7.c` |
| 4407-4930 | áreas, música, `stage_select_data`, `stage_init` | `stage.c` (ou `stage_data.c` para o `switch`) |
| 4930-5088 | menu da fase, abertura | `stage.c` / `cutscene.c` |
| 5090-5670 | sequestro, fase final, chefe 8, especial, `fin_win` | `final.c` |
| 5671-6149 | `stage_run` | `stage_run.c` |
| 6151-6256 | game over, cursor, `play_stage` | `flow.c` |
| 6258-6729 | textos Mode 3, `remap`, desbloqueios, senha, configurações, menus | `menus.c`, `password.c` |
| 6730-7152 | créditos, finais, `pic_say`, `chr_menu`, `select_run` | `endings.c`, `select.c` |
| 7154-7221 | `main()` | `main.c` |

### 4.2 Como dividir com o 816-tcc e o PVSnesLib
1. **Cabeçalho único `game.h`.** Todos os `#define` e **um `extern` para cada global**, com o mesmo tipo e tamanho de array (`extern u16 e_x[N_ENEMIES];`), mais os protótipos de **todas** as funções.
   - O 816-tcc não confere tipos entre arquivos: um `extern` com tipo errado gera acesso errado em silêncio.
   - Incluir `gen.h` e os `res/*.h` só pelo `game.h`.
2. **Definições num lugar só (`globals.c`).** Inclui as tabelas `const`: hoje o 816-tcc as põe em RAM inicializada (`globram.data`, ver `main.asm:81203`), copiada pelo crt0. Se uma tabela for definida em dois `.c`, vira símbolo duplicado no link.
   - Não usar `static` com o mesmo nome em arquivos diferentes: WLA pode acusar rótulo duplicado. Suposição; dar nomes únicos.
3. **A inicialização continua toda em `main()`.** O crt0 não zera a `.bss`.
4. **Bancos e 32 KB.** Cada função já vai para uma seção `SUPERFREE` própria (`.nome_funcaotext_0x..`), então dividir em arquivos não muda o limite. O limite é **por função**. As maiores hoje (linhas de asm):

| Função | Linhas de asm | Tamanho estimado |
|---|---|---|
| `enemies_update` | 4961 | ~12-15 KB |
| `stage_run` | 4728 | — |
| `player_update` | 3574 | — |
| `boss8_update` | 3045 | — |
| `stage_select_data` | 2888 | — |

   - Folga boa. Se alguma crescer muito, quebrar em sub-funções.
5. **Makefile.** O `snes_rules` do PVSnesLib 4.x junta sozinho os `*.c`/`*.asm` da pasta (o `linkfile` lista `src/main.obj` e `src/vram.obj`); novos `src/*.c` devem entrar sem mexer no Makefile.
   - Suposição a conferir no `snes_rules`: o `main.asm` gerado já aparece **duas vezes** no `linkfile`. Antes de dividir, rodar `make clean` e ver se a regra de fontes `.asm` não está pegando os `.asm` gerados pelo compilador. Se estiver, mover o `vram.asm` para `asm/` e limitar `SFILES` a essa pasta.
   - Lembrar: `touch` em todos os `.c` (ou só no que inclui `gen.h`) depois do `build_snes.py`. Com vários arquivos, vale pôr `$(wildcard src/*.c): src/gen.h` no Makefile.
6. **Ordem segura de execução:**
   1. criar o `game.h` e compilar o `main.c` incluindo ele (sem mover nada);
   2. mover as globais para `globals.c`;
   3. mover um bloco por vez, do menos acoplado para o mais acoplado: `password.c` → `menus.c` → `endings.c` → `trike.c` → `boss*.c` → `enemies.c` → `dialog.c` → `video.c` (por último, porque o `vbl_game` roda no NMI);
   4. depois de cada passo, `make` e uma rodada de teste (bots ou manual) na fase afetada.
   - O ROM não vai ficar idêntico byte a byte (endereços mudam). Comparar comportamento, não binário.
7. **Não mudar nada além do lugar do código nessa etapa.** As correções deste relatório entram em commits separados, antes ou depois.

---

## Resumo (10 linhas)

1. **Aranha:** ao abrir o START na caverna, `stage_video` e `say` forçam `et_cur = 0xFFFF` e o quadro do Skibidi sobrescreve os tiles da aranha e do esqueleto. O mesmo destrói os ETs verdes no Espaço (Bombardiro). Correção de 1 linha (1.1.a).
2. Aranha também tem a caixa de dano ~26 px acima do desenho, cai do pulo instantaneamente e escorrega como o casco da tartaruga (1.1.b-c).
3. **Barras roxas dos créditos:** borda magenta dentro de `pic_cofre` (10 px em cima e embaixo, confirmado nos dados), que vira roxo com `dim_bg1`. Corrigir o recorte no `build_snes.py`.
4. **Vírus:** `stage_select_data` zera `b96` ao morrer. Proposta de `vir_cp` com código pronto. Os blocos dele também podem matar durante a cena da mãe.
5. **Loiro:** `ssj_transforma`/`ssj_soco` não existem no `gen.h`. Proposta de ligar pela transformação (`tf_src`/`tf_ssj`) e pelo `fx_src`.
6. **Bug novo, alto:** o punho do pai possuído e a chuva de blocos do Vírus são invisíveis (`pr_draw` não é chamado na fase 8).
7. **Bug novo:** `say_on` não é inicializado em `main()`. O HUD pode sumir até a primeira fala.
8. Durante as caixas de fala, as barras verticais do HUD apontam para os tiles de sprite (troca de base do BG3). `port_vsave` pode ler a VRAM fora do VBlank.
9. Há ~25 condições com `&&`/`||` misturados. As de maior risco são o acerto em inimigo (com atribuição dentro), o chão e o dash. Só uma declaração fora do lugar (`camera_update`).
10. Divisão do `main.c` em ~20 arquivos é viável: `game.h` com `extern` e protótipos, globais num `globals.c`, limite de 32 KB é por função (folga boa). Atenção ao `main.obj` duplicado no `linkfile`.
