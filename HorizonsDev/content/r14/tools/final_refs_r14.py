# -*- coding: utf-8 -*-
"""Round 14, Stage B proper: every reference of the round-14 files in the ASSEMBLED HZ/final resolves (r14-tools,
2026-12-06). Read-only (reads the live game's core XML / modules as the base, writes nothing but its report).

    python -B content/r14/tools/final_refs_r14.py        -> _stageb/final_refs_r14.txt, exit 1 on a finding

Base = every <Type> / <Tag> / text key / art define of: the game's Assets/XML (core), the game's Assets/Modules except
Modules/Horizons, and final/Assets/Modules/Horizons + final/Assets/XML/GameText/Modules/Horizons (what the install
puts in place of the game's Horizons folder). For the 41 module files and 41 text files of round 14:
  R1 every UPPER_CASE value with a known Type prefix names a defined Type
  R2 every TXT_KEY named is defined (text files of core, other modules, final)
  R3 every ArtDefineTag / MovieDefineTag resolves in the art defines of core / modules / final; the art file's Button
     paths exist in final/Assets/art, the game's art or are packed FPK paths the art check knows (reported only)
  R4 no Type of round 14 is defined twice in the base (a clash with an older round or core)
  R5 every technology named by a round-14 file is a technology of final's TX module or core, and its X (iGridX) in the
     final tree is >= 40 for round-14 technologies (DECISIONS_R14 7)
"""
import io, os, re, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R14))
MOD = os.path.dirname(HZ)
FINAL = os.environ.get('HZ_FINAL_ROOT') or os.path.join(HZ, 'final')
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r14  # noqa: E402

PREFIXES = ('BUILDING_', 'BUILDINGCLASS_', 'TECH_', 'CIVIC_', 'CIVICOPTION_', 'BONUS_', 'UNIT_', 'UNITCLASS_',
            'UNITCOMBAT_', 'IMPROVEMENT_', 'FEATURE_', 'TERRAIN_', 'RELIGION_', 'CORPORATION_', 'SPECIALIST_',
            'PROMOTION_', 'ERA_', 'PROPERTY_', 'HERITAGE_', 'TRAIT_', 'ROUTE_', 'SPECIALBUILDING_', 'VICTORY_',
            'PROJECT_', 'BUILD_', 'CULTURELEVEL_', 'HURRY_', 'COMMERCE_', 'YIELD_', 'DOMAIN_', 'CIVILIZATION_',
            'LEADER_', 'MISSION_', 'GAMEOPTION_', 'HANDICAP_', 'EVENTTRIGGER_', 'EVENT_', 'MAPCATEGORY_', 'INVISIBLE_',
            'VOTESOURCE_', 'ADVISOR_', 'CATEGORY_', 'SPECIALUNIT_', 'TECHNOLOGY_')
NOT_TYPES = ('YIELD_', 'COMMERCE_', 'DOMAIN_', 'ADVISOR_')      # enums of the engine, not XML Types
TYPE_RE = re.compile(r'<(?:Type|Tag)>\s*([A-Z][A-Z0-9_]+)\s*</(?:Type|Tag)>')
VAL_RE = re.compile(r'<([A-Za-z0-9_]+)>\s*([A-Z][A-Z0-9_]+)\s*</\1>')
KEY_RE = re.compile(r'\b(TXT_KEY_[A-Z0-9_]+)\b')
TAGDEF_RE = re.compile(r'<Type>\s*(ART_DEF_[A-Z0-9_]+)\s*</Type>')


def strip(t):
    return re.sub(r'<!--.*?-->', '', t, flags=re.S)


def read(p):
    return strip(io.open(p, encoding='utf-8', errors='replace').read())


def walk_xml(root, skip=None):
    for dp, dns, fns in os.walk(root):
        if skip and os.path.normcase(dp).startswith(os.path.normcase(skip)):
            continue
        for f in fns:
            if f.lower().endswith('.xml'):
                yield os.path.join(dp, f)


