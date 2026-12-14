# 04 — Teste geral do oHeroz (ROM v0.32.3) com bot libretro

Data: 29/10/2026. ROM testada: `oheroz-snes/oheroz.sfc`, com símbolos de `oheroz.sym`. Core principal: snes9x_libretro. O bsnes_libretro foi usado só para conferir a fase 1 na tela (veja a nota no fim). Nenhum arquivo do jogo foi alterado.

Pasta de trabalho: `revisao/teste/`. Todos os caminhos abaixo partem dela. Os PNGs estão em escala 2x (512x448).

---

## 1. O que foi coberto

| Parte | Resultado |
|---|---|
| Boot, título, menu (COMEÇAR / CONFIGURAÇÕES / CÓDIGO), configurações (troca de controle 1-2-3) | ok (`shots/f1/00..05_*.png`, `shots/_sheet_menus.png`) |
| Abertura da fase 1 (lámen, disco, ET, "Meu macarrããão!!") | ok (`shots/_sheet_intro.png`) |
| Fase 1 inteira com o bot, sem modo deus: minions, checkpoint, ET, passinho, Sahur no Bombardiro, oValtz, nave-mãe, conversa com a mãe, saída | completa, sem travar (`shots/_sheet_f1b_0..3.png`, `log_f1b.txt`) |
| Escola, Praia, Shopping, Parque (com o triciclo) e Minecraft: todas as áreas, o chefe, o prêmio e a nova roupa | as 5 completas com modo deus (`shots/_sheet_st0*`, `st1_*`, `st3_*`, `st4_*`, `st5_*`) |
| Espaço (lua, base e Sahur: avião + a pé), créditos, casa, cozinha e cena do sequestro | completo (`shots/_sheet_st2_*`, `shots/_sheet_cred_0.png`) |
| Matrix: 67, Bluey, Shin, T-Rex e Skibidi possuídos, Sahur possuído, oValtz possuído, Vírus, mãe com o chinelo, resgate, créditos finais, jantar e "FIM" | completo (`shots/_sheet_st6*`, `shots/_sheet_final_0.png`) |
| Código de save: digitar, código certo, código errado, ida e volta (o código mostrado no menu é igual ao digitado) | ok (`shots/_sheet_code.png`) |
| Morrer e voltar no checkpoint; game over → CONTINUAR (volta ao início da fase com 3 vidas) | ok (`shots/_sheet_morte.png`) |
| Troca de roupa com L/R (no chão e no ar), X em cada roupa, menu START na fase, VOLTAR AO MAPA | ok (`shots/_sheet_roupa.png`) |
| Quedas de quadros | nenhuma. Fora de hitstop e de caixa de fala, o contador `frame` sobe sempre 30 por segundo (triciclo, caverna, Shin, sala final) |
| Travamentos (quadro idêntico por 240 frames ou mais) | nenhum em nenhuma fase |

**Como cada fase foi alcançada:** a Escola e as fases do mapa pelo atalho SELECT no título. O Espaço pelo código `2973538764` (5 chefes e todos os poderes). A Matrix pelo código `2357420488` (tudo, com a fase final liberada). Os dois códigos foram gerados por `pw_code()` no harness e o jogo aceitou os dois.

---

## 2. Problemas encontrados

Gravidade: **Alta** = estraga a experiência ou aparece em momento importante. **Média** = visível e repetido. **Baixa** = acabamento.

### P1. HUD quebrado ao entrar por CÓDIGO (ou pelo atalho SELECT) até a primeira caixa de fala. Gravidade: **Alta**
- **O que se vê:** só aparecem o retrato e um toco da barra de vida. Faltam o "X3", a barra inteira e a barra de poder. Às vezes sobra um pedaço verde ou amarelo solto no meio da tela. Na Escola fica assim por todas as áreas, até a fala da luta com o 67. Em todas as fases do mapa, o HUD só aparece certo quando abre a primeira fala.
- **Causa (confirmada pela RAM):** `say_on` não é zerada em `main()` e começa com lixo (`0x5555`). Em `vbl_game`, a linha `if (bar_pending && !say_on)` (main.c:761) então nunca redesenha o HUD (`bar_pending=1`). Pelo caminho normal funciona porque a abertura da fase 1 chama `say()`, e ela zera `say_on`. Quem desliga o jogo e volta pelo código cai sempre nesse caso. `say_on` também decide a paleta do retrato (main.c:672) e o `draw_portrait` (main.c:4025).
- **Correção sugerida:** `say_on = 0;` em `main()`, junto das outras inicializações.
- **Evidência:** `shots/hud_bug_codigo.png`, `shots/st0/st0_003705.png`, `shots/_sheet_st0_0.png`, `shots/roupa/r00_inicio.png`. Para comparar, a fase 1 pelo caminho normal: `shots/f1b/f1_000541.png`.
- **Reproduzir:** título → START → CÓDIGO → `2973538764` → A → Escola, ou carregar `st_map_c1.bin` e apertar A. Ler `say_on` (0x5555) e `bar_pending` (1).

