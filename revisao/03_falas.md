# Revisão 03: falas e caixas de diálogo (oHeroz SNES, v0.32.3)

Escopo lido: `tools/dialog.py` (fonte, `SCRIPT`, `SAY`, retratos), `tools/build_snes.py` (build_portraits, build_dialog, `say_pages*`, gen.h), `src/main.c` (`vbl_game`, `say`, `port_vsave`, `dlg_*`, `draw_portrait`, `pic_say*`, `msg_*`, todas as chamadas).
Nenhum arquivo do jogo foi alterado.
Prévia de todas as 61 páginas, renderizadas com o próprio `render_page`: `revisao/falas/todas_as_paginas.png`.

## Como as falas viram dados (resumo)

- `SCRIPT` (8 páginas da conversa do fim da fase 1) vira `dlg_pages` (2bpp). `SAY` com modo `'g'` vira `say_pages`, `say_pages2` e `say_pages3` (18 páginas cada, 1680 bytes por página, 45 de 54 vagas usadas). `SAY` com modo `'p'` vira `say_pages4` (4bpp, 3360 bytes por página).
- gen.h recebe `SAY_x` / `SAYP_x` (índices na ordem da lista), `say_port[]`, `sayp_port[]`, `dlg_port[]`, `dlg_dpose[]` e `dlg_vpose[]`. O nome `END1` aparece duas vezes, mas não colide (`SAY_END1` e `SAYP_END1`).
- Caixa `'g'` (dentro da fase): BG3 com a base trocada para 0x1000. Moldura nas linhas 1-7 do mapa. O texto (21x5 tiles = 168x40 px) fica em 0x1808-0x1BD0, que são as **linhas 8-11 da 2ª tabela de sprites**. O retrato vai para as colunas 6-11, linhas 0-5 da 1ª tabela, nos sprites 0-5 com a paleta OBJ 3.
- Caixa `'p'` (tela de imagem, Modo 3): BG2 4bpp em 0x7000. Moldura no tile 64, texto no 80, retrato no 192 (paleta 1, cores 16-31 que `DLG_PICS` deixa livres). As cores 0-3 também ficam reservadas. A caixa fica na linha 21 (embaixo).
- **Limites do texto:** `wrap` em 164 px, desenhado a partir de x=2 (sobra até 166 de 168). No máximo 3 linhas (`assert`). As linhas ficam em y=10/20/30; a descendente da 3ª termina em y=39, que é exatamente a altura da caixa. O nome não passa pelo `wrap`: se estourar, o build quebra com IndexError, o que pelo menos é barulhento. O maior nome hoje tem 124 px.
- **Caracteres da fonte:** `A-Z a-z 0-9 . , ! ? : - + '` e `à á â ã ç é ê í ó ô õ ú`.
  - **Não existem:** maiúsculas acentuadas (Á É Í Ó Ú Â Ê Ô Ã Õ Ç), `è ò ü`, aspas, parênteses, `/`, `;`, `%`, `&`.
  - Hoje nenhum texto usa caractere fora da fonte (conferido por script).
  - Uma maiúscula acentuada também não teria espaço: a linha 0 da célula fica colada na descendente do nome.

## 1. Tabela de cenas com fala

Posição: **T** = caixa no topo (fase), **B** = caixa embaixo (imagem). Os "ids" `S0`-`S7` são as páginas de `SCRIPT`.

