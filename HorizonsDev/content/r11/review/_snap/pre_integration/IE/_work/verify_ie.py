# -*- coding: ascii -*-
"""Checker for Horizons batch IE (round 11): reads the GENERATED files (not gen_ie's table) and judges them against the
live game (core + installed Horizons module), the round-11 plan (new grid), the civics plan and the round's rules.

    python verify_ie.py            all checks; ends with  ERRORS: n   WARNINGS: m
    python verify_ie.py --tables   also writes compare_IE.md (each category's live neighbours beside the new civic)

Rules
  A  files present, ASCII, well-formed; GameText holds only TEXT / Tag / English
  B  every tag on the whitelist of ENGINE_FACTS_R7_CIVIC (a); nothing of its "Do NOT use" list; positional lists complete
  C  every type name resolves: options, upkeeps, flavours, hurries, specialists, buildings, improvements, properties,
     attitude civics (live or this batch), text keys of attitude reasons (live or this batch)
  D  TechPrereq: live enabled tech or a round-11 plan / draft tech; new-grid column >= 25 (cut-off); inside the window of
     its category's live neighbours (CIVICS_PLAN neighbours); era within two eras of both neighbours
  E  CivicOptionType is a live option; no tech-less civic (all categories are live)
  F  Types CIVIC_HZ_*, new (not live), unique, not in another staged round-11 batch
  G  plan: every IE row of CIVICS_PLAN_R11.tsv present (or reported dropped) with its Type, option, name; tech = the
     plan's tech or its fallback
  H  texts: name / pedia / strategy keys for every civic, no stray key, ASCII, no percent sign or markup, pedia 90-150
     words, strategy 1-2 sentences without digits
  K  sidegrade (the 13 civics outside Language): an Upkeep, 2-4 effect lines (category conventions not counted:
     Language / Garbage attitude blocks, the Workforce specialist / free-labour lines, the Currency gold hurry),
     iInflation absent, growth above -100, a property line needs iAIWeight 2-10, any iAIWeight <= 10
  L  anarchy = the category's live weight (most common iAnarchyLength of its live non-default civics, ties to the smaller)
  M  alive in era: a named building / improvement is live, not dead, and its technology column <= the civic's
  N  LANGUAGE LADDER after the install: existing rungs with DECISIONS_R11 6.4's gold / research (by POSITION on the new
     grid), new rungs as generated; strictly rising gold and research, every step >= +3 / +3, every baseline civic >= +5 /
     +5 over the previous baseline; every new rung a clear win over the rung before (gold, research higher; culture,
     espionage not lower; happiness not above the NEXT rung's - an AI trap otherwise, review r11-rev-c; upkeep at most
     the next rung's or one step over the rung before; no maintenance line worse); the live attitude block
     verbatim; iAIWeight 0; prints the whole ladder
  P  art_IE.tsv: one icon row per civic, id hz_civic_<key>
"""
import os, re, sys, io, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ie_live as L
import xml.etree.ElementTree as ET

