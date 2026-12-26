# -*- coding: ascii -*-
"""Checker for Horizons batch AN (round 6): the rules of the natural-wonder batch that hz_validate.py cannot know.

    python verify_an.py            prints one line per failure and a final "verify_an: N failures" line

Reads the generated files (not the generator), the ROUND6_GUIDE AN table, the live terrain / soundscape XML and
names_existing_r6.tsv.
"""
import os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
AN = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AN))
MOD = os.path.dirname(HZ)

FEAT = os.path.join(AN, 'Modules', 'Horizons', 'Horizons_AN_CIV4FeatureInfos.xml')
TEXT = os.path.join(AN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AN_CIV4GameText.xml')
ART = os.path.join(AN, 'art_AN.tsv')
GUIDE = os.path.join(HZ, 'content', 'ROUND6_GUIDE.md')
TERRAIN = os.path.join(MOD, 'Assets', 'XML', 'Terrain', 'CIV4TerrainInfos.xml')
SOUND = os.path.join(MOD, 'Assets', 'XML', 'Audio', 'AudioSoundscapeScripts.xml')
NAMES = os.path.join(HZ, 'content', 'r6', 'names_existing_r6.tsv')

FEAT_HEAD = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<Civ4FeatureInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">']
TEXT_HEAD = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
             'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

ALLOWED = {'Type', 'Description', 'Civilopedia', 'ArtDefineTag', 'YieldChanges', 'iMovement', 'iSeeThrough', 'bNoCity',
           'bNoImprovement', 'bNoBonus', 'bNukeImmune', 'bIgnoreTerrainCulture', 'TerrainBooleans',
           'WorldSoundscapeAudioScript', 'bRequiresFlatlands', 'bNoCoast', 'bCoastalOnly', 'bNoRiver',
           'iDefense', 'iHealthPercent', 'bCountsAsPeak', 'iTurnDamage', 'PropertyManipulators', 'iAppearance'}
# bAddsFreshWater: review A AN-2 - it only makes the wonder's own plot fresh and misleads in the help text.
FORBIDDEN = {'iDisappearance', 'iGrowth', 'iSpread', 'bImpassable', 'bAddsFreshWater'}
# Land wonders without bRequiresFlatlands (review A AN-1): the bCountsAsPeak wonders (checked below) and these.
HILLS_OK = {'HEAVEN_LAKE'}
# Guide terrains dropped on purpose (review A AN-3): SEA plots never touch land, so with bCoastalOnly they are dead.
DROPS_OK = {'MAELSTROM': {'TERRAIN_SEA_POLAR', 'TERRAIN_SEA'}, 'TWELVE_APOSTLES': {'TERRAIN_SEA'},
            'GREAT_BLUE_HOLE': {'TERRAIN_SEA_TROPICAL'}}
MUST_ONE = ('iSeeThrough', 'bNoCity', 'bNoImprovement', 'bNoBonus', 'bNukeImmune', 'bIgnoreTerrainCulture')
WATER_PREFIX = ('TERRAIN_COAST', 'TERRAIN_SEA', 'TERRAIN_OCEAN', 'TERRAIN_TRENCH', 'TERRAIN_LAKE')
COAST_TERRAINS = ('TERRAIN_COAST', 'TERRAIN_COAST_POLAR', 'TERRAIN_COAST_TROPICAL')

fails = []


def fail(where, msg):
    fails.append('%s: %s' % (where, msg))


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def guide_table():
    """The AN table of the guide: {NAME: (display, [terrains], water?)}."""
    s = open(GUIDE, encoding='utf-8').read()
    sec = s[s.index('### AN - Wonders of nature, Earth'):s.index('### AS - Wonders of the Solar System')]
    out = {}
    for line in sec.splitlines():
        m = re.match(r'\|\s*([A-Z_]+)\s*\|\s*([^|]+?)\s*\|\s*[^|]+\|\s*([^|]+?)\s*\|', line)
        if m and m.group(1) != 'NAME':
            terr = m.group(3)
            out[m.group(1)] = (m.group(2), re.findall(r'[A-Z_]{3,}', terr.replace('(water)', '')), '(water)' in terr)
    return out


def main():
    G = guide_table()
    if len(G) != 28:
        fail('guide', 'AN table has %d rows, expected 28' % len(G))
    terrains = set(re.findall(r'<Type>(TERRAIN_[A-Z_]+)</Type>', open(TERRAIN, encoding='utf-8', errors='replace').read()))
    water_terrains = {t for t in terrains if t.startswith(WATER_PREFIX)}
    sounds = set(re.findall(r'<ScriptID>(ASSS_[A-Z_]+)</ScriptID>', open(SOUND, encoding='utf-8', errors='replace').read()))
    if not sounds:
        sounds = set(re.findall(r'(ASSS_[A-Z_]+)', open(SOUND, encoding='utf-8', errors='replace').read()))

    # ---------------------------------------------------------------- FeatureInfos
    raw = open(FEAT, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        fail('features', 'file is not ASCII')
    lines = raw.decode('ascii', 'replace').splitlines()
    if lines[0] != FEAT_HEAD[0] or FEAT_HEAD[1] not in lines[:4]:
        fail('features', 'header differs from ENGINE_FACTS A2')
    root = strip_ns(ET.fromstring(raw))
    if root.tag != 'Civ4FeatureInfos' or root.find('FeatureInfos') is None:
        fail('features', 'root must be Civ4FeatureInfos/FeatureInfos')
    infos = root.findall('FeatureInfos/FeatureInfo')
    types = [fi.findtext('Type') for fi in infos]
    want = ['FEATURE_PLATY_HZ_NW_' + n for n in G]
    if sorted(types) != sorted(want):
        fail('features', 'Types differ from the guide: missing %s, extra %s' % (sorted(set(want) - set(types)),
                                                                              sorted(set(types) - set(want))))
    if len(types) != len(set(types)):
        fail('features', 'duplicate Types')
    peaks, totals = [], {}
    for fi in infos:
        t = fi.findtext('Type')
        n = t[len('FEATURE_PLATY_HZ_NW_'):]
        tags = [c.tag for c in fi]
        if len(tags) != len(set(tags)):
            fail(t, 'a tag appears twice')
        for tag in tags:
            if tag in FORBIDDEN:
                fail(t, 'forbidden tag ' + tag)
            elif tag not in ALLOWED:
                fail(t, 'tag not allowed by the guide: ' + tag)
        if '_PLATY_' not in t:
            fail(t, 'Type lacks _PLATY_')
        if fi.findtext('Description') != 'TXT_KEY_FEATURE_HZ_NW_' + n:
            fail(t, 'Description key')
        if fi.findtext('Civilopedia') != 'TXT_KEY_FEATURE_HZ_NW_' + n + '_PEDIA':
            fail(t, 'Civilopedia key')
        if fi.findtext('ArtDefineTag') != 'ART_DEF_FEATURE_HZ_NW_' + n:
            fail(t, 'ArtDefineTag')
        if fi.findtext('iAppearance') != '-1':
            fail(t, 'iAppearance must be -1 (else CvGame::normalizeAddExtras copies the wonder onto start plots)')
        for tag in MUST_ONE:
            if fi.findtext(tag) != '1':
                fail(t, '%s must be 1' % tag)
        yc = fi.find('YieldChanges')
        ys = [int(y.text) for y in yc] if yc is not None else []
        if yc is None or [y.tag for y in yc] != ['iYieldChange'] * 3:
            fail(t, 'YieldChanges needs exactly three iYieldChange (F, P, C; the live child name)')
            ys = (ys + [0, 0, 0])[:3]
        if any(y < 0 for y in ys):
            fail(t, 'negative yield')
        tot = sum(ys)
        totals[t] = tot
        if not 2 <= tot <= 5:
            fail(t, 'yield total %d outside 2..5' % tot)
        if ys[2] < max(ys[0], ys[1]):
            fail(t, 'commerce must be the largest yield (mostly commerce) %s' % ys)
        if ys[0] <= 0 and ys[1] <= 0:
            fail(t, 'no food and no production: CvGame::normalizeRemoveBadFeatures deletes it near a start (review A AN-7)')
        mv = fi.findtext('iMovement')
        if mv not in ('1', '2'):
            fail(t, 'iMovement must be 1 or 2')
        terr = [tb.findtext('TerrainType') for tb in fi.findall('TerrainBooleans/TerrainBoolean')]
        if not 1 <= len(terr) <= 5:
            fail(t, '%d terrains' % len(terr))
        for tb in fi.findall('TerrainBooleans/TerrainBoolean'):
            if tb.findtext('bTerrain') != '1':
                fail(t, 'bTerrain must be 1')
        for tt in terr:
            if tt not in terrains:
                fail(t, 'terrain %s not in live CIV4TerrainInfos.xml' % tt)
            if tt in ('TERRAIN_SUN', 'TERRAIN_ORBIT'):
                fail(t, 'never list ' + tt)
        if len(terr) != len(set(terr)):
            fail(t, 'terrain listed twice')
        gname, gterr, gwater = G.get(n, ('', [], False))
        water = all(tt in water_terrains for tt in terr)
        if any(tt in water_terrains for tt in terr) and not water:
            fail(t, 'mixes land and water terrains')
        if water != gwater:
            fail(t, 'water/land differs from the guide')
        if water:
            if terr and terr[0] not in COAST_TERRAINS:
                fail(t, 'water wonder must list a coast terrain first')
            if mv != '2':
                fail(t, 'water wonder: iMovement 2 (ships may enter)')
            if fi.find('bRequiresFlatlands') is not None:
                fail(t, 'water wonder with bRequiresFlatlands')
            if any(tt.startswith('TERRAIN_SEA') for tt in terr) and fi.findtext('bCoastalOnly') == '1':
                fail(t, 'SEA terrain is dead with bCoastalOnly (SEA never touches land)')
        else:
            may_hill = fi.findtext('bCountsAsPeak') == '1' or n in HILLS_OK
            if fi.findtext('bRequiresFlatlands') != '1' and not may_hill:
                fail(t, 'land wonder needs bRequiresFlatlands 1')
            if fi.findtext('bRequiresFlatlands') == '1' and may_hill:
                fail(t, 'peak / hill wonder should not require flatlands (review A AN-1)')
            if fi.find('bNoCoast') is not None:
                fail(t, 'bNoCoast removed by review A AN-1 (it also refuses lakeside plots)')
        dropped = [x for x in ('TERRAIN_' + g for g in gterr) if x not in terr and x not in DROPS_OK.get(n, ())]
        if dropped:
            fail(t, 'guide terrain(s) dropped without a note: %s' % dropped)
        if fi.findtext('bCountsAsPeak') == '1':
            peaks.append(t)
            if water:
                fail(t, 'peak on water')
        snd = fi.findtext('WorldSoundscapeAudioScript')
        if snd not in sounds:
            fail(t, 'soundscape %s not defined in AudioSoundscapeScripts.xml' % snd)
        for tag, lo, hi in (('iDefense', 0, 50), ('iHealthPercent', 0, 100), ('iTurnDamage', 0, 15)):
            v = fi.findtext(tag)
            if v is not None and not lo <= int(v) <= hi:
                fail(t, '%s %s outside %d..%d' % (tag, v, lo, hi))
        for tag in ('bNoCoast', 'bCoastalOnly', 'bNoRiver', 'bAddsFreshWater', 'bRequiresFlatlands', 'bCountsAsPeak'):
            v = fi.findtext(tag)
            if v is not None and v != '1':
                fail(t, '%s written as %s (write only 1)' % (tag, v))
    if not 3 <= len(peaks) <= 4:
        fail('features', '%d bCountsAsPeak wonders, guide wants 3 or 4' % len(peaks))
    others = [v for k, v in totals.items() if k not in peaks]
    for p in peaks:
        if others and totals[p] <= max(others):
            fail(p, 'peak wonder must out-yield every other wonder (it is closed until Mountaineering)')

    # ---------------------------------------------------------------- game text
    raw = open(TEXT, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        fail('text', 'file is not ASCII')
    tl = raw.decode('ascii', 'replace').splitlines()
    if tl[0] != TEXT_HEAD[0] or tl[1] != TEXT_HEAD[1]:
        fail('text', 'header differs from the installed Horizons text files')
    body = raw.decode('ascii', 'replace')
    for m in re.finditer(r'<English>(.*?)</English>', body, re.S):
        if re.search(r'[%<>]|&', m.group(1)):
            fail('text', 'forbidden character (percent, angle bracket or ampersand) in: %s...' % m.group(1)[:40])
    troot = strip_ns(ET.fromstring(raw))
    texts = {}
    for te in troot.findall('TEXT'):
        k = te.findtext('Tag')
        if k in texts:
            fail('text', 'duplicate key ' + k)
        texts[k] = te.findtext('English') or ''
    want_keys = set()
    for n, (disp, _, _) in G.items():
        k = 'TXT_KEY_FEATURE_HZ_NW_' + n
        want_keys |= {k, k + '_PEDIA'}
        if texts.get(k) != disp:
            fail(k, 'display name %r differs from the guide %r' % (texts.get(k), disp))
        p = texts.get(k + '_PEDIA')
        if p is None:
            fail(k + '_PEDIA', 'missing')
            continue
        wc = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", p))   # same count as hz_validate._words ("2,744" = 2)
        if not 70 <= wc <= 120:
            fail(k + '_PEDIA', '%d words (70-120)' % wc)
        if re.search(r'\bdiscovered by\b', p, re.I):
            fail(k + '_PEDIA', 'says "discovered by"')
        if p != p.strip() or '  ' in p:
            fail(k + '_PEDIA', 'stray whitespace')
    extra = set(texts) - want_keys
    if extra:
        fail('text', 'keys not belonging to the batch: %s' % sorted(extra))

    # ---------------------------------------------------------------- art requests
    raw = open(ART, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        fail('art', 'file is not ASCII')
    rows = raw.decode('ascii', 'replace').rstrip('\n').split('\n')
    if rows[0] != 'id\tkind\tsubject\tbrief':
        fail('art', 'header must be id<TAB>kind<TAB>subject<TAB>brief')
    rows = rows[1:]
    if len(rows) != 84:
        fail('art', '%d rows, expected 84' % len(rows))
    seen = set()
    for i, r in enumerate(rows, 2):
        c = r.split('\t')
        if len(c) != 4 or not all(x.strip() for x in c):
            fail('art', 'line %d: needs 4 non-empty columns' % i)
            continue
        if (c[0], c[1]) in seen:
            fail('art', 'line %d: duplicate %s %s' % (i, c[0], c[1]))
        seen.add((c[0], c[1]))
        if len(c[2].split()) > 6:
            fail('art', 'line %d: subject longer than about five words' % i)
        minw = {'model': 80, 'icon': 10, 'splash': 30}.get(c[1])
        if minw is None:
            fail('art', 'line %d: kind %s' % (i, c[1]))
        elif len(c[3].split()) < minw:
            fail('art', 'line %d: %s brief too short (%d words)' % (i, c[1], len(c[3].split())))
    for n in G:
        for k in ('model', 'icon', 'splash'):
            if ('hz_nw_' + n.lower(), k) not in seen:
                fail('art', 'missing %s row for hz_nw_%s' % (k, n.lower()))
    for (aid, k) in seen:
        if aid[len('hz_nw_'):].upper() not in G:
            fail('art', 'unknown id ' + aid)

    # ---------------------------------------------------------------- names
    if os.path.exists(NAMES):
        taken_types, taken_names = set(), {}
        for line in open(NAMES, encoding='utf-8', errors='replace').read().splitlines()[1:]:
            c = line.split('\t')
            if len(c) >= 3:
                taken_types.add(c[1])
                taken_names.setdefault(c[2].strip().lower(), c[1])
        for n, (disp, _, _) in G.items():
            if 'FEATURE_PLATY_HZ_NW_' + n in taken_types:
                fail(n, 'Type already exists in the game')
            if disp.lower() in taken_names:
                fail(n, 'display name already used by ' + taken_names[disp.lower()])

    for f in fails:
        print('FAIL', f)
    print('verify_an: %d wonders, %d text keys, %d art rows, %d peaks - %d failures' % (
        len(infos), len(texts), len(rows), len(peaks), len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
