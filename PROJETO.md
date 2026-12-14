# oHeroz — documento do projeto (estado atual, v0.33 — 30/10/2026)

Este arquivo descreve o jogo **como ele está hoje**. O histórico completo de versões e decisões continua no `CLAUDE.md`. Quando os dois discordarem, vale este.

---

## 1. Conceito

- Jogo de ação 2D de **Super Nintendo** (ROM `.sfc`), feito por um pai para o filho. O herói é o filho: **oDantz (Dante)**.
- **Uso privado:** por isso pode usar personagens de outras marcas e memes (Skibidi Toilet, 67, Bluey Exe, Shin Sonic, Minecraft, Tung Tung Tung Sahur, Bombardiro Crocodilo, Chapolin, Mega Man, Dragon Ball, One Piece). O jogo não vai ser publicado.
- **Estrutura de Mega Man X:** fase de introdução, depois um mapa de fases para escolher, chefes que dão roupas, baús que dão poderes e itens escondidos que fazem valer a pena voltar nas fases.
- **Estilo visual:** pixel art 16-bit neo-noir no estilo Katana Zero. Os poderes vêm da imaginação: ao atacar, aparece um punho ou uma arma de energia azul translúcida.
- **Divisão do trabalho:** o autor gera toda a arte no Nano Banana (Gemini). O Claude converte a arte e escreve todo o código. O autor não programa.
- Os textos do jogo são em português.

### Bloco STYLE dos prompts de arte
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

---

## 2. História

1. **Abertura (dentro da fase 1):** o Dante está sentado na frente de casa comendo o lámen dele, que ele chama de "macarrão". Um disco voador desce, o ET pula, dá uma porrada no Dante, pega o pote e foge. O Dante levanta: "Meu macarrããão!!". Quem mandou roubar foi o **Tung Tung Tung Sahur** ("Dun Dun Sahur").
2. **Fim da fase 1:**
   - O Dante vence o ET e faz o passinho da vitória.
   - O Sahur chega no Bombardiro Crocodilo e derruba o Dante.
   - O **oValtz** (pai do Dante, mentor no papel de "Dr. Light") chega, diz "Sai daqui, Sahur!" e soca o avião.
   - Uma nave-mãe desce e puxa o Sahur, o ET e o macarrão com um raio trator.
   - Conversa: o pai quer ir para casa; o Dante quer o macarrão. A mãe liga: "derrota logo esses Cuecas Duras e chega em casa antes do jantar".
   - O pai vai na frente investigar.
3. **Cinco fases livres** (qualquer ordem) e depois o **Espaço** (Sahur).
4. **Fim do Sahur** (sempre igual, tenha ou não visto o porta-retrato antes):
   - O Dante recupera o macarrão e rolam os créditos.
   - Ele chega em casa. Na cozinha: "Voltei, mamãe!" / "Ué, cadê o papai?" / "Achei que ele estava com você!".
   - O rosto do oDantz no mapa vira uma silhueta (o pai sumiu).
5. **Com todos os itens** (baús, letras e corações), **depois de vencer o Sahur**: na sala "NÃO ENTRE" do Espaço, o porta-retrato da família leva à cena do sequestro (o pai chega na arena, vê o Sahur caído, e uma sombra sai do Sahur e leva o pai) e à mensagem do pai preso ("Não vou gravar um vídeo pedindo socorro!").
   - Antes de vencer o Sahur, o porta-retrato só mostra as falas.
   - Isso libera a **fase final: a Matrix quebrada**.
6. **Fase final:**
   - Todos os chefes aparecem possuídos pela sombra; quando cada um perde, a sombra sai dele (a fala "A sombra saiu dele!" só aparece no primeiro).
   - Depois vem o Sahur possuído, com o pai amarrado no fundo.
   - Depois o **oValtz possuído**. Vencido, ele cai e a sombra vira o **Vírus**.
   - No último golpe, a vida do Vírus enche de novo. Quem derrota o Vírus de verdade é a **mãe**, brava, com o chinelo de energia ("Toma essa!!").
