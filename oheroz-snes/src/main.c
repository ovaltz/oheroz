/*
 * oHeroz - prototipo para Super Nintendo
 * Compilar com PVSnesLib (ver README).
 *
 * Controles:  <- ->  andar | B pular | Y soco (Y Y Y combo; segurar: carregado/aura depois do 67) | X passinho | A dash | START pausa
 */
#include <snes.h>
#include "gen.h"
#include "../res/soundbank.h"
#include "../res/sfx_ids.h"

extern char SOUNDBANK__0, SOUNDBANK__1, SOUNDBANK__2, SOUNDBANK__3;

extern void dmaCopyVramCol(u8 *source, u16 address, u16 size);

/* ---------------------------------------------- memoria de video (palavras) */
#define AREA_QUADRA 5          /* area da arena do 67 (Escola: 2 rua, 3 patio, 4 corredor, 5 quadra) */
#define AREA_PRAIA  6          /* Praia: 6 calcadao, 7 areia com agua, 8 arena na areia, 9 loja de pranchas (sala secreta) */
#define AREA_PARENA 8
#define AREA_LOJA   9
#define AREA_SHOP   10         /* Shopping: 10 corredor das lojas, 11 praca de alimentacao, 12 arena do Shin, 13 deposito secreto */
#define AREA_SARENA 12
#define AREA_SLOJA  13
#define SDOOR_X     600        /* porta "Black Friday" na area 10 */
#define HP_SHIN     40
u16 is_loja(u16 a);
#define IS_LOJA(a)  is_loja(a)
#define AREA_PARK   14         /* Parque: 14 entrada, 15 trilha do triciclo, 16 arena do T-Rex, 17 tenda secreta */
#define AREA_TRIKE  15
#define AREA_KARENA 16
#define AREA_KLOJA  17
#define TENDA_X     1240
#define HP_TREX     44
#define AREA_MINE   18         /* Minecraft: 18 superficie, 19 caverna com lava, 20 arena do Skibidi, 21 mina secreta */
#define AREA_MARENA 20
#define AREA_MLOJA  21
#define MINA_X      1180
#define HP_SKIBIDI  48
#define AREA_SPACE  22         /* Espaco: 22 superficie da lua, 23 dentro da base, 24 arena do Sahur, 25 sala "NAO ENTRE" */
#define AREA_BASE   23
#define AREA_EARENA 24
#define AREA_ELOJA  25
#define NAOENTRE_X  1180
#define HP_SAHUR    60         /* por barra (aviao e a pe) */
#define AREA_FIN    26         /* fase final (matrix): 26-30 caminhadas com os chefes possuidos (67, Bluey, Shin, T-Rex, Skibidi) */
#define AREA_FSEQ   31         /* sala do sequestro: Sahur possuido */
#define AREA_FVAZ   32         /* sala vazia: oValtz possuido */
#define AREA_FVIR   33         /* o pai caido: o Virus */
#define HP_VP       56         /* uma barra so (pedido 18/10 19h15) */
#define HP_VX       48         /* por barra (preta e vermelha) */
#define LOJA_X      360        /* porta da loja "Aluga-se prancha" na area 6 */
#define HP_BLUEY    28         /* por barra (sao 2) */
#define BOSS_DMG    4          /* dano do chefe no Dante */
#define VR_OBJ     0x0000      /* duas tabelas: 0x0000 e 0x1000 */
#define VR_OBJ2    0x1000
#define VR_HUD     0x2000      /* fonte 2bpp do HUD, nos primeiros 32 tiles do BG1 */
#define VR_BG1     0x2000
#define VR_BG1DAT  0x2200
#define VR_BG2     s_bg2base
#define VR_BG2DAT  (0x7000 - (s_szbg2 >> 1))
#define VR_BG1MAP  0x7000
#define VR_BG2MAP  0x7800
#define VR_HUDMAP  0x7C00
#define SCROLL_Y   0xFFFF

/* --------------------------------------------------------- lista de sprites */
#define S_ICON     0      /* icone da roupa no HUD */
#define S_ITEM     1      /* ate 4 itens de vida soltos pelos inimigos */
#define N_ITEMS    4
#define S_FX       6
#define S_DANTE    7      /* 6 sprites: 32x32 + cinco 16x16 = quadro 48x48 */
#define S_GHOST    13     /* copia translucida (dash e aura) */
#define S_ENEMY    19
#define S_UFO      23
#define S_LAMEN    25
#define S_ET       26     /* 6 sprites: quadro 64x48 */
#define S_PLANE    32     /* 6 sprites: aviao 96x64 */
#define S_RAY      38
#define S_BIGFIST  39
#define S_BOOM     40
#define S_VALTZ    41     /* 4 sprites: oValtz 64x64 */
#define S_SHIP     45     /* 8 sprites: nave-mae 128x64 (metade espelhada) */
#define S_PORT     S_ET   /* retrato da conversa usa os sprites do ET */
#define T_PORT     (T_ET + 1)
#define T_SHIP     6      /* nave usa o lugar dos socos de energia (cols 6-13, linhas 0-7) */
#define DLG_BLANK  256    /* BG3 com base 0x1000: tiles 2bpp a partir de 0x1800 */
#define DLG_PAGE   257
#define DLG_BOX    368
#define DLG_ROW    1
#define MAX_VIS    4

#define PAL_DANTE  0
#define PAL_ENEMY  1      /* minions e aviao */
#define PAL_ET     2      /* ET e disco voador */
#define PAL_FX     3
#define PAL_UFO    2
#define PAL_FOOD   3
#define PAL_GHOST  5      /* paletas 4-7 ficam translucidas (color math) */
#define PAL_ENERGY 6

/* ------------------------------------- fisica: 1/16 de pixel por quadro */
#define WALK_V    32
#define DASH_V    80
#define DASH_LEN  12
#define JUMP_V    124
#define JUMP_CUT  40
#define GRAV      6
#define MAX_FALL  112
#define KNOCK_V   40

#define HB_L 9
#define HB_R 22
#define HB_T 12
#define FEET 48

#define CH_HOLD   14     /* segurando Y por mais que isso: comeca a farmar aura */
#define CH_MED    15     /* meio segundo: soco medio (13: era 30 = 1 s, o laco roda a 30 quadros/s) */
#define CH_BIG    45     /* um segundo e meio: soco grande (13: era 90 = 3 s) */
#define AURA_FULL 90     /* 3 s parado farmando: resistencia da aura (continua igual) */
#define DANCE_UNIT 7     /* quadros por "tempo" do passinho */
#define STUN_LEN  28
#define START_HP  16     /* pontos de vida (2 por tile da barra); baus aumentam */
#define HP_CAP    28
#define POW_MAX   16     /* barra de poder: soco medio gasta 2, grande gasta 4 */
#define START_LIVES 3
#define CP_MID_X  760    /* checkpoint do meio da fase */
#define MSG_OFF   0xFFFF
#define MSG_ROW   11     /* aviso no meio da tela */
#define S_FLAG    53     /* totem do checkpoint (3 sprites) */
#define IT_CHOC   0
#define IT_SHAKE  1
#define IT_GUAR   2
#define IT_CUP    3
#define CAM_MAX   (LEVEL_PX - 256)

#define INTRO_X 66       /* abertura: x do sprite do Dante sentado no degrau de casa */
#define PH_START  0
#define PH_PLAY   1
#define PH_BOSSIN 2      /* disco chega e o ET desce */
#define PH_BOSS   3
#define PH_AURA   4      /* ET caido, Dante farma aura para finalizar */
#define PH_SAHUR  5      /* Tung Tung Tung Sahur chega no Bombardiro e derruba o Dante */
#define PH_VALTZ  6      /* oValtz acerta o aviao */
#define PH_FLEE   7      /* Sahur foge com o ET (e o macarrao) */
#define PH_SHIP   8      /* nave-mae puxa os viloes com o raio */
#define PH_TALK   9      /* conversa: oValtz, Dante e a mae no telefone */
#define PH_EXIT   10     /* os dois saem de cena */
#define PH_END    11
#define PH_DEAD   12
#define PH_OVER   13

#define ES_FALL  0
#define ES_WALK  1
#define ES_SHOOT 2
#define ES_HURT  3
#define ES_HOP   4
#define ES_DEAD  5
#define ES_CARRY 6
#define ES_DANCE 7       /* 67: danca six seven (aberto para apanhar) */
#define ES_DRIB  8       /* 67: corre quicando a bola */
#define ES_THROW 9       /* 67: arremessa a bola */
#define ES_RAGE  10      /* 67: troca de barra (fica bravo) */
#define ET_HP    14
#define HP_67    36     /* uma barra; na metade fica bravo (muda os ataques) */
#define PH_WIN   14      /* fase 2: venceu o 67 */

#define E_DEAD   0
#define E_WALK   1
#define E_STUN   2
#define E_DYING  3
#define E_SLIDE  4       /* tartaruga escondida na mochila deslizando / raptor dando o bote */
#define E_ARM    5       /* bombinha do Minecraft armada (pisaram nela): explode */
#define S_ARW    111     /* flechas do esqueleto (2 sprites) */
#define T_ARROW  356
s16 ar_x[2], ar_y[2], ar_vx[2], ar_vy[2];
u16 ar_on[2], st_hit, ar_g[2];   /* ar_g: objeto jogado (cai em arco: carrinho de compras) */
#define E_HOP    6       /* aranha: pulo em cima do Dante */
s16 e_vy[8];
u16 et_hc, et_spc, tn_alt, say_req;   /* chefes: golpes seguidos (3 = ataque especial) e o especial em curso (invulneravel) */
u16 rnd(void);

/* ----------------------------------------------------------------- estado */
u16 pad, padn, frame;
u16 tn_hits, tn_round, tn_top, rng;   /* tentaculos da sombra */
s16 tn_x[2];

s16 px, py, vx, vy, knock;
u16 p_face, p_ground, p_coyote, p_jbuf, p_atk, p_inv, p_hurt, p_hp, p_run, p_max;
u16 pow_o[6];                    /* energia de cada roupa (a normal e ilimitada) */
u16 p_wet, tap_t, tap_d;
u16 checkpoint, boss_bar, p_pow, p_lives, pow_t, big_ok;
s16 pj_x, pj_y, pj_v;
u16 pj_lvl, pj_d, pj_et, pj_t;
u16 it_k[N_ITEMS];
u16 hudrow[3][32];
#define HUD_COL_ROW 5
#define HUD_COL_N 18
u16 hcol[3][HUD_COL_N];
u16 hud_zero[HUD_COL_N];            /* coluna vazia: esconde as barras durante a caixa de fala */
#define HUD_ZERO_ROW (DLG_ROW + 7)  /* 1a linha abaixo da caixa de fala */
#define HUD_ZERO_N (HUD_COL_ROW + HUD_COL_N - HUD_ZERO_ROW)
s16 it_x[N_ITEMS];
s16 it_y[N_ITEMS];
s16 it_vy[N_ITEMS];
u16 it_t[N_ITEMS];
u16 bar_pending;
u16 p_dash, p_dashcd, p_airdash, ghost_t, p_res, p_pnd;
u16 p_mode, p_charge, p_lvl, p_dance_t, p_aura_f;
u16 aura_ok, dash_ok;
s16 bg2_x;

s16 cam_x;
u16 cam_col;

/* dados da fase atual (1 = Cidade, 2 = Escola) */
u16 sel_i, beaten;
u16 s_one, s_bgfix, ret_area, spawn_x, airdash_unlocked, etpal_pend, p_str, p_strhit, et_half, end_credits, s7_air;
u8 *etpal_src;
u8 *award_src, *award_pal;
u16 et_iv, djump_unlocked, p_dj, wjump_unlocked, p_wj, s_auto;
s16 auto_x;
void trike_reset(void);
u16 cur_area, area_keep, cur_stage, boss_max, aura_unlocked, big_unlocked, e_kindbits;
u8 *s_bg1, *s_bg2, *s_lvl, *s_coll, *s_sky, *s_bgpal, *s_en, *s_et, *s_obj2, *s_objpal;
u16 s_szbg1, s_szbg2, s_bg2base;
u16 chest_st, chest_t, holo_pend, in_room;
/* roupas: 0 normal, 1 treinador (bola que solta gatos) */
u16 outfit, outfit_unlocked, tf_t, tf_to, cat_i, sel_outfit;   /* sel_outfit: roupa escolhida no menu do oDantz (comeca a fase com ela) */
u16 pal_pend, icon_pend, fx_pend, cat3_pend, objr_pend, cat_j[3];
#define SSJ_LEN 300                        /* Dragon Ball loiro: 10 s */
u16 ssj_t;
u16 sh_on, sh_f, kid_st, kid_t, fin_done, fin_on, b96, fin_end, sh_spr, mom_on, mom_f, mom_cur, mom_st;
u16 vir_cp;                       /* checkpoint do Virus: morrer na luta dele volta nele, nao no pai */
s16 mom_x, slip_x, dad_x;
u16 st_safe, fin_unl, kid_mode, kid_req, win_say, dead_ko, ph_seen, fin_hi, say_rn;   /* (15) ph_seen: ja viu o porta-retrato; fin_hi: fala da chegada na matrix; say_rn: paginas do say_req */      /* fin_unl: fase final liberada (viu o porta-retrato depois do Sahur) */
s16 safe_x;                /* ultimo chao seguro (para voltar ali depois de morrer) */
u16 chr;                 /* pos-jogo: 0 oDantz, 1 a mae, 2 o pai */
void face_fix(void);
void bomb_explode(u16 i, s16 ex, s16 ey);
void chr_menu(void);
void ending_run(void);
void boss8_update(void);
u16 fin_open(void);
u16 all_items(void);
void dad_message(void);
void kidnap_scene(void);
void dad_draw(void);
void stage_video(void);
void hide_sk(void);
void say(u16 k, u16 n);
void say_etback(void);
const u8 fin_stage[8] = {2, 3, 4, 5, 6, 7, 8, 8};   /* sombra (64x64 no lugar dos socos de energia) e o sequestro do pai */
s16 sh_x, sh_y;
/* gatos 2 e 3 do arremesso triplo: quadros de corrida no lugar do disco/lamen (so existem na fase 1) */
const u16 cat_t0[3] = {6, 192, 196};
const u16 cat_t1[3] = {10, 200, 132};
u8 *dpal_src, *ghost_src, *icon_src, *fx_src, *head_src;   /* head_src: cabeca dos pais (quadro 48x64) */
#define S_HEAD 116               /* 116-117 cabeca de quem joga, 118-119 do fantasma */
#define T_HEAD 98
#define NB 3                     /* ate 3 bolas/gatos (carregado com o poder do 67) */
s16 ball_x[NB], ball_y[NB], ball_vx[NB], ball_vy[NB], cat_x[NB], cat_dir[NB];
u16 ball_st[NB], ball_t[NB], cat_st[NB], cat_t[NB];
u16 throw_n, p_combo, p_combo_t, p_fin, p_thr;
#define S_BALL2 63               /* bolas 2-3: 63-64; gatos 2-3: 65-66 */
u16 award_st, award_t, award_pend;
s16 award_x, award_y, award_vy;
#define S_AWARD 62
#define S_MOM   104    /* mae: 4 sprites 32x32 com os tiles dos socos de energia */
#define S_SLIP  110
s16 e_x[N_ENEMIES];
s16 e_y[N_ENEMIES];
u16 e_dir[N_ENEMIES];
u16 e_state[N_ENEMIES];
u16 e_timer[N_ENEMIES];
u16 e_hp[N_ENEMIES], e_kb[N_ENEMIES];   /* e_kb: quadros do empurrao do ultimo golpe (jab 4 curtinho, chute 10) */

s16 ufo_x, ufo_y, ufo_v;
s16 et_x, et_y, et_vy, et_vx, ray_x, ray_y, ray_v, pl_x, pl_y, fist_x, boom_x, boom_y;
u16 et_bar, et_seq, pr_on[2], pr_k[2], pr_b[2];
s16 pr_x[2], pr_y[2], pr_vx[2], pr_vy[2];
u16 et_state, et_t, et_hp, et_face, et_acts, et_f, boom_t, cut_t, et_combo, vz_on, vz_step;
s16 vz_x, vz_y, vz_vy, fist_y;
u16 phase, timer, msg_t, paused, hitstop;

s16 hist_x[8];
s16 hist_y[8];
u16 hist_i;

/* comunicacao com a rotina de VBlank */
u16 vbl_on;
u16 col_pending, col_vaddr;
u8 *col_src;
u16 dante_want, dante_cur, vbl_turn, totem_pend;
/* aura da pose de farmar: duas copias do quadro do Dante (os mesmos tiles, sem VRAM nem DMA a mais) na paleta 4
   (translucida), deslocadas para os lados e para cima, ATRAS dele. A paleta 4 (aura_pal, gerada no build) pinta
   todas as cores de uma cor so por roupa, com o contorno mais escuro; a cor e o deslocamento pulsam. */
#define S_AURA    91     /* 91-96 e 97-102: corpo das 2 copias. Pais: as cabecas das copias em 116-119 (lugar do fantasma) */
#define PAL_AURA  4      /* holograma antigo (holo_pend nunca liga): livre nas fases */
u16 aura_vis, aura_ld, aura_want, aura_pend;
u8 *aura_src;
u8 *dante_src, *dante_xsrc;
u16 et_want, et_cur, vz_want, vz_cur, vz_pal_pending, vz_half, vz_upf, et_upf;
u16 msg_pending;
u16 dlg_pend, dlg_i, dlg_t, dlg_arrow, ship_pend, beam_on, cs_walk, dlg_pp, say_on;
u8 *dlg_psrc;
s16 ship_x, ship_y, cs_tx;
u16 dlgmap[10][32];
u16 msgbuf[64];
u8 *msg_src;

u16 touches_dante(s16 bx0, s16 bx1, s16 by0, s16 by1);
void boom_at(s16 x, s16 y);
/* ===== efeitos novos (13_finalizacao): faisca de impacto, tink, '!' da fraqueza, escudo, brilho da porta, bloco rachado.
   Arte em gfx/fx_gfx.bin (tools/fx_assets.py): 16 quadros 16x16 de 128 bytes.
   Lugar na VRAM: 3 blocos 16x16 que nada usa na 1a tabela de OBJ (tiles 202, 232 e 234). So os gatos 2-3 do carregado
   do treinador passam por ali (cat_t1[1] = 200): enquanto eles correm, os efeitos esperam (fx_ok). */
#define FXQ_SPARK  0
#define FXQ_TINK   4
#define FXQ_EXCL   7
#define FXQ_SHIELD 8
#define FXQ_GLINT  9
#define FXQ_BLOCK  13
#define S_FXS 5        /* faisca / tink: na frente de tudo */
#define S_FXI 57       /* '!' ou escudo em cima do chefe */
#define S_FXG 58       /* brilho da porta secreta */
#define S_BLK 59       /* bloco rachado: 59-60 */
#define BK_AREA 19     /* caverna do Minecraft */
#define BK_X   160     /* x do bloco (alinhado em 16: uma coluna da colisao) */
u16 fxs_want[3], fxs_cur[3];
const u16 fxs_tile[3] = {202, 232, 234};
u16 fx_t, fx_k, ic_t, ic_k, fb_raw, fb_blk, fb_snd, fb_flash, bk_st, bk_t, bk_tk;
s16 fx_x, fx_y, ic_x, ic_y, hit_x, hit_y;
const u16 flash_pal[16] = {0, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF,
                           0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF};
const u8 weak_of[7] = {0, 0, 5, 1, 4, 2, 3};   /* roupa da fraqueza: 67 Chapolin, Bluey treinador, Shin Dragon Ball, T-Rex pirata, Skibidi Mega Man */
void fx_spark(s16 x, s16 y, u16 k);
void fx_icon(u16 k);
void fx_inval(void);
void hit_pt(s16 bx0, s16 bx1, s16 by0);
u16 all_items(void);
void item_put(s16 x, u16 kind);
void etpal_fix(void);
void fx_reset(void);
void item_drop(s16 x, s16 y);
void draw_hud(void);
void msg_keep_bars(void);
void et_inval(void);
u16 arena_area(u16 a);

const s16 bob[8] = {0, 1, 2, 3, 3, 2, 1, 0};
const u16 walk_tiles[4] = {T_M_W0, T_M_W1, T_M_W2, T_M_W1};
/* minion alto (fases 1 e 2): 32x48 = topo 32x32 + duas pernas 16x16 */
void spr(u16 n, s16 x, s16 y, u16 tile, u16 attr, u16 large);
#define S_LEG 75                 /* 8 sprites: pernas dos 4 minions visiveis */
const u16 mt_top[3] = {264, 268, 328};
const u16 mt_l1[3]  = {332, 364, 352};
const u16 mt_l2[3]  = {334, 366, 354};
void minion_draw(u16 slot, s16 sx, s16 ey, u16 f, u16 fl)
{
    u16 at;
    at = 0x20 | (PAL_ENEMY << 1) | (fl ? 0x40 : 0);
    spr(S_ENEMY + slot, sx, ey - 16, mt_top[f], at, 1);
    if (cur_stage >= 4 && f == 2) f = 0;      /* machucado (Ballerina, esqueleto, ET verde, possuidos): pernas do quadro 0; so as fases 1-3 gravam pernas proprias */
    spr(S_LEG + (slot << 1), sx + (fl ? 16 : 0), ey + 16, mt_l1[f], at, 0);
    spr(S_LEG + (slot << 1) + 1, sx + (fl ? 0 : 16), ey + 16, mt_l2[f], at, 0);
}
/* passinho do Jamal: tempos 4 4 4 2 2 2, alternando os lados */
const u16 dance_len[6] = {4 * DANCE_UNIT, 4 * DANCE_UNIT, 4 * DANCE_UNIT, 2 * DANCE_UNIT, 2 * DANCE_UNIT, 2 * DANCE_UNIT};

#define M_NORMAL 0
#define M_AURA   1
#define M_DANCE  2

/* ================================================================== SOM */
u16 cfg_sfx;
u16 remap(u16 p);
void sfx(u16 id)
{
    if (!cfg_sfx) return;
    spcEffect(sfx_rate[id], id, 15 * 16 + 8);
}

/* o mesmo efeito numa taxa propria (mais agudo = taxa maior): fraqueza e tink sem gastar memoria de som */
void sfx_p(u16 id, u16 rate)
{
    if (!cfg_sfx) return;
    spcEffect(rate, id, 15 * 16 + 8);
}

/* ================================================================ SPRITES */
void spr(u16 n, s16 x, s16 y, u16 tile, u16 attr, u16 large)
{
    u16 id, sh, hi, k;
    id = n << 2;
    k = 512 + (n >> 2);
    sh = (n & 3) << 1;
    hi = oamMemory[k] & ~(3 << sh);
    if (x <= -32 || x >= 256 || y <= -32 || y >= 224) {
        oamMemory[id] = 0;
        oamMemory[id + 1] = 224;
        oamMemory[k] = hi;
        return;
    }
    oamMemory[id] = x;
    oamMemory[id + 1] = y;
    oamMemory[id + 2] = tile;
    oamMemory[id + 3] = attr | ((tile >> 8) & 1);
    if (x < 0) hi |= (1 << sh);
    if (large) hi |= (2 << sh);
    oamMemory[k] = hi;
}

void spr_hide(u16 n)
{
    spr(n, 0, 224, 0, 0, 0);
}

void sprites_clear(void)
{
    u16 i;
    for (i = 0; i < 128; i++) spr_hide(i);
}

/* Dante = um sprite 32x32 (cima) + dois 16x16 (pernas) */
void draw_dante(u16 n, s16 sx, s16 sy, u16 pal, u16 flip)
{
    u16 attr;
    u16 hn;
    sx -= 8;                       /* quadro de 48 com o corpo no meio */
    attr = 0x20 | (pal << 1);
    /* pais (quadro 48x64): cabeca nos sprites 13-14, logo depois do corpo; o fantasma vai para o fim da tabela (116-123),
       senao o rastro translucido do pulo duplo/dash ficava por cima da cabeca e ela parecia transparente */
    if (n == S_DANTE) hn = S_GHOST;
    else hn = S_HEAD;
    if (head_src && n == S_GHOST) n = S_HEAD + 2;
    if (sx <= -48 || sx >= 256) {
        spr_hide(n); spr_hide(n + 1); spr_hide(n + 2);
        spr_hide(n + 3); spr_hide(n + 4); spr_hide(n + 5);
        spr_hide(hn); spr_hide(hn + 1);
        return;
    }
    if (head_src) {                /* adultos: mais 16 px de cabeca em cima */
        spr(hn, sx + 8, sy - 16, flip ? T_HEAD + 2 : T_HEAD, attr | (flip ? 0x40 : 0), 0);
        spr(hn + 1, sx + 24, sy - 16, flip ? T_HEAD : T_HEAD + 2, attr | (flip ? 0x40 : 0), 0);
    } else { spr_hide(hn); spr_hide(hn + 1); }
    if (flip) {
        attr |= 0x40;
        spr(n, sx + 16, sy, T_DANTE, attr, 1);
        spr(n + 1, sx, sy, T_DANTE + 4, attr, 0);
        spr(n + 2, sx, sy + 16, T_DANTE + 36, attr, 0);
        spr(n + 3, sx + 32, sy + 32, T_DANTE + 64, attr, 0);
        spr(n + 4, sx + 16, sy + 32, T_DANTE + 66, attr, 0);
        spr(n + 5, sx, sy + 32, T_DANTE + 68, attr, 0);
    } else {
        spr(n, sx, sy, T_DANTE, attr, 1);
        spr(n + 1, sx + 32, sy, T_DANTE + 4, attr, 0);
        spr(n + 2, sx + 32, sy + 16, T_DANTE + 36, attr, 0);
        spr(n + 3, sx, sy + 32, T_DANTE + 64, attr, 0);
        spr(n + 4, sx + 16, sy + 32, T_DANTE + 66, attr, 0);
        spr(n + 5, sx + 32, sy + 32, T_DANTE + 68, attr, 0);
    }
}

void hide_dante(u16 n)
{
    u16 i;
    if (n == S_DANTE) {
        for (i = 0; i < 6; i++) spr_hide(n + i);
        if (head_src) { spr_hide(S_GHOST); spr_hide(S_GHOST + 1); }
    } else {                       /* fantasma: os dois lugares (Dante 13-18; pais 116-123) */
        if (!head_src) for (i = 0; i < 6; i++) spr_hide(S_GHOST + i);
        for (i = 0; i < 8; i++) spr_hide(S_HEAD + i);
    }
}

/* aura: uma copia do corpo (48x48) do quadro atual do Dante, na paleta da aura */
void aura_body(u16 n, s16 sx, s16 sy, u16 flip)
{
    u16 attr;
    attr = 0x20 | (PAL_AURA << 1);
    if (sx <= -48 || sx >= 256) {
        spr_hide(n); spr_hide(n + 1); spr_hide(n + 2);
        spr_hide(n + 3); spr_hide(n + 4); spr_hide(n + 5);
        return;
    }
    if (flip) {
        attr |= 0x40;
        spr(n, sx + 16, sy, T_DANTE, attr, 1);
        spr(n + 1, sx, sy, T_DANTE + 4, attr, 0);
        spr(n + 2, sx, sy + 16, T_DANTE + 36, attr, 0);
        spr(n + 3, sx + 32, sy + 32, T_DANTE + 64, attr, 0);
        spr(n + 4, sx + 16, sy + 32, T_DANTE + 66, attr, 0);
        spr(n + 5, sx, sy + 32, T_DANTE + 68, attr, 0);
    } else {
        spr(n, sx, sy, T_DANTE, attr, 1);
        spr(n + 1, sx + 32, sy, T_DANTE + 4, attr, 0);
        spr(n + 2, sx + 32, sy + 16, T_DANTE + 36, attr, 0);
        spr(n + 3, sx, sy + 32, T_DANTE + 64, attr, 0);
        spr(n + 4, sx + 16, sy + 32, T_DANTE + 66, attr, 0);
        spr(n + 5, sx + 32, sy + 32, T_DANTE + 68, attr, 0);
    }
}

/* cabeca dos pais (32x16 em cima do corpo) da copia */
void aura_head(u16 n, s16 sx, s16 sy, u16 flip)
{
    u16 attr;
    attr = 0x20 | (PAL_AURA << 1);
    if (sx <= -48 || sx >= 256) { spr_hide(n); spr_hide(n + 1); return; }
    if (flip) attr |= 0x40;
    spr(n, sx + 8, sy - 16, flip ? T_HEAD + 2 : T_HEAD, attr, 0);
    spr(n + 1, sx + 24, sy - 16, flip ? T_HEAD : T_HEAD + 2, attr, 0);
}

void aura_hide(void)
{
    u16 i;
    for (i = 0; i < 12; i++) spr_hide(S_AURA + i);
    if (head_src) for (i = 0; i < 4; i++) spr_hide(S_HEAD + i);
    aura_vis = 0;
}

const u8 aura_dx[4] = {2, 3, 4, 3};      /* pulso: cresce junto com o brilho (tempo 2 = maior e mais clara) e volta */
const u8 aura_dy[4] = {1, 2, 2, 2};

/* aura atras do Dante (sx, sy como no draw_dante). Antes de aparecer, espera a paleta da roupa chegar na CGRAM */
void aura_draw(s16 sx, s16 sy, u16 flip)
{
    u16 k, set, dx, dy;
    if (p_charge >= CH_BIG) k = (frame >> 1) & 3;     /* carga cheia: pulsa mais rapido */
    else k = (frame >> 2) & 3;
    if (ssj_t) set = 6;
    else if (chr) set = 6 + chr;                       /* 7 a mae, 8 o pai */
    else set = outfit;
    k += set << 2;
    if (k != aura_want) {
        aura_want = k;
        aura_src = (u8 *)&aura_pal + (k << 5);
        aura_pend = 1;
    }
    if ((aura_ld >> 2) != set) { if (aura_vis) aura_hide(); return; }   /* paleta de outra roupa (ou nenhuma) ainda */
    k = aura_ld & 3;                                   /* o tamanho segue a cor que ja esta na tela */
    dx = aura_dx[k];
    dy = aura_dy[k];
    sx -= 8;
    if (head_src) {                    /* pais: o corpo da copia nao sobe (ficaria na frente da cabeca, 13-14 < 91) */
        aura_body(S_AURA, sx - dx, sy, flip);
        aura_body(S_AURA + 6, sx + dx, sy, flip);
        aura_head(S_HEAD, sx - dx, sy - dy, flip);
        aura_head(S_HEAD + 2, sx + dx, sy - dy, flip);
    } else {
        aura_body(S_AURA, sx - dx, sy - dy, flip);
        aura_body(S_AURA + 6, sx + dx, sy - dy, flip);
    }
    aura_vis = 1;
}

/* barra VERTICAL no HUD (estilo Mega Man X): tampa + max/2 tiles + tampa, enche de baixo para cima.
   b e uma coluna do mapa do BG3 a partir da linha HUD_COL_ROW; maxv 0 = coluna vazia */
void bar_col(u16 *b, u16 val, u16 maxv, u16 pal)
{
    u16 n, r, k, t;
    for (r = 0; r < HUD_COL_N; r++) b[r] = 0;
    if (!maxv) return;
    pal = 0x2000 | (pal << 10);
    n = maxv >> 1;
    b[0] = pal | (HUD_VBAR + 3);
    for (r = 0; r < n; r++) {
        k = n - 1 - r;                        /* segmento contado de baixo */
        if (val >= (k << 1) + 2) t = 0;
        else if (val == (k << 1) + 1) t = 1;
        else t = 2;
        b[1 + r] = pal | (HUD_VBAR + t);
    }
    b[1 + n] = pal | (HUD_VBAR + 4);
}

void draw_hud(void)
{
    u16 i;
    spr(S_ICON, 8, 8, T_ICON, 0x30 | (PAL_DANTE << 1), 1);
    for (i = 0; i < 32; i++) { hudrow[0][i] = 0; hudrow[1][i] = 0; hudrow[2][i] = 0; }
    bar_col(hcol[0], p_hp, p_max, 1);                       /* vida: embaixo do icone */
    if (ssj_t) bar_col(hcol[1], (ssj_t * 16) / SSJ_LEN + 1, POW_MAX, 2);   /* loiro: a barra (vermelha) esvazia rapido */
    else bar_col(hcol[1], p_pow, outfit ? POW_MAX : 0, 3);   /* energia: so com roupa especial */
    if (boss_max > 28) bar_col(hcol[2], (et_hp + 1) >> 1, boss_bar ? (boss_max >> 1) : 0, 2);   /* chefe: na direita */
    else bar_col(hcol[2], et_hp, boss_bar ? boss_max : 0, 2);
    hudrow[1][5] = 0x2000 | GL_X;
    hudrow[1][6] = 0x2000 | (GL_0 + p_lives);
    bar_pending = 1;
}

u16 ufo_lamen, intro_on, intro_seen, intro_f, in_st, in_t;   /* abertura da fase 1 */
s16 pot_x, pot_y, pot_vy;

void draw_ufo(void)
{
    s16 sx;
    sx = ufo_x - cam_x;
    if (sx <= -64 || sx >= 256 || ufo_y <= -40) {
        spr_hide(S_UFO); spr_hide(S_UFO + 1);
        if (ufo_lamen) spr_hide(S_LAMEN);
        return;
    }
    spr(S_UFO, sx, ufo_y, T_UFO_L, 0x20 | (PAL_UFO << 1), 1);
    spr(S_UFO + 1, sx + 32, ufo_y, T_UFO_R, 0x20 | (PAL_UFO << 1), 1);
    if (ufo_lamen) spr(S_LAMEN, sx + 24, ufo_y + 28, T_LAMEN, 0x20 | (PAL_FOOD << 1), 0);   /* pote 16x16 */
}

/* ET: quadro 64x48 = dois 32x32 em cima + quatro 16x16 embaixo (tiles enviados por DMA) */
void draw_et(s16 sx, s16 sy, u16 flip)
{
    u16 attr;
    if (sx <= -64 || sx >= 256 || sy <= -48 || sy >= 224) {
        u16 i;
        for (i = 0; i < 6; i++) spr_hide(S_ET + i);
        return;
    }
    attr = 0x20 | (PAL_ET << 1);
    if (flip) {
        attr |= 0x40;
        spr(S_ET, sx + 32, sy, T_ET, attr, 1);
        spr(S_ET + 1, sx, sy, T_ET + 4, attr, 1);
        spr(S_ET + 2, sx + 48, sy + 32, T_ET + 64, attr, 0);
        spr(S_ET + 3, sx + 32, sy + 32, T_ET + 66, attr, 0);
        spr(S_ET + 4, sx + 16, sy + 32, T_ET + 68, attr, 0);
        spr(S_ET + 5, sx, sy + 32, T_ET + 70, attr, 0);
    } else {
        spr(S_ET, sx, sy, T_ET, attr, 1);
        spr(S_ET + 1, sx + 32, sy, T_ET + 4, attr, 1);
        spr(S_ET + 2, sx, sy + 32, T_ET + 64, attr, 0);
        spr(S_ET + 3, sx + 16, sy + 32, T_ET + 66, attr, 0);
        spr(S_ET + 4, sx + 32, sy + 32, T_ET + 68, attr, 0);
        spr(S_ET + 5, sx + 48, sy + 32, T_ET + 70, attr, 0);
    }
}

void hide_et(void)
{
    u16 i;
    for (i = 0; i < 6; i++) spr_hide(S_ET + i);
}

/* Bombardiro Crocodilo com o Sahur: 96x64 = seis 32x32 */
void draw_plane(s16 sx, s16 sy)
{
    u16 attr;
    attr = 0x20 | (PAL_ENEMY << 1);
    spr(S_PLANE, sx, sy, T_PLANE, attr, 1);
    spr(S_PLANE + 1, sx + 32, sy, T_PLANE + 4, attr, 1);
    spr(S_PLANE + 2, sx + 64, sy, T_PLANE + 8, attr, 1);
    spr(S_PLANE + 3, sx, sy + 32, T_PLANE + 64, attr, 1);
    spr(S_PLANE + 4, sx + 32, sy + 32, T_PLANE + 68, attr, 1);
    spr(S_PLANE + 5, sx + 64, sy + 32, T_PLANE + 72, attr, 1);
}

void draw_valtz(void)
{
    s16 sx;
    u16 attr;
    sx = vz_x - cam_x;
    attr = 0x20 | (PAL_ENEMY << 1);
    if (!vz_on || sx <= -64 || sx >= 256) {
        spr_hide(S_VALTZ); spr_hide(S_VALTZ + 1); spr_hide(S_VALTZ + 2); spr_hide(S_VALTZ + 3);
        return;
    }
    spr(S_VALTZ, sx, vz_y, T_VZ, attr, 1);
    spr(S_VALTZ + 1, sx + 32, vz_y, T_VZ + 4, attr, 1);
    spr(S_VALTZ + 2, sx, vz_y + 32, T_VZ + 64, attr, 1);
    spr(S_VALTZ + 3, sx + 32, vz_y + 32, T_VZ + 68, attr, 1);
}

void hide_plane(void)
{
    u16 i;
    for (i = 0; i < 6; i++) spr_hide(S_PLANE + i);
}

/* ============================================================== VIDEO / VRAM */
void vram_fill(u16 addr, u16 val, u16 n)
{
    REG_VMAIN = 0x80;
    REG_VMADDLH = addr;
    while (n) {
        REG_VMDATALH = val;
        n--;
    }
}

u16 col_addr(u16 c)
{
    u16 a;
    a = VR_BG1MAP + (c & 31);
    if (c & 32) a += 0x400;
    return a;
}

/* roda no comeco de todo VBlank: unica hora segura para mexer na VRAM com a tela ligada */
void vbl_game(void)
{
    u16 r, k, w96;
    u8 *p;

    if (vblank_flag == 0) return;
    if (vbl_on == 0) return;

    bgSetScroll(0, cam_x, SCROLL_Y);
    bgSetScroll(1, bg2_x, SCROLL_Y);
    if (col_pending) {
        dmaCopyVramCol(col_src, col_vaddr, 56);
        col_pending = 0;
    }
    for (k = 0; k < 3; k++) {            /* efeitos novos: no maximo um quadro 16x16 (128 bytes) por VBlank */
        if (fxs_want[k] != 0xFFFF && fxs_want[k] != fxs_cur[k]) {
            p = (u8 *)&fx_gfx + (fxs_want[k] << 7);
            dmaCopyVram(p, VR_OBJ + (fxs_tile[k] << 4), 64);
            dmaCopyVram(p + 64, VR_OBJ + ((fxs_tile[k] + 16) << 4), 64);
            fxs_cur[k] = fxs_want[k];
            return;                      /* (15) gasta o VBlank: junto com a copia do ET/oValtz estourava o tempo e a linha de baixo deles (os pes) ficava velha */
        }
    }
    if (award_pend) {                    /* premio do chefe: icone da roupa nova no lugar dos socos */
        for (r = 0; r < 4; r++) dmaCopyVram(award_src + (r << 7), VR_OBJ + (r << 8) + (6 << 4), 128);
        if (award_pal) dmaCopyCGram(award_pal, 128 + 7 * 16, 32);
        award_pend = 0;
        return;
    }
    if (aura_pend) {                     /* aura: 32 bytes da paleta 4 (cor do pulso) */
        dmaCopyCGram(aura_src, 128 + PAL_AURA * 16, 32);
        aura_ld = aura_want;
        aura_pend = 0;
    }
    if (etpal_pend) {                    /* Bluey Exe com raiva: paleta escura */
        dmaCopyCGram(etpal_src, 128 + 2 * 16, 32);
        etpal_pend = 0;
    }
    if (pal_pend) {                      /* troca de roupa: paleta do Dante, fantasma e icone do HUD */
        if (pal_pend & 1) dmaCopyCGram(dpal_src, 128, 32);
        if (pal_pend & 2) dmaCopyCGram(ghost_src, 128 + 5 * 16, 32);
        if (pal_pend & 4) dmaCopyCGram(ssj_t ? (u8 *)&gold_epal : s_objpal + 6 * 32, 128 + 6 * 16, 32);   /* energia dourada no loiro */
        if (pal_pend & 8) dmaCopyCGram((u8 *)&sombra_pal + 2, 128 + 16 + 1, 14);   /* sombra: cores 1-7 da paleta 1 (as do aviao) */
        if (pal_pend & 16) dmaCopyCGram((u8 *)&mae_pal, 128 + 16 + 1, 30);          /* a mae (fim): paleta 1 inteira */
        pal_pend = 0;
    }
    if (icon_pend) {
        for (r = 0; r < 4; r++) {
            if (icon_src) dmaCopyVram(icon_src + (r << 7), VR_OBJ + ((8 + r) << 8) + (12 << 4), 128);
            else dmaCopyVram((u8 *)&obj + (((8 + r) * 16 + 12) << 5), VR_OBJ + ((8 + r) << 8) + (12 << 4), 128);
        }
        icon_pend = 0;
        return;
    }
    if (fx_pend) {                       /* gatos e bola no lugar dos socos de energia (ou devolve os socos) */
        for (r = 0; r < 8; r++) {
            if (fx_src) dmaCopyVram(fx_src + (r << 8), VR_OBJ + (r << 8) + (6 << 4), 256);
            else dmaCopyVram((u8 *)&obj + ((r * 16 + 6) << 5), VR_OBJ + (r << 8) + (6 << 4), 256);
        }
        fx_pend = 0;
        return;
    }
    if (cat3_pend) {                     /* gatos 2 e 3: dois quadros de corrida cada (um gato por VBlank) */
        k = cat3_pend;
        p = (u8 *)&cats + (cat_j[k] << 11);
        for (r = 0; r < 4; r++) {
            dmaCopyVram(p + (r << 8), VR_OBJ + ((cat_t0[k] + (r << 4)) << 4), 128);
            dmaCopyVram(p + (r << 8) + 128, VR_OBJ + ((cat_t1[k] + (r << 4)) << 4), 128);
        }
        cat3_pend = (k == 2) ? 0 : 2;
        fx_inval();                      /* o gato 2 passa pelos lugares dos efeitos */
        return;
    }
    if (objr_pend) {                     /* devolve disco, lamen e explosao do soco (em 2 VBlanks) */
        if (objr_pend == 1) {
            for (r = 0; r < 4; r++) dmaCopyVram((u8 *)&obj + ((12 + r) << 9), VR_OBJ + ((12 + r) << 8), 384);
            fx_inval();
            objr_pend = 2;
        } else {
            for (r = 0; r < 4; r++) dmaCopyVram((u8 *)&obj + ((8 + r) << 9) + 128, VR_OBJ + ((8 + r) << 8) + 64, 128);
            objr_pend = 0;
        }
        return;
    }
    if (holo_pend) {                     /* holograma do oValtz 64x64 na area do chefe */
        p = (u8 *)&holo;
        for (r = 0; r < 8; r++) {
            dmaCopyVram(p, VR_OBJ2 + (r << 8), 256);
            p += 256;
        }
        holo_pend = 0;
        return;
    }
    if (totem_pend) {                    /* totem do checkpoint acende (32x48 na segunda tabela) */
        p = (u8 *)&totem_on;
        for (r = 0; r < 6; r++) {
            dmaCopyVram(p, VR_OBJ2 + ((10 + r) << 8) + (12 << 4), 128);
            p += 128;
        }
        totem_pend = 0;
        return;
    }
    if (ship_pend) {                     /* nave-mae: 8 linhas de 8 tiles no lugar dos socos */
        p = (u8 *)&ship;
        for (r = 0; r < 8; r++) {
            dmaCopyVram(p, VR_OBJ + (r << 8) + (T_SHIP << 4), 256);
            p += 256;
        }
        ship_pend = 0;
        return;
    }
    if (dlg_pend) {
        if (dlg_pend & 1) {              /* abre: moldura, mapa e troca a base do BG3 */
            vram_fill(0x1800, 0, 8);                       /* tile 2bpp vazio (256) */
            vram_fill(VR_OBJ2, 0, 16);                     /* tile 0 da base nova tambem vazio */
            dmaCopyVram(&dlg_box, 0x1000 + (DLG_BOX << 3), SZ_DLG_BOX);
            dmaCopyVram((u8 *)dlgmap, VR_HUDMAP, 640);
            /* barras do HUD: com a base nova os tiles delas sao lixo. So abaixo da caixa (linhas 1-7 sao a moldura,
               o retrato e a ultima coluna do texto, que o dlgmap acabou de escrever) e com o tile vazio da caixa:
               o tile 0 da base nova e o tile 0 da 2a tabela de OBJ, que o chefe/oValtz reescrevem */
            dmaCopyVramCol((u8 *)hud_zero, VR_HUDMAP + HUD_ZERO_ROW * 32 + 2, HUD_ZERO_N * 2);
            dmaCopyVramCol((u8 *)hud_zero, VR_HUDMAP + HUD_ZERO_ROW * 32 + 3, HUD_ZERO_N * 2);
            dmaCopyVramCol((u8 *)hud_zero, VR_HUDMAP + HUD_ZERO_ROW * 32 + 29, HUD_ZERO_N * 2);
            REG_BG34NBA = 0x01;
            dlg_pend &= ~1;
        } else if (dlg_pend & 2) {       /* retrato e paleta */
            p = (u8 *)&portraits + (dlg_pp << 10) + (dlg_pp << 7);
            for (r = 0; r < 6; r++) {           /* fala na fase: retrato no lugar dos socos de energia (o chefe continua na tela) */
                if (say_on) dmaCopyVram(p, VR_OBJ + (r << 8) + (6 << 4), 192);
                else dmaCopyVram(p, VR_OBJ2 + 16 + (r << 8), 192);
                p += 192;
            }
            dmaCopyCGram((u8 *)&port_pal + (dlg_pp << 5), say_on ? 128 + 3 * 16 : 128 + 32, 32);
            dlg_pend &= ~2;
        } else if (dlg_pend & 4) {       /* texto da pagina */
            dmaCopyVram(dlg_psrc, 0x1808, 1680);
            dlg_pend &= ~4;
        } else if (dlg_pend & 8) {       /* fecha: volta a base do HUD */
            REG_BG34NBA = 0x02;
            dmaCopyVram((u8 *)dlgmap, VR_HUDMAP, 640);
            dlg_pend &= ~8;
        }
        return;
    }
    if (dlg_arrow && (phase == PH_TALK || say_on)) {
        REG_VMAIN = 0x80;
        REG_VMADDLH = VR_HUDMAP + (DLG_ROW + 6) * 32 + 28;
        REG_VMDATALH = 0x2000 | (DLG_BOX + ((dlg_arrow == 1) ? 9 : 2));
        dlg_arrow = 0;
    }
    /* no maximo UMA copia grande por VBlank: se passar do tempo, o resto da copia se perde
       (era isso que deixava o ET sem cabeca). Dante e os outros se revezam. */
    vbl_turn ^= 1;
    if (dante_want != dante_cur && (vbl_turn || (et_want == et_cur && vz_want == vz_cur))) {
        if (dante_want >= F_TF0) p = (u8 *)&dante_tf + (dante_want - F_TF0) * 1152;   /* transformacao */
        else if (dante_want >= F_KICK0) p = dante_xsrc + (dante_want - F_KICK0) * 1152;   /* chutes (2o bloco) */
        else p = dante_src + (dante_want << 10) + (dante_want << 7);   /* 1152 bytes por quadro */
        for (r = 0; r < 6; r++) {
            dmaCopyVram(p, VR_OBJ + (r << 8), 192);
            p += 192;
        }
        if (head_src && dante_want < F_TF0) {   /* mae/pai: a cabeca (32x16) nos tiles 98-101 / 114-117 */
            p = head_src + (dante_want << 8);
            dmaCopyVram(p, VR_OBJ + (6 << 8) + (2 << 4), 128);
            dmaCopyVram(p + 128, VR_OBJ + (7 << 8) + (2 << 4), 128);
        }
        dante_cur = dante_want;
        return;
    }
    w96 = 0;
    if (cur_stage == 6) w96 = 1;
    if (b96) w96 = 1;
    if (w96) { if (say_on) w96 = 2; }        /* caixa aberta: as linhas 8-11 sao o texto; o say() devolve o chefe ao fechar */
    if (et_want != et_cur && w96 != 2) {
        if (w96) {                            /* Skibidi Gigante e o Virus: 96x96 (4608 bytes), em tres partes de 4 linhas */
            p = s_et + et_want * 4608 + et_half * 1536;
            for (r = 0; r < 4; r++) {
                dmaCopyVram(p, VR_OBJ2 + ((r + (et_half << 2)) << 8), 384);
                p += 384;
            }
            et_half++;
            if (et_half >= 3) { et_half = 0; et_cur = et_want; }
            return;
        }
        if (s7_air) {          /* Bombardiro: 128x64 (4096 bytes), em duas metades */
            p = s_et + (et_want << 12) + (et_half << 11);
            for (r = 0; r < 4; r++) {
                dmaCopyVram(p, VR_OBJ2 + ((r + (et_half << 2)) << 8), 512);
                p += 512;
            }
            et_half ^= 1;
            if (!et_half) et_cur = et_want;
            return;
        }
        /* (15) os quadros de 64x64 e 64x48 tambem vao em duas metades: inteiros, a ultima linha de tiles
           passava do fim do VBlank e se perdia (os pes do ET, do 67, do Bluey e do Shin ficavam do quadro anterior) */
        if (cur_stage >= 3) {                 /* Bluey Exe e Shin: 64x64 (2048 bytes por quadro) */
            if (!et_half) et_upf = et_want;   /* o quadro da 1a metade (se mudar no meio, a 2a metade e a mesma) */
            p = s_et + (et_upf << 11) + (et_half << 10);
            for (r = 0; r < 4; r++) {
                dmaCopyVram(p, VR_OBJ2 + ((r + (et_half << 2)) << 8), 256);
                p += 256;
            }
            et_half ^= 1;
            if (!et_half) et_cur = et_upf;
            return;
        }
        if (!et_half) et_upf = et_want;
        p = s_et + (et_upf << 10) + (et_upf << 9) + (et_half ? 768 : 0);   /* 1536 bytes por quadro */
        for (r = 0; r < 3; r++) {
            dmaCopyVram(p, VR_OBJ2 + ((r + (et_half ? 3 : 0)) << 8), 256);
            p += 256;
        }
        et_half ^= 1;
        if (!et_half) et_cur = et_upf;
        return;
    }
    if (vz_want != vz_cur) {             /* oValtz: usa o lugar dos minions na segunda tabela */
        if (!vz_half) vz_upf = vz_want;
        if (vz_upf >= N_VZ) p = (u8 *)&valtz_k + ((vz_upf - N_VZ) << 11);   /* sequestro (fase 7) */
        else p = (u8 *)&valtz + (vz_upf << 11);                 /* 2048 bytes por quadro */
        p += vz_half << 10;                                      /* (15) em duas metades: a linha de baixo (os pes) se perdia */
        for (r = 0; r < 4; r++) {
            dmaCopyVram(p, VR_OBJ2 + 128 + ((r + (vz_half << 2)) << 8), 256);
            p += 256;
        }
        vz_half ^= 1;
        if (!vz_half) vz_cur = vz_upf;
        return;
    }
    if (vz_pal_pending) {
        dmaCopyCGram(&valtz_pal, 128 + 16, 32);
        vz_pal_pending = 0;
    }
    if (bar_pending && !say_on && phase != PH_TALK) {   /* com a caixa de fala aberta o HUD espera (ele usa as mesmas linhas do BG3) */
        dmaCopyVram((u8 *)hudrow, VR_HUDMAP + 32, 192);
        dmaCopyVramCol((u8 *)hcol[0], VR_HUDMAP + HUD_COL_ROW * 32 + 2, HUD_COL_N * 2);
        dmaCopyVramCol((u8 *)hcol[1], VR_HUDMAP + HUD_COL_ROW * 32 + 3, HUD_COL_N * 2);
        dmaCopyVramCol((u8 *)hcol[2], VR_HUDMAP + HUD_COL_ROW * 32 + 29, HUD_COL_N * 2);
        bar_pending = 0;
    }
    if (msg_pending) {
        if (msg_pending & 1) dmaCopyVram(msg_src, VR_HUD + (MSG_T0 << 3), 640);
        msg_keep_bars();
        dmaCopyVram((u8 *)msgbuf, VR_HUDMAP + MSG_ROW * 32, 128);
        msg_pending = 0;
    }
}

/* as linhas do aviso cruzam as barras verticais: copia os tiles das barras para nao apagar */
void msg_keep_bars(void)
{
    u16 r;
    if (say_on) return;                      /* caixa aberta: as barras estao escondidas (base do BG3 trocada) */
    if (phase == PH_TALK) return;            /* conversa da fase 1: mesma caixa, mas sem say_on */
    for (r = 0; r < 2; r++) {
        msgbuf[(r << 5) + 2] = hcol[0][MSG_ROW - HUD_COL_ROW + r];
        msgbuf[(r << 5) + 3] = hcol[1][MSG_ROW - HUD_COL_ROW + r];
        msgbuf[(r << 5) + 29] = hcol[2][MSG_ROW - HUD_COL_ROW + r];
    }
}

/* aviso numa caixinha no meio da tela (16 px de altura, do tamanho do texto, ja desenhada) */
void msg_show(u16 n)
{
    u16 i, w, l;
    if (fin_on) {                             /* fase final: o chefe esta possuido */
        if (n == TXT_BOSS2) n = TXT_POSS;
        else if (n == TXT_BOSS3) n = TXT_POSS;
        else if (n == TXT_BOSS4) n = TXT_POSS;
        else if (n == TXT_BOSS5) n = TXT_POSS;
        else if (n == TXT_BOSS6) n = TXT_POSS;
        else if (n == TXT_SAHUR) n = TXT_POSS;
    }
    for (i = 0; i < 64; i++) msgbuf[i] = 0;
    w = msg_w[n];
    l = (32 - w) >> 1;
    for (i = 0; i < w; i++) {
        msgbuf[l + i] = 0x2000 | (MSG_T0 + i);
        msgbuf[32 + l + i] = 0x2000 | (MSG_T0 + w + i);
    }
    if (n < 48) msg_src = (u8 *)&msg_tiles + n * 640;
    else if (n < 96) msg_src = (u8 *)&msg_tiles2 + (n - 48) * 640;
    else msg_src = (u8 *)&msg_tiles3 + (n - 96) * 640;
    msg_pending = 3;                    /* 1: tiles, 2: mapa */
}

void msg_hide(void)
{
    u16 i;
    for (i = 0; i < 64; i++) msgbuf[i] = 0;
    msg_pending = 2;
}

/* ================================================================= CENARIO */
u16 flags_at(s16 x, s16 y)
{
    u8 *c;
    if (x < 0) return 1;
    if (y < 0) return 0;
    if (x >= LEVEL_PX || y >= 224) return 1;
    if (bk_st == 0) {                    /* bloco rachado inteiro (2 blocos empilhados): solido */
        if (cur_area == BK_AREA) { if ((x >> 4) == (BK_X >> 4)) { if (y >= GROUND_Y - 32) { if (y < GROUND_Y) return 1; } } }
    }
    c = s_coll;
    return c[((y >> 4) << 7) + (x >> 4)];
}

void camera_update(void)
{
    if (in_room) { cam_x = 0; return; }       /* sala secreta: uma tela so */
    s16 tx;
    u16 col, c;
    tx = (px >> 4) + 16 - 128;
    if (s_auto) tx = auto_x;                  /* trilha do triciclo: a tela anda sozinha */
    if (tx < 0) tx = 0;
    if (tx > CAM_MAX || phase >= PH_BOSSIN || s_one) tx = CAM_MAX;
    cam_x = tx;
    bg2_x = s_bgfix ? 0 : ((tx * 9) >> 7);   /* skyline distante anda bem devagar */
    col = tx >> 3;
    if (col != cam_col) {
        if (col > cam_col) c = col + 33;
        else c = col - 1;
        cam_col = col;
        if (c < LEVEL_COLS) {
            col_src = s_lvl + c * 56;
            col_vaddr = col_addr(c & 63);
            col_pending = 1;
        }
    }
}

/* =================================================================== DANTE */
/* golpe corpo a corpo ativo? soco/chute: quadros 5-8; rasteira: 4-12; voadora: 4-14 no ar */
u16 melee_on(void)
{
    if (p_lvl || p_thr) return 0;
    if (p_fin == 2) return (p_atk >= 4 && p_atk <= 12);
    if (p_fin == 3) return (p_atk >= 4 && p_atk <= 14 && !p_ground);
    if (p_fin == 4) return ((p_atk & 7) == 4);               /* rajada: um acerto a cada 8 quadros */
    if (p_fin == 5) return (p_atk >= 5 && p_atk <= 9);      /* marretada do Chapolin */
    if (p_fin == 6) return (p_atk >= 8 && p_atk <= 13);     /* onda do pisao */
    return (p_atk >= 5 && p_atk <= 8);
}

s16 melee_reach(void)
{
    if (p_fin == 6) return 112;          /* pisao: 56 para cada lado (ver ax0) */
    if (p_fin == 4) return 44;
    if (p_fin == 5) return 46;
    if (p_fin) return 34;
    return 28;
}

u16 melee_dmg(void)
{
    if (ssj_t) {                           /* loiro: golpes mais fortes */
        if (p_fin == 6) return 4;
        if (p_fin) return 3;
        return 2;
    }
    if (p_fin == 5) return 2;
    if (p_fin == 6) return 3;
    if (p_fin == 4) return 1;
    if (p_fin) return 2;
    return 1;
}

u16 hm_st;
u16 ch_empty(void)                       /* Chapolin sem a marreta, soco comum (os chutes ja sao sem marreta) */
{
    if (outfit != 5) return 0;
    if (!hm_st) return 0;
    if (p_fin) return 0;
    if (p_thr) return 0;
    if (p_lvl) return 0;
    return 1;
}

u16 res_glow(void)                       /* brilho da resistencia da aura */
{
    if (!p_res) return 0;
    if (p_res > 270) return 1;
    if ((frame & 15) < 3) return 1;
    return 0;
}

/* solta o soco carregado: medio (curto, para no primeiro) ou grande (atravessa a tela) */
void fire_charge(void)
{
    u16 lvl;
    lvl = 0;
    if (big_ok && p_charge >= CH_BIG) lvl = 2;      /* roupa normal: poder ilimitado */
    else if (p_charge >= CH_MED) lvl = 1;
    p_charge = 0;
    if (lvl == 0) return;
    sfx((lvl == 2) ? SFX_SOCO_BIG : SFX_SOCO_MED);
    draw_hud();
    p_lvl = lvl;
    p_fin = 0;
    p_atk = 14;
    pj_lvl = lvl;
    pj_et = 0;
    pj_t = 0;
    pj_y = (py >> 4) + 6;
    if (p_face) { pj_x = (px >> 4) - 14; pj_v = (lvl == 2) ? -6 : -5; }
    else        { pj_x = (px >> 4) + 14; pj_v = (lvl == 2) ? 6 : 5; }
    pj_d = (lvl == 2) ? 320 : 120;
}

/* Mega Man: tiro de agua (1) ou jato grande (2) com o mesmo voo do soco de energia */
void fire_shot(u16 lvl)
{
    sfx((lvl == 2) ? SFX_SOCO_BIG : SFX_SOCO_MED);
    draw_hud();
    p_lvl = lvl;
    p_fin = 0;
    p_atk = 14;
    pj_lvl = lvl;
    pj_et = 0;
    pj_t = 0;
    pj_y = (py >> 4) + 6;
    if (p_face) { pj_x = (px >> 4) - 14; pj_v = (lvl == 2) ? -6 : -6; }
    else        { pj_x = (px >> 4) + 14; pj_v = (lvl == 2) ? 6 : 6; }
    pj_d = (lvl == 2) ? 320 : 200;
}

/* caixa do soco de energia em voo; devolve o dano (0 se nao acertou) */
u16 proj_hits(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    if (pj_v == 0) return 0;
    if (pj_x + 4 < bx1 && pj_x + 28 > bx0 && pj_y + 6 < by1 && pj_y + 26 > by0) {
        if (pj_lvl == 1) { pj_v = 0; pj_t = 10; return 2; }    /* medio: estoura no primeiro */
        return 3;
    }
    return 0;
}

void proj_update(void)
{
    s16 sx;
    if (pj_v) {
        pj_x += pj_v;
        if (pj_v > 0) pj_d -= pj_v; else pj_d += pj_v;
        if ((s16)pj_d <= 0 || pj_x < cam_x - 40 || pj_x > cam_x + 280) { pj_v = 0; pj_t = 0; }
    } else if (pj_t) {
        pj_t--;
    }
    sx = pj_x - cam_x;
    if (pj_v) spr(S_FX, sx, pj_y, (pj_lvl == 2) ? T_FIST2 : T_FIST1, 0x30 | (PAL_ENERGY << 1) | (pj_v < 0 ? 0x40 : 0), 1);
    else if (pj_t) spr(S_FX, sx, pj_y, (pj_t > 5) ? T_FIST3 : T_FIST4, 0x30 | (PAL_ENERGY << 1), 1);
    else spr_hide(S_FX);
}

/* ============================================================== ROUPAS */
void apply_outfit(u16 o)
{
    u16 k;
    head_src = 0;
    if (chr) o = 0;                      /* a mae e o pai nao tem roupas */
    pow_o[outfit] = p_pow;               /* cada roupa guarda a sua energia */
    p_pow = pow_o[o];
    outfit = o;
    for (k = 0; k < NB; k++) { ball_st[k] = 0; cat_st[k] = 0; }
    throw_n = 0; p_str = 0;
    if (ssj_t) { ssj_t = 0; pal_pend |= 4; }
    if (o == 5) {                        /* Chapolin: marreta bionica (socos de energia normais) */
        dante_src = (u8 *)&dante_ch; dante_xsrc = (u8 *)&dante_ch_x;
        dpal_src = (u8 *)&ch_pal; ghost_src = (u8 *)&ch_ghost;
        icon_src = (u8 *)&ch_icon;
        fx_src = 0;
    } else if (o == 4) {                 /* Dragon Ball: ki e Kamehameha */
        dante_src = (u8 *)&dante_db; dante_xsrc = (u8 *)&dante_db_x;
        dpal_src = (u8 *)&db_pal; ghost_src = (u8 *)&db_ghost;
        icon_src = (u8 *)&db_icon;
        fx_src = 0;                      /* o ki era feio: usa o soco de energia da roupa normal */
    } else if (o == 3) {                 /* Mega Man: pistola d'agua (tiros de agua no lugar dos socos de energia) */
        dante_src = (u8 *)&dante_mm; dante_xsrc = (u8 *)&dante_mm_x;
        dpal_src = (u8 *)&mm_pal; ghost_src = (u8 *)&mm_ghost;
        icon_src = (u8 *)&mm_icon;
        fx_src = (u8 *)&mm_fx;
    } else if (o == 2) {                 /* pirata: soco que estica (punho e braco no lugar dos socos de energia) */
        dante_src = (u8 *)&dante_pi; dante_xsrc = (u8 *)&dante_pi_x;
        dpal_src = (u8 *)&pi_pal; ghost_src = (u8 *)&pi_ghost;
        icon_src = (u8 *)&pi_icon;
        fx_src = (u8 *)&pi_fx;
    } else if (o == 1) {
        dante_src = (u8 *)&dante_tr; dante_xsrc = (u8 *)&dante_tr_x;
        dpal_src = (u8 *)&tr_pal; ghost_src = (u8 *)&tr_ghost;
        icon_src = (u8 *)&tr_icon;
        fx_src = (u8 *)&cats + (cat_i << 11);
    } else {
        dante_src = (u8 *)&dante; dante_xsrc = (u8 *)&dante_x;
        dpal_src = s_objpal; ghost_src = s_objpal + 160;
        icon_src = 0;
        fx_src = 0;
        head_src = 0;
        if (chr == 1) { dante_src = (u8 *)&dante_mae; dante_xsrc = (u8 *)&dante_mae_x; dpal_src = (u8 *)&mae_ppal; ghost_src = (u8 *)&mae_ghost; icon_src = (u8 *)&mae_icon; head_src = (u8 *)&mae_head; fx_src = (u8 *)&mae_chin; }
        if (chr == 2) { dante_src = (u8 *)&dante_pai; dante_xsrc = (u8 *)&dante_pai_x; dpal_src = (u8 *)&pai_ppal; ghost_src = (u8 *)&pai_ghost; icon_src = (u8 *)&pai_icon; head_src = (u8 *)&pai_head; }
        objr_pend = 1;
    }
    pal_pend |= 3;
    icon_pend = 1;
    fx_pend = 1;
    dante_cur = 0xFFFF;
    draw_hud();                          /* barra de energia aparece so com roupa especial */
}

/* soco que estica do pirata: distancia do punho (sobe ate 84 px e volta) */
s16 str_ext(void)
{
    if (!p_str) return 0;
    return (p_str > 14) ? (28 - p_str) * 6 : p_str * 6;
}

/* pulo na cabeca (bau do Parque, usa wjump_unlocked): caindo em cima do inimigo/chefe da dano e quica */
u16 stomp_hits(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    s16 pxp, ft;
    if (!wjump_unlocked) return 0;
    if (p_ground) return 0;
    if (vy <= 0) return 0;
    pxp = px >> 4;
    st_hit = 0;
    ft = (py >> 4) + FEET;
    if (pxp + HB_L >= bx1) return 0;
    if (pxp + HB_R <= bx0) return 0;
    if (ft < by0 - 2) return 0;
    if (ft > by0 + 16) return 0;
    vy = -((JUMP_V * 3) >> 2);             /* so quica: nao da dano, mas protege (18/10: o ataque deixava tudo facil) */
    p_dj = 0;
    p_airdash = 1;
    p_pnd = 0;
    st_safe = 12;
    st_hit = 1;
    sfx(SFX_PULO);
    return (by1 > 0) ? 0 : 0;
}

u16 str_hits(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    s16 fx, fy;
    if (!p_str || p_strhit || p_str < 4) return 0;
    fy = (py >> 4) + 14;
    if (p_face) fx = (px >> 4) - 6 - str_ext();
    else fx = (px >> 4) + 38 + str_ext() - 16;
    if (fx < bx1 && fx + 16 > bx0 && fy < by1 && fy + 14 > by0) {
        p_strhit = 1;
        sfx(SFX_ACERTA);
        return 2;
    }
    return 0;
}

/* braco esticado: pedacos de 16 px da mao ate o punho (sprites dos socos/bolas, livres nessa roupa) */
const u8 str_spr[6] = {S_FX, S_BIGFIST, 63, 64, 65, 66};
void str_draw(s16 sx, s16 sy)
{
    s16 e, x, hx;
    u16 k, n, a;
    e = str_ext();
    a = 0x30 | (PAL_DANTE << 1) | (p_face ? 0x40 : 0);
    hx = p_face ? sx + 8 : sx + 40 - 16;
    n = 0;
    if (p_fin == 4 && p_atk > 2) {               /* rajada: varios punhos esticados na frente */
        for (k = 0; k < 4; k++) {
            x = 14 + (((p_atk + k * 3) * 7) & 31) + k * 6;
            spr(str_spr[k], p_face ? hx - x : hx + x, sy + 6 + ((k * 9 + p_atk * 5) & 15), T_FIST0, a, 0);
        }
        spr_hide(str_spr[4]);
        spr_hide(str_spr[5]);
        return;
    }
    if (p_str && e > 0) {
        for (x = 0; x + 16 < e && n < 5; x += 16) {
            spr(str_spr[n], p_face ? hx - x : hx + x, sy + 14, T_FIST0 + 2, a, 0);
            n++;
        }
        spr(str_spr[n], p_face ? hx - e : hx + e - 16, sy + 14, T_FIST0, a, 0);
        n++;
    }
    for (k = n; k < 6; k++) spr_hide(str_spr[k]);
}

/* gatos que saem das bolas: caixa de acerto; devolve o dano */
u16 cat_hits(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    u16 k;
    for (k = 0; k < NB; k++) {
        if (cat_st[k] != 1) continue;
        if (cat_x[k] + 4 < bx1 && cat_x[k] + 28 > bx0 && GROUND_Y - 22 < by1 && GROUND_Y > by0) {
            cat_st[k] = 2;
            cat_t[k] = 14;
            sfx(SFX_ACERTA);
            return 2;
        }
    }
    return 0;
}

/* ===================================================== BOLA DE FUTEBOL (item do mapa) e LETRAS DO NOME */
#define N_FB  2
#define S_FB  83          /* 83-84: bolas */
#define S_LTR 85          /* letra escondida */
#define T_FB0 14
#define T_FB1 46
#define T_LTR 78          /* a letra da fase entra por DMA (tiles 78-79 e 94-95) */
#define S_HRT 89          /* coracao escondido */
#define T_HRT 160
s16 fb_x[N_FB], fb_y[N_FB], fb_vx[N_FB], fb_vy[N_FB];   /* em 1/16 de pixel */
u16 fb_on[N_FB], fb_cd[N_FB];
u16 letters, ltr_on, abil, hearts, pound_unlocked;
u16 hp_full(void);
void unlocks_apply(void);
s16 ltr_x, ltr_y, hrt_x, hrt_y;
u16 hrt_on;
/* x das bolas por area (0 = sem bola) */
const s16 fb_pos[34][2] = {{0, 0}, {260, 0}, {600, 0}, {0, 0}, {0, 0},
                           {0, 0}, {500, 0}, {0, 0}, {0, 0}, {0, 0},
                           {420, 0}, {0, 0}, {0, 0}, {0, 0},
                           {300, 0}, {0, 0}, {0, 0}, {0, 0},
                           {420, 0}, {0, 0}, {0, 0}, {0, 0},
                           {300, 0}, {0, 0}, {0, 0}, {0, 0},
                           {0, 0}, {0, 0}, {0, 0}, {0, 0}, {0, 0}, {0, 0}, {0, 0}, {0, 0}};
/* coracao escondido por fase (Escola..Minecraft): area, x, y.  Cada um: +2 de vida maxima */
const s16 hrt_tab[5][3] = {{3, 300, GROUND_Y - 156}, {7, 1460, GROUND_Y - 156}, {11, 620, GROUND_Y - 156},
                           {14, 700, GROUND_Y - 156}, {18, 1240, GROUND_Y - 156}};   /* (13) Praia, Shopping e Minecraft longe de apoio: so com pulo duplo */   /* alto: pede pulo duplo (Shopping) */
/* letra escondida por fase: area, x, y.  O na Cidade, D na Escola, A na Praia (N, T, Z nas proximas) */
#define N_LTR_STAGES 6
const s16 ltr_tab[N_LTR_STAGES][3] = {{1, 1010, GROUND_Y - 104}, {3, 1232, GROUND_Y - 150}, {7, 944, GROUND_Y - 112},
                                      {11, 272, GROUND_Y - 120}, {15, 980, GROUND_Y - 96},
                                      {18, 688, GROUND_Y - 150}};
const u16 ltr_txt[6] = {TXT_LTR0, TXT_LTR1, TXT_LTR2, TXT_LTR3, TXT_LTR4, TXT_LTR5};

void hrt_reset(void)
{
    u16 k;
    if (cur_stage < 2) return;
    if (cur_stage > 6) return;
    k = cur_stage - 2;
    if (hrt_tab[k][0] != cur_area) return;
    if (hearts & (1 << k)) return;
    hrt_on = 1;
    hrt_x = hrt_tab[k][1];
    hrt_y = hrt_tab[k][2];
}

void fb_reset(void)
{
    u16 k;
    for (k = 0; k < N_FB; k++) {
        fb_on[k] = (fb_pos[cur_area][k] != 0);
        fb_x[k] = fb_pos[cur_area][k] << 4;
        fb_y[k] = (GROUND_Y - 16) << 4;
        fb_vx[k] = 0; fb_vy[k] = 0; fb_cd[k] = 0;
        spr_hide(S_FB + k);
    }
    hrt_on = 0;
    spr_hide(S_HRT);
    hrt_reset();
    ltr_on = 0;
    spr_hide(S_LTR);
    k = cur_stage - 1;
    if (k >= N_LTR_STAGES) return;
    if (ltr_tab[k][0] != cur_area) return;
    if (letters & (1 << k)) return;
    ltr_on = 1;
    ltr_x = ltr_tab[k][1];
    ltr_y = ltr_tab[k][2];
}

/* ===================================================== MARRETA DO CHAPOLIN (X joga; so volta passando por cima) */
#define S_HAM 90
#define T_HAM 162
u16 hm_cd;                        /* hm_st: 0 na mao, 1 voando, 2 caida no chao */
s16 hm_x, hm_y, hm_vx, hm_vy;     /* x, y em 1/16 de pixel */

void hammer_reset(void)
{
    hm_st = 0; hm_cd = 0;
    spr_hide(S_HAM);
}

void hammer_throw(void)
{
    hm_st = 1;
    hm_cd = 0;
    hm_y = ((py >> 4) + 10) << 4;
    if (p_face) { hm_x = ((px >> 4) - 2) << 4; hm_vx = -60; }
    else        { hm_x = ((px >> 4) + 18) << 4; hm_vx = 60; }
    hm_vy = -56;
}

u16 hm_hits(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    s16 x, y;
    if (hm_st != 1 || hm_cd) return 0;
    x = hm_x >> 4;
    y = hm_y >> 4;
    if (x + 1 < bx1 && x + 15 > bx0 && y + 1 < by1 && y + 15 > by0) {
        hm_cd = 12;
        hm_vx = (hm_vx > 0) ? -16 : 16;    /* bate e quica para tras */
        hm_vy = -40;
        sfx(SFX_ACERTA);
        return 3;
    }
    return 0;
}

void hammer_update(void)
{
    s16 x, y, sx;
    u16 f;
    if (hm_cd) hm_cd--;
    if (outfit != 5) hm_st = 0;
    if (hm_st == 0) { spr_hide(S_HAM); return; }
    x = hm_x >> 4;
    y = hm_y >> 4;
    if (hm_st == 1) {
        hm_vy += 5;
        if (hm_vy > 96) hm_vy = 96;
        if (flags_at(x + 8 + ((hm_vx > 0) ? 8 : -8), y + 8) & 1) hm_vx = 0;   /* bateu na parede */
        hm_x += hm_vx;
        hm_y += hm_vy;
        x = hm_x >> 4;
        y = hm_y >> 4;
        if (hm_vy > 0) {
            f = flags_at(x + 8, y + 16);
            if (f & 1) {
                hm_y = ((y + 16) & ~15) - 16;
                hm_y <<= 4;
                hm_st = 2;
                sfx(SFX_PULO);
                if (f & 8) hm_st = 0;          /* caiu na lava: volta para a mao */
            }
        }
        if (y > 240) hm_st = 0;                /* sumiu: volta para a mao */
        if (x < cam_x - 120) hm_st = 0;
        if (x > cam_x + 376) hm_st = 0;
    } else if (touches_dante(x, x + 16, y, y + 16)) {
        hm_st = 0;                             /* passou por cima: pegou a marreta */
        sfx(SFX_VIDA);
    }
    if (hm_st == 0) { spr_hide(S_HAM); return; }
    sx = x - cam_x;
    if (hm_st == 1) f = (frame >> 1) & 3; else f = 0;
    spr(S_HAM, sx, y, T_HAM, 0x30 | (PAL_DANTE << 1) | ((f & 1) ? 0x40 : 0) | ((f & 2) ? 0x80 : 0), 0);
}

/* bola rolando rapido machuca (inimigo ou chefe) e volta quicando */
u16 fb_hits(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    u16 k;
    s16 x, y;
    k = hm_hits(bx0, bx1, by0, by1);
    if (k) return k;
    for (k = 0; k < N_FB; k++) {
        if (!fb_on[k]) continue;
        if (fb_vx[k] < 40 && fb_vx[k] > -40) continue;
        x = fb_x[k] >> 4;
        y = fb_y[k] >> 4;
        if (x + 2 < bx1 && x + 14 > bx0 && y + 2 < by1 && y + 14 > by0) {
            fb_vx[k] = (fb_vx[k] > 0) ? -20 : 20;
            fb_vy[k] = -44;
            sfx(SFX_ACERTA);
            return 2;
        }
    }
    return 0;
}

void fb_update(void)
{
    u16 k, on;
    s16 x, y, pxp, pyp, d, lim0, lim1;
    if (in_room) {
        for (k = 0; k < N_FB; k++) spr_hide(S_FB + k);
        spr_hide(S_LTR);
        return;
    }
    pxp = px >> 4;
    pyp = py >> 4;
    on = melee_on();
    lim0 = 0; lim1 = LEVEL_PX - 16;
    if (s_one || phase == PH_BOSS) { lim0 = ARENA_X; lim1 = ARENA_X + 240; }
    for (k = 0; k < N_FB; k++) {
        if (!fb_on[k]) { spr_hide(S_FB + k); continue; }
        x = fb_x[k] >> 4;
        y = fb_y[k] >> 4;
        if (fb_cd[k]) fb_cd[k]--;
        if (fb_cd[k] == 0 && p_hp) {
            d = (x + 8) - (pxp + 16);
            if (on && pyp + FEET > y && pyp + 8 < y + 16
                && ((p_face && d < 6 && d > -40) || (!p_face && d > -6 && d < 40))) {
                fb_vx[k] = p_face ? -96 : 96;            /* chute/soco: a bola vira arma */
                fb_vy[k] = -40;
                if (p_fin == 1 || p_fin == 3) fb_vy[k] = -80;
                if (p_fin == 2) fb_vy[k] = 0;
                fb_cd[k] = 12;
                sfx(SFX_SOCO_MED);
            } else if (pxp + HB_L < x + 14 && pxp + HB_R > x + 2 && pyp + FEET > y + 4 && pyp + HB_T < y + 16) {
                if (pxp + 16 < x + 8) { if (fb_vx[k] < 34) fb_vx[k] = p_dash ? 96 : 34; }   /* encostou: conduz */
                else                  { if (fb_vx[k] > -34) fb_vx[k] = p_dash ? -96 : -34; }
                if (p_dash) { fb_vy[k] = -48; fb_cd[k] = 12; sfx(SFX_SOCO_MED); }
            }
        }
        fb_vy[k] += 4;
        fb_y[k] += fb_vy[k];
        if (fb_y[k] >= ((GROUND_Y - 16) << 4)) {
            fb_y[k] = (GROUND_Y - 16) << 4;
            if (fb_vy[k] > 28) fb_vy[k] = -(fb_vy[k] >> 1);   /* quica */
            else fb_vy[k] = 0;
            if (fb_vx[k] > 0) fb_vx[k]--;             /* atrito no chao */
            else if (fb_vx[k] < 0) fb_vx[k]++;
        }
        fb_x[k] += fb_vx[k];
        x = fb_x[k] >> 4;
        if (x < lim0) { fb_x[k] = lim0 << 4; fb_vx[k] = -fb_vx[k]; }
        if (x > lim1) { fb_x[k] = lim1 << 4; fb_vx[k] = -fb_vx[k]; }
        x = (fb_x[k] >> 4) - cam_x;
        spr(S_FB + k, x, fb_y[k] >> 4, ((fb_x[k] >> 7) & 1) ? T_FB1 : T_FB0, 0x20 | (3 << 1), 0);
    }
    if (ltr_on) {
        if (touches_dante(ltr_x, ltr_x + 16, ltr_y, ltr_y + 16)) {
            ltr_on = 0;
            letters |= 1 << (cur_stage - 1);
            spr_hide(S_LTR);
            sfx(SFX_PODER);
            boom_at(ltr_x, ltr_y);
            msg_show(ltr_txt[cur_stage - 1]);
            msg_t = 0;
        } else {
            spr(S_LTR, ltr_x - cam_x, ltr_y + bob[(frame >> 3) & 7], T_LTR, 0x30 | (3 << 1), 0);
        }
    }
    if (hrt_on) {
        if (touches_dante(hrt_x, hrt_x + 16, hrt_y, hrt_y + 16)) {
            hrt_on = 0;
            hearts |= 1 << (cur_stage - 2);
            spr_hide(S_HRT);
            sfx(SFX_VIDA);
            boom_at(hrt_x, hrt_y);
            p_max = hp_full();
            p_hp = p_max;
            draw_hud();
            msg_show(TXT_HEART);
            msg_t = 0;
        } else {
            spr(S_HRT, hrt_x - cam_x, hrt_y + bob[((frame >> 3) + 3) & 7], T_HRT, 0x30 | (3 << 1), 0);
        }
    }
}

u16 balls_busy(void)
{
    u16 k;
    for (k = 0; k < NB; k++) if (ball_st[k] || cat_st[k]) return 1;
    return 0;
}

/* n bolas: 1 normal; 3 no carregado (arcos de forca diferente) */
void throw_ball(u16 n)
{
    u16 k;
    for (k = 0; k < n; k++) {
        ball_st[k] = 1;
        ball_t[k] = 0;
        ball_y[k] = (py >> 4) + 10;
        if (p_face) { ball_x[k] = (px >> 4) - 4; ball_vx[k] = -2 - k; }
        else        { ball_x[k] = (px >> 4) + 24; ball_vx[k] = 2 + k; }
        ball_vy[k] = -20 - (k << 3);
    }
}

void cat_update(void)
{
    s16 sx;
    u16 a, t, k, sb, sc;
    if (outfit == 2) return;                     /* pirata usa esses sprites para o braco */
    for (k = 0; k < NB; k++) {
        if (ball_st[k] == 1) {                    /* bola em arco */
            ball_x[k] += ball_vx[k];
            ball_vy[k] += 4;
            ball_y[k] += ball_vy[k] >> 4;
            ball_t[k]++;
            if (ball_y[k] >= GROUND_Y - 16 || ball_t[k] > 40) { ball_st[k] = 2; ball_t[k] = 8; sfx(SFX_BIPE); }
        } else if (ball_st[k] == 2) {             /* bola abre: sai o gato */
            if (--ball_t[k] == 0) {
                ball_st[k] = 0;
                cat_st[k] = 1;
                cat_t[k] = 110;
                cat_x[k] = ball_x[k] - 8;
                cat_dir[k] = (ball_vx[k] < 0);
            }
        }
        if (cat_st[k] == 1) {
            cat_x[k] += cat_dir[k] ? -3 : 3;
            if (--cat_t[k] == 0 || cat_x[k] < cam_x - 40 || cat_x[k] > cam_x + 280) cat_st[k] = 0;
        } else if (cat_st[k] == 2) {
            if (--cat_t[k] == 0) cat_st[k] = 0;
        }
        sb = k ? S_BALL2 + k - 1 : S_FX;
        sc = k ? S_BALL2 + 1 + k : S_BIGFIST;
        if (ball_st[k]) {
            sx = ball_x[k] - cam_x;
            spr(sb, sx, ball_y[k], (ball_st[k] == 1) ? 74 : 76, 0x30 | (PAL_FOOD << 1), 0);
        } else if (outfit == 1 || k) {
            spr_hide(sb);
        }
        if (cat_st[k]) {
            sx = cat_x[k] - cam_x;
            a = 0x30 | (PAL_FOOD << 1) | (cat_dir[k] ? 0x40 : 0);
            if (cat_st[k] == 2) t = k ? cat_t0[k] : 70;
            else t = (((cat_t[k] + k * 3) >> 2) & 1) ? cat_t1[k] : cat_t0[k];
            spr(sc, sx, GROUND_Y - 32 - (k << 2), t, a, 1);
        } else if (outfit == 1 || k) {
            spr_hide(sc);
        }
    }
}

void player_hurt(s16 from_x, u16 dmg)
{
    if (ssj_t) return;                    /* Dragon Ball loiro: nao toma dano */
    if (st_safe) return;                  /* acabou de pisar na cabeca de alguem */
    sfx(SFX_DANO);
    if (p_res) dmg = (dmg + 1) >> 1;      /* resistencia da aura (roupa normal): metade do dano */
    p_pnd = 0;
    if (p_hp <= dmg) p_hp = 0;
    else p_hp -= dmg;
    draw_hud();
    p_atk = 0;
    p_dash = 0;
    p_mode = M_NORMAL;
    p_charge = 0;
    if (p_hp == 0) {
        phase = PH_DEAD;
        timer = 0;
        vy = -100;
        return;
    }
    p_inv = 90;
    p_hurt = 14;
    if ((px >> 4) < from_x) knock = -KNOCK_V;
    else knock = KNOCK_V;
    vy = -60;
}

/* encostado numa parede no ar? 1 = parede a direita, 2 = a esquerda */
u16 wall_touch(void)
{
    s16 x, y;
    x = px >> 4;
    y = py >> 4;
    if (flags_at(x + HB_R + 3, y + 24) & 1) return 1;
    if (flags_at(x + HB_R + 3, y + 40) & 1) return 1;
    if (flags_at(x + HB_L - 3, y + 24) & 1) return 2;
    if (flags_at(x + HB_L - 3, y + 40) & 1) return 2;
    return 0;
}

void player_update(void)
{
    s16 x, y, nx, ny, fy, top;
    u16 f, k, t;

    if (st_safe) st_safe--;
    if (p_inv) p_inv--;
    if (p_atk) p_atk--;
    if (p_combo_t) p_combo_t--;
    if (p_str) p_str--;
    if (tap_t) tap_t--;
    if (p_jbuf) p_jbuf--;
    if (p_dashcd) p_dashcd--;
    if (ghost_t) ghost_t--;
    if (p_res) p_res--;
    if (ssj_t) {                                 /* Dragon Ball loiro: acaba e volta ao normal */
        ssj_t--;
        if ((ssj_t & 15) == 0) draw_hud();
        if (ssj_t == 0) {
            dante_src = (u8 *)&dante_db; dante_xsrc = (u8 *)&dante_db_x;
            dpal_src = (u8 *)&db_pal;
            icon_src = (u8 *)&db_icon; icon_pend = 1;
            pal_pend |= 5;
            dante_cur = 0xFFFF;
            draw_hud();
        }
    }
    if (p_pnd && p_ground) {                     /* pisao chegou no chao: onda para os dois lados */
        p_pnd = 0;
        p_fin = 6; p_lvl = 0; p_thr = 0;
        p_atk = 14;
        boom_at((px >> 4) - 24, (py >> 4) + 24);
        sfx(SFX_EXPLODE);
        hitstop = 3;
    }

    /* ---- comandos */
    if (tf_t) {                                  /* transformacao: parado ate a roupa trocar */
        vx = 0;
        tf_t++;
        if (tf_t >= N_TF * 3) {                   /* meio segundo (era 1,7 s: demorava demais) */
            tf_t = 0;
            apply_outfit(tf_to);
            boom_at((px >> 4), (py >> 4) + 8);
        }
    } else if (p_hurt) {
        p_hurt--;
        vx = knock;
    } else if (phase != PH_PLAY && phase != PH_BOSS && phase != PH_WIN) {
        vx = 0;
        p_dash = 0;
        p_mode = M_NORMAL;
    } else if (p_mode == M_DANCE) {
        vx = 0;
        p_dance_t++;
        if (p_dance_t >= 18 * DANCE_UNIT) p_mode = M_NORMAL;
        if (pad & (KEY_LEFT | KEY_RIGHT | KEY_B | KEY_Y | KEY_A)) p_mode = M_NORMAL;
    } else if (p_mode == M_AURA) {
        /* farmando aura: parado, carregando enquanto segura Y; tambem enche o poder */
        vx = 0;
        p_aura_f++;
        if (pad & KEY_Y) {
            if (p_charge < 250) p_charge++;
            if (p_charge == CH_MED) sfx(SFX_BIPE);                    /* (13) avisa: soco medio pronto */
            if (outfit == 0 && p_charge == CH_BIG) sfx(SFX_CHECK);   /* soco grande pronto */
            if (outfit == 0 && p_charge >= AURA_FULL && phase != PH_WIN) {   /* farmou: resistencia por 10 s */
                if (p_res < 290) sfx(SFX_CHECK);
                p_res = 300;
            }
            if (pad & (KEY_LEFT | KEY_RIGHT)) p_mode = M_NORMAL;     /* anda sem perder a carga */
            if (padn & KEY_B) { p_mode = M_NORMAL; p_jbuf = 6; }
        } else {
            p_mode = M_NORMAL;
            if (outfit == 0) fire_charge();
            /* outras roupas: a carga fica e no quadro seguinte o soltar de cada roupa (loiro, tiro, bolas, rajada,
               marreta) acontece como se nao tivesse entrado na aura */
        }
    } else {
        if (p_dash) {
            p_dash--;
            if (p_face) vx = -DASH_V;
            else vx = DASH_V;
            vy = 0;
        } else {
            vx = 0;
            if (pad & KEY_LEFT)  { vx = -WALK_V; p_face = 1; }
            if (pad & KEY_RIGHT) { vx = WALK_V;  p_face = 0; }
            if (p_fin == 2 && p_atk > 3) vx = p_face ? -WALK_V - (WALK_V >> 1) : WALK_V + (WALK_V >> 1);
            if (p_fin == 4 && p_atk > 2) vx = p_face ? -(WALK_V >> 1) : (WALK_V >> 1);   /* rajada: vai andando e socando */
            if (p_wj) { p_wj--; vx = p_face ? -WALK_V : WALK_V; }                     /* pulo na parede: empurra para longe */
            if (p_pnd) { vx = 0; vy = 150; }                                          /* pisao: cai reto e rapido */
        }
        if (padn & KEY_B) p_jbuf = 6;
        if ((padn & (KEY_L | KEY_R)) && (outfit_unlocked & 0x3E) && p_dash == 0) {   /* tambem no ar */
            tf_t = 1;                            /* L/R: troca de roupa (com transformacao), passando pelas liberadas */
            tf_to = outfit;
            do {
                if (padn & KEY_R) tf_to = (tf_to == 5) ? 0 : tf_to + 1;
                else tf_to = (tf_to == 0) ? 5 : tf_to - 1;
            } while (tf_to && !(outfit_unlocked & (1 << tf_to)));
            dpal_src = (u8 *)&tf_pal;
            pal_pend = 1;
            p_charge = 0;
            sfx(SFX_PODER);
        }
        if ((padn & KEY_Y) && p_atk < 4) {      /* combo: Y, Y, Y (o 3o e o golpe final) */
            if (p_combo_t) p_combo++; else p_combo = 0;
            p_lvl = 0;
            p_thr = 0;
            p_charge = big_ok ? 1 : 0;           /* sem o Six Seven nao carrega */
            if (!p_ground && pound_unlocked && (pad & KEY_DOWN)) {   /* no ar, baixo + Y: pisao (poder do Minecraft) */
                p_pnd = 1;
                p_fin = 0; p_atk = 0;
                p_combo = 0; p_combo_t = 0;
                p_charge = 0;
                sfx(SFX_SOCO_BIG);
            } else if (!p_ground) {              /* no ar: voadora */
                p_fin = 3;
                p_atk = 16;
                p_combo = 0; p_combo_t = 0;
                sfx(SFX_SOCO_MED);
            } else if (pad & KEY_DOWN) {   /* baixo + Y: rasteira (escorrega para a frente) */
                p_fin = 2;
                p_atk = 16;
                p_combo = 0; p_combo_t = 0;
                sfx(SFX_SOCO_MED);
            } else if (outfit == 5 && hm_st == 0) {
                p_fin = 5;                       /* Chapolin com a marreta na mao: Y = marretada */
                p_atk = 16;
                p_combo = 0; p_combo_t = 0;
                sfx(SFX_SOCO_BIG);
            } else if (p_combo >= 2) {
                p_combo = 0;
                p_combo_t = 0;
                p_fin = 1;                       /* golpe final (chute): mais forte e alcanca mais longe */
                p_atk = 12;
                sfx(SFX_SOCO_MED);
            } else {
                p_fin = 0;
                p_atk = 10;
                p_combo_t = 24;
                if (outfit == 3 && pj_v == 0 && pj_t == 0) fire_shot(1);   /* Mega Man: os socos do combo saem como tiro do canhao (sem gastar energia) */
                else sfx(SFX_SOCO);
            }
        } else if ((pad & KEY_Y) && p_charge) {
            if (p_charge < 250) p_charge++;
            if (p_charge == CH_MED) sfx(SFX_BIPE);                    /* (13) avisa: soco medio pronto */
            if (big_ok && outfit == 0 && p_charge == CH_BIG) sfx(SFX_CHECK);   /* soco grande pronto */
            if (aura_ok && p_charge > CH_HOLD && p_ground && p_dash == 0 && p_jbuf == 0
                && !(pad & (KEY_LEFT | KEY_RIGHT))) {
                p_mode = M_AURA;                 /* parado: pose de farmar aura */
                p_aura_f = 0;
            }
        }
        if (outfit == 2) {                       /* pirata */
            if (!(pad & KEY_Y) && p_charge) {    /* carregado (Six Seven): rajada de socos esticados */
                if (p_charge >= CH_MED && p_pow >= 3) {
                    p_pow -= 3;
                    draw_hud();
                    p_fin = 4; p_lvl = 0; p_thr = 0;
                    p_atk = 40;
                    sfx(SFX_SOCO_BIG);
                }
                p_charge = 0;
            }
            if ((padn & KEY_X) && p_atk < 4 && !p_str && p_pow >= 1) {   /* X: soco que estica */
                p_pow -= 1;
                draw_hud();
                p_str = 28;
                p_strhit = 0;
                sfx(SFX_SOCO_MED);
            }
        }
        if (outfit == 5) {                       /* Chapolin */
            if (!(pad & KEY_Y) && p_charge) {    /* carregado (Six Seven): gira a marreta andando (varios acertos) */
                if (p_charge >= CH_MED && p_pow >= 3) {
                    p_pow -= 3;
                    draw_hud();
                    p_fin = 4; p_lvl = 0; p_thr = 0;
                    p_atk = 40;
                    sfx(SFX_SOCO_BIG);
                }
                p_charge = 0;
            }
            if ((padn & KEY_X) && p_atk < 4 && hm_st == 0) {   /* X: joga a marreta (so volta passando por cima) */
                hammer_throw();
                p_fin = 0; p_lvl = 0; p_thr = 1;
                p_atk = 12;
                sfx(SFX_SOCO_BIG);
            }
        }
        if (outfit == 4 && !(pad & KEY_Y) && p_charge) {   /* Dragon Ball carregado: fica loiro */
            if (p_charge >= CH_MED && p_pow >= 3 && !ssj_t) {
                p_pow -= 3;
                ssj_t = SSJ_LEN;
                dante_src = (u8 *)&dante_ssj; dante_xsrc = (u8 *)&dante_ssj_x;
                dpal_src = (u8 *)&ssj_pal;
                icon_src = (u8 *)&ssj_icon; icon_pend = 1;
                pal_pend |= 5;
                dante_cur = 0xFFFF;
                sfx(SFX_PODER);
                boom_at((px >> 4) + 8, (py >> 4) + 8);
                draw_hud();
            }
            p_charge = 0;
        }
        if (outfit == 3 || outfit == 4) {        /* Mega Man (agua) e Dragon Ball (ki): mesmo esquema de tiro */
            if (!(pad & KEY_Y) && p_charge) {    /* carregado (Six Seven): jato grande que atravessa */
                if (p_charge >= CH_MED && p_pow >= 3 && pj_v == 0) { p_pow -= 3; p_charge = CH_BIG; fire_shot(2); }
                p_charge = 0;
            }
            if ((padn & KEY_X) && p_atk < 4 && pj_v == 0 && p_pow >= 1) {   /* X: tiro de agua */
                p_pow -= 1;
                fire_shot(1);
            }
        }
        if (outfit == 1) {
            if (!(pad & KEY_Y) && p_charge) {    /* treinador carregado (Six Seven): 3 bolas */
                if (!balls_busy() && !throw_n) {
                    if (p_charge >= CH_MED && p_pow >= 3) {
                        p_pow -= 3; throw_n = 3; sfx(SFX_SOCO_BIG);
                        cat_j[1] = (cat_i + 2) & 3; cat_j[2] = (cat_i + 3) & 3;   /* (cat_i + 1 e o da bola do meio) */
                        cat3_pend = 1;
                    }
                    if (throw_n) {
                        draw_hud();
                        p_thr = 1; p_fin = 0; p_lvl = 0;
                        p_atk = 12;
                        cat_i = (cat_i + 1) & 3;
                        fx_src = (u8 *)&cats + (cat_i << 11);
                        fx_pend = 1;
                    }
                }
                p_charge = 0;
            }
            if ((padn & KEY_X) && p_atk < 4 && !balls_busy() && !throw_n && p_pow >= 1) {   /* X: bola normal */
                p_pow -= 1;
                draw_hud();
                throw_n = 1;
                p_thr = 1; p_fin = 0; p_lvl = 0;
                p_atk = 12;
                cat_i = (cat_i + 1) & 3;
                fx_src = (u8 *)&cats + (cat_i << 11);
                fx_pend = 1;
                sfx(SFX_SOCO);
            }
            if (p_atk == 8 && throw_n) { throw_ball(throw_n); throw_n = 0; }
        }
        if (!(pad & KEY_Y) && p_charge) fire_charge();
        if ((padn & KEY_X) && outfit == 0 && p_ground && p_dash == 0) {
            p_mode = M_DANCE;
            p_dance_t = 0;
        }
        k = 0;                                   /* frente duas vezes rapido tambem da o dash */
        if (padn & (KEY_LEFT | KEY_RIGHT)) {
            t = (padn & KEY_LEFT) ? 1 : 2;
            if (tap_t && tap_d == t && p_ground) k = 1;
            tap_t = 14;
            tap_d = t;
        }
        if (((padn & KEY_A) || k) && dash_ok && p_dashcd == 0 && (p_ground || (p_airdash && airdash_unlocked))) {   /* dash no ar: poder do Bluey Exe */
            p_dash = DASH_LEN;
            p_dashcd = 30;
            ghost_t = DASH_LEN + 8;
            if (!p_ground) p_airdash = 0;
        }
        if (p_ground) p_dj = 0;
        if (p_jbuf && p_coyote) {
            vy = -JUMP_V;
            sfx(SFX_PULO);
            p_jbuf = 0;
            p_coyote = 0;
            p_dash = 0;
        } else if (0 && (padn & KEY_B) && (k = wall_touch()) != 0) {   /* pulo na parede: retirado (18/10, nenhuma fase tem parede) */
            vy = -JUMP_V;
            p_face = (k == 1);
            p_wj = 10;
            p_dj = 0;
            p_jbuf = 0;
            sfx(SFX_PULO);
            boom_at((px >> 4) + (k == 1 ? 20 : 0), (py >> 4) + 20);
        } else if ((padn & KEY_B) && !p_ground && !p_coyote && djump_unlocked && !p_dj) {   /* pulo duplo: poder do Shin */
            vy = -JUMP_V + (JUMP_V >> 3);
            p_dj = 1;
            p_jbuf = 0;
            ghost_t = 12;
            sfx(SFX_PULO);
        }
        if (vy < -JUMP_CUT && !(pad & KEY_B)) vy = -JUMP_CUT;
    }

    /* ---- horizontal */
    nx = px + vx;
    p_wet = (cur_stage == 3 && p_ground && (flags_at((px >> 4) + 16, (py >> 4) + FEET + 2) & 4));
    if (p_ground && (flags_at((px >> 4) + 16, (py >> 4) + FEET + 2) & 8)) {   /* lava / campo de energia: queima e pula */
        if (p_inv == 0) player_hurt((px >> 4) + 16, 2);
        vy = -96;
        p_ground = 0;
        boom_at((px >> 4), (py >> 4) + 30);
    }
    if (p_wet) nx = px + (vx >> 1);   /* agua rasa: devagar, com as pernas dentro da agua */
    if (p_ground) { if (flags_at((px >> 4) + 16, (py >> 4) + FEET + 2) & 16) nx += 24; }   /* esteira: empurra para a direita */
    if (nx < 0) nx = 0;
    if ((phase >= PH_BOSSIN || s_one) && nx < ((ARENA_X - 6) << 4)) nx = (ARENA_X - 6) << 4;   /* arena/sala fechada */
    if (nx > ((LEVEL_PX - 32) << 4)) nx = ((LEVEL_PX - 32) << 4);
    x = nx >> 4;
    y = py >> 4;
    if (vx > 0) {
        if ((flags_at(x + HB_R, y + HB_T) | flags_at(x + HB_R, y + 24) | flags_at(x + HB_R, y + 36) | flags_at(x + HB_R, y + 47)) & 1) {
            x = (((x + HB_R) >> 4) << 4) - HB_R - 1;
            nx = x << 4;
        }
    } else if (vx < 0) {
        if ((flags_at(x + HB_L, y + HB_T) | flags_at(x + HB_L, y + 24) | flags_at(x + HB_L, y + 36) | flags_at(x + HB_L, y + 47)) & 1) {
            x = ((((x + HB_L) >> 4) + 1) << 4) - HB_L;
            nx = x << 4;
        }
    }
    px = nx;

    /* ---- vertical */
    if (p_dash == 0) {
        vy += GRAV;
        if (vy > MAX_FALL) vy = MAX_FALL;
    }
    ny = py + vy;
    if (ny < 0) {
        ny = 0;
        if (vy < 0) vy = 0;
    }
    y = ny >> 4;
    p_ground = 0;
    if (vy >= 0) {
        fy = y + FEET;
        top = (fy >> 4) << 4;
        f = flags_at(x + HB_L, fy) | flags_at(x + HB_R, fy);
        if ((f & 1) || ((f & 2) && ((py >> 4) + FEET <= top))) {
            ny = (top - FEET) << 4;
            vy = 0;
            p_ground = 1;
        }
    } else {
        if ((flags_at(x + HB_L, y + HB_T) | flags_at(x + HB_R, y + HB_T)) & 1) {
            y = ((((y + HB_T) >> 4) + 1) << 4) - HB_T;
            ny = y << 4;
            vy = 0;
        }
    }
    py = ny;

    if (p_ground) {
        p_coyote = 6;
        p_airdash = 1;
    } else if (p_coyote) {
        p_coyote--;
    }
}

void player_draw(void)
{
    s16 sx, sy, gx;
    u16 f, i, t, flip, ghost, au;

    if (s_auto && phase == PH_PLAY) {             /* no triciclo: o Dante vai desenhado junto (area do chefe) */
        for (i = 0; i < 12; i++) spr_hide(S_DANTE + i);
        return;
    }
    sx = (px >> 4) - cam_x;
    sy = py >> 4;
    if (p_wet) sy += 18;                         /* na agua: afunda e a agua (prioridade alta) cobre as pernas */
    flip = p_face;
    ghost = 0;
    au = 0;

    if (tf_t) {
        i = (tf_t - 1) / 3;
        if (i >= N_TF) i = N_TF - 1;
        f = F_TF0 + i;
    } else if (intro_on) {
        f = intro_f;                                       /* abertura: sentado comendo, derrubado, tonto */
    } else if (phase == PH_DEAD || phase == PH_OVER) {
        f = F_KNOCK;
    } else if (p_hurt && phase >= PH_SAHUR) {
        if (py < ((GROUND_Y - FEET) << 4)) f = F_KNOCK;   /* derrubado pelo aviao */
        else f = F_KO;
    } else if (p_hurt) {
        f = F_HURT;
    } else if (phase == PH_FLEE && cut_t < 50) {
        f = F_DIZZY;                                       /* levantando tonto */
    } else if (cs_walk) {
        f = F_RUN0 + ((p_run >> 2) & 3);
    } else if (phase == PH_TALK) {
        f = dlg_dpose[dlg_i];
    } else if (p_mode == M_DANCE) {
        f = F_DANCE;
        t = p_dance_t;
        i = 0;
        while (i < 5 && t >= dance_len[i]) { t -= dance_len[i]; i++; }
        flip = i & 1;              /* um lado, depois o espelho */
    } else if (p_mode == M_AURA) {
        i = p_aura_f >> 3;
        while (i >= 6) i -= 6;
        f = F_AURA0 + i;
        au = 1;                                   /* brilho da aura atras (aura_draw) */
    } else if (p_dash) {
        f = F_DASH;
    } else if (p_pnd) {
        f = F_AIRK;                                   /* pisao: caindo */
    } else if (p_fin == 6 && p_atk > 2) {
        f = F_SWEEP0;                                 /* pisao: bateu no chao */
    } else if (outfit == 2 && p_str) {
        f = F_MED;                                    /* pirata: braco esticado */
    } else if (outfit == 2 && p_fin == 4 && p_atk > 2) {
        f = (p_atk & 4) ? F_BIG : F_JAB;              /* pirata: rajada (alterna os bracos) */
    } else if (outfit == 5 && p_fin == 4 && p_atk > 2) {
        f = hm_st ? F_KICK1 : F_ANGRYPH;              /* Chapolin: gira a marreta (sem ela: giro de chute) */
        flip = ((p_atk >> 2) & 1) ? !p_face : p_face;
    } else if (p_fin == 5 && p_atk > 2) {
        f = (p_atk > 9) ? F_MED : F_BIG;              /* marretada: levanta e bate */
    } else if (outfit == 5 && p_thr && p_atk > 2) {
        f = (p_atk > 8) ? F_BIG : F_PHONE;            /* Chapolin: levanta e joga a marreta (quadro do celular = arremesso) */
    } else if (outfit == 1 && p_thr && p_atk > 2) {
        f = (p_atk > 8) ? F_BIG : F_MED;              /* treinador: prepara e arremessa */
    } else if (p_atk > 2 && p_lvl == 2) {
        f = F_BIG;
    } else if (p_atk > 2 && p_lvl == 1) {
        f = F_MED;
    } else if (p_atk > 2 && ch_empty()) {
        f = F_PHONE;                              /* Chapolin sem a marreta: soco de mao vazia */
    } else if (p_atk > 2 && p_fin == 1) {
        f = (p_atk > 8) ? F_KICK0 : F_KICK1;      /* golpe final do combo: chute */
    } else if (p_atk > 2 && p_fin == 2) {
        f = (p_atk > 11) ? F_SWEEP0 : F_SWEEP1;   /* rasteira */
    } else if (p_atk > 2 && p_fin == 3 && !p_ground) {
        f = F_AIRK;                               /* voadora */
    } else if (p_atk > 2) {
        f = F_JAB;
    } else if (!p_ground) {
        f = F_JUMP;
    } else if (vx) {
        p_run++;
        f = F_RUN0 + ((p_run >> 2) & 3);
    } else {
        if (frame & 32) f = F_IDLE1;
        else f = F_IDLE0;
    }
    dante_want = f;
    /* carga: brilho piscando (mais rapido quando chega no grande) */
    if (outfit == 0 && p_charge < CH_MED) ghost = res_glow();   /* roupa normal: sem carga, so o brilho da resistencia (13: carregando, brilha como as outras) */
    else if (p_charge >= CH_BIG && big_ok && phase != PH_SAHUR) ghost = frame & 1;
    else if (p_charge >= CH_MED && phase != PH_SAHUR) ghost = ((frame & 7) < 2);
    else ghost = res_glow();
    if (au) ghost = 0;                           /* a aura toma o lugar do fantasma (e das cabecas dele nos pais) */
    if (p_inv && (frame & 2)) au = 0;
    if (!au) { if (aura_vis) aura_hide(); }      /* antes do fantasma: nos pais os dois usam 116-119 */

    if (p_inv && (frame & 2)) hide_dante(S_DANTE);
    else draw_dante(S_DANTE, sx, sy, PAL_DANTE, flip);

    /* copia translucida: rastro do dash ou brilho da aura */
    hist_i = (hist_i + 1) & 7;
    hist_x[hist_i] = px >> 4;
    hist_y[hist_i] = sy;
    if (ghost) {
        draw_dante(S_GHOST, sx, sy - 1, PAL_GHOST, flip);
    } else if (ghost_t && (frame & 1)) {
        i = (hist_i - 4) & 7;
        gx = hist_x[i] - cam_x;
        draw_dante(S_GHOST, gx, hist_y[i], PAL_GHOST, flip);
    } else {
        hide_dante(S_GHOST);
    }
    if (au) aura_draw(sx, sy, flip);

    if (outfit == 2) str_draw(sx, sy);
    /* soco comum: faisca na mao */
    if (outfit == 0 && p_fin == 0 && p_lvl == 0 && p_atk >= 5 && p_atk <= 8 && pj_v == 0 && pj_t == 0) {
        if (p_face) gx = sx - 24;
        else gx = sx + 24;
        spr(S_FX, gx, sy + 8, T_FIST0, 0x20 | (PAL_ENERGY << 1) | (p_face ? 0x40 : 0), 1);
    }
}

/* ============================================================ ITENS DE VIDA */
const u16 item_tile[4] = {T_CHOC, T_SHAKE, T_GUARANA, T_CUP};

/* sorteio: copo de miojo 1/32, milk shake 3/32, guarana 5/32, chocolate 13/32, nada no resto */
void item_drop(s16 x, s16 y)
{
    u16 k, r, kind;
    r = (frame * 7 + x + (x >> 3)) & 63;     /* itens raros: ~1 em 5 inimigos solta algo */
    if (r < 1) kind = IT_CUP;
    else if (r < 3) kind = IT_SHAKE;
    else if (r < 6) kind = IT_GUAR;
    else if (r < 13) kind = IT_CHOC;
    else return;
    for (k = 0; k < N_ITEMS; k++) {
        if (it_t[k] == 0) {
            it_x[k] = x; it_y[k] = y; it_vy[k] = -48; it_t[k] = 420; it_k[k] = kind;
            return;
        }
    }
}

void items_update(void)
{
    u16 k;
    s16 sx;
    for (k = 0; k < N_ITEMS; k++) {
        if (it_t[k] == 0) { spr_hide(S_ITEM + k); continue; }
        it_t[k]--;
        it_vy[k] += 5;
        it_y[k] += (it_vy[k] >> 4);
        if (it_y[k] >= GROUND_Y - 16) { it_y[k] = GROUND_Y - 16; it_vy[k] = 0; }
        if (p_hp && touches_dante(it_x[k], it_x[k] + 16, it_y[k], it_y[k] + 16)) {
            switch (it_k[k]) {
            case IT_CHOC:  p_hp += 4; sfx(SFX_ITEM); break;
            case IT_SHAKE: p_hp += 10; sfx(SFX_ITEM); break;
            case IT_GUAR:                   /* lata de refri: enche a energia da roupa vestida (de roupa normal, enche todas) */
                p_pow = POW_MAX;
                if (outfit == 0) { pow_o[1] = POW_MAX; pow_o[2] = POW_MAX; pow_o[3] = POW_MAX; pow_o[4] = POW_MAX; pow_o[5] = POW_MAX; }
                sfx(SFX_PODER);
                break;
            default:
                sfx(SFX_VIDA);
                if (p_lives < 9) p_lives++;
                msg_show(TXT_LIFE);
                msg_t = 330;
                break;
            }
            if (p_hp > p_max) p_hp = p_max;
            draw_hud();
            boom_at(it_x[k] - 8, it_y[k] - 8);
            it_t[k] = 0;
        }
        sx = it_x[k] - cam_x;
        if (it_t[k] == 0 || (it_t[k] < 100 && (it_t[k] & 4))) spr_hide(S_ITEM + k);
        else spr(S_ITEM + k, sx, it_y[k], item_tile[it_k[k]], 0x30 | (PAL_FOOD << 1), 0);
    }
}

void items_clear(void)
{
    u16 k;
    for (k = 0; k < N_ITEMS; k++) { it_t[k] = 0; spr_hide(S_ITEM + k); }
}

/* ================================================================ INIMIGOS */
void enemies_init(void)
{
    u16 i;
    u16 *d;
    d = (u16 *)s_en;
    e_kindbits = 0;
    ar_on[0] = 0; ar_on[1] = 0; ar_g[0] = 0; ar_g[1] = 0; et_hc = 0; et_spc = 0;
    for (i = 0; i < N_ENEMIES; i++) {
        e_x[i] = d[i << 2];
        e_y[i] = d[(i << 2) + 1];
        e_dir[i] = i & 1;
        e_state[i] = E_WALK;
        e_timer[i] = 0;
        if (d[(i << 2) + 3] & 0x8000) { e_kindbits |= 1 << i; e_hp[i] = 3; }
        else e_hp[i] = 3;                 /* (13) era 2: jab 1 + jab 1 + chute 2, o combo termina no chute */
        e_kb[i] = 8;
    }
}

/* tubarao da Praia (64x64): 4 sprites de 32x32, ate 2 na tela */
const u8 shark_spr[2][4] = {{67, 68, 69, 70}, {71, 72, 73, 74}};   /* sprites livres (67+) */

void shark_draw(u16 k, s16 sx, s16 sy, u16 t, u16 fl, u16 hide)
{
    u16 a, j;
    if (hide || sx <= -64 || sx >= 256) { for (j = 0; j < 4; j++) spr_hide(shark_spr[k][j]); return; }
    a = 0x20 | (PAL_ENEMY << 1) | (fl ? 0x40 : 0);
    if (fl) {
        spr(shark_spr[k][0], sx + 32, sy, t, a, 1);
        spr(shark_spr[k][1], sx, sy, t + 4, a, 1);
        spr(shark_spr[k][2], sx + 32, sy + 32, t + 64, a, 1);
        spr(shark_spr[k][3], sx, sy + 32, t + 68, a, 1);
    } else {
        spr(shark_spr[k][0], sx, sy, t, a, 1);
        spr(shark_spr[k][1], sx + 32, sy, t + 4, a, 1);
        spr(shark_spr[k][2], sx, sy + 32, t + 64, a, 1);
        spr(shark_spr[k][3], sx + 32, sy + 32, t + 68, a, 1);
    }
}

void enemies_update(void)
{
    u16 i, slot, st, atk_on, fl, dmg, t, big, nsh, tall, kb;
    s16 ex, ey, sx, lo, hi, pxp, pyp, ax0, reach, bx0, bx1, by0, by1, r16;
    u16 *d;

    d = (u16 *)s_en;
    slot = 0;
    nsh = 0;
    pxp = px >> 4;
    pyp = py >> 4;
    atk_on = melee_on();
    reach = melee_reach();
    if (p_face) ax0 = pxp + 16 - reach;
    else ax0 = pxp + 16;
    if (p_fin == 6) ax0 = pxp + 16 - 56;

    for (i = 0; i < N_ENEMIES; i++) {
        st = e_state[i];
        if (st == E_DEAD) continue;
        ex = e_x[i];
        ey = e_y[i];
        sx = ex - cam_x;
        if (sx < -96 || sx > 352) continue;
        lo = d[(i << 2) + 2];
        hi = d[(i << 2) + 3] & 0x7FFF;
        big = (cur_stage >= 3 && ((e_kindbits >> i) & 1));

        if (big && cur_stage == 7) {           /* disco voador do Espaco: voa atras do Dante e da rasantes */
            lo = 0; hi = 0x7FFF;
            if (st == E_WALK) {
                t = ((frame + i * 37) & 127) < 28;                       /* rasante */
                r16 = t ? pyp - 18 : pyp - 60;
                if (r16 > (s16)d[(i << 2) + 1]) r16 = d[(i << 2) + 1];  /* nao entra no chao */
                if (r16 < 16) r16 = 16;
                if (ey < r16) ey += t ? 2 : 1;
                else if (ey > r16) ey--;
                if (!(frame & 7)) ey += ((frame >> 3) & 2) ? 1 : -1;     /* balanca */
                if (ex + 32 < pxp + 16 - 4) { ex++; e_dir[i] = 0; }
                else if (ex + 32 > pxp + 16 + 4) { ex--; e_dir[i] = 1; }
            }
        } else if (st == E_WALK) {
            r16 = pxp + 16 - ex - (big ? 32 : 16);      /* distancia ate o Dante */
            if (e_timer[i]) e_timer[i]--;               /* (andando, o timer e o descanso entre os ataques) */
            t = 0;
            if (e_timer[i] == 0 && r16 > -110 && r16 < 110 && pyp + 48 > ey - 40 && pyp < ey + 64) {
                if (cur_stage == 2 && !big && ((e_kindbits >> i) & 1)) t = 1;            /* tartaruga: esconde e desliza */
                else if (cur_stage == 5 && big) t = 2;                                   /* raptor: bote */
                else if (cur_stage == 6 && !big && r16 > -150 && r16 < 150) t = 3;       /* esqueleto: flecha */
                else if (cur_stage == 4 && big && r16 > -150 && r16 < 150) t = 4;        /* carrinho: joga as compras */
                else if (cur_stage == 6 && big && cur_area == 19) t = 5;                 /* aranha: pula em cima */
            }
            if (t == 1 || t == 2) {
                e_dir[i] = (r16 < 0) ? 1 : 0;
                st = E_SLIDE; e_state[i] = E_SLIDE;
                e_timer[i] = (t == 1) ? 60 : 30;
                sfx(t == 1 ? SFX_PULO : SFX_DANO);
            } else if (t == 3) {
                e_dir[i] = (r16 < 0) ? 1 : 0;
                t = ar_on[0] ? 1 : 0;
                if (!ar_on[t]) {
                    ar_on[t] = 1; ar_x[t] = ex + (e_dir[i] ? -8 : 24); ar_y[t] = ey + 6; ar_vx[t] = e_dir[i] ? -3 : 3; ar_g[t] = 0;
                    sfx(SFX_SOCO);
                }
                e_timer[i] = 90;
            } else if (t == 4) {
                e_dir[i] = (r16 < 0) ? 1 : 0;
                t = ar_on[0] ? 1 : 0;
                if (!ar_on[t]) {
                    ar_on[t] = 1; ar_g[t] = 1;
                    ar_x[t] = ex + 24; ar_y[t] = ey + 14;
                    ar_vx[t] = r16 / 24;                                  /* cai perto do Dante */
                    if (ar_vx[t] > 4) ar_vx[t] = 4;
                    if (ar_vx[t] < -4) ar_vx[t] = -4;
                    if (ar_vx[t] == 0) ar_vx[t] = e_dir[i] ? -1 : 1;
                    ar_vy[t] = -44;
                    sfx(SFX_PULO);
                }
                e_timer[i] = 70;
            } else if (t == 5) {
                e_dir[i] = (r16 < 0) ? 1 : 0;
                st = E_HOP; e_state[i] = E_HOP;
                e_vy[i] = -56;
                e_timer[i] = r16;                                          /* distancia (guarda para o salto) */
                sfx(SFX_PULO);
            } else {
                if (e_dir[i]) { ex--; if (ex <= lo) e_dir[i] = 0; }
                else          { ex++; if (ex >= hi) e_dir[i] = 1; }
            }
        } else if (st == E_SLIDE) {
            if (e_dir[i]) ex -= big ? 4 : 3;
            else ex += big ? 4 : 3;
            if (ex < lo - 120) { ex = lo - 120; e_timer[i] = 1; }
            if (ex > hi + 120) { ex = hi + 120; e_timer[i] = 1; }
            e_timer[i]--;
            if (e_timer[i] == 0) { st = E_WALK; e_state[i] = E_WALK; e_timer[i] = 70; }
        } else if (st == E_HOP) {                       /* aranha no ar */
            ex += e_dir[i] ? -3 : 3;
            ey += e_vy[i] >> 3;
            e_vy[i] += 3;
            if (e_vy[i] > 0 && ey >= (s16)d[(i << 2) + 1]) {
                ey = d[(i << 2) + 1];
                st = E_WALK; e_state[i] = E_WALK; e_timer[i] = 80;
            }
        } else if (st == E_ARM) {                       /* bombinha armada: treme e explode */
            e_timer[i]--;
            if (e_timer[i] & 2) ex += (e_timer[i] & 4) ? 1 : -1;
            if (e_timer[i] == 0) { bomb_explode(i, ex, ey); continue; }
        }
        if (st == E_STUN) {
            kb = 0;                                     /* (13) jab empurra pouco (2 px x 4), chute lanca (4 px x 10) */
            if (e_timer[i] > STUN_LEN - e_kb[i]) kb = (e_kb[i] > 4) ? 4 : 2;
            if ((e_kindbits >> i) & 1) { if (e_timer[i] > STUN_LEN - 20) kb = 4; }   /* a tartaruga desliza no casco */
            if (kb) {
                if (e_dir[i]) { if (ex - kb >= lo) ex -= kb; else if (ex > lo) ex = lo; }   /* (15) fora da ronda nao teleporta */
                else          { if (ex + kb <= hi) ex += kb; else if (ex < hi) ex = hi; }
            }
            e_timer[i]--;
            if (e_timer[i] == 0) {
                st = E_WALK;
                e_state[i] = E_WALK;
                e_dir[i] ^= 1;
            }
        }
        if (st == E_DYING) {
            e_timer[i]--;
            if (e_timer[i] == 0) {
                e_state[i] = E_DEAD;
                continue;
            }
        }
        if (big) { bx0 = ex + 14; bx1 = ex + 50; by0 = ey + 18; by1 = ey + 64; }
        else     { bx0 = ex + 4;  bx1 = ex + 28; by0 = ey + 2;  by1 = ey + 32; }
        tall = (cur_stage != 3 && !((e_kindbits >> i) & 1));
        if (tall) by0 = ey - 12;
        st_hit = 0;
        t = (st == E_WALK) ? 1 : 0;
        if (st == E_SLIDE) t = 1;
        if (st == E_HOP) t = 1;
        if (st == E_STUN && e_timer[i] < STUN_LEN - 6) t = 1;   /* (13) protecao de 6 quadros (era 12): o 2o jab entra */
        if (st == E_DYING) {
        } else if (st == E_ARM) {
        } else if (t
                   && (((dmg = proj_hits(bx0, bx1, by0, by1)) != 0)
                       || ((dmg = cat_hits(bx0, bx1, by0, by1)) != 0)
                       || ((dmg = fb_hits(bx0, bx1, by0, by1)) != 0)
                       || ((dmg = str_hits(bx0, bx1, by0, by1)) != 0)
                       || ((dmg = stomp_hits(bx0, bx1, by0, by1)) != 0)
                       || (atk_on && ax0 < bx1 && ax0 + reach > bx0 && pyp + FEET > by0 + 2 && pyp < by1 && (dmg = melee_dmg())))) {
            if (pxp < ex) e_dir[i] = 0;
            else e_dir[i] = 1;
            hitstop = 3 + (dmg >> 1);
            e_kb[i] = (dmg >= 2) ? 10 : 4;
            hit_pt(bx0, bx1, by0);
            fx_spark(hit_x, hit_y, 0);
            if (e_hp[i] <= dmg) e_hp[i] = 0;
            else e_hp[i] -= dmg;
            if (e_hp[i] == 0) {
                e_state[i] = E_DYING;
                sfx(SFX_DERROTA);
                if (((frame + i * 5) % 3) != 0) item_drop(ex + 8, ey + 8);   /* 2 em 3 deixam vida */
                e_timer[i] = 16;
            } else {
                e_state[i] = E_STUN;
                sfx(SFX_ACERTA);
                e_timer[i] = STUN_LEN;
                if (st == E_HOP) ey = d[(i << 2) + 1];   /* (aranha acertada no pulo cai no chao) */
            }
        } else if (st_hit && cur_stage == 6 && big && cur_area != 19) {   /* pisou na bombinha: arma */
            e_state[i] = E_ARM; e_timer[i] = 45; sfx(SFX_RAIO);
        } else if ((st == E_WALK || st == E_SLIDE || st == E_HOP) && p_inv == 0 && p_dash == 0 && phase == PH_PLAY
                   && pxp + HB_L < bx1 - 2 && pxp + HB_R > bx0 + 2 && pyp + FEET > by0 + 6 && pyp + HB_T < by1) {
            player_hurt(ex, big ? 3 : 2);
        }
        e_x[i] = ex;
        e_y[i] = ey;

        if (slot != MAX_VIS) {
            sx = ex - cam_x;
            st = e_state[i];
            if (!tall || st == E_DYING || (st == E_STUN && (e_timer[i] & 2))) { spr_hide(S_LEG + (slot << 1)); spr_hide(S_LEG + (slot << 1) + 1); }
            if (st == E_DYING) {
                spr(S_ENEMY + slot, sx, ey, (e_timer[i] > 8) ? T_POOF0 : T_POOF1, 0x20 | (PAL_FX << 1), 1);
            } else if (big) {                          /* tubarao: 64x64 com sprites proprios */
                spr_hide(S_ENEMY + slot);
                if (nsh < 2) {
                    t = (st == E_STUN || (((frame + (i << 2)) >> ((st == E_SLIDE) ? 1 : 3)) & 1)) ? 392 : 384;
                    shark_draw(nsh, sx, ey, t, e_dir[i], (st == E_STUN && (e_timer[i] & 2)) || (st == E_ARM && (e_timer[i] & 4)));
                    nsh++;
                }
            } else if ((e_kindbits >> i) & 1) {        /* tartaruga de mochila */
                fl = e_dir[i];
                if (st == E_STUN || st == E_SLIDE) t = T2_SHELL;
                else t = (((frame + (i << 2)) >> 3) & 1) ? T2_TW1 : T2_TW0;
                spr(S_ENEMY + slot, sx, ey, t, 0x20 | (PAL_ENEMY << 1) | (fl ? 0x40 : 0), 1);
            } else if (st == E_STUN && (e_timer[i] & 2)) {
                spr_hide(S_ENEMY + slot);
            } else {
                fl = e_dir[i];
                if (st == E_STUN) fl ^= 1;
                if (tall) {
                    minion_draw(slot, sx, ey, (st == E_STUN) ? 2 : (((frame + (i << 2)) >> 3) & 1), fl);
                } else {
                    if (st == E_STUN) t = T_M_HURT;
                    else t = walk_tiles[((frame + (i << 2)) >> 3) & 3];
                    spr(S_ENEMY + slot, sx, ey, t, 0x20 | (PAL_ENEMY << 1) | (fl ? 0x40 : 0), 1);
                }
            }
            slot++;
        }
    }
    while (slot != MAX_VIS) {
        spr_hide(S_ENEMY + slot);
        spr_hide(S_LEG + (slot << 1)); spr_hide(S_LEG + (slot << 1) + 1);
        slot++;
    }
    if (cur_stage >= 3) while (nsh < 2) { shark_draw(nsh, 0, 0, 0, 0, 1); nsh++; }
    for (i = 0; i < 2; i++) {                        /* flechas do esqueleto */
        if (!ar_on[i]) { spr_hide(S_ARW + i); continue; }
        ar_x[i] += ar_vx[i];
        if (ar_g[i]) {                                /* compras do carrinho: arco */
            ar_y[i] += ar_vy[i] >> 3;
            ar_vy[i] += 3;
            if (ar_y[i] > GROUND_Y - 14) { ar_on[i] = 0; spr_hide(S_ARW + i); boom_at(ar_x[i] - 8, GROUND_Y - 24); continue; }
        }
        sx = ar_x[i] - cam_x;
        if (sx < -16 || sx > 256) { ar_on[i] = 0; spr_hide(S_ARW + i); continue; }
        if (p_inv == 0 && p_dash == 0 && touches_dante(ar_x[i] + 2, ar_x[i] + 14, ar_y[i] + 4, ar_y[i] + 12)) {
            ar_on[i] = 0; spr_hide(S_ARW + i);
            player_hurt(ar_x[i] + 8, 2);
            continue;
        }
        spr(S_ARW + i, sx, ar_y[i], T_ARROW, 0x20 | (PAL_FX << 1) | ((ar_vx[i] < 0) ? 0x40 : 0), 0);
    }
}

/* a bombinha armada explode: machuca o Dante e os outros inimigos por perto */
void bomb_explode(u16 i, s16 ex, s16 ey)
{
    u16 j;
    s16 cx, d;
    cx = ex + 32;
    boom_at(ex + 8, ey + 24); boom_at(ex + 32, ey + 16); boom_at(ex + 20, ey + 40);
    sfx(SFX_EXPLODE);
    hitstop = 4;
    e_state[i] = E_DYING; e_timer[i] = 16; e_x[i] = ex;
    d = (px >> 4) + 16 - cx;
    if (d > -60 && d < 60 && (py >> 4) + FEET > ey && p_dash == 0) player_hurt(cx, 4);
    for (j = 0; j < N_ENEMIES; j++) {
        if (j == i) continue;
        if (e_state[j] == E_DEAD || e_state[j] == E_DYING) continue;
        d = e_x[j] + 16 - cx;
        if (d < -76 || d > 60) continue;
        e_state[j] = E_DYING; e_timer[j] = 16;
    }
}

/* ============================================================ CHEFE: O ET */
u16 punch_hits0(s16 bx0, s16 bx1, s16 by0, s16 by1);
/* devolve o dano do soco do Dante se ele acerta a caixa (mundo, px). Guarda o dano bruto (fb_raw, antes da protecao
   e do especial do chefe) e o ponto do acerto (hit_x, hit_y) para a faisca */
u16 punch_hits(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    u16 d, pe;
    pe = pj_et;
    d = punch_hits0(bx0, bx1, by0, by1);
    fb_raw = d;
    if (d) {
        hit_pt(bx0, bx1, by0);
        if (pj_et && !pe) { hit_x = pj_x + 16; if (hit_x < bx0) hit_x = bx0; if (hit_x > bx1) hit_x = bx1; hit_y = pj_y + 16; }
    }
    return d;
}

/* ponto do acerto: a frente do Dante, dentro da caixa do alvo */
void hit_pt(s16 bx0, s16 bx1, s16 by0)
{
    s16 x, y;
    x = (px >> 4) + 16;
    if (p_face) x -= 22; else x += 22;
    if (x < bx0 + 4) x = bx0 + 4;
    if (x > bx1 - 4) x = bx1 - 4;
    y = (py >> 4) + 20;
    if (y < by0 + 6) y = by0 + 6;
    hit_x = x;
    hit_y = y;
}

/* depois do teste de dano do chefe (13): protecao curta (8 quadros: jab, jab e chute entram, e o 3o golpe ja chama
   o especial), faisca no ponto do acerto, '!' + som agudo + pausa + flash na fraqueza, tink + escudo no golpe bloqueado */
u16 boss_take(u16 dmg)
{
    u16 raw;
    raw = fb_raw;
    fb_raw = 0;
    if (et_iv) { et_iv--; fb_blk = 0; return 0; }
    if (!dmg) {
        if (raw) {
            if (et_spc || fb_blk) { fx_spark(hit_x, hit_y, 1); fx_icon(1); fb_snd = 2; et_iv = 10; }
        }
        fb_blk = 0;
        return 0;
    }
    if (!raw) { hit_x = et_x + 32; hit_y = et_y + 28; }   /* gato do treinador (nao passa pelo punch_hits) */
    fb_blk = 0;
    et_iv = (p_fin == 4) ? 7 : 8;
    et_hc++;
    fx_spark(hit_x, hit_y, 0);
    if (cur_stage >= 2) { if (cur_stage <= 6) { if (outfit == weak_of[cur_stage]) { fx_icon(0); fb_snd = 1; } } }
    return dmg;
}

u16 punch_hits0(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    s16 pxp, pyp, ax0, reach;
    u16 on, dmg;
    pxp = px >> 4;
    pyp = py >> 4;
    if (!pj_et) {
        dmg = proj_hits(bx0, bx1, by0, by1);
        if (dmg) { pj_et = 1; return dmg; }
    }
    dmg = cat_hits(bx0, bx1, by0, by1);
    if (dmg) return dmg;
    dmg = fb_hits(bx0, bx1, by0, by1);
    if (dmg) return dmg;
    dmg = str_hits(bx0, bx1, by0, by1);
    if (dmg) return dmg;
    dmg = stomp_hits(bx0, bx1, by0, by1);
    if (dmg) return dmg;
    on = melee_on();
    reach = melee_reach();
    dmg = melee_dmg();
    if (!on) return 0;
    if (p_face) ax0 = pxp + 16 - reach;
    else ax0 = pxp + 16;
    if (p_fin == 6) ax0 = pxp + 16 - 56;
    if (ax0 < bx1 && ax0 + reach > bx0 && pyp + FEET > by0 && pyp < by1) return dmg;
    return 0;
}

u16 touches_dante(s16 bx0, s16 bx1, s16 by0, s16 by1)
{
    s16 pxp, pyp;
    pxp = px >> 4;
    pyp = py >> 4;
    if (p_fin == 2 && p_atk > 3) return (pxp + HB_L < bx1 && pxp + HB_R > bx0 && pyp + FEET > by0 && pyp + 32 < by1);  /* rasteira: passa por baixo */
    return (pxp + HB_L < bx1 && pxp + HB_R > bx0 && pyp + FEET > by0 && pyp + HB_T < by1);
}

void et_update(void)
{
    s16 dx, cx, dcx;
    u16 dmg;

    cx = et_x + 32;                       /* centro do ET */
    dcx = (px >> 4) + 16;                 /* centro do Dante */
    dx = dcx - cx;

    switch (et_state) {
    case ES_FALL:
    case ES_HOP:
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        if (et_y >= GROUND_Y - 48) {
            et_y = GROUND_Y - 48;
            et_t = (et_state == ES_HOP) ? 66 : 0;      /* depois do pulo, atira logo */
            et_state = ES_WALK;
            if (phase == PH_BOSSIN) { phase = PH_BOSS; say(cur_stage == 2 ? SAY_BOSS2 : SAY_BOSS1, 1); boss_bar = 1; draw_hud(); }
        }
        et_f = (et_state == ES_HOP) ? F_ET_W1 : F_ET_IDLE;
        break;
    case ES_WALK:
        et_face = (dx < 0);
        et_t++;
        if (et_t == 100) et_combo = 0;
        if (dx > 72 || dx < -72) { et_x += (dx > 0) ? 1 : -1; }
        else if (dx < 40 && dx > -40 && (frame & 1)) { et_x += (dx > 0) ? -1 : 1; }
        et_f = (et_t & 8) ? F_ET_W0 : F_ET_W1;
        if (et_t > 70 && ray_v == 0) {
            et_acts++;
            if (et_acts == 3) {           /* a cada tres acoes: pulinho na direcao do Dante */
                et_acts = 0;
                et_state = ES_HOP;
                et_vy = -82;
                et_vx = (dx > 0) ? 2 : -2;
            } else {
                et_state = ES_SHOOT;
            }
            et_t = 0;
        }
        break;
    case ES_SHOOT:
        et_t++;
        et_f = F_ET_SHOOT;
        if (et_t == 12) {
            ray_v = et_face ? -3 : 3;
            sfx(SFX_RAIO);
            ray_x = et_face ? et_x + 2 : et_x + 46;
            ray_y = et_y + 18;
        }
        if (et_t == 30) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_HURT:
        et_t++;
        et_f = F_ET_HURT;
        if (et_t < 8) et_x += et_face ? 2 : -2;
        if (et_t == 14) {
            if (et_combo >= 3) {          /* apanhou demais: pula para longe e ja atira */
                et_combo = 0;
                et_state = ES_HOP;
                et_vy = -86;
                et_vx = (dx > 0) ? -3 : 3;
                et_t = 0;
                et_acts = 1;
            } else {
                et_state = ES_WALK;
                et_t = 40;
            }
        }
        break;
    default:
        et_f = F_ET_DEAD;
        break;
    }
    if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
    if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
    if (et_state != ES_FALL && et_state != ES_HOP && et_state != ES_DEAD && et_y < GROUND_Y - 48) {   /* apanhou no ar: cai */
        et_vy += 5;
        et_y += (et_vy >> 4);
        if (et_y > GROUND_Y - 48) { et_y = GROUND_Y - 48; et_vy = 0; }
    }

    /* soco do Dante */
    if (phase == PH_BOSS && et_state != ES_DEAD) {          /* (13: tambem no 'machucado': o combo encadeia) */
        dmg = punch_hits(et_x + 18, et_x + 46, et_y + 4, et_y + 48);
        if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
        if (dmg) {
            hitstop = 3 + dmg;
            et_face = (dx < 0);
            if (et_hp <= dmg) {
                et_hp = 0;
                draw_hud();
                et_state = ES_DEAD;
                sfx(SFX_EXPLODE);
                et_y = GROUND_Y - 48;
                ray_v = 0;
                cut_t = 0;
                p_inv = 0;                     /* para de piscar: a cena comeca */
                msg_t = MSG_OFF;
                if (cur_stage == 2) {
                    phase = PH_WIN;
                    timer = 0;
                    award_st = 0;
                    ray_v = 0;
                    win_say = SAY_WIN2;   /* a fala vem depois de ele cair (PH_WIN) */
                } else {
                    phase = PH_AURA;
                    if (outfit) apply_outfit(0);    /* a cena usa o lugar dos socos */
                    say(SAY_AURA, 1);
                }
            } else {
                et_hp -= dmg;
                draw_hud();
                et_state = ES_HURT;
                sfx(SFX_ACERTA);
                et_t = 0;
                et_combo++;
            }
        } else if (et_state != ES_FALL && et_state != ES_HURT && p_inv == 0 && p_dash == 0
                   && touches_dante(et_x + 20, et_x + 44, et_y + 8, et_y + 48)) {
            player_hurt(cx, 3);
        }
    }

    /* tiro */
    if (ray_v) {
        ray_x += ray_v;
        if (ray_x < ARENA_X - 16 || ray_x > ARENA_X + 256) ray_v = 0;
        else if (p_inv == 0 && p_dash == 0 && phase == PH_BOSS && touches_dante(ray_x + 2, ray_x + 14, ray_y + 4, ray_y + 12)) {
            ray_v = 0;
            player_hurt(ray_x, 3);
        }
    }
}

/* =============================================================== CHEFE 67 */
/* 2 barras. Barra 1: anda, joga o "67" 3 vezes e depois danca (hora de bater).
   Barra 2 (bravo, mais rapido): "67" alto e baixo, corrida quicando a bola, arremesso da bola, danca curta. */
const u8 seq67a[4] = {ES_SHOOT, ES_SHOOT, ES_SHOOT, ES_DANCE};
const u8 seq67b[5] = {ES_SHOOT, ES_DRIB, ES_THROW, ES_SHOOT, ES_DANCE};

void pr_fire(u16 k, s16 x, s16 y, s16 vx, s16 vy, u16 kind)
{
    pr_on[k] = 1; pr_x[k] = x; pr_y[k] = y; pr_vx[k] = vx; pr_vy[k] = vy; pr_k[k] = kind; pr_b[k] = 0;
}

void pr_update(void)
{
    u16 k;
    for (k = 0; k < 2; k++) {
        if (!pr_on[k]) continue;
        pr_x[k] += pr_vx[k];
        if (pr_k[k] == 2 || pr_k[k] == 4) {     /* bomba do Bombardiro / bloco do Virus: cai e explode no chao */
            pr_vy[k] += 4;
            pr_y[k] += pr_vy[k] >> 4;
            if (pr_y[k] >= GROUND_Y - 16) {
                pr_on[k] = 0;
                boom_at(pr_x[k] - 8, GROUND_Y - 24);
                sfx(SFX_EXPLODE);
                if (p_ground && p_inv == 0 && p_dash == 0 && phase == PH_BOSS && touches_dante(pr_x[k] - 14, pr_x[k] + 30, GROUND_Y - 40, GROUND_Y)) player_hurt(pr_x[k], 3);   /* so na luta (nao na cena da mae) */
                continue;
            }
        } else if (pr_k[k] == 1) {               /* bola: arco que quica no chao */
            pr_vy[k] += 4;
            pr_y[k] += pr_vy[k] >> 4;
            if (pr_y[k] >= GROUND_Y - 16) {
                pr_y[k] = GROUND_Y - 16;
                pr_vy[k] = -(pr_vy[k] * 3 >> 2);
                pr_b[k]++;
                if (pr_b[k] > 3) pr_on[k] = 0;
            }
        }
        if (pr_x[k] < ARENA_X - 16 || pr_x[k] > ARENA_X + 256) pr_on[k] = 0;
        else if (pr_k[k] == 3) {                 /* punho verde do pai possuido (32x32) */
            if (p_inv == 0 && p_dash == 0 && phase == PH_BOSS && touches_dante(pr_x[k] + 4, pr_x[k] + 28, pr_y[k] + 6, pr_y[k] + 26)) {
                pr_on[k] = 0;
                player_hurt(pr_x[k] + 16, BOSS_DMG);
            }
        }
        else if (p_inv == 0 && p_dash == 0 && phase == PH_BOSS && touches_dante(pr_x[k] + 2, pr_x[k] + 14, pr_y[k] + 3, pr_y[k] + 13)) {
            pr_on[k] = 0;
            player_hurt(pr_x[k], BOSS_DMG);
        }
    }
}

void pr_draw(void)
{
    u16 k, s;
    for (k = 0; k < 2; k++) {
        s = k ? S_PLANE : S_RAY;
        if (pr_on[k] && pr_k[k] == 3) spr(s, pr_x[k] - cam_x, pr_y[k], T8_FIST, 0x20 | (PAL_ET << 1) | ((pr_vx[k] < 0) ? 0x40 : 0), 1);
        else if (pr_on[k] && pr_k[k] == 4) spr(s, pr_x[k] - cam_x, pr_y[k], T8_CUBE, 0x20 | (PAL_ET << 1), 0);
        else if (pr_on[k]) spr(s, pr_x[k] - cam_x, pr_y[k], pr_k[k] ? T2_BALL : T_RAY, 0x20 | (PAL_ET << 1), 0);   /* o "67" nunca espelha */
        else spr_hide(s);
    }
}

void boss67_next(s16 dx)
{
    if (et_bar == 2) {
        et_state = seq67a[et_seq & 3];
        et_seq++;
    } else {
        et_state = seq67b[rnd() % 5];          /* metade da vida: imprevisivel */
    }
    et_t = 0;
    if (et_state == ES_DRIB) et_face = (dx < 0);
}

void boss67_update(void)
{
    s16 dx, cx, dcx;
    u16 dmg, fast, k;

    cx = et_x + 32;
    dcx = (px >> 4) + 16;
    dx = dcx - cx;
    fast = (et_bar == 1);

    switch (et_state) {
    case ES_FALL:
    case ES_HOP:
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        if (et_y >= GROUND_Y - 48) {
            et_y = GROUND_Y - 48;
            et_t = (et_state == ES_HOP) ? 50 : 0;
            et_state = ES_WALK;
            if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_BOSS2, 1); boss_bar = 1; draw_hud(); }
        }
        et_f = (et_state == ES_HOP) ? F_ET_W1 : F_ET_IDLE;
        break;
    case ES_WALK:
        et_face = (dx < 0);
        et_t++;
        if (et_t == 100) et_combo = 0;
        if (dx > 72 || dx < -72) { et_x += (dx > 0) ? 1 + fast : -1 - fast; }
        else if (dx < 40 && dx > -40 && (frame & 1)) { et_x += (dx > 0) ? -1 : 1; }
        et_f = (et_t & 8) ? F_ET_W0 : F_ET_W1;
        if (et_t > (fast ? 40 : 60) && !pr_on[0] && !pr_on[1]) boss67_next(dx);
        break;
    case ES_SHOOT:                             /* barra 1: um "67" reto; barra 2: alto e baixo */
        et_t++;
        et_face = (dx < 0);
        et_f = F_ET_SHOOT;
        if (et_t == 12) {
            k = et_face ? et_x + 2 : et_x + 46;
            pr_fire(0, k, et_y + (fast ? 4 : 18), et_face ? -3 : 3, 0, 0);
            if (fast) pr_fire(1, k, et_y + 32, et_face ? -2 : 2, 0, 0);
            sfx(SFX_RAIO);
        }
        if (et_t == 30) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_DANCE:                             /* six seven: fica dancando, sem encostar dano */
        et_t++;
        et_f = ((et_t >> 3) & 1) ? F_B_DANCE1 : F_B_DANCE0;
        if (et_t == 1) sfx(SFX_BIPE);
        if (et_t >= (fast ? 80 : 130)) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_DRIB:                              /* corre de um lado ao outro quicando a bola */
        et_t++;
        et_f = ((et_t >> 3) & 1) ? F_B_DRIB1 : F_B_DRIB0;
        if (et_t < 20) { et_f = F_B_DRIB0; break; }      /* avisa antes de correr */
        et_x += et_face ? -4 : 4;
        if ((et_t & 7) == 0) sfx(SFX_BIPE);
        if (et_x <= ARENA_X - 6 || et_x >= ARENA_X + 256 - 58) { et_state = ES_WALK; et_t = 20; }
        break;
    case ES_THROW:                             /* arremesso: a bola quica pela arena */
        et_t++;
        et_face = (dx < 0);
        et_f = (et_t < 16) ? F_B_DRIB1 : F_B_THROW;
        if (et_t == 16) {
            pr_fire(0, et_face ? et_x : et_x + 48, et_y + 10, et_face ? -3 : 3, -40, 1);
            sfx(SFX_SOCO);
        }
        if (et_t == 40) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_RAGE:                              /* acabou a primeira barra: pisca bravo e enche a segunda */
        et_t++;
        et_f = F_B_THROW;
        if (et_t >= 90) { et_state = ES_WALK; et_t = 0; et_seq = 0; }
        break;
    case ES_HURT:
        et_t++;
        et_f = F_ET_HURT;
        if (et_t < 8) et_x += et_face ? 2 : -2;
        if (et_t == 14) {
            if (et_combo >= 3) {
                et_combo = 0;
                et_state = ES_HOP;
                et_vy = -86;
                et_vx = (dx > 0) ? -3 : 3;
                et_t = 0;
            } else {
                et_state = ES_WALK;
                et_t = 30;
            }
        }
        break;
    default:
        et_f = F_ET_DEAD;
        break;
    }
    if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
    if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
    if (et_state != ES_FALL && et_state != ES_HOP && et_y < GROUND_Y - 48) {   /* apanhou no ar: cai */
        et_vy += 5;
        et_y += (et_vy >> 4);
        if (et_y > GROUND_Y - 48) { et_y = GROUND_Y - 48; et_vy = 0; }
    }

    if (phase == PH_BOSS && et_state != ES_DEAD && et_state != ES_RAGE) {   /* (13: tambem no 'machucado') */
        dmg = punch_hits(et_x + 18, et_x + 46, et_y + 4, et_y + 48);
        if (outfit == 5) dmg <<= 1;              /* fraqueza do 67: a marreta do Chapolin */
        if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
        if (dmg) {
            hitstop = 3 + dmg;
            if (et_hp <= dmg) {
                et_hp = 0;
                draw_hud();
                et_state = ES_DEAD;
                sfx(SFX_EXPLODE);
                et_y = GROUND_Y - 48;
                pr_on[0] = 0; pr_on[1] = 0;
                cut_t = 0;
                p_inv = 0;
                msg_t = MSG_OFF;
                phase = PH_WIN;
                timer = 0;
                award_st = 0;
                win_say = SAY_WIN2;   /* a fala vem depois de ele cair (PH_WIN) */
            } else if (et_bar == 2 && et_hp - dmg <= (boss_max >> 1)) {   /* metade da vida: fica bravo */
                et_hp -= dmg;
                et_bar = 1;
                et_state = ES_RAGE;
                et_t = 50;
                pr_on[0] = 0; pr_on[1] = 0;
                sfx(SFX_PODER);
                /* (sem aviso de 'ficou bravo': so muda o jeito de lutar) */
                msg_t = 0;
                draw_hud();
            } else {
                et_hp -= dmg;
                draw_hud();
                sfx(SFX_ACERTA);
                if (et_state == ES_DANCE) {            /* dancando ele nem liga: so pisca */
                    et_combo = 0;
                } else {
                    et_face = (dx < 0);
                    et_state = ES_HURT;
                    et_t = 0;
                    et_combo++;
                }
            }
        } else if (et_state != ES_FALL && et_state != ES_DANCE && et_state != ES_HURT && p_inv == 0 && p_dash == 0
                   && touches_dante(et_x + 20, et_x + 44, et_y + 8, et_y + 48)) {
            player_hurt(cx, BOSS_DMG);
        }
    }
    pr_update();
}

/* =============================================================== BLUEY EXE */
#define ES_CLAW   11
#define ES_LAUGH  12
#define ES_POUNCE 13
#define ES_DIG    14
#define ES_UNDER  15
#define ES_BURST  16
#define ES_RUN    17
#define ES_TENT   18      /* sombra no pai: some e ataca com tentaculos (de cima ou do chao) */
#define BLY       (GROUND_Y - 64)
const u8 seqbl[4] = {ES_RUN, ES_POUNCE, ES_DIG, ES_POUNCE};

void draw_et64(s16 sx, s16 sy, u16 flip)
{
    u16 attr;
    if (sx <= -64 || sx >= 256 || sy <= -64 || sy >= 224) { hide_et(); return; }
    attr = 0x20 | (PAL_ET << 1);
    if (flip) {
        attr |= 0x40;
        spr(S_ET, sx + 32, sy, T_ET, attr, 1);
        spr(S_ET + 1, sx, sy, T_ET + 4, attr, 1);
        spr(S_ET + 2, sx + 32, sy + 32, T_ET + 64, attr, 1);
        spr(S_ET + 3, sx, sy + 32, T_ET + 68, attr, 1);
    } else {
        spr(S_ET, sx, sy, T_ET, attr, 1);
        spr(S_ET + 1, sx + 32, sy, T_ET + 4, attr, 1);
        spr(S_ET + 2, sx, sy + 32, T_ET + 64, attr, 1);
        spr(S_ET + 3, sx + 32, sy + 32, T_ET + 68, attr, 1);
    }
    spr_hide(S_ET + 4);
    spr_hide(S_ET + 5);
}

void bluey_hurtbox(s16 *x0, s16 *x1, s16 *y0)
{
    *x0 = et_x + 18; *x1 = et_x + 46; *y0 = et_y + 10;
}

void boss3_update(void)
{
    s16 dx, cx, dcx, bx0, bx1, by0;
    u16 dmg, fast, cat, k;

    cx = et_x + 32;
    dcx = (px >> 4) + 16;
    dx = dcx - cx;
    fast = (et_bar == 1);

    switch (et_state) {
    case ES_FALL:
    case ES_HOP:
    case ES_POUNCE:
        if (et_state == ES_POUNCE && et_t < 14) {            /* agacha antes do bote */
            et_t++;
            et_f = F_BL_ATK;
            if (et_t == 14) { et_vy = -92; et_vx = dx / 24; if (et_vx > 3) et_vx = 3; if (et_vx < -3) et_vx = -3; et_y--; }
            break;
        }
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        et_f = (et_state == ES_POUNCE) ? F_BL_POUNCE : F_BL_IDLE;
        if (et_y >= BLY) {
            et_y = BLY;
            et_vy = 0;
            if (et_state == ES_POUNCE) boom_at(et_x + 16, BLY + 40);
            et_state = (et_state == ES_POUNCE) ? ES_LAUGH : ES_WALK;
            et_t = 0;
            if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_BOSS3, 1); boss_bar = 1; draw_hud(); }
        }
        break;
    case ES_WALK:
        et_face = (dx < 0);
        et_t++;
        if (et_t == 100) et_combo = 0;
        if (dx > 30 || dx < -30) { if (!fast || (frame & 1) == 0) et_x += (dx > 0) ? 1 : -1; if (fast) et_x += (dx > 0) ? 1 : -1; }
        et_f = (et_t & 8) ? F_BL_W0 : F_BL_W1;
        if (!fast) {
            if ((dx < 48 && dx > -48 && et_t > 20) || et_t > 150) { et_state = ES_CLAW; et_t = 0; }
        } else if (et_t > 30) {
            et_state = seqbl[(((et_hp << 1) < boss_max) ? rnd() : et_seq) & 3];
            et_seq++;
            et_t = 0;
            et_face = (dx < 0);
        }
        break;
    case ES_CLAW:                                /* patada: prepara, avanca com as garras e fica rindo */
        et_t++;
        if (et_t < 16) et_f = F_BL_IDLE;
        else if (et_t < 34) { et_f = F_BL_ATK; et_x += et_face ? -2 : 2; }
        else { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_LAUGH:                               /* rindo: hora de bater */
        et_t++;
        et_f = fast ? F_BL_LAUGH : F_BL_IDLE;
        if (et_t >= (fast ? 60 : 70)) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_RUN:                                 /* avanca correndo de um lado ao outro */
        et_t++;
        if (et_t < 20) { et_f = (et_t & 4) ? F_BL_IDLE : F_BL_ATK; break; }
        et_f = ((et_t >> 2) & 1) ? F_BL_W0 : F_BL_W1;
        et_x += et_face ? -5 : 5;
        if (et_x <= ARENA_X - 6 || et_x >= ARENA_X + 256 - 58) { et_state = ES_LAUGH; et_t = 30; }
        break;
    case ES_DIG:                                 /* cava a areia e some */
        et_t++;
        et_f = F_BL_DIG;
        if ((et_t & 7) == 0) sfx(SFX_BIPE);
        if (et_t >= 30) { et_state = ES_UNDER; et_t = 0; }
        break;
    case ES_UNDER:                               /* montinho anda por baixo da areia ate o Dante */
        et_t++;
        et_f = F_BL_MOUND;
        if (dx > 4) et_x += 2; else if (dx < -4) et_x -= 2;
        if (et_t >= 80 || (et_t > 30 && dx < 6 && dx > -6)) { et_state = ES_BURST; et_t = 0; sfx(SFX_EXPLODE); }
        break;
    case ES_BURST:                               /* sai da areia embaixo do Dante */
        et_t++;
        et_f = F_BL_BURST;
        if (et_t == 1) boom_at(et_x + 16, BLY + 30);
        if (et_t >= 26) { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_RAGE:                                /* transforma: pisca, troca a paleta e enche a segunda barra */
        et_t++;
        et_f = F_BL_TF;
        if (et_t == 40) { s_et = fin_on ? (u8 *)&et_3p : (u8 *)&et_3r; et_cur = 0xFFFF; etpal_src = fin_on ? (u8 *)&bl_pal_p : (u8 *)&bl_pal_r; etpal_pend = 1; sfx(SFX_PODER); }
        if ((et_t & 3) == 0 && et_hp < boss_max) { et_hp++; draw_hud(); }
        if (et_t >= 100) { et_state = ES_WALK; et_t = 0; et_seq = 0; }
        break;
    case ES_HURT:
        et_t++;
        et_f = F_BL_HURT;
        if (et_t < 8) et_x += et_face ? 2 : -2;
        if (et_t == (k = (et_combo >= 6) ? 40 : 14)) { et_state = ES_WALK; et_t = 10; et_combo = 0; }
        break;
    default:
        et_f = F_BL_DEAD;
        break;
    }
    if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
    if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
    if (et_state != ES_FALL && et_state != ES_POUNCE && et_y < BLY) {
        et_vy += 5;
        et_y += (et_vy >> 4);
        if (et_y > BLY) { et_y = BLY; et_vy = 0; }
    }

    if (phase == PH_BOSS && et_state != ES_DEAD && et_state != ES_RAGE   /* (13: tambem no 'machucado') */
        && et_state != ES_UNDER && et_state != ES_DIG) {
        bluey_hurtbox(&bx0, &bx1, &by0);
        cat = cat_hits(bx0, bx1, by0, et_y + 64);       /* fraqueza: roupa de treinador da o dobro; gato atordoa */
        dmg = cat ? cat : punch_hits(bx0, bx1, by0, et_y + 64);
        if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
        if (outfit == 1) dmg <<= 1;
        if (dmg) {
            hitstop = 3 + (dmg >> 1);
            if (et_hp <= dmg && et_bar == 2) {
                et_hp = 0;
                et_bar = 1;
                et_state = ES_RAGE;
                et_t = 0;
                /* (sem aviso de 'ficou bravo': so muda o jeito de lutar) */
                msg_t = 0;
                draw_hud();
            } else if (et_hp <= dmg) {
                et_hp = 0;
                draw_hud();
                et_state = ES_DEAD;
                sfx(SFX_EXPLODE);
                et_y = BLY;
                cut_t = 0;
                p_inv = 0;
                msg_t = MSG_OFF;
                phase = PH_WIN;
                timer = 0;
                award_st = 0;
                win_say = SAY_WIN3;   /* a fala vem depois de ele cair (PH_WIN) */
            } else {
                et_hp -= dmg;
                draw_hud();
                sfx(SFX_ACERTA);
                if (cat || (et_state != ES_RUN && et_state != ES_BURST)) {   /* correndo ele nem para (so o gato para) */
                    et_face = (dx < 0);
                    et_state = ES_HURT;
                    et_t = 0;
                    et_combo += cat ? 6 : 1;
                }
            }
        } else if (et_state != ES_FALL && et_state != ES_LAUGH && et_state != ES_HURT && p_inv == 0 && p_dash == 0
                   && touches_dante(bx0 + 2, bx1 - 2, et_y + 14, et_y + 64)) {
            player_hurt(cx, BOSS_DMG);
        }
    } else if (phase == PH_BOSS && et_state == ES_UNDER) {
        /* debaixo da areia: nao toma nem da dano */
    }
}

/* ============================================================ CHEFE: SHIN (Shopping)
   Uma barra (fica bravo na metade). Corre de um lado ao outro, bola giratoria que pula em cima do Dante
   (nao toma dano girando) e bote com as garras; depois de cada ataque fica rindo (hora de bater). */
const u8 seqsn[4] = {ES_RUN, ES_POUNCE, ES_CLAW, ES_POUNCE};
void boss4_update(void)
{
    s16 dx, cx, dcx, bx0, bx1, by0;
    u16 dmg, fast, k, spin;

    cx = et_x + 32;
    dcx = (px >> 4) + 16;
    dx = dcx - cx;
    fast = (et_bar == 1);

    switch (et_state) {
    case ES_FALL:
    case ES_HOP:
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        et_f = F_SN_SPIN;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0; et_vx = 0;
            boom_at(et_x + 16, BLY + 40);
            et_state = ES_LAUGH;
            et_t = 20;
            if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_BOSS4, 1); boss_bar = 1; draw_hud(); }
        }
        break;
    case ES_POUNCE:                              /* enrola, pula girando em cima do Dante */
        et_t++;
        et_f = F_SN_SPIN;
        if (et_t < 18) { if (et_t & 2) et_x += 1; else et_x -= 1; break; }
        if (et_t == 18) {
            et_vy = fast ? -100 : -88;
            et_vx = dx / 20;
            if (et_vx > 4) et_vx = 4;
            if (et_vx < -4) et_vx = -4;
            et_y--;
            sfx(SFX_PULO);
        }
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0;
            boom_at(et_x + 16, BLY + 40);
            if (fast && et_combo < 1) { et_combo++; et_t = 10; }   /* bravo: quica duas vezes */
            else { et_state = ES_LAUGH; et_t = 0; et_combo = 0; }
        }
        break;
    case ES_WALK:
        et_face = (dx < 0);
        et_t++;
        if (dx > 30 || dx < -30) { et_x += (dx > 0) ? 1 : -1; if (fast) et_x += (dx > 0) ? 1 : -1; }
        et_f = ((et_t >> 3) & 1) ? F_SN_W0 : F_SN_W1;
        if (et_t > (fast ? 24 : 40)) {
            et_state = seqsn[(((et_hp << 1) < boss_max) ? rnd() : et_seq) & 3];
            et_seq++;
            et_t = 0;
            et_combo = 0;
            et_face = (dx < 0);
        }
        break;
    case ES_CLAW:                                /* bote com as garras */
        et_t++;
        if (et_t < 14) et_f = F_SN_IDLE;
        else if (et_t < 34) { et_f = F_SN_LUNGE; et_x += et_face ? -4 : 4; }
        else { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_RUN:                                 /* corre de um lado ao outro (rapido como ele so) */
        et_t++;
        if (et_t < 20) { et_f = (et_t & 4) ? F_SN_IDLE : F_SN_W0; break; }
        et_f = F_SN_RUN;
        et_x += et_face ? (fast ? -7 : -6) : (fast ? 7 : 6);
        if ((et_t & 7) == 0) boom_at(et_x + (et_face ? 48 : 0), BLY + 44);
        if (et_x <= ARENA_X - 6 || et_x >= ARENA_X + 256 - 58) {
            if (fast && et_combo < 1) { et_combo++; et_face ^= 1; et_t = 16; }   /* bravo: volta correndo */
            else { et_state = ES_LAUGH; et_t = 0; et_combo = 0; }
        }
        break;
    case ES_LAUGH:                               /* rindo de boca aberta: hora de bater */
        et_t++;
        et_f = F_SN_LAUGH;
        if (et_t >= (fast ? 50 : 70)) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_RAGE:                                /* metade da vida: grita e fica mais rapido */
        et_t++;
        et_f = (et_t & 8) ? F_SN_LAUGH : F_SN_IDLE;
        if (et_t >= 60) { et_state = ES_RUN; et_t = 0; et_seq = 1; et_face = (dx < 0); }
        break;
    case ES_HURT:
        et_t++;
        et_f = F_SN_HURT;
        if (et_t < 8) et_x += et_face ? 2 : -2;
        if (et_t == (k = (et_combo >= 4) ? 30 : 12)) { et_state = ES_WALK; et_t = 10; et_combo = 0; }
        break;
    default:
        et_f = F_SN_DEAD;
        break;
    }
    if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
    if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
    if (et_state != ES_FALL && et_state != ES_HOP && et_state != ES_POUNCE && et_y < BLY) {
        et_vy += 5;
        et_y += (et_vy >> 4);
        if (et_y > BLY) { et_y = BLY; et_vy = 0; }
    }

    spin = (et_state == ES_POUNCE && et_t >= 18) || et_state == ES_FALL || et_state == ES_HOP;
    if (phase == PH_BOSS && et_state != ES_DEAD && et_state != ES_RAGE) {   /* (13: tambem no 'machucado') */
        bx0 = et_x + 14; bx1 = et_x + 50; by0 = et_y + 10;
        dmg = punch_hits(bx0, bx1, by0, et_y + 64);
        if (spin) { fb_blk = 1; dmg = 0; }      /* girando nao toma dano (o golpe faz 'tink') */
        if (outfit == 4) dmg <<= 1;              /* fraqueza do Shin: o Dragon Ball */
        if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
        if (dmg) {
            hitstop = 3 + (dmg >> 1);
            if (et_hp <= dmg) {
                et_hp = 0;
                draw_hud();
                et_state = ES_DEAD;
                sfx(SFX_EXPLODE);
                et_y = BLY;
                cut_t = 0;
                p_inv = 0;
                msg_t = MSG_OFF;
                phase = PH_WIN;
                timer = 0;
                award_st = 0;
                win_say = SAY_WIN4;   /* a fala vem depois de ele cair (PH_WIN) */
            } else if (et_bar == 2 && et_hp - dmg <= (boss_max >> 1)) {
                et_hp -= dmg;
                et_bar = 1;
                et_state = ES_RAGE;
                et_t = 0;
                sfx(SFX_PODER);
                /* (sem aviso de 'ficou bravo': so muda o jeito de lutar) */
                msg_t = 0;
                draw_hud();
            } else {
                et_hp -= dmg;
                draw_hud();
                sfx(SFX_ACERTA);
                if (et_state != ES_RUN) {             /* correndo ele nem para */
                    et_face = (dx < 0);
                    et_state = ES_HURT;
                    et_t = 0;
                    et_combo++;
                }
            }
        } else if (p_inv == 0 && p_dash == 0 && et_state != ES_LAUGH && et_state != ES_WALK && et_state != ES_HURT
                   && touches_dante(bx0 + 2, bx1 - 2, et_y + 14, et_y + 64)) {
            player_hurt(cx, BOSS_DMG);
        } else if (p_inv == 0 && p_dash == 0 && et_state == ES_WALK
                   && touches_dante(bx0 + 6, bx1 - 6, et_y + 20, et_y + 64)) {
            player_hurt(cx, 2);
        }
    }
}

/* ============================================================ CHEFE: T-REX (Parque)
   Uma barra (bravo na metade). Investida de cabeca baixa, pisao com pulo (onda no chao), mordida/rabada;
   depois de cada ataque ruge (hora de bater). Fraqueza: o braco do pirata. */
const u8 seqtr[4] = {ES_RUN, ES_POUNCE, ES_CLAW, ES_POUNCE};
void boss5_update(void)
{
    s16 dx, cx, dcx, bx0, bx1, by0;
    u16 dmg, fast, k;

    cx = et_x + 32;
    dcx = (px >> 4) + 16;
    dx = dcx - cx;
    fast = (et_bar == 1);

    switch (et_state) {
    case ES_FALL:
    case ES_HOP:
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        et_f = F_TR_JUMP;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0; et_vx = 0;
            boom_at(et_x + 16, BLY + 40);
            sfx(SFX_EXPLODE);
            et_state = ES_LAUGH;
            et_t = 10;
            if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_BOSS5, 1); boss_bar = 1; draw_hud(); }
        }
        break;
    case ES_POUNCE:                              /* pisao: agacha, pula em cima do Dante e faz o chao tremer */
        et_t++;
        if (et_t < 16) { et_f = F_TR_IDLE; break; }
        if (et_t == 16) {
            et_vy = fast ? -96 : -84;
            et_vx = dx / 22;
            if (et_vx > 3) et_vx = 3;
            if (et_vx < -3) et_vx = -3;
            et_y--;
            sfx(SFX_PULO);
        }
        et_f = F_TR_JUMP;
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0;
            boom_at(et_x, BLY + 44);
            boom_at(et_x + 40, BLY + 44);
            sfx(SFX_EXPLODE);
            if (p_ground && p_inv == 0 && p_dash == 0 && dx < 90 && dx > -90) player_hurt(cx, 2);   /* onda do pisao: pule! */
            et_state = ES_LAUGH; et_t = 0;
        }
        break;
    case ES_WALK:
        et_face = (dx < 0);
        et_t++;
        if (dx > 34 || dx < -34) { if (fast || (et_t & 1)) et_x += (dx > 0) ? 1 : -1; }
        et_f = ((et_t >> 3) & 1) ? F_TR_W0 : F_TR_W1;
        if (et_t > (fast ? 30 : 46)) {
            et_state = seqtr[(((et_hp << 1) < boss_max) ? rnd() : et_seq) & 3];
            et_seq++;
            et_t = 0;
            et_combo = 0;
            et_face = (dx < 0);
        }
        break;
    case ES_CLAW:                                /* mordida (perto) ou rabada */
        et_t++;
        if (et_t < 14) { et_f = F_TR_IDLE; break; }
        if (dx < 50 && dx > -50) {
            et_f = (et_t < 30) ? F_TR_BITE : F_TR_IDLE;
            if (et_t < 24) et_x += et_face ? -3 : 3;
        } else {
            et_f = F_TR_TAIL;
            if (et_t < 22) et_x += et_face ? -2 : 2;
        }
        if (et_t >= 36) { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_RUN:                                 /* investida de cabeca baixa ate a parede */
        et_t++;
        if (et_t < 22) { et_f = (et_t & 4) ? F_TR_ROAR : F_TR_IDLE; break; }
        et_f = ((et_t >> 2) & 1) ? F_TR_RUN : F_TR_W0;
        et_x += et_face ? (fast ? -6 : -5) : (fast ? 6 : 5);
        if ((et_t & 7) == 0) boom_at(et_x + (et_face ? 48 : 0), BLY + 44);
        if (et_x <= ARENA_X - 6 || et_x >= ARENA_X + 256 - 58) {
            boom_at(et_x + (et_face ? 0 : 40), BLY + 20);
            sfx(SFX_EXPLODE);
            et_state = ES_LAUGH; et_t = 0;          /* bateu na parede: fica tonto rugindo */
        }
        break;
    case ES_LAUGH:                               /* rugido: hora de bater */
        et_t++;
        et_f = F_TR_ROAR;
        if (et_t >= (fast ? 50 : 70)) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_RAGE:
        et_t++;
        et_f = (et_t & 8) ? F_TR_ROAR : F_TR_IDLE;
        if (et_t >= 60) { et_state = ES_RUN; et_t = 0; et_seq = 1; et_face = (dx < 0); }
        break;
    case ES_HURT:
        et_t++;
        et_f = F_TR_HURT;
        if (et_t < 6) et_x += et_face ? 1 : -1;
        if (et_t == (k = (et_combo >= 4) ? 30 : 12)) { et_state = ES_WALK; et_t = 10; et_combo = 0; }
        break;
    default:
        et_f = F_TR_DEAD;
        break;
    }
    if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
    if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
    if (et_state != ES_FALL && et_state != ES_HOP && et_state != ES_POUNCE && et_y < BLY) {
        et_vy += 5;
        et_y += (et_vy >> 4);
        if (et_y > BLY) { et_y = BLY; et_vy = 0; }
    }

    if (phase == PH_BOSS && et_state != ES_DEAD && et_state != ES_RAGE) {   /* (13: tambem no 'machucado') */
        bx0 = et_x + 8; bx1 = et_x + 56; by0 = et_y + 12;
        dmg = punch_hits(bx0, bx1, by0, et_y + 64);
        if (outfit == 2) dmg <<= 1;              /* fraqueza do T-Rex: o braco do pirata */
        if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
        if (dmg) {
            hitstop = 3 + (dmg >> 1);
            if (et_hp <= dmg) {
                et_hp = 0;
                draw_hud();
                et_state = ES_DEAD;
                sfx(SFX_EXPLODE);
                et_y = BLY;
                cut_t = 0;
                p_inv = 0;
                msg_t = MSG_OFF;
                phase = PH_WIN;
                timer = 0;
                award_st = 0;
                win_say = SAY_WIN5;   /* a fala vem depois de ele cair (PH_WIN) */
            } else if (et_bar == 2 && et_hp - dmg <= (boss_max >> 1)) {
                et_hp -= dmg;
                et_bar = 1;
                et_state = ES_RAGE;
                et_t = 0;
                sfx(SFX_PODER);
                /* (sem aviso de 'ficou bravo': so muda o jeito de lutar) */
                msg_t = 0;
                draw_hud();
            } else {
                et_hp -= dmg;
                draw_hud();
                sfx(SFX_ACERTA);
                if (et_state != ES_RUN && et_state != ES_POUNCE) {
                    et_face = (dx < 0);
                    et_state = ES_HURT;
                    et_t = 0;
                    et_combo++;
                }
            }
        } else if (p_inv == 0 && p_dash == 0 && et_state != ES_LAUGH && et_state != ES_HURT
                   && touches_dante(bx0 + 4, bx1 - 4, et_y + 16, et_y + 64)) {
            player_hurt(cx, BOSS_DMG);
        }
    }
}

/* ============================================================ CHEFE: SKIBIDI TOILET GIGANTE (Minecraft)
   Uma barra (bravo na metade). Investida de cabeca baixa, pisao com pulo (onda no chao), mordida/rabada;
   depois de cada ataque ruge (hora de bater). Fraqueza: o braco do pirata. */
const u8 seqsk[4] = {ES_POUNCE, ES_DIG, ES_CLAW, ES_RUN};
void boss6_update(void)
{
    s16 dx, cx, dcx, bx0, bx1, by0;
    u16 dmg, fast, k;

    cx = et_x + 32;
    dcx = (px >> 4) + 16;
    dx = dcx - cx;
    fast = (et_bar == 1);

    switch (et_state) {
    case ES_FALL:
    case ES_HOP:
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        et_f = F_SK_JUMP;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0; et_vx = 0;
            boom_at(et_x + 16, BLY + 40);
            sfx(SFX_EXPLODE);
            et_state = ES_LAUGH;
            et_t = 10;
            if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_BOSS6, 1); boss_bar = 1; draw_hud(); }
        }
        break;
    case ES_POUNCE:                              /* pisao: agacha, pula em cima do Dante e faz o chao tremer */
        et_t++;
        if (et_t < 16) { et_f = F_SK_IDLE; break; }
        if (et_t == 16) {
            et_vy = fast ? -96 : -84;
            et_vx = dx / 22;
            if (et_vx > 3) et_vx = 3;
            if (et_vx < -3) et_vx = -3;
            et_y--;
            sfx(SFX_PULO);
        }
        et_f = F_SK_JUMP;
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0;
            boom_at(et_x, BLY + 44);
            boom_at(et_x + 40, BLY + 44);
            sfx(SFX_EXPLODE);
            if (p_ground && p_inv == 0 && p_dash == 0 && dx < 90 && dx > -90) player_hurt(cx, 2);   /* onda de agua do pulo: pule! */
            et_state = ES_LAUGH; et_t = 0;
        }
        break;
    case ES_WALK:
        et_face = (dx < 0);
        et_t++;
        if (dx > 34 || dx < -34) { if (fast || (et_t & 1)) et_x += (dx > 0) ? 1 : -1; }
        et_f = ((et_t >> 3) & 1) ? F_SK_W0 : F_SK_W1;
        if (et_t > (fast ? 30 : 46)) {
            et_state = seqsk[(((et_hp << 1) < boss_max) ? rnd() : et_seq) & 3];
            et_seq++;
            et_t = 0;
            et_combo = 0;
            et_face = (dx < 0);
        }
        break;
    case ES_CLAW:                                /* mordida (perto) ou rabada */
        et_t++;
        if (et_t < 14) { et_f = F_SK_IDLE; break; }
        if (dx < 50 && dx > -50) {
            et_f = (et_t < 30) ? F_SK_TONGUE : F_SK_IDLE;
            if (et_t < 24) et_x += et_face ? -3 : 3;
        } else {
            et_f = F_SK_TONGUE;
            if (et_t < 22) et_x += et_face ? -2 : 2;
        }
        if (et_t >= 36) { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_RUN:                                 /* investida de cabeca baixa ate a parede */
        et_t++;
        if (et_t < 22) { et_f = (et_t & 4) ? F_SK_IDLE : F_SK_IDLE; break; }
        et_f = ((et_t >> 2) & 1) ? F_SK_W0 : F_SK_W0;
        et_x += et_face ? (fast ? -6 : -5) : (fast ? 6 : 5);
        if ((et_t & 7) == 0) boom_at(et_x + (et_face ? 48 : 0), BLY + 44);
        if (et_x <= ARENA_X - 6 || et_x >= ARENA_X + 256 - 58) {
            boom_at(et_x + (et_face ? 0 : 40), BLY + 20);
            sfx(SFX_EXPLODE);
            et_state = ES_LAUGH; et_t = 0;          /* bateu na parede: fica tonto rugindo */
        }
        break;
    case ES_DIG:                                 /* fecha a tampa: nao toma dano e escorrega ate o Dante */
        et_t++;
        et_f = F_SK_LID;
        if (et_t > 16) { if (dx > 4) et_x += fast ? 3 : 2; else if (dx < -4) et_x -= fast ? 3 : 2; }
        if (et_t >= 70) { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_LAUGH:                               /* rugido: hora de bater */
        et_t++;
        et_f = F_SK_IDLE;
        if (et_t >= (fast ? 50 : 70)) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_RAGE:
        et_t++;
        et_f = (et_t & 8) ? F_SK_IDLE : F_SK_IDLE;
        if (et_t >= 60) { et_state = ES_RUN; et_t = 0; et_seq = 1; et_face = (dx < 0); }
        break;
    case ES_HURT:
        et_t++;
        et_f = F_SK_HURT;
        if (et_t < 6) et_x += et_face ? 1 : -1;
        if (et_t == (k = (et_combo >= 4) ? 30 : 12)) { et_state = ES_WALK; et_t = 10; et_combo = 0; }
        break;
    default:
        et_f = F_SK_DEAD;
        break;
    }
    if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
    if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
    if (et_state != ES_FALL && et_state != ES_HOP && et_state != ES_POUNCE && et_y < BLY) {
        et_vy += 5;
        et_y += (et_vy >> 4);
        if (et_y > BLY) { et_y = BLY; et_vy = 0; }
    }

    if (phase == PH_BOSS && et_state != ES_DEAD && et_state != ES_RAGE && et_state != ES_DIG) {   /* (13: tambem no 'machucado') */
        bx0 = et_x - 2; bx1 = et_x + 66; by0 = et_y - 14;     /* Skibidi 30% maior (quadro 96x96) */
        dmg = punch_hits(bx0, bx1, by0, et_y + 64);
        if (outfit == 3) dmg <<= 1;              /* fraqueza do Skibidi: a agua do Mega Man */
        if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
        if (dmg) {
            hitstop = 3 + (dmg >> 1);
            if (et_hp <= dmg) {
                et_hp = 0;
                draw_hud();
                et_state = ES_DEAD;
                sfx(SFX_EXPLODE);
                et_y = BLY;
                cut_t = 0;
                p_inv = 0;
                msg_t = MSG_OFF;
                phase = PH_WIN;
                timer = 0;
                award_st = 0;
                win_say = SAY_WIN6;   /* a fala vem depois de ele cair (PH_WIN) */
            } else if (et_bar == 2 && et_hp - dmg <= (boss_max >> 1)) {
                et_hp -= dmg;
                et_bar = 1;
                et_state = ES_RAGE;
                et_t = 0;
                sfx(SFX_PODER);
                /* (sem aviso de 'ficou bravo': so muda o jeito de lutar) */
                msg_t = 0;
                draw_hud();
            } else {
                et_hp -= dmg;
                draw_hud();
                sfx(SFX_ACERTA);
                if (et_state != ES_RUN && et_state != ES_POUNCE) {
                    et_face = (dx < 0);
                    et_state = ES_HURT;
                    et_t = 0;
                    et_combo++;
                }
            }
        } else if (p_inv == 0 && p_dash == 0 && et_state != ES_LAUGH && et_state != ES_HURT
                   && touches_dante(bx0 + 4, bx1 - 4, et_y - 8, et_y + 64)) {
            player_hurt(cx, BOSS_DMG);
        }
    }
    if (phase == PH_BOSS && et_state == ES_DIG && et_t > 16 && p_inv == 0 && p_dash == 0
        && touches_dante(et_x + 2, et_x + 62, et_y + 4, et_y + 64)) player_hurt(et_x + 32, 3);   /* tampa fechada escorregando */
}

/* ============================================================ TRILHA DO TRICICLO (Parque, area 15)
   A tela anda sozinha; o Dante vai no triciclo de guerra (quadros 64x64 no lugar do chefe).
   B pula, Y atira, esquerda/direita andam na tela. Raptors vem correndo por tras, passam e voltam. */
#define N_RAP 2
s16 tk_off, tk_y, tk_vy;
u16 tk_cd, tk_spawn;
s16 rp_x[N_RAP], rp_y[N_RAP], rp_vy[N_RAP];
u16 rp_st[N_RAP], rp_t[N_RAP];

s16 pt_x, pt_y, rk_x, rk_y, rk_vy;
u16 pt_st, pt_t, rk_on, pt_spawn;

void trike_reset(void)
{
    u16 k;
    auto_x = 0; tk_off = 72; tk_y = GROUND_Y; tk_vy = 0; tk_cd = 0; tk_spawn = 40;
    for (k = 0; k < N_RAP; k++) rp_st[k] = 0;
    pt_st = 0; rk_on = 0; pt_spawn = 120;
    fx_src = (u8 *)&tk_fx;                       /* tiro do canhao do triciclo no lugar dos socos */
    fx_pend = 1;
}

/* pterodatilo: atravessa a tela pelo alto e solta uma pedra em cima do Dante; tiro ou golpe no pulo derruba.
   Na trilha do triciclo (base = auto_x) e na entrada do Parque (base = cam_x). Sprites 86-88 (livres). */
#define S_PT 86
void ptero_update(void)
{
    s16 sx, dx, base, dxp, dyp;
    u16 t, a, hit;
    base = s_auto ? auto_x : cam_x;
    dxp = (px >> 4);                             /* caixa do Dante */
    dyp = (py >> 4);
    if (pt_spawn) pt_spawn--;
    if (pt_st == 0 && pt_spawn == 0 && base < CAM_MAX - 200 && phase == PH_PLAY) {
        pt_st = 1; pt_x = base + 260; pt_y = 52; pt_t = 0;
    }
    if (pt_st) {
        pt_t++;
        if (pt_st == 1) {
            pt_x -= s_auto ? 1 : 2;
            pt_y = 52 + bob[(pt_t >> 2) & 7] * 2;
            dx = (pt_x + 32) - (dxp + 24);
            if (!rk_on && dx < 10 && dx > -10) { rk_on = 1; rk_x = pt_x + 24; rk_y = pt_y + 22; rk_vy = 0; }
            hit = s_auto ? proj_hits(pt_x + 8, pt_x + 56, pt_y + 2, pt_y + 30) : punch_hits(pt_x + 8, pt_x + 56, pt_y + 2, pt_y + 30);
            if (hit) { pt_st = 2; boom_at(pt_x + 16, pt_y); sfx(SFX_DERROTA); if ((frame & 3) == 0) item_drop(pt_x + 24, pt_y); }
        } else {                                 /* derrubado: cai */
            pt_y += 4;
            if (pt_y > 200) pt_st = 0;
        }
        if (pt_x < base - 70) pt_st = 0;
        if (pt_st == 0) pt_spawn = (s_auto ? 110 : 160) + ((frame * 7) & 63);
    }
    sx = pt_x - base;
    if (pt_st && sx > -64 && sx < 256 && !(pt_st == 2 && (pt_t & 2))) {
        t = ((pt_t >> 3) & 1) ? 328 : 264;
        a = 0x20 | (PAL_ENEMY << 1) | 0x40;          /* olhando para a esquerda (espelhado) */
        spr(S_PT, sx + 32, pt_y, t, a, 1);
        spr(S_PT + 1, sx, pt_y, t + 4, a, 1);
    } else {
        spr_hide(S_PT); spr_hide(S_PT + 1);
    }
    if (rk_on) {                                 /* pedra caindo */
        rk_vy += 4;
        rk_y += rk_vy >> 4;
        if (p_inv == 0 && p_hp && rk_x + 12 > dxp + 10 && rk_x + 4 < dxp + 38 && rk_y + 14 > dyp + 10 && rk_y < dyp + FEET) {
            player_hurt(rk_x, 2);
            if (s_auto) p_inv = 70;
            rk_on = 0;
            boom_at(rk_x - 8, rk_y - 8);
        } else if (rk_y >= GROUND_Y - 14) {
            rk_on = 0;
            boom_at(rk_x - 8, GROUND_Y - 24);
        }
        sx = rk_x - base;
        if (rk_on) spr(S_PT + 2, sx, rk_y, 110, 0x20 | (3 << 1), 0);
        else spr_hide(S_PT + 2);
    } else {
        spr_hide(S_PT + 2);
    }
}

void trike_update(void)
{
    u16 k, f;
    s16 x, sx, bx0, bx1;
    if (p_inv) p_inv--;
    if (auto_x < CAM_MAX) auto_x += 2;           /* rolagem automatica */
    if ((pad & KEY_LEFT) && tk_off > 16) tk_off -= 2;
    if ((pad & KEY_RIGHT) && tk_off < 184) tk_off += 2;
    if ((padn & KEY_B) && tk_y >= GROUND_Y) { tk_vy = -104; sfx(SFX_PULO); }
    tk_vy += GRAV;
    tk_y += tk_vy >> 4;
    if (tk_y >= GROUND_Y) { tk_y = GROUND_Y; tk_vy = 0; }
    if (tk_cd) tk_cd--;
    if (!aura_unlocked) padn &= ~(KEY_Y | KEY_X);   /* (15) sem o poder do 67: so pula e desvia */
    if ((padn & (KEY_Y | KEY_X)) && tk_cd == 0 && pj_v == 0) {      /* canhao do triciclo */
        tk_cd = 12;
        pj_lvl = 1; pj_et = 0; pj_t = 0;
        pj_x = auto_x + tk_off + 40;
        pj_y = tk_y - 46;
        pj_v = 8;
        pj_d = 220;
        sfx(SFX_SOCO_MED);
    }
    px = (auto_x + tk_off) << 4;
    py = (tk_y - FEET) << 4;
    p_ground = (tk_y >= GROUND_Y);
    for (k = 0; k < N_ROCKS; k++) {              /* pedras no caminho: pular! */
        x = rock_x[k];
        if (x + 22 > auto_x + tk_off + 10 && x + 4 < auto_x + tk_off + 40 && tk_y > GROUND_Y - 20) {
            if (tk_off > 8) { tk_off -= 2; if ((frame & 7) == 0) sfx(SFX_BIPE); }   /* bateu na pedra: fica preso (sem dano) */
        }
    }
    ptero_update();
    /* raptors: nascem atras, correm mais que a tela, passam o Dante e voltam de frente */
    if (tk_spawn) tk_spawn--;
    for (k = 0; k < N_RAP; k++) {
        if (rp_st[k] == 0) {
            if (tk_spawn == 0 && auto_x < CAM_MAX - 64) {
                rp_st[k] = 1; rp_x[k] = auto_x - 70; rp_y[k] = GROUND_Y - 64; rp_vy[k] = 0; rp_t[k] = 0;
                tk_spawn = 70 + ((frame * 13) & 63);
            }
            shark_draw(k, 0, 0, 0, 0, 1);
            continue;
        }
        rp_t[k]++;
        if (rp_st[k] == 1) {                     /* correndo atras do Dante */
            rp_x[k] += 4;
            if (rp_x[k] > auto_x + tk_off + 70) rp_st[k] = 2;
        } else if (rp_st[k] == 2) {              /* virou: vem de frente */
            rp_x[k] -= 1;
        } else {                                 /* acertado: cai para tras */
            rp_x[k] += 1;
            rp_vy[k] += 5;
            rp_y[k] += rp_vy[k] >> 4;
            if (rp_y[k] > GROUND_Y + 10) rp_st[k] = 0;
        }
        x = rp_x[k];
        bx0 = x + 14; bx1 = x + 50;
        if (rp_st[k] != 3) {
            if (proj_hits(bx0, bx1, rp_y[k] + 18, rp_y[k] + 64)) {
                rp_st[k] = 3; rp_vy[k] = -50; boom_at(x + 16, rp_y[k] + 20); sfx(SFX_DERROTA);
                if ((frame & 3) == 0) item_drop(x + 24, GROUND_Y - 40);
            } else if (p_inv == 0 && bx0 < auto_x + tk_off + 40 && bx1 > auto_x + tk_off + 8
                       && tk_y > rp_y[k] + 26) {
                player_hurt(x + 32, 3);
                p_inv = 70;
            }
        }
        if (x < auto_x - 90 || x > auto_x + 330) { rp_st[k] = 0; tk_spawn = 30; }
        sx = x - auto_x;
        f = ((rp_t[k] >> 2) & 1) ? 392 : 384;
        shark_draw(k, sx, rp_y[k], f, rp_st[k] == 2, 0);
    }
    /* o triciclo (64x64 na area do chefe) */
    if (tk_y < GROUND_Y) f = F_TK_JUMP;
    else if (tk_cd > 6) f = F_TK_SHOOT;
    else f = F_TK_R0 + ((frame >> 1) % 3);
    if (p_inv && (p_inv & 4)) f = F_TK_HURT;
    et_want = f;
    if (p_inv && (frame & 1)) hide_et();
    else draw_et64(tk_off - 8, tk_y - 64, 0);
}

void draw_croc(s16 sx, s16 sy, u16 flip);
void hide_croc(void);
const u8 sk_spr[9] = {S_ET, S_ET + 1, S_ET + 2, S_ET + 3, S_ET + 4, S_ET + 5, S_SHIP, S_SHIP + 1, S_SHIP + 2};
void hide_sk(void)
{
    u16 i;
    for (i = 0; i < 9; i++) spr_hide(sk_spr[i]);
}
void draw_sk96(s16 sx, s16 sy, u16 flip)
{
    u16 i, j, attr;
    if (sx <= -96 || sx >= 256) { hide_sk(); return; }
    attr = 0x20 | (PAL_ET << 1) | (flip ? 0x40 : 0);
    for (j = 0; j < 3; j++) {
        for (i = 0; i < 3; i++) {
            spr(sk_spr[j * 3 + i], sx + ((flip ? 2 - i : i) << 5), sy + (j << 5), T_ET + (j << 6) + (i << 2), attr, 1);
        }
    }
}
void et_draw(void)
{
    u16 fl;
    et_want = et_f;
    fl = et_face;
    if (cur_stage == 8) { dad_draw(); pr_draw(); }   /* punho verde do pai e blocos do Virus (S_RAY / S_PLANE) */
    if (b96 && (et_state == ES_CARRY || (et_state == ES_FALL && et_t < 150))) { hide_et(); hide_sk(); return; }
    if (cur_stage == 6 || b96) {              /* Skibidi e Virus 96x96: 9 sprites de 32x32, pes no mesmo lugar do quadro 64x64 */
        if (et_state == ES_HURT && (et_t & 2)) { hide_et(); hide_sk(); }
        else draw_sk96(et_x - cam_x - 16, et_y - 32, fl);
        if (cur_stage != 8) spr_hide(S_RAY);
        return;
    }
    if (cur_stage == 7) {
        pr_draw();
        if (s7_air) {
            hide_et();
            if (et_iv && (et_t & 2)) hide_croc();
            else draw_croc(et_x - cam_x, et_y, fl);
        } else {
            hide_croc();
            if (et_state == ES_HURT && (et_t & 2)) hide_et();
            else draw_et64(et_x - cam_x, et_y, !fl);      /* a arte do Sahur olha para a esquerda */
        }
        return;
    }
    if (cur_stage == 8 && et_state == ES_TENT) { hide_et(); return; }
    if (cur_stage >= 3) {
        if ((et_state == ES_HURT && (et_t & 2)) || (cur_stage == 3 && et_state == ES_RAGE && (et_t & 4) && et_t < 40)) hide_et();
        else draw_et64(et_x - cam_x, et_y, fl);
        if (cur_stage != 8) spr_hide(S_RAY);
        return;
    }
    if (et_state == ES_HURT && (et_t & 2)) hide_et();
    else draw_et(et_x - cam_x, et_y, fl);
    if (cur_stage == 2) { pr_draw(); return; }
    if (ray_v) spr(S_RAY, ray_x - cam_x, ray_y, T_RAY, 0x20 | (PAL_ET << 1) | (ray_v < 0 ? 0x40 : 0), 0);
    else spr_hide(S_RAY);
}

void boom_draw(void)
{
    if (boom_t) {
        boom_t--;
        spr(S_BOOM, boom_x - cam_x, boom_y, (boom_t > 8) ? T_POOF0 : T_POOF1, 0x30 | (PAL_FX << 1), 1);
    } else {
        spr_hide(S_BOOM);
    }
}

void boom_at(s16 x, s16 y)
{
    boom_x = x;
    boom_y = y;
    boom_t = 16;
}

/* ===================================================== EFEITOS NOVOS (13) */
void fx_spark(s16 x, s16 y, u16 k)       /* k 0: faisca de impacto (4 quadros); 1: tink do golpe bloqueado (3 quadros) */
{
    fx_x = x; fx_y = y; fx_k = k;
    fx_t = k ? 9 : 8;
}

void fx_icon(u16 k)                      /* k 0: '!' amarelo (fraqueza); 1: escudo rachado (bloqueado). Em cima do chefe */
{
    ic_k = k;
    ic_t = 24;
    ic_x = et_x + 32;
    ic_y = et_y - 16;
    if (cur_stage == 6) ic_y = et_y - 48;    /* Skibidi e Virus: quadro 96x96 */
    if (b96) ic_y = et_y - 48;
    if (cur_stage == 1) ic_x = et_x + 24;
    if (ic_y < 24) ic_y = 24;
    /* (15) longe das barras do HUD (BG3 de prioridade alta cobre os sprites): com o chefe na parede o '!' sumia */
    if (ic_x < cam_x + 44) ic_x = cam_x + 44;
    if (ic_x > cam_x + 220) ic_x = cam_x + 220;
}

void fx_inval(void)                      /* alguem escreveu por cima dos lugares dos efeitos: reenviar */
{
    fxs_cur[0] = 0xFFFF; fxs_cur[1] = 0xFFFF; fxs_cur[2] = 0xFFFF;
}

void fx_reset(void)                      /* fase nova / VRAM recarregada */
{
    fx_inval();
    fxs_want[0] = 0xFFFF; fxs_want[1] = 0xFFFF; fxs_want[2] = 0xFFFF;
    fx_t = 0; ic_t = 0; fb_raw = 0; fb_blk = 0; fb_snd = 0; fb_flash = 0;
    spr_hide(S_FXS); spr_hide(S_FXI); spr_hide(S_FXG); spr_hide(S_BLK); spr_hide(S_BLK + 1);
}

/* os gatos 2-3 do carregado do treinador usam os mesmos tiles: enquanto eles existem, os efeitos esperam */
u16 fx_ok(void)
{
    if (outfit != 1) return 1;
    if (cat3_pend) return 0;
    if (throw_n) return 0;
    if (ball_st[1]) return 0;
    if (ball_st[2]) return 0;
    if (cat_st[1]) return 0;
    if (cat_st[2]) return 0;
    return 1;
}

/* centro da porta secreta da area atual, se o bau dela ainda esta fechado (0 = sem brilho) */
s16 glint_door(void)
{
    if (fin_on) return 0;
    if (chr) return 0;
    if (in_room) return 0;
    if (cur_stage >= 2) { if (cur_stage <= 6) { if (abil & (1 << (cur_stage - 2))) return 0; } }
    if (cur_area == 2) return 924;
    if (cur_area == AREA_PRAIA) return LOJA_X + 60;
    if (cur_area == AREA_SHOP) return SDOOR_X + 48;
    if (cur_area == AREA_PARK) return TENDA_X + 46;
    if (cur_area == AREA_MINE) return MINA_X + 50;
    if (cur_area == AREA_BASE) { if ((beaten & 4) && !fin_unl) { if (all_items()) return NAOENTRE_X + 44; } }
    return 0;
}

const s16 gl_dx[4] = {-18, 14, -4, 22};
const s16 gl_dy[4] = {-78, -50, -92, -64};

/* bloco rachado da caverna do Minecraft: so o pisao quebra; o soco faz 'tink'. Dentro: um milk shake */
void block_update(u16 ok)
{
    s16 sx, d, ax0, pxp;
    u16 q, a;
    if (cur_area != BK_AREA) return;
    sx = BK_X - cam_x;
    pxp = px >> 4;
    if (bk_st == 0 && phase == PH_PLAY) {
        if (!melee_on()) bk_tk = 0;
        else if (p_fin == 6) {                         /* onda do pisao (56 px para cada lado) */
            d = pxp + 16 - (BK_X + 8);
            if (d > -72) { if (d < 72) { if ((py >> 4) + FEET >= GROUND_Y - 40) { bk_st = 1; bk_t = 0; sfx(SFX_EXPLODE); hitstop = 4; } } }
        } else if (!bk_tk) {                           /* soco, chute, voadora: tink */
            if (p_face) ax0 = pxp + 16 - melee_reach(); else ax0 = pxp + 16;
            if (ax0 < BK_X + 16) { if (ax0 + melee_reach() > BK_X) { if ((py >> 4) + FEET > GROUND_Y - 32) {
                bk_tk = 1;
                hit_x = p_face ? BK_X + 12 : BK_X + 4; hit_y = (py >> 4) + 20;
                if (hit_y < GROUND_Y - 30) hit_y = GROUND_Y - 30;
                fx_spark(hit_x, hit_y, 1); fx_icon(1); ic_x = BK_X + 8; ic_y = GROUND_Y - 52; fb_snd = 2;
            } } }
        }
    } else if (bk_st == 1) {                           /* rachando */
        bk_t++;
        if (bk_t >= 12) {
            bk_st = 2;
            boom_at(BK_X - 8, GROUND_Y - 40);
            sfx(SFX_DERROTA);
            item_put(BK_X, IT_SHAKE);
        }
    }
    q = FXQ_BLOCK + bk_st;
    if (!ok || sx < -16 || sx > 256) { spr_hide(S_BLK); spr_hide(S_BLK + 1); return; }
    fxs_want[2] = q;
    if (fxs_cur[2] != q) { spr_hide(S_BLK); spr_hide(S_BLK + 1); return; }
    a = 0x20 | (PAL_FX << 1);
    if (bk_st == 2) { spr(S_BLK, sx, GROUND_Y - 16, fxs_tile[2], a, 0); spr_hide(S_BLK + 1); return; }
    if (bk_st == 1) sx += (bk_t & 2) ? 1 : -1;
    spr(S_BLK, sx, GROUND_Y - 32, fxs_tile[2], a, 0);
    spr(S_BLK + 1, sx, GROUND_Y - 16, fxs_tile[2], a, 0);
}

/* uma vez por quadro, depois dos chefes e inimigos */
void fx_update(void)
{
    u16 q, ok, t;
    s16 sx, gx;
    ok = fx_ok();
    if (fb_snd == 1) {                                 /* fraqueza: mais agudo, pausa maior e flash branco no chefe */
        sfx_p(SFX_ACERTA, sfx_rate[SFX_ACERTA] + 1);
        hitstop = 6;
        if (et_state == ES_HURT) { etpal_src = (u8 *)flash_pal; etpal_pend = 1; fb_flash = 3; }
    } else if (fb_snd == 2) {
        sfx_p(SFX_BIPE, sfx_rate[SFX_BIPE] + 2);        /* tink */
    }
    fb_snd = 0;
    if (fb_flash) {
        fb_flash--;
        if (!fb_flash) { etpal_src = s_objpal + 64; etpal_pend = 1; etpal_fix(); }
    }
    /* faisca / tink no ponto do acerto */
    if (fx_t && ok) {
        if (fx_k) q = FXQ_TINK + (9 - fx_t) / 3;
        else q = FXQ_SPARK + ((8 - fx_t) >> 1);
        fx_t--;
        fxs_want[0] = q;
        sx = fx_x - cam_x - 8;
        if (fxs_cur[0] == q && sx > -16 && sx < 256)
            spr(S_FXS, sx, fx_y - 8, fxs_tile[0], 0x30 | ((fx_k ? PAL_FX : PAL_ENERGY) << 1), 0);
        else spr_hide(S_FXS);
    } else {
        fx_t = 0;
        spr_hide(S_FXS);
    }
    /* '!' ou escudo em cima do chefe (sobe devagar, pisca no fim) */
    if (ic_t && ok) {
        q = ic_k ? FXQ_SHIELD : FXQ_EXCL;
        fxs_want[1] = q;
        if ((ic_t & 3) == 0) ic_y--;
        ic_t--;
        sx = ic_x - cam_x - 8;
        t = 1;
        if (ic_t < 6) { if (ic_t & 1) t = 0; }
        if (fxs_cur[1] == q && t && sx > -16 && sx < 256) spr(S_FXI, sx, ic_y, fxs_tile[1], 0x30 | (PAL_FX << 1), 0);
        else spr_hide(S_FXI);
    } else {
        ic_t = 0;
        spr_hide(S_FXI);
    }
    /* brilho na porta secreta enquanto o bau dela esta fechado: 4 quadros a cada ~2 s, num ponto diferente da porta */
    gx = glint_door();
    t = frame & 63;
    spr_hide(S_FXG);
    if (gx && ok && phase == PH_PLAY && t < 12) {
        q = FXQ_GLINT + t / 3;
        fxs_want[2] = q;
        sx = gx + gl_dx[(frame >> 6) & 3] - cam_x - 8;
        if (fxs_cur[2] == q && sx > -16 && sx < 256) spr(S_FXG, sx, GROUND_Y + gl_dy[(frame >> 6) & 3], fxs_tile[2], 0x30 | (PAL_ENERGY << 1), 0);
    }
    block_update(ok);
}

/* ========================================================= TELAS DE IMAGEM */
void pic_load(u8 *a, u8 *b, u8 *pal, u16 txt);

void pic_show(u8 *a, u8 *b, u8 *pal, u16 txt)
{
    pic_load(a, b, pal, txt);
    setFadeEffect(FADE_IN);
}

void pic_load(u8 *a, u8 *b, u8 *pal, u16 txt)
{
    u16 i;
    u8 *t;

    setScreenOff();
    vbl_on = 0;
    sprites_clear();
    dmaCopyVram(a, 0x0000, 32768);
    dmaCopyVram(b, 0x4000, PIC_B_SIZE);
    dmaCopyVram(&pic_map, 0x6400, 2048);
    dmaCopyVram(&font4, 0x7000, SZ_FONT4);
    vram_fill(0x6800, 0, 1024);
    t = (u8 *)&texts + (txt << 5);
    REG_VMAIN = 0x80;
    REG_VMADDLH = 0x6800 + 26 * 32;
    for (i = 0; i < 32; i++) REG_VMDATALH = 0x2001 + t[i];
    dmaCopyCGram(pal, 0, 480);
    bgSetGfxPtr(0, 0x0000);
    bgSetMapPtr(0, 0x6400, SC_32x32);
    bgSetGfxPtr(1, 0x7000);
    bgSetMapPtr(1, 0x6800, SC_32x32);
    setMode(BG_MODE3, 0);
    REG_CGADSUB = 0;
    REG_CGWSEL = 0;
    bgSetScroll(0, 0, SCROLL_Y);
    bgSetScroll(1, 0, SCROLL_Y);
}

/* espera n quadros; devolve 2 se apertou START, 1 se apertou outro botao */
u16 wait_frames(u16 n)
{
    while (n) {
        WaitForVBlank();
        spcProcess();
        padn = padsDown(0);
        if (padn & KEY_START) return 2;
        if (padn & (KEY_A | KEY_B | KEY_Y | KEY_X)) return 1;
        n--;
    }
    return 0;
}

u16 title_sel, stage_done;

u16 title_menu(void);
void credits_run(void);
void title_run(void)
{
    u16 t;
    title_sel = 0;
    pic_show(&pic_title_a, &pic_title_b, &pic_title_pal, TXT_START);
    t = 0;
    while (1) {
        WaitForVBlank();
        spcProcess();
        padn = padsDown(0);
        t++;
        if ((t & 31) == 0) {
            if (t & 32) bgSetDisable(1);
            else bgSetEnable(1);
        }
        if (padn & KEY_START) { sfx(SFX_OK); bgSetEnable(1); title_sel = title_menu(); break; }
        if (padn & KEY_SELECT) { title_sel = 1; break; }   /* atalho: direto para a escolha de fases */
    }
    sfx(SFX_OK);
    spcProcess();
    setFadeEffect(FADE_OUT);
}

void intro_run(void)
{
    pic_show(&pic_p1_a, &pic_p1_b, &pic_p1_pal, CAP_1);
    if (wait_frames(300) == 2) { setFadeEffect(FADE_OUT); return; }
    setFadeEffect(FADE_OUT);
    pic_show(&pic_p2_a, &pic_p2_b, &pic_p2_pal, CAP_2);
    if (wait_frames(300) == 2) { setFadeEffect(FADE_OUT); return; }
    setFadeEffect(FADE_OUT);
    pic_show(&pic_p3_a, &pic_p3_b, &pic_p3_pal, CAP_NONE);
    wait_frames(150);
    setFadeEffect(FADE_OUT);
}

/* totem do checkpoint do meio da fase: tela apagada; depois de passar, check verde */
void draw_totem(void)
{
    s16 sx;
    u16 a;
    sx = CP_MID_X - cam_x;
    if (phase >= PH_BOSSIN || cur_stage >= 3 || sx < -32 || sx > 256) {   /* Praia: o lugar do totem e dos tubaroes */
        spr_hide(S_FLAG); spr_hide(S_FLAG + 1); spr_hide(S_FLAG + 2);
        return;
    }
    a = 0x20 | (PAL_FOOD << 1);
    spr(S_FLAG, sx, GROUND_Y - 48, T_TOTEM, a, 1);
    spr(S_FLAG + 1, sx, GROUND_Y - 16, T_TOTEM + 64, a, 0);
    spr(S_FLAG + 2, sx + 16, GROUND_Y - 16, T_TOTEM + 66, a, 0);
}

/* ===================================================== SALA SECRETA */
#define CHEST_X  ((cur_stage >= 3) ? ARENA_X + 176 : 176)    /* na sala secreta */
#define CHEST_Y  144
#define DOOR_X0  898    /* centro do Dante entre esses x: seta para cima entra no portao */
#define DOOR_X1  950
#define RDOOR_X0 42     /* o mesmo portao, dentro da sala */
#define RDOOR_X1 94
#define DOOR_PX  908    /* onde o Dante volta para a rua */
void draw_chest(void);
/* volta da tela do oDantz para a fase: recarrega a VRAM e as paletas sem mexer no estado do jogo */
void etpal_fix(void)
{
    if (cur_stage == 3 && et_bar == 1) { etpal_src = fin_on ? (u8 *)&bl_pal_p : (u8 *)&bl_pal_r; etpal_pend = 1; }
    if (cur_stage == 7 && !s7_air) { etpal_src = fin_on ? (u8 *)&s7_pal_bp : (u8 *)&s7_pal_b; etpal_pend = 1; }
    if (b96 && et_bar == 1) { etpal_src = (u8 *)&vx_pal_b; etpal_pend = 1; }
    if (b96 && et_bar == 2) { etpal_src = (u8 *)&vx_pal_a; etpal_pend = 1; }
}

void stage_video(void)
{
    s16 c, c0;
    setScreenOff();
    vbl_on = 0;
    sprites_clear();
    dmaCopyVram(&obj, VR_OBJ, SZ_OBJ);
    fx_reset();                            /* (13) os lugares dos efeitos voltaram vazios */
    if (cur_stage <= 6) {
        dmaCopyVram((u8 *)&letters_gfx + (cur_stage - 1) * 128, VR_OBJ + (T_LTR << 4), 64);
        dmaCopyVram((u8 *)&letters_gfx + (cur_stage - 1) * 128 + 64, VR_OBJ + ((T_LTR + 16) << 4), 64);
    }
    dmaCopyVram((u8 *)&ch_hammer, VR_OBJ + (T_HAM << 4), 64);
    dmaCopyVram((u8 *)&ch_hammer + 64, VR_OBJ + ((T_HAM + 16) << 4), 64);
    face_fix();
    dmaCopyVram(s_obj2, VR_OBJ2, SZ_OBJ2);
    dmaCopyVram(&hud, VR_HUD, SZ_HUD);
    dmaCopyVram(s_bg1, VR_BG1DAT, s_szbg1);
    dmaCopyVram(s_bg2, VR_BG2DAT, s_szbg2);
    dmaCopyVram(s_sky, VR_BG2MAP, SZ_SKY_MAP);
    vram_fill(VR_HUDMAP, 0, 1024);
    vram_fill(VR_BG1MAP, 0, 2048);
    dmaCopyCGram(s_bgpal, 0, SZ_BG_PAL);
    dmaCopyCGram(s_objpal, 128, SZ_OBJ_PAL);
    aura_ld = 0xFFFF; aura_want = 0xFFFF; aura_pend = 0; aura_vis = 0;   /* a paleta 4 voltou a da fase: a aura reenvia a dela */
    oamInitGfxAttr(VR_OBJ, OBJ_SIZE16_L32);
    bgSetGfxPtr(0, VR_BG1);
    bgSetMapPtr(0, VR_BG1MAP, SC_64x32);
    bgSetGfxPtr(1, VR_BG2);
    bgSetMapPtr(1, VR_BG2MAP, SC_32x32);
    bgSetGfxPtr(2, VR_HUD);
    bgSetMapPtr(2, VR_HUDMAP, SC_32x32);
    setMode(BG_MODE1, BG3_MODE1_PRIORITY_HIGH);
    bgSetEnable(0);
    bgSetEnable(1);
    bgSetEnable(2);
    REG_TS = 0x03;
    REG_CGWSEL = 0x02;
    REG_CGADSUB = 0x50;
    bgSetScroll(0, cam_x, SCROLL_Y);
    bgSetScroll(1, bg2_x, SCROLL_Y);
    bgSetScroll(2, 0, SCROLL_Y);
    c0 = (cam_x >> 3) - 1;
    if (c0 < 0) c0 = 0;
    for (c = c0; c < c0 + 36; c++) {
        if (c < LEVEL_COLS) dmaCopyVramCol(s_lvl + c * 56, col_addr(c & 63), 56);
    }
    dante_cur = 0xFFFF;
    et_inval();                            /* so recopia o chefe se ele estiver na tela (senao o quadro dele cai em cima dos inimigos) */
    apply_outfit(outfit);                  /* paleta da roupa atual, fantasma, icone e golpes */
    etpal_fix();
    if (mom_on) pal_pend |= 16;
    totem_pend = (checkpoint != 0); if (cur_stage >= 3) totem_pend = 0;   /* o totem so existe nas fases 1-2 (nas outras o lugar dele e do inimigo grande, do tentaculo e do chinelo) */
    msg_hide();
    msg_t = MSG_OFF;
    draw_hud();
    vbl_on = 1;
    setFadeEffect(FADE_IN);
}

void enemies_hide(void);
/* entra (1) ou sai (0) da sala pelo portao: escurece, troca o mapa e a colisao, clareia */
void room_go(u16 enter)
{
    u16 c;
    setFadeEffect(FADE_OUT);
    vbl_on = 0;
    setScreenOff();
    for (c = 0; c < N_ITEMS; c++) { it_t[c] = 0; spr_hide(S_ITEM + c); }
    for (c = 0; c < NB; c++) { ball_st[c] = 0; cat_st[c] = 0; }
    throw_n = 0;
    pj_v = 0; pj_t = 0;
    p_atk = 0; p_charge = 0; p_dash = 0; p_mode = M_NORMAL;
    vx = 0; vy = 0;
    col_pending = 0;
    if (enter) {
        in_room = 1;
        s_coll = (u8 *)&room_coll_2;
        for (c = 0; c < 32; c++) dmaCopyVramCol((u8 *)&room_map_2 + c * 56, col_addr(c), 56);
        cam_x = 0; cam_col = 0;
        bgSetScroll(0, 0, SCROLL_Y);
        bgSetScroll(1, 0, SCROLL_Y);      /* (15) BG2 ligado: as bordas transparentes dos props mostravam o preto do fundo (a sala ja vem preenchida pelo stage2) */
        px = (RDOOR_X0 + 8 - 16) << 4;
        enemies_hide();
    } else {
        in_room = 0;
        s_coll = (u8 *)&coll_2;
        px = (DOOR_PX - 16) << 4;
        cam_x = DOOR_PX - 128;
        cam_col = cam_x >> 3;
        bg2_x = (cam_x * 9) >> 7;
        for (c = cam_col - 1; c < cam_col + 34; c++) dmaCopyVramCol(s_lvl + c * 56, col_addr(c & 63), 56);
        bgSetScroll(0, cam_x, SCROLL_Y);
        bgSetScroll(1, bg2_x, SCROLL_Y);
        bgSetEnable(1);
    }
    py = (GROUND_Y - FEET) << 4;
    for (c = 0; c < 8; c++) { hist_x[c] = px >> 4; }
    player_draw();
    draw_chest();
    vbl_on = 1;
    setFadeEffect(FADE_IN);
}

/* seta para cima de pe no portao certo (na rua ou dentro da sala) */
void room_check(void)
{
    s16 cx;
    if (cur_area != 2) return;               /* so a rua da Escola tem portao secreto */
    if (phase != PH_PLAY) return;
    if (!p_ground) return;
    if (tf_t) return;
    if (p_hurt) return;
    if (in_room && chest_st == 1) return;     /* espera o holograma terminar */
    cx = (px >> 4) + 16;
    if (in_room && (pad & KEY_LEFT) && cx <= 14) { room_go(0); return; }     /* sai pelas laterais */
    if (in_room && (pad & KEY_RIGHT) && cx >= 240) { room_go(0); return; }
    if (!(padn & KEY_UP)) return;
    if (!in_room && cx >= DOOR_X0 && cx <= DOOR_X1) room_go(1);
    else if (in_room && cx >= RDOOR_X0 && cx <= RDOOR_X1) room_go(0);
}

/* ===================================================== BAU COM HOLOGRAMA */
#define S_CHEST  56
u16 chest_here(void)
{
    if (cur_area == AREA_ELOJA) return all_items();   /* porta-retrato: so com todos os itens */
    if (cur_area == AREA_LOJA) return 1;     /* ifs separados: o compilador erra || longos */
    if (is_loja(cur_area)) return 1;
    if (cur_area != 2) return 0;
    if (in_room) return 1;
    return 0;
}

/* bau: poder da fase (Escola Six Seven, Praia dash, Shopping pulo duplo, Parque pulo na parede, Minecraft pisao) */
void chest_grant(void)
{
    abil |= 1 << (cur_stage - 2);
    unlocks_apply();
    aura_ok = aura_unlocked;
    big_ok = big_unlocked;
    dash_ok = airdash_unlocked;
}

/* Espaco, sala "NAO ENTRE": porta-retrato da familia com o oValtz riscado (spoiler) */
void photo_update(void)
{
    if (chest_st == 0 && chest_here() && touches_dante(CHEST_X + 4, CHEST_X + 28, CHEST_Y + 2, CHEST_Y + 32)) {
        chest_st = 1;
        chest_t = 0;
        say(SAY_FOTO1, 3);
    } else if (chest_st == 1) {
        chest_t++;
        vx = 0;
        if (chest_t == 2) {
            chest_st = 2; msg_hide();
            ph_seen = 1;                                 /* (15) viu o porta-retrato: depois da casa o sequestro roda direto */
            if ((beaten & 4) && !fin_unl) kid_req = 1;   /* depois do Sahur e da casa: o sequestro, a mensagem do pai e a fase final */
        }
    }
}

void chest_update(void)
{
    if (cur_stage == 7) { photo_update(); return; }
    if (chest_st == 0 && chest_here() && touches_dante(CHEST_X + 4, CHEST_X + 28, CHEST_Y + 2, CHEST_Y + 32)) {
        chest_st = 1;
        chest_t = 0;
        chest_grant();
        sfx(SFX_PODER);
        boom_at(CHEST_X, CHEST_Y - 16);
        say(SAY_BAU2 + cur_stage - 2, 1);        /* uma caixa so com tudo; aperte para fechar */
        chest_st = 2;
    }
}

void draw_chest(void)
{
    s16 sx;
    sx = CHEST_X - cam_x;
    if (!chest_here() || phase >= PH_BOSSIN || sx < -32 || sx > 256) {
        spr_hide(S_CHEST);
        return;
    }
    spr(S_CHEST, sx, CHEST_Y, chest_st ? T2_CHEST1 : T2_CHEST0, 0x20 | (PAL_FOOD << 1), 1);
}

/* ============================================================ CENA FINAL */
void draw_ship(void)
{
    s16 sx;
    u16 a, af;
    sx = ship_x - cam_x;
    a = 0x30 | (PAL_ET << 1);
    af = a | 0x40;
    spr(S_SHIP, sx, ship_y, T_SHIP, a, 1);
    spr(S_SHIP + 1, sx + 32, ship_y, T_SHIP + 4, a, 1);
    spr(S_SHIP + 2, sx, ship_y + 32, T_SHIP + 64, a, 1);
    spr(S_SHIP + 3, sx + 32, ship_y + 32, T_SHIP + 68, a, 1);
    spr(S_SHIP + 4, sx + 64, ship_y, T_SHIP + 4, af, 1);
    spr(S_SHIP + 5, sx + 96, ship_y, T_SHIP, af, 1);
    spr(S_SHIP + 6, sx + 64, ship_y + 32, T_SHIP + 68, af, 1);
    spr(S_SHIP + 7, sx + 96, ship_y + 32, T_SHIP + 64, af, 1);
}

void hide_ship(void)
{
    u16 i;
    for (i = 0; i < 8; i++) spr_hide(S_SHIP + i);
}

/* raio trator: janela de cor soma verde no cenario so dentro da faixa */
void beam_set(u16 on)
{
    s16 cx, w, l, r;
    if (!on) {
        REG_WOBJSEL = 0;
        REG_CGWSEL = 0x02;
        REG_CGADSUB = 0x50;
        REG_COLDATA = 0xE0;
        return;
    }
    cx = ship_x - cam_x + 64;
    w = 20 + ((frame >> 1) & 3) * 2;
    l = cx - w; r = cx + w;
    if (l < 0) l = 0;
    if (r > 255) r = 255;
    REG_WH0 = l;
    REG_WH1 = r;
    REG_WOBJSEL = 0x20;
    REG_CGWSEL = 0x10;                   /* soma a cor fixa so dentro da janela */
    REG_CGADSUB = 0x33;
    REG_COLDATA = 0x20 | 3;
    REG_COLDATA = 0x40 | (10 + (frame & 3));
    REG_COLDATA = 0x80 | 8;
}

void draw_portrait(void)
{
    u16 a;
    if (say_on) {                       /* retrato na 1a tabela (cols 6-11) e paleta 7; sprites 0-5 (icone e itens) */
        a = 0x30 | (3 << 1);
        spr(0, 16, 16, 6, a, 1);
        spr(1, 48, 16, 10, a, 0);
        spr(2, 48, 32, 42, a, 0);
        spr(3, 16, 48, 70, a, 0);
        spr(4, 32, 48, 72, a, 0);
        spr(5, 48, 48, 74, a, 0);
        return;
    }
    a = 0x30 | (PAL_ET << 1);
    spr(S_PORT, 16, 16, T_PORT, a, 1);
    spr(S_PORT + 1, 48, 16, T_PORT + 4, a, 0);
    spr(S_PORT + 2, 48, 32, T_PORT + 36, a, 0);
    spr(S_PORT + 3, 16, 48, T_PORT + 64, a, 0);
    spr(S_PORT + 4, 32, 48, T_PORT + 66, a, 0);
    spr(S_PORT + 5, 48, 48, T_PORT + 68, a, 0);
}

void dlg_build_map(void)
{
    u16 r, c, *m;
    for (r = 0; r < 10; r++)
        for (c = 0; c < 32; c++) dlgmap[r][c] = DLG_BLANK;
    m = dlgmap[DLG_ROW];                          /* borda de cima */
    m[1] = 0x2000 | (DLG_BOX + 5);
    for (c = 2; c < 7; c++) m[c] = 0x2000 | (DLG_BOX + 1);
    m[7] = 0x2000 | (DLG_BOX + 6);
    m[8] = 0x2000 | (DLG_BOX + 5);
    for (c = 9; c < 30; c++) m[c] = 0x2000 | (DLG_BOX + 1);
    m[30] = 0x2000 | (DLG_BOX + 6);
    for (r = 0; r < 5; r++) {
        m = dlgmap[DLG_ROW + 1 + r];
        m[1] = 0x2000 | (DLG_BOX + 3);
        m[7] = 0x2000 | (DLG_BOX + 4);
        m[8] = 0x2000 | (DLG_BOX + 3);
        for (c = 0; c < 21; c++) m[9 + c] = 0x2000 | (DLG_PAGE + r * 21 + c);
        m[30] = 0x2000 | (DLG_BOX + 4);
    }
    m = dlgmap[DLG_ROW + 6];                      /* borda de baixo */
    m[1] = 0x2000 | (DLG_BOX + 7);
    for (c = 2; c < 7; c++) m[c] = 0x2000 | (DLG_BOX + 2);
    m[7] = 0x2000 | (DLG_BOX + 8);
    m[8] = 0x2000 | (DLG_BOX + 7);
    for (c = 9; c < 30; c++) m[c] = 0x2000 | (DLG_BOX + 2);
    m[30] = 0x2000 | (DLG_BOX + 8);
}

void dlg_page(u16 i)
{
    dlg_i = i;
    dlg_pp = dlg_port[i];
    dlg_psrc = (u8 *)&dlg_pages + i * 1680;
    dlg_t = 0;
    dlg_pend |= 6;
    dlg_arrow = 2;
    vz_want = dlg_vpose[i];
}

/* fala de personagem dentro da fase: a mesma caixa com retrato da cena da fase 1.
   Para o jogo, mostra n paginas a partir de k e depois devolve o que a caixa e o retrato cobriram. */
void etpal_fix(void);
u8 *say_src(u16 k)
{
    if (k >= 36) return (u8 *)&say_pages3 + (k - 36) * 1680;
    if (k >= 18) return (u8 *)&say_pages2 + (k - 18) * 1680;
    return (u8 *)&say_pages + k * 1680;
}
u16 port_save[576];
/* ha copia grande esperando o VBlank? (le a VRAM so depois delas, senao a leitura passa do VBlank) */
u16 vram_busy(void)
{
    if (fx_pend) return 1;
    if (award_pend) return 1;
    if (ship_pend) return 1;
    if (icon_pend) return 1;
    if (objr_pend) return 1;
    if (cat3_pend) return 1;
    if (dante_want != dante_cur) return 1;
    return 0;
}
/* le da VRAM (fora do DMA): 48 words por VBlank */
void port_vsave(void)
{
    u16 r, h, i, j, t;
    t = 0;
    while (vram_busy() && t < 30) { WaitForVBlank(); t++; }
    vbl_on = 0;                               /* so o OAM no NMI: o VBlank inteiro fica para a leitura */
    j = 0;
    for (r = 0; r < 6; r++) {
        for (h = 0; h < 2; h++) {
            WaitForVBlank();
            REG_VMAIN = 0x80;
            REG_VMADDLH = VR_OBJ + (r << 8) + (6 << 4) + h * 48;
            for (i = 0; i < 48; i++) { port_save[j] = *(vuint16 *)0x2139; j++; }
        }
    }
    vbl_on = 1;
}

/* Skibidi / Virus (96x96) de volta inteiro antes de a fase continuar (3 VBlanks, com vbl_on desligado) */
void et_sync96(void)
{
    u16 h, r;
    u8 *p;
    p = s_et + et_want * 4608;
    for (h = 0; h < 3; h++) {
        WaitForVBlank();
        for (r = 0; r < 4; r++) { dmaCopyVram(p, VR_OBJ2 + ((r + (h << 2)) << 8), 384); p += 384; }
    }
    et_cur = et_want;
    et_half = 0;
}

/* esconde o que usa os tiles que a caixa de fala ocupa: colunas 6-11 da 1a tabela (retrato) e paleta 3.
   Tudo isso e redesenhado pelo laco da fase no quadro seguinte ao fechamento. */
void say_hide(void)
{
    u16 i;
    for (i = 0; i < 4; i++) { spr_hide(S_MOM + i); spr_hide(sh_spr + i); }
    spr_hide(S_SLIP);
    spr_hide(S_AWARD);                        /* premio / pote de macarrao (tile 6) */
    spr_hide(S_FX);
    spr_hide(S_BIGFIST);
    for (i = 0; i < 4; i++) spr_hide(S_BALL2 + i);   /* bolas e gatos 2-3 */
    if (aura_vis) aura_hide();                /* aura: some com a caixa aberta (o say() tira a pose ao fechar) */
    spr_hide(S_FXS); spr_hide(S_FXI); spr_hide(S_FXG);   /* (13) efeitos: a paleta 3 vira a do retrato */
    spr_hide(S_BLK); spr_hide(S_BLK + 1);
}

/* pagina de narracao (sem nome na caixa)? Nela o retrato pode ser o de quem joga. */
u16 say_noname(u16 k)
{
    if (k == SAY_AURA) return 1;
    if (k == SAY_WIN2) return 1;
    if (k == SAY_WIN3) return 1;
    if (k == SAY_WIN4) return 1;
    if (k == SAY_WIN5) return 1;
    if (k == SAY_WIN6) return 1;
    if (k == SAY_WIN7) return 1;
    if (k == SAY_MAC) return 1;
    if (k == SAY_VIT) return 1;
    if (k == SAY_SOMB2) return 1;
    if (k == SAY_VP2) return 1;
    return 0;
}
/* retrato da pagina k: no pos-jogo com a mae ou o pai, a narracao mostra o rosto de quem joga
   (mae feliz = pagina 6 da conversa da fase 1; pai = o retrato de "Sai daqui, Sahur!") */
u16 say_pp(u16 k)
{
    u16 p;
    p = say_port[k];
    if (!chr) return p;
    if (!say_noname(k)) return p;
    if (chr == 1) p = dlg_port[6];
    else p = say_port[SAY_VALTZ];
    return p;
}

/* (15) ao fechar a caixa: o quadro atual do chefe (ate 64x64) direto, com a tela ligada (uma linha por VBlank).
   Antes voltava a folha fixa da fase e o chefe caido (Shin, T-Rex) aparecia cortado ou trocado por um quadro */
void say_etback(void)
{
    u16 r, n, w;
    u8 *p;
    if (phase < PH_BOSSIN) return;
    if (cur_stage == 6) return;
    if (b96) return;
    if (s7_air) return;
    if (et_want == 0xFFFF) return;
    if (cur_stage >= 3) { p = s_et + (et_want << 11); n = 8; }
    else { p = s_et + (et_want << 10) + (et_want << 9); n = 6; }
    w = 0;
    for (r = 0; r < n; r++) {
        if ((r & 1) == 0) WaitForVBlank();
        dmaCopyVram(p, VR_OBJ2 + (r << 8), 256);
        p += 256;
        w++;
    }
}

void say(u16 k, u16 n)
{
    u16 i, r;
    u8 *p;
    for (i = 0; i < 8; i++) spr_hide(S_SHIP + i);
    for (i = 0; i < 6; i++) spr_hide(S_PLANE + i);
    spr_hide(S_ICON);
    say_hide();
    port_vsave();
    msg_hide();
    msg_t = MSG_OFF;
    dlg_build_map();
    say_on = 1;
    dlg_pend = 1;
    dlg_i = 0;
    dlg_pp = say_pp(k);
    dlg_psrc = say_src(k);
    dlg_pend |= 6;
    dlg_arrow = 2;
    dlg_t = 0;
    sfx(SFX_BIPE);
    while (1) {
        WaitForVBlank();
        spcProcess();
        padn = padsDown(0);
        dlg_t++;
        if (dlg_pend == 0) draw_portrait();
        if (dlg_t > 30 && (dlg_t & 15) == 0) dlg_arrow = (dlg_t & 16) ? 1 : 2;
        if (dlg_t > 40 && dlg_pend == 0 && (padn & (KEY_A | KEY_B | KEY_Y | KEY_START))) {
            n--;
            if (n == 0) break;
            k++;
            dlg_pp = say_pp(k);
            dlg_psrc = say_src(k);
            dlg_pend |= 6;
            dlg_arrow = 2;
            dlg_t = 0;
            sfx(SFX_BIPE);
        }
    }
    for (i = 0; i < 6; i++) spr_hide(i);
    for (i = 0; i < 320; i++) ((u16 *)dlgmap)[i] = 0;
    dlg_pend = 8;
    dlg_arrow = 0;
    while (dlg_pend) { WaitForVBlank(); spcProcess(); }
    /* devolve a segunda tabela de sprites (retrato e texto ficaram nela) e a paleta 2 */
    vbl_on = 0;
    for (r = 0; r < 6; r++) {
        WaitForVBlank();
        p = s_obj2 + (r << 9);
        dmaCopyVram(p, VR_OBJ2 + (r << 8), 256);
    }
    for (r = 8; r < 12; r++) {
        WaitForVBlank();
        dmaCopyVram(s_obj2 + (r << 9), VR_OBJ2 + (r << 8), 512);
    }
    say_etback();                             /* (15) chefe 64x64 / 64x48 caido: volta o quadro dele, nao a folha fixa */
    WaitForVBlank();
    dmaCopyCGram(s_objpal + 64, 128 + 32, 32);
    dmaCopyCGram(s_objpal + 96, 128 + 48, 32);
    for (r = 0; r < 6; r++) {
        WaitForVBlank();
        dmaCopyVram((u8 *)port_save + r * 192, VR_OBJ + (r << 8) + (6 << 4), 192);
    }
    say_on = 0;
    et_inval();
    if (et_cur == 0xFFFF) {                   /* chefe 96x96 na tela: devolve o quadro inteiro antes de redesenhar */
        if (cur_stage == 6) et_sync96();
        else if (b96) et_sync96();
    }
    totem_pend = (checkpoint != 0); if (cur_stage >= 3) totem_pend = 0;   /* o totem so existe nas fases 1-2 (nas outras o lugar dele e do inimigo grande, do tentaculo e do chinelo) */
    etpal_fix();
    draw_hud();
    padn = 0;
    p_charge = 0;                             /* soltar o Y para fechar a caixa nao dispara o soco carregado */
    if (p_mode == M_AURA) p_mode = M_NORMAL;
    vbl_on = 1;
    spcProcess();
}


/* ============================================================ CHEFE 7: Tung Tung Tung Sahur
   Barra 1: no Bombardiro Crocodilo (quadros 128x64, et_7a): cruza a arena no alto soltando bombas e da rasantes;
   depois do rasante fica baixo um tempo (hora de bater). Barra 2: o aviao cai e o Sahur luta a pe com o taco (et_7b). */
const u8 seq7[4] = {ES_CLAW, ES_POUNCE, ES_RUN, ES_CLAW};
#define PLY 18                       /* altura do aviao cruzando */

void draw_croc(s16 sx, s16 sy, u16 flip)
{
    u16 i, j, attr;
    attr = 0x20 | (PAL_ET << 1) | (flip ? 0x40 : 0);
    for (j = 0; j < 2; j++) {
        for (i = 0; i < 4; i++) {
            spr(S_SHIP + (j << 2) + i, sx + ((flip ? 3 - i : i) << 5), sy + (j << 5), T_ET + (j << 6) + (i << 2), attr, 1);
        }
    }
}

void hide_croc(void)
{
    u16 i;
    for (i = 0; i < 8; i++) spr_hide(S_SHIP + i);
}

void boss7_update(void)
{
    s16 dx, cx, dcx, bx0, bx1, by0, by1;
    u16 dmg, fast, k, air;

    air = (s7_air);
    cx = et_x + (air ? 64 : 32);
    dcx = (px >> 4) + 16;
    dx = dcx - cx;
    fast = (et_bar == 1);
    pr_update();

    if (air) {
        switch (et_state) {
        case ES_FALL:                            /* chega voando da direita */
            et_t++;
            et_f = (et_t & 8) ? F_S7_W0 : F_S7_IDLE;
            et_face = 1;
            if (et_x > ARENA_X + 100) et_x--;
            et_y += 2;
            if (et_y >= PLY) {
                et_state = ES_WALK; et_t = 0;
                if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_SAHUR, 1); boss_bar = 1; draw_hud(); }
            }
            break;
        case ES_WALK:                            /* cruza no alto e solta bombas */
            et_t++;
            et_f = (et_t & 8) ? F_S7_W0 : F_S7_IDLE;
            et_y = PLY + bob[(et_t >> 2) & 7];
            et_x += et_face ? -2 : 2;
            if (et_x <= ARENA_X - 24) et_face = 0;
            if (et_x >= ARENA_X + 256 - 104) et_face = 1;
            if ((et_t % 36) == 18) {
                k = pr_on[0] ? 1 : 0;
                if (!pr_on[k]) pr_fire(k, et_x + 56, et_y + 44, et_face ? -1 : 1, 0, 2);
            }
            if (et_t > 170) { et_state = ES_RUN; et_t = 0; et_face = (dx < 0); }
            break;
        case ES_RUN:                             /* rasante: desce e cruza a arena na altura do Dante */
            et_t++;
            et_f = F_S7_ATK;
            if (et_y < 104) { et_y += 3; break; }
            et_x += et_face ? -5 : 5;
            if (et_x <= ARENA_X - 40 || et_x >= ARENA_X + 256 - 88) { et_state = ES_LAUGH; et_t = 0; et_face ^= 1; }
            break;
        case ES_LAUGH:                           /* voa baixo e devagar: hora de bater */
            et_t++;
            et_f = F_S7_W1;
            if (et_y > 84) et_y--;
            et_x += (et_t & 1) ? (et_face ? -1 : 1) : 0;
            if (et_x <= ARENA_X - 24) et_face = 0;
            if (et_x >= ARENA_X + 256 - 104) et_face = 1;
            if (et_t >= 90) { et_state = ES_HOP; et_t = 0; }
            break;
        case ES_HOP:                             /* sobe de volta */
            et_f = F_S7_IDLE;
            et_x += et_face ? -2 : 2;
            if (et_y > PLY) et_y -= 2; else { et_state = ES_WALK; et_t = 0; }
            break;
        case ES_RAGE:                            /* barra 1 acabou: o aviao cai e o Sahur sai a pe */
            et_t++;
            if (et_t < 50) {
                et_f = F_S7_DEAD;
                if (et_y < BLY) et_y += 2;
                if ((et_t & 7) == 0) { boom_at(et_x + 40 + (et_t & 16), et_y + 20); sfx(SFX_EXPLODE); }
                break;
            }
            hide_croc();
            boom_at(et_x + 48, BLY + 30);
            s_et = fin_on ? (u8 *)&et_7bp : (u8 *)&et_7b;
            s7_air = 0;
            etpal_src = fin_on ? (u8 *)&s7_pal_bp : (u8 *)&s7_pal_b;
            etpal_pend = 1;
            et_cur = 0xFFFF;
            et_x += 32;
            et_y = BLY;
            et_state = ES_LAUGH;
            et_t = 0;
            sfx(SFX_PODER);
            break;
        default:
            et_f = F_S7_DEAD;
            break;
        }
        if (et_x < ARENA_X - 40) et_x = ARENA_X - 40;
        if (et_x > ARENA_X + 256 - 88) et_x = ARENA_X + 256 - 88;
        bx0 = et_x + 22; bx1 = et_x + 106; by0 = et_y + 16; by1 = et_y + 54;
    } else {
        switch (et_state) {
        case ES_WALK:
            et_face = (dx < 0);
            et_t++;
            if (dx > 30 || dx < -30) { if (fast || (et_t & 1)) et_x += (dx > 0) ? 1 : -1; }
            et_f = ((et_t >> 3) & 1) ? F_S7_W0 : F_S7_W1;
            if (et_t > 34) { et_state = seq7[(((et_hp << 1) < boss_max) ? rnd() : et_seq) & 3]; et_seq++; et_t = 0; et_combo = 0; et_face = (dx < 0); }
            break;
        case ES_CLAW:                            /* tacada */
            et_t++;
            if (et_t < 12) { et_f = F_S7_IDLE; break; }
            et_f = F_S7_ATK;
            if (et_t < 22) et_x += et_face ? -3 : 3;
            if (et_t >= 34) { et_state = ES_LAUGH; et_t = 0; }
            break;
        case ES_POUNCE:                          /* pula com o taco e bate no chao (onda: pule!) */
            et_t++;
            if (et_t < 14) { et_f = F_S7_IDLE; break; }
            if (et_t == 14) {
                et_vy = -92; et_vx = dx / 22;
                if (et_vx > 3) et_vx = 3;
                if (et_vx < -3) et_vx = -3;
                et_y--;
                sfx(SFX_PULO);
            }
            et_f = F_S7_JUMP;
            et_vy += 5;
            et_y += (et_vy >> 4);
            et_x += et_vx;
            if (et_y >= BLY) {
                et_y = BLY; et_vy = 0;
                boom_at(et_x, BLY + 44);
                boom_at(et_x + 40, BLY + 44);
                sfx(SFX_EXPLODE);
                if (p_ground && p_inv == 0 && p_dash == 0 && dx < 90 && dx > -90) player_hurt(cx, 2);
                et_state = ES_LAUGH; et_t = 0;
            }
            break;
        case ES_RUN:                             /* corre com o taco ate a parede */
            et_t++;
            if (et_t < 16) { et_f = F_S7_X; break; }
            et_f = ((et_t >> 2) & 1) ? F_S7_W0 : F_S7_W1;
            et_x += et_face ? -5 : 5;
            if (et_x <= ARENA_X - 6 || et_x >= ARENA_X + 256 - 58) { boom_at(et_x + (et_face ? 0 : 40), BLY + 20); sfx(SFX_EXPLODE); et_state = ES_LAUGH; et_t = 0; }
            break;
        case ES_LAUGH:                           /* ri: hora de bater (logo depois da queda enche a barra 2) */
            et_t++;
            et_f = F_S7_IDLE;
            if ((et_t & 3) == 0 && et_hp < boss_max && et_bar == 1 && et_seq == 0) { et_hp++; draw_hud(); }
            if (et_t >= (fast ? 48 : 64)) { et_state = ES_WALK; et_t = 0; if (et_seq == 0) et_seq = 1; }
            break;
        case ES_HURT:
            et_t++;
            et_f = F_S7_HURT;
            if (et_t < 6) et_x += et_face ? 1 : -1;
            if (et_t == (k = (et_combo >= 4) ? 30 : 12)) { et_state = ES_WALK; et_t = 10; et_combo = 0; }
            break;
        default:
            et_f = F_S7_DEAD;
            break;
        }
        if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
        if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
        bx0 = et_x + 12; bx1 = et_x + 52; by0 = et_y + 8; by1 = et_y + 64;
    }

    if (phase != PH_BOSS) return;
    if (et_state == ES_DEAD) return;
    if (et_state == ES_RAGE) return;
    dmg = punch_hits(bx0, bx1, by0, by1);
    if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
    if (dmg) {
        hitstop = 3 + (dmg >> 1);
        if (et_hp <= dmg && et_bar == 2) {       /* derrubou o aviao */
            et_hp = 0;
            et_bar = 1;
            et_seq = 0;
            et_state = ES_RAGE;
            et_t = 0;
            pr_on[0] = 0; pr_on[1] = 0;
            say(SAY_RAGE7, 1);
            draw_hud();
        } else if (et_hp <= dmg) {
            et_hp = 0;
            draw_hud();
            et_state = ES_DEAD;
            sfx(SFX_EXPLODE);
            et_y = BLY;
            cut_t = 0;
            p_inv = 0;
            msg_t = MSG_OFF;
            phase = PH_WIN;
            timer = 0;
            award_st = 0;
            win_say = SAY_WIN7;   /* a fala vem depois de ele cair (PH_WIN) */
        } else {
            et_hp -= dmg;
            draw_hud();
            sfx(SFX_ACERTA);
            if (!air && et_state != ES_RUN && et_state != ES_POUNCE) {
                et_face = (dx < 0);
                et_state = ES_HURT;
                et_t = 0;
                et_combo++;
            }
        }
    } else if (p_inv == 0 && p_dash == 0 && et_state != ES_HURT && touches_dante(bx0 + 4, bx1 - 4, by0 + 4, by1)) {
        if (air || et_state != ES_LAUGH) player_hurt(cx, BOSS_DMG);
    }
}

/* ==================================================================== FASE */
/* areas: 1 Cidade | Escola: 2 rua, 3 patio, 4 corredor, 5 quadra (arena do 67) */
u16 door_here(void)
{
    s16 x;
    x = (px >> 4) + 16;
    if (cur_area == AREA_PRAIA) { if (x >= LOJA_X + 24) { if (x <= LOJA_X + 96) return 1; } }
    if (cur_area == AREA_SHOP) { if (x >= SDOOR_X + 20) { if (x <= SDOOR_X + 76) return 1; } }
    if (cur_area == AREA_PARK) { if (x >= TENDA_X + 22) { if (x <= TENDA_X + 70) return 1; } }
    if (cur_area == AREA_MINE) { if (x >= MINA_X + 28) { if (x <= MINA_X + 72) return 1; } }
    if (cur_area == AREA_BASE) { if (x >= NAOENTRE_X + 16) { if (x <= NAOENTRE_X + 72) return 1; } }
    return 0;
}

/* a area atual leva para outra (nao e a arena do chefe)? ifs separados por causa do compilador */
u16 area_has_next(void)
{
    if (cur_area >= 2 && cur_area < AREA_QUADRA) return 1;
    if (cur_area >= AREA_PRAIA && cur_area < AREA_PARENA) return 1;
    if (cur_area >= AREA_SHOP && cur_area < AREA_SARENA) return 1;
    if (cur_area >= AREA_PARK && cur_area < AREA_KARENA) return 1;
    if (cur_area >= AREA_MINE && cur_area < AREA_MARENA) return 1;
    if (cur_area >= AREA_SPACE && cur_area < AREA_EARENA) return 1;
    return 0;
}

/* a proxima area e a arena de um chefe ja vencido? (entao a fase acaba aqui) */
u16 boss_done_next(void)
{
    if (chr) return 0;                        /* pos-jogo com a mae ou o pai: os chefes voltam */
    if (cur_area == AREA_QUADRA - 1) return beaten & 1;
    if (cur_area == AREA_PARENA - 1) return beaten & 2;
    if (cur_area == AREA_SARENA - 1) return beaten & 0x10;
    if (cur_area == AREA_KARENA - 1) return beaten & 0x08;
    if (cur_area == AREA_MARENA - 1) return beaten & 0x20;
    if (cur_area == AREA_EARENA - 1) return beaten & 4;
    return 0;
}

/* ===== trilhas: uma por fase (res/*.it, music/tracks.py) e a do chefe. Trocar recarrega o modulo e os efeitos. */
u16 cur_mod;
extern u16 cfg_mus;

void music_play(u16 mod)
{
    u16 j;
    if (mod == cur_mod) return;
    cur_mod = mod;
    spcStop();
    spcLoad(mod);
    for (j = 0; j < 16; j++) spcLoadEffect(j);
    if (cfg_mus) spcPlay(0);
}

u16 stage_mod(void)
{
    if (fin_on) return MOD_MATRIX;             /* fase final: uma trilha so, sombria (troca so nos chefes) */
    if (cur_stage == 2) return MOD_ESCOLA;
    if (cur_stage == 3) return MOD_PRAIA;
    if (cur_stage == 4) return MOD_SHOPPING;
    if (cur_stage == 5) return MOD_PARQUE;
    if (cur_stage == 6) return MOD_MINECRAFT;
    if (cur_stage == 7) return MOD_ESPACO;
    return MOD_CIDADE;
}

u16 arena_area(u16 a)
{
    if (a == AREA_QUADRA) return 1;
    if (a == AREA_PARENA) return 1;
    if (a == AREA_SARENA) return 1;
    if (a == AREA_KARENA) return 1;
    if (a == AREA_MARENA) return 1;
    if (a == AREA_EARENA) return 1;
    if (a >= AREA_FSEQ) return 1;
    return 0;
}

/* depois do START ou de uma caixa de fala: recopia o quadro do chefe so se ele pode estar na tela.
   Sem chefe, a 2a tabela acabou de voltar inteira da ROM (s_obj2): recopiar o chefe ali apagava
   a aranha, o esqueleto e os ETs (o quadro do Skibidi / do Bombardiro e maior que o lugar dele). */
void et_inval(void)
{
    u16 on;
    on = 0;
    if (phase >= PH_BOSSIN) on = 1;
    if (arena_area(cur_area)) on = 1;
    if (kid_mode) on = 1;
    if (s_auto) on = 1;                   /* triciclo: o et_5t precisa voltar */
    if (intro_on) on = 1;                 /* abertura da fase 1: o ET esta na tela */
    et_half = 0;
    if (on) et_cur = 0xFFFF;
    else et_cur = et_want;
}

u16 is_loja(u16 a)
{
    if (a == AREA_LOJA) return 1;
    if (a == AREA_SLOJA) return 1;
    if (a == AREA_KLOJA) return 1;
    if (a == AREA_MLOJA) return 1;
    if (a == AREA_ELOJA) return 1;
    return 0;
}

void stage_select_data(u16 n)
{
    cur_area = n;
    win_say = 0;
    fin_on = (n >= AREA_FIN);
    b96 = 0;                                  /* o Virus nasce na mesma sala, depois do pai (fin_win) */
    if (n == AREA_FVAZ) { if (vir_cp) b96 = 1; }   /* ja venceu o pai: recomeca no Virus */
    dad_x = -200;
    if (b96) dad_x = ARENA_X + 40;            /* o pai caido continua no chao */
    if (fin_on) cur_stage = fin_stage[n - AREA_FIN];
    else cur_stage = (n >= AREA_SPACE) ? 7 : (n >= AREA_MINE) ? 6 : (n >= AREA_PARK) ? 5 : (n >= AREA_SHOP) ? 4 : (n >= AREA_PRAIA) ? 3 : (n >= 2) ? 2 : 1;
    s_auto = (n == AREA_TRIKE);
    s7_air = 0;
    s_one = IS_LOJA(n);                       /* sala de uma tela so */
    s_bgfix = s_one;                          /* fundo parado (interior) */
    if (n == AREA_QUADRA) s_bgfix = 1;
    if (n == AREA_SARENA) s_bgfix = 1;
    if (n == AREA_KARENA) s_bgfix = 1;
    if (n == AREA_MARENA) s_bgfix = 1;
    if (n == AREA_EARENA) s_bgfix = 1;
    if (n >= AREA_FSEQ) s_bgfix = 1;
    if (cur_stage == 2) {
        s_et = (u8 *)&et_2; s_obj2 = (u8 *)&obj2_2; s_objpal = (u8 *)&obj_pal_2;
        boss_max = HP_67;
    } else if (cur_stage == 3) {
        s_et = (u8 *)&et_3n; s_obj2 = (u8 *)&obj2_3; s_objpal = (u8 *)&obj_pal_3;
        boss_max = HP_BLUEY;
    } else if (cur_stage == 4) {
        s_et = (u8 *)&et_4; s_obj2 = (u8 *)&obj2_4; s_objpal = (u8 *)&obj_pal_4;
        boss_max = HP_SHIN;
    } else if (cur_stage == 5) {
        s_et = (u8 *)&et_5; s_obj2 = (u8 *)&obj2_5; s_objpal = (u8 *)&obj_pal_5;
        boss_max = HP_TREX;
    } else if (cur_stage == 6) {
        s_et = (u8 *)&et_6; s_obj2 = (u8 *)&obj2_6; s_objpal = (u8 *)&obj_pal_6;
        boss_max = HP_SKIBIDI;
    } else if (cur_stage == 7) {
        s_et = (u8 *)&et_7a; s_obj2 = (u8 *)&obj2_7; s_objpal = (u8 *)&obj_pal_7;
        s7_air = 1;                           /* (ponteiros de bancos diferentes podem ter o mesmo endereco baixo: usar a flag) */
        boss_max = HP_SAHUR;
    }
    if (fin_on) {                             /* fase final: chefes e inimigos possuidos */
        if (cur_stage == 2) { s_et = (u8 *)&et_2p; s_obj2 = (u8 *)&obj2_2p; s_objpal = (u8 *)&obj_pal_2p; }
        else if (cur_stage == 3) { s_et = (u8 *)&et_3p; s_obj2 = (u8 *)&obj2_3p; s_objpal = (u8 *)&obj_pal_3p; }
        else if (cur_stage == 4) { s_et = (u8 *)&et_4p; s_obj2 = (u8 *)&obj2_4p; s_objpal = (u8 *)&obj_pal_4p; }
        else if (cur_stage == 5) { s_et = (u8 *)&et_5p; s_obj2 = (u8 *)&obj2_5p; s_objpal = (u8 *)&obj_pal_5p; }
        else if (cur_stage == 6) { s_et = (u8 *)&et_6p; s_obj2 = (u8 *)&obj2_6p; s_objpal = (u8 *)&obj_pal_6p; }
        else if (cur_stage == 7) { s_et = (u8 *)&et_7ap; s_obj2 = (u8 *)&obj2_7p; s_objpal = (u8 *)&obj_pal_7p; }
        else if (b96) { s_et = (u8 *)&et_8xa; s_obj2 = (u8 *)&obj2_8; s_objpal = (u8 *)&obj_pal_8; boss_max = HP_VX; }
        else { s_et = (u8 *)&et_8v; s_obj2 = (u8 *)&obj2_8; s_objpal = (u8 *)&obj_pal_8; boss_max = HP_VP; }
    }
    switch (n) {
    case 2:
        s_bg1 = (u8 *)&bg1_2; s_bg2 = (u8 *)&bg2_2; s_lvl = (u8 *)&lvl_map_2; s_coll = (u8 *)&coll_2;
        s_sky = (u8 *)&sky_map_2; s_bgpal = (u8 *)&bg_pal_2; s_en = (u8 *)&enemies_2;
        s_szbg1 = SZ_BG1_2; s_szbg2 = SZ_BG2_2; s_bg2base = BG2_BASE_2;
        break;
    case 3:
        s_bg1 = (u8 *)&bg1_2b; s_bg2 = (u8 *)&bg2_2b; s_lvl = (u8 *)&lvl_map_2b; s_coll = (u8 *)&coll_2b;
        s_sky = (u8 *)&sky_map_2b; s_bgpal = (u8 *)&bg_pal_2b; s_en = (u8 *)&enemies_2b;
        s_szbg1 = SZ_BG1_2B; s_szbg2 = SZ_BG2_2B; s_bg2base = BG2_BASE_2B;
        break;
    case 4:
        s_bg1 = (u8 *)&bg1_2c; s_bg2 = (u8 *)&bg2_2c; s_lvl = (u8 *)&lvl_map_2c; s_coll = (u8 *)&coll_2c;
        s_sky = (u8 *)&sky_map_2c; s_bgpal = (u8 *)&bg_pal_2c; s_en = (u8 *)&enemies_2c;
        s_szbg1 = SZ_BG1_2C; s_szbg2 = SZ_BG2_2C; s_bg2base = BG2_BASE_2C;
        break;
    case 6:
        s_bg1 = (u8 *)&bg1_3; s_bg2 = (u8 *)&bg2_3; s_lvl = (u8 *)&lvl_map_3; s_coll = (u8 *)&coll_3;
        s_sky = (u8 *)&sky_map_3; s_bgpal = (u8 *)&bg_pal_3; s_en = (u8 *)&enemies_3;
        s_szbg1 = SZ_BG1_3; s_szbg2 = SZ_BG2_3; s_bg2base = BG2_BASE_3;
        break;
    case 7:
        s_bg1 = (u8 *)&bg1_3b; s_bg2 = (u8 *)&bg2_3b; s_lvl = (u8 *)&lvl_map_3b; s_coll = (u8 *)&coll_3b;
        s_sky = (u8 *)&sky_map_3b; s_bgpal = (u8 *)&bg_pal_3b; s_en = (u8 *)&enemies_3b;
        s_szbg1 = SZ_BG1_3B; s_szbg2 = SZ_BG2_3B; s_bg2base = BG2_BASE_3B;
        break;
    case 8:
        s_bg1 = (u8 *)&bg1_3q; s_bg2 = (u8 *)&bg2_3q; s_lvl = (u8 *)&lvl_map_3q; s_coll = (u8 *)&coll_3q;
        s_sky = (u8 *)&sky_map_3q; s_bgpal = (u8 *)&bg_pal_3q; s_en = (u8 *)&enemies_3q;
        s_szbg1 = SZ_BG1_3Q; s_szbg2 = SZ_BG2_3Q; s_bg2base = BG2_BASE_3Q;
        break;
    case 9:
        s_obj2 = (u8 *)&obj2_3l;                 /* loja: so o bau */
        s_bg1 = (u8 *)&bg1_3l; s_bg2 = (u8 *)&bg2_3l; s_lvl = (u8 *)&lvl_map_3l; s_coll = (u8 *)&coll_3l;
        s_sky = (u8 *)&sky_map_3l; s_bgpal = (u8 *)&bg_pal_3l; s_en = (u8 *)&enemies_3l;
        s_szbg1 = SZ_BG1_3L; s_szbg2 = SZ_BG2_3L; s_bg2base = BG2_BASE_3L;
        break;
    case 10:
        s_bg1 = (u8 *)&bg1_4; s_bg2 = (u8 *)&bg2_4; s_lvl = (u8 *)&lvl_map_4; s_coll = (u8 *)&coll_4;
        s_sky = (u8 *)&sky_map_4; s_bgpal = (u8 *)&bg_pal_4; s_en = (u8 *)&enemies_4;
        s_szbg1 = SZ_BG1_4; s_szbg2 = SZ_BG2_4; s_bg2base = BG2_BASE_4;
        break;
    case 11:
        s_bg1 = (u8 *)&bg1_4b; s_bg2 = (u8 *)&bg2_4b; s_lvl = (u8 *)&lvl_map_4b; s_coll = (u8 *)&coll_4b;
        s_sky = (u8 *)&sky_map_4b; s_bgpal = (u8 *)&bg_pal_4b; s_en = (u8 *)&enemies_4b;
        s_szbg1 = SZ_BG1_4B; s_szbg2 = SZ_BG2_4B; s_bg2base = BG2_BASE_4B;
        break;
    case 12:
        s_bg1 = (u8 *)&bg1_4q; s_bg2 = (u8 *)&bg2_4q; s_lvl = (u8 *)&lvl_map_4q; s_coll = (u8 *)&coll_4q;
        s_sky = (u8 *)&sky_map_4q; s_bgpal = (u8 *)&bg_pal_4q; s_en = (u8 *)&enemies_4q;
        s_szbg1 = SZ_BG1_4Q; s_szbg2 = SZ_BG2_4Q; s_bg2base = BG2_BASE_4Q;
        break;
    case 13:
        s_obj2 = (u8 *)&obj2_3l;                 /* deposito: so o bau */
        s_bg1 = (u8 *)&bg1_4l; s_bg2 = (u8 *)&bg2_4l; s_lvl = (u8 *)&lvl_map_4l; s_coll = (u8 *)&coll_4l;
        s_sky = (u8 *)&sky_map_4l; s_bgpal = (u8 *)&bg_pal_4l; s_en = (u8 *)&enemies_4l;
        s_szbg1 = SZ_BG1_4L; s_szbg2 = SZ_BG2_4L; s_bg2base = BG2_BASE_4L;
        break;
    case 14:
        s_bg1 = (u8 *)&bg1_5; s_bg2 = (u8 *)&bg2_5; s_lvl = (u8 *)&lvl_map_5; s_coll = (u8 *)&coll_5;
        s_sky = (u8 *)&sky_map_5; s_bgpal = (u8 *)&bg_pal_5; s_en = (u8 *)&enemies_5;
        s_szbg1 = SZ_BG1_5; s_szbg2 = SZ_BG2_5; s_bg2base = BG2_BASE_5;
        break;
    case 15:
        s_et = (u8 *)&et_5t; s_objpal = (u8 *)&obj_pal_5t;   /* triciclo no lugar do chefe */
        s_bg1 = (u8 *)&bg1_5b; s_bg2 = (u8 *)&bg2_5b; s_lvl = (u8 *)&lvl_map_5b; s_coll = (u8 *)&coll_5b;
        s_sky = (u8 *)&sky_map_5b; s_bgpal = (u8 *)&bg_pal_5b; s_en = (u8 *)&enemies_5b;
        s_szbg1 = SZ_BG1_5B; s_szbg2 = SZ_BG2_5B; s_bg2base = BG2_BASE_5B;
        break;
    case 16:
        s_bg1 = (u8 *)&bg1_5q; s_bg2 = (u8 *)&bg2_5q; s_lvl = (u8 *)&lvl_map_5q; s_coll = (u8 *)&coll_5q;
        s_sky = (u8 *)&sky_map_5q; s_bgpal = (u8 *)&bg_pal_5q; s_en = (u8 *)&enemies_5q;
        s_szbg1 = SZ_BG1_5Q; s_szbg2 = SZ_BG2_5Q; s_bg2base = BG2_BASE_5Q;
        break;
    case 17:
        s_obj2 = (u8 *)&obj2_3l;                 /* tenda: so o bau */
        s_bg1 = (u8 *)&bg1_5l; s_bg2 = (u8 *)&bg2_5l; s_lvl = (u8 *)&lvl_map_5l; s_coll = (u8 *)&coll_5l;
        s_sky = (u8 *)&sky_map_5l; s_bgpal = (u8 *)&bg_pal_5l; s_en = (u8 *)&enemies_5l;
        s_szbg1 = SZ_BG1_5L; s_szbg2 = SZ_BG2_5L; s_bg2base = BG2_BASE_5L;
        break;
    case 18:
        s_bg1 = (u8 *)&bg1_6; s_bg2 = (u8 *)&bg2_6; s_lvl = (u8 *)&lvl_map_6; s_coll = (u8 *)&coll_6;
        s_sky = (u8 *)&sky_map_6; s_bgpal = (u8 *)&bg_pal_6; s_en = (u8 *)&enemies_6;
        s_szbg1 = SZ_BG1_6; s_szbg2 = SZ_BG2_6; s_bg2base = BG2_BASE_6;
        break;
    case 19:
        s_obj2 = (u8 *)&obj2_6b; s_objpal = (u8 *)&obj_pal_6b;   /* caverna: aranha no lugar da bomba */
        s_bg1 = (u8 *)&bg1_6b; s_bg2 = (u8 *)&bg2_6b; s_lvl = (u8 *)&lvl_map_6b; s_coll = (u8 *)&coll_6b;
        s_sky = (u8 *)&sky_map_6b; s_bgpal = (u8 *)&bg_pal_6b; s_en = (u8 *)&enemies_6b;
        s_szbg1 = SZ_BG1_6B; s_szbg2 = SZ_BG2_6B; s_bg2base = BG2_BASE_6B;
        break;
    case 20:
        s_bg1 = (u8 *)&bg1_6q; s_bg2 = (u8 *)&bg2_6q; s_lvl = (u8 *)&lvl_map_6q; s_coll = (u8 *)&coll_6q;
        s_sky = (u8 *)&sky_map_6q; s_bgpal = (u8 *)&bg_pal_6q; s_en = (u8 *)&enemies_6q;
        s_szbg1 = SZ_BG1_6Q; s_szbg2 = SZ_BG2_6Q; s_bg2base = BG2_BASE_6Q;
        break;
    case 22:
        s_bg1 = (u8 *)&bg1_7; s_bg2 = (u8 *)&bg2_7; s_lvl = (u8 *)&lvl_map_7; s_coll = (u8 *)&coll_7;
        s_sky = (u8 *)&sky_map_7; s_bgpal = (u8 *)&bg_pal_7; s_en = (u8 *)&enemies_7;
        s_szbg1 = SZ_BG1_7; s_szbg2 = SZ_BG2_7; s_bg2base = BG2_BASE_7;
        break;
    case 23:
        s_bg1 = (u8 *)&bg1_7b; s_bg2 = (u8 *)&bg2_7b; s_lvl = (u8 *)&lvl_map_7b; s_coll = (u8 *)&coll_7b;
        s_sky = (u8 *)&sky_map_7b; s_bgpal = (u8 *)&bg_pal_7b; s_en = (u8 *)&enemies_7b;
        s_szbg1 = SZ_BG1_7B; s_szbg2 = SZ_BG2_7B; s_bg2base = BG2_BASE_7B;
        break;
    case 24:
        s_obj2 = (u8 *)&obj2_7q;                 /* arena: so o chefe e a bomba */
        s_bg1 = (u8 *)&bg1_7q; s_bg2 = (u8 *)&bg2_7q; s_lvl = (u8 *)&lvl_map_7q; s_coll = (u8 *)&coll_7q;
        s_sky = (u8 *)&sky_map_7q; s_bgpal = (u8 *)&bg_pal_7q; s_en = (u8 *)&enemies_7q;
        s_szbg1 = SZ_BG1_7Q; s_szbg2 = SZ_BG2_7Q; s_bg2base = BG2_BASE_7Q;
        break;
    case 25:
        s_obj2 = (u8 *)&obj2_7l;                 /* sala "NAO ENTRE": porta-retrato */
        s_bg1 = (u8 *)&bg1_7l; s_bg2 = (u8 *)&bg2_7l; s_lvl = (u8 *)&lvl_map_7l; s_coll = (u8 *)&coll_7l;
        s_sky = (u8 *)&sky_map_7l; s_bgpal = (u8 *)&bg_pal_7l; s_en = (u8 *)&enemies_7l;
        s_szbg1 = SZ_BG1_7L; s_szbg2 = SZ_BG2_7L; s_bg2base = BG2_BASE_7L;
        break;
    case 26:
        s_bg1 = (u8 *)&bg1_8a; s_bg2 = (u8 *)&bg2_8a; s_lvl = (u8 *)&lvl_map_8a; s_coll = (u8 *)&coll_8a;
        s_sky = (u8 *)&sky_map_8a; s_bgpal = (u8 *)&bg_pal_8a; s_en = (u8 *)&enemies_8a;
        s_szbg1 = SZ_BG1_8A; s_szbg2 = SZ_BG2_8A; s_bg2base = BG2_BASE_8A;
        break;
    case 27:
        s_bg1 = (u8 *)&bg1_8b; s_bg2 = (u8 *)&bg2_8b; s_lvl = (u8 *)&lvl_map_8b; s_coll = (u8 *)&coll_8b;
        s_sky = (u8 *)&sky_map_8b; s_bgpal = (u8 *)&bg_pal_8b; s_en = (u8 *)&enemies_8b;
        s_szbg1 = SZ_BG1_8B; s_szbg2 = SZ_BG2_8B; s_bg2base = BG2_BASE_8B;
        break;
    case 28:
        s_bg1 = (u8 *)&bg1_8c; s_bg2 = (u8 *)&bg2_8c; s_lvl = (u8 *)&lvl_map_8c; s_coll = (u8 *)&coll_8c;
        s_sky = (u8 *)&sky_map_8c; s_bgpal = (u8 *)&bg_pal_8c; s_en = (u8 *)&enemies_8c;
        s_szbg1 = SZ_BG1_8C; s_szbg2 = SZ_BG2_8C; s_bg2base = BG2_BASE_8C;
        break;
    case 29:
        s_bg1 = (u8 *)&bg1_8d; s_bg2 = (u8 *)&bg2_8d; s_lvl = (u8 *)&lvl_map_8d; s_coll = (u8 *)&coll_8d;
        s_sky = (u8 *)&sky_map_8d; s_bgpal = (u8 *)&bg_pal_8d; s_en = (u8 *)&enemies_8d;
        s_szbg1 = SZ_BG1_8D; s_szbg2 = SZ_BG2_8D; s_bg2base = BG2_BASE_8D;
        break;
    case 30:
        s_bg1 = (u8 *)&bg1_8e; s_bg2 = (u8 *)&bg2_8e; s_lvl = (u8 *)&lvl_map_8e; s_coll = (u8 *)&coll_8e;
        s_sky = (u8 *)&sky_map_8e; s_bgpal = (u8 *)&bg_pal_8e; s_en = (u8 *)&enemies_8e;
        s_szbg1 = SZ_BG1_8E; s_szbg2 = SZ_BG2_8E; s_bg2base = BG2_BASE_8E;
        break;
    case 31:
        s_bg1 = (u8 *)&bg1_8s; s_bg2 = (u8 *)&bg2_8s; s_lvl = (u8 *)&lvl_map_8s; s_coll = (u8 *)&coll_8s;
        s_sky = (u8 *)&sky_map_8s; s_bgpal = (u8 *)&bg_pal_8s; s_en = (u8 *)&enemies_8s;
        s_szbg1 = SZ_BG1_8S; s_szbg2 = SZ_BG2_8S; s_bg2base = BG2_BASE_8S;
        break;
    case 32:
        s_bg1 = (u8 *)&bg1_8v; s_bg2 = (u8 *)&bg2_8v; s_lvl = (u8 *)&lvl_map_8v; s_coll = (u8 *)&coll_8v;
        s_sky = (u8 *)&sky_map_8v; s_bgpal = (u8 *)&bg_pal_8v; s_en = (u8 *)&enemies_8v;
        s_szbg1 = SZ_BG1_8V; s_szbg2 = SZ_BG2_8V; s_bg2base = BG2_BASE_8V;
        break;
    case 21:
        s_obj2 = (u8 *)&obj2_3l;                 /* mina: so o bau */
        s_bg1 = (u8 *)&bg1_6l; s_bg2 = (u8 *)&bg2_6l; s_lvl = (u8 *)&lvl_map_6l; s_coll = (u8 *)&coll_6l;
        s_sky = (u8 *)&sky_map_6l; s_bgpal = (u8 *)&bg_pal_6l; s_en = (u8 *)&enemies_6l;
        s_szbg1 = SZ_BG1_6L; s_szbg2 = SZ_BG2_6L; s_bg2base = BG2_BASE_6L;
        break;
    case 5:
        s_bg1 = (u8 *)&bg1_2q; s_bg2 = (u8 *)&bg2_2q; s_lvl = (u8 *)&lvl_map_2q; s_coll = (u8 *)&coll_2q;
        s_sky = (u8 *)&sky_map_2q; s_bgpal = (u8 *)&bg_pal_2q; s_en = (u8 *)&enemies_2q;
        s_szbg1 = SZ_BG1_2Q; s_szbg2 = SZ_BG2_2Q; s_bg2base = BG2_BASE_2Q;
        break;
    default:
        s_bg1 = (u8 *)&bg1; s_bg2 = (u8 *)&bg2; s_lvl = (u8 *)&lvl_map; s_coll = (u8 *)&coll;
        s_sky = (u8 *)&sky_map; s_bgpal = (u8 *)&bg_pal; s_en = (u8 *)&enemies;
        s_et = (u8 *)&et; s_obj2 = (u8 *)&obj2; s_objpal = (u8 *)&obj_pal;
        s_szbg1 = SZ_BG1; s_szbg2 = SZ_BG2; s_bg2base = BG2_BASE;
        boss_max = ET_HP;
        break;
    }
}

/* vida extra (1-up) com o rosto de quem esta jogando */
void face_fix(void)
{
    u8 *f;
    if (!chr) return;
    f = (chr == 1) ? (u8 *)&mae_face : (u8 *)&pai_face;
    dmaCopyVram(f, VR_OBJ + (T_CUP << 4), 64);
    dmaCopyVram(f + 64, VR_OBJ + ((T_CUP + 16) << 4), 64);
}

void stage_init(void)
{
    u16 c, r, ko;
    u8 *p;

    music_play((arena_area(cur_area) || checkpoint == 2) ? MOD_CHEFE : stage_mod());   /* tela apagada: hora de trocar a trilha */

    ko = area_keep ? outfit : sel_outfit;  /* passou de area: continua com a mesma roupa, vida e poder; senao, a escolhida no menu */
    if (dead_ko) { ko = dead_ko - 1; dead_ko = 0; }   /* morreu: volta com a roupa que estava vestida (07 4.2) */
    if (!area_keep && cur_stage < 2) ko = 0;
    if (!(outfit_unlocked & (1 << ko))) ko = 0;
    if (area_keep) pow_o[outfit] = p_pow;
    setScreenOff();
    vbl_on = 0;
    sprites_clear();
    dmaCopyVram(&obj, VR_OBJ, SZ_OBJ);
    fx_reset();                               /* (13) efeitos novos */
    bk_st = 0; bk_t = 0; bk_tk = 0;           /* bloco rachado inteiro de novo (e o milk shake dentro) */
    if (cur_stage <= 6) {                     /* letra escondida desta fase */
        dmaCopyVram((u8 *)&letters_gfx + (cur_stage - 1) * 128, VR_OBJ + (T_LTR << 4), 64);
        dmaCopyVram((u8 *)&letters_gfx + (cur_stage - 1) * 128 + 64, VR_OBJ + ((T_LTR + 16) << 4), 64);
    }
    face_fix();
    dmaCopyVram((u8 *)&ch_hammer, VR_OBJ + (T_HAM << 4), 64);          /* marreta do Chapolin (16x16) */
    dmaCopyVram((u8 *)&ch_hammer + 64, VR_OBJ + ((T_HAM + 16) << 4), 64);
    dmaCopyVram(s_obj2, VR_OBJ2, SZ_OBJ2);
    dmaCopyVram(&hud, VR_HUD, SZ_HUD);
    dmaCopyVram(s_bg1, VR_BG1DAT, s_szbg1);
    dmaCopyVram(s_bg2, VR_BG2DAT, s_szbg2);
    dmaCopyVram(s_sky, VR_BG2MAP, SZ_SKY_MAP);
    vram_fill(VR_HUDMAP, 0, 1024);
    vram_fill(VR_BG1MAP, 0, 2048);
    dmaCopyCGram(s_bgpal, 0, SZ_BG_PAL);
    dmaCopyCGram(s_objpal, 128, SZ_OBJ_PAL);
    aura_ld = 0xFFFF; aura_want = 0xFFFF; aura_pend = 0; aura_vis = 0;   /* a paleta 4 voltou a da fase: a aura reenvia a dela */
    oamInitGfxAttr(VR_OBJ, OBJ_SIZE16_L32);
    bgSetGfxPtr(0, VR_BG1);
    bgSetMapPtr(0, VR_BG1MAP, SC_64x32);
    bgSetGfxPtr(1, VR_BG2);
    bgSetMapPtr(1, VR_BG2MAP, SC_32x32);
    bgSetGfxPtr(2, VR_HUD);
    bgSetMapPtr(2, VR_HUDMAP, SC_32x32);
    setMode(BG_MODE1, BG3_MODE1_PRIORITY_HIGH);
    /* transparencia: sprites das paletas 4-7 viram meia mistura com o cenario (tela de baixo) */
    REG_TS = 0x03;
    REG_CGWSEL = 0x02;
    REG_CGADSUB = 0x50;
    bgSetScroll(0, 0, SCROLL_Y);
    bgSetScroll(1, 0, SCROLL_Y);
    bgSetScroll(2, 0, SCROLL_Y);

    for (c = 0; c < 35; c++) {
        dmaCopyVramCol(s_lvl + c * 56, col_addr(c), 56);
    }
    p = (u8 *)&dante;
    for (r = 0; r < 6; r++) {
        dmaCopyVram(p, VR_OBJ + (r << 8), 192);
        p += 192;
    }
    p = s_et;
    for (r = 0; r < 6; r++) {
        dmaCopyVram(p, VR_OBJ2 + (r << 8), 256);
        p += 256;
    }
    et_cur = 0; et_want = 0;
    dante_cur = F_IDLE0;
    dante_want = F_IDLE0;
    dante_src = (u8 *)&dante; dante_xsrc = (u8 *)&dante_x;
    p_mode = M_NORMAL; p_charge = 0; p_lvl = 0; p_dance_t = 0; p_aura_f = 0;
    aura_ok = aura_unlocked;   /* farmar aura: so depois do Six Seven (a cena da fase 1 forca a pose sozinha) */
    p_combo = 0; p_combo_t = 0; p_fin = 0; p_thr = 0; throw_n = 0;
    dash_ok = airdash_unlocked;   /* dash (chao, ar e toque duplo): so depois da Bluey Exe */
    big_ok = big_unlocked;   /* soco grande: so depois de vencer o 67 */
    pj_v = 0; pj_t = 0;
    if (!area_keep) { p_pow = POW_MAX; pow_o[0] = POW_MAX; pow_o[1] = POW_MAX; pow_o[2] = POW_MAX; pow_o[3] = POW_MAX; pow_o[4] = POW_MAX; pow_o[5] = POW_MAX; }
    pow_t = 0;
    bg2_x = 0;

    px = START_X << 4;
    py = (GROUND_Y - FEET) << 4;
    vx = 0; vy = 0; knock = 0;
    p_face = 0; p_ground = 1; p_coyote = 0; p_jbuf = 0; p_atk = 0; p_inv = 0; p_hurt = 0; p_run = 0;
    p_dash = 0; p_dashcd = 0; p_airdash = 1; ghost_t = 0; p_res = 0; p_pnd = 0; ssj_t = 0;
    if (!area_keep) p_hp = p_max;
    boss_bar = 0;
    items_clear();
    phase = PH_START;
    intro_on = 0; ufo_lamen = 1; intro_f = 0; kid_st = 0; mom_on = 0; mom_st = 0; mom_cur = 0xFF; sh_spr = S_SHIP;
    if (sh_on) { sh_on = 0; sh_f = 0xFF; }
    timer = 0; msg_t = 0; paused = 0; hitstop = 0; frame = 0;
    for (c = 0; c < 8; c++) { hist_x[c] = START_X; hist_y[c] = GROUND_Y - FEET; }
    hist_i = 0;
    ufo_x = START_X + 40; ufo_y = 40; ufo_v = 0;
    et_bar = 2; et_iv = 0; et_seq = 0; pr_on[0] = 0; pr_on[1] = 0;
    if (cur_stage == 8 && !b96) et_bar = 1;              /* o pai possuido: uma barra so */
    tn_hits = 0; et_hc = 0; et_spc = 0;
    et_state = ES_CARRY; et_hp = boss_max; et_combo = 0; et_x = 0; et_y = -64; et_vy = 0; et_vx = 0; et_t = 0;
    et_face = 1; et_acts = 0; et_f = F_ET_IDLE; ray_v = 0; boom_t = 0; cut_t = 0;
    pl_x = -200; pl_y = -100; fist_x = -100; fist_y = 0;
    vz_on = 0; vz_step = 0; vz_x = -200; vz_y = 0; vz_vy = 0;
    vz_want = 0; vz_cur = 0; vz_pal_pending = 0; vz_half = 0;
    totem_pend = (checkpoint != 0); if (cur_stage >= 3) totem_pend = 0;   /* o totem so existe nas fases 1-2 (nas outras o lugar dele e do inimigo grande, do tentaculo e do chinelo) */
    dlg_pend = 0; dlg_arrow = 0; ship_pend = 0; beam_on = 0; cs_walk = 0;
    ship_x = ARENA_X + 64; ship_y = -80;
    REG_BG34NBA = 0x02;
    beam_set(0);
    hide_ship();
    enemies_init();
    cam_x = 0;
    cam_col = 0;
    col_pending = 0;
    if (checkpoint || spawn_x) {          /* recomeca no checkpoint (meio da fase / porta do chefe) ou na porta da loja */
        if (spawn_x) { r = spawn_x; cam_x = (s_one || r > CAM_MAX + 128) ? CAM_MAX : ((r > 128) ? r - 128 : 0); }
        else if (checkpoint == 2) { r = ARENA_X + 112; cam_x = CAM_MAX; }
        else { r = CP_MID_X; cam_x = CP_MID_X - 100; }
        cam_col = cam_x >> 3;
        bg2_x = s_bgfix ? 0 : ((cam_x * 9) >> 7);
        for (c = cam_col - 1; c < cam_col + 34 && c < LEVEL_COLS; c++) {
            dmaCopyVramCol(s_lvl + c * 56, col_addr(c & 63), 56);
        }
        bgSetScroll(0, cam_x, SCROLL_Y);
        bgSetScroll(1, bg2_x, SCROLL_Y);
        px = r << 4;
        for (c = 0; c < 8; c++) hist_x[c] = r;
        for (c = 0; c < N_ENEMIES; c++) {
            if (checkpoint == 2 || e_x[c] < (s16)r + 40) e_state[c] = E_DEAD;
        }
        if (spawn_x) {
            px = (r - 16) << 4;
            for (c = 0; c < 8; c++) hist_x[c] = r - 16;
            spawn_x = 0;
        }
        phase = PH_PLAY;
        ufo_y = -64;
        msg_t = MSG_OFF;
        msg_hide();
    } else if (cur_stage >= 2) {
        phase = PH_PLAY;                      /* Escola e Praia: sem disco voador na abertura */
        ufo_y = -80;
        msg_t = MSG_OFF;
        msg_hide();                           /* limpa a linha do aviso (a RAM nao comeca zerada) */
    } else if (!intro_seen && !checkpoint && !spawn_x) {
        intro_on = 1;                         /* abertura: o Dante comendo na frente de casa */
        intro_seen = 1;
        in_st = 0; in_t = 0;
        intro_f = F_SIT0;
        px = INTRO_X << 4;
        ufo_x = INTRO_X + 110; ufo_y = -64;
        ufo_lamen = 0;
        pot_x = -100; pot_y = 0; pot_vy = 0;
        msg_t = MSG_OFF;
        msg_hide();
    }                                         /* (recomecar a fase 1 por morte ou CONTINUAR nao repete o grito da abertura) */
    if (cur_stage >= 2) ufo_y = -80;
    chest_st = (abil & (1 << (cur_stage - 2))) ? 2 : 0;   /* bau ja aberto continua aberto */
    if (cur_stage == 7) chest_st = 0;         /* Espaco: porta-retrato (sempre da para olhar de novo) */
    etpal_pend = 0; et_half = 0;
    if (b96) { etpal_src = (u8 *)&vx_pal_a; etpal_pend = 1; }   /* checkpoint do Virus: paleta dele */
    if (in_room) { in_room = 0; bgSetEnable(1); s_coll = (u8 *)&coll_2; }
    chest_t = 0; holo_pend = 0;
    fb_reset();
    hammer_reset();
    if (s_auto) { trike_reset(); say_req = SAY_TRIKE + 1; }
    if (cur_area == AREA_FIN && !fin_hi && !chr) { fin_hi = 1; say_req = SAY_FIN1 + 1; say_rn = 2; }   /* (15) 1a chegada na matrix */
    pt_st = 0; rk_on = 0; pt_spawn = 60;
    spr_hide(S_PT); spr_hide(S_PT + 1); spr_hide(S_PT + 2);
    award_st = 0; award_pend = 0; spr_hide(S_AWARD);
    for (r = 0; r < NB; r++) { ball_st[r] = 0; cat_st[r] = 0; }
    throw_n = 0;
    outfit = 0; tf_t = 0; pal_pend = 0; icon_pend = 0; fx_pend = 0; cat3_pend = 0; objr_pend = 0;
    if (ko) apply_outfit(ko);
    else if (chr) apply_outfit(0);         /* a mae / o pai */
    if (kid_mode) {                        /* depois dos creditos e da cozinha: o pai chega onde o Sahur caiu */
        phase = PH_WIN;
        award_st = 2; award_t = 339; timer = 200;
        s_et = (u8 *)&et_7b; s7_air = 0;
        etpal_src = (u8 *)&s7_pal_b; etpal_pend = 1;
        et_state = ES_DEAD; et_t = 200; et_f = F_S7_DEAD; et_cur = 0xFFFF; et_face = 1;
        et_x = ARENA_X + 150; et_y = GROUND_Y - 64;
        px = (ARENA_X - 100) << 4;
        msg_hide(); msg_t = MSG_OFF;
    }
    area_keep = 0;
    draw_hud();
    player_draw();
    draw_ufo();
    lag_frame_counter = 0;
    vbl_on = 1;
    setFadeEffect(FADE_IN);
}

void enemies_hide(void)
{
    u16 i;
    for (i = 0; i < MAX_VIS; i++) spr_hide(S_ENEMY + i);
    for (i = 0; i < 8; i++) spr_hide(S_LEG + i);
}

/* Dante caido/derrubado: fisica simples sem controle */
void dante_fall(void)
{
    px += vx;
    vy += GRAV;
    py += vy;
    if (py >= ((GROUND_Y - FEET) << 4)) { py = (GROUND_Y - FEET) << 4; vy = 0; vx = 0; }
    if (px < ((ARENA_X + 4) << 4)) px = (ARENA_X + 4) << 4;
}

/* ===================================================== MENU DO START (dentro da fase)
   troca de roupa e, em fase ja vencida, volta ao mapa. Fonte 2bpp no lugar dos tiles do aviso. */

u16 stage_bit(void)
{
    if (cur_stage == 2) return 1;
    if (cur_stage == 3) return 2;
    if (cur_stage == 4) return 0x10;
    if (cur_stage == 5) return 0x08;
    if (cur_stage == 6) return 0x20;
    if (cur_stage == 7) return 4;
    return 0;
}

u16 pause_ok(void)
{
    if (s_auto) return 0;
    if (in_room) return 0;
    if (tf_t) return 0;
    if (phase == PH_PLAY) return 1;
    if (phase == PH_BOSS) return 1;
    return 0;
}

u16 menu_run(u16 ingame);
void stage_video(void);

/* START dentro da fase: abre o menu do oDantz por cima da fase congelada (menu_run).
   Devolve 1 = voltar ao mapa. Escolher roupa = transformacao ao voltar para a fase. */
u16 stage_menu(void)
{
    u16 r;
    sfx(SFX_BIPE);
    msg_hide();
    r = menu_run(1);
    if (r == 1) return 1;
    stage_video();
    if (r >= 2) {
        r -= 2;
        if (r != outfit && tf_t == 0 && !chr) {   /* roupa escolhida: transforma (como no L/R) */
            tf_t = 1;
            tf_to = r;
            dpal_src = (u8 *)&tf_pal;
            pal_pend |= 1;
            p_charge = 0;
            sfx(SFX_PODER);
        }
    }
    return 0;
}

/* abertura da fase 1: o Dante come sentado no degrau de casa; o disco chega, o ET pula, da uma porrada,
   pega o pote e foge correndo; o Dante levanta tonto e o jogo comeca. START pula. */

void intro_end(void)
{
    intro_on = 0;
    intro_f = 0;
    phase = PH_PLAY;
    ufo_y = -64;
    ufo_lamen = 1;
    spr_hide(S_LAMEN);
    hide_et();
    p_face = 0;
    py = (GROUND_Y - FEET) << 4;
    vy = 0; vx = 0; p_ground = 1; p_hurt = 0; knock = 0;
    say_req = SAY_SHOUT + 1;
}

void intro_update(void)
{
    s16 dx;
    in_t++;
    if (padn & KEY_START) { intro_end(); return; }
    switch (in_st) {
    case 0:                                        /* comendo */
        intro_f = ((in_t >> 3) & 1) ? F_SIT1 : F_SIT0;
        if (in_t >= 60) { in_st = 1; in_t = 0; }
        break;
    case 1:                                        /* o disco desce; o Dante olha */
        if (ufo_y < 28) ufo_y += 2;
        else ufo_y = 28 + bob[(frame >> 2) & 7];
        intro_f = (in_t < 12) ? (((in_t >> 3) & 1) ? F_SIT1 : F_SIT0) : F_SITUP;
        if (in_t >= 50) {
            in_st = 2; in_t = 0;
            et_x = ufo_x; et_y = ufo_y + 8; et_vy = -4; et_face = 1; et_f = F_ET_JUMP;
            intro_f = F_SITFEAR;
            sfx(SFX_PULO);
        }
        break;
    case 2:                                        /* o ET pula do disco e cai na frente do Dante */
        ufo_y = 28 + bob[(frame >> 2) & 7];
        et_y += et_vy;
        if (et_vy < 8) et_vy++;
        if (et_x > INTRO_X + 30) et_x -= 3;
        if (et_y >= GROUND_Y - 48) {
            et_y = GROUND_Y - 48;
            et_f = F_ET_LAND;
            sfx(SFX_SOCO);
            in_st = 3; in_t = 0;
        }
        break;
    case 3:                                        /* agachado, corre ate o Dante... e a porrada */
        if (in_t < 8) break;
        if (et_x > INTRO_X + 30) { et_x -= 3; et_f = ((in_t >> 2) & 1) ? F_ET_W0 : F_ET_W1; break; }
        if (in_st == 3) {
            et_f = F_ET_PUNCH;
            sfx(SFX_ACERTA);
            boom_at(INTRO_X + 22, GROUND_Y - 34);
            intro_f = F_KNOCK;
            pot_x = INTRO_X + 22; pot_y = GROUND_Y - 36; pot_vy = -5;
            vy = -40;
            in_st = 4; in_t = 0;
        }
        break;
    case 4:                                        /* o Dante voa para tras; o pote cai no chao */
        if (in_t < 14) px -= 2 << 4;
        py += vy; vy += 6;
        if (py >= (GROUND_Y - FEET) << 4) { py = (GROUND_Y - FEET) << 4; vy = 0; intro_f = F_KO; }
        if (in_t == 12) et_f = F_ET_IDLE;
        if (in_t >= 30) { in_st = 5; in_t = 0; }
        break;
    case 5:                                        /* o ET vai ate o pote */
        dx = pot_x - 8;
        if (et_x > dx) { et_x -= 2; et_f = ((in_t >> 2) & 1) ? F_ET_W0 : F_ET_W1; }
        else { et_f = F_ET_GRAB; in_st = 6; in_t = 0; }
        break;
    case 6:                                        /* pega o pote */
        if (in_t == 10) { pot_x = -100; sfx(SFX_ITEM); }
        if (in_t >= 18) { in_st = 7; in_t = 0; et_face = 0; intro_f = F_DIZZY; }   /* o grito vem depois, quando o Dante levanta (intro_end) */
        break;
    case 7:                                        /* foge correndo com o pote em cima da cabeca; o disco vai junto */
        et_f = ((in_t >> 2) & 1) ? F_ET_RUN1 : F_ET_RUN0;
        et_x += 3;
        ufo_x += 3;
        if (ufo_y > -60) ufo_y--;
        if (et_x - cam_x > 270) { hide_et(); in_st = 8; in_t = 0; }
        break;
    default:                                       /* o Dante levanta */
        intro_f = (in_t < 30) ? F_DIZZY : F_IDLE0;
        if (in_t >= 40) intro_end();
        return;
    }
    /* desenha o ET e o pote */
    if (in_st >= 2 && in_st <= 7) {
        et_want = et_f;
        draw_et(et_x - cam_x, et_y, et_face);
    }
    if (in_st == 7) spr(S_LAMEN, et_x - cam_x + 24, et_y - 8, T_LAMEN, 0x20 | (PAL_FOOD << 1), 0);
    else if (pot_x > -50) {
        if (pot_y < GROUND_Y - 16) { pot_y += pot_vy; pot_vy++; }
        if (pot_y > GROUND_Y - 16) pot_y = GROUND_Y - 16;
        spr(S_LAMEN, pot_x - cam_x, pot_y, T_LAMEN, 0x20 | (PAL_FOOD << 1), 0);
    } else spr_hide(S_LAMEN);
}

/* sombra: quadro f (0 poca, 1 subindo, 2-3 flutuando, 4 bote, 5 explodindo, 6 sumindo) no lugar dos socos de energia */
void sombra_show(u16 f)
{
    if (!sh_on) { sh_on = 1; pal_pend |= 8; }
    if (f != sh_f) { sh_f = f; fx_src = (u8 *)&sombra_fx + (f << 11); fx_pend = 1; }
}

void sombra_draw(void)
{
    s16 sx;
    u16 a;
    sx = sh_x - cam_x;
    if (!sh_on || sx < -64 || sx > 256) { spr_hide(sh_spr); spr_hide(sh_spr + 1); spr_hide(sh_spr + 2); spr_hide(sh_spr + 3); return; }
    a = 0x30 | (1 << 1);
    spr(sh_spr, sx, sh_y, 6, a, 1);
    spr(sh_spr + 1, sx + 32, sh_y, 10, a, 1);
    spr(sh_spr + 2, sx, sh_y + 32, 6 + 64, a, 1);
    spr(sh_spr + 3, sx + 32, sh_y + 32, 10 + 64, a, 1);
}

void sombra_off(void)
{
    sh_on = 0;
    sh_f = 0xFF;
    apply_outfit(outfit);                      /* devolve os socos de energia da roupa */
    spr_hide(sh_spr); spr_hide(sh_spr + 1); spr_hide(sh_spr + 2); spr_hide(sh_spr + 3);
}

/* Espaco, depois do macarrao: o pai chega, ve o Sahur caido e a sombra o leva. Devolve 1 no fim. */
u16 kidnap_update(void)
{
    s16 tx;
    kid_t++;
    p_mode = M_NORMAL; vx = 0; p_face = 0;
    switch (kid_st) {
    case 1:                                    /* o pai entra andando pela esquerda */
        vz_on = 1; vz_x = cam_x - 64; vz_y = GROUND_Y - 64; vz_want = F_VZ_KW0; vz_pal_pending = 1;
        msg_hide();
        kid_st = 2; kid_t = 0;
        break;
    case 2:
        vz_want = ((kid_t >> 3) & 1) ? F_VZ_KW1 : F_VZ_KW0;
        vz_x += 2;
        tx = et_x - 70;                        /* para do lado do Sahur caido */
        if (vz_x >= tx) { kid_st = 3; kid_t = 0; vz_want = F_VZ_KSUR; say(SAY_KID2, 1); }
        break;
    case 3:                                    /* olha o Sahur caido; a sombra sobe do corpo dele */
        if (kid_t == 30) { sh_x = et_x; sh_y = GROUND_Y - 64; sombra_show(0); sfx(SFX_RAIO); }
        if (kid_t == 55) sombra_show(1);
        if (kid_t == 80) { sombra_show(2); vz_want = F_VZ_KSCARE; say(SAY_KID3, 1); }
        if (kid_t > 80) sombra_show(((kid_t >> 4) & 1) ? 3 : 2);
        if (kid_t == 130) { kid_st = 4; kid_t = 0; sombra_show(4); sfx(SFX_DANO); }
        break;
    case 4:                                    /* o bote */
        tx = vz_x + 8;
        if (sh_x > tx) sh_x -= 5;
        else if (sh_x < tx) sh_x += 5;
        if (sh_x >= tx - 5 && sh_x <= tx + 5) { kid_st = 5; kid_t = 0; vz_want = F_VZ_KGRAB; sombra_show(5); sfx(SFX_EXPLODE); msg_hide(); }
        break;
    case 5:                                    /* agarrado */
        if (kid_t == 20) { vz_want = F_VZ_KWRAP; sombra_show(2); }
        if (kid_t == 50) { vz_want = F_VZ_KPULL; msg_hide(); }
        if (kid_t < 70) *(vuint8 *)0x2100 = (kid_t & 4) ? 0x0F : 0x06;   /* a tela pisca enquanto ele e atacado */
        else *(vuint8 *)0x2100 = 0x0F;
        if (kid_t > 50) { vz_x += 3; sh_x += 3; vz_y -= 1; sh_y -= 1; }
        if (kid_t >= 130) { vz_on = 0; sombra_off(); kid_st = 6; kid_t = 0; break; }
        if (kid_t == 110) { sombra_show(6); sfx(SFX_RAIO); }
        if (kid_t > 70 && (kid_t & 2)) { vz_on = 0; spr_hide(S_SHIP); spr_hide(S_SHIP + 1); spr_hide(S_SHIP + 2); spr_hide(S_SHIP + 3); return 0; }
        vz_on = 1;
        break;
    default:
        if (kid_t > 60) { msg_hide(); return 1; }
        break;
    }
    draw_valtz();
    sombra_draw();
    return 0;
}

/* =================================================== FASE FINAL (matrix): oValtz possuido, o Virus e a mae */
const u8 seqvp[4] = {ES_RUN, ES_SHOOT, ES_POUNCE, ES_CLAW};
const u8 seqvx[4] = {ES_RUN, ES_SHOOT, ES_CLAW, ES_SHOOT};

void item_put(s16 x, u16 kind)
{
    u16 k;
    for (k = 0; k < N_ITEMS; k++) {
        if (it_t[k] == 0) {
            it_x[k] = x; it_y[k] = GROUND_Y - 80; it_vy[k] = -40; it_t[k] = 600; it_k[k] = kind;
            return;
        }
    }
}

void fx64_draw(u16 n, s16 sx, s16 sy, u16 pal, u16 flip)
{
    u16 a;
    if (sx < -64 || sx > 256) { spr_hide(n); spr_hide(n + 1); spr_hide(n + 2); spr_hide(n + 3); return; }
    a = 0x30 | (pal << 1) | (flip ? 0x40 : 0);
    spr(n, flip ? sx + 32 : sx, sy, 6, a, 1);
    spr(n + 1, flip ? sx : sx + 32, sy, 10, a, 1);
    spr(n + 2, flip ? sx + 32 : sx, sy + 32, 6 + 64, a, 1);
    spr(n + 3, flip ? sx : sx + 32, sy + 32, 10 + 64, a, 1);
}

/* o pai caido no chao (64x32, paleta 1) enquanto o Virus luta */
#define S_DAD 114
void dad_draw(void)
{
    s16 sx;
    sx = dad_x - cam_x;
    if (dad_x < 0 || sx < -64 || sx > 256) { spr_hide(S_DAD); spr_hide(S_DAD + 1); return; }
    spr(S_DAD, sx, GROUND_Y - 32, T8_DAD, 0x20 | (1 << 1), 1);
    spr(S_DAD + 1, sx + 32, GROUND_Y - 32, T8_DAD + 4, 0x20 | (1 << 1), 1);
}

void mom_show(u16 f)
{
    if (!mom_on) { mom_on = 1; pal_pend |= 16; }
    if (f != mom_cur) { mom_cur = f; fx_src = (u8 *)&mae_fx + (f << 11); fx_pend = 1; }
}

/* dano no chefe da fase final; devolve 1 se acertou */
u16 fin_hit(s16 bx0, s16 bx1, s16 by0, s16 by1, s16 dx)
{
    u16 dmg;
    dmg = punch_hits(bx0, bx1, by0, by1);
    if (et_spc) dmg = 0;   /* ataque especial: invulneravel */
        dmg = boss_take(dmg);   /* protecao curta (8 quadros, combo encadeia), faisca, '!' e tink (13) */
    if (!dmg) return 0;
    hitstop = 3 + (dmg >> 1);
    if (b96 && et_bar == 1 && et_hp <= dmg) {          /* o golpe final e da mae */
        et_hp = 1;
        draw_hud();
        pr_on[0] = 0; pr_on[1] = 0;                     /* some com os blocos que ainda caem */
        et_state = ES_DANCE;                            /* (o Virus ri e joga o Dante longe) */
        et_t = 0;
        sfx(SFX_RAIO);
        phase = PH_WIN;
        timer = 0;
        p_inv = 0;
        vx = (dx < 0) ? 40 : -40;                       /* o Dante voa para longe dele */
        vy = -60;
        knock = 0;
        p_hurt = 1;                                     /* (15) "Nao consigo..." so depois de a vida encher (fin_win) */
        return 1;
    }
    if (et_hp <= dmg && et_bar == 2) {                  /* acabou a primeira barra */
        et_hp = 0;
        et_bar = 1;
        et_state = ES_RAGE;
        et_t = 0;
        msg_t = 0;
        draw_hud();
        return 1;
    }
    if (et_hp <= dmg) {
        et_hp = 0;
        draw_hud();
        et_state = ES_DEAD;
        et_t = 0;
        sfx(SFX_EXPLODE);
        et_y = BLY;
        p_inv = 0;
        msg_t = MSG_OFF;
        phase = PH_WIN;
        timer = 0;
        award_st = 0;
        msg_hide();
        return 1;
    }
    et_hp -= dmg;
    draw_hud();
    sfx(SFX_ACERTA);
    if (cur_stage == 8 && !b96) tn_hits++;
    if (et_state != ES_RUN) {
        et_face = (dx < 0);
        et_state = ES_HURT;
        et_t = 0;
        et_combo++;
    }
    return 1;
}


/* ---- tentaculos da sombra (luta do pai possuido) */
u16 rnd(void)
{
    rng = rng * 25173 + 13849 + frame;
    return rng >> 4;
}

void tent_hide(void)
{
    u16 i;
    for (i = 0; i < 8; i++) spr_hide(S_SHIP + i);
}

/* len = quanto do tentaculo aparece (0..128) */
void tent_draw(u16 k, s16 len)
{
    s16 sx, y, i, n;
    u16 a;
    sx = tn_x[k] - cam_x;
    a = 0x20 | (1 << 1);
    for (i = 0; i < 4; i++) spr_hide(S_SHIP + k * 4 + i);
    if (len <= 0 || sx < -32 || sx > 256) return;
    n = 0;
    if (tn_top) {                                  /* desce do teto: ponta embaixo (espelhado) */
        y = len - 32;
        spr(S_SHIP + k * 4, sx, y, T8_TIP, a | 0x80, 1);
        for (i = 1; i < 4; i++) {
            y -= 32;
            if (y <= -32) break;
            spr(S_SHIP + k * 4 + i, sx, y, (i == 1) ? T8_BODY : T8_BASE, a | 0x80, 1);
        }
    } else {                                       /* sobe do chao: so os pedacos que ja sairam da terra */
        y = GROUND_Y - len;
        for (i = 0; i < 4; i++) {
            if (y + 32 <= GROUND_Y + 6) spr(S_SHIP + k * 4 + i, sx, y, (i == 0) ? T8_TIP : (i == 1) ? T8_BODY : T8_BASE, a, 1);
            y += 32;
        }
    }
}

u16 tent_len(u16 t)
{
    if (t < 30) return (t & 4) ? 0 : 10;          /* aviso: a pontinha aparece piscando */
    if (t < 42) return 10 + (t - 30) * 10;
    if (t < 62) return 128;
    if (t < 74) return 128 - (t - 62) * 10;
    return 0;
}

void tent_start(void)
{
    s16 d, lo, hi;
    tn_top = rnd() & 1;
    d = (px >> 4) + 16 - 16;
    lo = ARENA_X + 4; hi = ARENA_X + 220;
    if (d < lo) d = lo;
    if (d > hi) d = hi;
    tn_x[0] = d;
    d = 64 + (rnd() & 31);
    if (rnd() & 1) d = -d;
    if (tn_x[0] + d < lo || tn_x[0] + d > hi) d = -d;
    tn_x[1] = tn_x[0] + d;
    sfx(SFX_RAIO);
}

/* devolve 1 enquanto ataca; 0 quando acabou */
u16 tent_update(void)
{
    u16 t, k, len;
    s16 y0, y1, dcx;
    t = (et_t - 1) % 85;                           /* et_t comeca em 1 */
    if (t == 0) tent_start();
    len = tent_len(t);
    tent_draw(0, len);
    tent_draw(1, len);
    if (t == 31) sfx(SFX_EXPLODE);
    if (len > 40 && p_inv == 0 && p_dash == 0) {
        for (k = 0; k < 2; k++) {
            if (tn_top) { y0 = 0; y1 = len; }
            else { y0 = GROUND_Y - len; y1 = GROUND_Y; }
            if (touches_dante(tn_x[k] + 7, tn_x[k] + 25, y0, y1)) { player_hurt(tn_x[k] + 16, BOSS_DMG); break; }
        }
    }
    if (et_t >= 170) { tent_hide(); return 0; }
    return 1;
}

void boss8_update(void)
{
    s16 dx, cx, dcx, bx0, bx1, by0;
    u16 fast, k, danger;

    cx = et_x + 32;
    dcx = (px >> 4) + 16;
    dx = dcx - cx;
    fast = b96 ? (et_bar == 1) : (et_hp * 2 < boss_max);   /* o pai (uma barra) fica mais rapido na metade */
    danger = 0;

    switch (et_state) {
    case ES_TENT:
        et_t++;
        et_f = F_VP_IDLE;
        if (!tent_update()) {                            /* duas vezes e volta (do lado contrario do Dante) */
            et_x = (dx > 0) ? ARENA_X + 10 : ARENA_X + 180;
            et_y = BLY;
            boom_at(et_x + 16, et_y + 20);
            sfx(SFX_PODER);
            et_state = ES_LAUGH; et_t = 0;
        }
        break;
    case ES_FALL:
        if (b96) {                                       /* a sombra sai do pai caido e vira o Virus */
            et_t++;
            et_y = BLY;
            et_x = ARENA_X + 150;
            if (et_t == 1) { hide_sk(); sh_spr = S_SHIP; sh_x = dad_x; sh_y = GROUND_Y - 64; sombra_show(0); sfx(SFX_RAIO); }
            if (et_t == 30) sombra_show(1);
            if (et_t == 60) sombra_show(2);
            if (et_t > 60 && et_t < 130) { sombra_show(((et_t >> 4) & 1) ? 3 : 2); if (sh_x < ARENA_X + 140) sh_x += 2; if (sh_y > GROUND_Y - 100) sh_y--; }
            if (et_t == 130) { sombra_show(5); sfx(SFX_EXPLODE); boom_at(sh_x + 16, sh_y + 16); }
            if (et_t == 150) { sombra_off(); et_f = F_VX_SUMMON; boom_at(et_x, BLY + 20); boom_at(et_x + 32, BLY); sfx(SFX_PODER); }
            if (et_t < 150) { et_f = F_VX_IDLE; hide_sk(); spr_hide(S_RAY); return; }
            if (et_t >= 180) {
                et_state = ES_LAUGH; et_t = 0;
                if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_VX1, 1); boss_bar = 1; draw_hud(); }
            }
            break;
        }
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        et_f = F_VP_JUMP;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0; et_vx = 0;
            boom_at(et_x + 16, BLY + 40);
            et_state = ES_LAUGH;
            et_t = 0;
            if (phase == PH_BOSSIN) { phase = PH_BOSS; say(SAY_VP1, 1); boss_bar = 1; draw_hud(); }
        }
        break;
    case ES_WALK:
        et_face = (dx < 0);
        et_t++;
        if (dx > 34 || dx < -34) et_x += (dx > 0) ? 1 : -1;
        if (b96) et_f = F_VX_IDLE;
        else et_f = ((et_t >> 3) & 1) ? F_VP_IDLE : F_VP_TALK;
        if (et_t > (fast ? 24 : 40)) {
            et_state = b96 ? seqvx[(((et_hp << 1) < boss_max) ? rnd() : et_seq) & 3] : seqvp[(((et_hp << 1) < boss_max) ? rnd() : et_seq) & 3];
            et_seq++;
            et_t = 0;
            et_combo = 0;
            et_face = (dx < 0);
        }
        break;
    case ES_RUN:                                         /* pai: corrida de ombro / Virus: voa de um lado ao outro */
        et_t++;
        if (et_t < 18) { et_f = b96 ? F_VX_IDLE : F_VP_CROUCH; break; }
        et_f = b96 ? F_VX_FLY : F_VP_RUN;
        et_x += et_face ? (fast ? -7 : -6) : (fast ? 7 : 6);
        if (b96 && et_y > BLY - 26) et_y -= 2;
        danger = 1;
        if ((et_t & 7) == 0 && !b96) boom_at(et_x + (et_face ? 48 : 0), BLY + 44);
        if (et_x <= ARENA_X - 6 || et_x >= ARENA_X + 256 - 58) {
            if (fast && et_combo < 1) { et_combo++; et_face ^= 1; et_t = 14; }
            else { et_state = ES_LAUGH; et_t = 0; et_combo = 0; }
        }
        break;
    case ES_SHOOT:                                       /* pai: carrega e solta o punho verde / Virus: chuva de blocos */
        et_t++;
        if (b96) {
            et_f = F_VX_SUMMON;
            if (et_t == 20 || et_t == 50 || (fast && et_t == 80)) {
                k = pr_on[0] ? 1 : 0;
                if (!pr_on[k]) { pr_fire(k, dcx - 8, -16, 0, 0, 4); sfx(SFX_RAIO); }
            }
            if (et_t >= (fast ? 110 : 90)) { et_state = ES_LAUGH; et_t = 0; }
            break;
        }
        et_face = (dx < 0);
        if (et_t < 30) { et_f = F_VP_CHARGE; if (et_t == 2) sfx(SFX_PODER); break; }
        et_f = F_VP_BLAST;
        if (et_t == 30 || (fast && et_t == 50)) {
            k = pr_on[0] ? 1 : 0;
            if (!pr_on[k]) { pr_fire(k, et_face ? et_x - 16 : et_x + 48, et_y + 20, et_face ? -5 : 5, 0, 3); sfx(SFX_SOCO); }
        }
        if (et_t >= (fast ? 70 : 56)) { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_POUNCE:                                      /* pulo com o punho em cima do Dante */
        et_t++;
        et_f = F_VP_JUMP;
        if (et_t < 12) { et_f = F_VP_CROUCH; break; }
        if (et_t == 12) {
            et_vy = fast ? -100 : -90;
            et_vx = dx / 20;
            if (et_vx > 4) et_vx = 4;
            if (et_vx < -4) et_vx = -4;
            et_y--;
            sfx(SFX_PULO);
        }
        et_vy += 5;
        et_y += (et_vy >> 4);
        et_x += et_vx;
        danger = 1;
        if (et_y >= BLY) {
            et_y = BLY; et_vy = 0;
            boom_at(et_x + 16, BLY + 40);
            sfx(SFX_EXPLODE);
            et_state = ES_LAUGH; et_t = 0;
        }
        break;
    case ES_CLAW:                                        /* pai: soco no chao (onda dos dois lados) / Virus: bote com os tentaculos */
        et_t++;
        if (b96) {
            if (et_t < 16) { et_f = F_VX_IDLE; et_face = (dx < 0); break; }
            et_f = F_VX_LUNGE;
            if (et_t < 40) { et_x += et_face ? -4 : 4; danger = 2; }
            if (et_t >= 56) { et_state = ES_LAUGH; et_t = 0; }
            break;
        }
        et_f = F_VP_CROUCH;
        if (et_t == 20) {
            sfx(SFX_EXPLODE);
            boom_at(et_x - 24, BLY + 40); boom_at(et_x + 56, BLY + 40);
            if (p_ground && p_inv == 0 && p_dash == 0 && dx > -90 && dx < 90) player_hurt(cx, BOSS_DMG);
        }
        if (et_t >= 44) { et_state = ES_LAUGH; et_t = 0; }
        break;
    case ES_LAUGH:                                       /* hora de bater */
        et_t++;
        et_face = (dx < 0);
        if (b96) et_f = F_VX_IDLE;
        else et_f = (et_t & 16) ? F_VP_THUMB : F_VP_TALK;
        if (et_t >= (fast ? 50 : 70)) { et_state = ES_WALK; et_t = 0; }
        break;
    case ES_RAGE:                                        /* acabou a barra: o Virus fica vermelho e solta vida e energia */
        et_t++;
        et_f = b96 ? F_VX_HURT : F_VP_CHARGE;
        if (b96 && et_t == 40) { s_et = (u8 *)&et_8xb; et_cur = 0xFFFF; etpal_src = (u8 *)&vx_pal_b; etpal_pend = 1; sfx(SFX_PODER); boom_at(et_x, BLY); }
        if (et_t == 50) { item_put(et_x - 30, IT_SHAKE); item_put(et_x + 60, IT_GUAR); }
        if ((et_t & 3) == 0 && et_hp < boss_max) { et_hp++; draw_hud(); }
        if (et_t >= 100) { et_state = ES_WALK; et_t = 0; et_seq = 0; }
        break;
    case ES_HURT:
        et_t++;
        et_f = b96 ? F_VX_HURT : F_VP_HURT;
        if (et_t < 8) et_x += et_face ? 2 : -2;
        if (et_t == ((et_combo >= 4) ? 30 : 12)) { et_state = ES_WALK; et_t = 10; et_combo = 0; }
        break;
    case ES_DANCE:                                       /* Virus na cena da mae: a vida enche de novo, ele ri */
        et_t++;
        et_f = (et_t < 30) ? F_VX_LUNGE : F_VX_SUMMON;
        if ((et_t & 1) == 0 && et_hp < boss_max) { et_hp += 2; if (et_hp > boss_max) et_hp = boss_max; draw_hud(); if ((et_t & 7) == 0) sfx(SFX_PODER); }
        break;
    default:
        et_f = b96 ? F_VX_DEAD : F_VP_DEAD;
        break;
    }
    if (et_x < ARENA_X - 8) et_x = ARENA_X - 8;
    if (et_x > ARENA_X + 256 - 56) et_x = ARENA_X + 256 - 56;
    if (et_state != ES_FALL && et_state != ES_POUNCE && et_state != ES_RUN && et_y < BLY) {
        et_vy += 5;
        et_y += (et_vy >> 4);
        if (et_y > BLY) { et_y = BLY; et_vy = 0; }
    }
    if (b96 && (et_state == ES_WALK || et_state == ES_LAUGH)) et_y = BLY - 4 + bob[(frame >> 3) & 7];
    pr_update();

    if (phase == PH_BOSS && et_state != ES_DEAD && et_state != ES_RAGE && et_state != ES_FALL && et_state != ES_TENT) {   /* (13: tambem no 'machucado') */
        if (b96) { bx0 = et_x + 12; bx1 = et_x + 52; by0 = et_y - 20; }
        else { bx0 = et_x + 16; bx1 = et_x + 48; by0 = et_y + 8; }
        if (!fin_hit(bx0, bx1, by0, et_y + 64, dx)) {
            if (p_inv == 0 && p_dash == 0 && danger && touches_dante(bx0 + 2, bx1 - 2, by0 + 6, et_y + 64)) player_hurt(cx, BOSS_DMG);
            else if (p_inv == 0 && p_dash == 0 && danger == 2 && touches_dante(et_face ? et_x - 36 : et_x + 40, et_face ? et_x + 24 : et_x + 100, et_y + 8, et_y + 60)) player_hurt(cx, BOSS_DMG);
            else if (p_inv == 0 && p_dash == 0 && et_state == ES_WALK && touches_dante(bx0 + 6, bx1 - 6, by0 + 12, et_y + 64)) player_hurt(cx, 2);
        }
    }
}


/* depois de 3 golpes seguidos o chefe solta o ataque especial dele e fica invulneravel ate acabar
   (assim nao da para prender o chefe na parede e bater ate o fim) */
void boss_special_check(void)
{
    s16 dx;
    if (et_spc && et_state != et_spc) et_spc = 0;
    if (et_hc < 3) return;
    if (phase != PH_BOSS) return;
    if (et_state == ES_HURT) { if (et_t < 8) return; }       /* logo depois do 3o golpe (sem esperar ele andar) */
    else if (et_state != ES_WALK) { if (et_state != ES_LAUGH) return; }
    if (et_y < BLY - 8) { if (cur_stage != 7) return; }       /* no ar (pulo): espera cair */
    dx = (px >> 4) + 16 - (et_x + 32);
    et_hc = 0;
    et_t = 0;
    et_combo = 0;
    et_face = (dx < 0);
    if (cur_stage == 1) { et_state = ES_HOP; et_vy = -96; et_vx = (dx > 0) ? 4 : -4; }    /* ET: pula por cima do Dante */
    else if (cur_stage == 2) et_state = ES_DRIB;                                          /* 67: corre quicando a bola */
    else if (cur_stage == 3) et_state = (et_bar == 1) ? ES_DIG : ES_POUNCE;               /* Bluey: cava / bote */
    else if (cur_stage == 4) et_state = ES_POUNCE;                                        /* Shin: bola giratoria */
    else if (cur_stage == 5) et_state = ES_RUN;                                           /* T-Rex: investida */
    else if (cur_stage == 6) et_state = ES_DIG;                                           /* Skibidi: tampa e escorrega */
    else if (cur_stage == 7) et_state = s7_air ? ES_RUN : ES_POUNCE;                      /* Sahur: rasante / pulo com onda */
    else if (b96) et_state = ES_RUN;                                                      /* Virus: voa de um lado ao outro */
    else {                                                                                /* pai: tentaculos ou corrida */
        tn_alt ^= 1;
        if (tn_alt) { et_state = ES_TENT; boom_at(et_x + 16, et_y + 20); }
        else et_state = ES_RUN;
    }
    et_spc = et_state;
    sfx(SFX_PODER);
}

/* (15) a sombra entrou no pai: a luta com ele comeca ali mesmo. Apaga so o fundo (paletas 4-7 do BG),
   troca a sala do sequestro pela vazia (cadeira sem o pai) e acende de novo, sem fade da tela inteira */
u16 swp_pal[64];
void swp_dim(u16 k)
{
    u16 i, c, r, g, b;
    for (i = 0; i < 64; i++) {
        c = ((u16 *)s_bgpal)[64 + i];
        r = ((c & 31) * k) >> 3;
        g = (((c >> 5) & 31) * k) >> 3;
        b = (((c >> 10) & 31) * k) >> 3;
        swp_pal[i] = r | (g << 5) | (b << 10);
    }
    WaitForVBlank();
    dmaCopyCGram((u8 *)swp_pal, 64, 128);
    spcProcess();
    WaitForVBlank();
    spcProcess();
}

void fin_room_swap(void)
{
    u16 k, o, n;
    vbl_on = 0;
    for (k = 8; k > 0; k--) swp_dim(k - 1);
    hide_et(); hide_croc(); hide_sk();
    stage_select_data(AREA_FVAZ);
    for (o = 0; o < s_szbg2; o += 2048) {
        n = s_szbg2 - o; if (n > 2048) n = 2048;
        WaitForVBlank();
        dmaCopyVram(s_bg2 + o, VR_BG2DAT + (o >> 1), n);
        spcProcess();
    }
    WaitForVBlank();
    dmaCopyVram(s_sky, VR_BG2MAP, SZ_SKY_MAP);
    for (o = 0; o < SZ_OBJ2; o += 2048) {
        WaitForVBlank();
        dmaCopyVram(s_obj2 + o, VR_OBJ2 + (o >> 1), 2048);
        spcProcess();
    }
    WaitForVBlank();
    dmaCopyCGram(s_objpal, 128, SZ_OBJ_PAL);
    aura_ld = 0xFFFF; aura_want = 0xFFFF;
    for (k = 1; k <= 8; k++) swp_dim(k);
    checkpoint = 2;                                      /* morrer aqui recomeca na sala vazia */
    et_bar = 1; et_iv = 0; et_seq = 0; pr_on[0] = 0; pr_on[1] = 0;
    tn_hits = 0; et_hc = 0; et_spc = 0; et_combo = 0; et_acts = 0; boom_t = 0;
    et_hp = boss_max; et_face = 1; et_t = 0;
    et_x = ARENA_X + 96; et_y = BLY - 24; et_vy = -48; et_vx = 0;   /* o pai pula da cadeira */
    et_state = ES_FALL;
    sh_spr = S_SHIP;
    et_cur = 0xFFFF; et_half = 0;
    boss_bar = 0;
    phase = PH_BOSSIN;
    timer = 0;
    vbl_on = 1;
    draw_hud();
}

/* venceu um chefe da fase final: a sombra sai dele (2 = proxima area, 0 = fim com a mae) */
u16 fin_win(void)
{
    s16 tx;
    timer++;
    if (b96) {                                           /* a mae chega e da a chinelada */
        if (timer == 56) say(SAY_VX3, 1);               /* (15) a vida do Virus ja encheu */
        if (timer == 80) { mom_x = cam_x - 64; mom_show(F_MAE_RUN0); say(SAY_MAE1, 1); }
        if (timer > 80 && mom_st == 0) {
            mom_x += 4;
            mom_show(((timer >> 3) & 1) ? F_MAE_RUN1 : F_MAE_RUN0);
            if (mom_x >= cam_x + 24 || mom_x >= et_x - 80) { mom_st = 1; mom_f = 0; mom_show(F_MAE_THROW); slip_x = mom_x + 40; sfx(SFX_PODER); }
        }
        if (mom_st == 1) {                               /* o chinelo de energia voa ate o Virus */
            mom_f++;
            slip_x += 7;
            spr(S_SLIP, slip_x - cam_x, GROUND_Y - 52, T8_SLIP, 0x30 | (PAL_ENERGY << 1), 1);
            if (slip_x >= et_x + 8) {
                spr_hide(S_SLIP);
                mom_st = 2; mom_f = 0;
                et_state = ES_DEAD; et_t = 0;
                hitstop = 10;
                sfx(SFX_EXPLODE);
                boom_at(et_x, et_y); boom_at(et_x + 32, et_y + 30);
                say(SAY_MAE2, 1);
                et_hp = 0; draw_hud();
            }
        }
        if (mom_st == 2) {
            mom_f++;
            if (mom_f == 20) mom_show(F_MAE_STAND);
            if ((mom_f & 7) == 0 && mom_f < 80) { boom_at(et_x + (mom_f & 24), et_y + 10 + (mom_f & 16)); sfx(SFX_EXPLODE); }
            if (mom_f > 80 && (mom_f & 2)) { hide_sk(); et_state = ES_CARRY; }
            if (mom_f == 140) { hide_sk(); et_state = ES_CARRY; say(SAY_MAE3, 1); }
            if (mom_f == 300) { fin_end = 1; return 1; }
        }
        if (mom_on) fx64_draw(S_MOM, mom_x - cam_x, GROUND_Y - 64, 1, 0);
        return 0;
    }
    if (cur_stage == 8 && timer == 30) {     /* o pai caiu: a sombra sai dele ali mesmo e vira o Virus */
        dad_x = et_x;
        hide_et();
        b96 = 1;
        vir_cp = 1;                                      /* morrer daqui em diante recomeca no Virus */
        s_et = (u8 *)&et_8xa; et_cur = 0xFFFF; et_half = 0;
        etpal_src = (u8 *)&vx_pal_a; etpal_pend = 1;
        boss_max = HP_VX; et_hp = HP_VX; et_bar = 2; et_iv = 0; boss_bar = 0; draw_hud();
        et_x = ARENA_X + 150; et_y = BLY; et_vy = 0; et_vx = 0;
        et_state = ES_FALL; et_t = 0;
        say(SAY_VP2, 1);
        phase = PH_BOSSIN;
        return 0;
    }
    if (timer == 40) {
        sh_spr = (cur_stage == 6) ? S_VALTZ : S_SHIP;
        sh_x = et_x + ((cur_stage == 6) ? 16 : 0); sh_y = GROUND_Y - 64;
        sombra_show(0); sfx(SFX_RAIO);
    }
    if (timer == 60) sombra_show(1);
    if (timer == 85) {                        /* a fala so no 1o chefe possuido (e a do pai); nos outros so a sombra sai */
        sombra_show(2);
        if (cur_stage == 8) say(SAY_VP2, 1);
    }
    if (timer > 85 && timer < 150) {
        sombra_show(((timer >> 4) & 1) ? 3 : 2);
        if (sh_y > GROUND_Y - 110) sh_y--;
    }
    if (timer == 150) { sombra_show(4); sfx(SFX_DANO); }
    if (timer > 150 && timer < 210) {
        if (cur_stage == 7) {                            /* pula no pai amarrado na cadeira (no fundo) */
            tx = ARENA_X + 96;
            if (sh_x < tx) sh_x += 3; else if (sh_x > tx) sh_x -= 3;
            if (sh_y < GROUND_Y - 96) sh_y++;
        } else { sh_x += 4; sh_y -= 2; }
    }
    if (timer == 210) {
        sombra_show(5); sfx(SFX_EXPLODE);
        if (cur_stage == 7) say(SAY_SOMB2, 1);
    }
    if (timer == 240) sombra_show(6);
    if (timer == 270) sombra_off();
    if (timer == 276 && cur_area == AREA_FIN && !chr) say(SAY_SOMB1, 2);   /* (15) so depois de a sombra sair e fugir */
    if (timer == 280 && cur_stage == 7) { fin_room_swap(); return 0; }   /* (15) o pai possuido luta ali mesmo */
    if (timer > 280) {                        /* o oDantz sai correndo pela direita */
        pad = KEY_RIGHT; padn = 0;
        if ((px >> 4) + 32 >= LEVEL_PX - 12 || timer > 700) return 2;
    }
    return 0;
}

u16 stage_run(void)
{
    s16 tx, ty;

    stage_init();
    while (1) {
        WaitForVBlank();
        spcProcess();
        pad = remap(padsCurrent(0));
        padn = remap(padsDown(0));

        if (pause_ok() && (padn & KEY_START)) {
            if (stage_menu()) {                /* voltar ao mapa (fase ja vencida) */
                setFadeEffect(FADE_OUT);
                checkpoint = 0;
                stage_done = 1;
                return 0;
            }
            continue;
        }
        if (hitstop) { hitstop--; continue; }
        frame++;

        if (say_req && vbl_on) { tx = say_req - 1; say_req = 0; ty = say_rn; say_rn = 0; if (!ty) ty = 1; say(tx, ty); }   /* fala pedida antes da tela acender */
        switch (phase) {
        case PH_START:                         /* o disco voador foge com o macarrao */
            if (intro_on) { intro_update(); break; }
            timer++;
            if (timer < 30) {
                ufo_y = 40 + bob[(frame >> 2) & 7];
            } else {
                ufo_v += 5;
                ufo_x += (ufo_v >> 4);
                if (ufo_y > 20) ufo_y--;
                if (ufo_x - cam_x > 300) {
                    phase = PH_PLAY;
                    ufo_y = -64;
                    msg_hide(); msg_t = MSG_OFF;   /* sem tutorial */
                }
            }
            break;
        case PH_PLAY:
            if (msg_t != MSG_OFF) {
                msg_t++;
                if (msg_t == 300) { msg_hide(); msg_t = MSG_OFF; }
            }
            if (checkpoint == 0 && cur_stage < 3 && (px >> 4) >= CP_MID_X) {
                checkpoint = 1;                   /* a bandeira sobe: sem aviso escrito */
                boom_at(CP_MID_X, GROUND_Y - 52);
                totem_pend = 1;
                sfx(SFX_CHECK);
            }
            if (door_here() && (padn & KEY_UP) && p_ground && !tf_t) {   /* porta da loja de pranchas / Black Friday */
                msg_hide();
                setFadeEffect(FADE_OUT);
                return 3;
            }
            if (s_auto && auto_x >= CAM_MAX) {         /* fim da trilha: arena do T-Rex */
                msg_hide();
                setFadeEffect(FADE_OUT);
                if (boss_done_next()) { checkpoint = 0; stage_done = 1; return 0; }
                return 2;
            }
            if (IS_LOJA(cur_area)) {                   /* sala secreta: sai pela porta da esquerda */
                tx = 0;
                if ((padn & KEY_UP) && p_ground && chest_st != 1 && (px >> 4) + 16 < ARENA_X + 70) tx = 1;
                if ((pad & KEY_LEFT) && chest_st != 1 && (px >> 4) <= ARENA_X - 2) tx = 1;          /* sai pelas laterais */
                if ((pad & KEY_RIGHT) && chest_st != 1 && (px >> 4) + 32 >= LEVEL_PX - 6) tx = 1;
                if (tx) {
                    msg_hide();
                    setFadeEffect(FADE_OUT);
                    return 4;
                }
            } else if (area_has_next()) {
                if ((px >> 4) >= LEVEL_PX - 52) {      /* fim da area leva para a proxima */
                    msg_hide();
                    setFadeEffect(FADE_OUT);
                    if (boss_done_next()) {            /* chefe ja vencido: sai da fase */
                        checkpoint = 0;
                        stage_done = 1;
                        return 0;
                    }
                    return 2;
                }
            } else if ((px >> 4) >= ARENA_X + 110) {
                checkpoint = 2;
                items_clear();
                music_play(MOD_CHEFE);
                phase = PH_BOSSIN;
                et_cur = 0xFFFF; et_half = 0;      /* o chefe entra: quadro dele inteiro de novo */
                timer = 0;
                ufo_x = ARENA_X + 290;
                ufo_y = 20;
                enemies_hide();
                msg_hide();
                msg_t = MSG_OFF;
            }
            break;
        case PH_BOSSIN:                        /* disco chega e larga o ET */
            if (cur_stage >= 2) {              /* o 67 / o Bluey pula para dentro da arena */
                if (chest_st == 1) { chest_st = 2; msg_hide(); }
                if (et_state == ES_CARRY) {
                    et_x = ARENA_X + 180; et_y = (cur_stage >= 3) ? -70 : -50; et_vy = 0; et_vx = -1;
                    et_state = ES_FALL;
                    et_cur = 0xFFFF;
                }
                ufo_y = -80;
                break;
            }
            if (ufo_x > ARENA_X + 150) {
                ufo_x -= 2;
            } else if (et_state == ES_CARRY) {
                et_x = ufo_x;
                et_y = ufo_y + 8;
                et_vy = 0;
                et_vx = 0;
                et_state = ES_FALL;
            }
            ufo_y = 20 + bob[(frame >> 3) & 7];
            break;
        case PH_BOSS:
            if (msg_t != MSG_OFF) {
                msg_t++;
                if (msg_t == 120) { msg_hide(); msg_t = MSG_OFF; }
            }
            if (cur_stage == 1) ufo_y = 20 + bob[(frame >> 3) & 7];
            break;
        case PH_WIN:                           /* fase 2: o 67 sentou; cai o premio (a roupa nova) */
            if (fin_on) {                      /* fase final: a sombra sai do chefe e segue para a proxima sala */
                tx = fin_win();
                if (tx) {
                    msg_hide();
                    setFadeEffect(FADE_OUT);
                    if (fin_end) { checkpoint = 0; stage_done = 1; return 0; }
                    return 2;
                }
                break;
            }
            timer++;
            if (timer < 44 && (timer & 7) == 1 && win_say) {   /* o chefe cai: explosoes em cima dele antes da fala */
                boom_at(et_x + 4 + ((timer >> 3) & 1) * 28, et_y + 8 + ((timer >> 4) & 1) * 16);
                sfx(SFX_EXPLODE);
            }
            if (timer == 48 && win_say) { say(win_say, 1); win_say = 0; }
            if (timer == 60) {
                award_st = 1;
                award_x = ARENA_X + 112;
                award_y = -32;
                award_vy = 0;
                if (cur_stage == 7) { award_src = (u8 *)&award_lamen; award_pal = (u8 *)&obj_pal + 96; }   /* o macarrao! */
                else if (cur_stage == 6) { award_src = (u8 *)&ch_icon; award_pal = (u8 *)&ch_pal; }
                else if (cur_stage == 5) { award_src = (u8 *)&db_icon; award_pal = (u8 *)&db_pal; }
                else if (cur_stage == 4) { award_src = (u8 *)&mm_icon; award_pal = (u8 *)&mm_pal; }
                else if (cur_stage == 3) { award_src = (u8 *)&pi_icon; award_pal = (u8 *)&pi_pal; }
                else { award_src = (u8 *)&tr_icon; award_pal = (u8 *)&tr_pal; }
                award_pend = 1;
                sfx(SFX_CHECK);
            }
            if (award_st == 1) {               /* cai e quica */
                award_vy += 3;
                award_y += award_vy >> 4;
                if (award_y >= GROUND_Y - 40) {
                    award_y = GROUND_Y - 40;
                    award_vy = (award_vy > 24) ? -(award_vy >> 1) : 0;
                }
                if (award_vy == 0 && award_y == GROUND_Y - 40 && touches_dante(award_x + 4, award_x + 28, award_y, award_y + 32)) {
                    award_st = 2;              /* pegou o poder do chefe */
                    award_t = 0;
                    sfx(SFX_PODER);
                    boom_at(award_x, award_y);
                    if (cur_stage == 7) {      /* Espaco: recuperou o macarrao */
                        if (!chr) say(SAY_SHOUT, 1);   /* a mae / o pai: a caixa tem o nome e o rosto do Dante; fica so o "Recuperou o macarrao!" */
                        p_mode = M_DANCE;
                        p_dance_t = 0;
                        award_t = 0;
                        fx_pend = 1;           /* o pote ocupava os tiles dos socos de energia: devolve os socos */
                    } else if (chr) {          /* a mae / o pai: so a vitoria */
                        fx_pend = 1;
                    } else {
                    outfit_unlocked |= 1 << (cur_stage - 1);   /* chefe da a roupa: 67 treinador, Bluey pirata, Shin Mega Man, T-Rex Dragon Ball, Skibidi Chapolin */
                    tf_t = 1;
                    tf_to = cur_stage - 1;
                    dpal_src = (u8 *)&tf_pal;
                    pal_pend = 1;
                    p_charge = 0;
                    }
                }
                if ((frame & 31) == 0) boom_at(award_x + ((frame >> 5) & 1) * 16, award_y - 8);   /* brilho */
            }
            if (award_st == 1 && award_y > -32) spr(S_AWARD, award_x - cam_x, award_y + ((award_vy == 0) ? bob[(frame >> 3) & 7] : 0), 6, 0x30 | (7 << 1), 1);
            else spr_hide(S_AWARD);
            if (award_st == 2) {
                award_t++;
                if (award_t == 60) { if (cur_stage == 7) say(SAY_MAC, 1); else if (chr) say(SAY_VIT, 1); else say(SAY_OUT2 + cur_stage - 2, 1); }
                if (award_t == 340 && kid_mode && kid_st == 0) { kid_st = 1; kid_t = 0; }
                if (kid_st) { award_t = 341; if (kidnap_update()) { kid_st = 0; award_t = 509; } }
                if (award_t == 340) award_t = 509;
                if (award_t == 510 && kid_mode) { msg_hide(); setFadeEffect(FADE_OUT); return 0; }
                if (award_t == 510) {
                    if (cur_stage == 7) end_credits = 1;
                    beaten |= (cur_stage == 7) ? 4 : (cur_stage == 6) ? 0x20 : (cur_stage == 5) ? 0x08 : (cur_stage == 4) ? 0x10 : (cur_stage == 3) ? 2 : 1;
                    msg_hide();
                    spr_hide(S_AWARD);
                    setFadeEffect(FADE_OUT);
                    checkpoint = 0;
                    stage_done = 1;
                    return 0;
                }
            }
            break;
        case PH_AURA:                          /* ET no chao; Dante farma aura para finalizar */
            cut_t++;
            ufo_y = 20 + bob[(frame >> 3) & 7];
            if (cut_t == 110) {
                phase = PH_SAHUR;
                cut_t = 0;
                pl_x = ARENA_X - 100;
                pl_y = 8;
                say(SAY_SAHUR, 1);
            }
            break;
        case PH_SAHUR:                         /* aviao chega e derruba o Dante */
            cut_t++;
            if (p_hurt == 0) p_aura_f++;
            ufo_y = 20 + bob[(frame >> 3) & 7];
            tx = (px >> 4) - 40;               /* mergulha ate o Dante */
            if (p_hurt == 0) {
                if (pl_x < tx) pl_x += 3;
                if (pl_y < 96) pl_y += 1;
                if (pl_x >= tx && pl_y >= 96) {
                    boom_at((px >> 4), (py >> 4) + 8);
                    sfx(SFX_DANO);
                    p_hurt = 1;
                    p_mode = M_NORMAL;
                    p_charge = 0;
                    vx = -40;
                    vy = -70;
                    cut_t = 0;
                    hitstop = 6;
                }
            } else {
                dante_fall();
                if (pl_y > 40) pl_y--;
                if (pl_x < ARENA_X + 120) pl_x++;
                if (cut_t == 70) {          /* oValtz entra pulando pela esquerda */
                    phase = PH_VALTZ;
                    cut_t = 0;
                    vz_on = 1;
                    vz_step = 0;
                    vz_x = ARENA_X - 64;
                    vz_y = 10;
                    vz_vy = -40;
                    vz_want = F_VZ_JUMP;
                    vz_pal_pending = 1;
                }
            }
            break;
        case PH_VALTZ:                         /* oValtz chega e acerta o aviao com a manopla */
            cut_t++;
            ufo_y = 20 + bob[(frame >> 3) & 7];
            dante_fall();
            if (pl_y > 40) pl_y--;
            switch (vz_step) {
            case 0:                            /* pulo de entrada */
                vz_x += 3;
                vz_vy += 5;
                vz_y += (vz_vy >> 4);
                if (vz_y >= GROUND_Y - 64) {
                    vz_y = GROUND_Y - 64;
                    vz_want = F_VZ_LAND;
                    vz_step = 1;
                    cut_t = 0;
                    boom_at(vz_x + 24, GROUND_Y - 28);
                    say(SAY_VALTZ, 1);
                }
                break;
            case 1:
                if (cut_t == 24) { vz_want = F_VZ_CHARGE; vz_step = 2; cut_t = 0; }
                break;
            case 2:                            /* carrega a manopla */
                if (cut_t == 40) {
                    vz_want = F_VZ_PUNCH;
                    vz_step = 3;
                    fist_x = vz_x + 44;
                    fist_y = vz_y + 16;
                }
                break;
            case 3:                            /* soco de energia voa ate o aviao */
                fist_x += 6;
                if (fist_y > pl_y + 16) fist_y -= 3;
                if (fist_x >= pl_x + 30) {
                    boom_at(pl_x + 40, pl_y + 16);
                    sfx(SFX_EXPLODE);
                    fist_x = -100;
                    hitstop = 8;
                    cut_t = 0;
                    vz_step = 4;
                }
                break;
            default:                           /* aviao treme */
                pl_x += (frame & 2) ? 2 : -2;
                if (cut_t == 30) {
                    phase = PH_FLEE;
                    cut_t = 0;
                    p_hurt = 0;                /* Dante levanta */
                    vz_want = F_VZ_TALK;
                }
                break;
            }
            break;
        case PH_FLEE:                          /* Sahur pega o ET e foge junto com o disco */
            cut_t++;
            if (boss_bar) { boss_bar = 0; draw_hud(); }
            if (et_state == ES_DEAD) {
                tx = et_x - 16;
                ty = et_y - 44;
                if (pl_x < tx) pl_x += 2; else if (pl_x > tx) pl_x -= 2;
                if (pl_y < ty) pl_y += 2; else if (pl_y > ty) pl_y -= 2;
                if (pl_x >= tx - 2 && pl_x <= tx + 2 && pl_y >= ty - 2 && pl_y <= ty + 2) et_state = ES_CARRY;
            } else {                           /* sobe ate o meio da arena: a nave-mae vem buscar */
                tx = ARENA_X + 80;
                if (pl_x < tx) pl_x += 2; else if (pl_x > tx) pl_x -= 2;
                if (pl_y > 64) pl_y--;
                et_x = pl_x + 16;
                et_y = pl_y + 44;
                if (ufo_x > ARENA_X + 168) ufo_x -= 2;
                if (ufo_y < 44) ufo_y++;
                if (pl_x >= tx - 2 && pl_x <= tx + 2 && pl_y <= 64) {
                    phase = PH_SHIP;
                    cut_t = 0;
                    p_inv = 0;
                    vz_step = 0;
                    ship_pend = 1;
                    ship_x = ARENA_X + 64;
                    ship_y = -72;
                    cs_tx = ARENA_X + 140;
                    say(SAY_END1, 1);
                }
            }
            break;
        case PH_SHIP:                          /* nave-mae desce, raio puxa aviao, ET e disco */
            cut_t++;
            if (msg_t != MSG_OFF && ++msg_t == 120) { msg_hide(); msg_t = MSG_OFF; }
            tx = px >> 4;                      /* Dante anda ate perto do oValtz */
            if (tx < cs_tx - 1) { px += 16; p_face = 0; cs_walk = 1; p_run++; }
            else if (tx > cs_tx + 1) { px -= 16; p_face = 1; cs_walk = 1; p_run++; }
            else { cs_walk = 0; p_face = 1; }
            switch (vz_step) {
            case 0:
                if (cut_t > 2) draw_ship();
                if (ship_y < -10) ship_y++;
                else { vz_step = 1; beam_on = 1; cut_t = 0; }
                break;
            case 1:                            /* sobe tudo devagar pelo raio */
                draw_ship();
                if (cut_t > 30 && (frame & 1)) {
                    pl_y--;
                    ufo_y--;
                    if (ufo_x < ARENA_X + 112) ufo_x++; else if (ufo_x > ARENA_X + 112) ufo_x--;
                }
                et_x = pl_x + 16;
                et_y = pl_y + 44;
                if (pl_y < 6) { vz_step = 2; cut_t = 0; hide_plane(); hide_et(); ufo_y = -80; }
                break;
            default:                           /* fecha o raio e vai embora */
                beam_on = 0;
                draw_ship();
                if (cut_t > 30) ship_y -= 2;
                if (ship_y < -70 && cs_walk == 0) {
                    hide_ship();
                    phase = PH_TALK;
                    spr_hide(S_ICON);
                    msg_hide();
                    msg_t = MSG_OFF;
                    dlg_build_map();
                    dlg_pend = 1;
                    dlg_page(0);
                }
                break;
            }
            break;
        case PH_TALK:
            dlg_t++;
            if (dlg_pend == 0) draw_portrait();
            if (dlg_i == 2 && dlg_t == 60) sfx(SFX_TELEFONE);
            if (dlg_t > 30 && (dlg_t & 15) == 0) dlg_arrow = (dlg_t & 16) ? 1 : 2;
            if (dlg_t > 30 && dlg_pend == 0 && (padn & (KEY_A | KEY_B | KEY_Y | KEY_START))) {
                if (dlg_i + 1 < DLG_N) {
                    dlg_page(dlg_i + 1);
                    sfx((dlg_i == 2) ? SFX_TELEFONE : SFX_BIPE);
                } else {
                    for (tx = 0; tx < 6; tx++) spr_hide(S_PORT + tx);
                    for (ty = 0; ty < 320; ty++) ((u16 *)dlgmap)[ty] = 0;
                    dlg_pend = 8;
                    dlg_arrow = 0;
                    phase = PH_EXIT;
                    cut_t = 0;
                    vz_want = F_VZ_WAVE;
                }
            }
            break;
        case PH_EXIT:                          /* oValtz acena e vai na frente; Dante vai atras */
            cut_t++;
            if (cut_t == 2) { draw_hud(); }
            if (cut_t > 50) {                 /* acena correndo e depois so corre */
                if (cut_t < 90) vz_want = F_VZ_RUNWAVE;
                else vz_want = ((cut_t >> 3) & 1) ? F_VZ_RUN1 : F_VZ_RUN0;
                vz_x += (cut_t < 90) ? 2 : 3;
            }
            if (cut_t > 80) {
                px += 40;
                p_face = 0;
                cs_walk = 1;
                p_run++;
            }
            if ((px >> 4) > cam_x + 280) {   /* os dois sairam: vai direto para a escolha de fases */
                cs_walk = 0;
                setFadeEffect(FADE_OUT);
                checkpoint = 0;
                stage_done = 1;
                return 0;
            }
            break;
        case PH_END:
            if (timer != 150) {
                timer++;
                if (timer == 150) msg_show(TXT_END2);
            }
            if (padn & KEY_START) { setFadeEffect(FADE_OUT); checkpoint = 0; stage_done = 1; return 0; }
            break;
        case PH_DEAD:
            timer++;
            vy += GRAV;
            py += vy;
            if (py > (240 << 4)) py = (240 << 4);
            if (timer == 100) { setFadeEffect(FADE_OUT); return 1; }
            break;
        default:
            break;
        }

        if (phase < PH_DEAD) items_update();
        if (cur_stage >= 2) chest_update();
        if (kid_req) { msg_hide(); setFadeEffect(FADE_OUT); checkpoint = 0; stage_done = 1; return 0; }   /* porta-retrato: sai para a cena do sequestro */
        if ((phase == PH_PLAY || phase == PH_BOSS || phase == PH_BOSSIN || phase == PH_START || phase == PH_WIN)
            && !(phase == PH_WIN && award_st == 2 && award_t < 120)) {
            if (s_auto && phase == PH_PLAY) trike_update();
            else if (!intro_on && !kid_st && !kid_mode) player_update();
            if (cur_area == AREA_PARK && !s_auto) ptero_update();
            else if (cur_area == AREA_FIN + 3) ptero_update();
            room_check();
            fb_update();
            hammer_update();
            if ((phase == PH_PLAY || phase == PH_START) && !in_room && !intro_on) { if (!s_auto) enemies_update(); }
            camera_update();
        } else if (phase == PH_AURA) {          /* fim da fase 1: passinho da vitoria em cima do ET */
            if (p_mode != M_DANCE) { p_mode = M_DANCE; p_dance_t = 0; }
            if (++p_dance_t >= 18 * DANCE_UNIT) p_dance_t = 0;
            p_charge = 0;
            p_atk = 0;
        } else if (phase == PH_SAHUR && p_mode == M_DANCE) {
            if (++p_dance_t >= 18 * DANCE_UNIT) p_dance_t = 0;
        } else if (phase == PH_END) {
            p_mode = M_NORMAL;
            vx = 0;
        }
        if (beam_on) beam_set(1);
        else if (phase == PH_SHIP) beam_set(0);
        if ((phase >= PH_BOSSIN && phase <= PH_SHIP && !(phase == PH_SHIP && vz_step == 2)) || phase == PH_WIN) {
            if (et_state != ES_CARRY) boss_special_check();
            if (et_state != ES_CARRY) { if (cur_stage == 8) boss8_update(); else if (cur_stage == 7) boss7_update(); else if (cur_stage == 6) boss6_update(); else if (cur_stage == 5) boss5_update(); else if (cur_stage == 4) boss4_update(); else if (cur_stage == 3) boss3_update(); else if (cur_stage == 2) boss67_update(); else et_update(); }
            else et_f = F_ET_DEAD;
            et_draw();
        }
        if (phase >= PH_SAHUR && phase <= PH_SHIP && !(phase == PH_SHIP && vz_step == 2)) draw_plane(pl_x - cam_x, pl_y);
        if (fist_x > -50) spr(S_BIGFIST, fist_x - cam_x, fist_y, T_FIST2, 0x30 | (PAL_ENERGY << 1), 1);
        else spr_hide(S_BIGFIST);
        boom_draw();
        fx_update();
        draw_totem();
        draw_chest();
        draw_valtz();
        if (sh_on) sombra_draw();
        proj_update();
        player_draw();
        cat_update();
        draw_ufo();
    }
}

u16 linebuf[2][32];

void line_prep(u16 n, u16 txt)
{
    u16 i;
    u8 *t;
    t = (u8 *)&texts + (txt << 5);
    for (i = 0; i < 32; i++) linebuf[n][i] = 0x2001 + t[i];
}

/* tela de fim de jogo: devolve 1 para continuar, 0 para sair */
u16 gameover_run(void)
{
    u16 sel, t, dirty;
    pic_show(&pic_over_a, &pic_over_b, &pic_over_pal, CAP_NONE);
    sel = 0;
    t = 0;
    dirty = 0;
    while (1) {
        WaitForVBlank();
        spcProcess();
        if (dirty) {                       /* DMA logo no comeco do VBlank */
            dmaCopyVram((u8 *)linebuf[0], 0x6800 + 22 * 32, 64);
            dmaCopyVram((u8 *)linebuf[1], 0x6800 + 24 * 32, 64);
            dirty = 0;
        }
        padn = padsDown(0);
        t++;
        if (padn & (KEY_UP | KEY_DOWN | KEY_SELECT)) { sel ^= 1; t = 0; }
        if ((t & 15) == 1) {               /* opcao escolhida pisca entre tracinhos */
            line_prep(0, (sel == 0 && !(t & 16)) ? TXT_CONT_S : TXT_CONT);
            line_prep(1, (sel == 1 && !(t & 16)) ? TXT_SAIR_S : TXT_SAIR);
            dirty = 1;
        }
        if (t > 20 && (padn & (KEY_START | KEY_A | KEY_B | KEY_Y))) break;
    }
    setFadeEffect(FADE_OUT);
    return sel == 0;
}

/* ======================================================== ESCOLHA DE FASES */
static const u8 sel_name[7] = {TXT_ST0, TXT_ST1, TXT_ST2, TXT_ST3, TXT_ST4, TXT_ST5, TXT_FIN0};
/* (nome do chefe saiu do mapa: so o nome da fase) */
static const u8 sel_boss_unused[7] = {TXT_BO0, TXT_BO1, TXT_BO2, TXT_BO3, TXT_BO4, TXT_BO5, TXT_BO7};

void sel_cursor(u16 t)
{
    s16 x0, y0, x1, y1, d;
    u16 a;
    const short *r;
    r = sel_rect + (sel_i << 2);
    d = (t & 16) ? 1 : 0;                 /* cantos respiram para dentro e para fora */
    x0 = r[0] - 4 - d; y0 = r[1] - 4 - d;
    x1 = r[2] - 11 + d; y1 = r[3] - 11 + d;
    if (x0 < 0) x0 = 0;
    if (x1 > 240) x1 = 240;
    a = 0x30 | (7 << 1);
    spr(1, x0, y0, 4, a, 0);
    spr(2, x1, y0, 4, a | 0x40, 0);
    spr(3, x0, y1, 4, a | 0x80, 0);
    spr(4, x1, y1, 4, a | 0xC0, 0);
}

void play_stage(u16 n)
{
    u16 r;
    vir_cp = 0;
    stage_select_data(n);
    stage_done = 0;
    checkpoint = 0;
    area_keep = 0;
    p_lives = START_LIVES;
    p_max = hp_full();   /* cada coracao escondido: +2 */
    safe_x = 0;
    while ((r = stage_run()) != 0) {
        if (r >= 2) safe_x = 0;            /* trocou de area */
        if (r == 2) {                      /* proxima area da fase: comeca no inicio dela, sem perder vida */
            stage_select_data(cur_area + 1);
            checkpoint = arena_area(cur_area) ? 2 : 0;
            area_keep = 1;
            continue;
        }
        if (r == 3) {                      /* entrou na loja (sala secreta) */
            ret_area = cur_area;
            stage_select_data((cur_stage == 7) ? AREA_ELOJA : (cur_stage == 6) ? AREA_MLOJA : (cur_stage == 5) ? AREA_KLOJA : (cur_stage == 4) ? AREA_SLOJA : AREA_LOJA);
            checkpoint = 0;
            spawn_x = ARENA_X + 48;
            area_keep = 1;
            continue;
        }
        if (r == 4) {                      /* saiu da loja: volta na porta */
            stage_select_data(ret_area);
            checkpoint = 0;
            spawn_x = (ret_area == AREA_BASE) ? NAOENTRE_X + 48 : (ret_area == AREA_MINE) ? MINA_X + 50 : (ret_area == AREA_PARK) ? TENDA_X + 46 : (ret_area == AREA_SHOP) ? SDOOR_X + 48 : LOJA_X + 60;
            area_keep = 1;
            continue;
        }
        area_keep = 0;                     /* morreu */
        dead_ko = outfit + 1;              /* volta com a roupa que estava vestida */
        stage_select_data(cur_area);       /* volta o chefe ao comeco (Sahur no aviao, Bluey e Virus sem raiva) */
        if (p_lives > 1) { p_lives--; continue; }    /* ainda tem vida: volta no checkpoint */
        if (!gameover_run()) break;
        p_lives = START_LIVES;
        if (fin_on) stage_select_data(cur_area);   /* fase final: recomeca na area atual, no ultimo checkpoint (nao no 67); o Virus continua no Virus */
        else { checkpoint = 0; vir_cp = 0; stage_select_data(n); }   /* continuar: volta no INICIO da fase, com todos os inimigos */
        safe_x = 0; spawn_x = 0;
    }
}

/* ===================================================== TELAS DE TEXTO: menu do titulo, configuracoes, codigo, menu do oDantz
   Texto no BG2 das telas de imagem (Mode 3). Na string: { = Ç, } = Õ, | = Ó, ~ = Ã, ^ = Ê, ` = É, @ = Ú */
u16 tmap[28 * 32];
u16 tm_dirty;
u16 cfg_mus, cfg_ctrl;

void tm_clear(void)
{
    u16 i;
    for (i = 0; i < 28 * 32; i++) tmap[i] = 0;
    tm_dirty = 1;
}

void tm_row_clear(u16 row)
{
    u16 i;
    for (i = 0; i < 32; i++) tmap[(row << 5) + i] = 0;
    tm_dirty = 1;
}

void tm_text(u16 row, s16 col, const char *s)
{
    u16 n, i;
    n = 0;
    while (s[n]) n++;
    if (col < 0) col = (32 - n) >> 1;
    for (i = 0; i < n; i++) {
        if (col + i >= 32) break;
        tmap[(row << 5) + col + i] = 0x2001 + asc2gl[s[i] & 127];
    }
    tm_dirty = 1;
}

/* linha de opcao: a escolhida ganha > < */
void tm_opt(u16 row, const char *s, u16 sel)
{
    u16 n;
    tm_row_clear(row);
    tm_text(row, -1, s);
    if (sel) {
        n = 0;
        while (s[n]) n++;
        tmap[(row << 5) + ((32 - n) >> 1) - 2] = 0x2001 + asc2gl['>'];
        tmap[(row << 5) + ((32 - n) >> 1) + n + 1] = 0x2001 + asc2gl['<'];
    }
}

void tm_flush(void)
{
    if (tm_dirty) {
        dmaCopyVram((u8 *)tmap, 0x6800, 28 * 64);
        tm_dirty = 0;
    }
}

/* escurece so a imagem (BG1), o texto fica claro */
void dim_bg1(u16 on)
{
    REG_CGWSEL = 0;
    if (on) { REG_CGADSUB = 0x81; REG_COLDATA = 0xE0 | 17; }
    else    { REG_CGADSUB = 0;    REG_COLDATA = 0xE0; }
}

/* espera o VBlank, manda o texto e le o controle */
void tm_frame(void)
{
    WaitForVBlank();
    tm_flush();
    spcProcess();
    padn = padsDown(0);
}

/* troca de botoes (pulo, soco, dash); o X continua o especial */
u16 remap(u16 p)
{
    u16 q;
    if (cfg_ctrl == 0) return p;
    q = p & ~(KEY_A | KEY_B | KEY_Y);
    if (cfg_ctrl == 1) {                        /* A pula, B soca, Y dash */
        if (p & KEY_A) q |= KEY_B;
        if (p & KEY_B) q |= KEY_Y;
        if (p & KEY_Y) q |= KEY_A;
    } else {                                    /* Y pula, B soca, A dash */
        if (p & KEY_Y) q |= KEY_B;
        if (p & KEY_B) q |= KEY_Y;
        if (p & KEY_A) q |= KEY_A;
    }
    return q;
}

/* ---------------------------------------------------- codigo de save (8 letras)
   guarda chefes vencidos (as roupas saem deles), poderes dos baus, letras e coracoes, com conferencia */
void unlocks_apply(void)
{
    outfit_unlocked = 1;
    if (beaten & 1) outfit_unlocked |= 2;        /* 67: treinador */
    if (beaten & 2) outfit_unlocked |= 4;        /* Bluey: pirata */
    if (beaten & 0x10) outfit_unlocked |= 8;     /* Shin: Mega Man */
    if (beaten & 8) outfit_unlocked |= 16;       /* T-Rex: Dragon Ball */
    if (beaten & 0x20) outfit_unlocked |= 32;    /* Skibidi: Chapolin */
    aura_unlocked = abil & 1;
    big_unlocked = abil & 1;
    airdash_unlocked = (abil >> 1) & 1;
    djump_unlocked = (abil >> 2) & 1;
    wjump_unlocked = (abil >> 3) & 1;
    pound_unlocked = (abil >> 4) & 1;
    if (chr) {                                   /* os pais ja vem com todas as melhorias (e sem roupas) */
        outfit_unlocked = 1;
        aura_unlocked = 1; big_unlocked = 1; airdash_unlocked = 1; djump_unlocked = 1; wjump_unlocked = 1; pound_unlocked = 1;
    }
}

u16 hp_full(void)
{
    u16 k, n;
    n = START_HP;
    for (k = 0; k < 5; k++) {
        if (hearts & (1 << k)) n += 2;
    }
    return n;
}

u16 pw_check(u16 w0, u16 lo)
{
    u16 c;
    c = w0 * 13;
    c = c + lo * 7 + 0x2B;
    return c & 0xFF;
}

/* codigo de save em numeros: os mesmos 32 bits (w0, w1) escritos em 10 digitos, mostrados como "1234 5678 90".
   Contas so em 16 bits: o numero fica em 4 bytes (b[0] = mais alto) e a divisao/multiplicacao por 10 vai byte a byte. */
void pw_words(u16 *w)
{
    u16 lo;
    w[0] = (beaten & 0x3F) | ((abil & 0x1F) << 6) | ((letters & 0x1F) << 11);
    lo = ((letters >> 5) & 1) | ((hearts & 0x1F) << 1);
    w[1] = lo | ((fin_done & 1) << 6) | ((fin_unl & 1) << 7) | (pw_check(w[0], lo) << 8);   /* bit 6: fase final vencida; 7: liberada */
    w[0] ^= 0x9E37;
    w[1] ^= 0x5B3C;
}

void pw_make(char *out)
{
    u16 w[2], b[4], d[10], i, k, r;
    pw_words(w);
    b[0] = w[1] >> 8; b[1] = w[1] & 255; b[2] = w[0] >> 8; b[3] = w[0] & 255;
    for (i = 0; i < 10; i++) {                 /* divide por 10, dez vezes: os restos sao os digitos */
        r = 0;
        for (k = 0; k < 4; k++) {
            r = (r << 8) | b[k];
            b[k] = r / 10;
            r = r % 10;
        }
        d[9 - i] = r;
    }
    k = 0;
    for (i = 0; i < 10; i++) {
        if (i == 4 || i == 8) out[k++] = ' ';
        out[k++] = '0' + d[i];
    }
    out[k] = 0;
}

u16 pw_apply(u16 *sym)
{
    u16 b[4], i, k, c, w0, w1, lo;
    b[0] = 0; b[1] = 0; b[2] = 0; b[3] = 0;
    for (i = 0; i < 10; i++) {                 /* numero = numero * 10 + digito */
        c = sym[i];
        for (k = 4; k > 0; k--) {
            c = b[k - 1] * 10 + c;
            b[k - 1] = c & 255;
            c >>= 8;
        }
        if (c) return 0;                       /* passou de 32 bits */
    }
    w1 = (b[0] << 8) | b[1];
    w0 = (b[2] << 8) | b[3];
    w0 ^= 0x9E37;
    w1 ^= 0x5B3C;
    lo = w1 & 0x3F;
    if (pw_check(w0, lo) != (w1 >> 8)) return 0;
    fin_done = (w1 >> 6) & 1;
    fin_unl = (w1 >> 7) & 1;
    if (fin_done) fin_unl = 1;
    beaten = w0 & 0x3F;
    abil = (w0 >> 6) & 0x1F;
    letters = ((w0 >> 11) & 0x1F) | ((lo & 1) << 5);
    hearts = lo >> 1;
    unlocks_apply();
    return 1;
}

/* digitar o codigo: cima/baixo troca o numero, esquerda/direita anda, A confirma, B volta */
u16 pw_screen(void)
{
    u16 sym[10], cur, i, t, col;
    char buf[2];
    for (i = 0; i < 10; i++) sym[i] = 0;
    cur = 0;
    t = 0;
    buf[1] = 0;
    tm_clear();
    tm_text(6, -1, "C|DIGO");
    tm_text(20, -1, "CIMA E BAIXO TROCAM O N@MERO");
    tm_text(22, -1, "A CONFIRMA - B VOLTA");
    while (1) {
        for (i = 0; i < 10; i++) {
            col = 5 + i * 2 + ((i >= 4) ? 1 : 0) + ((i >= 8) ? 1 : 0);
            buf[0] = '0' + sym[i];
            tm_text(12, col, buf);
            tmap[(13 << 5) + col] = (i == cur && (t & 16)) ? 0x2001 + asc2gl['-'] : 0;
        }
        tm_frame();
        t++;
        if (padn & KEY_LEFT) { if (cur) cur--; t = 16; }
        if (padn & KEY_RIGHT) { if (cur < 9) cur++; t = 16; }
        if (padn & KEY_UP) { sym[cur] = (sym[cur] == 9) ? 0 : sym[cur] + 1; sfx(SFX_BIPE); t = 16; }
        if (padn & KEY_DOWN) { sym[cur] = sym[cur] ? sym[cur] - 1 : 9; sfx(SFX_BIPE); t = 16; }
        if (padn & KEY_B) return 0;
        if (padn & (KEY_A | KEY_START)) {
            if (pw_apply(sym)) {
                sfx(SFX_OK);
                tm_row_clear(16);
                tm_text(16, -1, "C|DIGO CERTO!");
                for (i = 0; i < 60; i++) tm_frame();
                return 1;
            }
            sfx(SFX_DANO);
            tm_row_clear(16);
            tm_text(16, -1, "C|DIGO ERRADO");
        }
    }
    return 0;
}

static const char *ctrl_txt[3] = {"B PULA - Y SOCO - A DASH", "A PULA - B SOCO - Y DASH", "Y PULA - B SOCO - A DASH"};

void cfg_screen(void)
{
    u16 cur, ch;
    cur = 0;
    tm_clear();
    tm_text(5, -1, "CONFIGURA{}ES");
    tm_text(24, -1, "B VOLTA");
    ch = 1;
    while (1) {
        if (ch) {
            tm_opt(10, cfg_sfx ? "EFEITOS SONOROS: SIM" : "EFEITOS SONOROS: N~O", cur == 0);
            tm_opt(12, cfg_mus ? "M@SICA: SIM" : "M@SICA: N~O", cur == 1);
            tm_opt(14, (cfg_ctrl == 0) ? "CONTROLE: 1" : (cfg_ctrl == 1) ? "CONTROLE: 2" : "CONTROLE: 3", cur == 2);
            tm_row_clear(16);
            tm_text(16, -1, ctrl_txt[cfg_ctrl]);
            tm_text(17, -1, "X ESPECIAL - L R ROUPA");
            tm_opt(20, "VOLTAR", cur == 3);
            ch = 0;
        }
        tm_frame();
        if (padn & KEY_UP) { cur = cur ? cur - 1 : 3; ch = 1; sfx(SFX_BIPE); }
        if (padn & KEY_DOWN) { cur = (cur == 3) ? 0 : cur + 1; ch = 1; sfx(SFX_BIPE); }
        if (padn & KEY_B) return;
        if (padn & (KEY_A | KEY_LEFT | KEY_RIGHT | KEY_START)) {
            ch = 1;
            if (cur == 0) { cfg_sfx ^= 1; sfx(SFX_OK); }
            else if (cur == 1) {
                cfg_mus ^= 1;
                if (cfg_mus) spcPlay(0); else spcStop();
            }
            else if (cur == 2) {
                if (padn & KEY_LEFT) cfg_ctrl = cfg_ctrl ? cfg_ctrl - 1 : 2;
                else cfg_ctrl = (cfg_ctrl == 2) ? 0 : cfg_ctrl + 1;
                sfx(SFX_BIPE);
            }
            else if (padn & (KEY_A | KEY_START)) { sfx(SFX_OK); return; }
        }
    }
}

/* menu do titulo: devolve 0 = comecar do inicio, 1 = escolha de fases (codigo certo) */
u16 title_menu(void)
{
    u16 cur, ch;
    cur = 0;
    ch = 1;
    dim_bg1(1);
    while (1) {
        if (ch) {
            tm_clear();
            tm_opt(20, "COME{AR", cur == 0);
            tm_opt(22, "CONFIGURA{}ES", cur == 1);
            tm_opt(24, "C|DIGO", cur == 2);
            ch = 0;
        }
        tm_frame();
        if (padn & KEY_UP) { cur = cur ? cur - 1 : 2; ch = 1; sfx(SFX_BIPE); }
        if (padn & KEY_DOWN) { cur = (cur == 2) ? 0 : cur + 1; ch = 1; sfx(SFX_BIPE); }
        if (padn & (KEY_A | KEY_START)) {
            sfx(SFX_OK);
            if (cur == 0) { dim_bg1(0); return 0; }
            if (cur == 1) cfg_screen();
            else if (pw_screen()) { dim_bg1(0); return 1; }
            ch = 1;
        }
    }
    return 0;
}

/* ==================================================== MENU DO START: "Dossie Neon" (revisao/06 e 10_menu_pausa)
   Dentro da fase o cenario (BG1) fica congelado e escurecido atras. O resto e trocado e o stage_video() devolve:
     BG2 = painel (tiles 4bpp em 0x1000, mapa em 0x7800), paletas 4-7 (cores 64-127)
     BG3 = texto (fonte 2bpp nos tiles 384+ com base 0x0000 = 0x0C00, mapa em 0x7C00), cores 0-15
     OBJ = icones (tiles 0-191 da 1a tabela), as 8 paletas opacas (sem soma de cor no OBJ)
   Nada entre 0x2000 e 0x7BFF e tocado alem dos mapas do BG2/BG3.
   Janela 1 por HDMA (canal 4): o BG1 some dentro do painel; BG2, BG3 e sprites so aparecem dentro dele.
   HDMA canal 5 = COLDATA (linhas de scanline); canal 6 = BG1HOFS (glitch ao abrir).
   O canal 0 e o DMA comum e o 7 e o OAM do PVSnesLib (NMI): nao usar esses dois para HDMA.
   No mapa (ingame = 0) e a mesma tela, com o BG1 desligado (fundo azul-marinho). */
#define MN_FONT    256            /* 1o tile da fonte no BG3 (base 0x0000): 0x0101 = espaco, o mapa vazio sai por DMA de um byte so */
#define MN_VFONT   0x0800
#define MN_VOBJ    0x0600         /* linhas 6-7 da 1a tabela: mini-roupas, ? e coracao */
#define MN_VOBJ2   0x0A00         /* linhas 10-11: poderes */
#define MN_VOBJ3   0x0C00         /* linhas 12-13: letras */
#define MN_VKIT    0x1000
#define MN_VMAP2   0x7800
#define MN_VMAP3   0x7C00
#define MN_T_MINI  96
#define MN_T_Q     108
#define MN_T_HRT   110
#define MN_T_PW    160
#define MN_T_LTR   192
#define MN_T_MAE   6
#define MN_T_PAI   10
#define MN_S_DANTE 0              /* sprites: 0-5 Dante, 6-11 mini-roupas, 12-16 poderes, 17-22 letras, 23-27 coracoes, 28 rosto */
#define MN_S_MINI  6
#define MN_S_PW    12
#define MN_S_LTR   17
#define MN_S_HRT   23
#define MN_S_FACE  28
#define MN_S_ARW   29             /* 29-30 setas da capsula (pos-jogo), 31-34 cantos do cursor */
#define MN_S_CUR   31
#define MN_T_CUR   170
#define MN_T_ARWL  172
#define MN_T_ARWR  174
#define MN_LIST_R  4              /* linha do 1o item da lista (cada item usa 2 linhas: nome e barra) */
#define MN_DESC_C  5

void hdmaSet(u8 *table, u16 ch, u16 param);
void dmaCopyRam(u8 *source, u8 *dest, u16 size, u16 fill);

static const char *of_name[6] = {"NORMAL", "TREINADOR", "PIRATA", "MEGA MAN", "DRAGON BALL", "CHAPOLIN"};
static const char *of_x[6] = {"PASSINHO DE DAN{A", "BOLA: SAI UM GATO", "SOCO QUE ESTICA", "TIRO DE $GUA", "SOLTA O KI", "MARRETA EM ARCO"};
static const char *of_c[6] = {"SOCO DE ENERGIA", "3 BOLAS, 3 GATOS", "RAJADA DE SOCOS", "JATO QUE ATRAVESSA", "FICA LOIRO POR 10 S", "GIRO COM A MARRETA"};
static const u8 of_spal[6] = {0, 1, 2, 5, 6, 7};      /* paleta OBJ de cada roupa (a do icone = a do Dante) */
static const u8 mn_cyc[4] = {0, 1, 2, 1};
static const u16 mn_cyc5[3] = {0x2050, 0x30AE, 0x3D12};   /* brilho do item escolhido (BGR555) */
static const u16 mn_cyc7[3] = {0x2050, 0x30AE, 0x3D12};

u16 pmap[28 * 32];                /* mapa do painel (BG2) */
u8 mn_hwin[16];                   /* janela da animacao: faixa no meio da tela */
u8 mn_hglt[2][32];                /* glitch: BG1HOFS por faixas (duas tabelas: uma no ar, outra sendo montada) */
u16 mn_gb;
u16 mn_dirty, mn_ingame, mn_cj, mn_back, mn_cur, mn_t, mn_pad, mn_badge0, mn_badge1;

/* a roupa k aparece na lista? (com a mae ou o pai: todas, apagadas, porque o oDantz ja ganhou e eles nao usam) */
u16 mn_has(u16 k)
{
    if (chr) return 1;
    return (outfit_unlocked >> k) & 1;
}

u8 *mn_dsrc(u16 k)
{
    if (k == 1) return (u8 *)&dante_tr;
    if (k == 2) return (u8 *)&dante_pi;
    if (k == 3) return (u8 *)&dante_mm;
    if (k == 4) return (u8 *)&dante_db;
    if (k == 5) return (u8 *)&dante_ch;
    return (u8 *)&dante;
}

void mn_text(u16 row, u16 col, const char *s, u16 pal)
{
    u16 i;
    i = 0;
    while (s[i]) {
        if (col + i < 32) tmap[(row << 5) + col + i] = 0x2000 | (pal << 10) | (MN_FONT + 1 + asc2gl[s[i] & 127]);
        i++;
    }
    mn_dirty |= 1;
}

void mn_blank(u16 row, u16 c0, u16 c1)
{
    u16 c;
    for (c = c0; c <= c1; c++) tmap[(row << 5) + c] = MN_FONT + 1;
    mn_dirty |= 1;
}

/* barra de energia (BG2) do item k: tampa, 8 tiles de 2 unidades, tampa */
void mn_bar(u16 k)
{
    u16 c, v, col, u, kind, base, pal;
    if (k == 0) v = POW_MAX;
    else if (mn_ingame && k == outfit) v = p_pow;
    else v = pow_o[k];
    col = k;
    if (!(outfit_unlocked & (1 << k))) { col = 6; v = 0; }
    if (chr) { col = 6; v = 0; }
    pal = (k == mn_cur) ? 7 : 6;
    base = ((MN_LIST_R + 1 + k * 2) << 5) + 16;
    for (c = 0; c < 10; c++) {
        if (c == 0) kind = 0;
        else if (c == 9) kind = 4;
        else {
            u = (c - 1) << 1;
            kind = 1;
            if (v > u) kind = 2;
            if (v > u + 1) kind = 3;
        }
        pmap[base + c] = (pal << 10) | (MK_BAR + col * 5 + kind);
    }
    mn_dirty |= 2;
}

/* fundo do item k: paleta 5 (magenta) quando escolhido, 4 quando nao */
void mn_hl(u16 k, u16 on)
{
    u16 r, c, i, p;
    for (r = 0; r < 2; r++) {
        for (c = 13; c < 29; c++) {
            i = ((MN_LIST_R + k * 2 + r) << 5) + c;
            p = (pmap[i] >> 10) & 7;
            if (p == 4) { if (on) pmap[i] += 0x0400; }
            else if (p == 5) { if (!on) pmap[i] -= 0x0400; }
        }
    }
    mn_dirty |= 2;
}

/* linhas de texto que dependem do cursor */
void mn_texts(void)
{
    u16 k, r, p;
    for (k = 0; k < 6; k++) {
        r = MN_LIST_R + k * 2;
        mn_blank(r, 15, 28);
        if (!mn_has(k)) { mn_text(r, 16, "??????", 3); continue; }
        p = 1;
        if (k == mn_cur) p = 0;
        if (chr) p = 3;
        mn_text(r, 16, of_name[k], p);
    }
    mn_blank(2, 14, 29);
    if (mn_back) {
        mn_text(2, 15, "VOLTAR AO MAPA", (mn_cur == 6) ? 0 : 3);
        if (mn_cur == 6) mn_text(2, 14, ">", 2);
    }
    /* capsula */
    mn_blank(12, 3, 11);
    if (mn_cj) {
        p = (mn_cur == 7) ? 0 : 3;
        if (chr == 1) mn_text(12, 5, "A M~E", p);
        else if (chr == 2) mn_text(12, 5, "O PAI", p);
        else mn_text(12, 4, "ODANTZ", p);
    } else if (mn_ingame) {
        mn_text(12, 4, "VIDAS X", 0);
        tmap[(12 << 5) + 11] = 0x2000 | (MN_FONT + 1 + asc2gl['0' + (p_lives % 10)]);
    } else mn_text(12, 4, "ODANTZ", 0);
    /* descricao + os botoes X e Y */
    mn_blank(20, MN_DESC_C, 28); mn_blank(21, MN_DESC_C, 28); mn_blank(22, MN_DESC_C, 28);
    pmap[(20 << 5) + 3] = MK_BOXFILL;
    pmap[(22 << 5) + 3] = MK_BOXFILL;
    if (mn_cur == 6) {
        mn_text(20, MN_DESC_C, "VOLTA PARA O MAPA", 0);
        mn_text(22, MN_DESC_C, "DE FASES", 0);
    } else if (mn_cur == 7) {
        mn_text(20, MN_DESC_C, "ESQUERDA E DIREITA:", 0);
        mn_text(22, MN_DESC_C, "TROCA QUEM JOGA", 0);
    } else if (chr) {
        mn_text(21, 4, "OS PAIS N~O USAM ROUPAS", 3);
    } else if (outfit_unlocked & (1 << mn_cur)) {
        pmap[(20 << 5) + 3] = mn_badge0;
        pmap[(22 << 5) + 3] = mn_badge1;
        mn_text(20, MN_DESC_C, of_x[mn_cur], 0);
        mn_text(22, MN_DESC_C, of_c[mn_cur], 0);
    } else {
        mn_text(20, MN_DESC_C, "???", 3);
        mn_text(22, MN_DESC_C, "VEN{A O CHEFE DA FASE", 3);
    }
    mn_dirty |= 2;
}

/* tudo do zero: mapas, barras, textos fixos */
void mn_build(void)
{
    u16 i, k;
    u16 *src;
    char code[14];
    dmaCopyRam((u8 *)&menu_map, (u8 *)pmap, 28 * 64, 0);
    mn_badge0 = pmap[(20 << 5) + 3];
    mn_badge1 = pmap[(22 << 5) + 3];
    if (!mn_back) {
        src = (u16 *)&menu_notab;
        for (i = 0; i < MN_TAB_H; i++) {
            for (k = 0; k < MN_TAB_W; k++) pmap[((MN_TAB_R0 + i) << 5) + MN_TAB_C0 + k] = src[i * MN_TAB_W + k];
        }
    }
    for (k = 0; k < 6; k++) mn_bar(k);
    if (mn_cur < 6) mn_hl(mn_cur, 1);
    dmaCopyRam((u8 *)&menu_one, (u8 *)tmap, 28 * 64, 1);    /* tudo 0x0101 = espaco (WRAM->WRAM por DMA nao funciona: o byte vem da ROM) */
    if (!MK_LOGO) mn_text(2, 4, "PAUSA", 2);           /* com a arte nova o PAUSA vem desenhado no painel */
    mn_text(14, 3, "PODERES", 3);
    pw_make(code);
    mn_text(17, 13, "C|D", 3);
    mn_text(17, 17, code, 1);
    if (mn_cj) mn_text(24, 10, "JOGO ZERADO", 2);
    mn_texts();
}

/* sprites (o NMI do PVSnesLib manda a tabela) */
void mn_corners(void);
void mn_sprites(void)
{
    u16 k, y, p, t;
    if (chr) {
        for (k = 0; k < 6; k++) spr_hide(MN_S_DANTE + k);
        spr(MN_S_FACE, 44, 46, (chr == 1) ? MN_T_MAE : MN_T_PAI, 0x30 | (chr << 1), 1);
    } else {
        spr_hide(MN_S_FACE);
        p = 4;                                       /* roupa que falta: silhueta apagada */
        if (mn_cur < 6) { if (outfit_unlocked & (1 << mn_cur)) p = of_spal[mn_cur]; }
        else p = of_spal[mn_ingame ? outfit : sel_outfit];
        p = 0x30 | (p << 1);
        spr(MN_S_DANTE, 36, 38, 0, p, 1);
        spr(MN_S_DANTE + 1, 68, 38, 4, p, 0);
        spr(MN_S_DANTE + 2, 68, 54, 36, p, 0);
        spr(MN_S_DANTE + 3, 36, 70, 64, p, 0);
        spr(MN_S_DANTE + 4, 52, 70, 66, p, 0);
        spr(MN_S_DANTE + 5, 68, 70, 68, p, 0);
    }
    for (k = 0; k < 6; k++) {
        y = (MN_LIST_R + k * 2) << 3;
        if (k == mn_cur) y -= bob[(mn_t >> 2) & 7] >> 1;
        if (mn_has(k)) {
            p = chr ? 4 : of_spal[k];
            spr(MN_S_MINI + k, 106, y, MN_T_MINI + k * 2, 0x30 | (p << 1), 0);
        } else spr(MN_S_MINI + k, 106, y, MN_T_Q, 0x30 | (3 << 1), 0);
    }
    for (k = 0; k < 5; k++) {
        p = ((abil >> k) & 1) ? 3 : 4;
        spr(MN_S_PW + k, 20 + k * 16, 122, MN_T_PW + k * 2, 0x30 | (p << 1), 0);
    }
    mn_corners();
    for (k = 0; k < 6; k++) {
        if (mn_cj) { spr_hide(MN_S_LTR + k); if (k < 5) spr_hide(MN_S_HRT + k); continue; }
        t = MN_T_LTR + k * 2;
        spr(MN_S_LTR + k, 24 + k * 15, 194, t, 0x30 | ((((letters >> k) & 1) ? 3 : 4) << 1), 0);
        if (k < 5) spr(MN_S_HRT + k, 156 + k * 15, 194, MN_T_HRT, 0x30 | ((((hearts >> k) & 1) ? 3 : 4) << 1), 0);
    }
}

/* cantos do cursor em volta do item (x0, y0, x1, y1) e as setas da capsula (piscam com o cursor nela) */
void mn_corners(void)
{
    u16 x0, y0, x1, y1, a;
    a = 0x30 | (3 << 1);
    if (mn_cur < 6) { x0 = 102; y0 = ((MN_LIST_R + mn_cur * 2) << 3) - 3; x1 = 233; y1 = y0 + 19; }
    else if (mn_cur == 6) { x0 = 114; y0 = 10; x1 = 241; y1 = 29; }
    else { x0 = 18; y0 = 30; x1 = 101; y1 = 113; }
    spr(MN_S_CUR, x0, y0, MN_T_CUR, a, 0);
    spr(MN_S_CUR + 1, x1 - 15, y0, MN_T_CUR, a | 0x40, 0);
    spr(MN_S_CUR + 2, x0, y1 - 15, MN_T_CUR, a | 0x80, 0);
    spr(MN_S_CUR + 3, x1 - 15, y1 - 15, MN_T_CUR, a | 0xC0, 0);
    if (!mn_cj) { spr_hide(MN_S_ARW); spr_hide(MN_S_ARW + 1); return; }
    if (mn_cur == 7) { if (mn_t & 16) { spr_hide(MN_S_ARW); spr_hide(MN_S_ARW + 1); return; } }
    spr(MN_S_ARW, 22, 54, MN_T_ARWL, a, 0);
    spr(MN_S_ARW + 1, 82, 54, MN_T_ARWR, a, 0);
}

/* so o mini-icone escolhido sobe e desce (o resto dos sprites so muda quando o cursor anda) */
void mn_bob(void)
{
    u16 y, p;
    mn_corners();
    if (mn_cur >= 6) return;
    if (!mn_has(mn_cur)) return;
    y = ((MN_LIST_R + mn_cur * 2) << 3) - (bob[(mn_t >> 2) & 7] >> 1);
    p = chr ? 4 : of_spal[mn_cur];
    spr(MN_S_MINI + mn_cur, 106, y, MN_T_MINI + mn_cur * 2, 0x30 | (p << 1), 0);
}

/* quadro parado do Dante na capsula (6 linhas de 6 tiles = 48x48) */
void mn_dante_dma(void)
{
    u16 r, k;
    u8 *s;
    k = (mn_cur < 6) ? mn_cur : (mn_ingame ? outfit : sel_outfit);
    if (!(outfit_unlocked & (1 << k))) k = 0;
    s = mn_dsrc(k);
    for (r = 0; r < 6; r++) dmaCopyVram(s + r * 192, r << 8, 192);
}

/* paletas OBJ: as do menu de hoje; no pos-jogo a 1 e a 2 viram a da mae e a do pai */
void mn_objpal(void)
{
    dmaCopyCGram((u8 *)&obj_pal, 128, 32);
    if (chr == 1) dmaCopyCGram((u8 *)&mae_ppal, 144, 32);
    else dmaCopyCGram((u8 *)&tr_pal, 144, 32);
    if (chr == 2) dmaCopyCGram((u8 *)&pai_ppal, 160, 32);
    else dmaCopyCGram((u8 *)&pi_pal, 160, 32);
    dmaCopyCGram((u8 *)&obj_pal + 96, 176, 32);
    dmaCopyCGram((u8 *)&ltr_dim, 192, 32);
    dmaCopyCGram((u8 *)&mm_pal, 208, 32);
    dmaCopyCGram((u8 *)&db_pal, 224, 32);
    dmaCopyCGram((u8 *)&ch_pal, 240, 32);
}

/* um pedaco de n linhas da tabela da janela (no maximo 127 por entrada) */
u16 mn_seg(u16 k, u16 n, u16 l, u16 r)
{
    u16 c;
    while (n) {
        c = n;
        if (c > 127) c = 127;
        mn_hwin[k] = c; mn_hwin[k + 1] = l; mn_hwin[k + 2] = r;
        k += 3;
        n -= c;
    }
    return k;
}

/* janela = faixa de h linhas no meio da tela (abrir e fechar); h >= 200 = o painel inteiro (tabela da ROM) */
void mn_band(u16 h)
{
    u16 k, top;
    if (h >= 200) { hdmaSet((u8 *)&menu_hwin, 4, 0x2601); return; }
    top = 112 - (h >> 1);
    k = mn_seg(0, top + 1, 255, 0);              /* +1: a linha 0 do PPU fica escondida */
    k = mn_seg(k, h, MN_PX0, MN_PX1);
    k = mn_seg(k, 224 - top - h, 255, 0);
    mn_hwin[k] = 0;
    hdmaSet((u8 *)mn_hwin, 4, 0x2601);
}

u16 mn_gseg(u16 k, u16 n, u16 x)
{
    u16 c;
    while (n) {
        c = n;
        if (c > 127) c = 127;
        mn_hglt[mn_gb][k] = c; mn_hglt[mn_gb][k + 1] = x & 255; mn_hglt[mn_gb][k + 2] = (x >> 8) & 3;
        k += 3;
        n -= c;
    }
    return k;
}

/* glitch: duas faixas do cenario escorregam para os lados */
void mn_glitch(u16 f)
{
    u16 k, a, b;
    a = 24 + ((f * 53) & 63);
    b = a + 50 + ((f * 29) & 63);
    k = mn_gseg(0, a, cam_x);
    k = mn_gseg(k, 3 + (f & 1), cam_x + 12 + (f & 3) * 4);
    k = mn_gseg(k, b - a - 3 - (f & 1), cam_x);
    k = mn_gseg(k, 2, cam_x - 16);
    k = mn_gseg(k, 225 - b - 2, cam_x);
    mn_hglt[mn_gb][k] = 0;
    hdmaSet((u8 *)mn_hglt[mn_gb], 6, 0x0D02);     /* vale a partir do proximo quadro */
    mn_gb ^= 1;
}

/* janela + soma de cor do menu (o BG1 e o fundo escurecem; o painel nao) */
void mn_win_on(void)
{
    REG_W12SEL = 0x32;                           /* BG1 (bits 0-3): some dentro da janela 1; BG2 (bits 4-7): so dentro */
    *(vuint8 *)0x2124 = 0x03;                    /* BG3: so dentro */
    *(vuint8 *)0x2125 = 0x03;                    /* OBJ: so dentro */
    *(vuint8 *)0x212A = 0; *(vuint8 *)0x212B = 0;
    REG_TMW = 0x17;
    *(vuint8 *)0x212F = 0;
    REG_CGWSEL = 0;
    REG_CGADSUB = mn_ingame ? 0xE1 : 0xE0;       /* subtrai a cor fixa e divide por 2: BG1 (+ fundo) */
    REG_COLDATA = 0x80;                          /* azul da cor fixa = 0; R e G vem do HDMA linha a linha */
    hdmaSet((u8 *)&menu_hcol, 5, 0x3202);
}

void mn_win_off(void)
{
    REG_HDMAEN = 0;
    REG_TMW = 0;
    REG_W12SEL = 0;
    *(vuint8 *)0x2124 = 0;
    *(vuint8 *)0x2125 = 0;
    REG_CGADSUB = 0;
    REG_COLDATA = 0xE0;
}

/* troca os ponteiros do BG2/BG3 para o menu */
void mn_bgptr(void)
{
    bgSetGfxPtr(1, MN_VKIT);
    bgSetMapPtr(1, MN_VMAP2, SC_32x32);
    bgSetGfxPtr(2, 0x0000);
    bgSetMapPtr(2, MN_VMAP3, SC_32x32);
    bgSetScroll(1, 0, SCROLL_Y);
    bgSetScroll(2, 0, SCROLL_Y);
}

/* depois do VBlank: manda o que mudou (uma coisa grande por quadro) */
void mn_flush(void)
{
    u16 c;
    if (mn_dirty & 8) { mn_objpal(); mn_dirty &= ~8; }
    if (mn_dirty & 4) { mn_dante_dma(); mn_dirty &= ~4; }
    else if (mn_dirty & 1) { dmaCopyVram((u8 *)tmap, MN_VMAP3, 28 * 64); mn_dirty &= ~1; }
    else if (mn_dirty & 2) { dmaCopyVram((u8 *)pmap, MN_VMAP2, 28 * 64); mn_dirty &= ~2; }
    if ((mn_t & 3) == 0) {                       /* o item escolhido pulsa: cor 2 das paletas 5 e 7 */
        c = mn_cyc5[mn_cyc[(mn_t >> 2) & 3]];
        *(vuint8 *)0x2121 = 82; *(vuint8 *)0x2122 = c & 255; *(vuint8 *)0x2122 = c >> 8;
        c = mn_cyc7[mn_cyc[(mn_t >> 2) & 3]];
        *(vuint8 *)0x2121 = 114; *(vuint8 *)0x2122 = c & 255; *(vuint8 *)0x2122 = c >> 8;
    }
}

void mn_frame(void)
{
    u16 c;
    WaitForVBlank();
    mn_flush();
    spcProcess();
    c = padsCurrent(0);
    padn = c & ~mn_pad;
    mn_pad = c;
    mn_t++;
}

/* fontes do menu: icones, fonte, painel (numa tela ja apagada ou em pedacos no VBlank) */
void mn_up_obj(void)
{
    dmaCopyVram((u8 *)&menu_obj, MN_VOBJ, 1024);
    dmaCopyVram((u8 *)&menu_obj + 1024, MN_VOBJ2, 1024);
    dmaCopyVram((u8 *)&menu_obj + 2048, MN_VOBJ3, 1024);
}

void mn_up_faces(void)
{
    u16 r;
    for (r = 0; r < 4; r++) {
        dmaCopyVram((u8 *)&mae_icon + (r << 7), (r * 16 + MN_T_MAE) << 4, 128);
        dmaCopyVram((u8 *)&pai_icon + (r << 7), (r * 16 + MN_T_PAI) << 4, 128);
    }
}

/* abre por cima da fase: glitch e escurece enquanto manda os graficos, depois a janela abre do meio.
   Em cada VBlank o DMA vai primeiro (no maximo ~2 KB) e o resto do trabalho depois. */
void mn_open_live(void)
{
    u16 f, off, n, tot;
    tot = MK_NTILES * 32;
    mn_gb = 0;
    sprites_clear();
    mn_glitch(0);
    WaitForVBlank();                              /* o NMI ja manda a tabela de sprites vazia */
    REG_CGWSEL = 0;
    REG_CGADSUB = 0xA3;                           /* subtrai (sem metade): BG1, BG2 e fundo */
    off = 0;
    for (f = 0; f < 16; f++) {
        if (f) WaitForVBlank();
        REG_HDMAEN = (f < 6) ? 0x40 : 0;          /* HDMA so liga/desliga no VBlank (no meio do quadro le lixo) */
        if (f == 0) { dmaCopyVram((u8 *)&menu_obj, MN_VOBJ, 1024); dmaCopyVram((u8 *)&menu_obj + 1024, MN_VOBJ2, 1024); }
        else if (f == 1) { dmaCopyVram((u8 *)&menu_obj + 2048, MN_VOBJ3, 1024); dmaCopyVram((u8 *)&menu_font, MN_VFONT, SZ_MENU_FONT); }
        else if (f == 2) mn_dante_dma();
        else if (f == 3) { mn_up_faces(); mn_objpal(); }
        else if (off < tot) {
            n = tot - off;
            if (n > 2048) n = 2048;
            dmaCopyVram((u8 *)&menu_kit + off, MN_VKIT + (off >> 1), n);
            off += n;
        }
        REG_COLDATA = 0xE0 | (2 + f);
        if (f < 5) mn_glitch(f + 1);
        if (f == 0) mn_build();
        spcProcess();
        if (f >= 6) { if (off >= tot) break; }
    }
    WaitForVBlank();                              /* janela vazia: o ceu, o HUD e o BG3 somem; o cenario escurece */
    REG_HDMAEN = 0;
    mn_band(0);
    mn_win_on();
    REG_HDMAEN = 0x30;
    dmaCopyCGram((u8 *)&menu_pal, 0, 32);
    dmaCopyCGram((u8 *)&menu_pal + 32, 64, 128);
    dmaCopyVram((u8 *)tmap, MN_VMAP3, 28 * 64);
    mn_bgptr();
    bgSetScroll(0, cam_x, SCROLL_Y);
    WaitForVBlank();
    dmaCopyVram((u8 *)pmap, MN_VMAP2, 28 * 64);
    mn_dirty = 1 | 2;                             /* manda os dois mapas de novo (por garantia) */
    mn_sprites();
    for (f = 1; f <= 5; f++) {
        WaitForVBlank();
        mn_flush();
        mn_band(f * 36);
        spcProcess();
    }
    WaitForVBlank();
    mn_band(224);
}

/* abre no mapa: a tela ja esta apagada, manda tudo de uma vez */
void mn_open_cold(void)
{
    setScreenOff();
    sprites_clear();
    oamInitGfxAttr(0x0000, OBJ_SIZE16_L32);
    mn_up_obj();
    mn_dante_dma();
    dmaCopyVram((u8 *)&menu_font, MN_VFONT, SZ_MENU_FONT);
    mn_up_faces();
    dmaCopyVram((u8 *)&menu_kit, MN_VKIT, MK_NTILES * 32);
    dmaCopyVram((u8 *)tmap, MN_VMAP3, 28 * 64);
    dmaCopyVram((u8 *)pmap, MN_VMAP2, 28 * 64);
    mn_objpal();
    dmaCopyCGram((u8 *)&menu_pal, 0, 32);
    dmaCopyCGram((u8 *)&menu_pal + 32, 64, 128);
    setMode(BG_MODE1, BG3_MODE1_PRIORITY_HIGH);
    bgSetDisable(0);
    bgSetEnable(1);
    bgSetEnable(2);
    mn_bgptr();
    mn_win_on();
    mn_band(224);
    REG_HDMAEN = 0x30;
    mn_dirty = 0;
    mn_sprites();
    setFadeEffect(FADE_IN);
}

void mn_close(void)
{
    u16 f;
    if (mn_ingame) {
        for (f = 5; f > 0; f--) {
            WaitForVBlank();
            spcProcess();
            mn_band((f - 1) * 36);
        }
        WaitForVBlank();
        sprites_clear();
        mn_win_off();
    } else {
        setFadeEffect(FADE_OUT);
        mn_win_off();
        sprites_clear();
        bgSetEnable(0);
    }
}

/* menu do oDantz: roupas (A veste), poderes, letras, coracoes, codigo, VOLTAR AO MAPA (fase ja vencida)
   e, depois de zerar, quem joga. Devolve 0 = nada, 1 = voltar ao mapa, 2 + n = vestiu a roupa n. */
u16 menu_run(u16 ingame)
{
    u16 ret, old, ch;
    mn_ingame = ingame;
    mn_cj = fin_done;
    mn_back = 0;
    if (ingame) { if (beaten & stage_bit()) mn_back = 1; }
    mn_cur = ingame ? outfit : sel_outfit;
    if (mn_cj) { if (chr) mn_cur = 7; }
    mn_t = 0;
    mn_dirty = 0;
    vbl_on = 0;
    if (ingame) mn_open_live();                  /* monta os mapas durante o glitch */
    else { mn_build(); mn_open_cold(); }
    ret = 0;
    padn = 0;                                    /* o START que abriu o menu nao conta */
    mn_pad = padsCurrent(0);
    while (1) {
        old = mn_cur;
        ch = 0;
        if (mn_cur < 6) {
            if (padn & (KEY_UP | KEY_LEFT)) {
                if (mn_cur > 0) mn_cur--;
                else if (mn_back) mn_cur = 6;
                else if (mn_cj) mn_cur = 7;
            }
            if (padn & (KEY_DOWN | KEY_RIGHT)) { if (mn_cur < 5) mn_cur++; }
        } else if (mn_cur == 6) {
            if (padn & KEY_DOWN) {
                if (chr) mn_cur = 7;
                else mn_cur = ingame ? outfit : sel_outfit;
            }
            if (padn & (KEY_UP | KEY_LEFT)) { if (mn_cj) mn_cur = 7; }
        } else {                                  /* capsula do pos-jogo: oDantz, a mae ou o pai */
            if (padn & (KEY_LEFT | KEY_RIGHT)) {
                if (padn & KEY_RIGHT) chr = (chr == 2) ? 0 : chr + 1;
                else chr = chr ? chr - 1 : 2;
                if (chr) sel_outfit = 0;
                unlocks_apply();
                ch = 1;
                sfx(SFX_BIPE);
            }
            if (padn & KEY_DOWN) {
                if (!chr) mn_cur = ingame ? outfit : sel_outfit;
                else if (mn_back) mn_cur = 6;
            }
            if (padn & KEY_UP) { if (mn_back) mn_cur = 6; }
        }
        if (mn_cur != old) {
            sfx(SFX_BIPE);
            if (old < 6) { mn_hl(old, 0); mn_bar(old); }
            if (mn_cur < 6) { mn_hl(mn_cur, 1); mn_bar(mn_cur); mn_dirty |= 4; }
            mn_texts();
        }
        if (ch) {
            mn_build();
            mn_dirty |= 1 | 2 | 4 | 8;
        }
        if (mn_cur != old) mn_sprites();
        else if (ch) mn_sprites();
        else if ((mn_t & 3) == 0) mn_bob();
        if (padn & KEY_B) break;
        if (padn & (KEY_A | KEY_START)) {        /* START tambem confirma */
            if (mn_cur == 6) { ret = 1; break; }
            if (mn_cur == 7) break;
            if (outfit_unlocked & (1 << mn_cur)) { ret = 2 + mn_cur; sel_outfit = mn_cur; break; }
            sfx(SFX_DANO);
        }
        mn_frame();
    }
    sfx(SFX_OK);
    mn_close();
    return ret;
}

/* ---------------------------------------------------- creditos (depois do Sahur)
   fundo: o cofre "Macarrao do Terraqueo". No meio, o glitch do "SOCORRO" (o oValtz pedindo ajuda). */
static const char *cred_txt[] = {"ODANTZ RECUPEROU SEU MACARR~O!", "", "HER|I: ODANTZ", "IDEIA E ARTE: OVALTZ", "C|DIGO: CLAUDE",
                                 "", "OBRIGADO POR JOGAR!"};

void cred_wait(u16 n)
{
    while (n--) tm_frame();
}

/* tem todos os itens: 5 baus, 5 coracoes e as 6 letras */
u16 all_items(void)
{
    if ((abil & 0x1F) != 0x1F) return 0;
    if ((hearts & 0x1F) != 0x1F) return 0;
    if ((letters & 0x3F) != 0x3F) return 0;
    return 1;
}

/* fase final aberta: venceu o Sahur com todos os itens e ainda nao venceu a matrix */
u16 fin_open(void)
{
    if (!(beaten & 4)) return 0;
    if (fin_done) return 0;
    return all_items();
}

/* o pai sumiu: venceu o Sahur e ainda nao venceu a fase final */
u16 dad_gone(void)
{
    if (!(beaten & 4)) return 0;
    if (fin_done) return 0;
    return 1;
}

void pic_talk(u8 *a, u8 *b, u8 *pal, const char *l1, const char *l2, u16 n)
{
    pic_load(a, b, pal, CAP_NONE);
    tm_clear();
    if (l2) { tm_text(25, -1, l1); tm_text(27, -1, l2); }
    else tm_text(26, -1, l1);
    tm_flush();
    setFadeEffect(FADE_IN);
    while (n--) {
        tm_frame();
        if (padn & (KEY_A | KEY_START)) break;
    }
    sfx(SFX_BIPE);
    setFadeEffect(FADE_OUT);
}


/* fala em cima de uma imagem (Mode 3): a mesma caixa com retrato da fase 1, embaixo da tela.
   BG2 4bpp: moldura nos tiles 64+, texto 80+, retrato 192+ (paleta 1 = cores 16-31, a imagem nao usa) */
#define PB_BOX  64
#define PB_PAGE 80
#define PB_PORT 192
#define PB_ROW  21
void pb_tiles(u16 k, u16 part)
{
    u16 pp;
    pp = sayp_port[k];
    if (part == 0) dmaCopyVram((u8 *)&say_pages4 + k * 3360, 0x7000 + (PB_PAGE << 4), 1680);
    else if (part == 1) dmaCopyVram((u8 *)&say_pages4 + k * 3360 + 1680, 0x7000 + (PB_PAGE << 4) + 840, 1680);
    else {
        dmaCopyVram((u8 *)&portraits + (pp << 10) + (pp << 7), 0x7000 + (PB_PORT << 4), 1152);
        dmaCopyCGram((u8 *)&port_pal + (pp << 5), 16, 32);
    }
}

void pb_map(void)
{
    u16 r, c, *m;
    m = tmap + (PB_ROW << 5);
    m[1] = 0x2000 | (PB_BOX + 5);
    for (c = 2; c < 7; c++) m[c] = 0x2000 | (PB_BOX + 1);
    m[7] = 0x2000 | (PB_BOX + 6);
    m[8] = 0x2000 | (PB_BOX + 5);
    for (c = 9; c < 30; c++) m[c] = 0x2000 | (PB_BOX + 1);
    m[30] = 0x2000 | (PB_BOX + 6);
    for (r = 0; r < 5; r++) {
        m = tmap + ((PB_ROW + 1 + r) << 5);
        m[1] = 0x2000 | (PB_BOX + 3);
        for (c = 0; c < 5; c++) m[2 + c] = 0x2400 | (PB_PORT + r * 6 + c);
        m[7] = 0x2000 | (PB_BOX + 4);
        m[8] = 0x2000 | (PB_BOX + 3);
        for (c = 0; c < 21; c++) m[9 + c] = 0x2000 | (PB_PAGE + r * 21 + c);
        m[30] = 0x2000 | (PB_BOX + 4);
    }
    m = tmap + ((PB_ROW + 6) << 5);
    m[1] = 0x2000 | (PB_BOX + 7);
    for (c = 2; c < 7; c++) m[c] = 0x2000 | (PB_BOX + 2);
    m[7] = 0x2000 | (PB_BOX + 8);
    m[8] = 0x2000 | (PB_BOX + 7);
    for (c = 9; c < 30; c++) m[c] = 0x2000 | (PB_BOX + 2);
    m[30] = 0x2000 | (PB_BOX + 8);
    tm_dirty = 1;
}

/* carrega a imagem com a caixa; as paginas k .. k+n-1 (n = 0: so prepara, quem chama segue) */
void pic_say_load(u8 *a, u8 *b, u8 *pal, u16 k)
{
    pic_load(a, b, pal, CAP_NONE);
    dmaCopyVram(&dlg_box4, 0x7000 + (PB_BOX << 4), 320);
    pb_tiles(k, 0); pb_tiles(k, 1); pb_tiles(k, 2);
    *(vuint8 *)0x2121 = 2;                         /* cores 2 e 3: azul da caixa e ciano do nome */
    *(vuint8 *)0x2122 = 0x41; *(vuint8 *)0x2122 = 0x18;
    *(vuint8 *)0x2122 = 0x48; *(vuint8 *)0x2122 = 0x77;
    tm_clear();
    pb_map();
    tm_flush();
}

void pic_say_run(u16 k, u16 n, u16 auto_t)
{
    u16 t, i;
    t = 0;
    while (1) {
        tm_frame();
        t++;
        if (t > 30 && (t & 15) == 0) {
            tmap[((PB_ROW + 6) << 5) + 28] = 0x2000 | (PB_BOX + ((t & 16) ? 9 : 2));
            tm_dirty = 1;
        }
        if ((t > 40 && (padn & (KEY_A | KEY_B | KEY_Y | KEY_START))) || (auto_t && t >= auto_t)) {
            n--;
            if (n == 0) break;
            k++;
            for (i = 0; i < 3; i++) { WaitForVBlank(); pb_tiles(k, i); spcProcess(); }
            sfx(SFX_BIPE);
            t = 0;
        }
    }
    sfx(SFX_BIPE);
}

void pic_say(u8 *a, u8 *b, u8 *pal, u16 k, u16 n)
{
    pic_say_load(a, b, pal, k);
    setFadeEffect(FADE_IN);
    pic_say_run(k, n, 0);
    setFadeEffect(FADE_OUT);
}

/* final padrao: o Dante chega em casa, a mae esta, o pai nao */
void home_run(void)
{
    pic_talk(&pic_casa_a, &pic_casa_b, &pic_casa_pal, "DE VOLTA PARA CASA...", 0, 240);
    pic_say(&pic_cozinha_a, &pic_cozinha_b, &pic_cozinha_pal, SAYP_HOME1, 3);
}

/* creditos com todos os itens: a mensagem do pai sequestrado, abre a fase final */
void dad_message(void)
{
    u16 k;
    pic_load(&pic_sequestro_a, &pic_sequestro_b, &pic_sequestro_pal, CAP_NONE);
    tm_clear();
    tm_flush();
    setFadeEffect(FADE_IN);
    for (k = 0; k < 8; k++) {
        *(vuint8 *)0x2106 = (k & 1) ? 0x00 : 0xF3;
        sfx(SFX_RAIO);
        cred_wait(10);
    }
    *(vuint8 *)0x2106 = 0x00;
    setFadeEffect(FADE_OUT);
    pic_say_load(&pic_sequestro_a, &pic_sequestro_b, &pic_sequestro_pal, SAYP_DAD1);
    setFadeEffect(FADE_IN);
    pic_say_run(SAYP_DAD1, 2, 0);
    tm_clear();
    for (k = 0; k < 40; k++) {                 /* chiado: a gravacao corta */
        *(vuint8 *)0x2106 = (k & 1) ? 0xF3 : 0x73;
        *(vuint8 *)0x2100 = (k & 2) ? 0x0F : 0x05;
        if ((k & 3) == 0) sfx(SFX_RAIO);
        cred_wait(3);
    }
    *(vuint8 *)0x2106 = 0x00;
    *(vuint8 *)0x2100 = 0x0F;
    tm_clear(); tm_flush();
    setFadeEffect(FADE_OUT);
}

/* o sequestro: na arena do Espaco, o pai chega onde o Sahur caiu e a sombra o leva */
void kidnap_scene(void)
{
    kid_mode = 1;
    stage_select_data(AREA_EARENA);
    checkpoint = 2; area_keep = 0; spawn_x = 0;
    p_lives = START_LIVES; p_max = hp_full();
    stage_run();
    kid_mode = 0;
    checkpoint = 0;
}

/* pos-jogo: quem vai jogar (oDantz, a mae ou o pai) */
void chr_menu(void)
{
    u16 k, r, cur, t;
    u8 *src;
    static const char *const nm[3] = {"ODANTZ", "A M~E", "O PAI - OVALTZ"};
    setScreenOff();
    vbl_on = 0;
    sprites_clear();
    bgSetDisable(0);
    for (k = 0; k < 3; k++) {
        for (r = 0; r < 4; r++) {
            if (k == 0) src = (u8 *)&obj + (((8 + r) * 16 + 12) << 5);
            else if (k == 1) src = (u8 *)&mae_icon + (r << 7);
            else src = (u8 *)&pai_icon + (r << 7);
            dmaCopyVram(src, 0x6000 + ((r * 16 + k * 4) << 4), 128);
        }
    }
    dmaCopyCGram((u8 *)&obj_pal, 128, 32);
    dmaCopyCGram((u8 *)&mae_ppal, 144, 32);
    dmaCopyCGram((u8 *)&pai_ppal, 160, 32);
    *(vuint8 *)0x2121 = 0; *(vuint8 *)0x2122 = 0; *(vuint8 *)0x2122 = 0;
    tm_clear();
    tm_text(4, -1, "QUEM VAI JOGAR?");
    tm_text(24, -1, "A ESCOLHE - B VOLTA");
    tm_text(26, -1, "OS PAIS J$ T^M TODOS OS PODERES");
    tm_flush();
    cur = chr;
    t = 0;
    r = 1;
    setFadeEffect(FADE_IN);
    while (1) {
        if (r) { tm_row_clear(16); tm_text(16, -1, nm[cur]); r = 0; }
        for (k = 0; k < 3; k++) spr(k, 56 + k * 56, (k == cur) ? 78 - bob[(t >> 2) & 7] : 80, k << 2, 0x30 | (k << 1), 1);
        tm_frame();
        t++;
        if (padn & KEY_LEFT) { cur = cur ? cur - 1 : 2; r = 1; sfx(SFX_BIPE); }
        if (padn & KEY_RIGHT) { cur = (cur == 2) ? 0 : cur + 1; r = 1; sfx(SFX_BIPE); }
        if (padn & KEY_B) break;
        if (padn & (KEY_A | KEY_START)) { chr = cur; if (chr) sel_outfit = 0; unlocks_apply(); break; }
    }
    sfx(SFX_OK);
    setFadeEffect(FADE_OUT);
    sprites_clear();
    bgSetEnable(0);
}

/* final verdadeiro: o resgate, os creditos com o texto do papai e o jantar */
static const char *const fin_txt[10] = {
    "ESSE JOGO FIZ PARA MEU FILHO", "SE DIVERTIR E ACABEI ME", "DIVERTINDO CONSTRUINDO ELE.",
    "FIZ COM MUITO CARINHO E", "ESPERO QUE VOC^ TENHA", "CURTIDO ENQUANTO JOGAVA ELE.",
    "AGRADE{O A VOC^ TER CHEGO", "AT` AQUI!", "E QUEM SABE AT` UM FUTURO", "JOGO, NOS VEMOS POR A#!"};

void ending_run(void)
{
    u16 i;
    music_play(MOD_CIDADE);
    pic_say(&pic_abraco_a, &pic_abraco_b, &pic_abraco_pal, SAYP_END1, 3);
#ifdef MOD_CREDITOS
    music_play(MOD_CREDITOS);
#endif
    pic_load(&pic_abraco_a, &pic_abraco_b, &pic_abraco_pal, CAP_NONE);
    sprites_clear();
    dim_bg1(1);
    tm_clear();
    tm_flush();
    setFadeEffect(FADE_IN);
    tm_text(4, -1, "OHEROZ");
    cred_wait(60);
    for (i = 0; i < 10; i++) {
        tm_text(8 + i * 2, -1, fin_txt[i]);
        cred_wait(70);
    }
    cred_wait(150);
    tm_clear();
    tm_text(11, -1, "OHEROZ");
    tm_text(14, -1, "FEITO PELO PAPAI");
    tm_text(16, -1, "PARA O DANTE");
    cred_wait(180);
    setFadeEffect(FADE_OUT);
    dim_bg1(0);
#ifdef MOD_JANTAR
    music_play(MOD_JANTAR);
#endif
    pic_talk(&pic_jantar_a, &pic_jantar_b, &pic_jantar_pal, "E O MACARR~O FICOU", "AINDA MAIS GOSTOSO...", 600);
    pic_load(&pic_jantar_a, &pic_jantar_b, &pic_jantar_pal, CAP_NONE);
    tm_clear();
    tm_text(26, -1, "FIM!");
    tm_flush();
    setFadeEffect(FADE_IN);
    while (1) {
        tm_frame();
        if (padn & (KEY_A | KEY_B | KEY_START)) break;
    }
    sfx(SFX_OK);
    setFadeEffect(FADE_OUT);
}

void credits_run(void)
{
    u16 i, k;
    pic_load(&pic_cofre_a, &pic_cofre_b, &pic_cofre_pal, CAP_NONE);
    sprites_clear();
    dim_bg1(1);
    tm_clear();
    tm_flush();
    setFadeEffect(FADE_IN);
    tm_text(9, -1, "OHEROZ");
    cred_wait(45);
    for (i = 0; i < 7; i++) {
        tm_text(12 + i * 2, -1, cred_txt[i]);   /* uma linha vazia entre cada nome */
        cred_wait(30);
        if (i == 3 && 0) {
            *(vuint8 *)0x2106 = 0x00;
            dim_bg1(0);
            dad_message();
            return;
        }
        if (i == 3 && 0) {                   /* (o glitch SOCORRO saiu: o sequestro agora vem depois) */
            for (k = 0; k < 6; k++) {
                *(vuint8 *)0x2106 = 0xF3;        /* mosaico forte em BG1 e BG2 */
                tm_row_clear(22);
                tm_text(22, -1, "S O C O R R O");
                sfx(SFX_RAIO);
                cred_wait(6 + (k & 1) * 10);
                *(vuint8 *)0x2106 = 0x00;
                tm_row_clear(22);
                cred_wait(8);
            }
        }
    }
    cred_wait(150);                          /* 2,5 s depois do texto todo, sem o FIM: a historia continua em casa */
    dim_bg1(0);
    setFadeEffect(FADE_OUT);
}

u16 select_run(void)
{
    u16 t, msg, dirty;
    const short *r;
    pic_load(&pic_sel_a, &pic_sel_b, &pic_sel_pal, CAP_NONE);
    dmaCopyVram(&sel_obj, 0x6000, SZ_SEL_OBJ);
    dmaCopyCGram(&sel_pal, 240, 32);
    oamInitGfxAttr(0x6000, OBJ_SIZE16_L32);
    sprites_clear();
    if (fin_unl) spr(0, 112, 98, 0, 0x30 | (7 << 1), 1);   /* meio do mapa: quadro da matrix rachada (fase final liberada) */
    if ((beaten & 0x3B) != 0x3B) {                      /* Espaco: cadeado ate vencer os 5 */
        r = sel_rect + 8;
        spr(5, ((r[0] + r[2]) >> 1) - 8, ((r[1] + r[3]) >> 1) - 8, 6, 0x30 | (7 << 1), 0);
    }
    for (t = 0; t < 6; t++) {                           /* X vermelho em cima das fases ja vencidas (bit = indice do quadro) */
        if (beaten & (1 << t)) {
            r = sel_rect + (t << 2);
            spr(10 + t, ((r[0] + r[2]) >> 1) - 16, ((r[1] + r[3]) >> 1) - 16, 8, 0x30 | (7 << 1), 1);
        }
    }
    sel_i = fin_unl ? 6 : 0;                            /* o meio so existe com a fase final liberada */
    sel_cursor(0);
    line_prep(0, TXT_SEL);
    line_prep(1, CAP_NONE);
    dirty = 3;
    t = 0;
    msg = 0;
    setFadeEffect(FADE_IN);
    while (1) {
        WaitForVBlank();
        spcProcess();
        if (dirty & 1) {
            dmaCopyVram((u8 *)linebuf[0], 0x6800 + 1 * 32, 64);
            dirty &= ~1;
        } else if (dirty & 2) {
            dmaCopyVram((u8 *)linebuf[1], 0x6800 + 26 * 32, 64);
            dirty &= ~2;
        } else if (dirty & 4) {
            dmaCopyVram((u8 *)linebuf[0], 0x6800 + 27 * 32, 64);
            dirty &= ~4;
        }
        if (dirty) continue;
        padn = padsDown(0);
        t++;
        sel_cursor(t);
        if (msg) {
            msg--;
            if (msg == 0) { line_prep(0, CAP_NONE); dirty = 4; }
        }
        if (padn & (KEY_LEFT | KEY_RIGHT | KEY_UP | KEY_DOWN)) {
            if (padn & KEY_LEFT) { if (sel_i == 6) sel_i = 3; else if ((sel_i % 3) != 0) sel_i--; }
            else if (padn & KEY_RIGHT) { if (sel_i == 6) sel_i = 5; else if ((sel_i % 3) != 2) sel_i++; }
            else if (padn & KEY_UP) { if (sel_i == 6) sel_i = 1; else if (sel_i == 4) sel_i = fin_unl ? 6 : 1; else if (sel_i >= 3) sel_i -= 3; }
            else if (padn & KEY_DOWN) { if (sel_i == 6) sel_i = 4; else if (sel_i == 1) sel_i = fin_unl ? 6 : 4; else if (sel_i < 3) sel_i += 3; }
            sfx(SFX_BIPE);
            line_prep(1, sel_name[sel_i]);
            line_prep(0, CAP_NONE);
            dirty = 6;
            msg = 0;
            t = 0;
        } else if (t == 2 && msg == 0) {
            line_prep(1, sel_name[sel_i]);
            line_prep(0, CAP_NONE);
            dirty = 6;
        }
        if (padn & KEY_START) {                /* START: menu do oDantz (roupas, letras, codigo, quem joga) */
            sfx(SFX_OK);
            setFadeEffect(FADE_OUT);
            return 7;
        }
        if (padn & (KEY_A | KEY_B | KEY_Y)) {
            if (sel_i == 6) {                  /* quadro da matrix: fase final */
                sfx(SFX_OK);
                setFadeEffect(FADE_OUT);
                return 8;
            }
            if (sel_i == 2 && (beaten & 0x3B) != 0x3B) {
                line_prep(0, TXT_LOCK);
                sfx(SFX_DANO);
            } else if (1) {
                sfx(SFX_OK);                   /* Escola, Praia, Espaco, Parque, Shopping ou Minecraft */
                setFadeEffect(FADE_OUT);
                return sel_i;
            } else {
                line_prep(0, TXT_SOON);       /* fases 3 a 6 ainda nao existem */
                sfx(SFX_OK);
            }
            dirty = 4;
            msg = 120;
        }
    }
    return sel_i;
}

int main(void)
{
    u16 j;
    vbl_on = 0;
    vz_half = 0;
    sel_i = 0;
    beaten = 0;
    aura_unlocked = 0;
    area_keep = 0;
    pow_o[0] = POW_MAX; pow_o[1] = POW_MAX; pow_o[2] = POW_MAX; pow_o[3] = POW_MAX; pow_o[4] = POW_MAX; pow_o[5] = POW_MAX; p_wet = 0; tap_t = 0; tap_d = 0;
    airdash_unlocked = 0; say_req = 0; head_src = 0; tn_alt = 0; et_hc = 0; et_spc = 0; rng = 1; spawn_x = 0; ret_area = 0; etpal_pend = 0; et_half = 0; end_credits = 0; p_str = 0; s_one = 0; s_bgfix = 0;
    award_src = (u8 *)&award67;
    for (j = 0; j < 64; j++) msgbuf[j] = 0;
    in_room = 0;
    letters = 0;
    intro_on = 0; intro_seen = 1; ufo_lamen = 1; intro_f = 0; ssj_t = 0; sh_on = 0; sh_f = 0xFF; kid_st = 0; fin_done = 0; chr = 0; st_safe = 0; fin_unl = 0; kid_mode = 0; kid_req = 0; win_say = 0; dead_ko = 0; ph_seen = 0; fin_hi = 0; say_rn = 0; safe_x = 0; fin_on = 0; b96 = 0; fin_end = 0; sh_spr = S_SHIP; mom_on = 0; mom_st = 0; mom_cur = 0xFF;
    djump_unlocked = 0; p_dj = 0; wjump_unlocked = 0; p_wj = 0; s_auto = 0;
    cfg_sfx = 1; cfg_mus = 1; cfg_ctrl = 0;
    for (j = 0; j < HUD_COL_N; j++) hud_zero[j] = DLG_BLANK;   /* tile vazio da caixa (0x1800), nao o 0 */
    aura_vis = 0; aura_ld = 0xFFFF; aura_want = 0xFFFF; aura_pend = 0; aura_src = 0;
    say_on = 0; vir_cp = 0; dlg_pend = 0; dlg_arrow = 0; msg_pending = 0; vbl_turn = 0; bar_pending = 0; tn_round = 0;   /* a RAM nao comeca zerada: sem isso o HUD nao aparece entrando pelo CODIGO */
    big_unlocked = 0;
    outfit_unlocked = 1;
    abil = 0; hearts = 0; pound_unlocked = 0; sel_outfit = 0;
    cat_i = 0;
    cur_stage = 1;
    stage_select_data(1);
    spcBoot();                             /* som: SNESMOD (demora um pouquinho) */
    spcSetBank(&SOUNDBANK__3);
    spcSetBank(&SOUNDBANK__2);
    spcSetBank(&SOUNDBANK__1);
    spcSetBank(&SOUNDBANK__0);
    cur_mod = 0xFF;
    music_play(MOD_CIDADE);                /* cidade: titulo, menus e fase 1 */
    nmiSet(vbl_game);
    while (1) {
        title_run();
        if (!title_sel) {
            intro_seen = 0;                /* a abertura agora e dentro da fase 1 */
            chr = 0;
            play_stage(1);
            music_play(MOD_CIDADE);
            if (!stage_done) continue;     /* desistiu no game over: volta ao titulo */
            setFadeEffect(FADE_OUT);
        }
        while (1) {                        /* escolha de fases */
            j = select_run();
            if (j == 0) play_stage(2);     /* Escola */
            else if (j == 1) play_stage(AREA_PRAIA);   /* Praia */
            else if (j == 4) play_stage(AREA_SHOP);    /* Shopping */
            else if (j == 3) play_stage(AREA_PARK);    /* Parque */
            else if (j == 5) play_stage(AREA_MINE);    /* Minecraft */
            else if (j == 2) {                         /* Espaco: depois do Sahur, os creditos */
                end_credits = 0;
                kid_req = 0;
                play_stage(AREA_SPACE);
                if (kid_req) {                         /* porta-retrato depois do Sahur: o sequestro, a mensagem do pai e libera a fase final */
                    kid_req = 0;
                    kidnap_scene();
                    dad_message();
                    fin_unl = 1;
                }
                if (end_credits) {
                    credits_run();
                    if (!fin_done) home_run();   /* em casa o pai nao esta (o sequestro so aparece no porta-retrato) */
                    if (ph_seen && !fin_unl && !fin_done) {   /* (15) ja tinha visto o porta-retrato: sequestro e mensagem direto */
                        if (all_items()) {
                            kidnap_scene();
                            dad_message();
                            fin_unl = 1;
                        }
                    }
                }
            }
            else if (j == 7) menu_run(0);
            else if (j == 9) chr_menu();
            else if (j == 8) {                         /* fase final: a matrix */
                fin_end = 0;
                play_stage(AREA_FIN);
                if (fin_end) { fin_done = 1; ending_run(); }
            }
            music_play(MOD_CIDADE);        /* voltou para a escolha de fases */
        }
    }
    return 0;
}
