# oHeroz: revisão de game design (sistemas e sensação)

Revisão feita sobre a v0.32.3 (`src/main.c`, `src/gen.h`, `hdr.asm`, `tools/dialog.py`). Nenhum arquivo do jogo foi alterado.
Layout das fases, menu de pausa, bugs de código, falas e recorte de assets ficaram com os outros agentes. Onde um achado encosta nesses assuntos, ele está marcado com **(sobreposição)**.

**Unidades usadas no texto.** O laço roda a **30 quadros por segundo**: 1 quadro = 33 ms e 30 quadros = 1 s. Velocidade em 1/16 de pixel por quadro (`WALK_V 32` = 2 px por quadro = 60 px/s). Linhas citadas como `main.c:NNNN`.

**Como ler as propostas:**
- **Impacto:** alto, médio ou baixo.
- **Custo:** "número" quando basta trocar uma constante, "código novo" quando precisa de lógica nova, "arte nova" quando precisa de imagem do Nano Banana.

---

## 0. Resumo: os números reais (conferidos no código)

| Sistema | Valor no código | Onde |
|---|---|---|
| Andar | 2 px/quadro (60 px/s) | `WALK_V 32`, main.c:102 |
| Dash | 5 px/quadro por 12 quadros = 60 px; recarga de 30 quadros | `DASH_V 80`, `DASH_LEN 12`, main.c:103-104 e 1737-1742 |
| Pulo | ~80 px de altura, ~41 quadros no ar (1,4 s) | `JUMP_V 124`, `GRAV 6`, main.c:105-107 |
| Pulo duplo | ~61 px a mais | main.c:1759 |
| Soco (jab) | dano 1, alcance 28, ativo do 2º ao 5º quadro, cancela depois de 7 quadros | main.c:856-888 e 1616-1622 |
| Chute (3º do combo), rasteira, voadora | dano 2 cada, alcance 34 | main.c:876-888 |
| Pisão | dano 3, 56 px para cada lado | main.c:863-869 |
| Marretada (Chapolin) | dano 2, alcance 46 | main.c:871 e 883 |
| Soco carregado médio | 30 quadros = **1 s** (o CLAUDE.md diz 0,5 s); dano 2, 120 px, para no 1º | `CH_MED 30`, main.c:117 e 954 |
| Soco carregado grande | 90 quadros = **3 s** (o CLAUDE.md diz 1,5 s); dano 3, atravessa | `CH_BIG 90`, main.c:118 e 955 |
| Vida do Dante | 16, +2 por coração (máximo 26) | `START_HP`, main.c:121; `hp_full`, main.c:6370 |
| Invencibilidade depois de apanhar | 90 quadros = **3 s** | main.c:1463 |
| Empurrão ao apanhar | 2,5 px/quadro por 14 quadros (~35 px) + pulinho | main.c:1464-1467 |
| Dano que o Dante toma | inimigo 2, inimigo grande 3, chefe 4 (`BOSS_DMG`), tiro do ET 3, lava 2, bomba 4 | main.c:53, 2224 e 2299 |
| Dash como esquiva | **o dash dá invencibilidade** (todo teste de dano exige `p_dash == 0`) | main.c:2222 e outros |
| Hitstop (congelar no acerto) | inimigos 3-4 quadros; ET e 67: 3 + dano; demais chefes: 3 + dano/2 | main.c:2206, 2439, 2671 e 2873 |
| Tremor de tela | **não existe** | — |
| Flash de dano | só o Dante pisca; o chefe não pisca (exceto o avião do Sahur) | main.c:1928 e 3617 |
| Vida dos inimigos | 2 (tartaruga e grandes: 3) | main.c:2032-2033 |
| Proteção do inimigo depois de apanhar | 12 quadros sem tomar dano | main.c:2194 |
| Proteção do chefe | `et_iv` 14 quadros, que **só desconta fora do estado "machucado"** → na prática ~26-28 quadros entre um acerto e outro | main.c:2437 e iguais |
| Vida dos chefes | ET 14 · 67 36 · Bluey 28+28 · Shin 40 · T-Rex 44 · Skibidi 48 · Sahur 60+60 · pai possuído 56 · Vírus 48+48 | main.c:25-52 e 162-163 |
| Energia das roupas | 16; X custa 1, carregado custa 3; **enche ao começar a fase e ao morrer** | `POW_MAX`, main.c:123 e 4796 |
| Drop de item | 1 sorteio em 64 nos 2/3 dos inimigos: chocolate 7, guaraná 3, milk shake 2, vida extra 1 (o comentário em main.c:1957 está desatualizado) | main.c:1958-1966 e 2212 |
| Checkpoint do meio | **só nas fases 1 e 2** (`cur_stage < 3`) | main.c:5717 |

Por estimativa, isso dá por inimigo derrotado: ~7% de chance de chocolate, ~3% de guaraná, ~2% de milk shake e ~1% de vida extra.

---

## 1. Combate e sensação ("game feel")

### Achados

1. **O combo Y-Y-Y não encadeia de verdade, nem nos inimigos nem nos chefes.**
   - **Nos inimigos:** o 1º soco acerta e o inimigo fica 12 quadros sem tomar dano (main.c:2194). O 2º soco fica ativo entre o 9º e o 12º quadro depois do 1º e cai dentro dessa proteção, então **erra sempre**. O chute final só entra porque chega mais tarde. Fora isso, o inimigo é empurrado 32 px (4 px por quadro durante 8 quadros, main.c:2168-2170), e o chute (alcance 34) às vezes nem alcança.
   - **Nos chefes é pior:** durante o estado "machucado" (12-14 quadros) não há teste de dano. Depois disso, o `et_iv = 14` só começa a descontar, então são ~28 quadros (quase 1 s) entre dois acertos. Como a janela do combo é de 24 quadros (main.c:1619), ela já fechou quando o chefe volta a poder apanhar.
   - **Resultado:** a criança aperta Y, Y, Y e só o primeiro acerta. Isso é o oposto da sensação de MMX/Katana Zero. **(sobreposição: o agente de bugs talvez aponte o `et_iv`.)**
