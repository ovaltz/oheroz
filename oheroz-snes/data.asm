; GERADO por tools/build_snes.py - nao edite a mao
.include "hdr.asm"

.section ".rodata_g1" superfree
dante_mae: .incbin "gfx/dante_mae.bin"
.ends

.section ".rodata_g2" superfree
dante_mae_x: .incbin "gfx/dante_mae_x.bin"
mae_head: .incbin "gfx/mae_head.bin"
pai_head: .incbin "gfx/pai_head.bin"
mae_chin: .incbin "gfx/mae_chin.bin"
.ends

.section ".rodata_g3" superfree
chr_icons8: .incbin "gfx/chr_icons8.bin"
chr_ipal: .incbin "gfx/chr_ipal.bin"
mae_ppal: .incbin "gfx/mae_ppal.bin"
mae_ghost: .incbin "gfx/mae_ghost.bin"
mae_icon: .incbin "gfx/mae_icon.bin"
mae_face: .incbin "gfx/mae_face.bin"
.ends

.section ".rodata_g4" superfree
dante_pai: .incbin "gfx/dante_pai.bin"
.ends

.section ".rodata_g5" superfree
dante_pai_x: .incbin "gfx/dante_pai_x.bin"
pai_ppal: .incbin "gfx/pai_ppal.bin"
pai_ghost: .incbin "gfx/pai_ghost.bin"
pai_icon: .incbin "gfx/pai_icon.bin"
pai_face: .incbin "gfx/pai_face.bin"
et_2p: .incbin "gfx/et_2p.bin"
.ends

.section ".rodata_g6" superfree
obj2_2p: .incbin "gfx/obj2_2p.bin"
obj_pal_2p: .incbin "gfx/obj_pal_2p.bin"
.ends

.section ".rodata_g7" superfree
et_3p: .incbin "gfx/et_3p.bin"
bl_pal_p: .incbin "gfx/bl_pal_p.bin"
.ends

.section ".rodata_g8" superfree
obj2_3p: .incbin "gfx/obj2_3p.bin"
obj_pal_3p: .incbin "gfx/obj_pal_3p.bin"
et_4p: .incbin "gfx/et_4p.bin"
.ends

.section ".rodata_g9" superfree
obj2_4p: .incbin "gfx/obj2_4p.bin"
obj_pal_4p: .incbin "gfx/obj_pal_4p.bin"
et_5p: .incbin "gfx/et_5p.bin"
.ends

.section ".rodata_g10" superfree
obj2_5p: .incbin "gfx/obj2_5p.bin"
obj_pal_5p: .incbin "gfx/obj_pal_5p.bin"
.ends

.section ".rodata_g11" superfree
et_6p: .incbin "gfx/et_6p.bin"
.ends

.section ".rodata_g12" superfree
obj2_6p: .incbin "gfx/obj2_6p.bin"
obj_pal_6p: .incbin "gfx/obj_pal_6p.bin"
.ends

.section ".rodata_g13" superfree
et_7ap: .incbin "gfx/et_7ap.bin"
.ends

.section ".rodata_g14" superfree
et_7bp: .incbin "gfx/et_7bp.bin"
s7_pal_bp: .incbin "gfx/s7_pal_bp.bin"
obj2_7p: .incbin "gfx/obj2_7p.bin"
obj_pal_7p: .incbin "gfx/obj_pal_7p.bin"
.ends

.section ".rodata_g15" superfree
et_8v: .incbin "gfx/et_8v.bin"
.ends

.section ".rodata_g16" superfree
et_8xa: .incbin "gfx/et_8xa.bin"
.ends

.section ".rodata_g17" superfree
et_8xb: .incbin "gfx/et_8xb.bin"
vx_pal_b: .incbin "gfx/vx_pal_b.bin"
.ends

.section ".rodata_g18" superfree
mae_fx: .incbin "gfx/mae_fx.bin"
mae_pal: .incbin "gfx/mae_pal.bin"
obj2_8: .incbin "gfx/obj2_8.bin"
obj_pal_8: .incbin "gfx/obj_pal_8.bin"
vx_pal_a: .incbin "gfx/vx_pal_a.bin"
.ends

.section ".rodata_g19" superfree
et_7a: .incbin "gfx/et_7a.bin"
.ends

.section ".rodata_g20" superfree
et_7b: .incbin "gfx/et_7b.bin"
s7_pal_b: .incbin "gfx/s7_pal_b.bin"
obj2_7: .incbin "gfx/obj2_7.bin"
.ends