| # | Onde (fase / momento) | Chamada (main.c) | Id | Quem / nome na caixa | Retrato | Texto | Pos. |
|---|---|---|---|---|---|---|---|
| 1 | F1 abertura: ET pega o pote | 5062 | SHOUT | Dante | D_ANGRY | Meu macarrããão!! | T |
| 1b | F1 abertura: fim do `intro_end` (Dante levanta) | 4999 → 5694 | SHOUT | Dante | D_ANGRY | Meu macarrããão!! (**2ª vez**, ver P2) | T |
| 1c | F1 recomeçada do início (abertura já vista) | 4875 | SHOUT | Dante | D_ANGRY | Meu macarrããão!! | T |
| 2 | F1 ET chega na arena | 2368 | BOSS1 | Dante | D_ANGRY | O ET quer briga! | T |
| 3 | F1 ET vencido | 2460 | AURA | (sem nome) | D_YAY | Passinho da vitória! | T |
| 4 | F1 chega o Sahur (antes de o avião aparecer) | 5881 | SAHUR | Sahur | SAHUR | Tung tung tung Sahur! | T |
| 5 | F1 oValtz aterrissa | 5936 | VALTZ | oValtz | V_TALK | Sai daqui, Sahur! | T |
| 6 | F1 nave-mãe começa a descer | 5999 | END1 (g) | Dante | D_CRY | O macarrão escapou! | T |
| 7 | F1 conversa final (8 páginas, PH_TALK) | 6035-6060 | S0 | oValtz | V_TALK | Vamos pra casa. | T |
| | | | S1 | Dante | D_ANGRY | Não! Primeiro preciso recuperar meu macarrão! | T |
| | | | S2 | (sem nome) | PHONE | TRIIIM! TRIIIM! | T |
| | | | S3 | Mãe | M_ANGRY | Vem pra casa já! | T |
| | | | S4 | Dante | D_CRY | Mas mãeee... | T |
| | | | S5 | Mãe | M_SMILE | Não acredito não, Charlene. Tá bom, então derrota logo esses Cuecas Duras... | T |
| | | | S6 | Mãe | M_HAPPY | ...e chega em casa antes do jantar. Te amo. | T |
| | | | S7 | oValtz | V_SWEAT | Então vou na frente ver se descubro algo, e a gente vai se falando. | T |
| 8 | Escola: 67 chega | 2582 (e 2368 se for o mesmo caminho) | BOSS2 | Dante | D_ANGRY | O 67 quer briga! | T |
| 9 | Escola: 67 vencido | 2456 / 2685 | WIN2 | (sem nome) | D_YAY | Você venceu o 67! | T |
| 10 | Praia: Bluey chega / vencido | 2785 / 2894 | BOSS3 / WIN3 | Dante / — | D_ANGRY / D_YAY | Bluey Exe apareceu! / Você venceu o Bluey Exe! | T |
| 11 | Shopping: Shin | 2941 / 3045 | BOSS4 / WIN4 | Dante / — | D_ANGRY / D_YAY | O Shin apareceu! / Você venceu o Shin! | T |
| 12 | Parque: T-Rex | 3103 / 3215 | BOSS5 / WIN5 | Dante / — | D_ANGRY / D_YAY | O T-Rex apareceu! / Você venceu o T-Rex! | T |
| 13 | Parque: início do triciclo | 4885 (say_req) | TRIKE | Dante | D_ANGRY | Fuja dos raptors! | T |
| 14 | Minecraft: Skibidi | 3270 / 3388 | BOSS6 / WIN6 | Dante / — | D_ANGRY / D_YAY | O Skibidi Gigante apareceu! / Você venceu o Skibidi! | T |
| 15 | Fases 2-6: pegou o prêmio do chefe | 5856 | OUT2..OUT6 | título "Nova roupa: X!" | D_YAY | L e R trocam a roupa. | T |
| 16 | Fases 2-6: baú (sala secreta/loja) | 3956 | BAU2..BAU6 | título "Novo poder: X!" | D_YAY | ver P7/P8 | T |
| 17 | Espaço: Sahur chega | 4228 | SAHUR | Sahur | SAHUR | Tung tung tung Sahur! | T |
| 18 | Espaço: derrubou o avião | 4376 | RAGE7 | Dante | D_YAY | O Bombardiro caiu! | T |
| 19 | Espaço: Sahur vencido | 4390 | WIN7 | — | D_YAY | Você venceu o Sahur! | T |
| 20 | Espaço: pegou o macarrão | 5836 | SHOUT | Dante | **D_ANGRY** | Meu macarrããão!! | T |
| 21 | Espaço: 2 s depois | 5856 | MAC | — | D_YAY | Recuperou o macarrão! | T |
| 22 | Pós-jogo (mãe/pai): prêmio | 5856 | VIT | — | **D_YAY (Dante)** | Vitória da família! | T |
| 23 | Final padrão: cozinha | 6878 | HOME1-3 | Dante, Dante, Mãe | D_YAY, D_CONF, M_WORRY | Voltei, mamãe! / Ué, cadê o papai? / Achei que ele estava com você! | B |
| 24 | Sequestro (arena do Espaço, kid_mode) | 5133 / 5138 | KID2 / KID3 | oValtz | V_SAD / V_SWEAT | Pelo visto cheguei tarde demais... / O que é isso?! | T |
| 25 | Sala NÃO ENTRE: porta-retrato (3 páginas) | 3931 | FOTO1-3 | —, Dante, Dante | D_CONF | Um porta-retrato da família... / Esse é o meu pai... / Por que ele tem um X no rosto? | T |
| 26 | Porta-retrato depois do Sahur, com todos os itens | 6896-6898 | DAD1-2 | oValtz | V_TALK | Nem adianta tentar me forçar... / Não vou gravar um vídeo pedindo socorro! | B |
| 27 | Matrix: chefes possuídos chegam | mesmas do 2, 8, 10-14, 17 | BOSSn / SAHUR | Dante | D_ANGRY | iguais às normais (ver P6) | T |
| 28 | Matrix: chefe possuído vencido | 5645 | SOMB1 | — | D_CONF | A sombra saiu dele! | T |
| 29 | Matrix: Sahur possuído vencido (sombra pula no pai) | 5660 | SOMB2 | — | D_SAD | A sombra pegou o papai! | T |
| 30 | Matrix: oValtz possuído chega | 5413 | VP1 | Dante | D_SAD | Pai?! Sou eu, o Dante! | T |
| 31 | Matrix: oValtz vencido | 5635 (5645 nunca chega a VP2) | VP2 | — | D_SAD | A sombra saiu do papai! | T |
| 32 | Matrix: Vírus surge | 5400 | VX1 | Dante | D_SAD | O Vírus da Matrix! | T |
| 33 | Matrix: último golpe, a vida enche | 5235 | VX3 | Dante | D_CRY | Não consigo... | T |
| 34 | Matrix: mãe chega | 5594 | MAE1 | Mãe | M_SHOCK | Sai do meu filho! | T |
| 35 | Matrix: chinelo acerta | 5611 | MAE2 | Mãe | M_SHOCK | Chinelada!!! | T |
| 36 | Matrix: Vírus desfeito | 5620 | MAE3 | — | D_YAY | O Vírus sumiu! | T |
| 37 | Final verdadeiro: abraço | 6981 | END1-3 (p) | Dante, oValtz, Mãe | D_YAY, V_CRY2, M_JOY | Paaaaai! / Você me salvou, filho! / Vamos pra casa. O jantar está esfriando! | B |