2. **Na roupa normal, o carregado não brilha enquanto carrega.** Em main.c:1923, `if (outfit == 0 && p_mode != M_AURA) ghost = res_glow();` só mostra o brilho da resistência. O comentário é da v0.20, quando a roupa normal não disparava. Desde a v0.24 ela dispara de novo, mas o brilho continua desligado. A criança não sabe quando o soco está pronto. Também não há som ao chegar no médio nem no grande.
3. **As cargas demoram o dobro do que o documento diz.** O CLAUDE.md fala em 0,5 s e 1,5 s, mas o código conta 30 e 90 quadros a 30 fps, ou seja, 1 s e 3 s. Três segundos segurando Y é muito; no MMX são ~1,7 s.
4. **O pulo está "flutuante".** São 41 quadros no ar (1,4 s) para 80 px de altura. Andar a 60 px/s também é lento: atravessar uma tela leva 4,3 s.
5. **Hitstop.** Ele existe e congela tudo (main.c:5691, bom), mas varia entre os chefes:
   - ET e 67: `3 + dano`; os outros chefes: `3 + dano/2`.
   - O Dante apanhar não tem hitstop. O jab tem 3 quadros, que é tempo demais para um golpe leve a 30 fps e quebra o ritmo do mash.
6. **Não há tremor de tela.** O pisão do T-Rex, o pouso do Skibidi, o pisão do Dante e o soco grande não sacodem nada.
7. **O chefe não pisca no acerto**, e só existe uma "poeira" de impacto para a tela inteira: `boom_at` sobrescreve a anterior (main.c:3650-3655). A única faísca de golpe é a mão do jab da roupa normal (main.c:1947).
8. **O som é igual para tudo.** O efeito tem um canal só, `SFX_ACERTA` é o mesmo para o jab, o chute, a fraqueza e o carregado, e não há som de "golpe que não entrou".
9. **O dash é uma esquiva invencível** (12 quadros a cada 30). É bom para criança, mas não está documentado e faz atravessar chefes ser trivial. Recomendo manter e documentar.
10. **Coisas boas que devem ficar:**
    - a voadora (ativa por 11 quadros, dano 2, o melhor golpe da roupa normal);
    - a rasteira que passa por baixo de tiros;
    - o pulo com "coyote time" (6 quadros) e o buffer de pulo (6 quadros);
    - os 3 s de invencibilidade, generosos para uma criança.

### Propostas

| # | Proposta | Impacto | Custo | Onde |
|---|---|---|---|---|
| 1.1 | **Combo que encadeia nos chefes:** descontar `et_iv` em todo quadro, antes do teste de estado, e baixar para `et_iv = 8`. Assim jab, jab e chute entram em ~1 s, e o 3º acerto já dispara o especial, que era a intenção do "a cada 3 golpes". As lutas ficam ~40% mais curtas (ver tabela da seção 3). | alto | código novo (pequeno: mover uma linha em 9 lugares; melhor criar `boss_take(dmg)`) | main.c:2437, 2669, 2870, 3030, 3200, 3373, 4366, 5219 |
| 1.2 | **Combo que encadeia nos inimigos:** a proteção cai de 12 para 6 quadros (`STUN_LEN - 6`). Os jabs empurram pouco (2 px por 4 quadros) e só o chute "lança" (4 px por 10 quadros + poeira). Subir a vida do minion comum para 3 faz a sequência 1+1+2 terminar no chute, que é o golpe gostoso. | alto | número + código novo pequeno | main.c:2033, 2168-2170, 2194 |
| 1.3 | **Brilho da carga na roupa normal:** trocar main.c:1923 por `if (outfit == 0 && !p_charge) ghost = res_glow();`. Tocar `SFX_BIPE` ao chegar no médio e `SFX_CHECK` ao chegar no grande, uma vez cada. | alto | código novo (3 linhas) | main.c:1623-1630 e 1923 |
| 1.4 | **Cargas no tempo do documento:** `CH_MED 30 → 15` e `CH_BIG 90 → 45`. A resistência da aura passa a usar uma constante própria (`AURA_FULL 90`), para continuar pedindo 3 s parado. | alto | número + 1 constante | main.c:117-118 e 1546 |
| 1.5 | **Pulo mais firme com a mesma altura:** `GRAV 6 → 8` e `JUMP_V 124 → 140` dão ~77 px de altura e 35 quadros no ar. `MAX_FALL 112 → 128`. Como a altura quase não muda, os muros e baús continuam alcançáveis, mas vale rodar o bot nas fases. | médio | número | main.c:105-108 |
| 1.6 | **Andar um pouco mais rápido:** `WALK_V 32 → 40` (75 px/s). A água continua sendo metade. | médio | número | main.c:102 |
| 1.7 | **Tabela única de hitstop:** jab 2, chute/rasteira/voadora 3, carregado e fraqueza 5, golpe que mata 6, Dante apanhando 4 (novo, em `player_hurt`). Fazer como função `hit_pause(dmg, weak)` no lugar dos 9 `hitstop = ...`. | médio | código novo | main.c:1443, 2206, 2439, 2671 e iguais |
| 1.8 | **Tremor de tela:** variável `shake_t`; em `vbl_game` somar ±2 ao Y do scroll de BG1 e BG2 (o HUD em BG3 fica parado). 4 quadros no pisão do Dante, no carregado grande e no pouso dos chefes; 8 quadros na explosão da bomba e na derrota de chefe. | médio | código novo (~10 linhas) | main.c:570-571, mais `shake_t = N` em 1516, 2296, 3099, 3125, 3292, 2445 |
| 1.9 | **Flash branco do chefe no acerto:** uma paleta toda branca de 32 bytes, gerada no build, mandada para a paleta 2 por 2 quadros (reaproveitando `etpal_pend`), e depois a paleta do chefe volta. No Dante, um flash vermelho de 2 quadros ao apanhar. É o "pop" do Katana Zero. | médio | código novo (o build gera a paleta, sem arte) | `etpal_pend`, main.c:589-591 e blocos de dano dos chefes |
| 1.10 | **Faísca de impacto no ponto do acerto**, separada da poeira (`boom`): sprite próprio, 6 quadros. Prompt de arte em 1.A. | médio | arte nova + código novo | `punch_hits`, main.c:2311 |
| 1.11 | **Variar o som sem gastar memória:** `sfx()` já recebe a taxa (`sfx_rate`); criar `sfx_p(id, taxa)` e tocar `SFX_ACERTA` uma taxa abaixo no chute (mais grave) e uma acima na fraqueza. | baixo | código novo (pequeno) | main.c:329-333 |
| 1.12 | **Voadora com um empurrãozinho para frente** (`vx` += 8 nos 4 primeiros quadros): fica com cara de golpe, não de pose. | baixo | número | main.c:1595-1599 |