.section ".rodata_g21" superfree
obj2_7q: .incbin "gfx/obj2_7q.bin"
obj2_7l: .incbin "gfx/obj2_7l.bin"
obj_pal_7: .incbin "gfx/obj_pal_7.bin"
award_lamen: .incbin "gfx/award_lamen.bin"
obj2_6b: .incbin "gfx/obj2_6b.bin"
obj_pal_6b: .incbin "gfx/obj_pal_6b.bin"
award_heart: .incbin "gfx/award_heart.bin"
ch_hammer: .incbin "gfx/ch_hammer.bin"
.ends

.section ".rodata_g22" superfree
dante_ch: .incbin "gfx/dante_ch.bin"
.ends

.section ".rodata_g23" superfree
dante_ch_x: .incbin "gfx/dante_ch_x.bin"
ch_pal: .incbin "gfx/ch_pal.bin"
ch_ghost: .incbin "gfx/ch_ghost.bin"
ch_icon: .incbin "gfx/ch_icon.bin"
icon_q16: .incbin "gfx/icon_q16.bin"
.ends

.section ".rodata_g24" superfree
et_6: .incbin "gfx/et_6.bin"
.ends

.section ".rodata_g25" superfree
obj2_6: .incbin "gfx/obj2_6.bin"
obj_pal_6: .incbin "gfx/obj_pal_6.bin"
tk_fx: .incbin "gfx/tk_fx.bin"
.ends

.section ".rodata_g26" superfree
dante_db: .incbin "gfx/dante_db.bin"
.ends

.section ".rodata_g27" superfree
dante_db_x: .incbin "gfx/dante_db_x.bin"
.ends

.section ".rodata_g28" superfree
dante_ssj: .incbin "gfx/dante_ssj.bin"
.ends

.section ".rodata_g29" superfree
dante_ssj_x: .incbin "gfx/dante_ssj_x.bin"
ssj_pal: .incbin "gfx/ssj_pal.bin"
gold_epal: .incbin "gfx/gold_epal.bin"
ssj_icon: .incbin "gfx/ssj_icon.bin"
valtz_k: .incbin "gfx/valtz_k.bin"
.ends

.section ".rodata_g30" superfree
sombra_fx: .incbin "gfx/sombra_fx.bin"
sombra_pal: .incbin "gfx/sombra_pal.bin"
db_pal: .incbin "gfx/db_pal.bin"
db_ghost: .incbin "gfx/db_ghost.bin"
db_icon: .incbin "gfx/db_icon.bin"
db_fx: .incbin "gfx/db_fx.bin"
.ends

.section ".rodata_g31" superfree
et_5: .incbin "gfx/et_5.bin"
.ends

.section ".rodata_g32" superfree
et_5t: .incbin "gfx/et_5t.bin"
obj2_5: .incbin "gfx/obj2_5.bin"
obj_pal_5: .incbin "gfx/obj_pal_5.bin"
obj_pal_5t: .incbin "gfx/obj_pal_5t.bin"
.ends

.section ".rodata_g33" superfree
dante_mm: .incbin "gfx/dante_mm.bin"
.ends

.section ".rodata_g34" superfree
dante_mm_x: .incbin "gfx/dante_mm_x.bin"
mm_pal: .incbin "gfx/mm_pal.bin"
mm_ghost: .incbin "gfx/mm_ghost.bin"
mm_icon: .incbin "gfx/mm_icon.bin"
mm_fx: .incbin "gfx/mm_fx.bin"
award_dj: .incbin "gfx/award_dj.bin"
et_4: .incbin "gfx/et_4.bin"
.ends

.section ".rodata_g35" superfree
obj2_4: .incbin "gfx/obj2_4.bin"
obj_pal_4: .incbin "gfx/obj_pal_4.bin"
icon_q: .incbin "gfx/icon_q.bin"
ltr_dim: .incbin "gfx/ltr_dim.bin"
letters_gfx: .incbin "gfx/letters_gfx.bin"
award_air: .incbin "gfx/award_air.bin"
.ends

.section ".rodata_g36" superfree
dante_pi: .incbin "gfx/dante_pi.bin"
.ends

.section ".rodata_g37" superfree
dante_pi_x: .incbin "gfx/dante_pi_x.bin"
pi_pal: .incbin "gfx/pi_pal.bin"
pi_ghost: .incbin "gfx/pi_ghost.bin"
pi_icon: .incbin "gfx/pi_icon.bin"
pi_fx: .incbin "gfx/pi_fx.bin"
.ends

.section ".rodata_g38" superfree
et_3n: .incbin "gfx/et_3n.bin"
.ends

.section ".rodata_g39" superfree
et_3r: .incbin "gfx/et_3r.bin"
bl_pal_r: .incbin "gfx/bl_pal_r.bin"
.ends