Sem caixa de fala, só legenda ou aviso, como diz a seção 9 do PROJETO: "DE VOLTA PARA CASA..." (6877), jantar (7008), créditos e itens pegos.

### Comparação com a história (PROJETO.md, seção 2)
- A sequência da fase 1, do Sahur, da cozinha, do sequestro, do porta-retrato, da fase final e do abraço está **completa e na ordem**.
- Desvios encontrados:
  - **Abertura:** o "Meu macarrããão!!" aparece **duas vezes**, e a primeira vem antes de o ET fugir. A história diz "o Dante levanta" e depois grita. Ver P2.
  - **Fim do Sahur:** são quatro caixas seguidas (Bombardiro caiu → Você venceu → Meu macarrããão!! → Recuperou o macarrão!), e o grito de alegria usa o retrato **bravo**. Ver P4.
  - **Fase final:** não há nenhuma fala do tipo "possuído". As caixas de chegada repetem "O 67 quer briga!". Antes, o aviso `msg_show` trocava para TXT_POSS ("Ele está possuído!"), mas esse mapeamento (main.c:791-797) ficou morto quando as chegadas viraram `say()`. Ver P6.
  - **Fase final:** "Sahur possuído, com o pai amarrado no fundo" não tem nenhuma fala do Dante sobre o pai amarrado. É opcional: por exemplo, "Pai! Aguenta aí que eu vou te soltar!", que dá 164 px e cabe numa linha.
  - **Pós-jogo com a mãe ou o pai:** todas as caixas dizem "Dante" e mostram o rosto do Dante (BOSSn, SHOUT, TRIKE, VIT, WIN...). Ver P11.