7. **Final verdadeiro:** resgate e abraço dos três, créditos com o texto do pai, depois a família jantando (música calma) e o "FIM".
8. **Pós-jogo:** dá para jogar tudo de novo com a **mãe** ou com o **oValtz**.

Texto dos créditos finais (do autor):
> "Esse jogo fiz para meu filho se divertir e acabei me divertindo construindo ele. Fiz com muito carinho e espero que você tenha curtido enquanto jogava ele. Agradeço a você ter chego até aqui! E quem sabe até um futuro jogo, nos vemos por aí!"

---

## 3. Fases

| # | Fase | Áreas | Inimigos | Chefe | Baú (poder) | Chefe dá (roupa) | Fraqueza do chefe |
|---|------|-------|----------|-------|-------------|------------------|-------------------|
| 1 | Cidade | 1 | Minion Raivoso (menino de camisa do Brasil) | ET | — | — | — |
| 2 | Escola | rua, pátio, corredor, quadra (arena) + sala secreta | minions, tartaruga (Koopa) | Menino 67 | Six Seven (aura + soco carregado forte) | Treinador | Chapolin |
| 3 | Praia | calçadão, areia com água, arena + loja de pranchas | caranguejo, tubarão (Tralalero) | Bluey Exe (2 barras: normal e raiva) | Dash | Pirata | Treinador |
| 4 | Shopping | corredor, praça de alimentação, átrio (arena) + depósito | Ballerina Cappuccina, carrinho possuído | Shin Sonic | Pulo duplo | Mega Man | Dragon Ball |
| 5 | Parque | entrada, trilha do triciclo, arena no lago + tenda | raptor, pterodátilo | T-Rex | Pulo na cabeça | Dragon Ball | Pirata |
| 6 | Minecraft | superfície, caverna com lava, arena + mina | esqueleto (flecha), aranha (pula), bomba de abóbora | Skibidi Toilet Gigante | Pisão | Chapolin | Mega Man |
| 7 | Espaço | lua, base, arena + sala "NÃO ENTRE" | ET verde, disco voador | Sahur: avião (barra 1) e a pé (barra 2) | — | — | — |
| 8 | Matrix (final) | 5 trechos possuídos + sala do sequestro + sala vazia | inimigos possuídos | 5 chefes possuídos, Sahur possuído, oValtz possuído, Vírus | — | — | — |

- O Espaço abre depois dos 5 chefes. A fase final abre pelo porta-retrato (ver história).
- **Salas secretas:** entra com seta para cima numa porta ou portão. Sai pela mesma porta ou andando pelas laterais. Enquanto o baú da fase está fechado, a porta solta um brilho de tempos em tempos.
  - Escola: um portão só (o novo, com cadeado); o outro virou um mural. Shopping: a porta é a loja Liquidação.
- **Minecraft (caverna):** um bloco rachado que só quebra com o pisão e solta um milk shake.
- **Escolha de fases:** seis quadros, cada um mostra só o nome da fase. As fases vencidas ganham um X vermelho.
- **Fase já vencida:** o chefe não volta; andar até o fim encerra a fase. Exceção: no pós-jogo com os pais, os chefes voltam.

### Chefes (regras gerais)
- A cada **3 golpes** que entram, o chefe faz um **ataque especial** e fica **invulnerável** enquanto ele dura. Isso existe para impedir que o jogador prenda o chefe na parede e bata até acabar.
- Da **metade da vida** em diante, o chefe fica mais rápido e escolhe os ataques por sorteio. Não aparece aviso de "ficou bravo". Exceção: o Bluey Exe troca de forma visivelmente, porque é parte do personagem.
- Depois de cada golpe, o chefe fica alguns quadros sem tomar dano.
- **Fraquezas:** a roupa certa dá dano dobrado; aparece um "!" amarelo, o chefe pisca branco e o som fica mais agudo.
- Golpe no chefe invulnerável faz "tink" com um escudinho. Todo acerto solta uma faísca de impacto.
- O aviso "Você venceu o X!" aparece **depois** de o chefe cair e explodir.
- O combo Y, Y, Y encadeia nos chefes e nos inimigos.

