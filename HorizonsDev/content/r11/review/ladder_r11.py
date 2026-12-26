# -*- coding: ascii -*-
"""Round 11 ladder test (DECISIONS_R11 14; reviewer r11-rev-c, 2026-11-28).

    python ladder_r11.py            -> prints the tables and writes LADDER_R11.md beside this file

Four LADDER categories: Language (core + pack + IE's new rungs), Family (IA), Urbanism (IB), Doctrine (IC). Each rung is
judged against the rung before it (by technology column on the NEW grid) for two empires:

  S16   the player's game today (content\\r11\\research\\SAVE_FRONTIER.md): 16 cities, 59 citizens, 681 beakers and
        about 151 gold a turn, handicap Chieftain (civic upkeep 60 percent).
  L160  the player's last game (memory orbitals-round): 161 cities, 11,117 citizens, 3.25 million beakers and
        +639,000 gold a turn; handicap assumed Chieftain as today (UNVERIFIED for that game; at Noble every upkeep
        figure below is x 1.67 - it changes no verdict, see LADDER_R11.md).

COSTS - the engine's civic upkeep, CvPlayer::getSingleCivicUpkeep (CvPlayer.cpp 14375-14414):
  max(0, (population - 8) x P / 100) + max(0, (cities - 1) x C / 100), x the handicap's iCivicUpkeepPercent / 100;
  P / C from CIV4UpkeepInfo.xml (LOW 6/20, MEDIUM 12/40, HIGH 24/60, EXTREME 48/80), offsets -8 / -1 from
  GlobalDefines.xml (UPKEEP_POPULATION_OFFSET, UPKEEP_CITY_OFFSET); an AI pays x AI_HANDICAP Noble 100 x the game
  handicap's iAICivicUpkeepPercent (Chieftain 120).

GIVES - the engine's own conversion of civic lines into gold-per-turn units, CvPlayerAI::AI_civicValue
(CvPlayerAI.cpp 13084-15248, the terms used by these civics; my transcription, not a game run):
  great people GP x C / 10 (13167); great generals GG x g / 10 + domestic GG x g / 20, g = 100 - 1000 / (10 + units)
  (13170-13178); distance / city-count maintenance -m x max(0, C - 3) / 8 (13179-13192); XP in borders only with a war
  plan (14214-14224; peace assumed: 0); war weariness -W x C / 50 in peace (14225); unit-combat production 2/3 per
  point, building production 2/5 per point, flat (13532-13554); growth -GR x (min(3, happy + 1) x turns to grow) x
  (2 x era + 3) / 100, flat (13582-13629; 20 turns, happy surplus 1); yields Y x C / 2 x 3 / 2 / 4:3 (14247-14280);
  capital yield Y x capital plot yield / 80; trade-route yields Y x C / 11; commerce c x C / 3 x weight / 100 (gold
  100, research 125 + 25 = 150, culture 30, espionage 25 x espionage weight 100 / 500; CIV4CommerceInfo.xml,
  AI_commerceWeight 2025-2100), capital commerce c / 2, specialist extra commerce s x population / 15
  (14295-14332); happiness per city 3 x (hv(h + faces) - hv(h)) / 25 with hv the truncated quadratic of 13069-13081
  and h = 1 (14340-14437), percent anger as faces = -A x average size / 100, largest-city happiness on the
  min(C, 14) largest (Giant iTargetNumCities 14); building happiness +N x (C - count) / 2 with the building in a quarter
  of the cities (14479-14499) plus its faces in those cities; health per city 3 x (f(hl + x) - f(hl)) / 50, f(x) =
  100x - 6x^2 capped at 8, hl = 1 (14502-14760); trade routes 2 x C (14815-14831). Not counted by the engine (and
  not here): properties, foreign-trade percent, capture resistance, other-area maintenance, hurry, flavours (leader
  dependent), attitude lines.

  PLAYER value = those terms, EXCEPT that gold and research percent lines (and the commerce YIELD percent) are priced
  at the empire's real output per percent point (output / (100 + total modifier)): S16 1.2 gold / 5.4 beakers per
  point (modifier +25 assumed), L160 1,278 gold / 6,500 beakers per point (modifier +400 assumed; +200 / +800 move
  it by x1.7 / x0.55, no verdict changes) - minus the real upkeep in gold.
  AI value = the pure formula (iAIWeight x C and 6 x C included, flavours not), minus 0.8 x the AI's upkeep.

A rung WINS when its PLAYER value is higher than the previous rung's (for a same-era pair: higher than both members of
the previous group) in BOTH empires. The AI view is shown for the same empires and, for the three new categories, for
2 / 20 / 100-city AIs of the rung's era (cities x average size as round 7's compare model, staging\\IA verify_ia MODEL).

Language: gold / research of every rung = DECISIONS_R11 6.4's value for its POSITION in column order (the install
applies 6.4 to existing rungs; a rung on the other side of a neighbour swaps values - printed as SWAP); everything else
as installed (core CIV4CivicInfos.xml, pack TI / VB) or as staged (IE). Unplaced draft technologies: the rung keeps
decision 6.4's position (marked '?').
"""
import os, io, sys, csv, json, math
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
R11 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R11))
MOD = os.path.dirname(HZ)
CORE = os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
HZMOD = os.path.join(MOD, 'Assets', 'Modules', 'Horizons')
STAGE = os.path.join(HZ, 'staging')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
FINAL = os.path.join(R11, 'TECH_PLAN_R11.final')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
REFS = os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')

ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
ERA_OF = {'C2C_ERA_GALACTIC': 'STELLAR'}