## 2. Texto

Nenhum erro grave de português. Nenhum caractere fora da fonte. Nenhuma linha passa de 164 px nem de 3 linhas: o build garante isso.

| Id | Problema | Sugestão (largura conferida) |
|---|---|---|
| S5 | Quebra ruim: "esses Cuecas / Duras...", com o nome próprio partido e "Duras..." sozinho na 3ª linha. | Fazer 3 páginas: "Não acredito não, Charlene..." (126 px) / "Tá bom, então derrota logo esses Cuecas Duras..." (quebra em "esses / Cuecas Duras...") / S6 igual. Sobe `DLG_N` para 9. O som do telefone continua no índice 2. |
| S7 | Vírgula antes de "e" sobrando ("algo, e a gente"); "falando." fica sozinho na 3ª linha. | "Então vou na frente ver se descubro algo e a gente vai se falando." Ainda fica em 3 linhas. Uma versão mais curta não teria sobra. |
| BAU2 | O título diz "farmar aura" e o texto diz "**formar** aura". O PROJETO usa "farmar". | "Segure Y parado para farmar aura." (158 px) |
| BAU3 | "ar." sozinho na 2ª linha. Não cita o toque duplo. | "Aperte A para o dash, até no ar." (147 px), ou "Toque duas vezes para a frente também dá dash." como 2ª frase |
| BAU2-6 | Os botões estão **fixos** (Y, A, B, baixo + Y), mas existem 3 esquemas (`remap`, main.c:6331). No esquema 1, por exemplo, o dash é Y e o pulo é A, e o texto fica errado. | Gerar 3 variantes ou usar um texto neutro ("o botão de pulo"). Ver P8. |
| FOTO1 | Sem nome, mas com o rosto do Dante; FOTO2 e FOTO3 têm o nome "Dante". | Pôr "Dante" também, ou deixar as três sem nome. |
| BOSS1-6 | Estilo misturado: "quer briga!" (ET, 67) e "apareceu!" (os outros). "Bluey Exe apareceu!" sem artigo, os outros com "O". | Padronizar, por exemplo "O Bluey Exe quer briga!" |
| MAE1/MAE2 | M_SHOCK (assustada) em "Sai do meu filho!" e "Chinelada!!!". | M_ANGRY combina mais. |
| KID3 | V_SWEAT (gota de constrangimento) em "O que é isso?!". | V_SAD ou V_CRY (assustado). |
| créditos | "Agradeço a você ter **chego** até aqui" (`fin_txt`, main.c:6983). O correto é "chegado", mas o texto é do autor, citado no PROJETO. | Manter, se for de propósito. |

As páginas sem nome (AURA, WIN*, MAC, VIT, MAE3, SOMB*, VP2) começam em y=10 e deixam a linha do nome vazia. É só cosmético; dá para subir o texto 10 px quando `name == ''`.

## 3. Efeitos colaterais da caixa `'g'` (VRAM, paletas, HUD)

O que `say()` (main.c:4109-4180) faz:
- **Antes de abrir:** esconde `S_SHIP` e `S_PLANE` e chama `port_vsave` (12 VBlanks).
- **Ao abrir:** zera o tile 0 da 2ª tabela (`vram_fill(VR_OBJ2,0,16)`, linha 660), que é o tile `T_ET` do canto do chefe. Escreve a moldura e o texto nas linhas 8-11 da 2ª tabela e o retrato nas colunas 6-11 / linhas 0-5 da 1ª, com a paleta 3.
- **Ao fechar:**
  - devolve as linhas 0-5 (colunas 0-7) e 8-11 da 2ª tabela a partir de `s_obj2`, as paletas 2 e 3 a partir de `s_objpal` e `port_save`;
  - força `et_cur = 0xFFFF` e chama `etpal_fix`;
  - liga o totem se houver checkpoint;
  - chama `draw_hud` e zera `padn`.