### Especiais dos chefes
| Chefe | Especial |
|-------|----------|
| ET | pula por cima do Dante |
| 67 | corre quicando a bola |
| Bluey | bote (na raiva: cava e sai embaixo do Dante) |
| Shin | bola giratória |
| T-Rex | investida |
| Skibidi | fecha a tampa e escorrega |
| Sahur | rasante (no avião) / pulo com onda (a pé) |
| oValtz possuído | alterna tentáculos (de cima ou do chão, 2 rodadas) e corrida |
| Vírus | voa de um lado ao outro |

### Trechos especiais
- **Triciclo de guerra (Parque):** a tela rola sozinha, com raptors atrás, pedras no caminho e pterodátilos.
- **Água (Praia), lava (Minecraft), esteiras e campos de energia (Espaço):** a água deixa o Dante lento; a lava e os campos de energia queimam; as esteiras empurram.

---

## 4. Controles

| Botão | Ação |
|-------|------|
| B | pula (pulo duplo depois do baú do Shopping) |
| Y | soco; Y, Y, Y = combo (soco, soco, chute) |
| baixo + Y | rasteira |
| Y no ar | voadora; baixo + Y no ar = pisão (depois do baú do Minecraft) |
| segurar Y e soltar | soco carregado (carrega andando e pulando) |
| segurar Y parado | pose de farmar aura |
| X | especial da roupa (na roupa normal: o passinho de dança) |
| A | dash (toque duplo para frente também). Liberado pelo baú da Praia |
| L / R | troca de roupa (também no ar) |
| START | menu do oDantz |

- Existem 3 esquemas de botões nas Configurações.
- **Passinho:** uma pose alternada com o espelho dela, no tempo 4 4 4 2 2 2 (unidade de 7 quadros).
- **Aura (segurar Y parado):** vale para todas as roupas e para a mãe e o pai. O jogo desenha o brilho em volta do personagem (duas cópias do quadro, translúcidas, paleta OBJ 4, sprites 91-102), pulsando na cor de cada roupa.
- **Carga:** médio em 0,5 s e grande em 1,5 s, com bipe e brilho.
- **Menu de pausa (START):** tela "Dossiê Neon" sobre a fase congelada (roupas com barra de energia, cápsula com o Dante, poderes, letras, corações, código, VOLTAR AO MAPA). Arte em `ref/lote5/menu_*.png`, convertida por `tools/menu_assets.py`.

---

## 5. Poderes (dados pelos baús)

| Baú | Poder |
|-----|-------|
| Escola | **Six Seven:** farmar aura e soco carregado forte. Com a aura cheia, o Dante toma metade do dano por 10 s |
| Praia | **Dash** (no chão, no ar e com toque duplo) |
| Shopping | **Pulo duplo** |
| Parque | **Pulo na cabeça:** cair em cima dos inimigos não dá dano neles, só quica e protege o Dante |
| Minecraft | **Pisão:** no ar, baixo + Y; cai reto e faz uma onda para os dois lados |

- Antes do baú da Escola não dá para carregar o soco nem farmar aura.
- Ao abrir o baú aparece uma caixa só, com o título e a explicação do poder. Ela fecha com A, B, Y ou START.
- Pulo na parede foi retirado, porque nenhuma fase tem parede onde ele sirva.

---

## 6. Roupas (dadas pelos chefes)

| Roupa | X (especial) | Carregado |
|-------|--------------|-----------|
| Normal | passinho | soco de energia (médio ou grande). Energia ilimitada |
| Treinador | joga uma bola; sai um gato que arranha | 3 bolas, 3 gatos diferentes |
| Pirata | soco que estica | rajada de socos andando |
| Mega Man | tiro de água (os socos do combo também atiram) | jato grande que atravessa |
| Dragon Ball | ki | fica **loiro** por 10 s: invulnerável e golpes mais fortes |
| Chapolin | joga a marreta em arco (ela fica no chão até ser pega) | giro com a marreta |

- Cada roupa especial tem a própria barra de energia, que só recarrega com a lata de refrigerante (guaraná).
- A troca de roupa dura 0,5 s.
- No mapa, o menu escolhe a roupa com que as fases começam.

---

## 7. Vida, itens e coletáveis

