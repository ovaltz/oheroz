# 11 — Aura feita pelo jogo

Data: 30/10/2026. ROM final: `oheroz-claude-code/oheroz_aura.sfc`, a mesma de `revisao/teste/rom_11/depois/`.
Build: `build.sh assets` completo, sem erro, com 135.670 bytes livres na ROM. A aura custa ~1,2 KB de ROM (as paletas) e ~0,6 KB de código.
A mudança do coordenador no `mm_run_specs` (corrida nova do Mega Man) já está neste build. Não mexi nela.
Cópias de antes (`main.c.antes11`, `outfits.py.antes11`, `build_snes.py.antes11` e a ROM) ficaram no scratchpad da sessão. A ROM de antes também está em `revisao/teste/rom_11/antes/`.

## Resumo

1. **Arte nova sem aura** (`ref/lote5`):
   - `db_poder` virou a DANCE/AURA do Dragon Ball;
   - `ssj_poder` virou a DANCE/AURA do loiro;
   - `ssj_dash` virou o JAB/DASH do loiro.

   As três saem com 46 px de altura, do mesmo tamanho do IDLE0. Antes eram 38-42 px de corpo dentro de um quadro de 47 px, por causa da chama.
2. **Brilho da aura no jogo:** duas cópias translúcidas do quadro atual do Dante, atrás dele.
   - Usam a paleta OBJ 4 e ficam deslocadas para os lados e para cima. A união delas é a silhueta "engordada" (dilatada).
   - A cor depende da roupa e pulsa: são 4 tempos de cor e o deslocamento cresce de 2 para 4 px e depois volta.
   - **Não usa VRAM nem DMA a mais** (veja "Decisão" abaixo).
3. **A pose de aura vale para todas as roupas** (antes era só a normal). O soltar continua igual em cada roupa. Veja o item 3 das mudanças.

## Antes e depois

Poses geradas no build (a linha amarela marca 46 px):

![poses](aura/01_db_loiro_poses_antes_depois.png)

No jogo, segurando Y parado:
- 1ª linha: roupa normal antes. Só o fantasma piscando, e nem sempre.
- 2ª linha: roupa normal depois.
- 3ª linha: Dragon Ball e loiro antes. Não entravam na pose: ficavam parados.
- 4ª linha: Dragon Ball (azul-ciano) e loiro (dourado) depois.

![jogo](aura/02_jogo_antes_depois.png)

Todas as roupas (parado e 3 tempos do pulso):

![roupas](aura/03_aura_todas_as_roupas.png)

O pulso ampliado (roupa normal):

![pulso](aura/09_pulso_ampliado.png)

Mãe e pai. As cópias da cabeça ficam atrás da cabeça de verdade:

![pais](aura/04_aura_mae_pai.png)

## Decisão: por que não uma silhueta própria de 48x48

Não há lugar na VRAM de OBJ para os 36 tiles de uma silhueta de 48x48:
- **1ª tabela:** tem o quadro do Dante (colunas 0-5, linhas 0-5) e os socos de energia, onde também entram os gatos, a bola, o ki, o retrato da fala, a nave e o prêmio (colunas 6-13, linhas 0-7). Depois vêm explosões, cabeça dos pais, ícone, bolas, pedra, letra, coração, marreta, disco, pote e itens. Conferi o `obj.bin`: sobram só tiles soltos.
- **2ª tabela:** tem o chefe (até 12x12 tiles), minions, avião, raio, totem e o texto da fala (linhas 8-11). Conferi todos os `obj2_*.bin`: estão cheios.
- **Pegar emprestada a área dos socos durante a aura** seria frágil:
  - o soco carregado sai no mesmo quadro em que se solta o Y;
  - o retrato, o prêmio e o pote usam a mesma área;
  - cada um dos 6 quadros de aura exigiria mais uma cópia de 1152 bytes, disputando o VBlank com o Dante e o chefe.

**Plano B escolhido:** a "silhueta" é feita com os **tiles do próprio quadro do Dante**, que já estão na VRAM, desenhados mais 2 vezes:
- usam a paleta 4, em que todas as cores viram a cor da aura (o contorno mais escuro vira a cor de fora, o resto a de dentro);
- ficam deslocados (−dx, −dy) e (+dx, −dy). Com o Dante opaco por cima, sobra um anel de 2-4 px em volta dele, que é a dilatação da máscara;
- como os tiles são os mesmos, a aura acompanha sozinha o quadro que está na tela, sem descompasso;
- o custo é **zero VRAM e zero DMA de tiles**. Só a paleta de 32 bytes vai para a CGRAM quando a cor do pulso muda (uma cópia pequena, como a `etpal_pend`; não é "cópia grande");
- o build gera as cores: 9 roupas x 4 tempos x 32 bytes (`aura_pal`).