O que volta certo:
- o avião da fase 1 (redesenhado todo quadro em 6136);
- a nave-mãe (o `ship_pend` da linha 5994 é processado dentro do `port_vsave`, então é salvo e devolvido);
- a sombra quando usa `S_SHIP`;
- o oValtz (2ª tabela, colunas 8-15, que não são tocadas);
- o chefe (é reenviado; o Bluey com raiva, o Sahur a pé e o Vírus têm a paleta refeita);
- o HUD e o prêmio da roupa (foi salvo pelo `port_vsave`).

O que dá errado:

| Grav. | Onde | Problema | Correção sugerida |
|---|---|---|---|
| **Média** | main.c:658-664 + 761-767 | Com a base do BG3 em 0x1000, só as linhas 0-9 do mapa viram caixa. As **barras de vida, energia e chefe** (colunas 2, 3 e 29, linhas 5-22, `HUD_COL_ROW` 5) continuam no mapa com os tiles `HUD_VBAR` 17-21. Com a base nova, esses tiles leem dados de sprite da 2ª tabela (0x1088...). Abaixo da caixa (linha 10 em diante) as barras devem aparecer como **lixo** enquanto a caixa está aberta. Com 16 de vida, a barra vai até a linha 14. | Ao abrir, zerar `hcol` nas linhas ≥ 10, ou mandar `dlgmap` com 24 linhas (todas `DLG_BLANK`, mais as 3 colunas). O `draw_hud` do fechamento já redesenha tudo. Conferir no emulador. |
| **Média** | main.c:5594, 5611, 5620 (`fin_win`); 5623 | A **mãe** (`S_MOM` 104-107, `fx64_draw` com os tiles 6/10/70/74 = colunas 6-13, linhas 0-7 da 1ª tabela) fica na tela durante MAE1, MAE2 e MAE3. O retrato ocupa esses tiles, então a mãe aparece **com pedaços do retrato** nas cores da paleta 1. É o clímax do jogo. | Em `say()`, esconder `S_MOM..+3`, `S_SLIP` e `sh_spr..+3`; eles são redesenhados no quadro seguinte. |
| **Média** | main.c:3270/3388 (Skibidi), 5400/5235/5594/5611 (Vírus) | Os chefes de 96x96 (`b96`, fase 6) usam as linhas 0-11 da 2ª tabela (main.c:710-716). As linhas 8-11 viram texto, então **o terço de baixo do Skibidi ou do Vírus fica com lixo** durante BOSS6, WIN6, VX1, VX3, MAE1 e MAE2. Depois de fechar, ficam 3 VBlanks de quadro errado até o reenvio. | `hide_sk()` ou `hide_et()` em `say()` quando `cur_stage == 6` ou `b96`. O `et_draw` do laço desenha de novo. |
| Baixa-média | main.c:5834-5836 + 5853 | Fim do Sahur: `say(SAY_SHOUT)` é chamado no mesmo quadro em que `award_st = 2`, antes do `spr_hide(S_AWARD)`. O prêmio 32x32 (tile 6, paleta 7) continua na OAM e mostra **o canto do retrato** nas cores erradas ao lado do Dante. | `spr_hide(S_AWARD)` antes do `say`, ou dentro de `say()`. |
| Baixa-média | main.c:672 (paleta 3) | O retrato troca a **paleta OBJ 3**, que também é usada por baú (`S_CHEST`), explosões (`S_BOOM`, muitas vezes criadas logo antes do `say`), poofs, flechas, itens, pote de lámen e totem. Durante a caixa, esses sprites aparecem com as cores do retrato. Isso acontece com certeza em toda caixa de baú (o baú fica na tela) e em "O macarrão escapou!" (o pote do disco). | Esconder `S_CHEST`, `S_BOOM`, `S_LAMEN` e `S_FLAG..+2` em `say()`, ou reservar outra paleta opaca para o retrato. |
| Baixa | fase 6 da Matrix: main.c:5639 (`sh_spr = S_VALTZ`) | Na sombra do Skibidi possuído, SOMB1 não esconde `S_VALTZ` e a sombra mostra pedaços do retrato. | Mesmo conserto (esconder `sh_spr..+3`). |
| Baixa | main.c:971-972, 1950, 6138 | Projéteis com tiles nas colunas 6-11 (`S_FX` socos de energia, `S_BIGFIST`, bolas e gatos do Treinador 63-66) mostram o retrato se estiverem no ar quando a caixa abre. O caso mais provável é o golpe que mata o chefe e abre o WINn. | Esconder `S_FX`, `S_BIGFIST` e 63-66 em `say()`. |
| Baixa | main.c:4174 (e 3833, 4823) | `totem_pend = (checkpoint != 0)` em todas as fases menos a 8. Mas `draw_totem` (3755) só existe nas fases 1-2. Nas fases 3-7, as linhas 10-15 / colunas 12-15 da 2ª tabela são o 2º quadro do inimigo 64x64 (tubarão, raptor etc., build_snes.py:1592, 1620, 1641, 1666, 1701). Depois de qualquer caixa na arena (checkpoint = 2, main.c:5756), o totem aceso é escrito por cima desse inimigo. Hoje fica invisível porque não há esses inimigos na arena, mas é uma armadilha. | `if (cur_stage >= 3) totem_pend = 0;` nas três linhas. |
| Baixa | main.c:660 | O tile 0 da 2ª tabela (canto do quadro do chefe, `T_ET`) fica apagado enquanto a caixa está aberta. Na maioria dos quadros é transparente. | Aceitável; ou usar outro tile vazio. |
| Baixa | inimigos nas linhas 8-11 da 2ª tabela | O PROJETO diz que esses objetos "somem", mas o código esconde só o avião e a nave. Tartaruga (fase 2), inimigos 64x64 (fases 3-7), raio e ponta do tentáculo (`T8_TIP`) **não somem**: aparecem com lixo de texto se estiverem na tela. Na prática quase todas as caixas são na arena, então o risco é baixo. | Corrigir a frase do PROJETO e, se quiser, esconder `S_ENEMY..`, os tubarões 67-74 e `S_PT` em `say()`. |
| Baixa | main.c:4095-4107 | `port_vsave` lê 1 meia-linha por VBlank (12 VBlanks). Se um upload pendente cair no meio (por exemplo `fx_pend` atrasado por um `objr_pend`), a cópia sai com metade antiga e metade nova, e o fechamento devolve algo "rasgado". Não vi um caso concreto. | Esperar os `*_pend` zerarem antes de ler. |
| Baixa | main.c:4116-4125 vs 768 | O `msg_hide` só é aplicado 3 VBlanks depois da troca de base, porque `dlg_pend` sai antes do `msg_pending`. Se houver um aviso aberto, ele pisca com lixo por 3 quadros. | Chamar `msg_hide()` antes do `port_vsave`. |
| Baixa | main.c:4148-4176 | O HUD some por cerca de 18 quadros depois de fechar (mapa zerado, `draw_hud` só no final). | Aceitável; ou chamar `draw_hud()` antes das restaurações. |
| Info | main.c:5645 | `say((cur_stage == 8) ? SAY_VP2 : SAY_SOMB1)`: o ramo VP2 é código morto, porque a fase 8 sai pela linha 5627. | Simplificar. |
| Info | main.c:4025 | O comentário fala em "paleta 7", mas o código usa a 3. | Corrigir o comentário. |

