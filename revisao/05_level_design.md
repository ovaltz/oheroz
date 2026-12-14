# oHeroz: revisão de level design (05)

Revisão feita só lendo os arquivos. Nenhum arquivo do jogo foi editado e o `tools/build_snes.py` não foi rodado.

**Mapas gerados** em `revisao/level/`, um PNG por área (`area_01_cidade_.png` … `area_32_matrix_sala.png`, mais `area_02s_escola_sala_secreta.png`):
- O mapa é desenhado a partir dos arquivos que o jogo usa de verdade: `gfx/bg1*.bin`, `lvl_map*.bin`, `bg_pal*.bin`, `coll*.bin` e `enemies*.bin`.
- Cada área aparece em duas faixas de 896 px.
- Marcadores:
  - inimigos: caixa mais a linha da patrulha;
  - letra, coração, bola, baú e portas;
  - totem e início da arena;
  - plataformas em azul claro;
  - perigos: água em azul, lava ou campo de energia em laranja, esteira em amarelo;
  - arcos do pulo simples (laranja) e do pulo duplo (rosa), a partir do chão.

**Scripts** (refazem tudo em cerca de 10 s):
- `revisao/level/mapas.py` desenha os mapas e simula o pulo com a física copiada de `main.c:1743-1832`: `JUMP_V 124`, `GRAV 6`, corte do pulo, pulo duplo `-109`, teto da tela `py>=0`, plataforma de mão única. Ele grava `alcance.txt`.
- `revisao/level/plats.py` faz uma busca pela área para saber se toda plataforma é alcançável.

### Números de referência (simulação, 1 passo de física por quadro, 30 fps)

| Movimento | Altura (pés) | Quadros no ar | Distância andando |
|---|---|---|---|
| Andar | — | — | 2 px/quadro (60 px/s) |
| Pulo simples | 77 px (pés de 176 até 99) | 41 | 82 px |
| Pulo duplo (2º no topo) | 128 px (pés até 48, travado pelo teto da tela) | 60 | 120 px |
| Pulo do triciclo | 53 px | ~34 | anda com a tela |

- Uma área tem 1792 px: são 30 s só andando, sem lutar.
- A arena tem 256 px (uma tela), é plana e não tem plataformas.

### Como as fases são montadas (resumo)

- **`stageN.py`** monta cada área a partir de três coisas:
  - um chão contínuo (linhas 11-13 sólidas, valor 1);
  - adereços em `LAYOUT`: os que estão em `SOLID_TOP` viram plataforma de mão única (valor 2) no topo deles;
  - os perigos no chão: água = 5, lava ou campo de energia = 9, esteira = 17.

  Não existe parede nem teto em colisão fora das salas secretas. Estalactite, correntes e banners são só desenho.
- **Inimigos:** listas `(x, limite esq, limite dir, tipo)`.
  - Todos nascem no chão (`build_snes.py:1477`), em y = 144, ou 112 se forem grandes (tipo 1 a partir da Praia).
  - Só são processados quando estão entre -96 e +352 px da câmera, com 4 visíveis por vez.
- **Ficam no `main.c`, não no `stageN.py`:**
  - bola, coração e letra: `fb_pos`, `hrt_tab` e `ltr_tab` em `main.c:1139-1153`;
  - portas: `DOOR_X0` (`main.c:3768`) e `door_here()` (`main.c:4409`);
  - baú: `CHEST_X` = `ARENA_X+176` nas salas de uma tela;
  - totem: `CP_MID_X 760`, que só vale com `cur_stage < 3` (`main.c:5717`, `main.c:3755`).
- **Morte:**
  - Com vidas sobrando, a **área atual** recomeça: do início, do totem (só Cidade, Escola e a 1ª área da Matrix) ou da arena (checkpoint 2).
  - Game over volta ao início da fase (`main.c:6252`). Na Matrix isso é o início da maratona, no 67.
- **Triciclo (área 15):**
  - A tela anda 2 px por quadro durante 25,6 s.
  - As pedras só seguram o triciclo, sem dar dano.
  - Raptors vêm por trás, no máximo 2 ao mesmo tempo, e dão 3 de dano.
  - Os pterodátilos jogam pedras (2 de dano).
  - Morrer recomeça a trilha.

