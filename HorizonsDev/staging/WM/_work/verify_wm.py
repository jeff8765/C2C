# -*- coding: utf-8 -*-
"""Batch WM verifier (read-only): the batch's own rules, checked on the STAGED files against the live game and the table.

    python verify_wm.py            -> prints every finding and a last line "WM VERIFY: ERRORS n, WARNINGS m"

V1  every BonusInfo of the batch has its own art define in the batch's art-define file (a bonus without one crashes the
    game at start, ENGINE_FACTS_R7_BONUS T4); every art define belongs to a bonus of the batch
V2  FontButtonIndex: unique in the batch, consecutive from -75, inside the free row 14 (-75 .. -51, PRIMER_R11 4.10), and
    used by no other bonus art define of the installed game or of any staged batch
V3  art define = the XSD sequence (Type, fScale, fInterfaceScale, NIF, KFM, [SHADERNIF], Button, FontButtonIndex); its
    model tags equal the named LIVE donor's tag for tag (KFM present exactly when the donor has one)
V4  every improvement merge entry holds only Type, BonusTypeStructs and - exactly when the core improvement has one - a
    PropertyManipulators block byte-equal to the core block; every BonusType in it is a WM bonus; every WM bonus is
    hooked into EVERY stage of its chain (an improvement only grows into a stage that also trades the resource)
V5  bonus rules: class MISC (land) / SEAFOOD (sea), iPlacementOrder 9, iConstAppearance > 0, no bNormalize, no bArea,
    MAPCATEGORY_EARTH, plot yields sum 3, health and happiness each 0 or 1 (and not both), reveal / trade technology at
    live column 25 or later, sea resources list all three coast variants (T8), land resources have no iMaxLatitude (T2)
V6  buildings: exactly one per WM bonus; RawVicinityBonus = a WM bonus; PrereqTech at column 25 or later and not before
    the bonus's reveal technology; iCost = house table at the technology's cost column; Earth only; no food yield
V7  texts: every key present once (bonus name + pedia, building name + pedia + strategy); strategy has no digit; building
    pedia 90-160 words, resource pedia 80-160; ASCII, no percent sign
V8  art_WM.tsv has an icon + glyph row per bonus and an icon row per building; glyphs_WM.tsv agrees with the art file;
    prospect_WM.tsv has one row per bonus
V9  notes_WM.md has a "Sources" entry naming every resource and every building
"""
import csv
import glob
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wm_table as T  # noqa: E402
import gen_wm as G  # noqa: E402  (its reference loader and helpers; generating nothing on import)

WM = G.WM
HZ = G.HZ
MOD = G.MOD
ASSETS = G.ASSETS
MODS = os.path.join(WM, 'Modules', 'Horizons')
E, W = [], []


def err(code, msg):
    E.append('%s %s' % (code, msg))


def warn(code, msg):
    W.append('%s %s' % (code, msg))


def entries(path, tag):
    s = G.blank_comments(io.open(path, encoding='utf-8').read())
    out = []
    for m in re.finditer(r'<%s>(.*?)</%s>' % (tag, tag), s, flags=re.S):
        t = re.search(r'<Type>(\w+)</Type>', m.group(1))
        out.append((t.group(1) if t else None, m.group(1)))
    return out


def val(body, tag):
    m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), body, flags=re.S)
    return m.group(1).strip() if m else None


def children(body):
    return re.findall(r'^\t\t\t<(\w+)', body, flags=re.M)


MINE = ['BONUS_HZ_' + r['key'] for r in T.R]
RES = dict(('BONUS_HZ_' + r['key'], r) for r in T.R)