Isso é melhor que o contorno de 1 px (que também precisaria de tiles próprios) e que a silhueta menor, que não seguiria a pose.

**Custo em sprites:**
- 12 sprites a mais (91-102), e mais 4 nos pais (116-119);
- na pose de aura, o fantasma (13-18 / 116-123) fica desligado. Antes ele já piscava na aura com o soco carregado;
- por linha: o Dante mais as 2 cópias são 18 "fatias" de 8 px, contra 12 antes (Dante + fantasma). O limite do SNES é 34. Com um chefe de 96 px na mesma altura (12 fatias) e um projétil, chega perto do limite, mas não passa.

## Mudanças

### `src/main.c`
| Linha | O quê |
|---|---|
| 295-298 | `S_AURA` (91), `PAL_AURA` (4) e as globais `aura_vis`, `aura_ld`, `aura_want`, `aura_pend`, `aura_src`. **Por que a paleta 4:** é a do holograma antigo, e o `holo_pend` nunca é ligado. O `a5_pal4.py` jogou 1500 quadros em 5 states (Minecraft, Skibidi, Matrix e chefe da fase 8) e não achou nenhum sprite na paleta 4 fora da aura. |
| 437-516 | Funções novas. `aura_body` e `aura_head` desenham uma cópia (corpo 48x48 e cabeça 32x16 dos pais). `aura_hide` esconde a aura. `aura_draw` escolhe a paleta da roupa (0-5, loiro = 6, mãe = 7, pai = 8) e o tempo do pulso (mais rápido com a carga cheia), pede a paleta e só desenha depois que ela chega na CGRAM (`aura_ld`), para não aparecer um quadro com as cores do holograma. `aura_dx` = {2,3,4,3} e `aura_dy` = {1,2,2,2}. **Pais:** o corpo das cópias não sobe, porque a cabeça deles está nos sprites 13-14 e as cópias (91+) ficariam na frente dela. Só as cópias da cabeça (116-119) sobem. |
| 679-683 | `vbl_game`: envia os 32 bytes da paleta 4 (`aura_pend`) antes dos `return`. |
| 1668 | Ao soltar o Y na aura: `fire_charge()` só na roupa normal (como antes). Nas outras roupas a carga fica para o quadro seguinte, e o soltar de cada uma roda normalmente: loiro, tiro, bolas, rajada, marreta. |
| 1741 | A pose de aura não exige mais `outfit == 0`. A resistência (`p_res`) continua só na roupa normal (linha 1660, não mexi). |
| 1996, 2043-2047, 2065 | `player_draw`: `au = 1` no quadro de aura. Com aura, o fantasma desliga. O piscar do dano (`p_inv`) também apaga a aura. A aura é escondida antes do fantasma e desenhada depois dele, porque nos pais os dois usam os sprites 116-119. |
| 4273 | `say_hide()`: a aura some quando a caixa de fala abre. Ao fechar, o `say()` já tira a pose (correção 6 do relatório 08). |
| 3928, 4980 | `stage_video()` e o carregamento da fase: a paleta 4 volta a ser a da fase (é o que acontece ao fechar o menu de pausa), então a aura marca que precisa reenviar a dela. |
| 7863 | `main()`: as globais novas começam zeradas (`aura_ld = 0xFFFF`). |

Regras do 816-tcc seguidas: nada de `&&` com `||` na mesma condição, declarações no começo dos blocos e globais inicializadas em `main()`.