---

## Problemas que valem para várias fases (os mais importantes)

1. **Ritmo igual em todas as áreas.**
   - Toda área de caminhada tem 7 ou 8 inimigos, um a cada 140-260 px, alternando os dois tipos, em chão plano. As únicas diferenças são o perigo e o cenário.
   - Não há trecho de ensinar (inimigo sozinho, sem pressão), de testar (inimigo junto com o perigo) e de combinar (dois tipos e o perigo), nem respiro com recompensa.
   - O mapa do Parque (`area_14`) mostra bem isso: 8 raptors em fila.
2. **Corações:** só 2 dos 5 exigem pulo duplo de verdade. A simulação completa está em `alcance.txt`:

   | Fase | Coração | Pulo simples alcança? | Como |
   |---|---|---|---|
   | Escola | pátio x=300 | não | — |
   | Praia | areia x=1210 | sim | de cima do isopor em x=1240 (pulo no limite: os pés chegam a 68 e o alvo pede < 72) |
   | Shopping | praça x=900 | sim, fácil | do balcão em x=944 |
   | Parque | entrada x=700 | não | — |
   | Minecraft | superfície x=1500 | sim, fácil | parado em cima da pilha2 (x=1470), é só pular |

   Isso contraria o `PROJETO.md` ("precisa de pulo duplo") e tira 3 dos 5 motivos para voltar às fases.
3. **Poderes não abrem nada no cenário.**
   - Dash, pulo na cabeça, pisão e Six Seven não liberam letra, coração nem caminho.
   - O único poder que serve para voltar numa fase no estilo MMX é o pulo duplo, e só em 2 fases.
4. **Sem totem da Praia em diante** (`main.c:3755`, `main.c:5717`, por falta de espaço de sprites).
   - Morrer perto do fim da área (por exemplo na areia da Praia, na caverna do Minecraft ou na base do Espaço) devolve a criança ao início da área. São 1792 px, com 8 inimigos de novo.
   - A Escola, que é a fase mais fácil, é a que tem totens.
5. **Salas secretas sem nenhuma pista.**
   - A primeira, na rua da Escola, é a pior de todas: são **dois portões iguais** (`stage2.py:46`: `('portao', 0)` e `('portao', 880)`) e só o de x=880 funciona.
   - Nada no jogo ensina "seta para cima em porta".
   - Para uma criança, o baú da Escola (o primeiro poder) pode simplesmente nunca aparecer. Isso deixa sem aura e sem soco carregado até alguém contar.
6. **Arenas planas de 256 px.**
   - Os especiais de 67, Bluey, Shin, T-Rex e Skibidi são investidas pelo chão.
   - A única defesa é pular por cima de um corpo de 64 px (96 px no Skibidi) com um pulo de 82 px: é preciso acertar o tempo, sem lugar seguro.
   - Isso é aceitável para um adulto e punitivo para uma criança.
7. **Inimigos perto do ponto de volta das salas secretas** (o jogador volta sem invencibilidade):

   | Fase | Ponto de volta | Inimigo perto | Distância | Onde mudar |
   |---|---|---|---|---|
   | Escola | x≈892 | minion (960, 920-1060) | patrulha a ~10 px da porta | `stage2.py:53` |
   | Minecraft | x≈1214 | bomba (1300, 1250-1400) | 36 px | `stage6.py:234` |
   | Espaço | x≈1212 | disco (1270, 1250-1300), que persegue | 58 px | `stage7.py:229` |
   | Shopping | x≈632 | (760, 700-820) | 68 px | `stage4.py:191` |

   Além disso, ao sair da loja, `stage_init` chama `enemies_init()`: todos os inimigos à direita voltam vivos.
8. **Softlock e plataformas inalcançáveis:** nenhum encontrado.
   - `plats.py` confirma que toda plataforma é alcançável com pulo simples, nas áreas normais.
   - As pedras do triciclo não prendem.
   - Não há parede em que se possa ficar preso.
   - Tetos baixos são só visuais (estalactites da caverna, `HANG` em `stage6.py:77`). Dá para pular através delas, o que pode confundir mas não trava.