.section ".rodata_g40" superfree
obj2_3: .incbin "gfx/obj2_3.bin"
obj2_3l: .incbin "gfx/obj2_3l.bin"
obj_pal_3: .incbin "gfx/obj_pal_3.bin"
bg_pal_3: .incbin "gfx/bg_pal_3.bin"
enemies_3: .incbin "gfx/enemies_3.bin"
coll_3: .incbin "gfx/coll_3.bin"
sky_map_3: .incbin "gfx/sky_map_3.bin"
.ends

.section ".rodata_g41" superfree
lvl_map_3: .incbin "gfx/lvl_map_3.bin"
room_map_2: .incbin "gfx/room_map_2.bin"
room_coll_2: .incbin "gfx/room_coll_2.bin"
bg_pal_2b: .incbin "gfx/bg_pal_2b.bin"
enemies_2b: .incbin "gfx/enemies_2b.bin"
coll_2b: .incbin "gfx/coll_2b.bin"
sky_map_2b: .incbin "gfx/sky_map_2b.bin"
.ends

.section ".rodata_g42" superfree
lvl_map_2b: .incbin "gfx/lvl_map_2b.bin"
bg_pal_2c: .incbin "gfx/bg_pal_2c.bin"
enemies_2c: .incbin "gfx/enemies_2c.bin"
coll_2c: .incbin "gfx/coll_2c.bin"
sky_map_2c: .incbin "gfx/sky_map_2c.bin"
lvl_map_2c: .incbin "gfx/lvl_map_2c.bin"
bg_pal_2q: .incbin "gfx/bg_pal_2q.bin"
enemies_2q: .incbin "gfx/enemies_2q.bin"
coll_2q: .incbin "gfx/coll_2q.bin"
.ends

.section ".rodata_g43" superfree
sky_map_2q: .incbin "gfx/sky_map_2q.bin"
lvl_map_2q: .incbin "gfx/lvl_map_2q.bin"
bg_pal_3b: .incbin "gfx/bg_pal_3b.bin"
enemies_3b: .incbin "gfx/enemies_3b.bin"
coll_3b: .incbin "gfx/coll_3b.bin"
sky_map_3b: .incbin "gfx/sky_map_3b.bin"
lvl_map_3b: .incbin "gfx/lvl_map_3b.bin"
bg_pal_3q: .incbin "gfx/bg_pal_3q.bin"
enemies_3q: .incbin "gfx/enemies_3q.bin"
.ends

.section ".rodata_g44" superfree
coll_3q: .incbin "gfx/coll_3q.bin"
sky_map_3q: .incbin "gfx/sky_map_3q.bin"
lvl_map_3q: .incbin "gfx/lvl_map_3q.bin"
bg_pal_3l: .incbin "gfx/bg_pal_3l.bin"
enemies_3l: .incbin "gfx/enemies_3l.bin"
coll_3l: .incbin "gfx/coll_3l.bin"
sky_map_3l: .incbin "gfx/sky_map_3l.bin"
.ends

.section ".rodata_g45" superfree
lvl_map_3l: .incbin "gfx/lvl_map_3l.bin"
bg_pal_4: .incbin "gfx/bg_pal_4.bin"
enemies_4: .incbin "gfx/enemies_4.bin"
coll_4: .incbin "gfx/coll_4.bin"
sky_map_4: .incbin "gfx/sky_map_4.bin"
lvl_map_4: .incbin "gfx/lvl_map_4.bin"
bg_pal_4b: .incbin "gfx/bg_pal_4b.bin"
enemies_4b: .incbin "gfx/enemies_4b.bin"
coll_4b: .incbin "gfx/coll_4b.bin"
.ends

.section ".rodata_g46" superfree
sky_map_4b: .incbin "gfx/sky_map_4b.bin"
lvl_map_4b: .incbin "gfx/lvl_map_4b.bin"
bg_pal_4q: .incbin "gfx/bg_pal_4q.bin"
enemies_4q: .incbin "gfx/enemies_4q.bin"
coll_4q: .incbin "gfx/coll_4q.bin"
sky_map_4q: .incbin "gfx/sky_map_4q.bin"
lvl_map_4q: .incbin "gfx/lvl_map_4q.bin"
bg_pal_4l: .incbin "gfx/bg_pal_4l.bin"
enemies_4l: .incbin "gfx/enemies_4l.bin"
.ends

.section ".rodata_g47" superfree
coll_4l: .incbin "gfx/coll_4l.bin"
sky_map_4l: .incbin "gfx/sky_map_4l.bin"
lvl_map_4l: .incbin "gfx/lvl_map_4l.bin"
bg_pal_5: .incbin "gfx/bg_pal_5.bin"
enemies_5: .incbin "gfx/enemies_5.bin"
coll_5: .incbin "gfx/coll_5.bin"
sky_map_5: .incbin "gfx/sky_map_5.bin"
.ends