### P2. Lixo gráfico no pote de macarrão depois de vencer o Sahur. Gravidade: **Alta** (é o momento de recuperar o macarrão)
- O pote cai e aparece certo. Alguns quadros depois, vira um bloco de ~32x32 de pixels coloridos aleatórios, translúcido, até o Dante pegar. Depois que ele pega ainda sobra o bloco de "brilho" ao lado.
- **Evidência:** `shots/sahurwin/sw_004504_aw1.png` (pote certo), `shots/sahurwin/sw_004574_aw2.png` e `sw_004604_aw2.png` (lixo), `shots/st2/st2_010741.png` (ampliado em `shots/_z6.png`).
- **Reproduzir:** `python t11_sahurwin.py`, que parte de `st_st2_boss.bin`, vence o Sahur com o modo deus e salva `st_sahur_win.bin` com um print a cada 10 frames. Provável causa: os tiles do prêmio (`award_lamen`, paleta `obj_pal+96`) são sobrescritos por outra cópia na mesma área da VRAM (Sahur caído, `boom`, fala `SAY_SHOUT`) quando `award_st` passa a 2.

### P3. Corpo da mãe trocado por um retrato embaralhado na fala "O Vírus sumiu!". Gravidade: **Alta** (clímax do jogo)
- Enquanto a caixa está aberta, a parte de cima da mãe vira um quadrado de 32x32 com tiles de retrato (verde e roxo).
- **Causa provável:** o retrato da caixa usa as colunas 6-11 da 1ª tabela de OBJ (`port_vsave`), e os tiles da mãe ficam ali. O retrato é salvo e devolvido, mas a mãe continua desenhada por cima enquanto isso.
- **Evidência:** `shots/st6b/st6b_036201.png`.
- **Reproduzir:** `python t10_matrix.py st_st6b_a32_p03.bin`, que vai até o fim do Vírus com o modo deus (por volta do frame 36200 a partir de `st_st6_end.bin`).

### P4. Barras do HUD viram fragmentos ("1/", tracinhos vermelhos e verdes) enquanto uma caixa de fala está aberta. Gravidade: **Média**
- Acontece em todas as falas dentro de fase, porque o BG3 troca de base para 0x1000 e o mapa do HUD passa a apontar para os tiles da fonte. O PROJETO.md diz que "o HUD não é redesenhado". Na prática ele não some: aparece como lixo, à esquerda (vida) e à direita (chefe).
- **Evidência:** `shots/st4/st4_007779.png` (bem visível na porta do Shin), `shots/st0b/st0b_002881.png`, `shots/st3/st3_006867.png`, `shots/f1b/f1_004321.png`, `shots/st6b/st6b_024001.png`.
- **Sugestão:** esconder o HUD de vez enquanto a caixa estiver aberta, ou limpar as linhas do HUD no mapa da caixa.

### P5. Ícone do HUD (retrato do Dante) some depois do chefe do Espaço e na entrada da mãe na sala final. Gravidade: **Média**
- Depois que o Sahur cai, o retrato e o "X3" somem do HUD e só voltam na fase seguinte. Na sala final, quando a mãe entra, o "X3" continua lá, mas o retrato some.
- **Evidência:** `shots/st2/st2_010141.png` e `st2_010741.png` (retrato presente antes, em `st2_009991.png`), `shots/st6b/st6b_035801.png`.

### P6. Créditos do Sahur: barras roxas no topo e no rodapé. Gravidade: **Média** (pendência conhecida, reproduzida)
- **Evidência:** `shots/cred/c_000061.png` (a 1ª imagem de `shots/_sheet_cred_0.png`). São duas faixas magenta de ~8 px, em y≈15 e y≈200 (em 1x).
- **Reproduzir:** `python t9_creditos.py`, que parte de `st_st2_end.bin`.

### P7. Contorno magenta nas folhas do coqueiro da arena da Praia. Gravidade: **Baixa**
- A palmeira da arena do Bluey tem bordas rosa/magenta e um pedacinho de folha solto no ar. O mesmo coqueiro nas áreas 6 e 7 sai preto.
- **Evidência:** `shots/st1/st1_004917.png` (ampliado em `shots/_z4.png`).