---

## Fase 1: Cidade (área 1, `stage1.py`)

**O que funciona:**
- É a melhor aula do jogo:
  - 7 minions bem espaçados;
  - a bola em x=260 logo no começo, que ensina a chutar;
  - totem em x=760;
  - a letra **O** em x=1010, y=72, em cima dos caixotes de x=1016: visível, pulo simples, ensina que existem letras.
- Plataformas baixas (ponto de ônibus, caçamba, caixotes) para brincar de pular.

**Problemas:**
- Nada ensina portas secretas, e a Escola depende disso.
- O último minion (1460, 1420-1500) patrulha encostado na arena (`ARENA_X` 1536). Ele some quando o ET entra (`enemies_hide`), mas antes disso o ET entra com o minion ainda na tela.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | Na conversa do fim da fase, o pai diz algo como: "Olha, nessas fases tem portas escondidas. Fica em frente e aperta pra cima!" | alto | baixo | dados (`tools/dialog.py`, lista `SAY`; precisa do build de assets) |
| 2 | Puxar o último inimigo para `(1380, 1340, 1440)` | baixo | baixo | `stage1.py:211-212` |

## Fase 2: Escola (áreas 2-5, `stage2.py`)

**O que funciona:**
- A letra **D** (pátio, x=1232, y=26) é o melhor quebra-cabeça do jogo: bebedouro (topo 144), depois o mural de avisos (topo 80), depois o pulo até a letra. Ensina a subir em degraus e é justa.
- O coração do pátio (x=300, y=20, em cima da cantina, sem plataforma perto) só sai com pulo duplo. É um ótimo motivo para voltar.
- Tem totem nas 3 áreas.
- A tartaruga (esconde e desliza) é um bom segundo inimigo.

**Problemas:**
1. **É a fase mais longa:** 3 áreas × 8 inimigos = 24 inimigos antes do 67, e com o mesmo padrão minion/tartaruga nas três (`stage2.py:263-281`). Para a fase que deve ser a primeira, cansa.
2. **Portão secreto duplicado:**
   - Há um portão em x=0 (que não abre) e outro em x=880 (que abre, `main.c:3768`).
   - Os dois murais coloridos em x=160 e x=704 também são iguais.
   - Sem dica nenhuma, o primeiro baú pode nunca ser achado.
3. Ao sair da sala pelo portão (x≈892), o minion `(960, 920, 1060, 0)` (`stage2.py:53`) patrulha a ~10 px de distância.
4. O comentário de `SOLID_TOP` diz "mural vira plataforma (baú escondido)", mas o baú agora fica na sala. É resto antigo e não faz mal.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | **Dica na porta**, das três a seguir combinar a (a) com uma das outras: (a) bola da área 2 em frente ao portão; (b) brilho piscando no portão; (c) portão com arte própria | muito alto | baixo a médio | ver detalhes abaixo |
| 2 | Encurtar o corredor (área 4): 5 inimigos em vez de 8, e trocar 2 deles por pares próximos (ver detalhes) | alto | baixo | `stage2.py:279-281`, área C |
| 3 | Inimigo da porta `(960,920,1060,0)` para `(1010, 990, 1080, 0)` | médio | baixo | `stage2.py:53` |
| 4 | Pátio (B): tirar 1 inimigo de perto do coração (`(300,250,400,0)` para `(380,330,420,0)`), para a criança tentar o pulo duplo em paz | baixo | baixo | `stage2.py:271` |

Detalhes da mudança 1:
- **(a) Bola na frente do portão.** `fb_pos[2]` de 600 para 900 (`main.c:1140`). A bola atrai a criança até o portão. Só dados.
- **(b) Brilho perto do portão.** Quando o Dante está a menos de 48 px de qualquer porta secreta e o baú daquela fase ainda está fechado, chamar `boom_at()` em cima da porta a cada ~40 quadros. Reaproveita o sprite que já existe, sem arte nova. É código pequeno.
- **(c) Portão com arte própria.** Trocar o portão de x=880 por arte única (ver prompt A2 no fim). Se usar a `portao2` que já existe, só muda dado em `stage2.py:47`. Mas o `ROOM_COLS` (`stage2.py:58`) copia as colunas 109-123 para dentro da sala e o `DOOR_X0/X1` (`main.c:3768`) precisa conferir com a nova largura.