A conversa da fase 1 (PH_TALK) usa outro caminho: retrato na 2ª tabela (tile `T_ET + 1`) e paleta 2. O ET e o avião já saíram, o oValtz (colunas 8-15) não é tocado e o HUD volta em `PH_EXIT` (6067). Está OK.

As telas `'p'` (Modo 3) não têm efeito colateral: as cores 0-3 e 16-31 são reservadas no build (build_snes.py:1305-1318). Um limite a lembrar: `say_pages4` comporta no máximo **9 páginas `'p'`** (9 × 3360 = 30 240 bytes; 10 passa de 32 KB). Hoje são 8.

## 4. Controle

- Todas as caixas passam com **A, B, Y ou START**:
  - `say` (4136): `padsDown` cru;
  - PH_TALK (6049): o `remap` só troca A, B e Y entre si;
  - `pic_say_run` (6854): via `tm_frame`.
- Todas têm trava contra pular sem querer: `dlg_t > 40`, `dlg_t > 30` e `t > 40`.
- O botão que fecha **não vaza** como toque novo:
  - `say()` termina com `padn = 0` e gasta cerca de 18 VBlanks restaurando, então o `padsDown` do quadro seguinte já não tem o toque;
  - o `pause_ok` não vale em PH_TALK;
  - PH_EXIT não chama `player_update`;
  - nas telas de imagem, a próxima tela lê um `padsDown` novo.
  - Nenhum caminho deixa Y fechar e socar, nem B fechar e pular.

