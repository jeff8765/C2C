# -*- coding: ascii -*-
"""Checker for batch FA (three religions): the rules of ENGINE_FACTS_R8_FAITH.md 6.1 / 6.3 and ROUND8_GUIDE 8.1 that
hz_validate.py does not know (it has no ReligionInfo kind yet). Read-only.

    python verify_fa.py
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
FA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(FA))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
NS = re.compile(r'\{.*?\}')
errors, warns = [], []


def err(m):
    errors.append(m)


def warn(m):
    warns.append(m)


def load(path):
    root = ET.parse(path).getroot()
    for e in root.iter():
        e.tag = NS.sub('', e.tag)
    return root


def txt(e, tag):
    x = e.find(tag)
    return x.text.strip() if x is not None and x.text else None


def blank_comments(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


MODS = os.path.join(FA, 'Modules', 'Horizons')
rel_root = load(os.path.join(MODS, 'Horizons_FA_CIV4ReligionInfo.xml'))
bld_root = load(os.path.join(MODS, 'Horizons_FA_CIV4BuildingInfos.xml'))
unit_root = load(os.path.join(MODS, 'Horizons_FA_CIV4UnitInfos.xml'))
art_root = load(os.path.join(MODS, 'Horizons_FA_CIV4ArtDefines_Unit.xml'))
merge_root = load(os.path.join(MODS, 'zDepend_Horizons_FA_CIV4UnitInfos.xml'))
gt_root = load(os.path.join(FA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FA_CIV4GameText.xml'))
TEXT = dict((txt(t, 'Tag'), txt(t, 'English')) for t in gt_root.iter('TEXT'))

rels = list(rel_root.iter('ReligionInfo'))
blds = list(bld_root.iter('BuildingInfo'))
units = list(unit_root.iter('UnitInfo'))

# ---------------------------------------------------------------- live data
live_rel_txt = blank_comments(io.open(os.path.join(ASSETS, 'XML', 'GameInfo', 'CIV4ReligionInfo.xml'), encoding='utf-8',
                                      errors='replace').read())
live_tgas = [int(x) for x in re.findall(r'<iTGAIndex>(\d+)</iTGAIndex>', live_rel_txt)]
m = re.search(r'<ReligionInfo>\s*<Type>RELIGION_SHINTO</Type>.*?</ReligionInfo>', live_rel_txt, re.S)
shinto_tags = [t for t in re.findall(r'<(\w+)>', m.group(0)) if t not in ('ReligionInfo', 'Flavor', 'FlavorType', 'iFlavor',
               'iGlobalReligionCommerce', 'iHolyCityCommerce', 'iStateReligionCommerce')]
live_tech_txt = blank_comments(io.open(os.path.join(ASSETS, 'XML', 'Technologies', 'CIV4TechInfos.xml'), encoding='utf-8',
                                       errors='replace').read())
live_techs = set(re.findall(r'<Type>(TECH_\w+)</Type>', live_tech_txt))
sb_txt = blank_comments(io.open(os.path.join(ASSETS, 'XML', 'Buildings', 'CIV4SpecialBuildingInfos.xml'), encoding='utf-8',
                                errors='replace').read())
class_tech = {}
for b in re.findall(r'<SpecialBuildingInfo>.*?</SpecialBuildingInfo>', sb_txt, re.S):
    t = re.search(r'<Type>(\w+)</Type>', b).group(1)
    tp = re.search(r'<TechPrereq>(\w+)</TechPrereq>', b)
    class_tech[t] = tp.group(1) if tp else None
cols = {}
for ln in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 1:
        cols[p[0]] = int(p[1])
import json
cost_base = dict((int(k), v) for k, v in json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))['cost_base'].items())

# techs_FA.tsv
tl = io.open(os.path.join(FA, 'techs_FA.tsv'), encoding='utf-8').read().splitlines()
th = tl[0].split('\t')
if th != ['type', 'name', 'era', 'leaf_under', 'advisor', 'flavors', 'effects', 'quote_source', 'note']:
    err('techs_FA.tsv header is %s' % th)
techrows = dict((d['type'], d) for d in (dict(zip(th, ln.split('\t'))) for ln in tl[1:] if ln.strip()))
for t, d in techrows.items():
    if t in live_techs:
        err('%s already exists in the live tech file (a known tech never founds in the old save)' % t)
    for p in d['leaf_under'].split():
        if p not in live_techs:
            err('%s hangs under %s, which is not a live technology' % (t, p))
# founding cost columns: the plan if it has them, else one column after the latest parent
plan = {}
pp = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
if os.path.exists(pp):
    pl = io.open(pp, encoding='utf-8').read().splitlines()
    ph = pl[0].split('\t')
    for ln in pl[1:]:
        d = dict(zip(ph, ln.split('\t')))
        plan[d.get('type')] = d
    # leaf rule: no technology of the plan may require a founding technology
    for d in plan.values():
        req = ' '.join([d.get('or', ''), d.get('and', '')])
        for t in techrows:
            if re.search(r'\b%s\b' % t, req):
                err('plan row %s requires founding technology %s (founding techs must stay leaves)' % (d.get('type'), t))
    for t in techrows:
        if t in plan:
            rb = plan[t].get('required_by', '').strip()
            if rb:
                err('plan gives founding technology %s required_by %s (must be a leaf)' % (t, rb))


def fcol(t):
    if t in plan and plan[t].get('cost_col', '').strip():
        return int(plan[t]['cost_col'])
    return max(cols[p] for p in techrows[t]['leaf_under'].split()) + 1


# ---------------------------------------------------------------- religions
tgas = []
relkeys = {}
for r in rels:
    t = txt(r, 'Type')
    relkeys[t] = r
    tags = [c.tag for c in r]
    if tags != shinto_tags:
        err('%s: tag order %s differs from live RELIGION_SHINTO %s' % (t, tags, shinto_tags))
    tga = txt(r, 'iTGAIndex')
    if tga is None:
        err('%s: no iTGAIndex (the engine would erase it)' % t)
    else:
        tgas.append(int(tga))
    tp = txt(r, 'TechPrereq')
    if tp not in techrows:
        err('%s: TechPrereq %s not in techs_FA.tsv' % (t, tp))
    for k, suf in (('Description', ''), ('Adjective', '_ADJECTIVE'), ('Civilopedia', '_PEDIA')):
        if txt(r, k) != 'TXT_KEY_' + str(tp) + suf:
            err('%s: <%s> should be TXT_KEY_%s%s (live convention)' % (t, k, tp, suf))
    for suf in ('', '_ADJECTIVE', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if 'TXT_KEY_%s%s' % (tp, suf) not in TEXT:
            err('%s: text TXT_KEY_%s%s missing' % (t, tp, suf))
    if TEXT.get('TXT_KEY_%s' % tp) != techrows.get(tp, {}).get('name'):
        err('%s: tech name text differs from techs_FA.tsv name' % t)
    for blk in ('GlobalReligionCommerces', 'HolyCityCommerces', 'StateReligionCommerces'):
        n = len(list(r.find(blk)))
        if n not in (3, 4):
            err('%s: %s has %d entries (gold, research, culture[, espionage])' % (t, blk, n))
    fu = txt(r, 'FreeUnit')
    if fu not in [txt(u, 'Type') for u in units]:
        err('%s: FreeUnit %s is not one of the batch missionaries' % (t, fu))
techs_used = [txt(r, 'TechPrereq') for r in rels]
if len(set(techs_used)) != len(techs_used):
    err('two religions share a founding technology (one religion per tech)')
if sorted(tgas) != [29, 30, 31]:
    err('TGA indices are %s, expected 29, 30, 31' % sorted(tgas))
if set(tgas) & set(live_tgas):
    err('TGA clash with live religions: %s' % sorted(set(tgas) & set(live_tgas)))
if max(live_tgas) != 28:
    warn('live TGA maximum is %d (expected 28): contiguity must be re-checked' % max(live_tgas))
# other round-8 religion batches (FB: 32-34)
for d in os.listdir(os.path.join(HZ, 'staging')):
    f = os.path.join(HZ, 'staging', d, 'Modules', 'Horizons', 'Horizons_%s_CIV4ReligionInfo.xml' % d)
    if d != 'FA' and os.path.exists(f):
        other = [int(x) for x in re.findall(r'<iTGAIndex>(\d+)</iTGAIndex>', blank_comments(io.open(f, encoding='utf-8').read()))]
        if set(other) & set(tgas):
            err('TGA clash with batch %s: %s' % (d, sorted(set(other) & set(tgas))))

# ---------------------------------------------------------------- buildings
btypes = dict((txt(b, 'Type'), b) for b in blds)
shrines = {}
classes = {}
for t, b in btypes.items():
    rel = txt(b, 'PrereqReligion') or txt(b, 'HolyCity')
    if rel not in relkeys:
        err('%s: not tied to an FA religion (PrereqReligion / HolyCity)' % t)
        continue
    if txt(b, 'ReligionType') != rel:
        err('%s: ReligionType should be %s' % (t, rel))
    if txt(b, 'HolyCity'):
        shrines.setdefault(rel, []).append(t)
        for need, val in (('GlobalReligionCommerce', rel), ('GreatPeopleUnitType', 'UNIT_PROPHET'), ('bNukeImmune', '1'),
                          ('iConquestProb', '100')):
            if txt(b, need) != val:
                err('%s: shrine needs <%s>%s' % (t, need, val))
        if txt(b, 'iCost') is not None:
            err('%s: shrine has an iCost (live shrines are built by the Great Prophet only)' % t)
        continue
    sb = txt(b, 'SpecialBuildingType')
    if sb:
        classes.setdefault(rel, set()).add(sb)
    # cost rule: max(founding col, class tech col, PrereqTech col)
    ftech = txt(relkeys[rel], 'TechPrereq')
    cc = [fcol(ftech)]
    if sb and class_tech.get(sb):
        cc.append(cols[class_tech[sb]])
    pt = txt(b, 'PrereqTech')
    if pt:
        cc.append(cols[pt])
    mult = 6 if txt(b, 'iMaxGlobalInstances') == '1' else 1
    exp = cost_base[max(cc)] * mult
    if int(txt(b, 'iCost')) != exp:
        err('%s: iCost %s, rule gives %d (column %d x%d)' % (t, txt(b, 'iCost'), exp, max(cc), mult))
    for blk in ('PrereqInCityBuildings', 'PrereqOrBuildings'):
        x = b.find(blk)
        if x is not None:
            for c in x:
                if c.text not in btypes and not c.text.startswith('BUILDING_') :
                    err('%s: %s names %s' % (t, blk, c.text))
                if c.text.startswith('BUILDING_HZ_') and c.text not in btypes:
                    err('%s: %s names %s, not in this batch' % (t, blk, c.text))
    if mult == 6:
        if txt(b, 'MovieDefineTag') != 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]:
            err('%s: World Wonder without its MovieDefineTag' % t)
for t in btypes:
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_%s%s' % (t, suf) not in TEXT:
            err('%s: text TXT_KEY_%s%s missing' % (t, t, suf))
expected = {'RELIGION_HZ_DREAMING': {'SPECIALBUILDING_MONASTERY_II', 'SPECIALBUILDING_CATHEDRAL_II'},
            'RELIGION_HZ_BON': {'SPECIALBUILDING_TEMPLE', 'SPECIALBUILDING_MONASTERY', 'SPECIALBUILDING_CATHEDRAL'},
            'RELIGION_HZ_MITHRAISM': {'SPECIALBUILDING_TEMPLE', 'SPECIALBUILDING_MONASTERY', 'SPECIALBUILDING_CATHEDRAL'}}
for rel in relkeys:
    if classes.get(rel, set()) != expected[rel]:
        err('%s: building classes %s, expected %s' % (rel, sorted(classes.get(rel, [])), sorted(expected[rel])))
    if len(shrines.get(rel, [])) != 1:
        err('%s: %d shrines (need exactly 1)' % (rel, len(shrines.get(rel, []))))

# ---------------------------------------------------------------- missionaries and art
art_types = dict((txt(a, 'Type'), a) for a in art_root.iter('UnitArtInfo'))
live_art = io.open(os.path.join(ASSETS, 'XML', 'Art', 'CIV4ArtDefines_Unit.xml'), encoding='utf-8', errors='replace').read()
for u in units:
    t = txt(u, 'Type')
    rel = txt(u, 'PrereqRelgion') or txt(u, 'PrereqReligion')
    if rel not in relkeys:
        err('%s: PrereqReligion %s' % (t, rel))
        continue
    if txt(u, 'DefaultUnitAI') != 'UNITAI_MISSIONARY':
        err('%s: DefaultUnitAI must be UNITAI_MISSIONARY' % t)
    spreads = [(txt(s, 'ReligionType'), txt(s, 'iReligionSpread')) for s in u.iter('ReligionSpread')]
    if spreads != [(rel, '80')]:
        err('%s: ReligionSpreads %s' % (t, spreads))
    pab = [c.text for c in u.find('PrereqAndBuildings')]
    if len(pab) != 1 or pab[0] not in btypes or txt(btypes[pab[0]], 'SpecialBuildingType') not in (
            'SPECIALBUILDING_MONASTERY', 'SPECIALBUILDING_MONASTERY_II'):
        err('%s: PrereqAndBuildings %s is not its religion\'s monastery' % (t, pab))
    elif txt(btypes[pab[0]], 'PrereqReligion') != rel:
        err('%s: its monastery belongs to another religion' % t)
    if txt(relkeys[rel], 'FreeUnit') != t:
        err('%s: not the FreeUnit of %s' % (t, rel))
    if txt(u, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('%s: FormationType' % t)
    eadt = [x.text for x in u.iter('EarlyArtDefineTag')]
    if eadt != ['ART_DEF_' + t]:
        err('%s: EarlyArtDefineTag %s' % (t, eadt))
    a = art_types.get('ART_DEF_' + t)
    if a is None:
        err('%s: no unit art define' % t)
    else:
        nif = txt(a, 'NIF')
        if ('<NIF>%s</NIF>' % nif) not in live_art:
            err('%s: NIF %s is not a live model' % (t, nif))
        if txt(a, 'Button') != 'Art/Interface/Buttons/Horizons/hz_%s.dds' % t[len('UNIT_HZ_'):].lower():
            err('%s: art Button %s' % (t, txt(a, 'Button')))
    for suf in ('', '_PEDIA'):
        if 'TXT_KEY_%s%s' % (t, suf) not in TEXT:
            err('%s: text missing %s' % (t, suf))

# ---------------------------------------------------------------- prophet merge
pm = list(merge_root.iter('UnitInfo'))
if len(pm) != 1 or txt(pm[0], 'Type') != 'UNIT_PROPHET':
    err('zDepend: expected one UNIT_PROPHET entry')
else:
    p = pm[0]
    if txt(p, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('zDepend: FormationType not restated')
    sp = set(txt(s, 'ReligionType') for s in p.iter('ReligionSpread'))
    if sp != set(relkeys):
        err('zDepend: ReligionSpreads %s' % sorted(sp))
    pb = set(c.text for c in p.find('Buildings'))
    if pb != set(sum(shrines.values(), [])):
        err('zDepend: Buildings %s vs shrines %s' % (sorted(pb), sorted(sum(shrines.values(), []))))
    extra = [c.tag for c in p if c.tag not in ('Type', 'ReligionSpreads', 'Buildings', 'FormationType')]
    if extra:
        err('zDepend: unexpected tags %s' % extra)

# ---------------------------------------------------------------- texts
names_seen = {}
for k, v in TEXT.items():
    if v is None:
        err('%s: empty text' % k)
        continue
    if any(ord(ch) > 126 for ch in v):
        err('%s: non-ASCII character' % k)
    for bad in ('%', '<', '>', '&', '--'):
        if bad in v:
            err('%s: forbidden %r' % (k, bad))
    if k.endswith('_QUOTE'):
        if not re.match(r'^".+" - \S.*$', v) or len(v) > 220:
            err('%s: quote format / length (%d): %s' % (k, len(v), v))
    if k.endswith('_PEDIA'):
        n = len(v.split())
        lo, hi = (120, 230) if k.startswith('TXT_KEY_TECH_') else (50, 200)
        if not lo <= n <= hi:
            warn('%s: %d words (expected %d-%d)' % (k, n, lo, hi))
# display names against every existing name and other staged batches
names_tsv = io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()
existing = {}
for ln in names_tsv[1:]:
    p = ln.split('\t')
    if len(p) > 2:
        existing.setdefault(p[2].strip().lower(), p[1])
my_names = [(k, TEXT[k]) for k in TEXT if not re.search(r'_(PEDIA|STRATEGY|QUOTE|ADJECTIVE)$', k)]
for k, v in my_names:
    if v.lower() in existing:
        err('%s: display name "%s" already exists (%s)' % (k, v, existing[v.lower()]))
staged_names = {}
for d in os.listdir(os.path.join(HZ, 'staging')):
    gdir = os.path.join(HZ, 'staging', d, 'XML', 'GameText', 'Modules', 'Horizons')
    if d == 'FA' or not os.path.isdir(gdir):
        continue
    for fn in os.listdir(gdir):
        if not fn.endswith('.xml'):
            continue
        t = io.open(os.path.join(gdir, fn), encoding='utf-8', errors='replace').read()
        for tag, eng in re.findall(r'<Tag>([^<]*)</Tag>\s*<English>([^<]*)</English>', t):
            if not re.search(r'_(PEDIA|STRATEGY|QUOTE|HELP|ADJECTIVE)$', tag) and len(eng) < 60:
                staged_names.setdefault(eng.strip().lower(), (d, tag))
for k, v in my_names:
    if v.lower() in staged_names:
        err('%s: display name "%s" also used by staged %s' % (k, v, staged_names[v.lower()]))
if len(set(v.lower() for k, v in my_names)) != len(my_names):
    err('duplicate display names inside the batch')

# ---------------------------------------------------------------- art requests
al = io.open(os.path.join(FA, 'art_FA.tsv'), encoding='utf-8').read().splitlines()
if al[0] != 'id\tkind\tsubject\tbrief':
    err('art_FA.tsv header')
arts = set(tuple(ln.split('\t')[:2]) for ln in al[1:])
for t, b in btypes.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in arts:
        err('art: no icon for %s' % t)
    if (txt(b, 'iMaxGlobalInstances') == '1' or txt(b, 'HolyCity')) and (i, 'splash') not in arts:
        err('art: no splash for %s' % t)
for u in units:
    if ('hz_' + txt(u, 'Type')[len('UNIT_HZ_'):].lower(), 'icon') not in arts:
        err('art: no icon for %s' % txt(u, 'Type'))
for r in rels:
    nm = txt(r, 'Button').rsplit('/', 1)[1][:-4]
    if (nm, 'icon') not in arts or (nm, 'glyph') not in arts:
        err('art: religion %s needs icon (+ _D twin) and glyph rows' % txt(r, 'Type'))
    tn = 'hz_tech_' + txt(r, 'TechPrereq')[len('TECH_HZ_'):].lower()
    if (tn, 'icon') not in arts:
        err('art: no tech icon %s' % tn)

print('verify_fa: %d religions, %d buildings, %d missionaries, %d texts' % (len(rels), len(blds), len(units), len(TEXT)))
for w in warns:
    print('  WARN  ' + w)
for e in errors:
    print('  ERROR ' + e)
print('verify_fa: %d errors, %d warnings' % (len(errors), len(warns)))
sys.exit(1 if errors else 0)