.section ".rodata_g48" superfree
lvl_map_5: .incbin "gfx/lvl_map_5.bin"
bg_pal_5b: .incbin "gfx/bg_pal_5b.bin"
enemies_5b: .incbin "gfx/enemies_5b.bin"
coll_5b: .incbin "gfx/coll_5b.bin"
sky_map_5b: .incbin "gfx/sky_map_5b.bin"
lvl_map_5b: .incbin "gfx/lvl_map_5b.bin"
bg_pal_5q: .incbin "gfx/bg_pal_5q.bin"
enemies_5q: .incbin "gfx/enemies_5q.bin"
coll_5q: .incbin "gfx/coll_5q.bin"
.ends

.section ".rodata_g49" superfree
sky_map_5q: .incbin "gfx/sky_map_5q.bin"
lvl_map_5q: .incbin "gfx/lvl_map_5q.bin"
bg_pal_5l: .incbin "gfx/bg_pal_5l.bin"
enemies_5l: .incbin "gfx/enemies_5l.bin"
coll_5l: .incbin "gfx/coll_5l.bin"
sky_map_5l: .incbin "gfx/sky_map_5l.bin"
lvl_map_5l: .incbin "gfx/lvl_map_5l.bin"
bg_pal_6: .incbin "gfx/bg_pal_6.bin"
enemies_6: .incbin "gfx/enemies_6.bin"
.ends

.section ".rodata_g50" superfree
coll_6: .incbin "gfx/coll_6.bin"
sky_map_6: .incbin "gfx/sky_map_6.bin"
lvl_map_6: .incbin "gfx/lvl_map_6.bin"
bg_pal_6b: .incbin "gfx/bg_pal_6b.bin"
enemies_6b: .incbin "gfx/enemies_6b.bin"
coll_6b: .incbin "gfx/coll_6b.bin"
sky_map_6b: .incbin "gfx/sky_map_6b.bin"
.ends

.section ".rodata_g51" superfree
lvl_map_6b: .incbin "gfx/lvl_map_6b.bin"
bg_pal_6q: .incbin "gfx/bg_pal_6q.bin"
enemies_6q: .incbin "gfx/enemies_6q.bin"
coll_6q: .incbin "gfx/coll_6q.bin"
sky_map_6q: .incbin "gfx/sky_map_6q.bin"
lvl_map_6q: .incbin "gfx/lvl_map_6q.bin"
bg_pal_6l: .incbin "gfx/bg_pal_6l.bin"
enemies_6l: .incbin "gfx/enemies_6l.bin"
coll_6l: .incbin "gfx/coll_6l.bin"
.ends

.section ".rodata_g52" superfree
sky_map_6l: .incbin "gfx/sky_map_6l.bin"
lvl_map_6l: .incbin "gfx/lvl_map_6l.bin"
bg_pal_7: .incbin "gfx/bg_pal_7.bin"
enemies_7: .incbin "gfx/enemies_7.bin"
coll_7: .incbin "gfx/coll_7.bin"
sky_map_7: .incbin "gfx/sky_map_7.bin"
lvl_map_7: .incbin "gfx/lvl_map_7.bin"
bg_pal_7b: .incbin "gfx/bg_pal_7b.bin"
enemies_7b: .incbin "gfx/enemies_7b.bin"
.ends

.section ".rodata_g53" superfree
coll_7b: .incbin "gfx/coll_7b.bin"
sky_map_7b: .incbin "gfx/sky_map_7b.bin"
lvl_map_7b: .incbin "gfx/lvl_map_7b.bin"
bg_pal_7q: .incbin "gfx/bg_pal_7q.bin"
enemies_7q: .incbin "gfx/enemies_7q.bin"
coll_7q: .incbin "gfx/coll_7q.bin"
sky_map_7q: .incbin "gfx/sky_map_7q.bin"
.ends

.section ".rodata_g54" superfree
lvl_map_7q: .incbin "gfx/lvl_map_7q.bin"
bg_pal_7l: .incbin "gfx/bg_pal_7l.bin"
enemies_7l: .incbin "gfx/enemies_7l.bin"
coll_7l: .incbin "gfx/coll_7l.bin"
sky_map_7l: .incbin "gfx/sky_map_7l.bin"
lvl_map_7l: .incbin "gfx/lvl_map_7l.bin"
bg_pal_8a: .incbin "gfx/bg_pal_8a.bin"
enemies_8a: .incbin "gfx/enemies_8a.bin"
coll_8a: .incbin "gfx/coll_8a.bin"
.ends