- **Vida:** barra vertical estilo Mega Man X. Cada coração escondido aumenta a vida máxima.
- **Vidas:** começa com 3. Morrer mantém a roupa que estava vestida.
  - Morrer com vidas sobrando: volta no último checkpoint (o totem no meio da área ou a porta do chefe).
  - Game over: CONTINUAR volta ao **início da fase**, com todos os inimigos. Na fase final, volta ao chefe (área) atual.
- **Itens que os inimigos soltam:**
  - chocolate (vida);
  - milk shake (muita vida);
  - guaraná (energia da roupa);
  - rosto do personagem (vida extra).
- **Letras O-D-A-N-T-Z:** uma escondida por fase.
- **Corações:** um por fase, no alto (precisa de pulo duplo; Praia x=1460, Shopping x=620, Minecraft x=1240).
- **Bola de futebol:** uma por fase. Dá para chutar contra os inimigos.
- **Código de save:** 10 números ("1234 5678 90"). Guarda chefes vencidos, poderes, letras, corações, fase final liberada e jogo zerado.
  - Não há bateria: desligar o jogo zera tudo.
- **Menu do START:**
  - roupas ganhas ("?" nas que faltam), letras e corações como ícones (coloridos os achados, apagados os que faltam) e o código;
  - em fase já vencida, VOLTAR AO MAPA;
  - depois de zerar, aparecem as fotos do Dante, da mãe e do pai para trocar quem joga.

---

## 8. Pós-jogo: mãe e oValtz

- Já vêm com todos os poderes, mas não usam roupas.
- São mais altos que o Dante: a mãe tem 56 px e o pai 60 px (o Dante ~44).
- O carregado da mãe é o chinelo de energia. Ela tem corrida, pulo e pulo duplo próprios.
- Os chefes voltam no fim de cada fase.

---

## 9. Falas e caixas

- **Toda fala de personagem é uma caixa com retrato** (moldura e foto do personagem + nome + texto). Ela congela o jogo e passa de página com A, B, Y ou START.
  - Dentro da fase: a caixa fica no topo.
  - Nas telas com imagem (casa, cozinha, abraço): a caixa fica embaixo da imagem.
- Ficam no aviso pequeno só os itens pegos (letra, coração, vida extra) e o checkpoint.
- O roteiro de todas as falas está em `tools/dialog.py` (lista `SAY`).

---

## 10. Música e som

- Motor de som SNESMOD (módulos `.it` + efeitos BRR). A memória de áudio total é de 64 KB.
- **Trilhas:** cidade (título, menus, mapa, fase 1), uma por fase, chefe, créditos e jantar.
  - Praia, Parque, Minecraft e créditos foram convertidas nota por nota de músicas do próprio autor.
- A fase final usa uma trilha só, mais sombria (`matrix`), que troca para a do chefe nas lutas.
- O chiado ouvido no celular vem do emulador do celular, não da ROM. Para melhorar: aumentar o buffer de áudio, usar saída em 48000 ou 44100 Hz e ligar a interpolação.
- Sem voz gravada.

---

## 11. Tecnologia

- **PVSnesLib 4.4.0**, C compilado pelo 816-tcc.
  - ROM LoROM de 112 bancos (3,5 MB). Não passar de ~124 bancos.
- **Pastas:**

  | Pasta ou arquivo | Conteúdo |
  |------------------|----------|
  | `src/main.c` | todo o jogo |
  | `src/gen.h`, `data.asm`, `gfx/` | gerados pelo build de assets |
  | `tools/build_snes.py` | gerador de assets |
  | `tools/stageN.py` | montagem de cada fase |
  | `tools/outfits.py` | roupas |
  | `tools/dialog.py` | falas e retratos |
  | `tools/sheets.py` | recorte das folhas de arte |
  | `music/` | trilhas (`tracks.py`, `transc/`, `build_audio.py`) |
  | `ref/` | arte original do autor |

- **Build:**
  1. `python3 music/build_audio.py` (só quando mudar efeitos) e `python3 music/tracks.py [nome]`; para as trilhas convertidas, rodar `music/transc/build.py [nome]` depois.
  2. `python3 tools/build_snes.py`
  3. `touch src/main.c` (o make não percebe mudanças no `gen.h`)
  4. `make` (exige `PVSNESLIB_HOME`)