Detalhes da mudança 2:
- Formar 2 pares próximos, minion e tartaruga a ~60 px um do outro, para "combinar".
- Deixar uma faixa de ~350 px vazia com a bola, como respiro.

## Fase 3: Praia (áreas 6-9, `stage3.py`)

**O que funciona:**
- A areia (área 7) já ensina bem: a 1ª poça de água (368-496) não tem inimigo (o trecho 250 até 600 está vazio). Depois o tubarão `(1080,1000,1150)` patrulha junto da 2ª poça (896-1024), onde o Dante anda pela metade da velocidade. Isso é ensinar e depois testar.
- A loja "Aluga-se prancha" é uma fachada única e por isso é uma porta crível.
- A letra **A** (x=944, y=64) fica no alto, em cima da poça. É visível e sai com pulo simples.

**Problemas:**
1. **O coração** (x=1210, y=20) fica em cima da torre do salva-vidas (`LAYOUT_P2`, x=1080). A torre tem escada desenhada, mas não tem colisão: a criança vai tentar subir.
   - Além disso, o coração sai com pulo simples a partir do isopor (x=1240), num pulo no limite. É o pior dos casos: difícil sem querer e sem exigir o poder.
2. A calçada (área 6) tem 8 inimigos, com os dois últimos `(1580..)` e `(1700, 1640, 1740)` encostados na saída.
3. Os tubarões (64 px, 3 de dano) dentro da água lenta, sem totem: morrer em x≈1600 da areia devolve ao início, com 7 inimigos e 3 poças.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | Coração para `(7, 1460, GROUND_Y-156)`, em cima da 3ª poça (1408-1536). Simulado: pulo simples não alcança, pulo duplo alcança, saindo da água ou da borda | alto | baixo | `main.c:1147` |
| 2 | Tirar o último inimigo da areia `(1700, 1640, 1740, 0)`, que deixa a saída limpa | médio | baixo | `stage3.py:228-229` |
| 3 | (Opcional) Plataforma no deck da torre, para valer a escada. Só funciona com um degrau (isopor ou cadeiras) ao lado da torre, porque o deck fica a mais de 77 px do chão | baixo | médio | `stage3.py` `compose`: `coll[linha, cx]=2` à mão |

## Fase 4: Shopping (áreas 10-13, `stage4.py`)

**O que funciona:**
- A porta "Black Friday" é a melhor porta secreta do jogo: uma fachada diferente de todas, no meio do corredor.
- O baú do pulo duplo fica nesta fase. Usar o poder novo logo depois é uma grande oportunidade, que hoje é desperdiçada.
- O carrinho joga as compras de longe (até 150 px), o que pede aproximação.

**Problemas:**
1. **O coração** (x=900, y=20) sai com pulo simples a partir do balcão de x=944. Então a criança que acabou de ganhar o pulo duplo nunca precisa dele aqui.
2. As mesas da praça (`mesa`, `stage4.py:31`) parecem dar para subir, mas não estão em `SOLID_TOP`.
3. Na praça (área 11), o primeiro inimigo `(220, 150, 240, 0)` patrulha a ~100 px do início da área.
4. Na volta do depósito (x≈632), o inimigo `(760, 700, 820)` fica a 68 px.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | Coração para `(11, 620, GROUND_Y-156)`, sem plataforma a menos de 200 px. Simulado: só com pulo duplo. Vira o "agora use o pulo duplo" | alto | baixo | `main.c:1147` |
| 2 | Pôr `'mesa'` em `SOLID_TOP`: topo baixo, 36 px, bom para brincar | baixo | baixo | `stage4.py:55` |
| 3 | `ENEMIES_S2[0]` para `(300, 260, 360, 0)` | baixo | baixo | `stage4.py:200` |

## Fase 5: Parque (áreas 14-17, `stage5.py`)

**O que funciona:**
- A trilha do triciclo é o melhor trecho de variedade do jogo:
  - rolagem automática curta (25,6 s);
  - pedras que não machucam;
  - a letra **T** (x=980, y=80) entre as pedras de 912 e 1104, que pede um pulo na hora certa. É justa e visível.