.section ".rodata_g55" superfree
sky_map_8a: .incbin "gfx/sky_map_8a.bin"
lvl_map_8a: .incbin "gfx/lvl_map_8a.bin"
bg_pal_8b: .incbin "gfx/bg_pal_8b.bin"
enemies_8b: .incbin "gfx/enemies_8b.bin"
coll_8b: .incbin "gfx/coll_8b.bin"
sky_map_8b: .incbin "gfx/sky_map_8b.bin"
lvl_map_8b: .incbin "gfx/lvl_map_8b.bin"
bg_pal_8c: .incbin "gfx/bg_pal_8c.bin"
enemies_8c: .incbin "gfx/enemies_8c.bin"
.ends

.section ".rodata_g56" superfree
coll_8c: .incbin "gfx/coll_8c.bin"
sky_map_8c: .incbin "gfx/sky_map_8c.bin"
lvl_map_8c: .incbin "gfx/lvl_map_8c.bin"
bg_pal_8d: .incbin "gfx/bg_pal_8d.bin"
enemies_8d: .incbin "gfx/enemies_8d.bin"
coll_8d: .incbin "gfx/coll_8d.bin"
sky_map_8d: .incbin "gfx/sky_map_8d.bin"
.ends

.section ".rodata_g57" superfree
lvl_map_8d: .incbin "gfx/lvl_map_8d.bin"
bg_pal_8e: .incbin "gfx/bg_pal_8e.bin"
enemies_8e: .incbin "gfx/enemies_8e.bin"
coll_8e: .incbin "gfx/coll_8e.bin"
sky_map_8e: .incbin "gfx/sky_map_8e.bin"
lvl_map_8e: .incbin "gfx/lvl_map_8e.bin"
bg_pal_8s: .incbin "gfx/bg_pal_8s.bin"
enemies_8s: .incbin "gfx/enemies_8s.bin"
coll_8s: .incbin "gfx/coll_8s.bin"
.ends

.section ".rodata_g58" superfree
sky_map_8s: .incbin "gfx/sky_map_8s.bin"
lvl_map_8s: .incbin "gfx/lvl_map_8s.bin"
bg_pal_8v: .incbin "gfx/bg_pal_8v.bin"
enemies_8v: .incbin "gfx/enemies_8v.bin"
coll_8v: .incbin "gfx/coll_8v.bin"
sky_map_8v: .incbin "gfx/sky_map_8v.bin"
lvl_map_8v: .incbin "gfx/lvl_map_8v.bin"
.ends

.section ".rodata_g59" superfree
dante_x: .incbin "gfx/dante_x.bin"
dante_tr_x: .incbin "gfx/dante_tr_x.bin"
award67: .incbin "gfx/award67.bin"
.ends

.section ".rodata_g60" superfree
dante_tr: .incbin "gfx/dante_tr.bin"
tr_pal: .incbin "gfx/tr_pal.bin"
tr_ghost: .incbin "gfx/tr_ghost.bin"
tr_icon: .incbin "gfx/tr_icon.bin"
.ends

.section ".rodata_g61" superfree
dante_tf: .incbin "gfx/dante_tf.bin"
tf_pal: .incbin "gfx/tf_pal.bin"
cats: .incbin "gfx/cats.bin"
et_2: .incbin "gfx/et_2.bin"
.ends

.section ".rodata_g62" superfree
obj2_2: .incbin "gfx/obj2_2.bin"
holo: .incbin "gfx/holo.bin"
obj_pal_2: .incbin "gfx/obj_pal_2.bin"
bg_pal_2: .incbin "gfx/bg_pal_2.bin"
enemies_2: .incbin "gfx/enemies_2.bin"
coll_2: .incbin "gfx/coll_2.bin"
sky_map_2: .incbin "gfx/sky_map_2.bin"
lvl_map_2: .incbin "gfx/lvl_map_2.bin"
.ends

.section ".rodata_g63" superfree
msg_tiles: .incbin "gfx/msg_tiles.bin"
.ends

.section ".rodata_g64" superfree
msg_tiles2: .incbin "gfx/msg_tiles2.bin"
.ends

.section ".rodata_g65" superfree
msg_tiles3: .incbin "gfx/msg_tiles3.bin"
totem_on: .incbin "gfx/totem_on.bin"
sel_obj: .incbin "gfx/sel_obj.bin"
sel_pal: .incbin "gfx/sel_pal.bin"
obj: .incbin "gfx/obj.bin"
obj2: .incbin "gfx/obj2.bin"
.ends

.section ".rodata_g66" superfree
et: .incbin "gfx/et.bin"
.ends

.section ".rodata_g67" superfree
valtz: .incbin "gfx/valtz.bin"
valtz_pal: .incbin "gfx/valtz_pal.bin"
obj_pal: .incbin "gfx/obj_pal.bin"
.ends

.section ".rodata_g68" superfree
dante: .incbin "gfx/dante.bin"
ship: .incbin "gfx/ship.bin"
.ends