| Grav. | Onde | Problema | Correção |
|---|---|---|---|
| Baixa-média | main.c:1540-1555, 1623-1725 (`p_charge`, `M_AURA`) | Se o jogador estava **segurando Y** (carregando ou farmando aura) quando a caixa abriu, ele solta o Y para fechar. No 1º quadro depois, `!(pad & KEY_Y) && p_charge` dispara `fire_charge()`: **sai um soco carregado sozinho**. É comum nas chegadas de chefe e no baú. | No fim de `say()`: `p_charge = 0; if (p_mode == M_AURA) p_mode = M_NORMAL;` |
| Baixa | main.c:4999 | Pular a abertura com START funciona, mas o "Meu macarrããão!!" ainda aparece (ver P2). | — |

## Lista de problemas (prioridade)

| # | Grav. | Arquivo:linha | Problema | Correção |
|---|---|---|---|---|
| P1 | Média | main.c:658-664 | Barras do HUD com lixo abaixo da caixa (base do BG3 trocada). | Apagar as colunas das barras nas linhas ≥ 10 ao abrir. |
| P2 | Média | main.c:5062 + 4999 | "Meu macarrããão!!" duas vezes na abertura. | Em `intro_end`, só pedir `say_req` se `in_st < 7` (pulou com START), ou tirar a da linha 5062 e deixar só a do Dante levantando, que segue a ordem da história. |
| P3 | Média | main.c:5594-5623 | A mãe fica com pedaços do retrato durante MAE1, MAE2 e MAE3. | Esconder `S_MOM..+3` (e `sh_spr`, `S_SLIP`) em `say()`. |
| P4 | Média | main.c:3270/3388/5235/5400/5594/5611 | Terço de baixo do Skibidi ou do Vírus com texto durante a caixa. | Esconder o chefe 96x96 em `say()`. |
| P5 | Baixa-média | main.c:5836 + dialog.py:245 | Fim do Sahur: SHOUT com retrato **bravo** num momento feliz; 4 caixas seguidas; o prêmio aparece com o retrato. | Criar `SHOUT2` com D_YAY, ou só usar MAC ("Recuperei meu macarrão!", 109 px, com nome Dante); `spr_hide(S_AWARD)` antes. |
| P6 | Baixa-média | main.c:791-797, 2368... | A fase final não diz "possuído" (TXT_POSS ficou morto). | Criar `SAY_POSSn` ("O 67 está possuído!", 86 px; "O Skibidi Gigante está possuído!", 139 px) e escolher por `fin_on`. |
| P7 | Baixa | dialog.py:285-286 | "formar aura"; "até no / ar.". | Ver a tabela da seção 2. |
| P8 | Baixa-média | dialog.py:285-289 + main.c:6331 | Botões fixos nas caixas de baú, errados nos esquemas 1 e 2. | Gerar `BAUn` × 3 esquemas (15 páginas: passa das 54 vagas, então abrir `say_pages4b`) ou usar um texto neutro. |
| P9 | Baixa-média | main.c:4109-4180 | Soco carregado sai sozinho depois de fechar a caixa segurando Y. | Zerar `p_charge` e sair de `M_AURA`. |
| P10 | Baixa-média | main.c:672 | A paleta 3 do retrato recolore baú, explosões e lámen. | Esconder esses sprites durante a caixa. |
| P11 | Baixa | dialog.py:245-289 | No pós-jogo com a mãe ou o pai, as caixas mostram nome e rosto do Dante. | Variantes por `chr`, ou caixa sem nome com o retrato de quem joga (M_HAPPY / V_TALK). |
| P12 | Baixa | dialog.py:203-207 | Quebras S5 e S7. | Ver a tabela da seção 2. |
| P13 | Baixa | main.c:4174/3833/4823 | Totem escrito por cima do inimigo nas fases 3-7. | `cur_stage >= 3` → `totem_pend = 0`. |
| P14 | Baixa | main.c:5639, 971, 6138 | Sombra (fase 6), socos e bolas mostram o retrato. | Esconder em `say()`. |
| P15 | Baixa | dialog.py:252, 280, 248 | FOTO1 sem nome; MAE1/MAE2 com M_SHOCK; KID3 com V_SWEAT. | Ajustar retratos e nomes. |
| P16 | Info | PROJETO.md §11 | "o avião do Sahur e outros objetos somem": só o avião e a nave somem; o resto mostra lixo. | Corrigir o texto. |