- O coração da entrada (x=700, em cima da borda do lago) exige pulo duplo de verdade.
- A tenda "Exposição de Dinossauros" é uma boa porta.

**Problemas:**
1. **A entrada é a área mais pesada do jogo:**
   - 8 raptors (todos grandes, com bote, 3 de dano; `stage5.py:206`, todos do tipo 1);
   - pterodátilos jogando pedra (`ptero_update` na área 14, `main.c:6110`);
   - o lago.

   É mais difícil que Praia e Shopping, numa fase de ordem livre.
2. Se a criança perde a letra T, ela só volta jogando de novo a entrada inteira e a trilha. É aceitável no estilo MMX, mas a letra passa uma única vez.
3. Arena do T-Rex: a investida de um chefe de 64 px numa tela plana.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | Raptors de 8 para 5 (trocar 3 por `DUMMY`) e deixar ~300 px sem inimigo logo depois do lago | alto | baixo | `stage5.py:206-207` |
| 2 | Plataforma baixa num canto da arena: `('piquenique', ARENA_X+16)` ou `('banco', LW-72)` em `LAYOUT_KA`. Testar com o T-Rex | médio | baixo | `stage5.py:214` |
| 3 | A letra T pode descer para y=GROUND_Y-90, com uma janela de pulo um pouco maior | baixo | baixo | `main.c:1152` |

## Fase 6: Minecraft (áreas 18-21, `stage6.py`)

**O que funciona:**
- Os montes de blocos (`STACKS`) são a melhor tradução de "Minecraft" para o pulo: plataformas quadradas e legíveis.
- A letra **Z** (x=688, y=26) em cima da pilha3 (680) pede subir e pular. É justa.
- A lava com 64 px de colisão: um pulo de 82 px atravessa, com 18 px de folga para a decolagem.

**Problemas:**
1. **O coração** (x=1500) sai com pulo simples parado em cima da pilha2 (x=1470).
2. **Caverna:** aranhas logo depois das poças de lava, e a criança aterrissa em cima delas.
   - A aranha `(480, 450, 520, 1)` fica a 18 px do fim da lava (432).
   - A aranha `(980, 920, 1050, 1)` fica a 40 px do fim da lava (880). O pulo aterrissa por volta de x≈890-900.
3. Esqueletos atiram de 150 px e as bombas armam quando são pisadas. São três ameaças diferentes, mais a lava, sem totem.
4. Na volta da mina (x≈1214), a bomba `(1300, 1250, 1400)` fica a 36 px.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | Coração para `(18, 1240, GROUND_Y-156)`, em cima da mina. Simulado: só pulo duplo | alto | baixo | `main.c:1148` |
| 2 | Aranhas da caverna para depois da zona de pouso: `(560, 520, 620, 1)` e `(1030, 990, 1090, 1)` | alto | baixo | `stage6.py:243-244` |
| 3 | Bomba da porta da mina: `(1360, 1320, 1420, 1)` | médio | baixo | `stage6.py:234` |
| 4 | **Ponto de volta com poder:** um bloco rachado que só quebra com o pisão, escondendo um atalho ou um milk shake | alto | alto | código + arte nova (prompt A3) |

## Fase 7: Espaço (áreas 22-25, `stage7.py`)

**O que funciona:**
- É a fase com mais variedade: esteiras, campos de energia, ET no chão e disco que persegue pelo alto.
- Fecha bem a curva como última fase livre.
- A sala "NÃO ENTRE" guarda a história. É uma porta escrita "não entre": as crianças vão entrar.

**Problemas:**
1. **Campo de energia com pulo de precisão (o pior problema do jogo).**
   - A colisão do campo tem 80 px (`stage7.py:127`, `(px+8)//16 .. (px+w-8)//16`).
   - O pulo simples cobre 82 px. A simulação mostra que existe **uma única** posição de decolagem (centro em x=414) que passa sem queimar.
   - Para chegar ao Espaço não é preciso ter dash nem pulo duplo: eles ficam nas salas secretas.
   - Resultado: a criança toma 2 de dano em cada um dos 3 campos (416, 1008, 1504), sem ter como evitar.