### P8. Recortes retangulares nos cenários do Parque. Gravidade: **Baixa** (o autor já planeja ajustar à mão)
- Há um bloco de barranco com água colado abaixo do chão, na área 14 (`shots/st3/st3_000867.png`), e emendas verticais duras no mato do triciclo (`shots/st3/st3_002367.png` e `st3_003717.png`).

### P9. Pixels soltos no canto inferior direito da tela de escolha de fases. Gravidade: **Baixa**
- Um traço bege de ~8x1 px aparece em (248,~200), na linha do nome da fase.
- **Evidência:** `shots/code/c1_mapa.png` (ampliado em `shots/_z3.png`).

### P10. Textos apertados nos menus. Gravidade: **Baixa**
- **Configurações:** as linhas 16 e 17 ("B PULA - Y SOCO - A DASH" e "X ESPECIAL - L R ROUPA") ficam coladas (`shots/_z2.png`).
- **Menu START numa fase vencida:** "CÓDIGO PARA CONTINUAR:", o código e "VOLTAR AO MAPA" ficam em três linhas seguidas sem espaço, e os corações quase encostam no texto (`shots/_z5.png`, `shots/roupa/menu_start.png`).

### P11. Caixas de narração sem nome. Gravidade: **Baixa**
- "Passinho da vitória!", "Você venceu o 67!", "Nova roupa: ...!" e "Recuperou o macarrão!" saem com o retrato do Dante, mas sem o nome. As outras caixas têm nome ("Dante", "oValtz", "Mãe"). Pode ser de propósito (narração); fica só o registro.
- **Evidência:** `shots/f1b/f1_004321.png`, `shots/st0b/st0b_002221.png`.

### P12. Depois do CONTINUAR na fase 1, a fala "Meu macarrããão!!" repete com o Dante já em pé. Gravidade: **Baixa**
- O game over → CONTINUAR volta ao início da fase como manda o PROJETO.md. Mas a fala da abertura reaparece com o Dante de pé, sem o ET, e com o disco já indo embora.
- **Evidência:** `shots/morte/m_continuar_003296.png` e `m_continuar2_003496.png` (o sheet é `shots/_sheet_morte.png`).
- **Reproduzir:** `python t7_morte.py`.

### P13. Matrix: retrato do HUD com cantos magenta e chuva de letras por cima do "X3". Gravidade: **Baixa**
- **Evidência:** `shots/st6/st6_009101.png` (ampliado em `shots/_z7.png`).

### Observações (não são bugs, mas valem saber)
- **Aranha do Minecraft (pendência conhecida):** 493 quadros capturados com a aranha na tela (`shots/aranha/`, `shots/_sheet_aranha.png`). O desenho está certo andando, pulando (`E_HOP`) e saindo pela borda esquerda (o corte acompanha `sx<0`, conferido pela RAM). Não reproduzi o defeito. O único ponto é que ela é escura e pequena sobre o fundo roxo da caverna e quase não se vê. Se o autor tiver um print, dá para repetir com `python t5_aranha.py`, que parte de `st_st5_a19.bin` e grava um print a cada 3 frames enquanto a aranha está na tela.
- **Checkpoint do meio:** o totem e a bandeira só existem nas fases 1 e 2 (`cur_stage < 3`, main.c:5716). Nas outras, morrer volta ao início da área, o que na prática funciona como checkpoint. O PROJETO.md fala em "totem no meio da área", em geral.
- **Bola de futebol:** o bot chutou a bola sem parar e ela matou quase todos os minions da fase 1 antes de eles entrarem direito na tela (`shots/_sheet_minion.png`). É legítimo, mas deixa a fase 1 fácil demais para quem só anda e chuta.
- **Bluey (normal e possuído) encostado na parede esquerda junto com o Dante:** o bot simples ficou mais de 15.000 frames sem acertar. Um bot que mantém distância venceu em 2.000 frames (`t6_bluey.py`). Foi limitação do bot, não do jogo, mas o golpe do Dante não pega quando ele está "dentro" do chefe.
- **Pendência conhecida não testada:** morrer na luta do Vírus (recomeça no pai). Como o modo deus estava ligado, não morri ali.

---

## 3. O harness (para validar as correções)

Arquivos em `revisao/teste/`:

| Arquivo | Para que serve |
|---|---|
| `harness.py` | Classe `Emu`: carrega o core libretro por ctypes. Tem `run(n, botões)`, `press()`, `shot(png)`, `r16/w16('nome_do_sym')` (WRAM pelo `oheroz.sym`), `save()/load()` e `save_file()/load_file()` (save states) e `pw_code(...)` (gera o código de 10 números) |
| `bot.py` | `Bot`: anda, soca, pula quando trava e fecha as falas com A. Detecta tela congelada. Também tem `sheet()` (contact sheet) e os atalhos de título/código |
| `run_stage.py` | Roda uma fase do mapa inteira: `python run_stage.py <quadro> [frames] [--god] [--code N] [--fin] [--every N] [--tag T] [--state arquivo.bin]`. Quadros: 0 Escola, 1 Praia, 2 Espaço, 3 Parque, 4 Shopping, 5 Minecraft, 6 Matrix |
| `mksheets.py` | `python mksheets.py <tag>` monta os contact sheets em `shots/_sheet_<tag>_N.png` |
| `t*.py` | Roteiros específicos (veja abaixo) |

Botões: `B, Y, SELECT, START, UP, DOWN, LEFT, RIGHT, A, X, L, R` (máscaras de bit, combinadas com `|`). Para trocar de core, use a variável de ambiente `OHEROZ_CORE` ou `Emu(core=...)`. O bsnes não expõe a WRAM pelo libretro, então nele só dá para fazer teste visual.

**Revalidar cada problema (rodar de dentro de `revisao/teste`):**
```
python t1_fase1.py                 # menus + abertura (gera st_f1_after_intro.bin)
python t2_fase1_bot.py             # fase 1 inteira
python run_stage.py 0 16000 --god  # P1: HUD da Escola via SELECT (shots/st0)
python t8_roupas.py                # P1 via código + L/R, X, menu START, voltar ao mapa (P10)
python t11_sahurwin.py             # P2: macarrão do Sahur (shots/sahurwin)
python t9_creditos.py              # P6: créditos/casa/sequestro (shots/cred)
python run_stage.py 6 40000 --god --code 2357420488 --fin --tag st6   # Matrix até o Bluey
python t10_matrix.py st_st6_end.bin  # Matrix até o fim (P3, P5)
python t13_final.py                # final verdadeiro (parte de st_st6b_end.bin)
python t7_morte.py                 # morte, checkpoint, game over, CONTINUAR (P12)
python t4_code.py                  # códigos de save (certo, errado, ida e volta)
python t5_aranha.py                # aranha do Minecraft
python t14_lag.py st_st4_boss.bin  # quadros por segundo (espera 30)
```
Depois de recompilar a ROM, os save states `.bin` antigos ficam inválidos, porque os endereços de RAM mudam. Rode primeiro `t1_fase1.py`, `run_stage.py` e `t4_code.py`, que recriam os states a partir do boot. O harness relê o `oheroz.sym` a cada execução.

Tempo: com snes9x, cada fase leva de 1 a 3 minutos (≈600-1000 frames por segundo). A Matrix inteira leva ~6 minutos.

**Nota sobre o bsnes** (`t12_bsnes.py`): título, abertura e o começo da fase 1 saíram iguais aos do snes9x (`shots/_sheet_bsnes.png`). Nenhuma diferença de comportamento.

---

## 4. Resumo final (10 linhas)

1. Joguei a ROM inteira com o bot: fase 1 sem ajuda, as 5 fases livres, o Espaço, a Matrix e o final verdadeiro com modo deus. Não houve travamento nem queda de quadros.
2. O código de save, o game over → CONTINUAR, o checkpoint, a troca de roupa L/R, o X de cada roupa e o menu START funcionam.
3. **P1 (alta):** quem entra pelo CÓDIGO fica com o HUD quebrado até a primeira fala. `say_on` não é zerada em `main()`; a correção é uma linha.
4. **P2 (alta):** o pote de macarrão do Sahur vira um bloco de pixels aleatórios antes de o Dante pegar.
5. **P3 (alta):** na fala "O Vírus sumiu!", a mãe aparece com um retrato embaralhado no lugar do corpo (conflito de VRAM com o retrato).
6. **P4 (média):** em toda fala dentro de fase, as barras do HUD viram fragmentos de fonte.
7. **P5 e P6 (média):** o retrato do HUD some depois do Sahur e na entrada da mãe. As barras roxas dos créditos do Sahur foram reproduzidas.
8. Baixas: coqueiro com borda magenta na arena da Praia, recortes no Parque, pixels soltos no mapa, menus apertados, narração sem nome, fala da abertura repetida no CONTINUAR.
9. Não reproduzi o defeito da aranha do Minecraft em 493 quadros: ela desenha certo, só é escura e pequena demais no fundo roxo.
10. O harness reutilizável fica em `revisao/teste/` (`harness.py`, `bot.py`, `run_stage.py` e os roteiros `t*.py`), com um comando para revalidar cada problema.