### `tools/outfits.py` (o arquivo é LF; mantive LF)
| Linha | O quê |
|---|---|
| 214-245 | `single_pose(name)` lê uma pose sobre fundo magenta (mesma leitura do `ko_specs`) e devolve o recorte e a altura. `poder_spec(name)` gera a DANCE com escala `46 / altura`, medida do cabelo ao sapato, a mesma do IDLE0. |
| 380-386 | `DB_BOX`: saiu a caixa `DANCE` antiga (com a chama azul). |
| 427-434 | `build_dragonball`: DANCE = `db_poder`. A pose antiga entra **só para a paleta** (`_PAL`, descartada depois). Sem ela, os azuis saíam das 15 cores e a bola de ki do JAB/MED/BIG ficava cinza. Com ela, a paleta do Dragon Ball fica praticamente igual à de antes. |
| 458-468 | `SSJ_BOX`: saíram o `JAB` e a `DANCE` antigos. `SSJ_DASH_BODY = 273`. |
| 485-487 | `build_ssj`: DANCE = `ssj_poder`. JAB = `ssj_dash`, na escala do parado (46/286) corrigida pelo tamanho do desenho. O `ssj_dash` é a mesma pose do JAB antigo, mas desenhado 1,77x maior. Medi o corpo do JAB antigo no `ssj_base` (cabelo ao sapato, sem o rastro: 273 px). Assim o soco sai com 44x35 px, o tamanho certo para a pose. Antes saía com 42 px, encolhido pelo `fit` por causa do rastro. |

### `tools/build_snes.py`
| Linha | O quê |
|---|---|
| 139-167 | `AURA_COLS` (cor de dentro e de fora por roupa), `AURA_PULSE` e `aura_palettes()`. O contorno (a cor mais escura, a mesma do `R.outline`) vira a cor de fora; as outras 14 cores viram a de dentro; no tempo mais forte fica quase branca. As cores vão fortes porque a paleta é somada pela metade com o cenário (`CGADSUB 0x50`). |
| 1885-1901 | Junta as paletas das 7 roupas e dos pais e grava `aura_pal` (1152 bytes). |
| 2087 | `aura_pal` entra na lista dos dados. |

### Cores escolhidas
| Roupa | Cor |
|---|---|
| Normal | azul-claro e branco (a energia do jogo) |
| Dragon Ball | azul-ciano |
| Loiro | dourado |
| Treinador | laranja |
| Pirata | magenta |
| Mega Man | verde-limão (a carga do canhão) |
| Chapolin | vermelho |
| Mãe | rosa |
| Pai | violeta |

Para trocar uma cor, basta mudar `AURA_COLS` e rodar o build com `assets`.

## Arte das outras roupas (só aviso, não troquei)

Medido nos quadros gerados: `revisao/aura/poses_todas_antes.png` e `poses_todas_depois.png` (linha amarela = 46 px).

- **Roupa normal** (`ref/aura.jpg`): as 6 poses de baixo não têm aura desenhada. A fileira de cima, com as auras borradas, não entra nos quadros. O personagem sai com 46-47 px. **Ok.**
  - A escala é `47 / maior altura` em vez de `46 / IDLE0`, então o quadro de aura sai 1 px maior, sem problema.
  - A DANCE (`jamal_v2_crop`) também está ok.
- **Treinador:** AURA0/AURA1 (`escola_ataque_a`) e DANCE estão sem aura. **Ok.**
- **Pirata:** **o AURA0 tem aura desenhada**, com riscos escuros e contorno laranja em volta. Todos os AURA0-5 usam esse quadro. O corpo fica uns 10-15% menor que o parado e a aura do jogo fica por cima desse contorno. Vale um quadro novo sem aura, como os do `lote5`.
- **Mega Man:** a DANCE (também a AURA) tem um risco azul de energia à esquerda e uma coisa verde em cima da cabeça. O corpo fica só um pouco menor (44 px contra 46). Opcional.
- **Chapolin:** a DANCE (também a AURA) está sem aura: é a pose com a marreta. **Ok.**
- **Mãe:** o AURA0 tem **redemoinhos escuros desenhados** em volta das mãos e do corpo. O tamanho está igual ao parado (é o mesmo quadro 48x64), mas a aura do jogo fica junto com esses riscos.
- **Pai:** o AURA0 tem a **bola de energia azul na mão**. O corpo sai com 41 px de altura no quadro de 64, contra 59 no parado. Mas a pose é agachada, então não dá para afirmar que está encolhido.

## Testes (snes9x pelo harness, ROM em `revisao/teste/rom_11/`)

Roteiros novos em `revisao/teste/`:
- `a1_aura.py <tag>`: Escola pelo código. Roupa normal parada com Y, andando com Y, START/B com a aura ligada, e depois treinador, pirata, Mega Man, Chapolin, Dragon Ball e o loiro (que vem do carregado do Dragon Ball).
- `a2_fala.py`: uma fala abre no meio da aura.
- `a3_chefe.py <state> <tag>`: aura e menu de pausa na luta de chefe.
- `a4_pais.py`: mãe e pai.
- `a5_pal4.py <states>`: procura sprites na paleta 4.
- `a_sheet.py`: folhas de prints.