2. O ET `(1450, 1420, 1490, 0)` patrulha encostado no campo de 1504. O empurrão do golpe joga o Dante para dentro do campo.
3. Na volta da sala (x≈1212), o disco `(1270, 1250, 1300, 1)` persegue logo de cara.
4. Sem o baú, a sala "NÃO ENTRE" fica vazia e não diz nada.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | Campo com 64 px de colisão, igual à lava: em `stage7.py:127`, para o código 9, usar `range((px+16)//16, (px+w-16)//16)`. A arte fica igual (96 px, com 16 px de borda "fria" de cada lado). A janela de pulo sobe para 18 px | muito alto | baixo | `stage7.py:126-128` |
| 2 | ET do último campo para `(1390, 1340, 1440, 0)` | médio | baixo | `stage7.py:229-230` |
| 3 | Disco perto da porta para `(1400, 1340, 1460, 1)` | médio | baixo | `stage7.py:229` |
| 4 | Na sala vazia, uma fala do Dante: "Tá escuro aqui... acho que falta alguma coisa" | baixo | baixo | `dialog.py` + 1 `say()` em `photo_update` |

## Fase 8: Matrix (áreas 26-32, `stage8.py`)

**O que funciona:**
- A estrutura de maratona dos chefes possuídos.
- Cada caminhada repete o chão e os prédios da fase original. A criança reconhece onde está.

**Problemas:**
1. **Game over volta ao 67** (`play_stage`, `main.c:6252-6253`: `stage_select_data(n)` com `n = AREA_FIN`). Isso coloca 8 chefes em sequência com 3 vidas. É o ponto de frustração mais provável do jogo inteiro para uma criança.
2. As 5 caminhadas são totalmente planas, com 7 inimigos cada (`EN_A`/`EN_B`, `stage8.py:189-192`), sem plataforma nem perigo. São 35 inimigos de "corredor" numa fase que é sobre os chefes.
3. Só a área 26 tem totem, porque ela roda com `cur_stage=2`. Nas outras não tem. É inconsistente.
4. A área 29 (T-Rex) tem 7 raptors e pterodátilos.

**Mudanças:**

| # | Mudança | Impacto | Custo | Tipo |
|---|---|---|---|---|
| 1 | No CONTINUAR da Matrix, recomeçar na **área atual** (se `fin_on`, chamar `stage_select_data(cur_area)` em vez de `n`) | muito alto | baixo | código, 1 linha em `main.c:6253` |
| 2 | Caminhadas com 4 inimigos (cortar `EN_A`/`EN_B` para 4 entradas bem espaçadas). Vira um respiro entre chefes | alto | baixo | `stage8.py:189-198` |
| 3 | Tirar o totem da área 26, ou dar um a todas (ver o checkpoint invisível em "Mudanças que valem para todas as fases") | baixo | baixo | código |

---

## Curva de dificuldade (como está e como deveria ser)

Como está:

| Ordem | Fase | Situação |
|---|---|---|
| 1 | Cidade | aula |
| 2 | Escola | fácil, mas **longa** (24 inimigos) e com totens |
| 3 | Shopping | fácil |
| 4 | Praia | média (água, tubarão grande) |
| 5 | Minecraft | média-alta (3 inimigos diferentes, lava, aranhas no pouso) |
| 6 | Parque | **alta logo na entrada** (8 raptors), depois o triciclo |
| 7 | Espaço | alta, e **injusta nos campos** |
| 8 | Matrix | muito alta por causa do game over |

As 5 fases do meio são de ordem livre, então devem ficar parecidas. Com as mudanças acima:
- Escola encurta.
- Parque perde 3 raptors.
- Minecraft fica com o pouso limpo.
- Espaço fica difícil, mas justo.
- Matrix passa a ser uma maratona com continue por área.

Sugestão pedagógica: no mapa, a Escola em primeiro (ela tem o baú que libera os golpes carregados) e o Shopping cedo (pulo duplo).

## Motivos para voltar às fases (estilo MMX)

