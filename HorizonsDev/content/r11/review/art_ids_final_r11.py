# -*- coding: utf-8 -*-
"""Round 11 art fix pass, final proof: every picture id the round requests against the rendered FILES that exist for it.

Requested: every row of staging\\<B>\\art_<B>.tsv of the batches in content\\r11\\BATCHES_R11.tsv (not dropped), and of
staging\\<B>\\glyphs_<B>.tsv (a resource row = glyph id hz_glyph_<name>).  Painter kinds and the files that prove them:
  icon / promo -> art\\out\\r11_<m>\\icon\\<id>.png (64 px master as build_art renders it) and ...\\big\\<id>.png
  splash       -> art\\out\\r11_<m>\\splash\\<id>.png          (one @wonder scene paints icon AND splash)
  event        -> art\\out\\r11_<m>\\event\\<id>.png           (an alias row "= <id>" is made at pack time: target checked)
  glyph        -> art\\prod\\glyph\\<id>.png and <id>_16.png (corporations also <id>_star.png, <id>_star_16.png) - the
                  font tool's folder (glyphs_r11_jc.py / icons_r11_wm.py write there)
<m> = the module whose ICONS registers the id (build_art.scene_registry() reads the same registries, first module in
sorted order wins - so duplicate ids are reported).  The production masters art\\prod\\<mode>\\<id>.png are made later
by `build_art.py render --r11` (tools' step) from the same scene functions; they are counted too, for information.
Kinds model / reskin / button / flag / portrait are not painter kinds here (listed, not judged).
Writes content\\r11\\review\\ART_IDS_FINAL_R11.tsv; prints counts.
"""
import glob
import importlib
import io
import os
import sys

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
ART = os.path.join(HZ, 'art')
OUT = os.path.join(R11, 'review', 'ART_IDS_FINAL_R11.tsv')


def registry():
    out = []
    for l in io.open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t')
        if c and c[0] and not (len(c) > 3 and c[3].startswith('dropped')):
            out.append(c[0])
    return out


def requested():
    req, alias = {}, {}
    for b in registry():
        p = os.path.join(HZ, 'staging', b, 'art_%s.tsv' % b)
        if os.path.exists(p):
            for line in io.open(p, encoding='utf-8-sig').read().splitlines():
                c = line.split('\t')
                if len(c) < 2 or c[0] in ('id', '') or c[0].startswith('#'):
                    continue
                k, kind = c[0].strip().lower(), c[1].strip().lower()
                req.setdefault((k, kind), set()).add(b)
                for col in c[2:4]:
                    if col.strip().startswith('='):
                        alias[(k, kind)] = col.strip()[1:].strip().split()[0].lower()
        for g in glob.glob(os.path.join(HZ, 'staging', b, 'glyphs_*.tsv')):
            for line in io.open(g, encoding='utf-8-sig').read().splitlines()[1:]:
                c = line.split('\t')
                if c and c[0].startswith('BONUS_HZ_'):
                    req.setdefault(('hz_glyph_' + c[0][len('BONUS_HZ_'):].lower(), 'glyph'), set()).add(b)
    return req, alias


def scenes():
    reg, dup = {}, []
    sys.path.insert(0, ART)
    for p in sorted(glob.glob(os.path.join(ART, 'icons_r11_*.py'))):
        mod = os.path.splitext(os.path.basename(p))[0]
        if mod == 'icons_r11_sample':
            continue
        m = importlib.import_module(mod)
        for k in getattr(m, 'ICONS', {}):
            if k in reg:
                dup.append((k, reg[k], mod))
            else:
                reg[k] = mod
    return reg, dup


def main():
    req, alias = requested()
    reg, dup = scenes()
    rows, counts, missing = [], {}, []
    for (k, kind), bs in sorted(req.items(), key=lambda t: (sorted(t[1])[0], t[0][0], t[0][1])):
        mod = reg.get(k, '')
        files, status, prod = [], 'MISSING', ''
        if kind in ('icon', 'promo', 'splash', 'event'):
            mode = 'icon' if kind in ('icon', 'promo') else kind
            tgt = alias.get((k, kind))
            if tgt:
                tm = reg.get(tgt, '')
                src = 'splash' if mode == 'event' else mode
                f = os.path.join(ART, 'out', 'r11_' + tm[len('icons_r11_'):], src, tgt + '.png') if tm else ''
                ok = bool(f) and os.path.exists(f)
                files = ['alias of %s: %s' % (tgt, os.path.relpath(f, HZ) if f else '-')]
                status = 'present (alias)' if ok else 'MISSING'
            elif mod:
                d = os.path.join(ART, 'out', 'r11_' + mod[len('icons_r11_'):])
                need = [os.path.join(d, mode, k + '.png')] + ([os.path.join(d, 'big', k + '.png')] if mode == 'icon' else [])
                files = [os.path.relpath(f, HZ) for f in need if os.path.exists(f)]
                status = 'present' if len(files) == len(need) else 'MISSING'
            prod = 'prod' if os.path.exists(os.path.join(ART, 'prod', mode, k + '.png')) else ''
        elif kind == 'glyph':
            need = [k + '.png', k + '_16.png'] + ([k + '_star.png', k + '_star_16.png'] if k.startswith('hz_corp_') else [])
            have = [n for n in need if os.path.exists(os.path.join(ART, 'prod', 'glyph', n))]
            files = ['art\\prod\\glyph\\' + n for n in have]
            status = 'present' if len(have) == len(need) else 'MISSING'
            mod = mod or ('glyphs_r11_jc' if k.startswith('hz_corp_') else 'icons_r11_wm')
        else:
            status = 'not a painter kind'
        counts[status] = counts.get(status, 0) + 1
        if status == 'MISSING':
            missing.append((k, kind))
        rows.append((k, kind, ','.join(sorted(bs)), mod, status, ' | '.join(files), prod))
    asked = set(k for k, _ in req)
    unreq = sorted((k, m) for k, m in reg.items() if k not in asked)
    with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('id\tkind\tbatch\tmodule\tstatus\tfiles\tprod_master\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
        f.write('\n# painted but not requested (dropped units / stories, harmless): %d\n' % len(unreq))
        for k, m in unreq:
            f.write('%s\t-\t-\t%s\tpainted, not requested\t\t\n' % (k, m))
        if dup:
            f.write('\n# ids registered by two modules (build_art uses the first): %d\n' % len(dup))
            for k, a, b in dup:
                f.write('%s\t-\t-\t%s / %s\tDUPLICATE\t\t\n' % (k, a, b))
    print('requested %d (id, kind) rows: %s' % (len(rows), ', '.join('%s %d' % kv for kv in sorted(counts.items()))))
    print('MISSING:', ' '.join('%s(%s)' % m for m in missing) or 'none')
    print('painted but not requested: %d: %s' % (len(unreq), ' '.join(k for k, _ in unreq)))
    print('duplicate ids: %d %s' % (len(dup), dup[:5]))
    print('prod masters already rendered: %d' % sum(1 for r in rows if r[6]))
    print('wrote', OUT)


if __name__ == '__main__':
    main()