.section ".rodata_g69" superfree
portraits: .incbin "gfx/portraits.bin"
port_pal: .incbin "gfx/port_pal.bin"
dlg_box: .incbin "gfx/dlg_box.bin"
.ends

.section ".rodata_g70" superfree
dlg_pages: .incbin "gfx/dlg_pages.bin"
dlg_box4: .incbin "gfx/dlg_box4.bin"
.ends

.section ".rodata_g71" superfree
say_pages: .incbin "gfx/say_pages.bin"
.ends

.section ".rodata_g72" superfree
say_pages2: .incbin "gfx/say_pages2.bin"
.ends

.section ".rodata_g73" superfree
say_pages3: .incbin "gfx/say_pages3.bin"
.ends

.section ".rodata_g74" superfree
say_pages4: .incbin "gfx/say_pages4.bin"
bg_pal: .incbin "gfx/bg_pal.bin"
enemies: .incbin "gfx/enemies.bin"
hud: .incbin "gfx/hud.bin"
font4: .incbin "gfx/font4.bin"
.ends

.section ".rodata_g75" superfree
texts: .incbin "gfx/texts.bin"
pic_map: .incbin "gfx/pic_map.bin"
coll: .incbin "gfx/coll.bin"
sky_map: .incbin "gfx/sky_map.bin"
lvl_map: .incbin "gfx/lvl_map.bin"
menu_font: .incbin "gfx/menu_font.bin"
menu_kit: .incbin "gfx/menu_kit.bin"
.ends

.section ".rodata_g76" superfree
menu_map: .incbin "gfx/menu_map.bin"
menu_notab: .incbin "gfx/menu_notab.bin"
menu_pal: .incbin "gfx/menu_pal.bin"
menu_obj: .incbin "gfx/menu_obj.bin"
menu_win: .incbin "gfx/menu_win.bin"
menu_hwin: .incbin "gfx/menu_hwin.bin"
menu_hcol: .incbin "gfx/menu_hcol.bin"
menu_one: .incbin "gfx/menu_one.bin"
aura_pal: .incbin "gfx/aura_pal.bin"
fx_gfx: .incbin "gfx/fx_gfx.bin"
.ends

.section ".rodata_g77" superfree
bg1: .incbin "gfx/bg1.bin"
.ends

.section ".rodata_g78" superfree
bg2: .incbin "gfx/bg2.bin"
.ends

.section ".rodata_g79" superfree
bg1_2: .incbin "gfx/bg1_2.bin"
.ends

.section ".rodata_g80" superfree
bg2_2: .incbin "gfx/bg2_2.bin"
.ends

.section ".rodata_g81" superfree
bg1_2b: .incbin "gfx/bg1_2b.bin"
.ends

.section ".rodata_g82" superfree
bg2_2b: .incbin "gfx/bg2_2b.bin"
.ends

.section ".rodata_g83" superfree
bg1_2c: .incbin "gfx/bg1_2c.bin"
.ends

.section ".rodata_g84" superfree
bg2_2c: .incbin "gfx/bg2_2c.bin"
.ends

.section ".rodata_g85" superfree
bg1_2q: .incbin "gfx/bg1_2q.bin"
.ends

.section ".rodata_g86" superfree
bg2_2q: .incbin "gfx/bg2_2q.bin"
.ends

.section ".rodata_g87" superfree
bg1_3: .incbin "gfx/bg1_3.bin"
.ends

.section ".rodata_g88" superfree
bg2_3: .incbin "gfx/bg2_3.bin"
.ends

.section ".rodata_g89" superfree
bg1_3b: .incbin "gfx/bg1_3b.bin"
.ends

.section ".rodata_g90" superfree
bg2_3b: .incbin "gfx/bg2_3b.bin"
.ends

.section ".rodata_g91" superfree
bg1_3q: .incbin "gfx/bg1_3q.bin"
.ends

.section ".rodata_g92" superfree
bg2_3q: .incbin "gfx/bg2_3q.bin"
.ends

.section ".rodata_g93" superfree
bg1_3l: .incbin "gfx/bg1_3l.bin"
.ends

.section ".rodata_g94" superfree
bg2_3l: .incbin "gfx/bg2_3l.bin"
.ends

.section ".rodata_g95" superfree
bg1_4: .incbin "gfx/bg1_4.bin"
.ends

.section ".rodata_g96" superfree
bg2_4: .incbin "gfx/bg2_4.bin"
.ends

.section ".rodata_g97" superfree
bg1_4b: .incbin "gfx/bg1_4b.bin"
.ends

.section ".rodata_g98" superfree
bg2_4b: .incbin "gfx/bg2_4b.bin"
.ends

.section ".rodata_g99" superfree
bg1_4q: .incbin "gfx/bg1_4q.bin"
.ends