| Poder (fase) | O que libera hoje | Proposta |
|---|---|---|
| Six Seven (Escola) | nada no cenário | — (é poder de luta) |
| Dash (Praia) | nada | campo do Espaço continua difícil sem ele, mas passável depois da mudança. Opcional: um coração no meio de uma poça larga, alcançável só com pulo + dash no ar |
| Pulo duplo (Shopping) | corações da Escola e do Parque | **com a mudança dos corações, 5 de 5**, incluindo o do próprio Shopping |
| Pulo na cabeça (Parque) | nada | — |
| Pisão (Minecraft) | nada | bloco rachado (A3) que esconde a letra Z ou um atalho. Precisa de código |

## Mudanças que valem para todas as fases

1. **Checkpoint invisível no meio das áreas da Praia em diante.**
   - Tirar `cur_stage < 3` de `main.c:5717` só para o checkpoint, sem desenhar o totem. O `draw_totem` continua escondido.
   - Mostrar o texto `TXT_CHECK`, que já existe.
   - Conferido em x=760: não cai em perigo em nenhuma área. Na base, x=760 fica a 8 px da esteira, o que é inofensivo.
   - Cuidado: `play_stage` zera `checkpoint` ao entrar e ao sair da loja (`main.c:6235`, `6242`). Guardar o valor ao entrar na sala.
   - Impacto muito alto, custo baixo (código).
2. **Plataforma de fuga nas arenas.**
   - Um adereço `SOLID_TOP` baixo (topo em y=128 ou 144) em um ou nos dois cantos de `LAYOUT_PA`, `LAYOUT_SA`, `LAYOUT_KA`, `LAYOUT_MA` e `LAYOUT_EA`.
   - Usar adereços que já existem: caixotes, bancos, piquenique, caixas, gerador.
   - Testar chefe por chefe: o Bluey cava embaixo do Dante e o Sahur dá rasante.
   - Impacto alto, custo baixo (dados mais teste).
3. **Bola na frente de cada porta secreta** (`fb_pos`, `main.c:1139`):

   | Área | Agora | Proposto |
   |---|---|---|
   | 2 (Escola rua) | 600 | 900 |
   | 6 (Praia calçadão) | 500 | 400 |
   | 10 (Shopping corredor) | 420 | 630 |
   | 14 (Parque entrada) | 300 | 1270 |
   | 18 (Minecraft superfície) | 420 | 1210 |
   | 23 (Espaço base) | sem bola | 1200 |

   Mais o brilho periódico `boom_at` em cima da porta enquanto o baú estiver fechado.

## Sobre a falta de dica visual nas portas (resposta direta)

Para uma criança, não é bom do jeito que está.
- O "segredo" do MMX funciona porque o jogo mostra algo estranho (parede diferente, plataforma fora do caminho). Aqui a porta certa às vezes é igual às erradas (Escola).
- Ninguém ensina o comando "cima".

A dica deve ser sutil e ficar perto da porta, sem texto:
1. um brilho curto de 2 ou 3 quadros a cada ~1,5 s, só quando o Dante está perto e o baú ainda está fechado;
2. a bola da fase parada na frente;
3. uma vez, na Cidade, o pai explicando.

Depois do primeiro baú, a criança já sabe a regra, e as outras portas (que são fachadas únicas) passam a ser descobríveis.

---

## Separação por tipo de mudança

**Só dados em `stageN.py`** (precisa do build de assets):
- `stage2.py:53`, `:271`, `:279`: inimigos da Escola e corredor mais curto.
- `stage3.py:228`: último inimigo da areia.
- `stage4.py:55`: mesa sólida.
- `stage4.py:200`: 1º inimigo da praça.
- `stage5.py:206`: raptors de 8 para 5.
- `stage5.py:214`: plataforma na arena.
- `stage6.py:234`, `:243`: aranhas e bomba.
- `stage7.py:127`: **campo com 64 px**.
- `stage7.py:229`: ET e disco.
- `stage8.py:189-192`: 4 inimigos por caminhada.
- `LAYOUT_*A`: plataformas nas arenas.
- `stage2.py:47`: trocar por `portao2` (mais `ROOM_COLS` e `DOOR_X0/X1`).
- `dialog.py`: falas do pai e da sala vazia.