F_CIV = os.path.join(L.IE, 'Modules', 'Horizons', 'Horizons_IE_CIV4CivicInfos.xml')
F_TXT = os.path.join(L.IE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_IE_CIV4GameText.xml')
F_ART = os.path.join(L.IE, 'art_IE.tsv')
F_PLAN = os.path.join(L.R11, 'civics', 'CIVICS_PLAN_R11.tsv')

WHITE = set('''CivicOptionType Type Description Civilopedia Strategy Button TechPrereq Upkeep iAnarchyLength YieldModifiers
CapitalYieldModifiers TradeYieldModifiers CommerceModifiers CapitalCommerceModifiers iDistanceMaintenanceModifier
iNumCitiesMaintenanceModifier iHomeAreaMaintenanceModifier iOtherAreaMaintenanceModifier iCorporationMaintenanceModifier
iCivicHappiness iExtraHealth iWarWearinessModifier BuildingHappinessChanges BuildingHealthChanges BuildingProductionModifiers
UnitProductionModifiers UnitCombatProductionModifiers iMilitaryProductionModifier iFreeExperience iGreatPeopleRateModifier
iGreatGeneralRateModifier iWorkerSpeedModifier iImprovementUpgradeRateModifier iTradeRoutes iForeignTradeRouteModifier
iPopulationgrowthratepercentage iFreeUnitUpkeepMilitaryPopPercent iFreeUnitUpkeepCivilianPopPercent Hurrys SpecialistValids
FreeSpecialistCounts iFreeSpecialist SpecialistExtraCommerces ImprovementYieldChanges iStateReligionHappiness
iNonStateReligionHappiness bStateReligion bNoNonStateReligionSpread iLargestCityHappiness iHappyPerMilitaryUnit
iCivicPercentAnger iNationalCaptureProbabilityModifier iNationalCaptureResistanceModifier bNoForeignTrade bNoCorporations
bNoForeignCorporations iMaxConscript bUpgradeAnywhere iExpInBorderModifier PropertyManipulators CivicAttitudeChanges
iAttitudeShareMod Flavors iAIWeight WeLoveTheKing'''.split())
FORBIDDEN = set('''iLandmarkHappiness iCorporationSpreadRate iEnslavementChance iFreedomFighterChange bFreedomFighter Categories
fRevIdxDistanceMod iCityLimit iCityOverLimitUnhappy bMilitaryFoodProduction bPolicy BonusMintedPercents BonusCommerceModifiers
BuildingCommerceChanges TerrainYieldChanges ImprovementHappinessChanges ImprovementHealthPercentChanges
SpecialistYieldPercentChanges iReligionSpreadRate iDistantUnitSupportCostModifier bNoUnhealthyPopulation bBuildingOnlyHealthy
bAllReligionsActive bBansNonStateReligions iInflation SpecialistCommercePercentChanges'''.split())
NOT_EFFECT = {'CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'Upkeep',
              'iAnarchyLength', 'Flavors', 'iAIWeight', 'WeLoveTheKing'}
CONVENTION = {'CIVICOPTION_LANGUAGE': ('CivicAttitudeChanges',), 'CIVICOPTION_GARBAGE': ('CivicAttitudeChanges',),
              'CIVICOPTION_WORKFORCE': ('SpecialistValids', 'BuildingHappinessChanges'), 'CIVICOPTION_CURRENCY': ('Hurrys',)}
MAINT = ['iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier']
LEN = {'YieldModifiers': 3, 'CapitalYieldModifiers': 3, 'TradeYieldModifiers': 3, 'CommerceModifiers': 4,
       'CapitalCommerceModifiers': 4}


class Rep(object):
    def __init__(self):
        self.e, self.w = [], []

    def err(self, where, msg):
        self.e.append('ERROR   %-36s %s' % (where, msg))

    def warn(self, where, msg):
        self.w.append('WARNING %-36s %s' % (where, msg))


def ival(el, tag):
    x = el.findtext(tag)
    return int(x) if x not in (None, '') else 0


def tsv(path):
    return L.read_tsv(path)


def main(argv):
    rep = Rep()
    T = L.techs()
    # ------------------------------------------------------------------ A
    for p in (F_CIV, F_TXT, F_ART):
        if not os.path.exists(p):
            rep.err(os.path.basename(p), 'missing')
    if rep.e:
        return finish(rep)
    for p in (F_CIV, F_TXT, F_ART):
        b = open(p, 'rb').read()
        if any(c > 126 or (c < 32 and c not in (9, 10, 13)) for c in b):
            rep.err(os.path.basename(p), 'non-ASCII or control byte')
    civ = L.strip_ns(ET.parse(F_CIV).getroot())
    txt = L.strip_ns(ET.parse(F_TXT).getroot())
    texts = {}
    for t in txt:
        if t.tag != 'TEXT' or [c.tag for c in t] != ['Tag', 'English']:
            rep.err('GameText', 'entry is not TEXT > Tag + English')
            continue
        texts[t.findtext('Tag')] = t.findtext('English') or ''
    mine = [e for e in civ.iter('CivicInfo')]
    mine_types = [e.findtext('Type') for e in mine]

    # live facts
    live = L.live_civics()
    live_by_type = dict((e.findtext('Type'), (src, e)) for src, e in live)
    live_opts = set(e.findtext('CivicOptionType') for src, e in live)
    names = {}
    for k in ('building', 'improvement', 'specialist', 'hurry', 'upkeep', 'property'):
        names[k] = L.names_kind(k)
    # flavours are no rows of the names registry: the FlavorTypes the live civics use
    names['flavor'] = set(x.text for s, e in live for x in e.iter('FlavorType'))
    rl_b = L.staged_buildings('RL')
    live_text_keys = set()
    for p in (os.path.join(L.MOD, 'Assets', 'XML', 'GameText', 'Civics_CIV4GameText.xml'),):
        live_text_keys.update(re.findall(r'<Tag>([^<]+)</Tag>', io.open(p, encoding='utf-8', errors='replace').read()))
    for f in os.listdir(os.path.join(L.MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')):
        if f.endswith('.xml'):
            live_text_keys.update(re.findall(r'<Tag>([^<]+)</Tag>', io.open(os.path.join(
                L.MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons', f), encoding='utf-8', errors='replace').read()))

    def tcol(tech):
        if not tech or tech == 'NONE':
            return -1
        return T.get(tech, {}).get('col')

    # plan rows
    plan = [r for r in tsv(F_PLAN) if r.get('batch') == 'IE']
    plan_by = dict((r['type'], r) for r in plan)

    # anarchy weights of the live categories (rule L)
    an_by = collections.defaultdict(list)
    for src, e in live:
        if (e.findtext('TechPrereq') or 'NONE') != 'NONE':
            an_by[e.findtext('CivicOptionType')].append(ival(e, 'iAnarchyLength'))
    an_mode = {}
    for o, v in an_by.items():
        c = collections.Counter(v)
        best = max(c.values())
        an_mode[o] = min(k for k, n in c.items() if n == best)

    # other staged round-11 batches' Types
    other = set()
    for b in L.read_tsv(os.path.join(L.R11, 'BATCHES_R11.tsv')):
        code = (b.get('code') or '').strip()
        if code and code != 'IE':
            d = os.path.join(L.HZ, 'staging', code, 'Modules')
            for root, _d, files in os.walk(d) if os.path.isdir(d) else []:
                for f in files:
                    if f.endswith('.xml'):
                        other.update(re.findall(r'<Type>([^<]+)</Type>', io.open(os.path.join(root, f), encoding='utf-8',
                                                                                 errors='replace').read()))

    seen = set()
    lang_new = {}
    for e in mine:
        t = e.findtext('Type')
        opt = e.findtext('CivicOptionType')
        tech = e.findtext('TechPrereq')
        # F
        if not re.match(r'^CIVIC_HZ_[A-Z0-9_]+$', t or ''):
            rep.err(t, 'F Type outside CIVIC_HZ_*')
        if t in live_by_type:
            rep.err(t, 'F Type is a LIVE civic (never write an entry for a live civic)')
        if t in seen:
            rep.err(t, 'F Type twice')
        if t in other:
            rep.err(t, 'F Type also in another staged round-11 batch')
        seen.add(t)
        # B
        tags = [c.tag for c in e]
        for tg in tags:
            if tg in FORBIDDEN:
                rep.err(t, 'B forbidden tag %s' % tg)
            elif tg not in WHITE:
                rep.err(t, 'B tag %s not on the whitelist' % tg)
        for tg in set(tags):
            if tags.count(tg) > 1:
                rep.err(t, 'B tag %s twice' % tg)
        for tg, n in LEN.items():
            if e.find(tg) is not None and len(list(e.find(tg))) != n:
                rep.err(t, 'B %s has %d values (needs %d)' % (tg, len(list(e.find(tg))), n))
        # C
        if opt not in live_opts:
            rep.err(t, 'C/E unknown CivicOptionType %s' % opt)
        if e.findtext('Upkeep') and e.findtext('Upkeep') not in names['upkeep']:
            rep.err(t, 'C unknown upkeep %s' % e.findtext('Upkeep'))
        for x in e.iter('FlavorType'):
            if x.text not in names['flavor']:
                rep.err(t, 'C unknown flavour %s' % x.text)
        for x in e.iter('HurryType'):
            if x.text not in names['hurry']:
                rep.err(t, 'C unknown hurry %s' % x.text)
        for x in e.iter('SpecialistType'):
            if x.text not in names['specialist']:
                rep.err(t, 'C unknown specialist %s' % x.text)
        for x in e.iter('PropertyType'):
            if x.text not in names['property']:
                rep.err(t, 'C unknown property %s' % x.text)
        for ps in e.iter('PropertySource'):
            if [ps.findtext('PropertySourceType'), ps.findtext('GameObjectType'), ps.findtext('RelationType')] != \
                    ['PROPERTYSOURCE_CONSTANT', 'GAMEOBJECT_CITY', 'RELATION_ASSOCIATED']:
                rep.err(t, 'C property line not in the live constant form')
        for ca in e.iter('CivicAttitudeChange'):
            ct, k = ca.findtext('CivicType'), ca.findtext('Description')
            if ct not in live_by_type and ct not in mine_types:
                rep.err(t, 'C attitude toward unknown civic %s' % ct)
            if k not in live_text_keys and k not in texts:
                rep.err(t, 'C attitude reason key %s has no text' % k)
        # D
        col = tcol(tech)
        rec = T.get(tech)
        if not tech or tech == 'NONE':
            rep.err(t, 'E tech-less civic in a live category')
        elif rec is None:
            rep.err(t, 'D unknown technology %s' % tech)
        else:
            if not rec.get('enabled', True):
                rep.err(t, 'D technology %s is disabled' % tech)
            if rec['src'] == 'draft':
                rep.warn(t, 'D %s is a draft technology not yet placed by the plan: window unchecked (PROVISIONAL)' % tech)
            elif col is None or col <= L.CUTOFF:
                rep.err(t, 'D technology %s at column %s: cut-off is %d' % (tech, col, L.CUTOFF))
        pr = plan_by.get(t)
        lo = hi = None
        if pr:
            # G
            if pr['option'] != opt:
                rep.err(t, 'G option %s, plan says %s' % (opt, pr['option']))
            if texts.get('TXT_KEY_' + t) != pr['name']:
                rep.err(t, 'G name %r, plan says %r' % (texts.get('TXT_KEY_' + t), pr['name']))
            fb = re.match(r'(TECH_[A-Z0-9_]+)', pr.get('fallback') or '')
            ok_techs = [pr['tech']] + ([fb.group(1)] if fb else [])
            # review r11-rev-c: the generator's own fallback counts too (Interspecies Accord -> Language Models after the
            # final plan dropped Interspecies Communication; see review_IE.md)
            import gen_ie
            ok_techs += [x['fallback'] for x in gen_ie.CIVICS if 'CIVIC_HZ_' + x['key'] == t and x.get('fallback')]
            if tech not in ok_techs:
                rep.err(t, 'G technology %s is neither the plan tech nor its fallback (%s)' % (tech, ', '.join(ok_techs)))
            nb = re.findall(r'([A-Z][A-Za-z\- ]+?) \((\d+)\)', pr.get('neighbours', ''))
        else:
            rep.err(t, 'G not an IE row of the civics plan')
        # window from the live neighbours of the category by column
        cat = sorted([(tcol(x.findtext('TechPrereq')), x.findtext('Type'), x) for s, x in live
                      if x.findtext('CivicOptionType') == opt and (x.findtext('TechPrereq') or 'NONE') != 'NONE'
                      and tcol(x.findtext('TechPrereq')) is not None], key=lambda z: z[0])
        if col is not None and col > 0:
            prev = [z for z in cat if z[0] < col]
            nxt = [z for z in cat if z[0] > col]
            same = [z for z in cat if z[0] == col]
            if opt == 'CIVICOPTION_LANGUAGE' and same:
                rep.err(t, 'N same column %d as the live rung %s' % (col, same[0][1]))
            # PRIMER 4.6: a sidegrade between its live neighbours of the category WITHIN TWO ERAS - there must be live
            # civics of the category within two eras to compare with (the compare table lists the two by column)
            era = rec.get('era') if rec else None
            near = [z for z in cat if era and T.get(z[2].findtext('TechPrereq'), {}).get('era') in L.ERAS
                    and abs(L.era_index(era) - L.era_index(T[z[2].findtext('TechPrereq')]['era'])) <= 2]
            if era and not near:
                rep.err(t, 'D no live civic of the category within two eras to be a sidegrade of')
            e.set('_prev', prev[-1][1] if prev else '-')
            e.set('_next', nxt[0][1] if nxt else '-')
        else:       # unplaced draft technology: the compare table shows the planned neighbours (gen_ie's window)
            import gen_ie
            g = [x for x in gen_ie.CIVICS if 'CIVIC_HZ_' + x['key'] == t]
            if g:
                e.set('_prev', g[0].get('after') or '-')
                e.set('_next', g[0].get('before') or '-')
        # K / L
        if not e.findtext('Upkeep'):
            rep.err(t, 'K no Upkeep')
        aiw = ival(e, 'iAIWeight')
        if aiw > 10 or aiw < 0:
            rep.err(t, 'K iAIWeight %d outside 0-10' % aiw)
        if e.find('PropertyManipulators') is not None and not 2 <= aiw <= 10:
            rep.err(t, 'K property line without iAIWeight 2-10 (the AI cannot see properties)')
        if ival(e, 'iPopulationgrowthratepercentage') <= -100:
            rep.err(t, 'K growth at or below -100')
        an = ival(e, 'iAnarchyLength')
        if an != an_mode.get(opt):
            rep.err(t, 'L iAnarchyLength %d, the category\'s live weight is %s' % (an, an_mode.get(opt)))
        eff = [tg for tg in tags if tg not in NOT_EFFECT and tg not in CONVENTION.get(opt, ())]
        if opt != 'CIVICOPTION_LANGUAGE' and not 2 <= len(eff) <= 4:
            rep.err(t, 'K %d effect lines (sidegrade: 2-4): %s' % (len(eff), ', '.join(eff)))
        # M
        for tag_el, kind in (('BuildingType', 'building'), ('ImprovementType', 'improvement')):
            for x in e.iter(tag_el):
                r = names[kind].get(x.text)
                if r is None and kind == 'building' and x.text in rl_b:
                    # decision 14: a Language rung may name the Tongue's (RL) staged buildings
                    bt = rl_b[x.text]
                    bc = tcol(bt)
                    if opt != 'CIVICOPTION_LANGUAGE':
                        rep.err(t, 'M names RL building %s but is no Language civic (decision 14 pairs RL with the rungs)' % x.text)
                    elif bt != tech and not (bc is not None and col is not None and bc <= col):
                        rep.err(t, 'M RL building %s (%s) is not there when the civic is (%s)' % (x.text, bt, tech))
                    continue
                if r is None:
                    rep.err(t, 'M unknown %s %s' % (kind, x.text))
                    continue
                if r.get('dead'):
                    rep.err(t, 'M %s %s is dead (%s)' % (kind, x.text, r['dead']))
                bc = tcol(r.get('tech'))
                if col and bc is not None and bc > col:
                    rep.err(t, 'M %s %s arrives at column %s, after the civic (%s)' % (kind, x.text, bc, col))
        # H
        for k in ('TXT_KEY_' + t, 'TXT_KEY_%s_PEDIA' % t, 'TXT_KEY_%s_STRATEGY' % t):
            if k not in texts:
                rep.err(t, 'H text key %s missing' % k)
            elif k in live_text_keys:
                rep.err(t, 'H text key %s already live' % k)
        for k, s in texts.items():
            if re.search(r'[%<>&]', s.replace('%D1_AttitudeChange', '')):
                rep.err(k, 'H percent sign or markup in a text')
        pw = len(texts.get('TXT_KEY_%s_PEDIA' % t, '').split())
        if not 90 <= pw <= 150:
            rep.err(t, 'H pedia %d words (90-150)' % pw)
        st = texts.get('TXT_KEY_%s_STRATEGY' % t, '')
        if re.search(r'\d', st) or not 1 <= len(re.findall(r'[.!?](\s|$)', st)) <= 2:
            rep.err(t, 'H strategy must be 1-2 sentences without digits')
        if opt == 'CIVICOPTION_LANGUAGE':
            lang_new[t] = e
    stray = [k for k in texts if not any(k.startswith('TXT_KEY_' + t) for t in mine_types)
             and not k.startswith('TXT_KEY_CIVIC_ATTITUDE_HZ_IE_')]
    for k in stray:
        rep.err(k, 'H stray text key')
    for r in plan:
        if r['type'] not in mine_types:
            rep.warn(r['type'], 'G plan row not generated (dropped: its technology has no place and no fallback)')

    # ------------------------------------------------------------------ N the ladder
    ladder_line = check_ladder(rep, T, live, lang_new, tcol)

    # ------------------------------------------------------------------ P
    art = tsv(F_ART)
    ids = [r['id'] for r in art]
    for t in mine_types:
        want = 'hz_civic_' + t[len('CIVIC_HZ_'):].lower()
        if ids.count(want) != 1:
            rep.err(t, 'P art row %s missing or twice' % want)
        b = [e for e in mine if e.findtext('Type') == t][0].findtext('Button')
        if b != 'Art/Interface/Buttons/Horizons/%s.dds' % want:
            rep.err(t, 'P Button %s does not match the art id' % b)
    if len(ids) != len(mine_types):
        rep.err('art_IE.tsv', '%d rows for %d civics' % (len(ids), len(mine_types)))

    if '--tables' in argv:
        tables(mine, live, T, tcol, texts, ladder_line)
    print('ladder after the install: ' + ladder_line)
    return finish(rep)


def check_ladder(rep, T, live, lang_new, tcol):
    rungs = []
    for s, e in live:
        if e.findtext('CivicOptionType') == 'CIVICOPTION_LANGUAGE':
            rungs.append((tcol(e.findtext('TechPrereq')), e.findtext('Type'), e, False))
    for t, e in lang_new.items():
        c = tcol(e.findtext('TechPrereq'))
        assumed = False
        if c is None:          # unplaced draft: decision 6.4's place
            i = L.LADDER_NAMES.index(t)
            lo = [r[0] for r in rungs if r[1] == L.LADDER_NAMES[i - 1]]
            hi = [r[0] for r in rungs if r[1] == L.LADDER_NAMES[i + 1]]
            c, assumed = ((lo[0] if lo else 0) + (hi[0] if hi else 999)) / 2.0, True
            rep.warn(t, 'N column unknown (draft technology): ladder place assumed as decision 6.4 reads it')
        rungs.append((c, t, e, assumed))
    if any(r[0] is None for r in rungs):
        rep.err('ladder', 'a live language civic has no column: %s' % [r[1] for r in rungs if r[0] is None])
        return '?'
    rungs.sort(key=lambda r: (r[0], r[1]))
    order = [r[1] for r in rungs]
    named = [t for t in L.LADDER_NAMES if t in order]
    for t in order:
        if t not in L.LADDER_NAMES:
            rep.err(t, 'N language civic outside decision 6.4')
            return '?'
    vals = sorted(L.LADDER_TABLE[L.LADDER_NAMES.index(t)] for t in named)
    want = dict(zip(order, vals))
    if order != named:
        rep.warn('ladder', 'N order on the new grid differs from decision 6.4: values follow positions (SWAP) - %s'
                 % ', '.join('%s %d/%d' % (t, want[t][0], want[t][1]) for t in order
                             if want[t] != L.LADDER_TABLE[L.LADDER_NAMES.index(t)]))
    rows = []
    for c, t, e, assumed in rungs:
        if t in lang_new:
            cm = L.commerce(e)
            if (cm[0], cm[1]) != want[t]:
                rep.err(t, 'N gold/research %d/%d, its position on the ladder wants %d/%d (decision 6.4)'
                        % (cm[0], cm[1], want[t][0], want[t][1]))
            g, r, cu, es = cm
            blk = [(x.findtext('CivicType'), int(x.findtext('iAttitudeChange')), x.findtext('Description'))
                   for x in e.iter('CivicAttitudeChange')]
            live_blk = [(x.findtext('CivicType'), int(x.findtext('iAttitudeChange')), x.findtext('Description'))
                        for x in [z for s, z in live if z.findtext('Type') == 'CIVIC_CODIFIED'][0].iter('CivicAttitudeChange')]
            if blk != live_blk:
                rep.err(t, 'N the live Language attitude block is not carried verbatim')
            if ival(e, 'iAIWeight'):
                rep.err(t, 'N iAIWeight must be 0 (the AI is meant to climb the ladder)')
        else:
            g, r = want[t]
            cu, es = L.LADDER_CE[t]
        rows.append({'t': t, 'col': c, 'assumed': assumed, 'g': g, 'r': r, 'c': cu, 'e': es,
                     'h': ival(e, 'iCivicHappiness'), 'up': L.UPKEEP_STEP.get(e.findtext('Upkeep') or 'NONE', 0),
                     'm': dict((m, ival(e, m)) for m in MAINT), 'new': t in lang_new})
    nxt = dict((a['t'], b) for a, b in zip(rows, rows[1:]))
    for a, b in zip(rows, rows[1:]):
        if not (b['g'] > a['g'] and b['r'] > a['r']):
            rep.err(b['t'], 'N gold/research %d/%d do not rise over %s %d/%d' % (b['g'], b['r'], a['t'], a['g'], a['r']))
        elif b['g'] - a['g'] < 3 or b['r'] - a['r'] < 3:
            rep.err(b['t'], 'N step over %s is %+d/%+d (needs at least +3/+3)' % (a['t'], b['g'] - a['g'], b['r'] - a['r']))
        if b['new']:
            why = []
            if b['c'] < a['c']:
                why.append('culture %d < %d' % (b['c'], a['c']))
            if b['e'] < a['e']:
                why.append('espionage %d < %d' % (b['e'], a['e']))
            # review r11-rev-c (content\r11\review\LADDER_R11.md): happiness is NOT required to match the rung before -
            # a new rung with more happiness than the NEXT rung is an AI trap (the AI values a face per city far above
            # +3 percent gold / research and stays on the new rung); gold / research carry the "win"
            n = nxt.get(b['t'])
            if b['h'] < 0 or (n is not None and b['h'] > n['h']):
                why.append('happiness %d above the next rung %s (%d): an AI trap' % (b['h'], n['t'] if n else '-', n['h'] if n else 0))
            # review r11-rev-c: a new rung may cost what the NEXT rung costs (so that the next rung stays a clean win for a
            # large AI), never more; otherwise at most one step over the rung before
            if b['up'] > max(a['up'] + 1, n['up'] if n is not None else 0):
                why.append('upkeep above both one step over the rung before and the next rung')
            for m in MAINT:
                if b['m'][m] > max(a['m'][m], 0):
                    why.append('%s %+d worse than %+d' % (m, b['m'][m], a['m'][m]))
            if why:
                rep.err(b['t'], 'N not a clear win over the rung before (%s): %s' % (a['t'], '; '.join(why)))
    base = [x for x in rows if x['t'] in L.BASELINE]
    for a, b in zip(base, base[1:]):
        if b['g'] - a['g'] < 5 or b['r'] - a['r'] < 5:
            rep.err(b['t'], 'N baseline step over %s is %+d/%+d (needs +5/+5)' % (a['t'], b['g'] - a['g'], b['r'] - a['r']))
    return ' < '.join('%s %d/%d%s' % (x['t'].replace('CIVIC_HZ_', '').replace('CIVIC_', '').title().replace('_', ' '),
                                      x['g'], x['r'], ' (NEW)' if x['new'] else '') for x in rows)


def fx(e):
    out = []
    for c in e:
        if c.tag in NOT_EFFECT or c.tag.startswith(('iRev', 'fRev', 'bRev')) or (c.text or '').strip() in ('0', '') and \
                len(list(c)) == 0 or (c.tag in LEN and all(x.text == '0' for x in c)) or (len(list(c)) == 0 and c.tag == 'Upkeep'):
            continue
        if len(list(c)) == 0:
            out.append('%s %s' % (c.tag, c.text))
        elif c.tag in LEN:
            out.append('%s %s' % (c.tag.replace('Modifiers', ''), '/'.join(x.text for x in c)))
        elif c.tag == 'CivicAttitudeChanges':
            out.append('attitudes %d' % len(list(c)))
        else:
            out.append('%s[%s]' % (c.tag, ','.join(' '.join(y.text for y in x.iter() if y is not x and y.text and
                                                            y.text.strip() and len(list(y)) == 0) for x in c)))
    return '; '.join(out)


def tables(mine, live, T, tcol, texts, ladder_line):
    out = ['# Batch IE - compare table (written by verify_ie.py --tables)', '',
           'Columns are on the NEW grid (weave\\grid_after.tsv / TECH_PLAN_R11.tsv). For each new civic: the live civic before '
           'and after it in its category, then the new civic.', '']
    for e in mine:
        t = e.findtext('Type')
        out.append('## %s (%s) - %s, column %s, %s, anarchy %s' % (texts.get('TXT_KEY_' + t), t,
                   e.findtext('CivicOptionType').replace('CIVICOPTION_', ''), tcol(e.findtext('TechPrereq')),
                   e.findtext('Upkeep'), e.findtext('iAnarchyLength')))
        out.append('')
        out.append('| civic | tech (col) | upkeep | lines |')
        out.append('|---|---|---|---|')
        for side in ('_prev', '_next'):
            n = e.get(side)
            if n and n != '-':
                z = [x for s, x in live if x.findtext('Type') == n][0]
                out.append('| %s (live, %s) | %s (%s) | %s | %s |' % (n, 'before' if side == '_prev' else 'after',
                           z.findtext('TechPrereq'), tcol(z.findtext('TechPrereq')), z.findtext('Upkeep'), fx(z)))
            if side == '_prev':
                out.append('| **%s (NEW)** | %s (%s) | %s | %s |' % (t, e.findtext('TechPrereq'), tcol(e.findtext('TechPrereq')),
                                                                   e.findtext('Upkeep'), fx(e)))
        out.append('')
    out += ['## The language ladder after the install', '', ladder_line, '']
    open(os.path.join(L.HERE, 'compare_IE.md'), 'w', encoding='ascii', newline='\n').write('\n'.join(out) + '\n')


def finish(rep):
    for l in rep.e + rep.w:
        print(l)
    print('ERRORS: %d   WARNINGS: %d' % (len(rep.e), len(rep.w)))
    return 1 if rep.e else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
