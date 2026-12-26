# -*- coding: ascii -*-
"""Checker for Horizons batch ID (round 11 "Grandeur"): the GENERATED civic files against the live game XML (rounds
1-10 installed) and the round's rules. Independent of gen_id.py's table: it reads the staged XML.

    python verify_id.py            all checks; ends with  ERRORS: n   WARNINGS: m
    python verify_id.py --tables   also writes compare_ID.md (each category: the new civics between their live
                                   neighbours, every line, and a rough AI rating by CvPlayerAI::AI_civicValue's formulas)

Read-only outside staging\\ID\\_work. Helpers imported READ-ONLY from round 8's model batch staging\\VA\\_work
(live_va.Live = index of the live game XML; verify_va: whitelist, forbidden tags, sane ranges, AI estimate).
Rules (AUTHOR_BRIEF_R11, the coordinator's task for ID, PRIMER 4.6, ENGINE_FACTS_R7_CIVIC, DECISIONS_R11 3 / 6):
  A  files present, ASCII, well-formed, right roots; text file = TEXT entries of Tag + English only
  B  every tag on the whitelist and every element path one that live civics use; nothing forbidden; no tag twice;
     positional lists complete
  C  every type name resolves against the LIVE game exactly (buildings, properties, flavours, upkeeps, options, hurries,
     specialists, celebration text keys); a round-11 building is an ERROR (civics name live Types only)
  D  TechPrereq = the planned technology if TECH_PLAN_R11.tsv holds it, else the plan row's live fallback; live ones
     enabled; new-grid column >= 25 (cut-off); era within the plan's intent is printed
  E  CivicOptionType is a live option; no tech-less civic (old options only)
  F  Types CIVIC_HZ_*, unique, not live, not staged by another batch
  G  the plan: the ID rows of CIVICS_PLAN_R11.tsv minus exactly the three drops (one each in Government, Rule, Economy);
     option and Type as planned; display name as planned except the documented renames
  H  texts: name / pedia / strategy keys for every civic and nothing else, not live, ASCII, no percent / angle brackets /
     ampersand / double hyphen; pedia 90-150 words; strategy 1-2 sentences, no digits, at most 45 words
  I  value ranges of the engine notes' whitelist table by era class -> WARNING (documented precedents -> NOTE)
  J  art_ID.tsv: header id kind subject brief; one icon row per civic, id hz_civic_<name>
  K  design: an upkeep; 2-4 effect lines (distance / city-count maintenance and the bStateReligion permission not
     counted); iInflation absent; at least one line the AI sees
  L  anarchy = the most common non-zero iAnarchyLength among the live non-default civics of the option
  M  iAIWeight 0 or 2..10; a civic with a property line or an AI-blind main line has 2..10
  N  alive: every building named is live, its PrereqTech at or before the civic's column, not obsolete before it
     (new grid); replacement links reported
  O  category counts after the batch: Government, Rule, Economy exactly 21 (live + all staged round-11 civic batches)
  P  sidegrade: for each civic its nearest live non-default neighbours in the option (below and above, new-grid
     columns, within two eras): ERROR if the new civic is at least as good on every line and better on one (a strict
     upgrade) or the reverse (a trap)
"""
import collections, csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ID = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(ID))
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, os.path.join(HZ, 'staging', 'VA', '_work'))
import live_va as L                     # noqa: E402  read-only
import verify_va as V                   # noqa: E402  read-only (constants and the AI estimate)
from lxml import etree                  # noqa: E402

BATCH = 'ID'
F_CIV = os.path.join(ID, 'Modules', 'Horizons', 'Horizons_ID_CIV4CivicInfos.xml')
F_TXT = os.path.join(ID, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_ID_CIV4GameText.xml')
F_ART = os.path.join(ID, 'art_ID.tsv')
PLAN = os.path.join(R11, 'civics', 'CIVICS_PLAN_R11.tsv')
TECH_PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
TECHS_LIVE = os.path.join(R11, 'scout', 'r11-scout-state', 'techs_live.tsv')

DROPS = {'CIVIC_HZ_DELIBERATIVE_DEMOCRACY': 'CIVICOPTION_GOVERNMENT', 'CIVIC_HZ_HOME_RULE': 'CIVICOPTION_RULE',
         'CIVIC_HZ_DISTRIBUTED_MANUFACTURING': 'CIVICOPTION_ECONOMY'}
RENAMES = {'CIVIC_HZ_CONDOTTIERI': 'Condotta'}     # "Condottieri" = the unit UNIT_HZ_CONDOTTIERI staged first by RW
TARGET_21 = ('CIVICOPTION_GOVERNMENT', 'CIVICOPTION_RULE', 'CIVICOPTION_ECONOMY')
ROUND11_CIVIC_BATCHES = ('IA', 'IB', 'IC', 'ID', 'IE')
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH',
        'TRANSHUMAN', 'GALACTIC']
