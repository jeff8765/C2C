# -*- coding: utf-8 -*-
"""Round 11 integration, item 11: every picture id the round requests against every id its painter modules define.

Requested: every row of staging\\<B>\\art_<B>.tsv of the registry batches (id, kind) and of staging\\WM\\glyphs_WM.tsv
(a resource's glyph row = art id hz_glyph_<name>, kind glyph).  Painted: the ids of art\\icons_r11_*.py (their ICONS
registry - one scene paints an id's icon AND its splash / event picture, as art\\build_art.py's scene_registry() reads
it) and of art\\glyphs_r11_*.py (CELLS ids, kind glyph).  Modules are imported read-only; a module that does not
import (a painter may be writing it) is parsed instead (`def hz_...(cv)` / `def g_...` names) and marked so.
Kinds model / reskin / button are not painter work (3D models, re-skins: other tools) - listed as "not a painter kind".
Status: painted (module), MISSING, in work (a thread batch's picture or a technology icon while their painters are
at work), painted-but-unrequested.  Writes content\\r11\\review\\ART_IDS_R11.tsv; prints counts.
"""
import glob
import importlib
import io
import os
import re
import sys
import traceback

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
ART = os.path.join(HZ, 'art')
OUT = os.path.join(R11, 'review', 'ART_IDS_R11.tsv')
PAINT_KINDS = ('icon', 'splash', 'event', 'promo', 'flag', 'portrait')
IN_WORK = '--final' not in sys.argv       # at the end of the round: no "in work", only painted / MISSING


def registry():
    out = []
    for l in io.open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t')
        if c and c[0] and not (len(c) > 3 and c[3].startswith('dropped')):
            out.append((c[0], c[1] if len(c) > 1 else ''))
    return out


def requested():
    req = {}
    for b, group in registry():
        p = os.path.join(HZ, 'staging', b, 'art_%s.tsv' % b)
        if not os.path.exists(p):
            continue
        for line in io.open(p, encoding='utf-8-sig').read().splitlines():
            c = line.split('\t')
            if len(c) < 2 or c[0] in ('id', '') or c[0].startswith('#'):
                continue
            req.setdefault((c[0].strip(), c[1].strip()), set()).add(b)
    g = os.path.join(HZ, 'staging', 'WM', 'glyphs_WM.tsv')
    if os.path.exists(g):
        for line in io.open(g, encoding='utf-8-sig').read().splitlines()[1:]:
            c = line.split('\t')
            if c and c[0].startswith('BONUS_HZ_'):
                req.setdefault(('hz_glyph_' + c[0][len('BONUS_HZ_'):].lower(), 'glyph'), set()).add('WM')
    return req, dict(registry())


def painted():
    scenes, glyphs, notes = {}, {}, []
    sys.path.insert(0, ART)
    for p in sorted(glob.glob(os.path.join(ART, 'icons_r11_*.py')) + glob.glob(os.path.join(ART, 'glyphs_r11_*.py'))):
        mod = os.path.splitext(os.path.basename(p))[0]
        if mod == 'icons_r11_sample':
            continue
        ids, how = None, 'import'
        try:
            m = importlib.import_module(mod)
            if mod.startswith('glyphs_'):
                ids = [c['id'] for c in getattr(m, 'CELLS', [])]
            else:
                ids = list(getattr(m, 'ICONS', {}).keys())
        except Exception:
            how = 'parsed (import failed: %s)' % traceback.format_exc().strip().splitlines()[-1][:80]
            s = io.open(p, encoding='utf-8', errors='replace').read()
            ids = re.findall(r'^def (hz_\w+)\(', s, re.M)
        notes.append('%-26s %-6s %4d ids' % (mod, how.split(' ')[0], len(ids)))
        for i in ids:
            (glyphs if mod.startswith('glyphs_') else scenes).setdefault(i, mod)
    return scenes, glyphs, notes


def main():
    req, groups = requested()
    scenes, glyphs, notes = painted()
    rows, count = [], {}
    for (i, kind), bs in sorted(req.items()):
        b = sorted(bs)[0]
        if kind in ('model', 'reskin', 'button', 'bonus', 'building', 'kind') or kind not in PAINT_KINDS + ('glyph',):
            st, mod = 'not a painter kind (%s)' % kind, ''
        elif kind == 'glyph':
            mod = glyphs.get(i) or scenes.get(i, '')
            st = 'painted' if mod else 'MISSING'
        else:
            mod = scenes.get(i, '')
            st = 'painted' if mod else 'MISSING'
        if st == 'MISSING' and IN_WORK and (groups.get(b) == 'thread' or i.startswith('hz_tech_')):
            st = 'in work (%s)' % ('technology icons' if i.startswith('hz_tech_') else 'thread painters')
        rows.append((i, kind, ' '.join(sorted(bs)), st, mod))
        count[st.split(' (')[0]] = count.get(st.split(' (')[0], 0) + 1
    req_ids = set(i for i, k in req)
    for i, mod in sorted(list(scenes.items()) + list(glyphs.items())):
        if i not in req_ids:
            rows.append((i, '-', '-', 'painted-but-unrequested', mod))
            count['painted-but-unrequested'] = count.get('painted-but-unrequested', 0) + 1
    with io.open(OUT, 'w', encoding='utf-8') as f:
        f.write('id\tkind\tbatch\tstatus\tmodule\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    for n in notes:
        print(n)
    by = {}
    for r in rows:
        if r[3].startswith('MISSING') or r[3].startswith('in work'):
            by.setdefault((r[2], r[3].split(' (')[0]), []).append(r[0])
    for (b, st), ids in sorted(by.items()):
        print('%-6s %-8s %4d  %s' % (b, st, len(ids), ' '.join(ids[:6]) + (' ...' if len(ids) > 6 else '')))
    print('ART IDS: %d requested (id, kind) rows, %s' % (len(req), ', '.join('%s %d' % kv for kv in sorted(count.items()))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