.section ".rodata_g100" superfree
bg2_4q: .incbin "gfx/bg2_4q.bin"
.ends

.section ".rodata_g101" superfree
bg1_4l: .incbin "gfx/bg1_4l.bin"
.ends

.section ".rodata_g102" superfree
bg2_4l: .incbin "gfx/bg2_4l.bin"
.ends

.section ".rodata_g103" superfree
bg1_5: .incbin "gfx/bg1_5.bin"
.ends

.section ".rodata_g104" superfree
bg2_5: .incbin "gfx/bg2_5.bin"
.ends

.section ".rodata_g105" superfree
bg1_5b: .incbin "gfx/bg1_5b.bin"
.ends

.section ".rodata_g106" superfree
bg2_5b: .incbin "gfx/bg2_5b.bin"
.ends

.section ".rodata_g107" superfree
bg1_5q: .incbin "gfx/bg1_5q.bin"
.ends

.section ".rodata_g108" superfree
bg2_5q: .incbin "gfx/bg2_5q.bin"
.ends

.section ".rodata_g109" superfree
bg1_5l: .incbin "gfx/bg1_5l.bin"
.ends

.section ".rodata_g110" superfree
bg2_5l: .incbin "gfx/bg2_5l.bin"
.ends

.section ".rodata_g111" superfree
bg1_6: .incbin "gfx/bg1_6.bin"
.ends

.section ".rodata_g112" superfree
bg2_6: .incbin "gfx/bg2_6.bin"
.ends

.section ".rodata_g113" superfree
bg1_6b: .incbin "gfx/bg1_6b.bin"
.ends

.section ".rodata_g114" superfree
bg2_6b: .incbin "gfx/bg2_6b.bin"
.ends

.section ".rodata_g115" superfree
bg1_6q: .incbin "gfx/bg1_6q.bin"
.ends

.section ".rodata_g116" superfree
bg2_6q: .incbin "gfx/bg2_6q.bin"
.ends

.section ".rodata_g117" superfree
bg1_6l: .incbin "gfx/bg1_6l.bin"
.ends

.section ".rodata_g118" superfree
bg2_6l: .incbin "gfx/bg2_6l.bin"
.ends

.section ".rodata_g119" superfree
bg1_7: .incbin "gfx/bg1_7.bin"
.ends

.section ".rodata_g120" superfree
bg2_7: .incbin "gfx/bg2_7.bin"
.ends

.section ".rodata_g121" superfree
bg1_7b: .incbin "gfx/bg1_7b.bin"
.ends

.section ".rodata_g122" superfree
bg2_7b: .incbin "gfx/bg2_7b.bin"
.ends

.section ".rodata_g123" superfree
bg1_7q: .incbin "gfx/bg1_7q.bin"
.ends

.section ".rodata_g124" superfree
bg2_7q: .incbin "gfx/bg2_7q.bin"
.ends

.section ".rodata_g125" superfree
bg1_7l: .incbin "gfx/bg1_7l.bin"
.ends

.section ".rodata_g126" superfree
bg2_7l: .incbin "gfx/bg2_7l.bin"
.ends

.section ".rodata_g127" superfree
bg1_8a: .incbin "gfx/bg1_8a.bin"
.ends

.section ".rodata_g128" superfree
bg2_8a: .incbin "gfx/bg2_8a.bin"
.ends

.section ".rodata_g129" superfree
bg1_8b: .incbin "gfx/bg1_8b.bin"
.ends

.section ".rodata_g130" superfree
bg2_8b: .incbin "gfx/bg2_8b.bin"
.ends

.section ".rodata_g131" superfree
bg1_8c: .incbin "gfx/bg1_8c.bin"
.ends

.section ".rodata_g132" superfree
bg2_8c: .incbin "gfx/bg2_8c.bin"
.ends

.section ".rodata_g133" superfree
bg1_8d: .incbin "gfx/bg1_8d.bin"
.ends

.section ".rodata_g134" superfree
bg2_8d: .incbin "gfx/bg2_8d.bin"
.ends

.section ".rodata_g135" superfree
bg1_8e: .incbin "gfx/bg1_8e.bin"
.ends

.section ".rodata_g136" superfree
bg2_8e: .incbin "gfx/bg2_8e.bin"
.ends

.section ".rodata_g137" superfree
bg1_8s: .incbin "gfx/bg1_8s.bin"
.ends

.section ".rodata_g138" superfree
bg2_8s: .incbin "gfx/bg2_8s.bin"
.ends

.section ".rodata_g139" superfree
bg1_8v: .incbin "gfx/bg1_8v.bin"
.ends

.section ".rodata_g140" superfree
bg2_8v: .incbin "gfx/bg2_8v.bin"
.ends

