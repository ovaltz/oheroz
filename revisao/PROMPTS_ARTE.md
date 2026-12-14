# oHeroz: prompts de arte nova (Nano Banana)

Em todos, anexe como **1ª imagem** `oheroz-snes/ref/mood.jpg` (só estilo e cor). Quando houver 2ª imagem, ela é só guia de layout.
Devolva as imagens na pasta `oheroz-snes/ref/lote5/` com o nome indicado em cada item.

## Menu de pausa (mockup C, recomendado)

2ª imagem: `revisao/menu/mockup_C_dossie_neon_3x.png`.

**Arquivo: `menu_kit.png`**
### 1. Kit do painel do menu (C; também serve para "vestir" o A)
> Pixel art UI kit sheet for a retro 16-bit console pause menu, on a flat solid magenta #FF00FF background (no shadows on the background, nothing else magenta in the art). Canvas 1024x768 (4:3). Every art pixel must be a crisp 4x4 block, so the sheet reads as 256x192 real pixels. Separate the pieces by at least 8 real pixels of magenta. Pieces, each drawn empty with no text and no icons inside:
> (1) a large panel 228x198 real pixels with the top-left and bottom-right corners cut at 45 degrees (22 px chamfer), a 2 px neon magenta edge on the left and top, a 2 px neon cyan edge on the right and bottom, small dotted tick marks along the top and bottom edges, and an interior of near-black navy with a thin regular diagonal hatch line exactly every 8 pixels;
> (2) a character capsule frame 78x76 with cut corners, cyan rim, thin vertical light bars inside like a sci-fi charging pod, and a glowing cyan floor line near the bottom;
> (3) a wide text box 214x30 with cut corners, dark navy fill and a thin muted blue rim;
> (4) a small header tab 118x13 with cut corners;
> (5) a selection bar 128x18: dark magenta fill with a brighter 2 px magenta stripe on its left end;
> (6) an empty horizontal energy bar 102x5 with a dark frame.
> Use at most 12 colors in total: black, 3 navy blues, 2 magentas, 2 cyans, 1 pink, white, 2 grays. Flat colors only, keep large areas plain, and repeat the same patterns so the pieces tile on an 8 px grid.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

**Arquivo: `menu_poderes.png`**
### 2. Ícones dos 5 poderes (16x16)
> Five tiny pixel art power-up icons for a 16-bit console game menu, in one row on a flat solid magenta #FF00FF background. Canvas 1280x256 (5:1), five equal square cells of 256x256. Each icon is exactly 16x16 real pixels, drawn as crisp 4x4 blocks (64x64 on the canvas) and centered in its cell, with a 1 px dark outline. Left to right: (1) "Six Seven" aura power: the number 67 with small golden aura flames above it; (2) Dash: a sneaker with cyan speed lines behind it; (3) Double jump: two stacked upward chevrons with a small burst under them; (4) Head stomp: a sneaker sole coming down onto a round enemy head, with a small bounce star; (5) Ground pound: a big down arrow hitting the ground with two shockwave arcs going left and right. Read clearly at 16x16, bold silhouettes, no text except the 67. Use only these colors: #000000, #F8F8F8, #F8E860, #F89030, #905830, #502818, #3050C0, #A0C0F0, #48C050, #187030, #E83038, #F8F0C0, #281828, #A82030, #F89090, #9098A8 (the game's item palette).
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

**Arquivo: `menu_detalhes.png`**
### 3. Detalhes: cursor, botões e o título "PAUSA"
> Small pixel art UI details sheet for a 16-bit console menu on a flat solid magenta #FF00FF background. Canvas 1024x256 (4:1), every art pixel a crisp 4x4 block (256x64 real pixels), pieces separated by 8 real pixels of magenta: (1) one 8x8 cursor corner bracket in white and pink (it will be mirrored for the other corners); (2) a 10x10 round SNES-style controller button in blue with a white letter X, and another in green with a white letter Y; (3) the word PAUSA in bold blocky capital letters, 80x16 px, white, with a VHS color-split effect (a cyan copy shifted 2 px left and a magenta copy shifted 2 px right) and one thin horizontal glitch slice cut through it; (4) a small left arrow and a right arrow, 8x8, in magenta. Max 8 colors.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

Só se escolher o mockup B (2ª imagem: `revisao/menu/mockup_B_fita_vhs_3x.png`). **Arquivo: `menu_fundo_b.png`**
### 3b. Fundo de tela cheia (só se escolher o B)
> Full-screen pixel art background for a 16-bit console pause menu screen, canvas 1024x896 (8:7), every art pixel a crisp 4x4 block (256x224 real pixels). Exception to the magenta rule: this is a full-bleed screen, so no magenta. A night city skyline silhouette in deep navy and black with a few magenta and cyan neon signs, under faint horizontal scanlines, behind empty UI frames laid out like the second attached image: a tall panel on the left (92x128 px) with a portrait window and a thin vertical life gauge slot, six small cards in a 3x2 grid on the right (44x48 px each), a thin strip below the cards, a wide text box along the bottom, and a pill-shaped tab at the top right. A thick neon magenta line runs across the screen under the top 26 px. No text, no icons and no characters inside the frames. At most 90 colors, big flat areas, and repeated frame pieces so the image has few unique 8x8 tiles.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

## Combate (game design)

**Arquivo: `faisca_impacto.png`**
### 4. faísca de impacto