### 1.A Arte: faísca de impacto

> Pixel art sprite sheet on a flat magenta (#FF00FF) background: 4 frames of a hit-impact spark, each frame 32x32 pixels, arranged in one horizontal row with 8 px gaps. Frame 1: small bright white star burst; frame 2: larger 6-point electric-blue star with white core; frame 3: broken ring of blue and cyan shards flying outward; frame 4: 3 tiny fading blue sparks. Use only white, two cyan/blue tones and a dark navy outline. No text, no character.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

---

## 2. Roupas e poderes

### Papel de cada roupa (com os números reais)

| Roupa | Y (combo) | X | Carregado | Papel hoje | Problema |
|---|---|---|---|---|---|
| Normal | jab 1 / chute 2 | passinho (sem efeito) | médio 2 a distância, grande 3 atravessando, **grátis**; a aura dá metade do dano por 10 s | boa e equilibrada | o X não serve na luta; a carga não brilha (1.3) |
| Treinador | combo normal | bola que vira gato (dano 2, corre pelo chão), custa 1 | 3 gatos, custa 3 | contra Bluey **todo dano dobra**, inclusive o jab (main.c:2871) | o gato é lento (arco + abrir ≈ 1 s) |
| Pirata | combo normal | braço que estica (dano 2, 84 px), custa 1 | rajada (1 de dano a cada 8 quadros), custa 3 | alcance seguro contra o T-Rex | a rajada é cortada pelo estado "machucado" do chefe (1 acerto por ciclo), então o carregado quase não rende |
| Mega Man | **os jabs disparam tiro de graça (dano 2, 200 px)** (main.c:1620) | tiro, custa 1 (o mesmo tiro!) | jato que atravessa (3), custa 3 | **forte demais**: dano 2 a distância de graça em todo Y; contra o Skibidi, 4 por tiro | o X é inútil, porque o Y faz a mesma coisa de graça |
| Dragon Ball | combo normal | ki (= tiro, dano 2), custa 1 | **loiro: 10 s invencível + golpes mais fortes, custa 3** | **forte demais**: com 16 de energia são 5 ativações, e a energia enche de novo ao morrer | 50 s invencível por vida |
| Chapolin | marretada (dano 2, lenta: ativa do 7º ao 11º quadro) | joga a marreta (dano 3) e precisa ir buscar | giro (rajada) | tem o maior alcance; contra o 67 a marretada dá 4 | buscar a marreta é atrito para criança, mas é charmoso; manter |

### Fraquezas: dá para uma criança descobrir?

O ciclo é: 67 ← Chapolin, Bluey ← Treinador, T-Rex ← Pirata, Shin ← Dragon Ball, Skibidi ← Mega Man.

- A lógica do tema é ótima e uma criança consegue deduzir algumas:
  - cachorro corre atrás de gato (Bluey);
  - braço curto contra braço que estica (T-Rex);
  - descarga contra água (Skibidi);
  - super saiyajin contra a forma "Shin";
  - a marreta do Chapolin contra o meme.
- **O problema é que nada avisa que funcionou.** O dano dobrado só aparece na barra, que é pequena. Na luta, a diferença entre 1 e 2 por golpe não se percebe.
- A fraqueza do primeiro chefe que dá para pegar (67) é a última roupa do ciclo (Skibidi). Isso é o normal do MMX e está correto.

### Energia e guaraná

- Não é frustrante na prática:
  - a energia enche no começo de cada fase e a cada morte (main.c:4796);
  - os custos são baixos (X = 1);
  - a roupa que mais se usa (Mega Man) nem gasta energia.
- O guaraná é raro (~3% por inimigo), mas na roupa normal ele enche todas as roupas de uma vez (main.c:1991), o que é um detalhe ótimo.
- O ponto fraco é a arena. Quem chega no chefe com a energia no fim não tem como recarregar.

### Poderes dos baús e backtracking

- Só o **pulo duplo** abre coisas: todos os corações estão a `GROUND_Y-156` (main.c:1147).
- Dash, pulo na cabeça e pisão não abrem nada. A criança ganha o poder e não tem um motivo visível para voltar.
- O menu mostra letras e corações no total, não por fase. A criança não sabe em qual fase falta o quê.

### Propostas

| # | Proposta | Impacto | Custo | Onde |
|---|---|---|---|---|
| 2.1 | **Feedback de fraqueza ("super efetivo"):** quando o dano foi dobrado, usar hitstop 6, flash branco (1.9), som mais agudo (1.11) e um "!" amarelo de 16x16 em cima do chefe por 20 quadros. Na primeira vez em cada luta, uma caixa curta: "Dante: Isso! Ele não gosta disso!". | alto | código novo + arte nova pequena (prompt 2.A) | blocos `dmg <<= 1`: main.c:2667, 2871, 3028, 3198, 3371 |
| 2.2 | **Dica da fraqueza quando o jogador já tem a roupa:** se `outfit_unlocked` tem a roupa certa, a caixa de chegada do chefe ganha uma 2ª página com o retrato do oValtz pelo celular ("Filho, tenta a roupa de treinador!"). Só texto em `dialog.py`, e o `SFX_TELEFONE` já existe. **(sobreposição com falas: só o gatilho é de sistema.)** | alto | código novo (pequeno) + texto | `say(SAY_BOSSn)` em main.c:2582, 2785, 2941, 3103, 3270 |
| 2.3 | **Mega Man menos dominante:** o tiro grátis do combo vira um "tirinho" de dano 1 e 96 px (novo `pj_lvl 3`). O X continua dano 2 e 200 px, e passa a ter motivo para existir. | médio | código novo (pequeno) | main.c:933-958 e 1620 |
| 2.4 | **Loiro mais caro:** custo 3 → 8 (2 por barra cheia). Manter a invencibilidade: é a "fantasia de poder" e a criança vai amar. | médio | número | main.c:1669-1670 |
| 2.5 | **Rajada (pirata e Chapolin) que funciona no chefe:** durante `p_fin == 4`, o chefe não entra no estado "machucado"; só pisca e toma 1 a cada 8 quadros (o `et_iv = 7` já existe). | médio | código novo (1 condição por chefe; melhor dentro do `boss_take` da 1.1) | main.c:2899, 3059, 3229, 3402 |
| 2.6 | **Passinho (X da roupa normal) com função:** com o passinho completo (18 tempos, ~4 s), os inimigos que estão na tela dançam juntos (ficam atordoados 3 s, meme do "Jamal"). Dá vontade de usar e cai bem no tom. | médio | código novo | main.c:1535-1539 e `enemies_update` |
| 2.7 | **Energia cheia ao entrar na arena** (junto com `checkpoint = 2`). É uma rede de segurança para criança. | médio | código novo (1 linha) | main.c:5755-5766 |
| 2.8 | **Cada poder abre "uma porta" por fase** (regra de sistema; o lugar é com o level design):<br>• pisão quebra bloco rachado;<br>• dash passa por porta que fecha;<br>• quique no inimigo alcança plataforma alta.<br>Atrás de cada porta, um prêmio pequeno: vida extra ou bola de futebol dourada. | alto | código novo (tipo de colisão "quebrável") + level design | `flags_at`, colisão nova (bit 32) |
| 2.9 | **Mapa mostrando o que falta em cada fase:** 3 ícones pequenos embaixo do nome (baú, letra, coração), acesos se já foram pegos. Reaproveita os tiles do menu (100/102). **(sobreposição leve com o menu.)** | alto | código novo | `select_run`, main.c:7060 |

### 2.A Arte: ícone de fraqueza e "tink" de golpe bloqueado

> Pixel art icons on a flat magenta (#FF00FF) background, each 16x16 pixels, in one row with 8 px gaps: (1) a bold yellow exclamation mark with a dark outline and a tiny white shine; (2) a small grey-and-white shield with a crack, meaning "blocked"; (3) a 3-frame white metallic "tink" spark (small cross, bigger cross, dot). No text.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

---

## 3. Chefes

### Regra geral "3 golpes = especial invulnerável" (main.c:5557-5586)

- **Funciona** para impedir de prender o chefe na parede.
- **Falha 1, a criança não entende por que o golpe parou de entrar.** Bater no chefe durante o especial, na bola giratória do Shin ou na tampa fechada do Skibidi zera o dano sem som e sem faísca. Para ela, o jogo "quebrou".
- **Falha 2, o chefe raramente chega a levar 3 golpes seguidos.** Com a cadência de ~28 quadros (achado 1.1), as janelas de "hora de bater" duram 70 quadros (50 na raiva) e cabem 2 acertos, raramente 3. Então o especial vira "a cada 1,5 janela", e a regra não se sente como regra.
- O ET e o 67 ainda têm um segundo sistema parecido (`et_combo >= 3` → pula para longe, main.c:2408 e 2641), que é redundante.

### Fase de raiva

- Os chefes de uma barra fazem uma pausa de 60 quadros (rugido piscando, main.c:3172-3175). A criança vê que algo mudou, e isso é bom.
- O Skibidi não muda nada visualmente: `(et_t & 8) ? F_SK_IDLE : F_SK_IDLE`, em main.c:3347.

### Tabela por chefe

**Hipóteses da estimativa de tempo:**
- criança apertando Y repetido com a roupa normal: dano 1 por acerto, ~2,5 acertos por ciclo de ~5,5 s;
- "com fraqueza" = usando a roupa certa;
- "com 1.1" = depois de consertar a cadência.

| Chefe | Vida | Telegrafia (o jogador vê vindo?) | Janela de punição | Tempo (normal / fraqueza / com 1.1) | Risco para criança |
|---|---|---|---|---|---|
| ET | 14 | boa: pose de tiro 12 quadros antes; tiro lento (3 px/quadro) | anda e atira sem parar | ~35 s / — / ~25 s | baixo. Bom tutorial |
| 67 | 36 | boa: tiro 12 quadros antes; corrida com 20 quadros parado antes; a dança é aberta e não machuca | dança 130 quadros (80 na raiva), a melhor janela do jogo | ~80 s / ~25 s (marreta 4) / ~50 s | médio: na raiva a dança sai só 1 vez em 5 (sorteio, main.c:2556) e quase não há janela |
| Bluey Exe | 28 + 25 (a 2ª barra enche só até 25: 100 quadros, +1 a cada 4, main.c:2843) | **barra 1: a patada prepara com o quadro PARADO (`F_BL_IDLE`, main.c:2805)**, sem aviso. Bote: 14 quadros agachado, bom. **Sair da areia: o montinho persegue a 2 px/quadro (a mesma velocidade do Dante a pé) e explode sem pausa** (main.c:2830-2837) | rindo 70/60 | ~2 min / ~45 s / ~80 s | **alto**: é a luta mais longa das 5 fases, e o "sair embaixo" é quase impossível de fugir a pé |
| Shin | 40 | boa na bola (treme 18 quadros) e na corrida (pisca 20); **a garra prepara parada** (main.c:2981) | rindo 70/50 | ~90 s / ~40 s / ~60 s | médio: a corrida a 7 px/quadro é a mais rápida; na raiva volta correndo; encostar nele andando tira 2 |
| T-Rex | 44 | boa na investida (ruge piscando 22 quadros); **o pisão prepara 16 quadros parado sem pose** (main.c:3108); mordida/rabada preparam paradas | rugido 70/50, e depois da investida bate na parede | ~100 s / ~50 s / ~65 s | médio: a onda do pisão tem 90 px para cada lado, e só pulando no momento certo; sem aviso visual, é injusto |
| Skibidi | 48 | **a pior do jogo:**<br>• investida sem aviso, os dois ramos são `F_SK_IDLE` (main.c:3324-3325);<br>• pisão parado (main.c:3275);<br>• raiva sem mudança | parado 70/50 | ~110 s / ~35 s (Mega Man 4 por tiro) / ~70 s | **alto**: a tampa (70 quadros invulnerável, encostar tira 3) persegue o Dante, e é preciso pular por cima no tempo certo |
| Sahur (avião) | 60 | boa: o rasante desce 3 px/quadro por ~29 quadros antes de cruzar; bombas lentas | voo baixo 90 quadros, **mas encostar no avião tira 4 até no "hora de bater"** (main.c:4403: `if (air \|\| ...)`) | ~2,5 min / — / ~1,5 min | **alto**: a criança vai andar para baixo do avião para bater e apanhar |
| Sahur (a pé) | 60 (enche de novo) | média: tacada e pulo preparam parados (12-14 quadros); corrida com pose própria (`F_S7_X`) | ri 64/48 | ~2 min / — / ~80 s | médio. O total do Sahur passa de 4 minutos |
| oValtz possuído | 56 (uma barra) | **excelente:**<br>• agacha antes da corrida e do pulo;<br>• carrega 30 quadros antes do punho;<br>• tentáculo com a ponta piscando 30 quadros (main.c:5318) | joinha/fala 70/50 | ~2 min / — / ~80 s | médio: a onda do soco no chão tira 4 com 20 quadros de aviso agachado; justo |
| Vírus | 48 + 48 | média: **a chuva de blocos cai em cima do Dante sem sombra no chão** (main.c:5447-5449); o bote aumenta a área de perigo em 60 px na frente (`danger = 2`) | parado 70/50 | ~3 min / — / ~2 min | médio; deixa cair milk shake e guaraná na troca de barra, o que é ótimo |

### Propostas para os chefes

| # | Proposta | Impacto | Custo | Onde |
|---|---|---|---|---|
| 3.1 | **"Tink" no golpe que não entra:** se `punch_hits` deu dano mas ele foi zerado (especial, giro ou tampa), tocar `SFX_BIPE` numa taxa alta e mostrar a faísca metálica (2.A), com intervalo de 10 quadros. A criança aprende: "agora não, espera". | alto | código novo (pequeno; cabe no `boss_take` da 1.1) | main.c:2436, 2668, 2869, 3027, 3199, 3372, 4365, 5218 |
| 3.2 | **Telegrafia do Skibidi:**<br>• investida: piscar `F_SK_LID`/`F_SK_IDLE` nos 22 quadros (main.c:3324);<br>• pisão: usar `F_SK_JUMP` tremendo ±1 px nos 16 quadros (main.c:3275);<br>• raiva: alternar com `F_SK_HURT`. | alto | número/código mínimo | main.c:3275, 3324-3325, 3347 |
| 3.3 | **Telegrafia T-Rex e Bluey:**<br>• T-Rex: pisão com `F_TR_ROAR` + tremor de 1 px (main.c:3108); garra com `F_TR_ROAR` nos 8 últimos quadros;<br>• Bluey: patada com `F_BL_ATK` (agachado) em vez de `F_BL_IDLE` (main.c:2805);<br>• Shin: garra com `F_SN_LUNGE` piscando (main.c:2981). | alto | número | linhas citadas |
| 3.4 | **"Sair da areia" justo:** no fim do `ES_UNDER`, o montinho para e treme por 18 quadros (poeira + `SFX_BIPE`) antes do `ES_BURST`. Perseguir a 1 px/quadro se `et_bar == 1` na 1ª vez. | alto | código novo (pequeno) | main.c:2827-2832 |
| 3.5 | **Sahur no avião sem dano de encostar durante o voo baixo:** trocar `if (air \|\| et_state != ES_LAUGH)` por `if (et_state != ES_LAUGH)`. | alto | número (1 condição) | main.c:4403 |
| 3.6 | **Sombra no chão antes do bloco do Vírus:** um sprite de 16x8 escuro em `GROUND_Y` no x do bloco, desde o disparo. | médio | código novo (reaproveita o tile do bloco com paleta escura, ou pede arte mínima) | main.c:5449 e `pr_draw` |
| 3.7 | **67 na raiva com janela garantida:** em vez de sorteio puro (main.c:2556), a dança sai de 3 em 3 ataques ou sempre depois da corrida. | médio | código novo (pequeno) | main.c:2550-2560 |
| 3.8 | **Bluey: a 2ª barra cheia de verdade** (`et_t >= 112` ou somar 28 direto) **ou** baixar `HP_BLUEY` para 22. É a luta mais longa das cinco, mesmo podendo ser a primeira escolhida. | médio | número | main.c:52 e 2843-2844 |
| 3.9 | **Tirar o "pula para longe a cada 3" do ET e do 67** (`et_combo >= 3`), que agora é redundante com o especial. Fica uma regra só, mais legível. | baixo | número | main.c:2408-2414 e 2641-2647 |
| 3.10 | **Sahur:** manter os 60 por barra (pedido do autor em 18/10). Depois da 1.1 a luta cai para ~2,5 min no total, o que fica bom para um chefe "final" da 1ª volta. Se ainda ficar longo, 45 por barra. | médio | número | main.c:44 |
| 3.11 | **Raiva com cor:** o build gera uma versão "mais vermelha" da paleta de cada chefe (tons puxados para o vermelho, por código, sem arte nova) e aplica no `ES_RAGE`. Mostra "ficou bravo" sem texto, que era a decisão do autor. | médio | código novo (build + `etpal_src`) | `tools/build_snes.py`, os `ES_RAGE` de cada chefe |

---

## 4. Economia e progressão

### Achados

1. **Vidas:** são 3 por fase, e voltam a 3 ao entrar em qualquer fase (main.c:6221). A vida extra (~1% por inimigo) quase nunca aparece.
2. **Checkpoints:** o totem do meio **só existe nas fases 1 e 2** (main.c:5717). Da Praia em diante, morrer leva ao começo da área (1.792 px). O PROJETO.md diz "o totem no meio da área". **(sobreposição: o level design pode querer o totem; aqui o ponto é que a regra no código é diferente da documentada.)**
3. **Game over:** CONTINUAR volta à 1ª área da fase (main.c:6252-6253). Na Escola, que tem 4 áreas, perder 3 vidas no 67 obriga a refazer rua, pátio e corredor (~4-6 min). Na **fase final** isso é extremo: game over no Vírus refaz 5 caminhadas e 7 lutas.
4. **Ao morrer, a roupa volta para a escolhida no mapa** (`ko = area_keep ? outfit : sel_outfit`, main.c:4733). A criança trocou para a roupa da fraqueza com L/R, morreu e volta de roupa normal sem entender.
5. **Itens:** só ~13% dos inimigos soltam algo. O chocolate (+4) recupera 25% da vida inicial, e o milk shake (+10) recupera mais da metade.
6. **Corações:** +2 cada, máximo 26 (como os sub-tanques do MMX, está ok). Todos pedem pulo duplo, então o 1º coração só sai depois do Shopping.
7. **Curva de dificuldade com ordem livre:** a vida dos chefes é fixa (36 a 56). Se a criança começar pela Praia, pega a luta mais longa (Bluey, ~53) sem nenhuma roupa.
8. **Código de save:** 10 números que a criança anota à mão, e desligar zera tudo. Em emulador e no celular, o SRAM (arquivo `.srm`) resolve isso de graça.

### Propostas

| # | Proposta | Impacto | Custo | Onde |
|---|---|---|---|---|
| 4.1 | **Save automático no SRAM com bateria:**<br>• `hdr.asm`: `CARTRIDGETYPE $02` e `SRAMSIZE $01` (2 KB; no LoROM fica em $70:0000, sem conflito com os 112 bancos de ROM, que ficam na metade de cima);<br>• gravar `w[0]`, `w[1]` de `pw_words` + 2 bytes de assinatura ("OZ") ao vencer um chefe, abrir um baú, pegar coração ou letra e ao zerar (PVSnesLib tem `consoleCopySram`/`consoleLoadSram`);<br>• no título, "CONTINUAR" aparece se a assinatura bate.<br>Manter o código de 10 números como reserva. No RetroArch e no EmulatorJS o `.srm` é salvo sozinho; conferir "salvar SRAM automaticamente" no emulador do celular. | **alto** | código novo (~40 linhas) + cabeçalho | `hdr.asm` linhas 24 e 26; main.c:6390-6450 e `title_menu` (6538) |
| 4.2 | **Morrer mantém a roupa vestida:** em `play_stage`, ao morrer, guardar `outfit` em `sel_outfit` temporário (ou marcar "morreu" e usar `ko = outfit`). | alto | código novo (2 linhas) | main.c:4733 e 6247 |
| 4.3 | **Game over na fase final volta na sala atual** (cada chefe possuído é uma área), não na área 26. Nas fases normais é decisão do autor (v0.30.2); como meio-termo, sugiro voltar ao começo da área onde morreu, com os inimigos dela. A arena vazia era o problema antigo e não volta, porque `stage_select_data(cur_area)` recarrega o chefe. | **alto** na final, médio nas outras | código novo (1 `if`) | main.c:6250-6254 |
| 4.4 | **Milk shake garantido no começo de cada sala da fase final** (`item_put` já existe, main.c:5174). São 7 lutas seguidas com 16-26 de vida e golpes de 4. | alto | código novo (1 linha) | `stage_init`, perto de main.c:4885 |
| 4.5 | **Totem do meio em todas as áreas de caminhada** (tirar o `cur_stage < 3` e ler o x do totem por área). | alto | código novo (pequeno) + posição por área (level design) | main.c:5717 e `draw_totem` (3750) |
| 4.6 | **Drops mais generosos:** `r < 13` → `r < 20` (~20% em vez de ~13%) e chocolate +4 → +6. O "2 em 3" (main.c:2212) continua. | médio | número | main.c:1961-1966 e 1987 |
| 4.7 | **Chefe escala com a ordem:** `boss_max = base × (6 + chefes_vencidos) / 10`. O 1º chefe escolhido fica com 60% da vida e o 5º com 100%. A ordem livre vira uma curva suave sem mexer no design. O Sahur e a fase final ficam fora disso. | alto | código novo (pequeno) | `stage_select_data`, main.c:4515-4531 |
| 4.8 | **Modo fácil "Modo Dante" nas Configurações (liga/desliga):**<br>• dano recebido pela metade (reaproveita a conta do `p_res`, main.c:1448);<br>• drops em dobro;<br>• game over volta na sala;<br>• carga em 2/3 do tempo.<br>O jogo é do filho: o pai liga quando ele empacar. Nome sugerido no menu: "MODO DANTE: LIGADO" (sem a palavra "fácil", que criança detesta). | **alto** | código novo (1 variável + 4 `if`) | `cfg_screen`, main.c:6497; `player_hurt`, 1443; `item_drop`, 1958 |
| 4.9 | **"Lanche da mãe":** uma vez por fase, com vida abaixo de 25%, o celular toca (`SFX_TELEFONE`), a caixa diz "Mãe: Filho, come alguma coisa!" e cai um chocolate do alto. É ajuda escondida e no tom da família. | médio | código novo + 1 fala | `player_hurt`, main.c:1443 |

---

## 5. Pós-jogo (mãe e oValtz) e fase final

### Achados

- **Os pais são reskins.** Vêm com todos os poderes, mas sem roupas, então **sem nenhuma fraqueza**: as lutas ficam mais longas que com o Dante, sem nada novo para compensar. O carregado da mãe é o soco da roupa normal com o gráfico do chinelo. O pai não tem golpe próprio.
- **A motivação para jogar de novo é baixa:** os chefes voltam, mas não há prêmio, recorde nem nada que só o pai ou a mãe consigam.
- **Reviravolta do Vírus:**
  - **Funciona como cena:** a vida enche de novo, o Dante voa e chora, a mãe entra. A leitura emocional é ótima.
  - **Como jogo, a criança só assiste**: de `fin_win` (main.c:5593-5622) em diante, nenhum botão faz nada.
  - Do jeito que está, o clímax do jogo é o único momento em que o jogador não joga.
- **Fase final:**
  - É ótimo que os chefes possuídos usem a IA original, porque as fraquezas continuam valendo e premiam quem aprendeu.
  - O risco é a sequência longa sem rede de segurança (ver 4.3 e 4.4).

### Propostas

| # | Proposta | Impacto | Custo | Onde |
|---|---|---|---|---|
| 5.1 | **A chinelada é do jogador:** depois de "Sai do meu filho!", a mãe para e mira, e aparece "Y!" piscando em cima dela. Apertar Y dispara o chinelo. Sem apertar em 4 s, ela joga sozinha: não há como falhar, é só dar agência. Para ficar ainda melhor, o Vírus tenta fugir voando e o jogador **controla a mãe por ~10 s** (troca `chr = 1` temporária e `apply_outfit(0)`), com uma barra só: um acerto do chinelo encerra. | **alto** | código novo (versão "Y!": pequena; versão "controla a mãe": média) + o "Y!" pode ser da fonte do HUD | main.c:5593-5622 |
| 5.2 | **Os pais têm um poder próprio:**<br>• **Mãe:** "todo mundo tem medo do chinelo": todos os chefes contam como fraqueza (dano x1,5) e o chinelo carregado volta como bumerangue (acerta 2 vezes). X = "olhar de mãe": os inimigos da tela congelam 2 s, custa 4.<br>• **Pai:** +6 de vida máxima (adulto), soco grande = punho verde do oValtz (dano 4), anda 10% mais devagar. X = "piada de pai": os inimigos caem no chão rindo 2 s, custa 4.<br>Dá personalidade e motivo de jogar de novo, sem arte nova (os retratos e poses já existem). | alto | código novo | `apply_outfit`, main.c:1019-1020; `melee_dmg`, 876; `fire_charge`, 910 |
| 5.3 | **Desafio no pós-jogo: "Chefões em sequência"** (boss rush) como quadro no mapa depois de `fin_done`: os 6 chefes seguidos, com o tempo total no fim ("Mãe: 6:47"). Reaproveita as arenas e `stage_select_data`. | médio | código novo (médio) | `select_run`, main.c:7060; `play_stage`, 6214 |
| 5.4 | **Recompensa visível por jogar com cada um:** zerar a fase com a mãe ou com o pai acende um rostinho no quadro da fase no mapa. Completar tudo com os três libera uma foto extra nos créditos (a família, a arte do abraço já existe). | médio | código novo + bits no save | `select_run`; `pw_words` precisa de bits livres (vale fazer junto do SRAM 4.1, que não tem o limite dos 32 bits) |
| 5.5 | **Vírus: fazer a "vida enchendo de novo" durar mais e soar ameaçadora:** subir de 2 em 2 a cada 2 quadros dá ~1,5 s, o que é rápido demais para a criança perceber. Encher em ~3 s com `SFX_PODER` a cada 8 quadros e tremor de tela (1.8). | baixo | número | main.c:5524-5528 |

---

## 6. Ideias extras de bom custo-benefício (tom: família, memes, humor)

| # | Ideia | Impacto | Custo | Onde |
|---|---|---|---|---|
| 6.1 | **Devolver o "67" com um soco:** se um golpe ativo encosta no projétil `pr_k == 0` do 67, ele inverte o `pr_vx` e passa a machucar o chefe (dano 2). É um "parry" de criança, ensina leitura de projétil e é muito meme. Valeria também para a bola do 67 (`pr_k == 1`). | médio | código novo (pequeno) | `pr_update`, main.c:2498-2536 |
| 6.2 | **"GOOOL!"** no aviso pequeno ao derrubar um inimigo com a bola de futebol (o aviso já existe; precisa de 1 texto em `msg_tiles`). | baixo | código novo + 1 texto | `fb_hits`, main.c:1272 |
| 6.3 | **Passinho da vitória em todo chefe** (hoje só no ET): o Dante dança automaticamente enquanto o prêmio cai (`p_mode = M_DANCE` no `timer == 60` do `PH_WIN`). | baixo | código novo (1 linha) | main.c:5809 |
| 6.4 | **Contador de combo no estilo Katana Zero** ("x3", "x5") no canto, depois de 3 acertos sem apanhar; com 6 ou 7 acertos seguidos, aparece "SIX SEVEN!". Usa os dígitos do HUD que já existem. | médio | código novo | `draw_hud`, main.c:441 |
| 6.5 | **Tela de game over com fala da mãe** ("Levanta, filho! O jantar tá esfriando!"), sorteada entre 3 frases. | baixo | código novo + texto **(sobreposição com falas)** | `gameover_run`, main.c:6162 |
| 6.6 | **Estatística no fim dos créditos:** "Macarrões perdidos: N" (mortes) e "Passinhos: N". Contadores simples, só para rir. | baixo | código novo | `credits_run`, main.c:7022 |

---

## Top 10 priorizado

| # | Proposta | Por quê | Impacto | Custo |
|---|---|---|---|---|
| 1 | **1.1 + 1.2:** combo que encadeia (cadência do chefe e proteção dos inimigos) | Hoje o Y-Y-Y não funciona como combo. É a base da sensação do jogo, e também encurta as lutas longas | alto | código pequeno |
| 2 | **4.1:** save automático no SRAM | A criança não vai anotar 10 números; no emulador e no celular o `.srm` é de graça | alto | código novo + cabeçalho |
| 3 | **3.1 + 2.1:** "tink" no golpe bloqueado e "!" na fraqueza | Deixa as duas regras centrais (especial invulnerável e fraquezas) legíveis para uma criança | alto | código + arte pequena |
| 4 | **1.3 + 1.4:** brilho e som da carga na roupa normal, cargas em 0,5 s e 1,5 s | Bug de feedback e tempo dobrado em relação ao documento | alto | número + 3 linhas |
| 5 | **3.2 + 3.3 + 3.4 + 3.5:** telegrafia do Skibidi, T-Rex, Bluey e Shin; montinho da Bluey justo; avião do Sahur sem dano no voo baixo | São os pontos "injustos" que fazem criança largar o controle | alto | quase só número |
| 6 | **4.8:** Modo Dante (modo fácil com outro nome) | Rede de segurança que o pai liga quando o filho empacar | alto | código pequeno |
| 7 | **4.3 + 4.4:** fase final com game over na sala e milk shake por sala | Sem isso, a fase final é cruel para uma criança | alto | código pequeno |
| 8 | **5.1:** a chinelada é do jogador | O clímax do jogo hoje é só assistido | alto | código pequeno a médio |
| 9 | **1.8 + 1.9 + 1.7:** tremor de tela, flash branco do chefe e tabela de hitstop | O "peso" Katana Zero dentro do que o SNES aguenta folgado | médio | código pequeno |
| 10 | **4.2 + 2.7 + 4.7:** morrer mantém a roupa, energia cheia na arena, chefe escala com a ordem | Tira atritos invisíveis e suaviza a ordem livre | médio-alto | código pequeno |

Logo atrás:
- 2.3 e 2.4 (Mega Man e loiro menos dominantes);
- 2.8 e 2.9 (cada poder abre uma porta, e o mapa mostra o que falta);
- 5.2 (poderes dos pais);
- 1.5 e 1.6 (pulo e andar).

**Ordem de teste sugerida:** os números da física (1.5 e 1.6) e as cargas (1.4) mudam o alcance dos pulos e o ritmo de todas as fases. Fazer essas trocas por último e rodar o bot em todas as fases depois delas.