.section ".rodata_g141" superfree
pic_title_a: .incbin "gfx/pic_title_til.bin" skip 0 read 32768
.ends

.section ".rodata_g142" superfree
pic_title_b: .incbin "gfx/pic_title_til.bin" skip 32768
pic_title_pal: .incbin "gfx/pic_title_pal.bin"
.ends

.section ".rodata_g143" superfree
pic_p1_a: .incbin "gfx/pic_p1_til.bin" skip 0 read 32768
.ends

.section ".rodata_g144" superfree
pic_p1_b: .incbin "gfx/pic_p1_til.bin" skip 32768
pic_p1_pal: .incbin "gfx/pic_p1_pal.bin"
.ends

.section ".rodata_g145" superfree
pic_p2_a: .incbin "gfx/pic_p2_til.bin" skip 0 read 32768
.ends

.section ".rodata_g146" superfree
pic_p2_b: .incbin "gfx/pic_p2_til.bin" skip 32768
pic_p2_pal: .incbin "gfx/pic_p2_pal.bin"
.ends

.section ".rodata_g147" superfree
pic_p3_a: .incbin "gfx/pic_p3_til.bin" skip 0 read 32768
.ends

.section ".rodata_g148" superfree
pic_p3_b: .incbin "gfx/pic_p3_til.bin" skip 32768
pic_p3_pal: .incbin "gfx/pic_p3_pal.bin"
.ends

.section ".rodata_g149" superfree
pic_over_a: .incbin "gfx/pic_over_til.bin" skip 0 read 32768
.ends

.section ".rodata_g150" superfree
pic_over_b: .incbin "gfx/pic_over_til.bin" skip 32768
pic_over_pal: .incbin "gfx/pic_over_pal.bin"
.ends

.section ".rodata_g151" superfree
pic_sel_a: .incbin "gfx/pic_sel_til.bin" skip 0 read 32768
.ends

.section ".rodata_g152" superfree
pic_sel_b: .incbin "gfx/pic_sel_til.bin" skip 32768
pic_sel_pal: .incbin "gfx/pic_sel_pal.bin"
.ends

.section ".rodata_g153" superfree
pic_cofre_a: .incbin "gfx/pic_cofre_til.bin" skip 0 read 32768
.ends

.section ".rodata_g154" superfree
pic_cofre_b: .incbin "gfx/pic_cofre_til.bin" skip 32768
pic_cofre_pal: .incbin "gfx/pic_cofre_pal.bin"
.ends

.section ".rodata_g155" superfree
pic_casa_a: .incbin "gfx/pic_casa_til.bin" skip 0 read 32768
.ends

.section ".rodata_g156" superfree
pic_casa_b: .incbin "gfx/pic_casa_til.bin" skip 32768
pic_casa_pal: .incbin "gfx/pic_casa_pal.bin"
.ends

.section ".rodata_g157" superfree
pic_cozinha_a: .incbin "gfx/pic_cozinha_til.bin" skip 0 read 32768
.ends

.section ".rodata_g158" superfree
pic_cozinha_b: .incbin "gfx/pic_cozinha_til.bin" skip 32768
pic_cozinha_pal: .incbin "gfx/pic_cozinha_pal.bin"
.ends

.section ".rodata_g159" superfree
pic_sequestro_a: .incbin "gfx/pic_sequestro_til.bin" skip 0 read 32768
.ends

.section ".rodata_g160" superfree
pic_sequestro_b: .incbin "gfx/pic_sequestro_til.bin" skip 32768
pic_sequestro_pal: .incbin "gfx/pic_sequestro_pal.bin"
.ends

.section ".rodata_g161" superfree
pic_jantar_a: .incbin "gfx/pic_jantar_til.bin" skip 0 read 32768
.ends

.section ".rodata_g162" superfree
pic_jantar_b: .incbin "gfx/pic_jantar_til.bin" skip 32768
pic_jantar_pal: .incbin "gfx/pic_jantar_pal.bin"
.ends

.section ".rodata_g163" superfree
pic_resgate_a: .incbin "gfx/pic_resgate_til.bin" skip 0 read 32768
.ends

.section ".rodata_g164" superfree
pic_resgate_b: .incbin "gfx/pic_resgate_til.bin" skip 32768
pic_resgate_pal: .incbin "gfx/pic_resgate_pal.bin"
.ends

.section ".rodata_g165" superfree
pic_abraco_a: .incbin "gfx/pic_abraco_til.bin" skip 0 read 32768
.ends

.section ".rodata_g166" superfree
pic_abraco_b: .incbin "gfx/pic_abraco_til.bin" skip 32768
pic_abraco_pal: .incbin "gfx/pic_abraco_pal.bin"
.ends