UPKEEP = {'UPKEEP_LOW': (6, 20), 'UPKEEP_MEDIUM': (12, 40), 'UPKEEP_HIGH': (24, 60), 'UPKEEP_EXTREME': (48, 80)}
SHORT = {None: '-', 'NONE': '-', 'UPKEEP_LOW': 'LOW', 'UPKEEP_MEDIUM': 'MED', 'UPKEEP_HIGH': 'HIGH', 'UPKEEP_EXTREME': 'EXT'}
POP_OFF, CITY_OFF = -8, -1
PLAYER_UPKEEP = 60          # HANDICAP_CHIEFTAIN iCivicUpkeepPercent
AI_UPKEEP = 100 * 120 // 100  # AI_HANDICAP Noble 100 x Chieftain iAICivicUpkeepPercent 120

# AI empires by era for step 5 (cities fixed, average size of the era as round 7's model)
SIZE = {'PREHISTORIC': 6, 'ANCIENT': 8, 'CLASSICAL': 11, 'MEDIEVAL': 14, 'RENAISSANCE': 18, 'INDUSTRIAL': 22,
        'ATOMIC': 28, 'INFORMATION': 34, 'NANOTECH': 40, 'TRANSHUMAN': 50, 'STELLAR': 60}
HAPPY, HEALTH, TURNS, TARGET_CITIES = 1, 1, 20, 14
BH_SHARE = 0.25     # share of cities that hold a building named in BuildingHappinessChanges

# the player's two empires. S16 = today's game (16 cities, 59 citizens, 681 beakers / 151 gold a turn at Spinning,
# plan cost 96 = 4,320 beakers in the game, i.e. 6.3 turns per technology) GROWN along the tree: at a rung's column it
# researches cost(column) / 6.3 turns (capped at 16/161 of the last game's output), cities of the era's average size
# (today 3.7; then the round-7 model, capped at the last game's 69); total commerce modifier +25 at Ancient, +30 per
# era. L160 = the last game, fixed: 161 cities, 11,117 citizens, 3.25 million beakers, +639,000 gold, modifier +400.
TODAY_COST, TODAY_RES, TODAY_GOLD = 96.0, 681.0, 151.0


def s16(era, col, cost_at):
    e = ERAS.index(era) if era in ERAS else 1
    ratio = max(1.0, cost_at(col) / TODAY_COST) if col else 1.0
    res = min(TODAY_RES * ratio, 3250000 * 16 / 161.0)
    gold = min(TODAY_GOLD * ratio, 639000 * 16 / 161.0)
    size = 59 / 16.0 if e <= 1 else min(69, SIZE[era])
    mod = 25 + 30 * max(0, e - 1)
    return dict(C=16, P=int(16 * size), units=40, res_pt=res / (100.0 + mod), gold_pt=gold / (100.0 + mod),
                cap_yield=12 + 4 * e)


