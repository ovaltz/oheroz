# oHeroz — contexto do projeto (para o Claude Code)

Jogo pessoal feito para o meu filho. O herói é o **oDantz (Dante)**. É uso privado, então personagens de outras marcas são permitidos (Skibidi Toilet, Minions, Koopa, 67, Bluey Exe, Shin Sonic, Minecraft, Chapolin, Mega Man, Dragon Ball, One Piece, Tung Tung Tung Sahur, Bombardiro Crocodilo).

**Como trabalhamos:** eu gero a arte no Nano Banana (Gemini). O Claude converte a arte e escreve todo o código. Responda sempre em português.

## História e fases
Um ET rouba o lámen do Dante, que ele chama de **"macarrão"** ("MEU MACARRÃÃÃO!!"). Quem mandou roubar foi o Tung Tung Tung Sahur ("Dun Dun Sahur").

| # | Fase | Inimigos | Chefe | Prêmio |
|---|------|----------|-------|--------|
| 1 | Cidade | Minions | ET | — |
| 2 | Escola | Minions + Koopas | Menino 67 | Farmar aura: libera os ataques fortes/carregados |
| 3 | Praia | — | Bluey Exe | Mega Man (pistola d'água) |
| 4 | Parque | — | Dinossauros | Dragon Ball (soco de energia) |
| 5 | Shopping | — | Shin Sonic | Dash |
| 6 | Minecraft | Creeper, Esqueleto | Skibidi Toilet Gigante | Chapolin (marreta) |
| 7 | Espaço | ETs | Tung Tung Tung Sahur montado no Bombardiro Crocodilo | — |

- **Fim da fase 1:** o Dante vence o ET e começa a **farmar aura** para finalizá-lo. O Sahur chega no Bombardiro Crocodilo e derruba o Dante. O **oValtz** (pai do Dante, papel de "Dr. Light") chega e acerta o Sahur, que foge com o ET e o macarrão.
- **oValtz:** mentor. Nas fases seguintes, baús do Minecraft escondidos guardam upgrades; ao abrir, aparece um holograma do oValtz explicando (holograma = folha normal com paleta translúcida). Folha do oValtz: `ref/f1/valtz.jpg` (entra pulando, carrega a manopla e soca o aviao; usa as cores 8-15 da paleta 1 no lugar dos minions).
- **Inimigos comuns da fase 1:** "Minion Raivoso" (menino laranja de camisa do Brasil), arte própria no lugar dos Minions.
- **67:** loirinho de moletom cinza. **Bluey Exe:** versões normal e com raiva. Chefe da fase 5: folha `ref/shin_boss.jpg` gerada pelo usuário.
- **Ainda em aberto:**
  - One Piece (soco que estica) como baú pirata escondido na Praia?
  - Dragon Ball como raio de energia?
- **Comidas que curam:** Chocolate e Milk Shake.
- **Roupa base:** moletom preto **sem touca levantada**, black power grande, caveira branca, jeans e tênis branco. As outras roupas só são ganhas depois dos chefes.
- **Estilo visual:** pixel art 16-bit neo-noir no estilo Katana Zero. Os poderes vêm da imaginação: ao atacar, aparece um punho ou arma de energia azul translúcida.

## Controles (SNES)
| Botão | Ação |
|-------|------|
| B | pula |
| Y | soco |
| Segurar Y e soltar | soco de energia (médio 0,5 s; grande 1,5 s, só depois do 67). Carrega andando e pulando |
| Segurar Y parado | pose de farmar aura (também enche a barra de poder) |
| X | passinho do Jamal |
| A | dash |

**Dança:** uma única pose, alternada com o espelho dela, no tempo 4 4 4 2 2 2 (unidade de 7 frames).

## Tecnologia
- **SNES com PVSnesLib 4.4.0.** Compile com `make` (exige `PVSNESLIB_HOME`).
  - ROM LoROM SlowROM de 16 bancos.
  - Cada seção precisa ter no máximo 32 KB. O `build_snes.py` agrupa as seções sozinho.
- `tools/build_snes.py` é o gerador de assets (Python, PIL, numpy, scipy). Ele produz `gfx/*.bin`, `data.asm`, `src/gen.h` e prévias. Rode antes do `make`.
- `tools/sheets.py` recorta as folhas geradas: `cut_columns`, `cut_grid` (descarta fantasmas borrados), `split_wide` (separa quadros grudados), `vote` e `convert`.
- `tools/ref_sprites.py` cuida de paleta, outline etc. `gb_assets.py` e `art_sprites.py` vieram do projeto de Game Boy.
- **Vídeo:**
  - Modo 1: BG1 4bpp para a fase, BG2 4bpp para o skyline em parallax e BG3 2bpp para o HUD.
  - Modo 3 (8bpp) para as telas de título e intro.
- **VRAM (em words):**

  | Endereço | Conteúdo |
  |----------|----------|
  | 0x0000 | OBJ |
  | 0x1000 | tiles do HUD |
  | 0x1400 | mapa do HUD |
  | 0x2000 | BG1 |
  | 0x4000 | BG2 |
  | 0x7000 | mapa do BG1 (64x32) |
  | 0x7800 | mapa do BG2 |

- **Paletas OBJ:** 0 Dante, 2 inimigo, 3 diversos, 5 fantasma (translúcida), 6 energia (translúcida).
- **Paletas BG:** 0 texto, 1-2 fase, 3-7 skyline. Por isso o cenário da frente cabe em uns 3 grupos de 15 cores.
- **Dante:** sprite de 48x48 feito com 1 OBJ 32x32 + 5 de 16x16. Os quadros são enviados por DMA no VBlank (`vbl_game` em `src/main.c`).
- **Coluna do mapa:** `src/vram.asm` tem `dmaCopyVramCol` para fazer streaming de colunas.

## Estado atual (v0.4)
- Fase 1 nova e testada com bot (sem lag): cenário das artes do usuário (`ref/f1/`, montado por `tools/stage1.py`), Minions Raivosos, chefe ET (anda, atira, pula, 14 de vida), cena do Sahur e do oValtz.
- VRAM nova: OBJ em 0x0000 e 0x1000 (duas tabelas; ET enviado por DMA na segunda), HUD 2bpp em 0x2000, tiles da fase em 0x2200, fundo encostado em 0x7000, mapas 0x7000/0x7800/0x7C00.
- Limite de tiles: fase + fundo cabem em ~1240 tiles; prédios mais altos/variados estouram.
- **Provisórios:** sem som; `aura_ok` e `dash_ok` ligados para teste; o soco/machucado ainda vêm das folhas de dança.
- Os testes eram feitos com o core libretro do snes9x via Python (ctypes) e bots que jogam sozinhos. Esse script não está no pacote. No PC, dá para testar à mão com snes9x, bsnes ou RetroArch.

## Vida (v0.5)
- Barra de vida vertical estilo Mega Man X embaixo do retrato (BG3, paleta 1); chefe tem barra à direita (BG3, paleta 2). Dante começa com 16 pontos (2 por tile); limite 28. Baú de "coração" deve aumentar p_max em +4.
- Dano: minion 2, ET encostando 3, tiro do ET 3.
- 2 em 3 minions soltam vida (+4) ao morrer; hoje o ícone é um coração provisório. Trocar por Chocolate (+4) e Milk Shake (+10, mais raro) quando a arte chegar.
- Game over: tela própria (provisória, montada por código) com CONTINUAR / SAIR. Continuar volta no checkpoint da arena do chefe se já tinha chegado lá.

## Decisões de 15/10 (tarde)
- HUD: tirar o retrato do Dante de cima da barra; o usuário vai gerar uma arte de HUD.
- Texto da tela de fim: "GAME OVER" (não "FIM DE JOGO").
- Fase secreta: inimigos variados de todas as fases. Chefe final ainda a pensar.
- Koopa: gerar inimigo original parecido (tartaruga).
- Inimigos novos para Praia e Shopping: propostos da turma do Sahur (Tralalero Tralala, Ballerina Cappuccina) + caranguejo e carrinho possuído.
- Memória: ROM pode ser grande (até 4 MB+); o limite é o que está na tela ao mesmo tempo. Quadros do Dante são enviados da ROM a cada troca, então folha completa por roupa é viável.

## Roupas e habilidades (15/10, proposta)
- Roupas (prêmio do chefe): Escola = a definir (sugestão: ninja, já existe ref/move_red.jpg), Praia = One Piece, Parque = Dragon Ball, Shopping = Mega Man, Minecraft = Chapolin.
- Habilidades (em baús, estilo cápsulas do Dr. Light): Escola = farmar aura, Praia = rasteira, Parque = pulo duplo, Shopping = dash, Minecraft = a definir (sugestão: pular na parede).
- HUD estilo Mega Man X: ícone da roupa atual + barra de vida + barra de poder (energia da roupa especial). Ícones e moldura serão gerados pelo usuário; preenchimento das barras é por código. Sugestão de item que recarrega poder: lata de guaraná.

## Vidas (15/10)
- Barra de vida e quantidade de vidas são separadas (estilo Mega Man X). Proposta: começa com 3 vidas; barra zerou = perde 1 vida e volta no último checkpoint (meio da fase e porta do chefe); 0 vidas = GAME OVER (continuar volta com 3 vidas). Vida extra: item raro (sugestão: pote de macarrão). Número de vidas aparece no HUD ao lado do ícone da roupa.

## Feedback de jogo (15/10 noite)
- Carregar o poder obriga a ficar parado e o soco é curto: Dante fica em desvantagem. Proposta: carregar andando e pulando (brilho em volta, estilo Mega Man X); soltar Y no médio/grande dispara o punho de energia como projétil (médio ~meia tela, grande atravessa a tela e vários inimigos). A pose de farmar aura fica só quando está parado carregando (visual), sem travar o movimento.

## Decisões (15/10, 23h)
- Carga: até vencer o 67 só dá para carregar o soco médio; depois do 67 libera o carregado (grande). Carregar andando/pulando (ver feedback acima).
- Cena de diálogo depois da fase 1 (após o Sahur fugir): oValtz "vamos pra casa"; Dante "não, primeiro preciso recuperar meu macarrão"; celular toca, é a mãe (caixa de diálogo com retrato): "Vem pra casa já!"; Dante "Mas mãeee..."; Mãe "Não acredito não, Charlene. Tá bom, então derrota logo esses Cuecas Duras e chega em casa antes do jantar. Te amo." (texto atualizado 16/10); oValtz sorri com gota na testa e mão na cabeça: "Então vou na frente ver se descubro algo e a gente vai se falando."; os dois saem da tela. Precisa: caixa de diálogo, retratos (Dante, oValtz, mãe), fonte com minúsculas e acentos.
- Trecho de triciclo de guerra no Parque dos Dinossauros, com velociraptors correndo atrás (fase de veículo com rolagem automática).
- Céu da fase 1: as faixas lisas do céu cortam o topo dos prédios do fundo. Corrigir trocando só os pixels de céu (por cor), sem cortar por linha.
- Roupa da Escola: o usuário vai gerar uma inspirada em algum personagem.

- Voz: sem gravação de voz no jogo (decisão 16/10). A cena do oValtz sequestrado usa efeitos sonoros (chiado de rádio, glitch, "fala" sintetizada em bipes graves e distorcidos sincronizada com o texto). Espaço de áudio vai para as músicas.

## Música (16/10)
- Aprovada a demo music/oheroz-demo-musica-cidade-v3.mp3 (music/demo_cidade3.py): clima synthwave escuro (Katana Zero) + batidas de trap e funk tamborzão da música de chefe (music/demo_chefe.py), 130 BPM, dó menor, até 8 canais. Por enquanto essa trilha vale para todas as telas.
- Referências do usuário: "kage_boom" (phonk/trap oriental, 143 BPM, si menor) e uma faixa estilo Katana Zero (synthwave, 112 BPM, dó menor).

## v0.6 (16/10)
- **Soco carregado:** carrega andando/pulando; soltar dispara o punho de energia. Médio: 120 px, dano 2, estoura no primeiro. Grande: atravessa a tela, dano 3 (`big_ok`, travado na fase 1). Custam 2/4 de poder.
- **Barra de poder** (amarela, 16): volta 1 a cada 2 s; farmar aura parado enche rápido; guaraná enche tudo.
- **HUD horizontal** (BG3 paletas 0-3): ícone da roupa (sprite 32x32), vida verde, poder amarelo, "X3" de vidas, barra vermelha do chefe à direita.
- **Vidas:** 3. Morreu com vida sobrando: volta no checkpoint (meio da fase x=760 ou porta do chefe). Sem vidas: GAME OVER (arte do usuário) → continuar volta com 3.
- **Itens:** chocolate +4, milk shake +10, guaraná (poder), copo de miojo (+1 vida, desenhado à mão). Sorteio por inimigo: 13/32, 3/32, 5/32, 1/32.
- **Dante:** quadros novos das folhas dante_combate_b / dante_derrotado_a (recortados por caixas em `BOX_SHEETS`) e cena_poses_a (celular). 26 de 27 quadros possíveis.
- **Final da fase 1:** nave-mãe (sprite 128x64 espelhado, no lugar dos socos) + raio trator (janela de cor do SNES) puxa aviao, ET e disco. Depois a conversa (tools/dialog.py): caixa no topo (BG3 com base trocada para 0x1000 durante a conversa, tiles 2bpp em 0x1800), retratos 48x48 na área do ET, fonte proporcional com minúsculas e acentos, 8 páginas. Os dois saem e aparece CONTINUA...
- **Som (SNESMOD):** `music/build_audio.py` gera `res/sfx.it` (16 efeitos, 8-12 kHz) e `res/cidade.it` (7 canais, canal 8 livre para efeitos, eco curto). O Makefile monta o soundbank (bancos 16-17; ROM agora com 32 bancos / 8 Mbit). `sfx(SFX_...)` toca um efeito.
- Ordem do build: `python3 music/build_audio.py` (só quando mudar som) → `python3 tools/build_snes.py` → `make`.

## v0.6.2 (16/10)
- Só uma cópia grande de quadro (Dante, ET ou oValtz) por VBlank; antes estourava o tempo e o ET ficava sem cabeça.
- Checkpoint do meio da fase marcado por uma bandeira (vermelha abaixada → verde erguida), sem aviso escrito.
- Avisos agora numa caixa no meio da tela, do tamanho do texto (linhas 11-13 do BG3).
- Som: decaimento gravado nas amostras (sem estalos), ondas mais escuras.

## v0.7 (16/10)
- **Escolha de fases** (`select_run` em main.c): arte mapa_fundo_b em Mode 3, seis quadros (Escola, Praia, Espaço / Parque, Shopping, Minecraft), cursor de cantos (sprites em 0x6000, paleta 7 = cores 240-255 que a imagem não usa), Dante no meio, cadeado no Espaço até vencer os 5 (`beaten`, bits 0,1,3,4,5). Fases 2-6 mostram "EM BREVE!".
- Depois de vencer a fase 1 vai para a escolha. Atalho de teste: SELECT na tela de título.
- Checkpoint agora é o totem de pecas_fase_b (32x48 na segunda tabela, col 12 linha 10); o ligado entra por DMA (`totem_on`).
- Globais não são zeradas sozinhas: inicialize em main().
- Avisos da fase (v0.7.1): caixinha de 16 px de altura do tamanho do texto, desenhada no build com a fonte proporcional (`render_msg`, até 160 px). O BG3 do HUD agora tem só X, dígitos, barras e 40 tiles do aviso atual (enviados por DMA ao mostrar).

## v0.8 (16/10) — Fase 2: Escola
- Artes em `ref/f2/` (copiadas do Downloads/oHeroz): walls_b (mural, mural de avisos, portão), props (bola, livros, mochila, mangas, bebedouro, lixeira, planta, bandeira), silh (árvore com portão e cesta, varal de bandeirinhas), bairro (fundo com a escola; o céu verde vira degradê de fim de tarde), boss67, tartaruga, bau_holograma. Montagem em `tools/stage2.py`.
- Motor com duas fases: `stage_select_data(n)` troca os ponteiros (bg1/bg2/mapa/colisão/céu/paletas/inimigos/chefe/obj2). Arquivos da fase 2 terminam em `_2`. Inimigos: o bit 15 do limite direito marca tartaruga (3 de vida, vira casco e desliza).
- 67 usa o lugar e a lógica do ET (20 de vida), joga um "67" amarelo. Ao vencer: PH_WIN (Dante dança), "Novo poder: soco grande!" (`big_unlocked`), marca `beaten` bit 0 e volta à escolha de fases.
- Baú com holograma do oValtz (x=1250, por enquanto no caminho): libera `aura_unlocked` (farmar aura). O holograma 64x64 usa a área do chefe e a paleta 4 (translúcida).
- Fluxo: título → (intro + fase 1) → escolha de fases; ESCOLA joga a fase 2. Roupa de treinador ainda não entra (próximo passo).

## v0.9 (16/10) — Roupa de treinador
- `tools/outfits.py`: quadros do treinador (roupa_escola + escola_ataque_a, mesmos nomes do Dante; poses que faltam usam a mais parecida), ícone do HUD (icones_roupas, 6º), transformação (transformacao_b: 5 quadros com paleta própria) e os 4 gatos (laranja, preto, cinza, preto e branco: corre, corre, arranha) + bola.
- L/R troca a roupa (só se `outfit_unlocked` bit 1): transformação de 50 quadros (`tf_t`), depois `apply_outfit` troca a origem dos quadros (`dante_src`), a paleta 0 e a 5 (fantasma), o ícone e os tiles dos socos de energia (cols 6-13 da OBJ) pelos do gato atual.
- Treinador: Y joga a bola (gasta 2 de poder); a bola faz arco, abre e sai um gato que corre pelo chão e arranha o primeiro inimigo/chefe (dano 2). Cada bola, um gato diferente. Sem carga nessa roupa.
- Vencer o 67 libera a roupa ("Nova roupa: Treinador!" / "L e R trocam a roupa"). Cada fase começa com a roupa normal.
- Baú da Escola agora fica escondido em cima do mural de avisos (x=1096): sobe pelo bebedouro (x=1000). Só abre de pé em cima do muro.

## v0.9.1 (16/10)
- Fim do chefe: o 67 senta e cai do céu o prêmio (ícone da roupa, translúcido, quicando e brilhando). O Dante anda até ele e pega: transformação automática em treinador + "Nova roupa: Treinador!", "L e R trocam a roupa", "Novo poder: soco grande!", depois volta à escolha de fases.
- Alturas da fase 2 alinhadas à grade de colisão (bebedouro e lixeira 32 px, mural de avisos 88 px, baú em y=48): o Dante não flutua mais em cima deles.
- Decisão do usuário (17/10, substitui a anterior): roupas ficam nos baús; chefes dão poderes.
  Baú da Escola = roupa de treinador (`outfit_unlocked |= 2`). Chefe 67 = poder Six Seven (prêmio `award67`):
  aura (`aura_ok`) + carregado forte (`big_ok`): soco grande na roupa normal, 3 bolas/gatos na de treinador.

## v0.9.3 (17/10)
- Bolas múltiplas (NB=3, sprites 63-66), carregado do treinador solta 3 bolas em leque (custo 2 de poder).
- Prêmio do 67 = esfera "67" (build_award67), pose de aura ao pegar, mensagens TXT_P67A/B/C.
- Próximo (decidido 17/10): combo desde o início (Y,Y,Y = soco, soco, chute; baixo+Y = rasteira;
  pulo+Y = chute aéreo). Precisa de arte nova do Dante (chute, rasteira, chute aéreo) via Nano Banana.
  Chefes dão poderes; baús dão roupas. Treinador sem combo próprio por enquanto.

## v0.9.4 (17/10)
- Nada de carregar nem farmar aura antes do Six Seven (`aura_ok = aura_unlocked` em todas as fases; a cena do fim da fase 1 força a pose sozinha).
- Combo Y, Y, Y (`p_combo`, janela `p_combo_t` 24 quadros). Roupa normal: soco, soco, golpe final (`p_fin`: dano 2, alcance 34, pose MED até chegar a arte do chute).
  Treinador: soco, soco, bola de gato (de graça). Soco do treinador usa a pose de braço esticado (BIG da folha escola_ataque_a); não existe pose de soco dele.
- Treinador carregado (depois do 67): médio = 1 bola (2 de poder), cheio = 3 bolas (4 de poder). `p_thr` marca arremesso (não conta como soco).
- Tirado o aviso "Fase 2: Escola" do início e o tutorial de aura da fase 1 (agora "Aperte Y 3 vezes: combo").

## v0.9.5 (17/10)
- Arte nova em `ref/lote3/`: dante_chutes (chute preparando/esticado, rasteira 2 quadros, voadora) e treinador_soco.
  Recorte por caixa com `SH.cut_clip` (poses grudadas). Quadros 26+ (KICK0, KICK1, SWEEP0, SWEEP1, AIRK) ficam no bloco `dante_x` / `dante_tr_x` (`dante_xsrc`).
- Golpes (`p_fin`): 0 soco, 1 chute (3o do combo), 2 rasteira (baixo+Y: escorrega e passa por baixo de tiros), 3 voadora (Y no ar). Dano 2 nos três. `melee_on()` decide a janela de acerto.
- Treinador: soco de verdade (JAB = treinador_soco), arremesso prepara com BIG (bola atrás da cabeça) e solta com MED. No ar ou com baixo ele só soca.
- Fim da fase 1: o Dante dança o passinho em cima do ET (antes formava aura). Aviso "Passinho da vitória!".

## v0.9.6 (17/10)
- Treinador com o mesmo combo da roupa normal (soco, soco, chute, rasteira, voadora; usa as poses de soco/pulo dele no lugar dos chutes).
  X joga a bola normal (2 de poder; na roupa normal o X continua sendo o passinho). Carregado depois do Six Seven = 3 bolas (meio segundo, 4 de poder).
- Sala secreta da Escola: seta para cima no portão do meio (x≈880) entra numa sala (`room_go`, `in_room`). A sala usa colunas do próprio mapa
  (`ROOM_COLS` em stage2.py: chão, portão, mural colorido; nenhum tile novo), céu desligado (BG2) e colisão própria (`room_coll_2`). Sem dica no portão (decisão do usuário).
  Baú no chão da sala (x=176). Sai pelo mesmo portão com seta para cima.
- Baú aberto continua aberto ao voltar na fase (`chest_st` = 2 se a roupa já foi ganha). Ainda não há bateria/save: desligar o jogo zera tudo.
- Corrigido: linha do aviso (BG3 linhas 11-12) com lixo da RAM aparecia atrás do cenário; `msgbuf` zerado no início.

## v0.9.7 (17/10)
- Escola já vencida (`beaten` bit 0): o 67 não aparece mais; andando até o fim da tela (x ≥ LEVEL_PX-52) a fase termina e volta para a escolha.
- Holograma do oValtz flutua em cima do baú (alto, para não sumir no mural: ele é translúcido).
- Pedidos de arte (17/10): oValtz correndo (para sair da tela no fim da fase 1) e chutes do treinador (mesmas 5 poses do dante_chutes).
- Ideia (fase 2 feita): portões secretos em toda fase, como o cano do Mario; apertar para cima entra numa sala com o baú (roupa/poder/vida).

## v0.10 (17/10) — Escola 3x, luta na quadra, energia nova
- **Áreas:** a Escola tem 4 áreas de 1792 px (`cur_area` 2 rua, 3 pátio, 4 corredor, 5 quadra). No fim da área a tela escurece e
  `stage_run` devolve 2; `play_stage` carrega a próxima (`area_keep` mantém vida, energia e roupa). Morreu: volta no começo/totem da área atual.
  Dados por área com sufixo `_2`, `_2b`, `_2c`, `_2q` (tools/stage2.py: `AREAS`, `LAYOUT_A/B/C`, `ENEMIES_*`, 8 inimigos por área, sobra = `DUMMY`).
  Cada área tem tiles próprios (limite ~930 tiles de BG1 com o fundo de 11 linhas). Tudo alinhado em 8 px para repetir tiles.
  Fachadas novas por caixa (`PROPS` com 'box'): escola, casa, cantina, cantina2, quadra_f (fim do corredor).
- **Quadra (área 5):** BG2 = fundo da quadra (sem rolar), BG1 = chão da quadra. Entrou: checkpoint 2 e o 67 aparece. Com o 67 já vencido, o fim da área 4 encerra a fase.
- **67 com 2 barras** (`boss67_update`, `et_bar`, HP_67 = 14 por barra). Barra 1: anda, 3 tiros "67", dança six seven (aberto, sem dano de encostar).
  Barra 2 (bravo, mais rápido): tiro alto + baixo, corre quicando a bola, arremessa a bola que quica, dança curta. Troca de barra: `ES_RAGE` ("O 67 ficou bravo!").
  Quadros extras do 67 em `et_2` (F_B_DANCE0/1, F_B_DRIB0/1, F_B_THROW); bola no tile T2_BALL. Projéteis `pr_*` (2, sprites S_RAY e S_PLANE).
- **Energia:** roupa normal ilimitada (soco médio/grande e aura não gastam). Treinador: X = 1 bola (1), carregado = 3 bolas (3). Só a lata de refri recarrega; sem recarga sozinha.
- **HUD vertical:** vida (col 2) e energia (col 3, só com roupa especial) embaixo do ícone; chefe na col 29. `bar_col` + `hcol`, enviados por `dmaCopyVramCol`.
  As linhas do aviso (11-12) copiam os tiles das barras (`msg_keep_bars`).
- **Treinador:** chutes de verdade (treinador_chutes_b). Carregado: 3 gatos diferentes (gatos 2 e 3 nos tiles do disco/lamen, `cat3_pend`; `objr_pend` devolve ao tirar a roupa).
- **Fim da fase 1:** oValtz acena correndo e sai (VZ_RUNWAVE, VZ_RUN0/1 de valtz_corre_b).

## v0.11 (17/10) — Praia
- Fim da fase 1 sem "Continua...": os dois saem e vai direto para a escolha. Holograma logo em cima do baú.
- 67: o "67" não espelha; se apanha no ar, cai (antes ficava flutuando). Mesma correção no ET.
- **ROM agora 16 Mbit (64 bancos, hdr.asm ROMSIZE $0B).** `msg_tiles` dividido em `msg_tiles`/`msg_tiles2` (48 avisos por bloco).
- **Praia** (tools/stage3.py, sufixos `_3`, `_3b`, `_3q`, `_3l`): área 6 calçadão (pedra portuguesa), 7 areia com 3 buracos de água
  (colisão 5 = sólido + bit 4: Dante anda na metade da velocidade), 8 arena na areia, 9 loja de pranchas (sala secreta).
  Loja: seta para cima na porta da "Aluga-se prancha" (LOJA_X=360) → `stage_run` devolve 3; sai pela esquerda com seta para cima → 4 (volta em LOJA_X+60).
  `s_one` = sala de uma tela (câmera e parede travadas em ARENA_X), `s_bgfix` = fundo parado (quadra e loja), `spawn_x` = onde nasce ao trocar de área.
  Baú da loja = roupa de pirata (`outfit_unlocked` bit 2). Inimigos: tubarão (Tralalero) no lugar da tartaruga, caranguejo no lugar do minion.
- **Bluey Exe** (`boss3_update`, quadros 64x64, `et_3n`/`et_3r`, 12 quadros cada, DMA de 2048 bytes). Barra 1 (normal): anda e dá patada, fica parado depois (hora de bater).
  Troca: `ES_RAGE` pisca, troca para os quadros e a paleta da raiva (`bl_pal_r`, `etpal_pend`). Barra 2: corre de um lado ao outro, bote, cava e anda por baixo da areia
  (invulnerável) e sai embaixo do Dante, depois ri (hora de bater). Gatos dão dano dobrado e atordoam. Prêmio: dash no ar (`airdash_unlocked`, esfera `award_air`); beaten bit 1.
- **Roupa de pirata** (outfits.build_pirate: roupa_onepiece + pirata_extra_b, ícone 3º de icones_roupas). L/R passa pelas roupas liberadas.
  X = soco que estica (até 84 px, dano 2, 1 de energia; braço = sprites S_FX/39/63-66 com tiles de `pi_fx`). Carregado (Six Seven) = rajada (`p_fin` 4, 40 quadros, 3 de energia).

## v0.12 (17/10)
- 67 com uma barra só (HP_67 36, fica bravo na metade). Só o Bluey Exe tem 2 barras (HP_BLUEY 28 cada). Chefes batem mais (BOSS_DMG 4).
  Fraqueza: o chefe só toma dano dobrado da roupa certa (Bluey = treinador). Fraqueza do 67: a definir.
- `et_iv`: depois de um acerto o chefe fica 14 quadros sem tomar dano (7 na rajada). Antes o soco acertava todo quadro quando ele não entrava em ES_HURT (corrida, dança): a 2ª barra do Bluey sumia num golpe.
- Tubarão 64x64 (OAM 67-74). Areia sem emenda. Água: Dante afunda 18 px e a água (tiles com prioridade a partir de y=184) cobre as pernas; anda na metade da velocidade.
- Energia separada por roupa (`pow_o[3]`, troca em `apply_outfit`). Toque duplo para frente = dash. Rajada do pirata: anda socando com 4 punhos.
- Capa para emulador: ref/capa_thumb.png (RetroArch: thumbnails/Nintendo - Super Nintendo Entertainment System/Named_Boxarts/<nome da ROM>.png).

## v0.13 (17/10)
- **Bug do compilador (816-tcc):** `if (a != 2 || b != X || !c || d || e) return;` falhou (entrava na sala secreta em qualquer fase). Prefira vários `if` simples para retornos com muitas condições.
- Sala secreta só na rua da Escola (portão do meio) e a loja na Praia. Tirado o tutorial do início.
- Dash (chão, ar e toque duplo) só depois de vencer a Bluey Exe (`dash_ok = airdash_unlocked`).
- Minion das fases 1 e 2 com 32x48 (altura do Dante): topo 32x32 + 2 pernas 16x16 (OAM 75-82, `MINION_POS` no build). Na Praia o caranguejo continua 32x32.
- Itens raros: ~1 em 5 inimigos solta algo (sorteio de 64 em `item_drop`).
- **Bola de futebol** (`fb_*`, OAM 83-84, tiles 14/46 da 1a tabela): 2 por área (`fb_pos`). Soco/chute lança a bola; encostar conduz; dash chuta forte. Rolando rápido dá 2 de dano em inimigos e chefes.
- **Letras O-D-A-N-T-Z** (`letters`, bits 0-5): uma por fase (`ltr_tab`: O Cidade x1010, D pátio da Escola em cima do mural x1232, A Praia em cima do 2º buraco de água). Tile 78 recebe a letra da fase por DMA. Vão contar para abrir a fase secreta.
- **Menu do título** (`title_menu`): Começar, Configurações (efeitos, música, 3 esquemas de botões via `remap`), Código. A imagem escurece com subtração de cor (`dim_bg1`).
- Texto em tempo de execução nas telas Mode 3: `tm_text(linha, coluna ou -1, "TEXTO")` com `asc2gl` (gen.h). Códigos: { Ç, } Õ, | Ó, ~ Ã, ^ Ê, ` É, @ Ú.
- **Código de save** (6 letras de BCDFGHJKLMNPRSTX): `pw_make`/`pw_apply` guardam chefes vencidos, roupas e letras com conferência. Aparece no menu do oDantz.
- Escolha de fases começa no rosto do oDantz (índice 6, retângulo 7 em `sel_rect`). A abre `menu_run`: roupas ganhas (as outras com "?"), letras e código.

## v0.14 (17/10) — Shopping
- **Fraquezas:** 67 e Bluey = gatos do treinador (dano dobrado com `outfit == 1`). Shin: fraqueza futura = Dragon Ball (roupa do Parque).
- **Shopping** (tools/stage4.py, artes em `ref/f4/`, sufixos `_4`, `_4b`, `_4q`, `_4l`; `cur_stage` 4, áreas 10 corredor das lojas, 11 praça de alimentação,
  12 arena do Shin no átrio (fundo parado), 13 depósito secreto). Porta do depósito: loja "Black Friday" (`SDOOR_X` 600, seta para cima). Baú = roupa Mega Man (`outfit_unlocked` bit 3).
  Fachadas em ~104 px de altura e repetidas (alinhadas em 8 px) para caber na VRAM (~670 tiles por área + 384 do fundo).
- Inimigos: Ballerina Cappuccina (32x48 no lugar do minion; o machucado usa as pernas do quadro 0) e carrinho possuído (64x64 no lugar do tubarão, `big`).
- **Shin** (`boss4_update`, quadros 64x64 `et_4`, mesmo DMA do Bluey): uma barra (HP_SHIN 40, bravo na metade). Corre de um lado ao outro, bola giratória que pula
  em cima do Dante (não toma dano girando), bote com as garras; fica rindo depois (hora de bater). Prêmio: **pulo duplo** (`djump_unlocked`, `award_dj`, beaten bit 4).
- **Roupa Mega Man** (outfits.build_megaman, roupa_megaman.jpg, ícone 4º de icones_roupas): X = tiro de água (1 de energia, `fire_shot(1)`), carregado = jato grande que atravessa (3).
  Tiros na paleta de energia (`mm_fx` no lugar dos socos). L/R passa por 4 roupas. `pow_o[4]`.
- Letra N do nome escondida na praça (área 11, x 272, alto).
- **Bug do compilador de novo:** `(a == 2 && b) || X(a)` com macro de `||` falhou em `chest_here`. Regra: nada de `&&` misturado com `||`; usar funções com ifs (`is_loja`, `door_here`).
- O laço do jogo roda a 30 quadros por segundo (o contador `frame` sobe a cada 2 VBlanks); nos testes, esperas de tempo contam em dobro.

## v0.15 (17/10) — Parque (arte dos dinossauros pendente)
- **Parque** (tools/stage5.py, artes em `ref/f5/`, sufixos `_5`, `_5b`, `_5q`, `_5l`; `cur_stage` 5, áreas 14 entrada (arco, coreto, lanchonete, lago que deixa lento),
  15 **trilha do triciclo** (rolagem automática), 16 arena do T-Rex na beira do lago (fundo parado), 17 tenda "Exposição de Dinossauros" (sala secreta, `TENDA_X` 1240)).
  Baú da tenda = roupa **Dragon Ball** (`outfit_unlocked` bit 4; X = ki, carregado = Kamehameha, `db_fx`). L/R passa por 5 roupas, `pow_o[5]`.
- **Triciclo** (`trike_update`, `s_auto`, `auto_x`): a tela anda 2 px por quadro; o Dante vai num quadro 64x64 desenhado na área do chefe (`et_5t`, paleta `obj_pal_5t`).
  B pula, Y/X atira (projétil do soco de energia), esquerda/direita andam na tela. Raptors (2, sprites do tubarão 67-74) nascem atrás, passam o Dante e voltam de frente; dano 3.
  Fim da trilha (`auto_x >= CAM_MAX`) leva para a arena. A letra T fica no ar no meio da trilha (pular no triciclo).
- **T-Rex** (`boss5_update`, `et_5`, HP_TREX 44, bravo na metade): investida até a parede (fica tonto), pisão que faz onda no chão (pule!), mordida de perto/rabada; ruge depois (hora de bater).
  Fraqueza: pirata. Prêmio: **pulo na parede** (`wjump_unlocked`, `wall_touch`, `p_wj`; beaten bit 3).
- Fraqueza do Shin = Dragon Ball (`outfit == 4`).
- v0.16: arte de verdade dos dinos (estava nos Gemini_Generated_Image do Downloads, renomeados em `ref/f5/`): raptor.jpg, trex_a/b.jpg (chapéu voa), ptero.jpg, pedras.jpg, guepardo.jpg (ainda sem uso).
  Triciclo: pedras no caminho (`ROCKS` em stage5.py → `rock_x` no gen.h; bater = dano 2, pular), pterodátilo (64x32, sprites 19-20) atravessa pelo alto e solta pedra
  (tile 110, sprite 21); tiro do triciclo derruba (pulando). Tiro do canhão com a bola azul da folha triciclo_b (`tk_fx`).
- Corrigido: baú da tenda não aparecia (`chest_here` não conhecia a área 17). **Lembrete:** ao criar sala secreta nova, `is_loja` cobre tudo.
- `area_has_next()` / `boss_done_next()` substituem as condições longas de fim de área (bug do compilador).

## v0.16.1 (17/10)
- Pterodátilos também na entrada do Parque (`ptero_update` usa `cam_x` fora do triciclo; sprites 86-88; golpe no pulo derruba).
- Pedras da trilha não dão dano: só seguram o triciclo (empurram `tk_off` para trás). A pedra que o pterodátilo solta continua dando 2.

## v0.17 (17/10) — Minecraft
- **Minecraft** (tools/stage6.py, artes em `ref/f6/`, sufixos `_6`, `_6b`, `_6q`, `_6l`; `cur_stage` 6, áreas 18 superfície (chão de blocos 16x16 da folha blocos.jpg,
  casa, torre, árvores, pilhas de blocos sólidas), 19 caverna com 3 poças de **lava** (colisão 9 = sólido + bit 8: queima 2 e joga para cima),
  20 arena do Skibidi na caverna (fundo parado), 21 mina secreta (porta "MINA", `MINA_X` 1180)).
  Baú da mina = roupa **Chapolin** (`outfit_unlocked` bit 5): X = marretada (`p_fin` 5, dano 3, alcance 46, 1 de energia); carregado = gira a marreta andando (rajada, 3).
  `melee_reach()` / `melee_dmg()` centralizam alcance e dano. L/R passa por 6 roupas, `pow_o[6]`. Menu: "?" agora é 16x16 (tile 100).
- Inimigos: esqueleto (32x48 no lugar do minion) e bomba de abóbora (64x64 no lugar do tubarão). A folha da aranha veio com o fundo estragado (não usada).
- **Skibidi Toilet Gigante** (`boss6_update`, `et_6`, HP_SKIBIDI 48, bravo na metade): pulo com jato d'água (onda no chão, pule), fecha a tampa e escorrega até o Dante
  (invulnerável, encostar dói), língua de perto, investida; fica parado depois (hora de bater). Fraqueza: Mega Man. Prêmio: **coração maior** (p_max 16 → 24; beaten bit 5).
- Letra Z em cima da pilha de 3 blocos (área 18, x 688).
- `arena_area()` substitui a condição longa do checkpoint da arena.

## v0.18 (17/10) — prêmios trocados, menu do START, corações
- **Baú = poder da fase** (sem holograma): Escola Six Seven (aura + carregado), Praia dash, Shopping pulo duplo, Parque pulo na parede,
  Minecraft **pisão** (no ar, baixo + Y: cai reto e faz onda para os dois lados, `p_pnd`, `p_fin` 6, dano 3, alcance 56 de cada lado).
  Bits em `abil` (bit = cur_stage - 2). `chest_grant` + `unlocks_apply` derivam as flags (`aura_unlocked`, `airdash_unlocked`, `djump_unlocked`, `wjump_unlocked`, `pound_unlocked`).
- **Chefe = roupa:** 67 treinador, Bluey pirata, Shin Mega Man, T-Rex Dragon Ball, Skibidi Chapolin (`outfit_unlocked |= 1 << (cur_stage - 1)`).
  O prêmio que cai é o ícone da roupa (paleta OBJ 7 = `award_pal`), pegar transforma na hora. Roupas saem de `beaten` (`unlocks_apply`).
- **Fraquezas (ciclo):** 67 ← Chapolin, Bluey ← treinador, T-Rex ← pirata, Shin ← Dragon Ball, Skibidi ← Mega Man.
- **Corações escondidos** (`hearts`, `hrt_tab`, sprite 89, tile 160): um por fase (Escola área 4, Praia 6, Shopping 10, Parque 14, Minecraft 19 sobre a lava), +2 de vida máxima cada (`hp_full`). O Skibidi não dá mais vida.
- **Código de save com 8 letras:** beaten(6) | abil(5) | letras(6) | corações(5) + conferência de 10 bits. Códigos antigos não valem. Menu do oDantz mostra "CORAÇÕES: n DE 5".
- **Menu do START** (`pause_menu`): painel no BG3 (linhas 6-17) com a fonte `pause_font` carregada no lugar dos tiles do aviso; buffer `pmbuf` copiado no VBlank (`pm_pend`).
  Lista as 6 roupas (??? nas que faltam), CONTINUAR e, em fase já vencida, VOLTAR AO MAPA. A escolhe a roupa (transformação). Desligado no triciclo.
- **Bola de futebol:** uma por fase, só na primeira área (nenhuma em arena).
- **Chapolin:** Y com a marreta na mão = marretada (dano 2); X joga a marreta em arco (`hammer_*`, sprite 90, tile 162, dano 3, quica no inimigo).
  Ela fica no chão e só volta passando por cima (cai na lava ou some da tela: volta sozinha). Sem a marreta: combo normal e sem o giro.
- **Dragon Ball:** ki trocado pelo soco de energia da roupa normal (`fx_src = 0`).
- **Roupa normal:** farmar aura até o máximo dá **resistência** por 10 s (`p_res`, metade do dano, brilho piscando).

## v0.19 (17/10)
- **START na fase abre a tela do oDantz** (a mesma do rosto na escolha de fases, `menu_run(1)` via `stage_menu`): esquerda/direita escolhe a roupa, A veste
  (transformação ao voltar), B/START volta. Fase já vencida: baixo → VOLTAR AO MAPA. `stage_video()` recarrega VRAM/paletas/colunas sem mexer no estado.
  Desligado no triciclo, na sala da Escola e durante a transformação. O painel no BG3 da v0.18 foi tirado.
- **Corações** agora altos (GROUND_Y-156): só com pulo duplo (Escola área 3 x300, Praia 7 x1210, Shopping 11 x900, Parque 14 x700, Minecraft 18 x1500).
- **Minecraft com assets de frente (base reta):** `ref/f6/estruturas_r.jpg` (casa, torre, mina, portal), `props_r.jpg` (caixas, carrinho, fornalha, mesa, lampião),
  `blocos_r.jpg` (blocos). O "bloco" de grama virou pilha de 1 bloco. As folhas antigas com perspectiva ficaram sem uso.
- **Chutes novos** (`ref/lote4/`, `extra_specs` em outfits.py, escala pela pose de guarda da própria folha): Mega Man (mm_chutes), Dragon Ball (db_chutes),
  Chapolin (ch_extra_a: chutes + arremesso da marreta no quadro PHONE, que só a fase 1 usa). Outras folhas recebidas: ch_extra_b/c, db_chutes_b, mm_chutes_b (variações).

## v0.20 (17/10)
- **Roupa normal:** soltar a carga não dispara mais o punho de energia (`fire_charge` sai na roupa 0). Farmar aura só dá a resistência; o brilho só aparece na aura/resistência (`res_glow`).
- Textos: "Novo poder: farmar aura!" (TXT_P67A) e "Aura cheia: toma menos dano" (TXT_P67C).
- **Chapolin:** carregado = giro com a marreta (quadro ANGRYPH = KICK1 antigo da roupa_chapolin); sem a marreta = giro de chute (KICK1 novo). Sem a marreta, o soco usa a pose de mão vazia (quadro PHONE, `ch_empty`).
- **Aranha** (ref/f6/aranha_b.jpg) no lugar da bomba na caverna (área 19): `obj2_6b` / `obj_pal_6b` (`skeleton_and_bomb('aranha')`).

## v0.21 (17/10) — Fase 7: Espaço
- **ROM agora 3 MB (96 bancos, hdr.asm ROMSIZE $0C).** Não passar de 96 bancos (bancos 0x7E/0x7F são a WRAM no LoROM).
- **Espaço** (tools/stage7.py, artes em `ref/f7/`, sufixos `_7`, `_7b`, `_7q`, `_7l`; `cur_stage` 7): área 22 superfície da lua (cúpula, garagem, torre,
  Cozinha Cósmica, antenas), 23 dentro da base (piso de metal, **esteiras** = colisão 17 empurram para a direita, **campos de energia** = colisão 9 queimam como a lava),
  24 arena do Sahur (fundo parado), 25 sala "NÃO ENTRE" (porta em `NAOENTRE_X` 1180 na área 23). Sem baú, sem coração, sem letra.
- Céus com estrelas que repetem um bloco 64x64 (`star_sky`) e faixas de chão com largura múltipla de 8 (senão estoura a VRAM).
- Inimigos: ET verde (32x48, minion) e disco voador (64x64). `obj2_7` / `obj_pal_7`.
- **Sala secreta:** porta-retrato da família com o oValtz riscado (`photo32`, no lugar do baú em `obj2_7l`); `photo_update` mostra 3 avisos. Dá para olhar de novo.
- **Sahur, 2 barras (HP_SAHUR 30 cada, `boss7_update`):** barra 1 no Bombardiro Crocodilo, quadros **128x64** (`et_7a`, DMA em duas metades com `et_half`,
  8 sprites S_SHIP, `draw_croc`): cruza no alto soltando bombas (`pr` tipo 2, explodem no chão, tile T2_BALL do `obj2_7q`), rasante na altura do Dante, depois voa baixo (hora de bater).
  Barra 2: o avião cai (ES_RAGE), troca para `et_7b` + paleta `s7_pal_b` (`etpal_src`), Sahur a pé com o taco (tacada, pulo com onda, corrida). `s7_air` diz a fase.
- **Bug do compilador/ponteiros:** `s_et == (u8 *)&et_7a` compara só os 16 bits baixos; seções que começam em $8000 de bancos diferentes ficam iguais. Usar flags.
- **Final:** cai o macarrão (`award_lamen`), "Meu macarrããão!!", "Recuperou o macarrão!", `beaten` bit 2 e os **créditos** (`credits_run`, fundo `pic_cofre` = cofre "Macarrão do Terráqueo")
  com o glitch "S O C O R R O" (mosaico 0x2106) no meio e "FIM?" no fim.
- Escolha de fases: Espaço abre depois dos 5 chefes (`beaten & 0x3B`).

## Músicas (pedido 17/10, 21h42)
- Usuário mandou referências: `music/ref/trilha_minecraft.mp3`, `trilha_praia.mp3`, `trilha_parque.mp3`, `katana_zero.mp3`.
  Pedido: trilhas por fase inspiradas em Katana Zero misturadas com essas referências.
- Cidade continua a mesma (título, menus, escolha de fases, fase 1). Chefe: inspirado no Katana, mais sombrio e tenso.

## v0.22 (17/10) — trilhas + ajustes
- Aranha do Minecraft com metade do tamanho; Skibidi Gigante 30% maior (96x96, 3 partes de DMA, sprites S_SHIP).
- `music/tracks.py` gera `res/escola|praia|parque|shopping|minecraft|espaco|chefe.it` (biblioteca de instrumentos + compositor;
  intro, groove, tema 8 compassos, groove, final, volta com B). `python3 music/tracks.py [nome]`. Prévias em `music/previa/`
  (gravadas no emulador). Cada módulo ~21-25 KB no soundbank; eco sempre `edl 3` (memória de áudio é curta: não aumentar).
  Escola Am 124 synthwave; Praia Em 118 bossa/steel; Parque Gm 128 tambores/metais; Shopping 108 vaporwave; Minecraft F 96 piano;
  Espaço Bm 100 sino/baixo pulsando; Chefe Cm frígio 140 trap + 808.
- Soundbank agora tem 4 bancos (SOUNDBANK__0..3, todos com spcSetBank). `music_play(mod)` troca o módulo (recarrega os 16 efeitos,
  respeita `cfg_mus`); `stage_init` escolhe `MOD_CHEFE` em área de arena ou checkpoint 2, senão `stage_mod()`; fase 1 troca para o chefe
  quando o disco chega (PH_BOSSIN). Voltar à escolha de fases toca a cidade.

## v0.22.1 (17/10)
- ETs do Espaço: `_frames(..., green=False)` (a regra que apagava verde vivo comia o rosto deles e o ET do disco).
- Disco voador do Espaço (inimigo grande, cur_stage 7) voa atrás do Dante: paira acima da cabeça e dá rasante a cada ~4 s (`e_y` agora muda).
- Foto: "Um porta-retrato da família..." / "Esse é o meu pai..." / "Por que ele tem um X no rosto?" (aviso cabe ~148 px de texto).
- ATENÇÃO: mudar textos muda `msg_w` em gen.h; o make não recompila main.c sozinho -> `touch src/main.c`.
- Trilha do Espaço aprovada. Usuário pediu Parque, Praia e Minecraft convertendo as referências dele para estilo SNES (ver origem das músicas).

## v0.22.2 (17/10)
- Menu do oDantz: START também confirma (antes START fechava sem vestir/sem voltar, por isso "não ia"). No mapa, A/START escolhe a roupa
  com que as fases começam (`sel_outfit`; escolher dentro da fase também atualiza). Fase 1 sempre começa com a normal.
- Praia, Parque e Minecraft refeitas mais perto das referências dele (andamento, tom, harmonia e instrumentos; melodias próprias):
  Praia Em 86 bossa com chocalho; Parque Bb 80 orquestra (metais, tímpanos, sem bateria); Minecraft F 86 piano calmo com Bbm, sem bateria.
  Conversão nota por nota das referências só se forem dele (perguntado ao usuário; músicas de jogo/filme não).

## v0.22.3 (17/10)
- Usuário confirmou: as referências de Praia, Parque e Minecraft são músicas DELE. Agora são convertidas nota por nota:
  `music/transc/run.py`/`run2.py` (basic-pitch ONNX; run2 transcreve só a parte harmônica, limiares menores) -> `transc/*.pkl`/`.mid`;
  `transc/conv.py` (grade de semicolcheias pelas batidas, bateria por bandas de frequência, acordes por croma);
  `transc/build.py [nome]` monta res/<nome>.it: todas as notas divididas entre os canais livres (a mais aguda = melodia), baixo separado.
  Praia 172 com bateria detectada; Minecraft sem bateria (melodia é grave, sobe 1 oitava); Parque 40 compassos, metais, sem bateria
  (a detecção inventava tímpanos). Atenção: `tracks.py` também gera praia/parque/minecraft — rodar `transc/build.py` depois dele.

## Pedidos 18/10 (08h38) — NÃO mexer no jogo até chegarem os assets
- Sahur: dobrar a vida das 2 barras (HP_SAHUR 30 -> 60 cada).
- Teto com problema no Shopping e em outras fases (arrumar depois).
- Créditos com todos os itens: mensagem do oValtz sequestrado (arte já existe: ref/lote2/org/valtz_sequestrado.jpg), abre a fase final.
- Final padrão (sem os itens), depois dos créditos: Dante chega em casa (fachada à noite), entra, a mãe está lá.
  Dante: "Voltei, mamãe!" / "Ué, cadê o papai?" / Mãe: "Achei que ele estava com você!". Volta para a escolha de fases
  com uma SILHUETA no lugar do rosto do oDantz.
- Corrigir o pote de macarrão da cena 1 e do fim do jogo (arte nova). Texto dos créditos: "oDantz recuperou seu macarrão!" (no lugar de "O macarrão voltou para casa!").
- Fazer a fase final (matrix quebrada) + chefe final + resgate do oValtz.
- Créditos do final real (fundo: ref/lote2/org/final_verdadeiro.jpg, a família jantando), texto do usuário:
  "Esse jogo fiz para meu filho se divertir e acabei me divertindo construindo ele. Fiz com muito carinho e espero que você
  tenha curtido enquanto jogava ele. Agradeço a você ter chego até aqui! E quem sabe até um futuro jogo, nos vemos por aí!"
- Arte já existente: final_verdadeiro (jantar), valtz_sequestrado, final_normal_a/b (barraca de lámen, sem uso), retratos.jpg (mãe ao telefone).

## Pedidos 18/10 (09h09)
- Trilha dos créditos: `music/ref/trilha_creditos.mp3` (do usuário, "trilha_batidao"; converter nota por nota como as outras).
- Final verdadeiro vem DEPOIS dos créditos: aparece a cena (jantar) com uma música tranquila.
- Código de save em números (hoje 8 letras de 16 símbolos = 32 bits -> 10 dígitos).
- História nova do final: depois do Sahur cair, cena: oValtz chega, vê o Sahur caído, a sombra pega o oValtz (é o sequestro).
  Fase final: no fim de cada tela, um chefe já vencido possuído pela sombra (67, Bluey, Shin, T-Rex, Skibidi).
  Penúltimo: Tung Tung Sahur possuído, com o oValtz sequestrado de fundo. Vencido, a sombra sai dele e pula no oValtz.
  Chefe final: oValtz possuído pela sombra; derrotado, a sombra desaparece -> resgate -> créditos -> final verdadeiro.
  (Substitui a ideia do "Vírus" como chefe final.)

## Pedidos 18/10 (10h08) — arte em ref/f8 (lotes "personagens possuidos" e "possuidos 2")
- Cena da cozinha (final padrão) no estilo da abertura: quadro com a imagem + caixa de diálogo. Imagens: ref/f8/casa_fora, final_padrao_cozinha (mãe e Dante), cozinha_vazia.
- Ordem do fim: Sahur possuído -> oValtz possuído -> **Vírus** (ref/f8/virus_a, virus_b = forma vermelha, só chefe).
  O Vírus solta itens de vida e energia a cada derrota (barra). No último golpe do Dante, quem chega e derrota o Vírus de fato é a **mãe**.
  oValtz caído no cenário (ref/f8/valtz_caido, também tem poses de apanhar/cair). Depois: abraço (resgate.jpg, abraco_familia.jpg) -> créditos -> jantar.
- Pós-jogo: fases liberadas; pode jogar tudo de novo com a MÃE ou com o oVALTZ; os chefes voltam no fim de cada fase; esses personagens não ganham roupas.
  Mãe: ref/f8/mae_poses (parada, fala, surpresa, preocupada, ombros) e mae_luta_a/b (guarda, corre, pulo com golpe, agachada, carrega, joga o chinelo, chinelo por cima, parada com chinelo).
- Possuídos: todos os chefes (67 em pos_67 + pos_67_extra, Bluey a/b, Shin, T-Rex a/b, Skibidi, Sahur a pé, oValtz) e quase todos os inimigos (inclusive pos_minion).
- Também: dante_pote (anda com o pote x2, levanta, confuso, triste), retratos_final, sombra, arena_sequestro (sem chão), matrix_chao.

## Pedidos 18/10 (10h24)
- Lote "possuidos 3" em ref/f8: arena_vazia (cadeira vazia), matrix_props, matrix_fundo, valtz_sequestro_a/b, pote_macarrao, mae_luta_c/d (anda, pula, cai, apanha, caída), intro_casa.
- Abertura nova, DENTRO da fase 1 (no lugar das fotos com zoom): oDantz sentado na frente de casa comendo; chega o disco, o ET pula,
  dá uma porrada no Dante, pega o macarrão e sai correndo; o Dante levanta e o jogador assume.

- Escolha de fases: X vermelho em cima de cada fase já vencida (bits de `beaten`). Fazer antes do final.
- Lote "possuidos 4" em ref/f8: et_abertura, dante_comendo, casa_dante. Combos: ref/f8/valtz_combo e mae_combo (soco, soco, chute alto, rasteira x2, voadora, dash, pisão). Arte dos jogáveis completa.

## v0.23 (18/10) — correções antes do final
- Escolha de fases: X vermelho (sprite 32x32 no tile 8 de `sel_obj`, cores 14-15 da paleta 7; o ícone do Dante usa só as 13 primeiras) em cada fase vencida.
- Sahur: HP_SAHUR 60 por barra. Créditos: "ODANTZ RECUPEROU SEU MACARRÃO!".
- Código de save em 10 números ("1234 5678 90"): os mesmos 32 bits, divisão/multiplicação por 10 byte a byte (`pw_words`, `pw_make`, `pw_apply`, `pw_screen`).
- Pote de macarrão novo (`pote32` em build_snes.py, ref/f8/pote_macarrao, o fechado) no lugar do lámen: cena 1 (disco/ET) e prêmio do fim.
- **Abertura dentro da fase 1** (no lugar das fotos com zoom; `intro_run` não é mais chamado): casa do Dante no início da fase (prop 'casa' em stage1.py,
  ref/f8/casa_dante, 96 px; para caber na VRAM saíram o sobrado, o muro e o carrinho da fase 1). `intro_update` (PH_START com `intro_on`):
  Dante sentado comendo (SIT0/SIT1) → disco desce, olha (SITUP) → ET pula (ET_JUMP), aterrissa, corre até ele → porrada (ET_PUNCH), Dante voa (KNOCK/KO),
  o pote cai → ET pega (ET_GRAB) e foge correndo com o pote em cima da cabeça (ET_RUN0/1 + sprite do pote) → Dante tonto (DIZZY) e levanta. START pula.
  Só na primeira vez (`intro_seen`, zerado ao escolher Começar). Quadros: SIT* no bloco dante_x (outras roupas usam IDLE0); ET_INTRO depois dos 6 do `et` da fase 1.
- Corrigido: `p_pnd` (pisão) não era zerado no começo da fase (lixo da RAM fazia um pisão sozinho).
- Mega Man: os socos do combo (1º e 2º) disparam o tiro do canhão de graça (`fire_shot(1)`), o 3º continua chute.
- Pendente: teto do Shopping e de outras fases.

## v0.24 (18/10)
- Pote 16x16 (`pote32(0, 16)`, tile T_LAMEN, sprite pequeno) na abertura e embaixo do disco; prêmio do fim = pote dourado 32x32 (`award_lamen`).
- Vida extra (item CUP) = rosto do Dante 16x16 desenhado à mão (`FACE_ART`/`face1up`).
- Baú novo (ref/f8/itens_bau.jpg, fechado e aberto na mesma escala, sem o brilho/holograma) em `chest_and_holo`.
- Porta-retrato da sala NÃO ENTRE = ref/f8/porta_retrato.jpg em 32x32 (`photo32` usa `art_item`). `art_item` (build_snes.py) recorta objeto de folha magenta/verde para a paleta.
- Roupa normal: soltar a carga volta a disparar o soco de energia. Troca de roupa (L/R) também no ar (cai parado durante a transformação).
- **Dragon Ball loiro:** carregado (meio segundo, 3 de energia) → `ssj_t` = 300 (10 s): quadros `dante_ssj`/`dante_ssj_x` + paleta `ssj_pal`
  (arte do usuário em ref/f9: ssj_base, ssj_chutes, ssj_transforma, ssj_soco; `OF.build_ssj`, ícone `ssj_icon`), energia dourada (`gold_epal` na paleta 6,
  `pal_pend` bit 4), barra vermelha esvaziando na coluna da energia,
  não toma dano (`player_hurt` sai), golpes mais fortes (`melee_dmg`). X continua o ki.
- **Pulo na cabeça** (baú do Parque, mesma flag `wjump_unlocked`): `stomp_hits` — caindo em cima do inimigo/chefe dá 2 e quica (repõe pulo duplo e dash no ar).
  Pulo na parede desligado. Textos: "Novo poder: pulo na cabeça!" / "Caia em cima dos inimigos".

## Anotado 18/10 11h27 (feito na v0.24, exceto pais jogáveis)
- Baú: arte nova em ref/f8/itens_bau.jpg (fechado e aberto, mesmo tamanho). O aberto hoje é bem menor que o fechado; tirar o holograma saindo dele.
  A folha também tem tigela de lámen, chocolate, milk shake, coração com moldura dourada, holograma e brilho.
- Roupa base: volta o soco de energia ao soltar a carga.
- Dragon Ball carregado: fica loiro (paleta) + barra que esvazia rápido; enquanto durar, socos mais fortes e NÃO toma dano (18/10 11h35).
- Pulo na parede: RETIRAR por enquanto (decisão 18/10 11h35: nenhuma fase tem parede para usar). Baú do Parque passa a dar **pulo na cabeça** (pisar nos inimigos), decidido 18/10 11h37.
- Trocar de roupa no ar (L/R durante o pulo).
- Mãe e oValtz jogáveis já vêm com todas as melhorias (dash, pulo duplo, pisão, aura).
- Porta-retrato novo: ref/f8/porta_retrato.jpg (moldura de madeira, mãe, Dante e o pai com X vermelho). Mantém o tamanho do atual (32x32) na sala NÃO ENTRE.

## Decisões 18/10 12h47
- Sahur possuído começa no AVIÃO (2 barras como a luta normal) -> falta arte: Bombardiro possuído (prompt passado; anexar ref/f1/croc_b.jpg).
- Música calma do jantar (final verdadeiro): o Claude compõe (piano calmo).

## v0.25 (18/10) — fase final, finais e pós-jogo
- **ROM agora 3,5 MB (112 bancos, hdr.asm).** Não passar de ~124 (bancos $7E/$7F são WRAM).
- Tetos: Shopping/Caverna/Base repetem as linhas de cima da arte (sem tiles novos).
- **Final padrão** (Sahur vencido sem todos os itens): créditos com SOCORRO → casa (pic_casa) → cozinha (3 falas) → escolha de fases com a SILHUETA no rosto do oDantz (`dad_gone`, tile 12 do sel_obj).
- **Sequestro** depois do Sahur (`kidnap_update`): o pai chega, a sombra sai do Sahur e o leva (sombra 64x64 no lugar dos socos de energia, paleta 1 cores 1-7).
- **Com todos os itens**: créditos → mensagem do pai (`dad_message`) → "FASE FINAL LIBERADA". Na escolha de fases, A no rosto (silhueta) = fase final (`fin_open`); START no rosto = menu.
- **Fase final** (tools/stage8.py, arte ref/f8; áreas 26-33, `fin_on`, `fin_stage[]`):
  26-30 caminhadas na matrix (chão e prédio de cada fase rachados, céu = colagem matrix_fundo + chuva de código) com inimigos e chefe POSSUÍDOS
  da fase (cur_stage = fase original, IA original; sprites `et_Np`/`obj2_Np`/`obj_pal_Np`). 31 sala do sequestro (Sahur possuído no avião e a pé, pai amarrado no fundo),
  32 sala vazia (oValtz possuído, `boss8_update`, 2 barras de HP_VP: corrida, punho verde `pr_k` 3, pulo com soco, soco no chão), 33 sala com o pai caído no cenário
  (Vírus 96x96 `et_8xa`/`et_8xb`, `b96`: voa, bote com tentáculos, chuva de blocos `pr_k` 4; na troca de barra fica vermelho e solta milk shake + guaraná).
  Golpe final: o Vírus ri, a MÃE chega (64x64 nos socos de energia, `mae_pal` paleta 1) e joga o chinelo de energia (`fin_win`).
  Vencido cada possuído: a sombra sai dele (`fin_win`), no Sahur ela pula no pai.
- **Final verdadeiro** (`ending_run`): resgate (3 falas) → créditos com o texto do papai (trilha `res/creditos.it`, convertida de music/ref/trilha_creditos.mp3, 32 compassos, `transc/build.py creditos`)
  → jantar (`res/jantar.it`, piano calmo composto em tracks.py) → FIM. `fin_done` = 1 (vai no código de save).
- **Pós-jogo** (`chr`: 0 oDantz, 1 mãe, 2 pai): com `fin_done`, A no rosto abre "QUEM VAI JOGAR?". Pais: todos os poderes, sem roupas (L/R e menu não trocam),
  chefes voltam (`boss_done_next`), 1-up com o rosto de quem joga (`face_fix`), ícone do HUD próprio. Quadros: `F8.build_parent` (mae_luta_a/c/d, mae_combo, mae_poses; valtz, valtz_corre_b, valtz_combo, valtz_caido).
- Fonte: vírgula, Í (`#`) e Á (`$`), Â (`&`).
- Avisos: 3 blocos (`msg_tiles`, `msg_tiles2`, `msg_tiles3`, 48 cada).

## v0.25.1 (18/10)
- Baú da Escola: o 3º aviso agora é "Soco carregado mais forte!" (antes "Aura cheia: toma menos dano"). A resistência da aura FICA (decisão 18/10 15h16).
- Morrer na 2ª barra do Sahur travava (voltava sem chefe: `s7_air`/`s_et` ficavam da forma a pé). `play_stage` chama `stage_select_data(cur_area)` ao morrer (vale também p/ Bluey e Vírus).
- **Pulo na cabeça não dá mais dano** (decisão 18/10 14h46: deixava tudo fácil): só quica e protege (`st_safe` 12 quadros, `player_hurt` sai). Texto: "Pise neles sem tomar dano".
- Pendente: ssj_transforma/ssj_soco sem uso; barras roxas no fundo do cofre nos créditos; testar o Sahur com a vida dobrada.

## v0.25.2 (18/10)
- Morreu (com vida ou CONTINUAR do game over): volta no último chão firme por onde passou (`safe_x`, guardado no PH_PLAY a cada 8 quadros
  quando está no chão comum, colisão 1), não no começo da área. Arena continua no checkpoint do chefe; triciclo e salas secretas como antes.

## v0.26 (18/10) — pedidos da tarde (15h24 a 16h33)
- **Inimigos:** tartaruga vê o oDantz → esconde na mochila e desliza até ele (`E_SLIDE`); raptor dá um bote (E_SLIDE, 4 px); esqueleto atira flecha
  (`ar_*`, sprites 111-112, tile 356 `T_ARROW` no obj2_6/6b/6p, paleta 3, dano 2); bombinha: pular na cabeça arma (`st_hit` do `stomp_hits` → `E_ARM`), treme
  e explode (`bomb_explode`: dano 4 no Dante e mata inimigos por perto). Cooldown dos ataques = `e_timer` andando. Aranha: arte conferida, bug visual não achado (pedir print).
- **Game over → CONTINUAR:** volta no começo da área (`checkpoint = 0`), não no chefe. Morte com vida sobrando: como antes (checkpoint). O `safe_x` da v0.25.2 saiu.
- **Salas secretas:** sai andando pelas laterais (`pad` esquerda/direita na borda) além da seta para cima; sala da Escola também.
- **Fim do Sahur (ordem nova):** macarrão (sem o pai) → créditos (sem SOCORRO, sem glitch, sem mensagem: confirmado 18/10 17h45) → casa + cozinha → `kidnap_scene()`: arena 24 em modo `kid_mode`
  (PH_WIN direto no sequestro, Sahur caído, sem o Dante): o pai chega, "Pelo visto cheguei tarde demais...", "O que é isso?!", a sombra ataca com a tela piscando (0x2100) e o leva.
- **Porta-retrato** (área 25): só aparece com todos os itens (`chest_here`). Antes do Sahur: só as dicas. Depois do Sahur: dicas + `dad_message`
  ("Nem adianta tentar me forçar... Não vou gravar um vídeo pedindo socorro!" + chiado) e liga `fin_unl` (fase final liberada; vai no código de save, bit 7 de w1, conferência agora 8 bits).
- **Mapa:** meio vazio; com `fin_unl` aparece o quadro da matrix rachada (tile 0 do `sel_obj`, paleta 7 refeita: 6 cores fixas + 7 da matrix) = entrada da fase final
  ("FASE FINAL: A MATRIX / O PAI ESTÁ LÁ DENTRO..."). START no mapa abre o menu do oDantz; nele, com `fin_done`, linha "QUEM JOGA: ODANTZ / A MÃE / O PAI" (esquerda/direita).
- Ícones da mãe e do pai: arte do usuário `ref/f8/icones_pais.jpg` (quadradinho com moldura).
- **Fase final:** depois que a sombra sai do chefe o oDantz corre sozinho até a direita e só então troca de área (`fin_win`, `pad = KEY_RIGHT`).
  oValtz e Vírus na MESMA sala (área 32; a 33 saiu): vencido o pai, ele fica caído (sprite 64x32 `T8_DAD` paleta 1, `dad_draw`) e a sombra sai dele e vira o Vírus ali mesmo
  (`b96` liga em `fin_win`, `vx_pal_a`). `obj2_8`/`obj_pal_8` únicos (punho 268, bloco 332, chinelo 396, pai 448); paleta 1 = sombra+pai (1-7) e mãe (8-15).
  Último golpe no Vírus: a vida dele ENCHE de novo (ES_DANCE) e aí a mãe chega com a chinelada.
- Abraço: os três (`pic_abraco` = abraco_familia sobre a arena_vazia).

## v0.27 (18/10, pedidos 19h00-19h15)
- **Falas com retrato em todo lugar** (pedido: "sempre onde tiver fala de personagem fazer daquele jeito", igual ao fim da fase 1).
  Roteiro em `tools/dialog.py` (`SAY`): 'g' = dentro da fase (`say(SAY_x, n)`: congela o jogo, caixa no topo no BG3, retrato nos sprites do ET;
  ao fechar devolve as linhas 0-5 e 8-11 da 2a tabela, a paleta 2, `et_cur` e o HUD); 'p' = em cima de imagem (`pic_say`: Mode 3, caixa embaixo
  no BG2 4bpp, retrato na paleta 1 = cores 16-31, que as imagens `DLG_PICS` deixam livres). Narração continua no aviso/legenda.
  Viraram caixa: "Meu macarrããão!!" (abertura e fim do Sahur), "Sai daqui, Sahur!", porta-retrato (Dante), sequestro (pai), fase final
  ("Pai?! Sou eu, o Dante!", "Não consigo...", "Sai do meu filho!"), cozinha, mensagem do pai e o abraço.
- Retratos novos: `ref/f8/retratos_final.jpg` (D_YAY, D_CONF, D_SAD, V_SAD, V_CRY, M_SHOCK, M_WORRY, M_WORRY2, V_CRY2).
- Créditos do Sahur: sem o "FIM?", texto mais rápido, linhas com espaço entre elas, 2,5 s no fim. Créditos finais também mais rápidos.
- Mapa: só o nome da fase (sem "CHEFE: ...").
- Fase final: tartaruga possuída não flutua mais (área da Escola sem `BIG1`); Parque possuído só com raptor (o "bicho" estranho era o minion sem arte).
- **oValtz possuído:** uma barra só (HP_VP 56, fica mais rápido na metade). A cada 7 acertos some e ataca com **tentáculos** (`ES_TENT`):
  2 rodadas, cada uma sorteia de cima ou do chão, 2 tentáculos (um em cima do Dante), pontinha piscando de aviso, depois volta do lado contrário
  (hora de bater). Arte do tentáculo desenhada por código (`tentacle_art`, tiles 392/456 do obj2_8, sprites S_SHIP).

## v0.28 (18/10, pedidos 19h28-19h43)
- **Pais maiores:** quadro 48x64 (mãe 56 px, pai 60 px de altura; o Dante tem ~44). Os 48x48 de baixo usam o caminho normal;
  a cabeça (32x16, `mae_head`/`pai_head`) vai nos tiles 98-101/114-117 e em 2 sprites a mais (`S_HEAD` 116-119, `head_src`).
- **Mãe:** carregado/soco de energia = chinelo de energia (`mae_chin` no lugar dos socos). Corrida nova (`ref/f8/mae_corre.jpg`, 4 quadros +
  chinelo levantado = BIG). Retrato sorrindo sem telefone (`ref/f8/mae_retratos2.jpg`, M_JOY) no abraço.
- **Menu do START com as 3 fotos** (depois de zerar): oDantz, mãe e pai em cima (BG1 8bpp, `chr_icons8`, cores 32-79, mapa em 0x5800),
  esquerda/direita troca quem joga, também DENTRO da fase (o `stage_video` aplica). Com os pais: "OS PAIS NÃO USAM ROUPAS". Letras e corações somem do menu depois de zerar.
- **Fase final com uma trilha só:** `res/matrix.it` (ré menor frígio, 84 BPM, sino e lead sujo; `tracks.py matrix`), troca para a do chefe só nas lutas.
- Pterodátilo da matrix do Parque aparece mais cedo (`pt_spawn` 60).
- Prompts passados ao usuário: corrida da mãe com a outra perna (o gerador erra; pode ficar como está) e tentáculos da sombra (arte para trocar a desenhada por código).

## v0.29 (18/10, 20h)
- Mãe: corrida com a passada de joelho alto (`ref/f8/mae_corre2.jpg`), pulo (JUMP), pulo duplo (FLIP) e jogada para trás (KNOCK) de `ref/f8/mae_pulo.jpg`.
  A corrida com a outra perna na frente o gerador não conseguiu: fica como está.
- Tentáculos com a arte do usuário (`ref/f8/tentaculos.jpg`, o 3º): ponta 392, meio 456, base 460 no obj2_8.
- Corrigido: na sala final o totem do checkpoint era copiado por cima dos tiles do tentáculo (e de parte do chinelo). `totem_pend` = 0 com `cur_stage` 8.

## v0.29.1 (18/10, 20h40)
- Mãe/pai "meio transparentes" no pulo: o rastro translúcido do pulo duplo/dash (fantasma, sprites 13-18) tinha prioridade maior que a cabeça (116-117).
  Agora com os pais: cabeça nos sprites 13-14 (logo depois do corpo) e o fantasma vai para o fim da tabela (cabeça 116-117, corpo 118-123).

## v0.30 (19/10, pedidos 08h25)
- **Chefes: 3 golpes = ataque especial invulnerável** (`et_hc` conta os golpes que entram, `boss_special_check()` antes do `bossN_update`;
  `et_spc` = estado do especial, enquanto durar o dano é zerado). Dispara logo depois do 3º golpe (no fim do recuo) ou ao andar/rir.
  Especiais: ET pula por cima do Dante, 67 corre quicando a bola, Bluey bote (raiva: cava), Shin bola giratória, T-Rex investida,
  Skibidi tampa e escorrega, Sahur rasante (avião) / pulo com onda (a pé), pai alterna tentáculos e corrida (`tn_alt`), Vírus voa de um lado ao outro.
  Motivo: dava para prender o chefe na parede e bater até o fim.
- Sem os avisos "ficou bravo" (67, Bluey, Shin, T-Rex, Skibidi, Vírus, pai). Na metade da vida a escolha do ataque fica sorteada (`rnd()`), além de mais rápida.
  "O Bombardiro caiu!" do Sahur continua (é a história).
- **Carrinho de compras** (Shopping e matrix do Shopping) joga caixas de cereal em arco perto do Dante (`ar_g`, `ar_vy`; tile 356 do obj2_4/4p = `product16`).
- **Aranha** (caverna, área 19) pula em cima do Dante quando vê (`E_HOP`, `e_vy`); acertada no ar, cai no chão.

## v0.30.1 (22/10)
- Troca de roupa mais rápida (reclamação de quem jogou): a transformação passou de 50 quadros (1,7 s) para 15 (0,5 s); cada uma das 5 poses fica 3 quadros (`tf_t`, `N_TF * 3`).

## v0.30.2 (22/10)
- Game over → CONTINUAR volta ao início da fase (primeira área, `stage_select_data(n)`), com todos os inimigos. Antes voltava no começo da arena do chefe, vazia.

## v0.31 (22/10)
- Baú: o poder novo aparece numa caixa só (retrato do Dante, título + explicação; `SAY_BAU2`..`BAU6` em dialog.py), que fecha ao apertar A/B/Y/START. Antes eram 2-3 avisos em sequência (~15 s).

## v0.32 (22/10)
- **Tudo no mesmo estilo de caixa:** os avisos de história viraram a caixa de fala com retrato (`say`): chegada dos chefes, Sahur ("Tung tung tung Sahur!", retrato novo SAHUR do ref/f1/sahur.jpg), vitórias, roupa nova (uma caixa com "L e R trocam a roupa"), macarrão, Vírus, sombra, mãe, triciclo, porta-retrato (3 páginas seguidas) e o "Meu macarrããão!" do começo das fases (`say_req`: pedido antes da tela acender). Ficam no aviso pequeno só os itens pegos (letra, coração, vida extra). Páginas em `say_pages`, `say_pages2`, `say_pages3` (`say_src`).
- Menu do START: corações como as letras (5 ícones, achados coloridos, faltando apagados; tile 102 da tabela do menu).
- Áudio: no emulador do PC não há estalo nem chiado (agudos acima de 8 kHz ~0%). O chiado relatado é do emulador do celular.

## v0.32.1 (22/10)
- Caixa de fala cortada em cima (ex.: "Passinho da vitória!" depois do ET): o HUD (`bar_pending`) era redesenhado por cima das linhas da caixa no BG3. Agora espera a caixa fechar (`!say_on`).

## v0.32.2 (24/10)
- Caixa de fala dentro da fase: o retrato agora usa os sprites 0-5 (1a tabela, cols 6-11) e a paleta OBJ 3 (as 4-7 são translúcidas), então o chefe/ET continua na tela.
  O avião/croc do Sahur fica escondido enquanto a caixa está aberta (o texto da caixa usa as linhas 8-11 da 2a tabela, onde ficam os tiles dele). Ao fechar: paleta 3 restaurada e as cols 6-11 da 1a tabela voltam do que estava lá (`port_vsave` lê a VRAM antes de abrir a caixa, `port_save`).
  v0.32.3: antes o `fx_pend` devolvia os socos padrão por cima do que a fase 1 tinha ali (soco do ET, punho do oValtz, nave-mãe) e virava quadrado de glitch.

## Pendentes
- **Depois de finalizar (18/10 17h53):** portar para o celular, só para o filho jogar (não publicar em loja: personagens de marcas e licença do emulador).
  Caminho sugerido: página com emulador embutido (EmulatorJS) + "Adicionar à tela inicial", ou APK Android com a ROM + emulador.
- Aranha do Minecraft: bug visual (pedir print).  Barras roxas no fundo dos créditos do Sahur. ssj_transforma/ssj_soco sem uso.
- Morrer durante o Vírus recomeça na luta do pai (a sala é a mesma).

## Próximos passos
0. Teto do Shopping e de outras fases.
0b. Loiro: ainda sem uso ssj_transforma (transformação/Kamehameha) e ssj_soco (punho dourado em quadros).
1. Cards dos chefes na escolha de fases. Arte de verdade do porta-retrato (hoje desenhado por código).
2. (Feito na v0.8) Fase 2 (Escola).
3. (Feito na v0.6) **Ideia anotada para o final da fase 1:** depois do soco do oValtz, uma nave-mãe gigante desce do céu (só a parte de baixo aparece, cortada no topo da tela), solta um raio trator e abduz o Sahur no Bombardiro e o ET, resgatando os vilões. Precisa de arte: barriga da nave-mãe vista de baixo/lado (larga, sai da tela) e o feixe de luz. Técnica provável: nave como camada de fundo (BG) descendo + feixe translúcido; os vilões sobem girando dentro do feixe.

## Estrutura do jogo (proposta em discussão, 15/10)
- Depois da fase 1 (introdução), tela de escolha de fases estilo Mega Man: 5 chefes (Escola/67, Praia/Bluey Exe, Parque/Dinossauros, Shopping/Shin, Minecraft/Skibidi Gigante). Espaço (Sahur) só abre depois dos 5.
- Ordem livre e sem rede de segurança (decisão do usuário): o jogador descobre a melhor ordem; a aura continua sendo prêmio do 67, sem liberar antes.
- Itens escondidos (baús do Minecraft com holograma do oValtz) só alcançáveis com habilidades/roupas de outras fases, para valer voltar. Prêmios dos baús = melhorias das roupas (a definir).
- Chefe final novo (a definir pelo usuário) numa fase "matrix quebrada": cenário misturado das fases (chão de rua, fundo de Minecraft, céu do Espaço...), rupturas de realidade, e o cenário muda a cada trecho percorrido, misturando primeiro e segundo plano. Técnica: troca de tiles por trecho escondida por efeito de glitch (mosaico do SNES + HDMA tremendo as linhas + flash de paleta). Confirmado: o Sahur continua chefe do Espaço (abre após os 5 chefes) e parece o chefe final; depois dele vem a fase secreta da matrix quebrada com o chefe final de verdade. Desbloqueio (decidido): depois do Sahur sempre rolam os créditos. Sem todos os baús: os créditos dão glitch e aparece "SOCORRO" no meio, depois seguem normais. Com todos os baús: glitch forte e aparece uma gravação do oValtz preso (voz distorcida + texto dizendo que foi sequestrado e que o Dante precisa libertá-lo), aí abre a fase secreta.
- Cards dos chefes e prévias das fases para a tela de mapas: montar por código a partir das folhas/fundos que o usuário já gerou (não precisa gerar de novo).
- Músicas: o usuário vai pesquisar o estilo.
- Menu no START: continuar, trocar roupa, voltar ao mapa (só em fase já vencida, como no Mega Man X).
- Som: SNESMOD (música em formato tracker .it + efeitos BRR), 64 KB de memória de áudio no total. Ideia: gravar a voz do filho dizendo "MEU MACARRÃO!".

**Bloco STYLE dos prompts:**

> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

## Outras pastas do pacote
- `gameboy/` é o protótipo de Game Boy Color (GBDK-2020), que funciona. Para compilar: `GBDK=... ./build.sh`.
- `roms/` tem as ROMs já compiladas e os GIFs de gameplay.

## Arte recebida (17/10, ainda não usada)
- `ref/lote3/treinador_chutes_a/b.jpg`: chutes do treinador (as 5 poses). A versão b tem a voadora mais clara.
- `ref/lote3/valtz_corre_a/b.jpg`: oValtz parado, correndo (3), acenando correndo, guarda (2), falando/joinha. Usar no fim da fase 1 para ele sair correndo.

## Decisões 17/10 (manhã) — Praia
- Chefe com 2 barras de vida: zerou a primeira, vira a versão com raiva (mais rápida). Vale para o Bluey Exe.
- Treinador: as 3 bolas do carregado soltam 3 gatos diferentes (hoje saem 3 iguais). Fazer no próximo build: carregar 3 blocos de gato na VRAM.
- Praia (padrão adotado, usuário não contestou): inimigos caranguejo + Tralalero Tralala; roupa do baú = pirata do soco que estica
  (X = soco esticado; carregado = rajada); poder do Bluey Exe ainda a decidir. Prompts das artes passados ao usuário.
- Artes da Praia já existem (copiadas do Downloads/oHeroz para `ref/f3/`): fundo_a/b (céu verde para trocar), chao_calcadao_a/b (pedra portuguesa + areia),
  predios_a-d (quiosque, aluga-se prancha = porta da sala secreta, lanchonete, torre de salva-vidas, mureta RIO), props_a-c, silh_a/b (coqueiro, placa, varal, guarda-sol),
  agua_a-d (buraco de água rasa, pode virar perigo), ceu_a/b, nuvens, bluey_normal/bluey_raiva (parado, anda x2, ataque, avanço, derrotado).
  Inimigos: lote2/org/praia_inimigos e praia_caranguejo. Roupa One Piece: lote2/org/roupa_onepiece (faltam rasteira, voadora, chute preparando, rajada, aura).
- `ref/f2/fachadas_a/b.jpg`: fachadas extras da Escola (escola municipal, cantina, quadra), ainda não usadas.

## Decisões 17/10 (06h30)
- Luta do 67 dentro da quadra da escola (tela fechada, entra pela fachada "Quadra de Esportes" no fim da fase). Usuário gerou fundos da quadra
  (prévia em ref/f2/quadra_previa.png); precisa refazer: fundo SEM chão e chão em faixa lateral (ângulo igual ao chão da rua).
- Escola mais variada: usar as fachadas extras (ref/f2/fachadas_a/b).
- Praia: começo no calçadão; arena do chefe na areia. Buraco de água = Dante fica mais devagar (sem dano).
- Bluey Exe: 2 barras (vira raiva); fraqueza = gatos do treinador; prêmio = dash no ar.
- Barra de poder: só recarrega com refrigerante (guaraná). Nada de recarga sozinha. Ataques especiais gastam.
  Roupa base = poder ilimitado (sem segunda barra); a barra de poder só aparece com roupa especial equipada.
- HUD: barras de vida e de poder VERTICAIS (estilo Mega Man X).
- Quadra: `ref/f2/quadra_fundo.jpg` (sem chão, magenta embaixo) e `ref/f2/quadra_chao.jpg` (faixa lateral). Prontos para a arena do 67.
- Energia (confirmado 17/10): roupa normal = tudo ilimitado (inclusive soco grande e farmar aura; aura só carrega o golpe, não enche barra).
  Outras roupas gastam energia: treinador 1 bola = 1, especial (3 bolas) = 3. Energia só volta com a lata de refri (guaraná). Demais itens só enchem vida.
- Recebidos 17/10: ref/f3/bluey_extra_a/b (machucado normal, machucado raiva, transformando 2 quadros; b é mais escuro na raiva), ref/f3/loja_fundo (sala secreta da Praia, sem chão),
  ref/lote3/pirata_extra_a/b (chute preparando, rasteira 2, voadora, rajada, aura). Chão da loja: ref/f3/loja_chao.jpg (deck de madeira com estrutura; magenta embaixo é cortado).
- Recebidos 17/10 (07h): ref/f3/bluey_ataques_a/b (rindo, pulo/bote, cavando, montinho com orelhas, saindo da areia; b é a mais completa;
  a tem também um quadro "jogado para trás" que serve de machucado), ref/f2/boss67_extra_a/b (dança six seven: b tem os 2 quadros de braços abertos,
  correndo quicando bola x2, arremesso com raiva, bola de basquete solta).
- Arte da Escola e da Praia está completa para o plano de chefes (67: tiros + dança + corrida com bola; Bluey: patada, avanço, bote, cavar, raiva).
- Capa/abertura (17/10): arte do usuário `ref/capa.png` (logo oHEROZ, Dante correndo, Skibidis e o ET com o macarrão), recorte 4:3 em `picture_title`, "APERTE START" embaixo.

## v0.33 (29-30/10/2026): polimento com o Claude Code no Windows
O estado atual do jogo está no `PROJETO.md` (vale mais que este arquivo). Relatórios da revisão em `../revisao/` (01 a 13).
- **Build no Windows:** `C:\msys64\usr\bin\bash.exe -lc "bash /c/dev/oheroz/build.sh assets"`. PVSnesLib 4.4.0 em `C:\dev\pvsneslib`; `C:\dev\oheroz` é junção para esta pasta (o 816-tcc quebra com espaço no caminho).
- **Testes:** `../revisao/teste/` (harness libretro do snes9x em Python, bots e roteiros). Save states só valem para a ROM em que foram gravados.
- **Arte nova:** `ref/lote5/`. Geradores novos: `tools/menu_assets.py` (menu de pausa) e `tools/fx_assets.py` (faísca, fraqueza, tink, brilho da porta, bloco rachado).
- **Recorte:** `sheets.cut_clip(..., own=True)` separa poses grudadas; `sheets.despill()` tira a franja do fundo antes da paleta; `stage1.sprite_set(..., fit=True)` encolhe só o quadro que não cabe; `stage1.wrap_sky` mistura a emenda do BG2.
- **Paleta do Dante normal é travada** (`reduce_palette(..., extra=)`): mudar recortes dele não pode mexer nas cores dos outros quadros.
- **Paletas de BG da fase são 1-3** (não 1-2). **Paleta OBJ 4** agora é a aura (sprites 91-102).
- Limite de VRAM por área: BG1 + BG2 ≤ 1248 tiles (assert em `build_stage_bg`). O Shopping e a Escola estão perto.