> Pixel art sprite sheet on a flat magenta (#FF00FF) background: 4 frames of a hit-impact spark, each frame 32x32 pixels, arranged in one horizontal row with 8 px gaps. Frame 1: small bright white star burst; frame 2: larger 6-point electric-blue star with white core; frame 3: broken ring of blue and cyan shards flying outward; frame 4: 3 tiny fading blue sparks. Use only white, two cyan/blue tones and a dark navy outline. No text, no character.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

**Arquivo: `icones_fraqueza.png`**
### 5. ícone de fraqueza e "tink" de golpe bloqueado

> Pixel art icons on a flat magenta (#FF00FF) background, each 16x16 pixels, in one row with 8 px gaps: (1) a bold yellow exclamation mark with a dark outline and a tiny white shine; (2) a small grey-and-white shield with a crack, meaning "blocked"; (3) a 3-frame white metallic "tink" spark (small cross, bigger cross, dot). No text.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

## Fases (level design)

**Arquivo: `brilho_porta.png`**
### 6. Brilho de porta secreta (sprite 16×16, 4 quadros)

```
A tiny 4-frame sprite strip for a 2D SNES action game: a subtle magical glint that appears on a secret door. Each frame is 16x16 pixels, laid out left to right with 8 px of empty space between frames, on a flat solid magenta (#FF00FF) background. Frame 1: a single bright pixel with a faint 1-pixel cross. Frame 2: a small four-point star, pale cyan-white center, soft blue tips. Frame 3: the star at its biggest (about 9 px across) with two tiny sparkle dots beside it. Frame 4: fading, only the center and two dots left. Colors: white, pale cyan, electric blue (the same energy blue as the hero's translucent punch). No text, no shadow, no ground.
STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
```

**Arquivo: `portao_escola.png`**
### 7. Portão secreto único da Escola (substitui o portão de x=880)

```
A single side gate of a Brazilian public school wall, seen perfectly from the front with no perspective, for a 2D side-scrolling SNES game. About 104 pixels tall at game scale, slightly wider than tall. Old green-painted iron bars, a rusty padlock hanging open, a small hand-painted sign above saying nothing readable (just scribbles), a child's chalk drawing of a star on the wall next to it, and a thin line of soft blue light leaking from the gap under the gate, as if something is hidden behind it. It must look clearly different from a normal plain gray school gate. Flat base at the bottom so it sits on a sidewalk. Isolated on a flat solid magenta (#FF00FF) background, no ground, no sky, no characters.
STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
```

**Arquivo: `bloco_rachado.png`**
### 8. Bloco rachado do Minecraft (quebra com o pisão)

```
Three Minecraft-style stone blocks for a 2D SNES game, each exactly square (16x16 pixels at game scale), seen perfectly from the front, laid out left to right with space between them on a flat solid magenta (#FF00FF) background. Block 1: gray cobblestone with a few dark cracks forming a lightning shape, a tiny glint of gold visible inside the biggest crack. Block 2: the same block badly cracked, pieces starting to separate. Block 3: a small pile of broken stone chunks and dust lying flat on the ground (8 px tall). No text, no characters, no background scene.
STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
```


## Roupas sem aura (a aura passa a ser feita pelo jogo)

**Arquivo: `db_poder.png`** (anexar `ref/f5/roupa_dragonball.jpg`)
### 9. Dragon Ball, pose de poder sem aura
> The same boy character from the attached sheet (big black curly afro, orange hoodie with dark blue hood, dark jeans, white sneakers), in exactly the same power-up pose as the rightmost figure of the bottom row: one fist raised high, the other fist clenched at the waist, shouting with a big grin. Draw the character ONLY: no aura, no flames, no glow, no energy, no sparks around him. Same size and scale as the other figures in the attached sheet (about 300 px tall from the top of the hair to the soles), full body, standing on an invisible ground line, centered on a flat solid magenta (#FF00FF) background with nothing else.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

**Arquivo: `ssj_poder.png`** (anexar `ref/f9/ssj_base.jpg`)
### 10. Loiro, pose de poder sem aura
> The same boy character from the attached sheet (spiky golden blond super-saiyan hair, orange hoodie with dark blue hood, dark jeans, white sneakers), in exactly the same power-up pose as the rightmost figure of the bottom row: one fist raised high, the other fist clenched at the waist, shouting with a big grin. Draw the character ONLY: no aura, no flames, no glow, no lightning, no sparks around him. Keep the hair spiky and golden but with clean edges, not burning. Same size and scale as the other figures in the attached sheet (about 300 px tall from the top of the hair to the soles), full body, standing on an invisible ground line, centered on a flat solid magenta (#FF00FF) background with nothing else.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.

**Arquivo: `ssj_dash.png`** (anexar `ref/f9/ssj_base.jpg`)
### 11. Loiro, soco em dash sem rastro de fogo
> The same boy character from the attached sheet (spiky golden blond super-saiyan hair, orange hoodie with dark blue hood, dark jeans, white sneakers), in exactly the same flying dash punch pose as the fourth figure of the bottom row: body leaning forward almost horizontal, one fist punching forward, legs trailing behind. Draw the character ONLY: no flame trail, no aura, no glow, no speed lines, no sparks. Same size and scale as the other figures in the attached sheet, full body, centered on a flat solid magenta (#FF00FF) background with nothing else.
> STYLE: detailed 16-bit pixel art in the style of a neo-noir action game like Katana Zero. Bold dark outlines, cel shading with 3 to 4 tones per color, crisp square pixels, no blur, no gradients, no anti-aliasing. Use the first attached image ONLY as a style and color reference. Do not copy its composition, background, characters or text.
