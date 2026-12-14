# 15 — Código, história e falas (rodada 2, depois da v0.33)

ROM candidata: `oheroz-claude-code/oheroz_v0.34_candidata.sfc`. O último `build.sh assets` completo passou sem erro e já inclui as mudanças do agente de cenários.
Prints em `revisao/rodada2/codigo/`. Roteiros novos em `revisao/teste/`: `t15.py` (utilitários e atalho para as arenas), `s15_*.py`. A ROM dos testes fica em `teste/rom_15/`.
Cópias de antes: `scratchpad/bak/` (main.c, dialog.py, menu_assets.py).
Nada dos relatórios 08 a 13 foi desfeito: `win_say`, o fluxo do porta-retrato, `fx_*`, `say_hide`, `et_inval` e a aura continuam iguais. As linhas novas seguem as regras do 816-tcc.

**Mudança fora dos meus arquivos:** `hdr.asm:13`, `.ROMBANKS` de 112 para **116**. Com a arte nova, o link falhava com "No room for section .rodata_g116". O limite combinado é ~124 bancos. A ROM agora tem 3,8 MB.

---

## 1. Fase 1: o que aparece embaixo dos pés (ET, oValtz e outros)
- **Causa:** a cópia do quadro do chefe e do oValtz por DMA no VBlank era grande demais: 1536 bytes no ET e no 67, 2048 no oValtz, no Bluey e no Shin. A última linha de tiles (os pés) passava do fim do VBlank e se perdia, e ficavam ali os pés do quadro anterior.
  - Conferi lendo a VRAM no emulador (`s15_vram.py`): a linha 7 do oValtz era diferente da ROM e, depois da correção, ficou igual.
- **Mudança:** essas cópias agora vão em duas metades, com o quadro guardado na 1ª metade (`et_upf`, `vz_upf`).
  - `main.c:893-915` (chefe) e `:918-925` (oValtz).
  - `main.c:719`: o upload dos efeitos (faísca e "!") passa a ocupar o VBlank inteiro.
- **Teste:** `s15_f1.py` + `s15_f1c.py`. Prints `zoom_f1.png` (antes: os pés do oValtz soltos no chão) e `zoom_f1_depois.png` (inteiro); `vram_valtz.png`.
- **Pendência (arte, não código):** o quadro do ET caído tem, na própria ROM (`gfx/et.bin`), pedacinhos laranja embaixo do capacete (`vram_et.png`: VRAM e ROM iguais). Quem cuida dos recortes precisa limpar esse quadro.

## 2. Aranha reaparece do outro lado ao apanhar
- **Causa:** a aranha pula para fora da área por onde ela anda. Ao tomar o golpe, o empurrão prendia a posição na borda dessa área (`if (ex < lo) ex = lo`), e ela "teleportava" para a ponta oposta.
- **Mudança:** `main.c:2362-2363`. Fora da área, a aranha não é mais puxada para a borda.
- **Teste:** `s15_aranha2.py` (aranha em x=470, área 520-620, empurrada para a esquerda).
  - Antes: x vai para 520.
  - Agora: continua em 470.

## 3. Bluey Exe debaixo da areia
- **Causa:** a mesma do item 1. Os pés do quadro anterior (brancos) ficavam por baixo do quadro de cavar e do montinho.
- **Teste:** `s15_bluey.py`. Prints `folha_bluey_cava_antes.png` (pés brancos sobrando) e `folha_bluey_cava.png` (limpo).

## 4. Triciclo: aura só com o poder do 67
- **Mudança:** `main.c:3762`. Sem `aura_unlocked`, o Y e o X não disparam o canhão: o jogador só pula e desvia.
- **Teste:** `s15_triciclo.py`.
  - Baú da Escola fechado: 0 quadros com tiro.
  - Baú aberto: 221 quadros com tiro.

## 5. Menu: cards das roupas na lista
- **Mudança:** `tools/menu_assets.py:141` (`card16`) e `:704`.
  - A lista agora usa o **card inteiro do HUD** (moldura e rosto, 32x32), reduzido para 16x16 na paleta de cada roupa. Antes era um recorte do rosto.
  - Não coube em 32x32: os itens da lista ficam a 16 px um do outro.
- **Teste:** `s15_menu.py`. Print `menu_roupas_zoom.png`.

## 6. "!" da fraqueza e tink em todos os chefes
- **Causa:** o "!" era criado em todos os chefes. Mas, com o chefe encostado na parede (o mais comum), ele ficava embaixo das barras de vida do HUD (BG3 de prioridade alta cobre os sprites). Por isso parecia que só alguns chefes tinham.
- **Mudança:** `main.c:3925`. O "!" e o escudo ficam sempre entre x=36 e x=212 da tela.
- **Teste:** `s15_excl.py` (cada chefe com a roupa da fraqueza).
  - "!" apareceu em 505 quadros no 67, 519 no Bluey, 412 no Shin, 258 no T-Rex e 378 no Skibidi.
  - Tink apareceu em 67, Bluey, Shin, T-Rex e Sahur.
  - Print `folha_excl.png`.