Um conserto central resolve P3, P4, P10 e P14 de uma vez. No começo de `say()`, depois de `port_vsave`, esconder todos os sprites que usam as colunas 6-11 da 1ª tabela, as linhas 8-11 da 2ª ou a paleta 3: `S_FX`, `S_BIGFIST`, `S_AWARD`, 63-66, `S_MOM..+3`, `S_SLIP`, `sh_spr..+3`, `S_CHEST`, `S_BOOM`, `S_LAMEN`, `S_FLAG..+2`, mais o chefe quando `b96` ou `cur_stage == 6`. Todos esses são redesenhados pelo laço no quadro seguinte ao fechamento.

## Resumo (10 linhas)

1. São 61 páginas de fala: 8 da conversa da fase 1, 45 na fase (caixa no topo) e 8 em telas de imagem (caixa embaixo). Todas foram mapeadas até a chamada em main.c.
2. A ordem da história do PROJETO está coberta de ponta a ponta. Faltam só um "possuído" na fase final (regressão do TXT_POSS) e, se quiser, uma fala sobre o pai amarrado.
3. A abertura mostra "Meu macarrããão!!" duas vezes (main.c:5062 e 4999).
4. Português sem erros graves. Inconsistência "farmar/formar aura"; "ar." e "Cuecas / Duras" com quebra ruim; botões fixos que ficam errados nos esquemas 1 e 2.
5. A fonte cobre todos os textos atuais. Não tem maiúsculas acentuadas nem aspas e parênteses. Nenhuma linha estoura 164 px ou 3 linhas (o build garante).
6. Efeito mais provável: as barras do HUD viram lixo abaixo da caixa, porque a base do BG3 muda e só as linhas 0-9 do mapa são cobertas.
7. A mãe (MAE1-3), o Skibidi e o Vírus (96x96) ficam com pedaços do retrato ou do texto enquanto a caixa está aberta. O prêmio do Sahur e a paleta 3 (baú, explosões) também.
8. Tudo volta certo depois de fechar: chefe, paletas, nave, avião, oValtz e HUD. A única escrita errada que fica é a do totem nas fases 3-7, hoje invisível.
9. Controle: todas as caixas fecham com A, B, Y ou START, com trava de tempo, e nenhum toque vaza. Exceção: segurar Y ao abrir faz sair um soco carregado sozinho depois de fechar.
10. Conserto mais barato: um bloco de `spr_hide` e `p_charge = 0` dentro de `say()`, mais limpar as colunas das barras ao abrir. Corrige uns 70% da lista.