- **Build no Windows (PC do autor):** PVSnesLib 4.4.0 em `C:\dev\pvsneslib` e MSYS2 (`make`). Um comando faz tudo:
  `C:\msys64\usr\bin\bash.exe -lc "bash /c/dev/oheroz/build.sh assets"` (sem `assets` só recompila o código).
  - `C:\dev\oheroz` é uma junção para a pasta do projeto: o 816-tcc quebra com espaço no caminho.
  - Usa o Python do Windows com PIL, numpy e scipy.
- **Arte nova** fica em `ref/lote5/` (menu, efeitos, nocautes das roupas, poses sem aura, corrida do Mega Man, lago, portão, mãe brava).
- **Vídeo:**
  - Fases em Modo 1: BG1 é o cenário, BG2 o fundo em parallax e BG3 o HUD e as caixas.
  - Telas de imagem em Modo 3 (8bpp).
  - Duas tabelas de sprites (OBJ): o chefe vai por DMA para a segunda.
  - Os quadros do personagem são enviados da ROM no VBlank, no máximo uma cópia grande por VBlank.
- **Paletas OBJ 4-7 são translúcidas** (efeito de cor): não use essas paletas para o que precisa ficar opaco.
- O laço do jogo roda a 30 quadros por segundo.

### Cuidados com o compilador (816-tcc), importantes
- Não misture `&&` com `||` na mesma condição: já gerou código errado várias vezes. Use vários `if` simples ou uma função auxiliar.
- Declarações sempre no começo do bloco. Crie protótipos das funções.
- **Variáveis globais não são zeradas sozinhas:** inicialize todas em `main()`.
- Comparar ponteiros de bancos diferentes compara só os 16 bits de baixo. Use flags.
- Cada arquivo de dados precisa ter no máximo 32 KB.

### Memória de vídeo compartilhada (fonte de bugs)
- O texto das caixas de fala usa as linhas 8-11 da 2ª tabela de sprites, onde ficam o avião do Sahur e outros objetos. Por isso eles somem enquanto a caixa está aberta.
- O retrato da caixa usa as colunas 6-11 da 1ª tabela. O conteúdo é salvo antes e devolvido depois (`port_vsave`).
- O HUD não é redesenhado enquanto uma caixa está aberta.

### Testes
- Os testes foram feitos com o core libretro do snes9x via Python, com bots que jogam sozinhos. Ficam em `oheroz-claude-code/revisao/teste/` (`harness.py`, `bot.py`, `run_stage.py`). Os relatórios da revisão de 29-30/10 estão em `oheroz-claude-code/revisao/`.
- No PC, dá para testar à mão com snes9x, bsnes ou RetroArch.

---

## 12. Pendências conhecidas

- Testado só no snes9x; falta conferir no bsnes ou num console (limite de sprites por linha com a aura + chefe grande).
- Skibidi: língua e tampa vêm de `ref/lote5/skibidi_lingua_tampa.png` (redesenhadas separadas).
- A faísca de impacto é translúcida e aparece pouco em fundo claro.
- Ideias para depois (relatórios 05 e 07): checkpoint no meio das fases 3-7, plataformas nas arenas, Escola mais curta, menos raptors no Parque, tremor de tela, telegrafia dos chefes, save na SRAM, modo fácil.
- **Depois de finalizar:** versão de celular só para o filho jogar (EmulatorJS ou APK com a ROM) e uma **versão para PC com gráficos e música melhorados**.

---

## 13. Pedido para o Claude Code ("dar uma polida")

Sugestão de prioridades, sem mudar o design do jogo:

1. Revisar o código para os bugs listados acima.
2. Organizar o `src/main.c`, que tem mais de 5 mil linhas, separando por assunto sem mudar o comportamento.
3. Conferir as caixas de fala em todas as cenas: retrato, texto e o que some ou volta por trás.
4. Rodar o jogo inteiro e anotar o que parecer estranho.
5. Atualizar este documento e o `CLAUDE.md` ao terminar.