def v1_v3():
    bon = entries(os.path.join(MODS, 'Horizons_WM_CIV4BonusInfos.xml'), 'BonusInfo')
    art = dict(entries(os.path.join(MODS, 'Horizons_WM_CIV4ArtDefines_Bonus.xml'), 'BonusArtInfo'))
    if [t for t, _ in bon] != MINE:
        err('V1', 'BonusInfo Types differ from the table: %s' % [t for t, _ in bon])
    want_art = {}
    for t, b in bon:
        a = val(b, 'ArtDefineTag')
        want_art[a] = t
        if a not in art:
            err('V1', '%s: art define %s missing' % (t, a))
    for a in art:
        if a not in want_art:
            err('V1', 'art define %s belongs to no bonus of the batch' % a)
    # V2
    idx = []
    for i, t in enumerate(MINE):
        a = 'ART_DEF_' + t
        if a not in art:
            continue
        g = int(val(art[a], 'FontButtonIndex'))
        idx.append(g)
        # reviewer r11-rev-m1: row 14 columns 0-6 (-75 .. -69) hold live glyphs in the original font textures
        # (validate_r11 R11-FONT); the empty cells of row 14 are -68 .. -51, so the batch starts at -68.
        if g != -68 + i:
            err('V2', '%s FontButtonIndex %d, expected %d (consecutive from -68)' % (t, g, -68 + i))
        if not (-68 <= g <= -51):
            err('V2', '%s FontButtonIndex %d outside the empty part of row 14 (-68 .. -51)' % (t, g))
    if len(set(idx)) != len(idx):
        err('V2', 'FontButtonIndex not unique in the batch: %s' % idx)
    others = glob.glob(os.path.join(ASSETS, 'XML', 'Art', 'CIV4ArtDefines_Bonus.xml'))
    others += glob.glob(os.path.join(ASSETS, 'Modules', '**', '*ArtDefines_Bonus.xml'), recursive=True)
    others += [p for p in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', '**', '*ArtDefines_Bonus.xml'), recursive=True)
               if os.sep + 'WM' + os.sep not in p]
    for p in others:
        for t, b in entries(p, 'BonusArtInfo'):
            g = val(b, 'FontButtonIndex')
            if g is not None and g.lstrip('-').isdigit() and int(g) in idx:
                err('V2', 'FontButtonIndex %s of the batch is also used by %s (%s)' % (g, t, os.path.relpath(p, MOD)))
    # V3
    live = G.live_bonus_art()
    for t in MINE:
        a = 'ART_DEF_' + t
        if a not in art:
            continue
        body = art[a]
        seq = children(body)
        expect = ['Type', 'fScale', 'fInterfaceScale', 'NIF', 'KFM'] + (['SHADERNIF'] if 'SHADERNIF' in seq else []) + \
            ['Button', 'FontButtonIndex']
        if seq != expect:
            err('V3', '%s tag sequence %s, XSD wants %s' % (a, seq, expect))
        d = live.get(RES[t]['donor'])
        if d is None:
            err('V3', '%s: donor %s is not a live art define' % (a, RES[t]['donor']))
            continue
        for tag in ('fScale', 'fInterfaceScale', 'NIF', 'SHADERNIF'):
            mine = val(body, tag)
            if (mine or '') != (d.get(tag) or ''):
                err('V3', '%s <%s> %r differs from donor %s %r' % (a, tag, mine, RES[t]['donor'], d.get(tag)))
        kfm = val(body, 'KFM') or ''
        if kfm != (d.get('KFM') or ''):
            err('V3', '%s KFM %r, donor has %r (KFM rule: present exactly when the donor has one)' % (a, kfm, d.get('KFM')))
        btn = val(body, 'Button')
        if btn != 'Art/Interface/Buttons/Horizons/hz_bonus_%s.dds' % t[9:].lower():
            err('V3', '%s Button %s is not the batch icon' % (a, btn))
    return bon, art


def v4():
    raw_core = io.open(G.LIVE_IMP, encoding='utf-8').read().replace('\r\n', '\n')
    core = G.live_imp_blocks()
    p = os.path.join(MODS, 'zDepend_Horizons_WM_CIV4ImprovementInfos.xml')
    raw = io.open(p, encoding='utf-8').read()
    hooked = {}
    for t, body in entries(p, 'ImprovementInfo'):
        tags = children(body)
        extra = [x for x in tags if x not in ('Type', 'BonusTypeStructs', 'PropertyManipulators')]
        if extra:
            err('V4', '%s merge entry restates %s (a restated tag replaces the live value)' % (t, extra))
        pm = re.search(r'\t\t\t<PropertyManipulators>.*?</PropertyManipulators>', body, flags=re.S)
        live_pm = core.get(t, (None, None))[0]
        if live_pm is None and pm:
            err('V4', '%s has no PropertyManipulators in the core file but the merge entry carries one' % t)
        if live_pm is not None:
            if not pm:
                err('V4', '%s: PropertyManipulators NOT restated (the merge would drop the improvement\'s pollution, T5)' % t)
            elif pm.group(0) != live_pm:
                err('V4', '%s: restated PropertyManipulators differ from the core block' % t)
            elif live_pm not in raw_core:
                err('V4', '%s: core block not found verbatim in the core file' % t)
        for b in re.findall(r'<BonusType>(\w+)</BonusType>', body):
            if b not in MINE:
                err('V4', '%s names %s, not a WM bonus' % (t, b))
            hooked.setdefault(b, set()).add(t)
        for blk in re.findall(r'<BonusTypeStruct>(.*?)</BonusTypeStruct>', body, flags=re.S):
            if val(blk, 'bBonusMakesValid') != '1' or val(blk, 'bBonusTrade') != '1':
                err('V4', '%s: a struct without bBonusMakesValid 1 / bBonusTrade 1' % t)
            if val(blk, 'iDiscoverRand') or val(blk, 'iDepletionRand'):
                err('V4', '%s: iDiscoverRand / iDepletionRand set (left out on purpose, ENGINE_FACTS 4.2)' % t)
    for b in MINE:
        chain = T.CHAINS[RES[b]['chain']]
        miss = [c for c in chain if c not in hooked.get(b, set())]
        if miss:
            err('V4', '%s not hooked into %s' % (b, miss))
        if hooked.get(b, set()) - set(chain):
            err('V4', '%s hooked into improvements outside its chain: %s' % (b, sorted(hooked[b] - set(chain))))


