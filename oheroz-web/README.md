# oHeroz para navegador

Jogo novo, feito do zero para navegador (WebGL 2, sem bibliotecas), com a arte original em alta, a história e os personagens da versão de SNES. Está pronta a **Fase 1, Cidade**.

- **Jogar:** `dist/oheroz.html` (um arquivo só, abre com dois cliques e sem internet).
- **Durante o desenvolvimento:** `python tools/serve.py` e abrir `http://localhost:5620`. Com `?debug` aparece o objeto `T` no console (`src/debug.js`): teleporte, roteiros de teclas, chefe direto, botões ao acaso.

## Controles
Andar: setas ou A/D. Pular: Espaço. Bater: J (3 vezes = combo; segurar = soco carregado; ↑+J chute para cima; ↓+J rasteira; ↓+J no ar = pisão). Dash: L ou Shift (depois do baú). Conversar/abrir: ↑. Passinho: Q. Mapa/pausa: M/Esc. Também funciona com controle e toque.

## Fase 1
Rua do Dante, Rua do Comércio, Pracinha, Galeria (embaixo), A Obra, Viaduto e Praça do Disco (chefe ET Ladrão).
O dash fica no baú da galeria e é obrigatório para passar o buraco da obra. Segredos: 4 gatos (os 4 dão +1 coração), coração atrás da parede rachada, letra O no alto da chaminé, 31 copos (cada 10 recuperam vida).

## Código (`src/`)
`main.js` laço, câmera, regras e desenho; `gl.js` vídeo (lotes, luz, brilho, reflexo); `world.js` física; `player.js`, `foes.js`, `things.js`; `city.js` mapa e cenas; `ui.js` HUD, falas, menus, mapa; `input.js`, `audio.js`, `fx.js`, `util.js`.
Medidas em "u": Dante tem 130 u, a tela mostra 720 u de altura, a rua é y = 0 e para cima é negativo.

## Ferramentas (`tools/`)
- `build_assets.py`: recorta a arte de `oheroz-snes/ref` e da pasta `Downloads\oHeroz` e monta os atlas (~35 s).
- `build_music.py cidade|chefe`: gera a música em 44,1 kHz com repetição sem emenda (~50 s cada). Pontos de repetição em `assets/snd/loops.json`.
- `build_html.py`: gera `dist/oheroz.html`.
- `peek.py saida.png folha.jpg`: mostra as poses numeradas de uma folha nova.

## Próximos passos
1. Folhas de animação novas (`prompts/PROMPTS.md`). 2. Levar o padrão às outras fases. 3. Pulo duplo (já programado, falta o baú que dá).

Fonte Jersey 20: licença OFL (`assets/fonts/OFL.txt`).