# documented precedents for values outside the engine notes' table (rule I): (tag, value) -> live civic that has it
PRECEDENT = {('iOtherAreaMaintenanceModifier', -15): 'CIVIC_HZ_HIGH_FRONTIER (round 7, iOtherAreaMaintenanceModifier -15)'}
NOT_COUNTED = set(V.MAINT) | {'bStateReligion'}
WIDE = 15                      # rule P's wider window (columns) for warnings
UPKEEP_RANK = {'UPKEEP_LOW': 1, 'UPKEEP_MEDIUM': 2, 'UPKEEP_HIGH': 3, 'UPKEEP_EXTREME': 4}
# rule P: tags where a smaller number is better
LOWER_BETTER = set(['iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
                    'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iWarWearinessModifier',
                    'iCivicPercentAnger', 'iInflation', 'iPopulationgrowthratepercentage', 'iMilitaryUnitUpkeepMod',
                    'iCivilianUnitUpkeepMod', 'iHurryCostModifier', 'iHurryInflationModifier', 'iCityOverLimitUnhappy',
                    'iTaxRateUnhappiness', 'iForeignerUnhappyPercent'])
BAD_FLAGS = set(['bNoForeignTrade', 'bNoCorporations', 'bNoForeignCorporations', 'bNoNonStateReligionSpread'])
IGNORE_P = set(V.IDENTITY + V.META + V.REV + ['Help', 'TechPrereq', 'bStateReligion', 'iAnarchyLength', 'iAIWeight', 'Flavors',
                                              'WeLoveTheKing', 'iCityLimit', 'fRevIdxNationalityMod', 'fRevIdxBadReligionMod',
                                              'fRevIdxGoodReligionMod', 'fRevViolentMod', 'iRevIdxDistanceModifier',
                                              'iRevIdxHolyCityGood', 'iRevIdxHolyCityBad', 'bFreeSpeech', 'bDisallowInquisitions',
                                              'bAllowInquisitions', 'iLandmarkHappiness', 'iCorporationSpreadRate',
                                              'CivicAttitudeChanges', 'iAttitudeShareMod', 'Categories', 'bGraphicalOnly'])


class Report(V.Report):
    pass