def v5(bon):
    for t, b in bon:
        r = RES.get(t)
        if r is None:
            continue
        sea = r['chain'] == 'sea'
        cls = val(b, 'BonusClassType')
        if cls != ('BONUSCLASS_SEAFOOD' if sea else 'BONUSCLASS_MISC'):
            err('V5', '%s class %s' % (t, cls))
        if val(b, 'iPlacementOrder') != '9':
            err('V5', '%s iPlacementOrder %s' % (t, val(b, 'iPlacementOrder')))
        if int(val(b, 'iConstAppearance') or 0) <= 0:
            err('V5', '%s iConstAppearance not > 0' % t)
        for bad in ('bNormalize', 'bArea'):
            if val(b, bad) not in (None, '0'):
                err('V5', '%s has %s' % (t, bad))
        if 'MAPCATEGORY_EARTH' not in b or b.count('<MapCategoryType>') != 1:
            err('V5', '%s: MapCategoryTypes must be MAPCATEGORY_EARTH alone' % t)
        y = [int(x) for x in re.findall(r'<iYieldChange>(-?\d+)</iYieldChange>', b)]
        if sum(y) != 3:
            err('V5', '%s plot yields %s do not sum to 3' % (t, y))
        h, hp = int(val(b, 'iHealth') or 0), int(val(b, 'iHappiness') or 0)
        if h not in (0, 1) or hp not in (0, 1) or (h and hp):
            err('V5', '%s health %d / happiness %d (each 0 or 1, not both)' % (t, h, hp))
        for tag in ('TechReveal', 'TechCityTrade'):
            tech = val(b, tag)
            i = G.tech_info(tech)
            if i is None or i[0] is None or i[0] <= G.CUTOFF:
                err('V5', '%s <%s> %s at column %s (must be 25 or later, DECISIONS_R11 3)' % (t, tag, tech, i and i[0]))
        if sea:
            for c in T.COAST_ALL:
                if c not in b:
                    err('V5', '%s (sea) does not list %s (T8)' % (t, c))
        elif val(b, 'iMaxLatitude') is not None:
            err('V5', '%s (land) uses iMaxLatitude (T2)' % t)


def v6():
    p = os.path.join(MODS, 'Horizons_WM_CIV4BuildingInfos.xml')
    per = {}
    for t, b in entries(p, 'BuildingInfo'):
        rb = val(b, 'RawVicinityBonus')
        if rb not in MINE:
            err('V6', '%s RawVicinityBonus %s is not a WM bonus' % (t, rb))
        per.setdefault(rb, []).append(t)
        for tag in ('Bonus', 'PrereqBonuses', 'VicinityBonus', 'PrereqVicinityBonuses'):
            if re.search(r'^\t\t\t<%s>' % tag, b, flags=re.M):
                warn('V6', '%s also has <%s>' % (t, tag))
        tech = val(b, 'PrereqTech')
        i = G.tech_info(tech)
        if i is None or i[0] is None or i[0] <= G.CUTOFF:
            err('V6', '%s PrereqTech %s at column %s' % (t, tech, i and i[0]))
            continue
        rev = G.tech_info(RES[rb]['reveal']) if rb in RES else None
        if rev and i[1] < rev[1]:
            err('V6', '%s PrereqTech %s (cost column %s) comes before the reveal of %s (%s)' % (t, tech, i[1], rb, rev[1]))
        cost = int(val(b, 'iCost'))
        if cost != G.COST_BASE[i[1]]:
            err('V6', '%s iCost %d, house table at cost column %s says %d' % (t, cost, i[1], G.COST_BASE[i[1]]))
        if 'MAPCATEGORY_EARTH' not in b or b.count('<MapCategoryType>') != 1:
            err('V6', '%s must be Earth only' % t)
        y = re.search(r'<YieldChanges>(.*?)</YieldChanges>', b, flags=re.S)
        if y:
            ys = [int(x) for x in re.findall(r'<iYield>(-?\d+)</iYield>', y.group(1))]
            if ys and ys[0] != 0:
                err('V6', '%s gives food (THREAD_NOTES_R11 9: nothing adds food outright)' % t)
        if val(b, 'iMaxGlobalInstances') or val(b, 'iMaxPlayerInstances'):
            err('V6', '%s is a wonder; the batch holds ordinary buildings only' % t)
    for m in MINE:
        if len(per.get(m, [])) != 1:
            err('V6', '%s has %d building(s); one wanted' % (m, len(per.get(m, []))))


