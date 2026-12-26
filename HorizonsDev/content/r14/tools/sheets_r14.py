# -*- coding: utf-8 -*-
"""Rebuild every round-14 contact sheet from the MASTERS (r14-tools, 2026-12-06; FIXLIST_R14 "contact sheets are stale").

    python -B sheets_r14.py [JD JE ...]            (default: every batch with an art table)

Per batch: the sheets r14_<b>[_sel]_(icon|splash|event)_<n>.png in HZ\\art\\out\\r14_<b>\\ are deleted (fix passes left
partial `_sel_` sheets and stale full ones), then r14_<b>_icon_<n>.png (15 per sheet: big render + 64 / 48 / 32 px)
and r14_<b>_splash_<n>.png (6 per sheet) are drawn from icon\\, big\\ and splash\\ in the order of the batch's art
table. make_sheets() is a copy of art\\r11kit.make_sheets (the kit itself is not imported: its imports take minutes).
No picture is rendered. Writes only into HZ\\art\\out\\r14_<b>\\.
"""
import csv
import io
import os
import re
import sys

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw  # noqa: E402

T = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(T)
HZ = os.path.dirname(os.path.dirname(R14))
S = os.path.join(R14, 'staging')
ART = os.path.join(HZ, 'art', 'out')


def make_sheets(outdir, prefix, mode, ids, per=None):
    """copy of art\\r11kit.make_sheets (2026-11-28 form)"""
    outs = []
    if mode == 'icon':
        per = per or 15
        cw, ch = 300, 236
        for si in range(0, len(ids), per):
            chunk = ids[si:si + per]
            cols = 5
            rows = (len(chunk) + cols - 1) // cols
            sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
                big = Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB')
                sm = Image.open(os.path.join(outdir, 'icon', k + '.png')).convert('RGB')
                sh.paste(big, (x, y))
                sh.paste(sm, (x + 200, y + 10))
                sh.paste(sm.resize((48, 48), Image.LANCZOS), (x + 208, y + 84))
                sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 216, y + 142))
                d.text((x, y + 198), k[:44], fill=(220, 220, 220))
            p = os.path.join(outdir, '%s_icon_%d.png' % (prefix, si // per + 1))
            sh.save(p)
            outs.append(p)
    else:
        per = per or (8 if mode == 'event' else 6)
        tw, th = (256, 256) if mode == 'event' else (480, 320)
        for si in range(0, len(ids), per):
            chunk = ids[si:si + per]
            rows = (len(chunk) + 1) // 2
            sh = Image.new('RGB', (2 * (tw + 8) + 8, rows * (th + 22) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, mode, k + '.png')).convert('RGB').resize((tw, th), Image.LANCZOS)
                x, y = 8 + (i % 2) * (tw + 8), 8 + (i // 2) * (th + 22)
                sh.paste(im, (x, y))
                d.text((x, y + th + 4), k[:70], fill=(220, 220, 220))
            p = os.path.join(outdir, '%s_%s_%d.png' % (prefix, mode, si // per + 1))
            sh.save(p)
            outs.append(p)
    return outs


def table(b):
    for p in (os.path.join(S, b, '_work', 'art_%s.tsv' % b), os.path.join(S, b, 'art_%s.tsv' % b)):
        if os.path.isfile(p):
            with io.open(p, encoding='utf-8') as fh:
                return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))
    return None


def main(argv):
    bs = [a.upper() for a in argv] or sorted(d for d in os.listdir(S) if re.match(r'^[A-Z]{2}$', d))
    tot_del = tot_new = 0
    for b in bs:
        rows = table(b)
        out = os.path.join(ART, 'r14_%s' % b.lower())
        if rows is None or not os.path.isdir(out):
            print('%s: no art table or no out folder - skipped' % b)
            continue
        pre = 'r14_%s' % b.lower()
        pat = re.compile(r'^%s(_sel)?_(icon|splash|event)_\d+\.png$' % pre)
        old = sorted(f for f in os.listdir(out) if pat.match(f))
        icons = [r['id'].strip() for r in rows if r['kind'].strip() == 'icon']
        splashes = [r['id'].strip() for r in rows if r['kind'].strip() == 'splash']
        miss = [i for i in icons if not (os.path.isfile(os.path.join(out, 'icon', i + '.png'))
                                         and os.path.isfile(os.path.join(out, 'big', i + '.png')))]
        miss += [i for i in splashes if not os.path.isfile(os.path.join(out, 'splash', i + '.png'))]
        if miss:
            print('%s: masters missing (%s) - sheets NOT rebuilt' % (b, ' '.join(miss[:8])))
            continue
        for f in old:
            os.remove(os.path.join(out, f))
        new = make_sheets(out, pre, 'icon', icons) + (make_sheets(out, pre, 'splash', splashes) if splashes else [])
        tot_del += len(old)
        tot_new += len(new)
        print('%s: %d icons, %d splashes -> %s (removed %d old: %s)' % (
            b, len(icons), len(splashes), ' '.join(os.path.basename(p) for p in new), len(old), ' '.join(old)))
    print('sheets: %d removed, %d written' % (tot_del, tot_new))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