def l160(era, col, cost_at):
    return dict(C=161, P=11117, units=300, res_pt=3250000 / 500.0, gold_pt=639000 / 500.0, cap_yield=400)


def ai_emp(C):
    def f(era, col, cost_at):
        return dict(C=C, P=C * SIZE.get(era, 30), units=min(100, 5 * C), res_pt=0, gold_pt=0, cap_yield=20)
    return f


EMPIRES = [('S16', s16), ('L160', l160)]

LADDER_TABLE = [(0, 0), (6, 6), (13, 13), (19, 19), (22, 23), (25, 26), (28, 29), (31, 32), (34, 35), (38, 38), (44, 44),
                (47, 47), (50, 50), (53, 53), (56, 57), (61, 61), (70, 70), (76, 80), (82, 90)]
LADDER_NAMES = ['CIVIC_NONVERBAL', 'CIVIC_NATIVE_LANGUAGE', 'CIVIC_TRADE_LANGUAGE', 'CIVIC_INTERPRETERS',
                'CIVIC_HZ_SACRED_LANGUAGE', 'CIVIC_HZ_VERNACULAR', 'CIVIC_HZ_STANDARD_TONGUE', 'CIVIC_HZ_LANGUAGE_ACADEMIES',
                'CIVIC_HZ_AUXILIARY_LANGUAGE', 'CIVIC_CODIFIED', 'CIVIC_WORLD_LANGUAGE', 'CIVIC_HZ_MULTILINGUALISM',
                'CIVIC_HZ_MACHINE_AIDED_TRANSLATION', 'CIVIC_HZ_PLAIN_LANGUAGE', 'CIVIC_HZ_INTERSPECIES_ACCORD',
                'CIVIC_UNIVERSAL_TRANSLATOR', 'CIVIC_TELEPATHIC', 'CIVIC_HZ_HABITAT_CREOLES', 'CIVIC_XENOSEMIOTIC']
PAIRS = [('CIVIC_HZ_MATRILINEAL_CLANS', 'CIVIC_HZ_PATRILINEAL_CLANS'),
         ('CIVIC_HZ_ARCOLOGICAL_PLANNING', 'CIVIC_HZ_HABITAT_ZONING')]
CATEGORIES = [('Language', 'CIVICOPTION_LANGUAGE', 'IE'), ('Family', 'CIVICOPTION_HZ_FAMILY', 'IA'),
              ('Urbanism', 'CIVICOPTION_HZ_CITIES', 'IB'), ('Doctrine', 'CIVICOPTION_HZ_DOCTRINE', 'IC')]


# ------------------------------------------------------------------------------------------------ reading
def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def _int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def techs():
    refs = json.load(io.open(REFS, encoding='utf-8'))['techs']
    grid = dict((r['type'], _int(r['x_new'])) for r in read_tsv(GRID))
    out = {}
    for t, rec in refs.items():
        e = rec.get('era') or ''
        out[t] = {'col': grid.get(t), 'era': ERA_OF.get(e, e.replace('C2C_ERA_', '')), 'src': 'live'}
    for r in read_tsv(PLAN):
        t = r.get('type', '')
        if t.startswith('TECH_'):
            rec = out.setdefault(t, {'src': 'plan'})
            rec['col'] = _int(r.get('x_new')) or rec.get('col')
            rec['era'] = r.get('era') or rec.get('era')
    if not os.path.exists(FINAL):
        for r in read_tsv(DRAFT):
            t = r.get('type', '')
            if t.startswith('TECH_') and t not in out:
                out[t] = {'col': None, 'era': r.get('era'), 'src': 'draft'}
    return out


LISTS = {'CommerceModifiers': 4, 'YieldModifiers': 3, 'CapitalCommerceModifiers': 4, 'CapitalYieldModifiers': 3,
         'TradeYieldModifiers': 3, 'SpecialistExtraCommerces': 4}
PAIRLISTS = {'BuildingHappinessChanges': ('BuildingType', 'iHappinessChange'),
             'BuildingHealthChanges': ('BuildingType', 'iHealthChange'),
             'BuildingProductionModifiers': ('BuildingType', 'iProductionModifier'),
             'UnitCombatProductionModifiers': ('UnitCombatType', 'iProductionModifier'),
             'PropertyManipulators': ('PropertyType', 'iAmountPerTurn')}