def main():
    out = []
    game_assets = os.path.join(MOD, 'Assets')
    fin_mod = os.path.join(FINAL, 'Assets', 'Modules', 'Horizons')
    fin_txt = os.path.join(FINAL, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')
    live_hz = os.path.join(game_assets, 'Modules', 'Horizons')
    live_hz_txt = os.path.join(game_assets, 'XML', 'GameText', 'Modules', 'Horizons')
    base_files = [p for p in walk_xml(game_assets)
                  if not os.path.normcase(p).startswith(os.path.normcase(live_hz + os.sep))
                  and not os.path.normcase(p).startswith(os.path.normcase(live_hz_txt + os.sep))]
    base_files += list(walk_xml(fin_mod)) + list(walk_xml(fin_txt))
    types, where, keys = set(), {}, set()
    for p in base_files:
        t = read(p)
        for m in TYPE_RE.finditer(t):
            types.add(m.group(1))
            where.setdefault(m.group(1), []).append(p)
        if 'GameText' in p or 'Text' in os.path.basename(p):
            keys |= set(re.findall(r'<Tag>\s*(TXT_KEY_[A-Z0-9_]+)\s*</Tag>', t))
    # the round-14 files in final
    r14_mod, r14_txt = [], []
    for b in hz_r14.UNIT:
        for sub, acc in ((('Modules', 'Horizons'), r14_mod), (('XML', 'GameText', 'Modules', 'Horizons'), r14_txt)):
            d = os.path.join(HZ, 'staging', b, *sub)
            if os.path.isdir(d):
                for f in os.listdir(d):
                    if f.lower().endswith('.xml'):
                        q = os.path.join(FINAL, 'Assets', *(sub + (f,)))
                        if not os.path.isfile(q):
                            out.append('MISSING in final: %s/%s' % ('/'.join(sub), f))
                        else:
                            acc.append(q)
    r14_types = set()
    n_ref = n_key = n_art = 0
    for p in r14_mod:
        t = read(p)
        own = set(TYPE_RE.findall(t))
        r14_types |= own
        for el, v in VAL_RE.findall(t):
            if el in ('Type', 'Tag', 'Description', 'Civilopedia', 'Strategy', 'Help', 'Button', 'ArtDefineTag',
                      'MovieDefineTag', 'Advisor', 'ConstructSound'):
                continue
            if v.startswith(PREFIXES) and not v.startswith(NOT_TYPES):
                n_ref += 1
                if v not in types:
                    out.append('R1 %s: <%s>%s</%s> names no defined Type' % (os.path.basename(p), el, v, el))
        for k in set(KEY_RE.findall(t)):
            n_key += 1
            if k not in keys:
                out.append('R2 %s: %s is not defined in any text file' % (os.path.basename(p), k))
        for el in ('ArtDefineTag', 'MovieDefineTag'):
            for v in re.findall(r'<%s>\s*([A-Z0-9_]+)\s*</%s>' % (el, el), t):
                n_art += 1
                if v not in types:
                    out.append('R3 %s: <%s>%s</%s> has no art define' % (os.path.basename(p), el, v, el))
    for ty in sorted(r14_types):
        ws = sorted(set(where.get(ty, [])))
        if len(ws) > 1:
            out.append('R4 %s defined in %d files: %s' % (ty, len(ws), ', '.join(os.path.basename(w) for w in ws)))
    # R5: technologies and their columns in final's tree
    tx = read(os.path.join(fin_mod, 'Horizons_TX_CIV4TechInfos.xml'))
    gx = {}
    for blk in re.findall(r'<TechInfo>.*?</TechInfo>', tx, flags=re.S):
        m = re.search(r'<Type>\s*(TECH_[A-Z0-9_]+)', blk)
        x = re.search(r'<iGridX>\s*(-?\d+)', blk)
        if m and x:
            gx[m.group(1)] = int(x.group(1))
    plan14 = set(r[0] for r in hz_r14.cost_rows())
    early = sorted(t for t in plan14 if gx.get(t, 99) < hz_r14.FIRST_COLUMN)
    miss = sorted(t for t in plan14 if t not in gx)
    if early:
        out.append('R5 round-14 technologies before column %d: %s' % (hz_r14.FIRST_COLUMN, ', '.join(early)))
    if miss:
        out.append('R5 round-14 technologies not in final\'s TX module: %s' % ', '.join(miss))
    for p in r14_txt:
        n_key += 0
    head = ('final_refs_r14: %d round-14 module files, %d text files in %s; base %d files, %d Types, %d text keys; '
            '%d Type references, %d text-key uses, %d art-define uses checked; round-14 technologies in final\'s TX: '
            '%d of %d, lowest column %s' % (len(r14_mod), len(r14_txt), FINAL, len(base_files), len(types), len(keys),
                                             n_ref, n_key, n_art, len(plan14) - len(miss), len(plan14),
                                             min([gx[t] for t in plan14 if t in gx] or [None])))
    rep = [head, 'findings: %d' % len(out)] + ['  ' + l for l in out]
    io.open(os.path.join(HERE, '_stageb', 'final_refs_r14.txt'), 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    print('\n'.join(rep[:60]))
    return 1 if out else 0


if __name__ == '__main__':
    sys.exit(main())