def words(s):
    s = re.sub(r'\[[A-Z_]+\]', '', s)
    return len(s.split())


def v7():
    p = os.path.join(WM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_WM_CIV4GameText.xml')
    s = io.open(p, encoding='utf-8').read()
    texts = re.findall(r'<Tag>(\w+)</Tag>\s*<English>(.*?)</English>', s, flags=re.S)
    keys = [k for k, _ in texts]
    d = dict(texts)
    if len(set(keys)) != len(keys):
        err('V7', 'a text key twice')
    want = []
    for r in T.R:
        want += ['TXT_KEY_BONUS_HZ_%s' % r['key'], 'TXT_KEY_BONUS_HZ_%s_PEDIA' % r['key']]
    for b in T.B:
        want += ['TXT_KEY_BUILDING_HZ_%s' % b['key'], 'TXT_KEY_BUILDING_HZ_%s_PEDIA' % b['key'],
                 'TXT_KEY_BUILDING_HZ_%s_STRATEGY' % b['key']]
    for k in want:
        if k not in d:
            err('V7', 'missing text %s' % k)
    for k in keys:
        if k not in want:
            err('V7', 'text %s is not one the batch needs' % k)
    for k, e in texts:
        if any(ord(c) > 127 for c in e) or '%' in e:
            err('V7', '%s: non-ASCII or a percent sign' % k)
        if k.endswith('_STRATEGY') and re.search(r'\d', e):
            err('V7', '%s: a number in a strategy text' % k)
        if k.endswith('_PEDIA'):
            n = words(e)
            lo, hi = (90, 160) if k.startswith('TXT_KEY_BUILDING') else (80, 160)
            if not lo <= n <= hi:
                err('V7', '%s: %d words (window %d-%d)' % (k, n, lo, hi))


def v8_v9(art):
    rows = list(csv.DictReader(io.open(os.path.join(WM, 'art_WM.tsv'), encoding='utf-8'), delimiter='\t'))
    ids = dict((r['id'], r) for r in rows)
    for r in T.R:
        n = r['key'].lower()
        for rid, kind in (('hz_bonus_' + n, 'icon'), ('hz_glyph_' + n, 'glyph')):
            if rid not in ids or ids[rid]['kind'] != kind:
                err('V8', 'art_WM.tsv lacks %s (%s)' % (rid, kind))
    for b in T.B:
        rid = 'hz_' + b['key'].lower()
        if rid not in ids:
            err('V8', 'art_WM.tsv lacks %s' % rid)
    for r in rows:
        if not r.get('brief'):
            err('V8', 'art row %s without a brief' % r['id'])
    gl = list(csv.DictReader(io.open(os.path.join(WM, 'glyphs_WM.tsv'), encoding='utf-8'), delimiter='\t'))
    for g in gl:
        a = art.get('ART_DEF_' + g['bonus'])
        if a is None or val(a, 'FontButtonIndex') != g['font_index']:
            err('V8', 'glyphs_WM.tsv row %s disagrees with the art define' % g['bonus'])
    pp = os.path.join(WM, 'prospect_WM.tsv')
    if not os.path.isfile(pp):
        err('V8', 'prospect_WM.tsv missing')
    else:
        pr = [r['type'] for r in csv.DictReader(io.open(pp, encoding='utf-8'), delimiter='\t')]
        if pr != MINE:
            err('V8', 'prospect_WM.tsv rows %s differ from the bonus list' % pr)
    notes = io.open(os.path.join(WM, 'notes_WM.md'), encoding='utf-8').read()
    m = re.search(r'## Sources(.*?)(\n## |\Z)', notes, flags=re.S)
    if not m:
        err('V9', 'notes_WM.md has no "## Sources" section')
    else:
        src = m.group(1)
        for r in T.R:
            if r['name'] not in src:
                err('V9', 'no source entry naming %s' % r['name'])
        for b in T.B:
            if b['name'] not in src:
                err('V9', 'no source entry naming %s' % b['name'])


def main():
    bon, art = v1_v3()
    v4()
    v5(bon)
    v6()
    v7()
    v8_v9(art)
    for x in E:
        print('ERROR', x)
    for x in W:
        print('WARN ', x)
    print('WM VERIFY: ERRORS %d, WARNINGS %d' % (len(E), len(W)))
    return 1 if E else 0


if __name__ == '__main__':
    sys.exit(main())