def civic_dict(e, src):
    d = {'src': src}
    for c in e:
        tag = c.tag
        if tag in LISTS:
            v = [_int(x.text) or 0 for x in list(c)]
            d[tag] = (v + [0] * 4)[:LISTS[tag]]
        elif tag in PAIRLISTS:
            k1, k2 = PAIRLISTS[tag]
            d[tag] = [(x.findtext('.//' + k1), _int(x.findtext('.//' + k2)) or 0) for x in list(c)]
        elif len(c) == 0:
            t = (c.text or '').strip()
            d[tag] = _int(t) if _int(t) is not None and tag[:1] in 'ib' else t
    return d


def all_civics():
    out = []
    files = [(CORE, 'core')] + [(os.path.join(HZMOD, f), f.split('_')[1]) for f in sorted(os.listdir(HZMOD))
                                if f.lower().endswith('_civ4civicinfos.xml')]
    for b in ('IA', 'IB', 'IC', 'ID', 'IE'):
        out_f = os.path.join(STAGE, b, 'Modules', 'Horizons', 'Horizons_%s_CIV4CivicInfos.xml' % b)
        if os.path.exists(out_f):
            files.append((out_f, 'staged ' + b))
    for p, src in files:
        for e in strip_ns(ET.parse(p).getroot()).iter('CivicInfo'):
            if e.findtext('CivicOptionType'):
                out.append(civic_dict(e, src))
    return out


