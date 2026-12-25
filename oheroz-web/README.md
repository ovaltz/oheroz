# oHeroz para navegador

Jogo novo, feito do zero para navegador (WebGL 2, sem bibliotecas), com a arte original em alta, a história e os personagens da versão de SNES. Está pronta a **Fase 1, Cidade**.

- **Jogar:** `dist/oheroz.html` (um arquivo só, abre com dois cliques e sem internet).
- **Durante o desenvolvimento:** `python tools/serve.py` e abrir `http://localhost:5620`. Com `?debug` aparece o objeto `T` no console (`src/debug.js`): teleporte, roteiros de teclas, chefe direto, botões ao acaso.

## Controles
Andar: setas ou A/D. Pular: Espaço. Bater: J (3 vezes = combo; ↑+J chute para cima; ↓+J rasteira). Conversar/abrir: ↑. Passinho: Q. Mapa/pausa: M/Esc. Também funciona com controle e toque.

## Poderes
Já programados e desligados em `save.ab` até o baú de cada fase dar: `charge` (soco carregado e aura), `dash`, `djump` (pulo duplo), `pound` (pisão), `wall` (pulo na parede). Os controles e o botão de toque só aparecem depois de ganhar.

| Fase | Baú | Chave |
|------|-----|-------|
| 1 Cidade | nenhum (introdução) | |
| Escola | Six Seven: aura e soco carregado | `charge` |
| Praia | Dash | `dash` |
| Shopping | Pulo duplo | `djump` |
| Parque | Pulo na parede (na versão SNES era o pulo na cabeça) | `wall` |
| Minecraft | Pisão | `pound` |

As cinco fases são de ordem livre: nenhuma pode exigir, no caminho principal, um poder de outra. Poder de outra fase só abre segredo.

## Fase 1
Rua do Dante, Rua do Comércio, Pracinha, Galeria (embaixo), A Obra, Viaduto e Praça do Disco (chefe ET Ladrão).
A Fase 1 não tem baú nem poder, e o oValtz só aparece na cena final. O muro da obra fecha a rua: a passagem é pela galeria, quebrando a parede rachada com 3 golpes. Segredos: 4 gatos (os 4 dão +1 coração), coração no fundo da galeria, letra O no alto da chaminé, 31 copos (cada 10 recuperam vida).

## Código (`src/`)
`main.js` laço, câmera, regras e desenho; `gl.js` vídeo (lotes, luz, brilho, reflexo); `world.js` física; `player.js`, `foes.js`, `things.js`; `city.js` mapa e cenas; `ui.js` HUD, falas, menus, mapa; `input.js`, `audio.js`, `fx.js`, `util.js`.
Medidas em "u": Dante tem 130 u, a tela mostra 720 u de altura, a rua é y = 0 e para cima é negativo.

## Ferramentas (`tools/`)
- `build_assets.py`: recorta a arte de `oheroz-snes/ref` e da pasta `Downloads\oHeroz` e monta os atlas (~35 s).
- `build_music.py cidade|chefe`: gera a música em 44,1 kHz com repetição sem emenda (~50 s cada). Pontos de repetição em `assets/snd/loops.json`.
- `build_html.py`: gera `dist/oheroz.html`.
- `peek.py saida.png folha.jpg`: mostra as poses numeradas de uma folha nova.

## Próximos passos
1. Folhas de animação novas (`prompts/PROMPTS.md`). 2. Levar o padrão às outras fases. 3. Baús com os poderes a partir da Fase 2.

Fonte Jersey 20: licença OFL (`assets/fonts/OFL.txt`).

## Onde parou (25/12/2026)
- Fase 1 aprovada pelo autor e ajustada: sem baú, sem poderes, sem oValtz antes da cena final.
- **Próxima: Escola**, quando o autor der o ok. Áreas: rua, pátio, corredor, sala secreta com o baú (Six Seven) e quadra com o Menino 67. História, inimigos e chefe estão no `PROJETO.md`; a arte está em `oheroz-snes/ref`.
- Para criar a fase: seguir o modelo de `src/city.js` (mapa, inimigos, dicas e cenas), recortar a arte nova em `tools/build_assets.py`, gerar a música com `tools/build_music.py` (hoje só sabe `cidade` e `chefe`) e terminar com `tools/build_html.py`. O jogo ainda abre direto na Cidade: falta a tela de escolha de fases.
- Falta testar em celular real e com controle, e receber as folhas de `prompts/PROMPTS.md`.