Prints em `shots/aura/depois/` e `shots/aura/antes/`; as folhas estão em `revisao/aura/`.

| Cenário | Resultado |
|---|---|
| Normal, Dragon Ball e loiro parados com Y | Os 12 sprites aparecem na paleta 4, com as cores certas (`aura_ld` = roupa x 4 + tempo). O personagem fica do tamanho do parado. |
| Soltar o Y | A aura some. Dragon Ball: vira loiro (`ssj_t` = 287), igual à ROM de antes (286). Os outros soltares também são iguais aos da ROM de antes: o quadro depois de soltar (`dante_cur`) é o mesmo no treinador, no Mega Man e no Chapolin. |
| Andando com Y segurado | Sem aura (`p_mode` 0), carregando como antes. |
| Menu de pausa aberto e fechado com o Y segurado | Com o menu aberto não há sprite de aura. Depois de fechar, a aura volta com a cor certa (a paleta 4 é reenviada). Prints: `aura/05_menu_pausa.png`, `07_chefe_skibidi.png` e `08_fase8_bluey.png`. |
| Caixa de fala no meio da aura | A aura some com a caixa aberta. Depois de fechar: pose normal, `p_charge` = 0 e nenhum soco. Print: `aura/06_caixa_de_fala.png`. |
| Chefe Skibidi (`st_a11sk_boss.bin`, `w96`) | A aura aparece, o chefe fica inteiro e o Dante não perde pedaços. Abre e fecha o menu; a luta continua (`phase` 3). |
| Fase 8, Bluey possuído (`st_a11m8_boss.bin`) | Igual ao Skibidi. No cenário escuro da Matrix a aura fica mais fraca (é somada pela metade). |
| Mãe e pai | O corpo e as cabeças das cópias (116-119) ficam atrás da cabeça de verdade. Ao soltar, 116-119 ficam escondidos. |
| Paleta 4 fora da aura | Nenhum sprite na paleta 4 em 1500 quadros em cada um dos 5 states. |
| Fases com o bot (`run_stage.py`) | Minecraft até o Skibidi e Matrix até o Bluey (áreas 26-27), sem travar. |

## Pendências e cuidados

1. **Só testado no snes9x.** No hardware, o que mais preocupa é o limite de 34 fatias por linha. Com o Skibidi 96x96, os dois projéteis e uma explosão na mesma altura do Dante, pode passar do limite e ele perder pedaços por um quadro. O fantasma do dash já tinha o mesmo risco. Se acontecer no bsnes, a saída é desenhar só uma cópia por quadro, alternando os lados (o pulso disfarça).
2. **Mudança de jogo:** a pose de aura agora aparece em todas as roupas. Antes só a roupa normal entrava nela; as outras ficavam paradas no IDLE carregando. Se o autor preferir como era, basta pôr de volta `outfit == 0 &&` na linha 1741. O brilho continua servindo para a roupa normal.
3. **O "antes" do Dragon Ball e do loiro em pose de aura não existe no jogo,** porque eles não entravam na pose. O antes e depois dessas poses está na folha do build (`aura/01_...`).
4. **Pixels magenta soltos** (borda do fundo da arte) aparecem em quadros do Dragon Ball e do loiro: são 1-3 pixels por quadro, mais ou menos tantos quanto antes. Mudou só onde eles caem: por exemplo, um no IDLE0 do Dragon Ball. Dá para limpar trocando os índices magenta pelo contorno depois do `sprite_set`. Não fiz porque mexe em todos os quadros.
5. **Pirata, Mega Man e mãe** ainda têm aura ou energia desenhada na própria pose (veja a seção da arte). Vale pedir poses novas no mesmo estilo do `lote5`.
6. Não testei a fase 8 contra o pai e o Vírus 96x96 (o bot parou no Bluey, área 27). Esses chefes usam o mesmo caminho do Skibidi (`b96`).
7. O `PROJETO.md` e o `CLAUDE.md` ainda não falam da aura nem da paleta 4. Sugestão para a seção "Memória de vídeo compartilhada": "paleta OBJ 4 = aura (era do holograma); sprites 91-102 = aura".