- **Pendências:**
  - O Skibidi não deu tink no teste: o especial dele (a tampa) não pegou nenhum golpe nesse teste.
  - Sahur e oValtz não têm fraqueza, então não têm "!".
  - A faísca no ponto do impacto não foi movida e ainda pode ficar embaixo da barra.

## 7. Porta-retrato visto antes do Sahur
- **Mudança:**
  - `ph_seen` (`main.c:235`, zerada em `main()`) é marcada em `photo_update` (`:4359`).
  - No laço do mapa (`:8304`), depois de créditos e casa: se `ph_seen`, a fase final ainda não liberada e todos os itens, roda `kidnap_scene()` + `dad_message()` e faz `fin_unl = 1`.
  - Se o jogador não viu o porta-retrato, nada muda.
- **Teste:** `s15_fluxo.py viu` e `s15_fluxo.py nao`.
  - viu: `ph_seen 1` → Sahur → créditos → casa → sequestro começa → `fin_unl 1`.
  - nao: créditos → casa → mapa, `fin_unl 0`, sem sequestro.
  - Prints `folha_fluxo_viu.png` e `folha_fluxo_nao.png`.

## 8. Matrix: falas do Dante
- **(a)** Na 1ª chegada (área 26), duas páginas: FIN1 "O que aconteceu? Está tudo quebrado?" (D_CONF) e FIN2 "Os inimigos estão diferentes... parecem possuídos por algo." (D_SAD).
  - Só aparece uma vez por sessão (`fin_hi`) e não aparece com a mãe nem com o pai.
  - `main.c:5431`. O `say_req` ganhou `say_rn` (número de páginas).
- **(b)** No 67 possuído, as falas vêm só depois de a sombra sair e fugir (timer 276, depois do `sombra_off`): SOMB1 "O que é isso? Que sombra é essa?" (D_CONF) e SOMB1B "Ela fugiu! Vou atrás dela." (D_ANGRY).
  - `main.c:6269`. A fala antiga do timer 85 saiu. SOMB1 saiu de `say_noname`.
  - Os outros chefes continuam sem fala.
- Falas: `tools/dialog.py:284-287`.
- **Teste:** `s15_matrix.py`. Print `folha_matrix.png`, 1ª linha.

## 9. Pai possuído na mesma sala
- **Mudança:** `fin_room_swap()` (`main.c:6129`), chamada no timer 280 depois do Sahur possuído (`:6270`).
  - Sem correr até o fim e sem apagar a tela inteira.
  - Só o fundo (paletas 4-7 do BG2) escurece aos poucos, como se a luz caísse. Nesse escuro entra a sala vazia (a cadeira sem o pai) e o fundo acende de novo.
  - O pai pula da cadeira para a arena e a luta começa ("Pai?! Sou eu, o Dante!").
  - `checkpoint = 2`: morrer recomeça na sala vazia.
- **Teste:** `s15_matrix.py`. A troca acontece com o Dante parado (px 1760). Depois vêm a luta, o Vírus e o fim (`fin_end 1`). Prints em `folha_matrix.png`, linhas 2-3.
- **Pendência:** o escurecimento do fundo dura cerca de 0,6 s, e o jogo fica parado nesse tempo. Isso é de propósito, mas não foi visto pelo autor.

## 10. Vírus, 2ª derrota
- **Mudança:** "Não consigo..." saiu de `fin_hit` (`:5776`) e foi para `fin_win`, no timer 56 (`:6194`), quando a vida do Vírus já encheu (48/48). A fala da mãe continua no timer 80.
- **Teste:** `s15_matrix.py`. Log: VX3 com `et_hp 48`, MAE1 logo depois. Print `folha_matrix.png`, últimos dois quadros.

## Extra (coordenador): Shin e T-Rex caídos; sala do baú da Escola
- **Shin e T-Rex:**
  - A causa principal era a do item 1: a última linha do quadro se perdia.
  - Além disso, ao fechar a caixa "Você venceu", o `say()` devolvia a folha fixa por cima do chefe por um quadro. Agora o `say_etback()` (`main.c:4602`, chamado em `:4680`) devolve o quadro atual do chefe.
  - Teste: `s15_morte.py 4 5`. Prints `morte_chefe4.png` e `morte_chefe5.png`: o chefe caído aparece inteiro antes e depois da caixa.
- **Sala do baú da Escola:** o BG2 continua ligado na sala (`main.c:4284`). As bordas dos props não ficam mais pretas.
  - Atenção: atrás da sala agora aparece o céu da rua (print `sala_bau_escola_bg2.png`), não mais o preto. Se o autor quiser a sala escura, basta voltar a linha e trocar a cor 0 da paleta.

## Pendências gerais
1. Testado só no snes9x (libretro).
2. As cópias em duas metades podem mostrar, por um único campo de vídeo (1/60 s), meio quadro novo e meio antigo. O Skibidi, o Vírus e o Bombardiro já funcionavam assim.
3. Os save states antigos não valem para esta ROM. Os novos `st15_*` só valem para `teste/rom_15/`.
