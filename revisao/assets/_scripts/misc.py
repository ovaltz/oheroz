from snesdec import *
import glob
OD = os.path.join(OUT, 'inimigos'); os.makedirs(OD, exist_ok=True)
for f in sorted(glob.glob(os.path.join(GFX, 'obj2*.bin'))):
    nm = os.path.basename(f)[:-4]
    sfx = nm[4:]
    pn = 'obj_pal' + sfx if os.path.exists(os.path.join(GFX, 'obj_pal' + sfx + '.bin')) else 'obj_pal'
    a = dec_image(rd(nm), 128, 128)
    ims = []
    for k in (1, 2, 3):
        p = pal(pn, k)
        back = checker(512, 512, 8)
        im = to_img(a, p).resize((512, 512), Image.NEAREST); back.paste(im, (0, 0), im); ims.append(back)
    sh = Image.new('RGB', (512 * 3 + 40, 540), (40, 40, 48)); d = ImageDraw.Draw(sh)
    for k, im in enumerate(ims):
        sh.paste(im, (10 + k * 522, 24)); d.text((10 + k * 522, 6), '%s paleta %s/%d (%s)' % (nm, pn, k + 1, ['inimigo', 'chefe', 'diversos'][k]), fill=(255, 255, 255))
    sh.save(os.path.join(OD, nm + '.png'))
# retratos
OD2 = os.path.join(OUT, 'retratos'); os.makedirs(OD2, exist_ok=True)
fr = dec_frames('portraits', 48, 48)
pp = rd('port_pal')
z = 4; sh = Image.new('RGB', (len(fr) // 2 * (48 * z + 8) + 8, 2 * (48 * z + 24) + 8), (40, 40, 48)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fr):
    p = pal555(pp, (i % (len(pp) // 32)) * 32)
    back = Image.new('RGB', (48 * z, 48 * z), (10, 18, 52))
    im = to_img(f, p).resize((48 * z, 48 * z), Image.NEAREST); back.paste(im, (0, 0), im)
    x, y = 8 + (i % (len(fr) // 2)) * (48 * z + 8), 20 + (i // (len(fr) // 2)) * (48 * z + 24)
    sh.paste(back, (x, y)); d.text((x, y - 14), 'retrato %d' % i, fill=(255, 255, 255))
sh.save(os.path.join(OD2, 'portraits.png'))
# icones 32x32
OD3 = os.path.join(OUT, 'itens_icones'); os.makedirs(OD3, exist_ok=True)
items = [('tr_icon', 'tr_pal', 0), ('pi_icon', 'pi_pal', 0), ('mm_icon', 'mm_pal', 0), ('db_icon', 'db_pal', 0), ('ssj_icon', 'ssj_pal', 0), ('ch_icon', 'ch_pal', 0),
         ('mae_icon', 'mae_ppal', 0), ('pai_icon', 'pai_ppal', 0), ('award67', 'obj_pal', 3), ('award_air', 'obj_pal', 3), ('award_dj', 'obj_pal', 3), ('award_heart', 'obj_pal', 3), ('award_lamen', 'obj_pal', 3), ('icon_q', 'obj_pal', 3)]
fs, ps, ls = [], [], []
for n, pn, k in items:
    fs.append(dec_image(rd(n), 32, 32)); ps.append(pal(pn, k)); ls.append(n)
z = 6; sh = Image.new('RGB', (len(fs) * (32 * z + 8) + 8, 32 * z + 30), (40, 40, 48)); d = ImageDraw.Draw(sh)
for i, (f, p) in enumerate(zip(fs, ps)):
    back = checker(32 * z, 32 * z, 2 * z); im = to_img(f, p).resize((32 * z, 32 * z), Image.NEAREST); back.paste(im, (0, 0), im)
    sh.paste(back, (8 + i * (32 * z + 8), 22)); d.text((8 + i * (32 * z + 8), 6), ls[i], fill=(255, 255, 255))
sh.save(os.path.join(OD3, 'icones.png'))
a = dec_image(rd('obj'), 128, 128)
sh = Image.new('RGB', (512 * 4 + 50, 540), (40, 40, 48)); d = ImageDraw.Draw(sh)
for j, k in enumerate((0, 2, 3, 6)):
    p = pal('obj_pal', k); back = checker(512, 512, 8); im = to_img(a, p).resize((512, 512), Image.NEAREST); back.paste(im, (0, 0), im)
    sh.paste(back, (10 + j * 522, 24)); d.text((10 + j * 522, 6), 'obj.bin paleta %d' % k, fill=(255, 255, 255))
sh.save(os.path.join(OD3, 'obj_folha_principal.png'))