def staged_buildings():
    """Type -> (tech, kind) of the staged round-11 buildings (cls from iMaxGlobal/PlayerInstances)"""
    out = {}
    for b in os.listdir(STAGE):
        d = os.path.join(STAGE, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if f.endswith('_CIV4BuildingInfos.xml') and not f.startswith('zDepend'):
                try:
                    root = strip_ns(ET.parse(os.path.join(d, f)).getroot())
                except ET.ParseError:
                    continue
                for e in root.iter('BuildingInfo'):
                    cls = 'WW' if (_int(e.findtext('iMaxGlobalInstances')) or -1) > 0 else (
                        'NW' if (_int(e.findtext('iMaxPlayerInstances')) or -1) > 0 else 'B')
                    out[e.findtext('Type')] = (e.findtext('PrereqTech'), cls)
    return out


# ------------------------------------------------------------------------------------------------ the model
def upkeep_gold(up, C, P, pct):
    if up not in UPKEEP:
        return 0.0
    p, c = UPKEEP[up]
    v = max(0, (P + POP_OFF) * p // 100) + max(0, (C + CITY_OFF) * c // 100)
    return max(1, v * pct // 100)


def hv(h):
    if h > 0:
        return 250 if h >= 5 else 100 * h - 10 * h * h
    return 100 * h


def fh(x):
    x = min(8, x)
    return 100 * x - 6 * x * x


def g(c, k, i=None):
    v = c.get(k)
    if i is None:
        return v if isinstance(v, int) else 0
    return v[i] if isinstance(v, list) else 0


def value(c, era, emp, player, bld, T):
    """gold-per-turn units; returns (total, upkeep, {term: value})"""
    C, P = emp['C'], emp['P']
    size = P / float(C)
    e = ERAS.index(era) if era in ERAS else 5
    t = {}
    gg = 100 - 1000.0 / (10 + max(1, min(emp['units'], 100)))
    t['great people'] = g(c, 'iGreatPeopleRateModifier') * C / 10.0
    t['great generals'] = g(c, 'iGreatGeneralRateModifier') * gg / 10.0 + g(c, 'iDomesticGreatGeneralRateModifier') * gg / 20.0
    t['maintenance'] = -(g(c, 'iDistanceMaintenanceModifier') + g(c, 'iNumCitiesMaintenanceModifier')) * max(0, C - 3) / 8.0
    t['war weariness'] = -g(c, 'iWarWearinessModifier') * C / 50.0
    t['unit / building production'] = (sum(n for _, n in c.get('UnitCombatProductionModifiers', [])) * 2 / 3.0 +
                                       sum(n for _, n in c.get('BuildingProductionModifiers', [])) * 2 / 5.0)
    t['growth'] = -g(c, 'iPopulationgrowthratepercentage') * min(3, HAPPY + 1) * TURNS * (2 * e + 3) / 100.0
    t['workers'] = g(c, 'iWorkerSpeedModifier') * 1.5 * C / 15.0 + g(c, 'iImprovementUpgradeRateModifier') * C / 50.0
    t['military production'] = g(c, 'iMilitaryProductionModifier') * C * 125 / 500.0
    t['free XP'] = g(c, 'iFreeExperience') * P * 12 / 100.0 * 1.5 * 1.25
    t['trade routes'] = g(c, 'iTradeRoutes') * 2 * C
    yw = (3.0, 2.0, 4.0 / 3)
    y = 0.0
    for i in range(3):
        yi = g(c, 'YieldModifiers', i) * C / 2.0 + g(c, 'CapitalYieldModifiers', i) * emp['cap_yield'] / 80.0 + \
            g(c, 'TradeYieldModifiers', i) * C / 11.0
        if player and i == 2:      # commerce yield percent at the real output (gold + research per point)
            y += g(c, 'YieldModifiers', 2) * (emp['gold_pt'] + emp['res_pt']) + (yi - g(c, 'YieldModifiers', 2) * C / 2.0) * yw[2]
        else:
            y += yi * yw[i]
    t['yields'] = y
    cw = (1.0, 1.5, 0.3, 0.25 * 100 / 500.0)
    cv = 0.0
    for i in range(4):
        base = g(c, 'CommerceModifiers', i) * C / 3.0
        if player and i == 0:
            base = g(c, 'CommerceModifiers', 0) * emp['gold_pt']
            cv += base
        elif player and i == 1:
            cv += g(c, 'CommerceModifiers', 1) * emp['res_pt']
        else:
            cv += base * cw[i]
        cv += (g(c, 'CapitalCommerceModifiers', i) / 2.0 + g(c, 'SpecialistExtraCommerces', i) * P / 15.0) * cw[i]
    t['commerce'] = cv
    # happiness: faces from the civic in an average city, then the truncated quadratic
    faces = g(c, 'iCivicHappiness') - g(c, 'iCivicPercentAnger') * size / 100.0
    faces += g(c, 'iLargestCityHappiness') * min(C, TARGET_CITIES) / float(C)
    faces += g(c, 'iStateReligionHappiness')
    bh_flat = 0.0
    for b, n in c.get('BuildingHappinessChanges', []):
        tech, cls = bld.get(b, (None, 'B'))
        if cls in ('WW', 'NW'):
            continue
        tera = T.get(tech, {}).get('era') if tech else None
        if tera in ERAS and ERAS.index(tera) > e:
            continue          # not yet of the empire's era (14487)
        faces += n * BH_SHARE
        bh_flat += n * (C - C * BH_SHARE) / 2.0
    t['happiness'] = C * 3.0 * (hv(HAPPY + faces) - hv(HAPPY)) / 25.0 + bh_flat if faces else bh_flat
    hx = g(c, 'iExtraHealth')
    t['health'] = C * 3.0 * (fh(HEALTH + hx) - fh(HEALTH)) / 50.0 if hx > 0 else C * 3.0 * (fh(HEALTH + hx) - fh(HEALTH)) / 50.0
    if not player:
        t['base + iAIWeight'] = (6 + g(c, 'iAIWeight')) * C
    pct = PLAYER_UPKEEP if player else AI_UPKEEP
    up = upkeep_gold(c.get('Upkeep'), C, P, pct)
    t['upkeep'] = -(up if player else 0.8 * up)
    return sum(t.values()), up, t


# ------------------------------------------------------------------------------------------------ ladders
# --whatif: upkeep changes PROPOSED for existing rungs (LADDER_R11.md "for the install engineer"); off by default
WHATIF = {}
WHATIF_PROPOSAL = {}


def rungs_for(opt, civs, T):
    rows = [c for c in civs if c.get('CivicOptionType') == opt]
    seen, out = set(), []
    for c in rows:                         # staged entries after installed ones; a Type once (staged wins)
        seen.add(c['Type'])
    byt = {}
    for c in rows:
        byt[c['Type']] = c
    order = [c['Type'] for c in rows]
    uniq = []
    for ty in order:
        if ty not in uniq:
            uniq.append(ty)
    for ty in uniq:
        c = byt[ty]
        if ty in WHATIF:
            c = dict(c)
            c.update(WHATIF[ty])
            c['_whatif'] = True
        tech = c.get('TechPrereq') or 'NONE'
        rec = T.get(tech, {})
        c['_col'] = rec.get('col') if tech != 'NONE' else 0
        c['_era'] = (rec.get('era') or 'PREHISTORIC') if tech != 'NONE' else 'PREHISTORIC'
        c['_src'] = rec.get('src', '?') if tech != 'NONE' else '-'
        out.append(c)
    return out


def language_order(rungs):
    """order by column; an unplaced rung keeps decision 6.4's position. Returns ordered list and swaps."""
    byt = dict((c['Type'], c) for c in rungs)
    known = [n for n in LADDER_NAMES if n in byt]
    seq = []
    for n in known:
        c = byt[n]
        key = c['_col'] if c['_col'] is not None else None
        seq.append([n, key])
    # unknown columns: midpoint of the 6.4 neighbours
    for i, (n, k) in enumerate(seq):
        if k is None:
            lo = max([x[1] for x in seq[:i] if x[1] is not None] or [0])
            hi = min([x[1] for x in seq[i + 1:] if x[1] is not None] or [lo + 2])
            seq[i][1] = (lo + hi) / 2.0
            byt[n]['_assumed'] = True
            byt[n]['_colx'] = seq[i][1]
    seq.sort(key=lambda x: (x[1], LADDER_NAMES.index(x[0])))
    # values: decision 6.4's values of the rungs PRESENT, sorted, handed out by column order (a dropped rung takes its
    # value with it - as gen_ie.ladder does); a civic whose value changes from 6.4's own reading is a SWAP
    vals = sorted(LADDER_TABLE[LADDER_NAMES.index(n)] for n, _ in seq)
    swaps = []
    for pos, (n, k) in enumerate(seq):
        gr = vals[pos]
        c = byt[n]
        if LADDER_TABLE[LADDER_NAMES.index(n)] != gr:
            swaps.append((n, LADDER_TABLE[LADDER_NAMES.index(n)], gr))
        staged = (g(c, 'CommerceModifiers', 0), g(c, 'CommerceModifiers', 1))
        c['_staged_gr'] = staged
        cm = list(c.get('CommerceModifiers') or [0, 0, 0, 0])
        cm[0], cm[1] = gr
        c['CommerceModifiers'] = cm
    return [byt[n] for n, _ in seq], swaps


def ordered_new(rungs):
    """new categories: by column; unknown columns keep the file order between known neighbours"""
    out = sorted(rungs, key=lambda c: (c['_col'] if c['_col'] is not None else 9999))
    return out


def groups(order):
    gl, done = [], set()
    pair_of = {}
    for a, b in PAIRS:
        pair_of[a] = (a, b)
        pair_of[b] = (a, b)
    for c in order:
        if c['Type'] in done:
            continue
        if c['Type'] in pair_of:
            mem = [x for x in order if x['Type'] in pair_of[c['Type']]]
            gl.append(mem)
            done.update(x['Type'] for x in mem)
        else:
            gl.append([c])
            done.add(c['Type'])
    return gl


def lines_text(c):
    parts = []
    cm = c.get('CommerceModifiers')
    if cm and any(cm):
        parts.append('C %d/%d/%d/%d' % tuple(cm))
    ym = c.get('YieldModifiers')
    if ym and any(ym):
        parts.append('Y %d/%d/%d' % tuple(ym))
    for k, lab in (('iGreatPeopleRateModifier', 'GP'), ('iGreatGeneralRateModifier', 'GG'),
                   ('iDomesticGreatGeneralRateModifier', 'dGG'), ('iExpInBorderModifier', 'XPB'),
                   ('iNationalCaptureResistanceModifier', 'CAPR'), ('iWarWearinessModifier', 'WW'),
                   ('iCivicHappiness', 'H'), ('iExtraHealth', 'HE'), ('iCivicPercentAnger', 'ANG'),
                   ('iLargestCityHappiness', 'LCH'), ('iPopulationgrowthratepercentage', 'GR'),
                   ('iDistanceMaintenanceModifier', 'DM'), ('iNumCitiesMaintenanceModifier', 'CM'),
                   ('iOtherAreaMaintenanceModifier', 'OAM'), ('iTradeRoutes', 'TR'),
                   ('iForeignTradeRouteModifier', 'FTR'), ('iAIWeight', 'aiw')):
        v = g(c, k)
        if v:
            parts.append('%s %+d' % (lab, v))
    se = c.get('SpecialistExtraCommerces')
    if se and any(se):
        parts.append('SEC %d/%d/%d/%d' % tuple(se))
    if c.get('UnitCombatProductionModifiers'):
        parts.append('UCP %d' % sum(n for _, n in c['UnitCombatProductionModifiers']))
    if c.get('BuildingProductionModifiers'):
        parts.append('BP %d' % sum(n for _, n in c['BuildingProductionModifiers']))
    if c.get('BuildingHappinessChanges'):
        parts.append('BH %d' % sum(n for _, n in c['BuildingHappinessChanges']))
    return ', '.join(parts)


def fmt(v):
    return '{:,.0f}'.format(v)


def cost_function():
    pts = {}
    for r in read_tsv(PLAN):
        x, cst = _int(r.get('x_new')), _int(r.get('cost'))
        if x and cst:
            pts.setdefault(x, []).append(cst)
    cols = sorted(pts)
    med = dict((x, sorted(v)[len(v) // 2]) for x, v in pts.items())

    def cost_at(col):
        if col is None:
            return TODAY_COST
        lo = [x for x in cols if x <= col]
        hi = [x for x in cols if x >= col]
        if not lo:
            return med[cols[0]]
        if not hi:
            return med[cols[-1]]
        a, b = lo[-1], hi[0]
        if a == b:
            return med[a]
        return med[a] * (med[b] / float(med[a])) ** ((col - a) / float(b - a))
    return cost_at


def colof(c):
    return c.get('_colx', c['_col'])


def run(md, summary):
    T = techs()
    civs = all_civics()
    bld = dict((k, (v.get('tech'), v.get('cls'))) for k, v in json.load(io.open(REFS, encoding='utf-8'))['buildings'].items())
    bld.update(staged_buildings())
    cost_at = cost_function()
    final = os.path.exists(FINAL)
    md.append('Plan state: %s. Columns = the NEW grid (`weave\\grid_after.tsv`, `TECH_PLAN_R11.tsv` x_new); `?` = an '
              'unplaced draft technology at decision 6.4\'s position.' %
              ('FINAL (TECH_PLAN_R11.final exists)' if final else 'PARTIAL (no TECH_PLAN_R11.final yet) - re-run after the marker'))
    md.append('')
    for title, opt, batch in CATEGORIES:
        rungs = rungs_for(opt, civs, T)
        swaps = []
        if opt == 'CIVICOPTION_LANGUAGE':
            order, swaps = language_order(rungs)
        else:
            order = ordered_new(rungs)
        gl = groups(order)
        md.append('## %s (%s)' % (title, batch))
        md.append('')
        for n, old, new in swaps:
            line = ('SWAP (LOUD): %s sits elsewhere on the new grid than decision 6.4 reads it: gold / research %d/%d '
                    '-> %d/%d' % (n, old[0], old[1], new[0], new[1]))
            md.append('**' + line + '**')
            summary.append(line)
        if swaps:
            md.append('')
        for c in order:
            st = c.get('_staged_gr')
            if st and c['src'].startswith('staged') and tuple(st) != tuple(c['CommerceModifiers'][:2]):
                line = ('STALE: %s is staged with %d/%d, its place wants %d/%d - re-run gen_ie.py' %
                        (c['Type'], st[0], st[1], c['CommerceModifiers'][0], c['CommerceModifiers'][1]))
                md.append(line)
                summary.append(line)
        for empname, empf in EMPIRES:
            md.append('### %s - %s' % (title, empname))
            md.append('')
            md.append('| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |')
            md.append('|---|---|---|---|---|---|---|---|---|---|---|')
            for k, grp in enumerate(gl):
                for c in grp:
                    era, col = c['_era'], colof(c)
                    emp = empf(era, col, cost_at)
                    pv, up, _ = value(c, era, emp, True, bld, T)
                    av, _, _ = value(c, era, emp, False, bld, T)
                    if k == 0:
                        dp = da = None
                        verdict = 'start'
                    else:
                        # the previous group judged by the SAME empire (the one at this rung's column)
                        prev = gl[k - 1]
                        dp = pv - max(value(p, era, emp, True, bld, T)[0] for p in prev)
                        da = av - max(value(p, era, emp, False, bld, T)[0] for p in prev)
                        if dp > 0:
                            verdict = 'WIN'
                        elif k == 1 and empname == 'L160':
                            verdict = 'n/a (vs default)'
                        else:
                            verdict = 'LOSES'
                        if verdict == 'LOSES':
                            summary.append('LOSES %s %s: d player %s (d AI %s)' % (empname, c['Type'], fmt(dp), fmt(da)))
                        elif verdict.startswith('n/a'):
                            summary.append('note L160 %s below the effect-free default: d player %s (an Ancient rung at '
                                           '11,117 citizens)' % (c['Type'], fmt(dp)))
                    cs = ('%s' % c['_col']) if c['_col'] is not None else '?'
                    if c.get('_assumed'):
                        cs = '%.0f?' % colof(c)
                    md.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                        c['Type'].replace('CIVIC_', ''), cs, era[:4], SHORT.get(c.get('Upkeep') or None, c.get('Upkeep')),
                        fmt(up), fmt(pv), '' if dp is None else fmt(dp), fmt(av), '' if da is None else fmt(da),
                        verdict, lines_text(c)))
            md.append('')
        # AI view: every rung against the best EARLIER rung, all rated by the AI empire at this rung's era
        md.append('### %s - AI view (step 5): 2 / 20 / 100-city AIs' % title)
        md.append('')
        md.append('| rung | 2 cities | 20 cities | 100 cities |')
        md.append('|---|---|---|---|')
        flat = [c for grp in gl for c in grp]
        for k, grp in enumerate(gl):
            for c in grp:
                cells = []
                for C in (2, 20, 100):
                    emp = ai_emp(C)(c['_era'], colof(c), cost_at)
                    v = value(c, c['_era'], emp, False, bld, T)[0]
                    earlier = [p for g2 in gl[:k] for p in g2]
                    best = max([value(p, c['_era'], emp, False, bld, T)[0] for p in earlier] or [None]) if earlier else None
                    mark = ''
                    if best is not None and v <= best:
                        bestc = max(earlier, key=lambda p: value(p, c['_era'], emp, False, bld, T)[0])
                        mark = ' STALL (< %s %s)' % (bestc['Type'].replace('CIVIC_', ''), fmt(best))
                        summary.append('AI stall %s %s at %d cities: %s < %s %s' % (title, c['Type'].replace('CIVIC_', ''), C, fmt(v),
                                                                              bestc['Type'].replace('CIVIC_', ''), fmt(best)))
                    cells.append(fmt(v) + mark)
                md.append('| %s | %s |' % (c['Type'].replace('CIVIC_', ''), ' | '.join(cells)))
        md.append('')


def main():
    if '--whatif' in sys.argv:
        WHATIF.update(WHATIF_PROPOSAL)
    md, summary = [], []
    run(md, summary)
    head = ['# Round 11 ladder test (decision 14) - tables generated by `ladder_r11.py`', '',
            'Model, sources and the two empires: the docstring of `ladder_r11.py`. "player value" = gold-per-turn units '
            '(gold / research priced at the empire\'s real output, upkeep in real gold at Chieftain); "AI value" = the '
            'engine formula as an AI of that size rates it. d = against the best rung of the previous group, BOTH '
            'rated by the empire at this rung\'s column.', '', '## Summary', '']
    head += ['- ' + s for s in summary] or ['- every later rung wins in both empires; no AI stall']
    head.append('')
    text = '\n'.join(head + md) + '\n'
    if WHATIF:
        head.insert(2, 'WHAT-IF RUN with the proposed install changes: %s' % ', '.join('%s %s' % (k, v) for k, v in sorted(WHATIF.items())))
    out = os.path.join(HERE, 'LADDER_R11_whatif.md' if WHATIF else 'LADDER_R11_tables.md')
    with io.open(out, 'w', encoding='ascii', newline='\r\n') as f:
        f.write(text)
    print('\n'.join(head))
    print('written', out)


if __name__ == '__main__':
    main()