**Tabelas ou código pequeno no `main.c`** (só `make`):
- `hrt_tab` (`:1147`): corações da Praia, do Shopping e do Minecraft.
- `fb_pos` (`:1139`): bolas nas portas.
- CONTINUAR da Matrix (`:6253`).
- Checkpoint invisível (`:5717`).
- Brilho na porta (`boom_at`).

**Arte nova:** prompts abaixo.

### A1. Brilho de porta secreta (sprite 16×16, 4 quadros)

```
A tiny 4-frame sprite strip for a 2D SNES action game: a subtle magical glint that appears on a secret door. Each frame is 16x16 pixels, laid out left to right with 8 px of empty space between frames, on a flat solid magenta (#FF00FF) background. Frame 1: a single bright pixel with a faint 1-pixel cross. Frame 2: a small four-point star, pale cyan-white center, soft blue tips. Frame 3: the star at its biggest (about 9 px across) with two tiny sparkle dots beside it. Frame 4: fading, only the center and two dots left. Colors: white, pale cyan, electric blue (the same energy blue as the hero's translucent punch). No text, no shadow, no ground.
STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
```

### A2. Portão secreto único da Escola (substitui o portão de x=880)

```
A single side gate of a Brazilian public school wall, seen perfectly from the front with no perspective, for a 2D side-scrolling SNES game. About 104 pixels tall at game scale, slightly wider than tall. Old green-painted iron bars, a rusty padlock hanging open, a small hand-painted sign above saying nothing readable (just scribbles), a child's chalk drawing of a star on the wall next to it, and a thin line of soft blue light leaking from the gap under the gate, as if something is hidden behind it. It must look clearly different from a normal plain gray school gate. Flat base at the bottom so it sits on a sidewalk. Isolated on a flat solid magenta (#FF00FF) background, no ground, no sky, no characters.
STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
```

### A3. Bloco rachado do Minecraft (quebra com o pisão)

```
Three Minecraft-style stone blocks for a 2D SNES game, each exactly square (16x16 pixels at game scale), seen perfectly from the front, laid out left to right with space between them on a flat solid magenta (#FF00FF) background. Block 1: gray cobblestone with a few dark cracks forming a lightning shape, a tiny glint of gold visible inside the biggest crack. Block 2: the same block badly cracked, pieces starting to separate. Block 3: a small pile of broken stone chunks and dust lying flat on the ground (8 px tall). No text, no characters, no background scene.
STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
```

---

## Resumo (10 linhas)

1. As fases são corredores planos com um inimigo a cada ~200 px. O ritmo é igual em todas, só o perigo muda. Nenhum softlock nem plataforma inalcançável foi encontrado.
2. Maior impacto 1: no Espaço, o campo de energia tem 80 px de colisão para um pulo de 82 px. Só existe 1 ponto de decolagem que passa. Reduzir para 64 px em `stage7.py:127` (só dados).
3. Maior impacto 2: o CONTINUAR da Matrix volta ao 67 (8 chefes). Recomeçar na área atual (1 linha em `main.c:6253`).
4. Maior impacto 3: salas secretas sem dica, e a da Escola é um portão igual a outro. Pôr a bola na porta (`fb_pos`), um brilho com `boom_at` e uma fala do pai na Cidade.
5. Maior impacto 4: só 2 de 5 corações exigem pulo duplo. Mover os da Praia (1460), do Shopping (620) e do Minecraft (1240) em `hrt_tab`. Simulado: só com pulo duplo.
6. Maior impacto 5: sem checkpoint da Praia em diante. Pôr um checkpoint invisível em x=760 (código pequeno, sem arte).
7. Também: Parque com 8 raptors seguidos (passar para 5) e aranhas da caverna aterrissando no pouso da lava (mover 80-100 px).
8. Arenas planas de 256 px contra investidas: dar uma plataforma baixa de fuga com adereços que já existem.
9. Inimigos perto da volta das salas secretas (Escola a ~10 px, mina a 36 px, base a 58 px): afastar.
10. Mapas em `revisao/level/*.png` e simulação do pulo em `mapas.py`/`alcance.txt`. Arte nova só é necessária para o brilho, o portão da Escola e o bloco do pisão (prompts A1-A3).