def tsv(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def ival(el):
    try:
        return int((el.text or '0').strip())
    except (ValueError, AttributeError):
        return None


# ---------------------------------------------------------------------------------------------------------- techs / grid
def tech_info():
    """-> plan {type: (era, col)} round-11 rows; live {type: (era, col, disabled)} on the new grid"""
    plan = {r['type']: (r['era'].upper(), int(r['x_new'])) for r in tsv(TECH_PLAN) if r.get('round') == '11'}
    grid = {r['type']: int(r['x_new']) for r in tsv(GRID)}
    live = {}
    for r in tsv(TECHS_LIVE):
        if r['type'] in grid:
            live[r['type']] = (r['era'].upper(), grid[r['type']], r.get('dis') == '1')
    return plan, live, grid


def era_ix(e):
    e = (e or '').upper().replace('C2C_ERA_', '')
    return ERAS.index(e) if e in ERAS else None


# ---------------------------------------------------------------------------------------------------------- goodness (rule P)
def goodness(d):
    """civic element dict tag -> element  ->  {key: number, larger = better for the owner}, unknown -> {key: 'x'}"""
    g = {}
    for tag, el in d.items():
        if tag in IGNORE_P or tag.startswith(('iRev', 'fRev')):
            continue
        if tag == 'Upkeep':
            g['Upkeep'] = -UPKEEP_RANK.get((el.text or '').strip(), 0)
            continue
        kids = V.kids(el)
        if not kids:
            v = ival(el)
            if v is None:
                g[tag] = 'x'
            elif v:
                if tag in BAD_FLAGS:
                    g[tag] = -v
                elif tag.startswith('b'):
                    g[tag] = v
                else:
                    g[tag] = -v if tag in LOWER_BETTER else v
            continue
        if tag == 'PropertyManipulators':
            for p, v, ps in V.prop_list(el):
                if v:
                    g['prop:' + p] = -v if p != 'PROPERTY_EDUCATION' else v
            continue
        if all(not V.kids(c) for c in kids):      # positional list of numbers
            vals = V.ints(el)
            for i, v in enumerate(vals):
                if v:
                    g['%s[%d]' % (tag, i)] = v
            continue
        pairs = V.pair_list(el)
        if pairs and all(n is not None for t, n in pairs):
            for t, n in pairs:
                if n:
                    g['%s:%s' % (tag, t)] = n
        else:
            g[tag] = 'x'
    return g


def compare(a, b):
    """-> (a better somewhere, b better somewhere) over the union of keys"""
    ab = bb = False
    for k in set(a) | set(b):
        va, vb = a.get(k, 0), b.get(k, 0)
        if va == 'x' or vb == 'x':
            if va == 'x':
                ab = True
            if vb == 'x':
                bb = True
            continue
        if va > vb:
            ab = True
        elif vb > va:
            bb = True
    return ab, bb


# ---------------------------------------------------------------------------------------------------------- main
def main(argv):
    rep = Report()
    live = L.Live()
    plan_t, live_t, grid = tech_info()

    rc = V.parse_strict(F_CIV, rep, 'CivicInfos')
    rt = V.parse_strict(F_TXT, rep, 'GameText')
    if rc is None or rt is None:
        return finish(rep)
    if L.ln(rc) != 'Civ4CivicInfos' or not rc.tag.startswith('{x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml}'):
        rep.err('CivicInfos', 'root must be Civ4CivicInfos in x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml')
    if L.ln(rt) != 'Civ4GameText':
        rep.err('GameText', 'root must be Civ4GameText')
    for f in os.listdir(os.path.join(ID, 'Modules', 'Horizons')):
        if f not in ('Horizons_ID_CIV4CivicInfos.xml',):
            rep.err(f, 'unexpected module file (ID adds civics only, no option, no merge entry)')

    # ---- texts (A, H)
    texts = collections.OrderedDict()
    for te in V.kids(rt):
        if L.ln(te) != 'TEXT':
            rep.err('GameText', 'unexpected element <%s>' % L.ln(te))
            continue
        names = [L.ln(c) for c in V.kids(te)]
        if names != ['Tag', 'English']:
            rep.err('GameText', 'a TEXT must hold exactly Tag then English (found %s)' % names)
            continue
        k = (te[0].text or '').strip()
        if k in texts:
            rep.err(k, 'text key twice')
        texts[k] = te[1].text or ''
    live_texts = live.texts()
    for k, v in texts.items():
        if k in live_texts:
            rep.err(k, 'text key already exists in the game')
        if any(ord(ch) > 126 or ord(ch) < 32 for ch in v):
            rep.err(k, 'non-ASCII or control character')
        for ch in '%<>&':
            if ch in v:
                rep.err(k, 'forbidden character %r' % ch)
        if '--' in v:
            rep.err(k, 'double hyphen')
        if v != v.strip() or '  ' in v:
            rep.err(k, 'stray white space')
        if not k.startswith('TXT_KEY_CIVIC_HZ_'):
            rep.err(k, 'text key outside TXT_KEY_CIVIC_HZ_*')

    # ---- live references
    civ_live = live.infos('civic')
    opt_live = live.types('civicoption')
    bld_live = live.infos('building')
    refs = {'BuildingType': bld_live, 'PropertyType': live.types('property'), 'FlavorType': live.flavors(),
            'SpecialistType': live.types('specialist'), 'HurryType': live.types('hurry'), 'UnitType': live.types('unit'),
            'UnitCombatType': live.types('unitcombat'), 'ImprovementType': live.types('improvement')}
    upkeeps = live.types('upkeep')
    live_paths = set()
    for t, (e, f) in civ_live.items():
        for p, c in V.paths(e):
            live_paths.add(p)

    # ---- plan
    plan_rows = [r for r in tsv(PLAN) if r['batch'] == BATCH]
    plan_by_type = {r['type']: r for r in plan_rows}

    root = V.kids(rc)
    if len(root) != 1 or L.ln(root[0]) != 'CivicInfos':
        rep.err('CivicInfos', 'expected exactly one <CivicInfos>')
        return finish(rep)
    civics = []
    for e in V.kids(root[0]):
        if L.ln(e) != 'CivicInfo':
            rep.err('CivicInfos', 'unexpected element <%s>' % L.ln(e))
            continue
        d, dup = V.civic_dict(e)
        t = L.kidtxt(e, 'Type', '?')
        for n in dup:
            rep.err(t, 'tag <%s> twice' % n)
        civics.append((t, e, d))

    types = [t for t, e, d in civics]
    other_types = {}
    bld_staged = {}
    for b in sorted(os.listdir(os.path.join(HZ, 'staging'))):
        if b == BATCH or len(b) != 2:
            continue
        mdir = os.path.join(HZ, 'staging', b, 'Modules')
        if not os.path.isdir(mdir):
            continue
        for base, dirs, files in os.walk(mdir):
            for f in files:
                if f.lower().endswith('.xml'):
                    try:
                        r = L.parse(os.path.join(base, f))
                    except Exception:
                        continue
                    for x in r.iter():
                        if L.ln(x) == 'Type' and x.text:
                            other_types.setdefault(x.text.strip(), b)
                            if L.ln(x.getparent()) == 'BuildingInfo':
                                bld_staged.setdefault(x.text.strip(), x.getparent())

    used_keys = set()
    by_option = collections.defaultdict(list)
    for t, e, d in civics:
        # F
        if types.count(t) > 1:
            rep.err(t, 'Type twice in this file')
        if not t.startswith('CIVIC_HZ_'):
            rep.err(t, 'Type must start with CIVIC_HZ_')
        if t in civ_live:
            rep.err(t, 'LIVE civic: a module entry would merge into it (trap 6)')
        if t in other_types and other_types[t] != BATCH:
            rep.err(t, 'Type also staged by batch %s' % other_types[t])
        # B
        for tag in d:
            if tag in V.FORBIDDEN:
                rep.err(t, '<%s> is forbidden (%s)' % (tag, V.FORBIDDEN_WHY.get(tag, 'Do NOT use list')))
            elif tag not in V.WHITELIST:
                rep.err(t, '<%s> is not on the whitelist' % tag)
        for p, c in V.paths(e):
            if p not in live_paths:
                rep.err(t, 'element path <%s> is used by no live civic' % p)
            if len(c) == 0 and not (c.text or '').strip():
                rep.err(t, '<%s> is empty' % p)
        for tag, n in (('YieldModifiers', 3), ('CapitalYieldModifiers', 3), ('TradeYieldModifiers', 3), ('CommerceModifiers', 4),
                       ('CapitalCommerceModifiers', 4), ('SpecialistExtraCommerces', 4)):
            if tag in d:
                vals = V.ints(d[tag])
                if len(vals) != n:
                    rep.err(t, '<%s> must hold %d values' % (tag, n))
                elif not any(vals):
                    rep.err(t, '<%s> is all zeros' % tag)
        # identity
        k = 'TXT_KEY_' + t
        for tag, want in (('Description', k), ('Civilopedia', k + '_PEDIA'), ('Strategy', k + '_STRATEGY')):
            if L.kidtxt(e, tag) != want:
                rep.err(t, '<%s> must be %s' % (tag, want))
            if want not in texts:
                rep.err(t, 'text %s missing' % want)
            used_keys.add(want)
        key = t[len('CIVIC_HZ_'):].lower()
        if L.kidtxt(e, 'Button') != 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % key:
            rep.err(t, '<Button> must be Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % key)
        # E
        opt = L.kidtxt(e, 'CivicOptionType')
        if opt not in opt_live:
            rep.err(t, 'CivicOptionType %r is not a live option' % opt)
        by_option[opt].append(t)
        # C
        up = L.kidtxt(e, 'Upkeep')
        if up not in upkeeps:
            rep.err(t, 'Upkeep %r unknown' % up)
        for p, c in V.paths(e):
            leaf = p.rsplit('/', 1)[-1]
            if leaf in refs and (c.text or '').strip() not in refs[leaf]:
                v = (c.text or '').strip()
                prow = plan_by_type.get(t)
                thread = DRAFT_BATCH.get(prow['tech']) if prow else None
                if v in other_types and leaf == 'BuildingType' and other_types[v] == thread:
                    pt = L.kidtxt(bld_staged[v], 'PrereqTech') if v in bld_staged else None
                    rep.note(t, '%s %s of thread batch %s (DECISIONS_R11 14: allowed for the thread of the planned '
                                'technology %s); its technology %s, column %s' % (leaf, v, thread, prow['tech'], pt,
                                                                                 plan_t.get(pt, live_t.get(pt, ('?', '?')))[1]))
                elif v in other_types:
                    rep.err(t, '%s %s is a round-11 Type of batch %s, not of the thread of the planned technology (%s): '
                               'DECISIONS_R11 14 does not cover it' % (leaf, v, other_types[v], thread))
                else:
                    rep.err(t, '%s %s does not exist in the live game' % (leaf, v))
        w = L.kidtxt(e, 'WeLoveTheKing')
        if w and w not in live_texts:
            rep.err(t, 'WeLoveTheKing %s is not a live text key' % w)
        for ps in d.get('PropertyManipulators', []):
            want = {'PropertySourceType': 'PROPERTYSOURCE_CONSTANT', 'GameObjectType': 'GAMEOBJECT_CITY',
                    'RelationType': 'RELATION_ASSOCIATED'}
            for a, b in want.items():
                if L.kidtxt(ps, a) != b:
                    rep.err(t, 'property line not in the live constant form (%s)' % a)
        # D
        tech = L.kidtxt(e, 'TechPrereq')
        row = plan_by_type.get(t)
        col = era = None
        if not tech:
            rep.err(t, 'no TechPrereq: a tech-less civic in a live option is free for everybody (rule E)')
        elif tech in plan_t:
            era, col = plan_t[tech]
        elif tech in live_t:
            era, col, dis = live_t[tech]
            if dis:
                rep.err(t, 'TechPrereq %s is a DISABLED technology' % tech)
        else:
            rep.err(t, 'TechPrereq %s is neither live nor a round-11 plan technology (trap 3)' % tech)
        if row:
            fb = row['fallback'].split()[0] if row['fallback'] not in ('', '-') else None    # plan cell "TECH_X (89)"
            want = row['tech'] if (row['tech'] in plan_t or row['tech'] in live_t) else fb
            if tech != want:
                rep.err(t, 'TechPrereq %s, but the plan rule gives %s (planned %s, fallback %s)' % (tech, want, row['tech'],
                                                                                                    row['fallback']))
        if col is not None and col <= 24:
            rep.err(t, 'technology %s at new-grid column %d: cut-off is 24 (DECISIONS_R11 3)' % (tech, col))
        civics_info[t] = dict(e=e, d=d, opt=opt, tech=tech, col=col, era=era, row=row)
        # G
        if not row:
            rep.err(t, 'not an ID row of CIVICS_PLAN_R11.tsv')
        else:
            if row['option'] != opt:
                rep.err(t, 'plan option %s, entry %s' % (row['option'], opt))
            name = texts.get(k)
            want = RENAMES.get(t, row['name'])
            if name != want:
                rep.err(t, 'display name %r, expected %r' % (name, want))
            if t in RENAMES:
                rep.note(t, 'display name %r instead of the plan\'s %r (documented rename)' % (name, row['name']))
        # H
        ped = texts.get(k + '_PEDIA', '')
        st = texts.get(k + '_STRATEGY', '')
        if not 90 <= V.words(ped) <= 150:
            rep.err(t, 'pedia has %d words (90-150)' % V.words(ped))
        if re.search(r'\d', st):
            rep.err(t, 'strategy has a digit')
        if not 1 <= V.sentences(st) <= 2:
            rep.err(t, 'strategy has %d sentences (1-2)' % V.sentences(st))
        if V.words(st) > 45:
            rep.err(t, 'strategy has %d words (at most 45)' % V.words(st))
        # K
        if up is None:
            rep.err(t, 'no Upkeep')
        lines = [tag for tag in d if tag in V.EFFECT and tag not in NOT_COUNTED]
        if not 2 <= len(lines) <= 4:
            rep.err(t, '%d effect lines (2-4): %s' % (len(lines), ', '.join(lines)))
        if 'iInflation' in d and ival(d['iInflation']):
            rep.err(t, 'iInflation must be 0')
        seen = [tag for tag in lines if tag not in V.AI_BLIND]
        if not seen:
            rep.err(t, 'no line the AI can see')
        # M
        aiw = ival(d['iAIWeight']) if 'iAIWeight' in d else 0
        blind_main = 'PropertyManipulators' in d or 'iOtherAreaMaintenanceModifier' in d
        if aiw and not 2 <= aiw <= 10:
            rep.err(t, 'iAIWeight %d outside 2..10' % aiw)
        if blind_main and not aiw:
            rep.err(t, 'a property / AI-blind main line needs iAIWeight 2..10')
        if aiw and not blind_main:
            rep.warn(t, 'iAIWeight %d without an AI-blind main line' % aiw)
        # I
        ec = None if era is None else (0 if era_ix(era) <= 2 else (1 if era_ix(era) <= 5 else 2))
        for tag, el in d.items():
            if tag not in V.RANGES or ec is None:
                continue
            rg = V.RANGES[tag]
            lo, hi = rg[ec] if isinstance(rg, list) else rg
            kids = V.kids(el)
            vals = [n for x, n in V.pair_list(el)] if kids and V.kids(kids[0]) else (V.ints(el) if kids else [ival(el)])
            for v in vals:
                if v is None or v == 0 and kids:
                    continue
                if not lo <= v <= hi:
                    if (tag, v) in PRECEDENT:
                        rep.note(t, '%s %d outside %d..%d, precedent %s' % (tag, v, lo, hi, PRECEDENT[(tag, v)]))
                    else:
                        rep.warn(t, '%s %d outside the sane range %d..%d for its era class' % (tag, v, lo, hi))
        for p, v, ps in V.prop_list(d['PropertyManipulators']) if 'PropertyManipulators' in d else []:
            rg = V.PROP_RANGES.get(p)
            if rg and ec is not None and not rg[ec][0] <= v <= rg[ec][1]:
                rep.warn(t, '%s %d outside %d..%d' % (p, v, rg[ec][0], rg[ec][1]))
        # N
        for p, c in V.paths(e):
            if p.endswith('/BuildingType'):
                b = (c.text or '').strip()
                if b not in bld_live:
                    continue
                be, bf = bld_live[b]
                pt, ot = L.kidtxt(be, 'PrereqTech'), L.kidtxt(be, 'ObsoleteTech')
                pc = grid.get(pt) if pt and pt != 'NONE' else None
                oc = grid.get(ot) if ot and ot != 'NONE' else None
                if col is not None and pc is not None and pc > col:
                    rep.err(t, '%s needs %s (column %d), after the civic (column %d)' % (b, pt, pc, col))
                if col is not None and oc is not None and oc <= col + 10:
                    rep.err(t, '%s goes obsolete at %s (column %d), too close to the civic (column %d)' % (b, ot, oc, col))
                repl = [(x.text or '').strip() for r in be.iter() if L.ln(r) == 'ReplacementBuildings' for x in r.iter()
                        if L.ln(x) == 'BuildingType']
                rep.note(t, '%s alive: prereq %s (column %s), obsolete %s; replacements: %s' % (
                    b, pt, pc, '%s (column %s)' % (ot, oc) if oc else 'never', ', '.join(repl) or 'none'))

    for k in texts:
        if k not in used_keys:
            rep.err(k, 'text key not used by any civic')

    # ---- G: plan rows minus drops
    staged = set(types)
    for r in plan_rows:
        if r['type'] in DROPS:
            if r['type'] in staged:
                rep.err(r['type'], 'dropped by decision 6.3 but staged')
            if r['option'] != DROPS[r['type']]:
                rep.err(r['type'], 'drop is in %s, expected %s' % (r['option'], DROPS[r['type']]))
        elif r['type'] not in staged:
            rep.err(r['type'], 'plan row not staged and not among the drops')
    if len(DROPS) != 3 or set(DROPS.values()) != set(TARGET_21):
        rep.err('plan', 'exactly one drop in each of Government, Rule, Economy')

    # ---- L: anarchy
    for t, info in civics_info.items():
        al = [ival(L.kid(e2, 'iAnarchyLength')) or 0 for x, (e2, f2) in civ_live.items()
              if L.kidtxt(e2, 'CivicOptionType') == info['opt'] and L.kidtxt(e2, 'TechPrereq') not in (None, '', 'NONE')]
        cnt = collections.Counter(a for a in al if a > 0)
        want = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if cnt else 1
        got = ival(info['d']['iAnarchyLength']) if 'iAnarchyLength' in info['d'] else 0
        if got != want:
            rep.err(t, 'iAnarchyLength %s, the live weight of %s is %d' % (got, info['opt'], want))

    # ---- O: category counts
    counts = collections.Counter(L.kidtxt(e2, 'CivicOptionType') for x, (e2, f2) in civ_live.items())
    for b in ROUND11_CIVIC_BATCHES:
        mdir = os.path.join(HZ, 'staging', b, 'Modules')
        if not os.path.isdir(mdir):
            continue
        for base, dirs, files in os.walk(mdir):
            for f in files:
                if f.lower().endswith('_civ4civicinfos.xml'):
                    for x in L.parse(os.path.join(base, f)).iter():
                        if L.ln(x) == 'CivicInfo' and L.kidtxt(x, 'Type') not in civ_live:
                            counts[L.kidtxt(x, 'CivicOptionType')] += 1
    for opt in sorted(by_option):
        msg = '%s: %d civics after round 11 (live + staged %s)' % (opt, counts[opt], '/'.join(ROUND11_CIVIC_BATCHES))
        if opt in TARGET_21 and counts[opt] != 21:
            rep.err('counts', msg + ' - decision 6.3 wants 21')
        else:
            rep.note('counts', msg)

    # ---- P: sidegrade against the live neighbours
    live_rows = []
    for x, (e2, f2) in civ_live.items():
        tch = L.kidtxt(e2, 'TechPrereq')
        if not tch or tch == 'NONE' or tch not in live_t or live_t[tch][2]:
            continue
        live_rows.append(dict(type=x, opt=L.kidtxt(e2, 'CivicOptionType'), col=live_t[tch][1], era=live_t[tch][0],
                              d=V.civic_dict(e2)[0]))
    side = []
    for t, info in civics_info.items():
        if info['col'] is None:
            continue
        same = [r for r in live_rows if r['opt'] == info['opt'] and era_ix(r['era']) is not None
                and abs(era_ix(r['era']) - era_ix(info['era'])) <= 2]
        below = [r for r in same if r['col'] <= info['col']]
        above = [r for r in same if r['col'] > info['col']]
        nbs = []
        if below:
            m = max(r['col'] for r in below)
            nbs += [r for r in below if r['col'] == m]
        if above:
            m = min(r['col'] for r in above)
            nbs += [r for r in above if r['col'] == m]
        gn = goodness(info['d'])
        for r in nbs:
            a, b = compare(gn, goodness(r['d']))
            verdict = 'sidegrade' if a and b else ('STRICT UPGRADE' if a else ('TRAP (dominated)' if b else 'IDENTICAL'))
            side.append((t, r['type'], r['col'], verdict))
            if verdict != 'sidegrade':
                rep.err(t, '%s against its neighbour %s (column %d)' % (verdict, r['type'], r['col']))
            else:
                rep.note(t, 'sidegrade against %s (column %d)' % (r['type'], r['col']))
        if not nbs:
            rep.warn(t, 'no live neighbour within two eras')
        # wider window: any live civic of the option within WIDE columns (not the nearest ones): WARN on dominance
        for r in same:
            if r in nbs or abs(r['col'] - info['col']) > WIDE:
                continue
            a, b = compare(gn, goodness(r['d']))
            if not (a and b):
                verdict = 'STRICT UPGRADE' if a else ('TRAP (dominated)' if b else 'IDENTICAL')
                side.append((t, r['type'], r['col'], verdict + ' (wider window)'))
                rep.warn(t, '%s against %s (column %d, within %d columns)' % (verdict, r['type'], r['col'], WIDE))
    if '--tables' in argv:
        tables(civics_info, live_rows, texts, side)
    return finish(rep)


civics_info = collections.OrderedDict()
DRAFT_BATCH = {r['type']: r['batch'] for r in tsv(os.path.join(R11, 'TECH_DRAFT_R11.tsv'))}


def lines_text(d):
    return V.effect_text(d) if hasattr(V, 'effect_text') else ''


def tables(info, live_rows, texts, side):
    out = ['# Batch ID - compare table (generated by verify_id.py --tables)', '',
           'Per category: the live non-default civics of the option sorted by NEW-grid column, the new civics of ID in bold. '
           'AI = rough rating by the formulas of CvPlayerAI::AI_civicValue (round 8 verify_va.ai_estimate: base, upkeep, '
           'yields, commerce, maintenance, happiness, great people, war weariness, production lists; health, corporations, '
           'properties not counted) for an AI of 15 cities x 15 citizens and of 40 x 30, happiness spare / tight. Flavours '
           'apart. Read it as an order of magnitude, not a value.', '',
           'Sidegrade verdicts (rule P, every line compared, larger-is-better per tag):', '']
    for t, n, c, v in side:
        out.append('- %s vs %s (column %d): %s' % (t.replace('CIVIC_HZ_', ''), n, c, v))
    opts = []
    for t, i in info.items():
        if i['opt'] not in opts:
            opts.append(i['opt'])
    for opt in opts:
        mine = [(i['col'], t, i) for t, i in info.items() if i['opt'] == opt]
        lo = min(c for c, t, i in mine) - 25
        hi = max(c for c, t, i in mine) + 25
        rows = [(r['col'], r['type'], dict(d=r['d'], era=r['era'], new=False)) for r in live_rows
                if r['opt'] == opt and lo <= r['col'] <= hi]
        rows += [(c, t, dict(d=i['d'], era=i['era'], new=True)) for c, t, i in mine]
        rows.sort(key=lambda x: (x[0], not x[2]['new']))
        out += ['', '### %s' % opt.replace('CIVICOPTION_', '').title(), '',
                '| | x | civic | era | upkeep | lines | AI 15 x 15 (spare / tight) | AI 40 x 30 (spare / tight) |',
                '|---|---|---|---|---|---|---|---|']
        for c, t, r in rows:
            d = r['d']
            ei = era_ix(r['era']) or 0
            a1 = V.ai_estimate(d, 15, 15, ei, False)[0], V.ai_estimate(d, 15, 15, ei, True)[0]
            a2 = V.ai_estimate(d, 40, 30, ei, False)[0], V.ai_estimate(d, 40, 30, ei, True)[0]
            up = (L.kidtxt(r['d']['Upkeep'].getparent(), 'Upkeep') if 'Upkeep' in d else '-') or '-'
            name = texts.get('TXT_KEY_' + t) if r['new'] else t.replace('CIVIC_', '').replace('_', ' ').title()
            out.append('| %s | %d | %s | %s | %s | %s | %d / %d | %d / %d |' % (
                'new' if r['new'] else '', c, ('**%s**' % name) if r['new'] else name, r['era'].title().replace('C2c_Era_', ''),
                up.replace('UPKEEP_', '').title(), brief(d), a1[0], a1[1], a2[0], a2[1]))
    open(os.path.join(HERE, 'compare_ID.md'), 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(out) + '\n')


def brief(d):
    """the civic's lines with their RAW values (as in the XML), short names"""
    parts = []
    for tag, el in d.items():
        if tag in IGNORE_P or tag.startswith(('iRev', 'fRev')) or tag == 'Upkeep':
            continue
        nm = tag.replace('Modifiers', '').replace('Modifier', '').replace('Changes', '').lstrip('ib') if tag[:1] in 'ib' else \
            tag.replace('Modifiers', '').replace('Changes', '')
        kids = V.kids(el)
        if not kids:
            v = ival(el)
            if v:
                parts.append('%s %+d' % (nm, v))
        elif tag == 'PropertyManipulators':
            parts += ['%s %+d' % (p.replace('PROPERTY_', '').lower(), v) for p, v, ps in V.prop_list(el) if v]
        elif all(not V.kids(c) for c in kids):
            vals = V.ints(el)
            if any(vals):
                parts.append('%s %s' % (nm, '/'.join(str(x) for x in vals)))
        else:
            pl = V.pair_list(el)
            if pl:
                parts.append('%s %s' % (nm, ', '.join('%s %s' % (t.replace('BUILDING_', '').replace('UNITCOMBAT_', '')
                                                                    .replace('SPECIALIST_', '').lower(), n) for t, n in pl[:4])
                                         + (' +%d more' % (len(pl) - 4) if len(pl) > 4 else '')))
    return '; '.join(parts)[:420]


def finish(rep):
    order = {'ERROR': 0, 'WARN': 1, 'NOTE': 2}
    for lvl, where, msg in sorted(rep.rows, key=lambda r: order[r[0]]):
        print('%-5s %-36s %s' % (lvl, where, msg))
    print('ERRORS: %d   WARNINGS: %d   NOTES: %d' % (rep.n('ERROR'), rep.n('WARN'), rep.n('NOTE')))
    return 1 if rep.n('ERROR') else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
