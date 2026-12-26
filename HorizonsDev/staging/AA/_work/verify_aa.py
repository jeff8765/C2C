# -*- coding: utf-8 -*-
"""verify_aa.py - independent checker for Horizons batch AA (Spirit of the Age).

Reads the staged XML (not the generator's table) plus the live mod and the DLL source, and proves:
  * 10 triggers EVENTTRIGGER_HZ_AGE_<ERA> with exactly the gateway tech as OrPreReqs and the next era's gateway as
    ObsoleteTechs (none for Stellar), iWeight -1, not recurring, iPercentGamesActive 100, capital pattern;
    each gateway is the lowest-column enabled tech of its era in the live tech XML;
  * 30 events, three per trigger, each granting its own spirit building with iBuildingChange 1 and carrying no other
    effect and no cost of any kind (rule 9: the -1 trigger can always be closed);
  * 30 buildings: event-only (iCost -1, no PrereqTech), uncapturable exactly like the round-5 crowns (bNeverCapture,
    no iConquestProb), no instance limits, the right ObsoleteTech, the live all-maps category list, and exactly ONE
    effect tag - a tag the DLL applies player-wide (CvPlayer::processBuilding), used by at least two live buildings,
    and within the era cap of notes_AA.md;
  * three different kinds of effect per era;
  * texts: every key present once, ASCII, no stray percent sign or markup, word counts; names free;
  * art_AA.tsv: 10 event rows + 30 icon rows matching EventArt and ArtDefineTag.
Prints the DLL line numbers the notes cite.  Run: python verify_aa.py
"""
import os, re, csv, glob, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AA))
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
MH = os.path.join(AA, 'Modules', 'Horizons')

ERAS = [('ANCIENT', 'TECH_SEDENTARY_LIFESTYLE', 'C2C_ERA_ANCIENT'),
        ('CLASSICAL', 'TECH_CLASSICAL_LIFESTYLE', 'C2C_ERA_CLASSICAL'),
        ('MEDIEVAL', 'TECH_MEDIEVAL_LIFESTYLE', 'C2C_ERA_MEDIEVAL'),
        ('RENAISSANCE', 'TECH_RENAISSANCE_LIFESTYLE', 'C2C_ERA_RENAISSANCE'),
        ('INDUSTRIAL', 'TECH_INDUSTRIAL_LIFESTYLE', 'C2C_ERA_INDUSTRIAL'),
        ('ATOMIC', 'TECH_ATOMIC_LIFESTYLE', 'C2C_ERA_ATOMIC'),
        ('INFORMATION', 'TECH_INFORMATION_LIFESTYLE', 'C2C_ERA_INFORMATION'),
        ('NANOTECH', 'TECH_NANOTECH_LIFESTYLE', 'C2C_ERA_NANOTECH'),
        ('TRANSHUMAN', 'TECH_TRANSHUMAN_LIFESTYLE', 'C2C_ERA_TRANSHUMAN'),
        ('STELLAR', 'TECH_GALACTIC_LIFESTYLE', 'C2C_ERA_GALACTIC')]

# effect tag -> (CvBuildingInfo member read, getter that CvPlayer::processBuilding must call)
EFFECT_TAGS = {
    'iGlobalHealth': ('m_iGlobalHealth', 'getGlobalHealth()'),
    'iGlobalHappiness': ('m_iGlobalHappiness', 'getGlobalHappiness()'),
    'iGlobalTradeRoutes': ('m_iGlobalTradeRoutes', 'getGlobalTradeRoutes()'),
    'iGlobalMaintenanceModifier': ('m_iGlobalMaintenanceModifier', 'getGlobalMaintenanceModifier()'),
    'iWorkerSpeedModifier': ('m_iWorkerSpeedModifier', 'getWorkerSpeedModifier()'),
    'iGlobalGreatPeopleRateModifier': ('m_iGlobalGreatPeopleRateModifier', 'getGlobalGreatPeopleRateModifier()'),
    'iGreatGeneralRateModifier': ('m_iGreatGeneralRateModifier', 'getGreatGeneralRateModifier()'),
    'iGlobalHurryModifier': ('m_iGlobalHurryModifier', 'getGlobalHurryModifier()'),
    'GlobalCommerceModifiers': (None, 'getGlobalCommerceModifier(iI)'),
    'GlobalYieldModifiers': (None, 'getGlobalYieldModifier(iI)'),
}
META = {'Type', 'MapCategoryTypes', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'ObsoleteTech',
        'bNukeImmune', 'iCost', 'iAsset', 'bNeverCapture'}

# era caps (index into ERAS) per effect kind: the strongest value notes_AA.md allows (civic / national wonder table)
FLAT_CAP = {'iGlobalHealth': [1, 1, 1, 2, 2, 2, 2, 3, 3, 3], 'iGlobalHappiness': [1, 1, 1, 1, 2, 2, 2, 2, 2, 2],
            'iGlobalTradeRoutes': [1] * 10}
PCT_CAP = [25, 25, 25, 25, 25, 25, 25, 25, 25, 25]          # absolute value of any percent modifier
COMMERCE_YIELD_CAP = [5, 5, 10, 10, 10, 10, 10, 10, 10, 10]  # GlobalCommerce/YieldModifiers by era

P = []


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if ln(c)]


def txt(e):
    return None if e is None else (e.text or '').strip()


def infos(path, tag):
    root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    out = {}
    for el in root.iter():
        if ln(el) == tag:
            d = {}
            for c in kids(el):
                d.setdefault(ln(c), c)
            out[txt(d['Type'])] = d
    return out


def leaves(el, name):
    return [txt(x) for x in el.iter() if ln(x) == name]


def fail(msg):
    P.append(msg)


def srcfile(name):
    with open(os.path.join(SRC, name), encoding='latin-1') as f:
        return f.read().split('\n')


def find(lines, pat, start=0):
    r = re.compile(pat)
    for i in range(start, len(lines)):
        if r.search(lines[i]):
            return i
    return -1


def body_of(lines, sig):
    """lines (0-based) [start, end) of the function whose signature matches sig."""
    s = find(lines, sig)
    if s < 0:
        return s, s
    depth, seen = 0, False
    for i in range(s, len(lines)):
        depth += lines[i].count('{') - lines[i].count('}')
        if '{' in lines[i]:
            seen = True
        if seen and depth == 0:
            return s, i + 1
    return s, len(lines)


# ------------------------------------------------------------------------------------------------- live data
def live_techs():
    eras, x, dis = {}, {}, {}
    files = [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')] + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*CIV4TechInfos.xml'), recursive=True)
    for f in files:
        try:
            root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
        except Exception:
            continue
        for el in root.iter():
            if ln(el) != 'TechInfo':
                continue
            d = {ln(c): c for c in kids(el)}
            t = txt(d.get('Type'))
            if not t:
                continue
            if 'Era' in d:
                eras[t] = txt(d['Era'])
            if 'iGridX' in d:
                x[t] = int(txt(d['iGridX']))
            if 'bDisable' in d:
                dis[t] = txt(d['bDisable']) == '1'
    return eras, x, dis


def live_all_maps():
    p2k = os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000', 'P2K_CIV4BuildingInfos.xml')
    b = infos(p2k, 'BuildingInfo')
    out = {}
    for t in ('BUILDING_EFFECT_GALACTIC_ECONOMY', 'BUILDING_EFFECT_SOLAR_ECONOMY'):
        if t in b:
            out[t] = leaves(b[t]['MapCategoryTypes'], 'MapCategoryType')
    return out


def live_tag_users(tags):
    files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*BuildingInfos.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'), recursive=True)
    users = {t: [] for t in tags}
    for f in files:
        if '_AA_' in os.path.basename(f):
            continue
        try:
            root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        except Exception:
            continue
        for el in root.iter():
            if ln(el) != 'BuildingInfo':
                continue
            d = {ln(c): c for c in kids(el)}
            for t in tags:
                if t in d and any(v not in ('0', '', None) for v in [txt(d[t])] + leaves(d[t], 'iCommerce') + leaves(d[t], 'iYield')):
                    users[t].append(txt(d.get('Type')))
    return users


def names_existing():
    out = set()
    with open(os.path.join(HZ, 'content', 'r6', 'names_existing_r6.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            out.add((r['name'] or '').lower())
            out.add(r['type'])
    return out


# ------------------------------------------------------------------------------------------------- checks
def main():
    trig = infos(os.path.join(MH, 'Horizons_AA_CIV4EventTriggerInfos.xml'), 'EventTriggerInfo')
    evs = infos(os.path.join(MH, 'Horizons_AA_CIV4EventInfos.xml'), 'EventInfo')
    bld = infos(os.path.join(MH, 'Horizons_AA_CIV4BuildingInfos.xml'), 'BuildingInfo')
    troot = etree.parse(os.path.join(AA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AA_CIV4GameText.xml'),
                        etree.XMLParser(remove_comments=True)).getroot()
    TEXT = {}
    for t in troot.iter():
        if ln(t) == 'TEXT':
            k = txt([c for c in t if ln(c) == 'Tag'][0])
            if k in TEXT:
                fail('text key %s defined twice' % k)
            TEXT[k] = txt([c for c in t if ln(c) == 'English'][0])

    tera, tx, tdis = live_techs()
    gates = [g for _, g, _ in ERAS]
    # -- gateways are real, enabled, of their era, and the lowest column of that era
    for code, g, era in ERAS:
        if g not in tera:
            fail('%s: gateway %s not in the live tech XML' % (code, g))
            continue
        if tdis.get(g):
            fail('%s: gateway %s is disabled' % (code, g))
        if tera[g] != era:
            fail('%s: gateway %s is of era %s' % (code, g, tera[g]))
        same = [t for t, e in tera.items() if e == era and not tdis.get(t)]
        if min(tx.get(t, 999) for t in same) != tx.get(g):
            fail('%s: %s is not the lowest-column enabled tech of %s' % (code, g, era))

    # -- triggers
    if len(trig) != 10:
        fail('%d triggers (want 10)' % len(trig))
    granted = {}
    for i, (code, g, _) in enumerate(ERAS):
        t = 'EVENTTRIGGER_HZ_AGE_%s' % code
        d = trig.get(t)
        if d is None:
            fail('missing trigger %s' % t)
            continue
        want_ob = [gates[i + 1]] if i + 1 < len(gates) else []
        chk = [
            (txt(d.get('iWeight')) == '-1', 'iWeight must be -1'),
            (txt(d.get('bRecurring')) in (None, '0'), 'must not be recurring'),
            (txt(d.get('iPercentGamesActive')) == '100', 'iPercentGamesActive must be 100'),
            ('OrPreReqs' in d and leaves(d['OrPreReqs'], 'PrereqTech') == [g], 'OrPreReqs must be exactly %s' % g),
            ('AndPreReqs' not in d, 'no AndPreReqs'),
            ((leaves(d['ObsoleteTechs'], 'ObsoleteTech') if 'ObsoleteTechs' in d else []) == want_ob,
             'ObsoleteTechs must be exactly %s' % (want_ob or 'none')),
            (txt(d.get('bPickCity')) == '1', 'bPickCity 1'),
            ('BuildingsRequired' in d and leaves(d['BuildingsRequired'], 'Building') == ['BUILDING_PALACE'],
             'BuildingsRequired must be exactly BUILDING_PALACE'),
            (txt(d.get('iNumBuildings')) == '1', 'iNumBuildings 1'),
            (not any(k in d for k in ('bGlobal', 'bTeam', 'PrereqEvents', 'iNumPlotsRequired', 'bOwnPlot',
                                       'FeaturesRequired', 'TerrainsRequired', 'iMinPopulation', 'Civic',
                                       'PythonCanDo', 'PythonCanDoCity')), 'no global/team/plot/event/python condition'),
            (txt(d.get('EventArt')) == 'Art/Event_Images/Horizons/hz_age_%s.dds' % code.lower(), 'EventArt path'),
            ('TriggerTexts' in d and leaves(d['TriggerTexts'], 'Text') == ['TXT_KEY_EVENT_TRIGGER_HZ_AGE_%s' % code],
             'trigger text key'),
            (txt(d.get('bShowPlot')) == '0', 'bShowPlot 0'),
        ]
        for ok, msg in chk:
            if not ok:
                fail('%s: %s' % (t, msg))
        ev = leaves(d['Events'], 'Event') if 'Events' in d else []
        if ev != ['EVENT_HZ_AGE_%s_%d' % (code, k) for k in (1, 2, 3)]:
            fail('%s: events %s' % (t, ev))
        kinds = []
        for k, e in enumerate(ev, 1):
            ed = evs.get(e)
            if ed is None:
                fail('%s: event %s missing' % (t, e))
                continue
            extra = set(ed) - {'Type', 'Description', 'bPickCity', 'Building', 'iBuildingChange', 'Button', 'iAIValue'}
            if txt(ed.get('iAIValue')) not in ('1', '5000'):
                fail('%s: iAIValue %s (1, or 5000 for a nudged choice)' % (e, txt(ed.get('iAIValue'))))
            if extra:
                fail('%s: carries more than the grant (cost or effect): %s' % (e, sorted(extra)))
            if txt(ed.get('bPickCity')) != '1' or txt(ed.get('iBuildingChange')) != '1':
                fail('%s: needs bPickCity 1 and iBuildingChange 1' % e)
            b = txt(ed.get('Building'))
            if not b or b not in bld:
                fail('%s: grants %s, not one of this batch\'s spirits' % (e, b))
                continue
            granted.setdefault(b, []).append((e, i))
            if txt(ed.get('Description')) != 'TXT_KEY_' + e or ('TXT_KEY_' + e) not in TEXT:
                fail('%s: description key' % e)
            eff = [k2 for k2 in bld[b] if k2 not in META]
            kinds.append(tuple(eff) + tuple(leaves(bld[b][eff[0]], 'iCommerce') + leaves(bld[b][eff[0]], 'iYield')
                                            if eff and eff[0] in ('GlobalCommerceModifiers', 'GlobalYieldModifiers')
                                            else []))
        nud = [e for e in ev if e in evs and txt(evs[e].get('iAIValue')) == '5000']
        if code in ('MEDIEVAL', 'ATOMIC') and not nud:
            fail('%s: no AI nudge in this era (review AA-3)' % t)
        if len(nud) > 2:
            fail('%s: %d nudged choices' % (t, len(nud)))
        if len(set(kinds)) != 3:
            fail('%s: the three spirits are not three different kinds of effect: %s' % (t, kinds))
    if len(evs) != 30:
        fail('%d events (want 30)' % len(evs))

    # -- buildings
    allmaps = live_all_maps()
    ref = allmaps.get('BUILDING_EFFECT_GALACTIC_ECONOMY')
    if not ref or len(ref) != 15:
        fail('could not read the live all-maps category list: %s' % allmaps)
    used_tags = set()
    for b, d in bld.items():
        if b not in granted or len(granted[b]) != 1:
            fail('%s: granted by %s (want exactly one event)' % (b, granted.get(b)))
            continue
        i = granted[b][0][1]
        want_ob = gates[i + 2] if i + 2 < len(gates) else None
        chk = [
            (b.startswith('BUILDING_HZ_SPIRIT_'), 'Type prefix'),
            (txt(d.get('iCost')) == '-1', 'iCost -1'),
            ('PrereqTech' not in d and 'TechTypes' not in d, 'no PrereqTech'),
            (txt(d.get('bNeverCapture')) == '1', 'bNeverCapture 1 (the round-5 crown pattern)'),
            ('iConquestProb' not in d, 'no iConquestProb (crown pattern)'),
            ('iMaxGlobalInstances' not in d and 'iMaxPlayerInstances' not in d, 'no instance limit'),
            ('MovieDefineTag' not in d, 'no MovieDefineTag'),
            (txt(d.get('bNukeImmune')) == '1', 'bNukeImmune 1'),
            (txt(d.get('ObsoleteTech')) == want_ob, 'ObsoleteTech must be %s' % want_ob),
            ('MapCategoryTypes' in d and leaves(d['MapCategoryTypes'], 'MapCategoryType') == ref,
             'MapCategoryTypes must be the live all-maps list'),
            (txt(d.get('ArtDefineTag')) == 'ART_DEF_' + b, 'ArtDefineTag'),
        ]
        for ok, msg in chk:
            if not ok:
                fail('%s: %s' % (b, msg))
        for key, suf in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
            if txt(d.get(key)) != 'TXT_KEY_%s%s' % (b, suf) or ('TXT_KEY_%s%s' % (b, suf)) not in TEXT:
                fail('%s: %s key' % (b, key))
        eff = [k for k in d if k not in META]
        if len(eff) != 1:
            fail('%s: %d effect tags %s (want exactly one)' % (b, len(eff), eff))
            continue
        tag = eff[0]
        used_tags.add(tag)
        if tag not in EFFECT_TAGS:
            fail('%s: effect tag %s is not on the player-wide list' % (b, tag))
            continue
        if tag in ('GlobalCommerceModifiers', 'GlobalYieldModifiers'):
            vals = [int(v) for v in leaves(d[tag], 'iCommerce' if tag[6] == 'C' else 'iYield')]
            nz = [v for v in vals if v]
            if len(nz) != 1:
                fail('%s: %s must change exactly one entry: %s' % (b, tag, vals))
            elif not 0 < nz[0] <= COMMERCE_YIELD_CAP[i]:
                fail('%s: %s %d above the era cap %d' % (b, tag, nz[0], COMMERCE_YIELD_CAP[i]))
        else:
            v = int(txt(d[tag]))
            if tag in FLAT_CAP:
                if not 0 < v <= FLAT_CAP[tag][i]:
                    fail('%s: %s %d outside 1..%d' % (b, tag, v, FLAT_CAP[tag][i]))
            elif not 0 < abs(v) <= PCT_CAP[i]:
                fail('%s: %s %d above the era cap %d' % (b, tag, v, PCT_CAP[i]))
            if tag in ('iGlobalMaintenanceModifier', 'iGlobalHurryModifier') and v >= 0:
                fail('%s: %s must be negative (a discount)' % (b, tag))

    # -- the DLL: each effect tag is read and applied player-wide
    bi = srcfile('CvBuildingInfo.cpp')
    pl = srcfile('CvPlayer.cpp')
    ps, pe = body_of(pl, r'^void CvPlayer::processBuilding\(')
    pbody = '\n'.join(pl[ps:pe])
    print('DLL: CvPlayer::processBuilding = CvPlayer.cpp %d-%d' % (ps + 1, pe))
    for tag in sorted(used_tags):
        if tag not in EFFECT_TAGS:
            continue
        rd = find(bi, r'L"%s"' % tag)
        getter = EFFECT_TAGS[tag][1]
        gl = find(pl, re.escape('kBuilding.' + getter), ps)
        if rd < 0:
            fail('DLL: CvBuildingInfo::read does not read %s' % tag)
        if gl < 0 or gl >= pe:
            fail('DLL: CvPlayer::processBuilding does not apply %s (%s)' % (tag, getter))
        else:
            print('  %-32s read CvBuildingInfo.cpp:%d  applied CvPlayer.cpp:%d  %s' % (
                tag, rd + 1, gl + 1, pl[gl].strip()[:80]))
    users = live_tag_users(sorted(used_tags))
    for tag in sorted(used_tags):
        u = sorted(set(x for x in users[tag] if x))
        if len(u) < 2:
            fail('%s is used by fewer than two live buildings: %s' % (tag, u))
        else:
            print('  %-32s live users: %d, e.g. %s' % (tag, len(u), ', '.join(u[:3])))
    ietp = find(pl, r'^bool CvPlayer::isEventTriggerPossible')
    for label, pat, start in (('CvPlayer::doEvents -1 trigger', r'if \(iWeight == -1\)', 0),
                              ('CvPlayer::isEventTriggerPossible', r'^bool CvPlayer::isEventTriggerPossible', 0),
                              ('  ObsoleteTechs test', r'getNumObsoleteTechs\(\) > 0', ietp),
                              ('  not recurring + fired test', r'!kTrigger.isRecurring\(\) && isTriggerFired', ietp),
                              ('  OrPreReqs test', r'getNumPrereqOrTechs\(\) > 0', ietp),
                              ('CvPlayer::applyEvent setTriggerFired', r'setTriggerFired\(\*pTriggeredData, true\)', 0),
                              ('CvPlayer::acquireCity bNeverCapture', r'isNeverCapture\(\)', 0)):
        print('DLL: %-40s CvPlayer.cpp:%d' % (label, find(pl, pat, start) + 1))
    cc = srcfile('CvCity.cpp')
    for label, pat in (('CvCity::isEventTriggerPossible', r'^bool CvCity::isEventTriggerPossible'),
                       ('  BuildingsRequired isActiveBuilding', r'isActiveBuilding\(\(BuildingTypes\)kTrigger.getBuildingRequired'),
                       ('CvCity::canApplyEvent refuses a held building', r'if \(hasBuilding\(\(BuildingTypes\)kEvent.getBuilding\(\)\)\)')):
        print('DLL: %-40s CvCity.cpp:%d' % (label, find(cc, pat) + 1))

    # -- texts
    taken = names_existing()
    for k, v in TEXT.items():
        if v is None:
            fail('%s: empty' % k)
            continue
        try:
            v.encode('ascii')
        except UnicodeEncodeError:
            fail('%s: non-ASCII' % k)
        if re.sub(r'%s2_city', '', v).count('%'):
            fail('%s: percent sign' % k)
        if '%s2_city' in v and not k.startswith('TXT_KEY_EVENT_TRIGGER_'):
            fail('%s: placeholder outside a trigger text' % k)
        if any(c in v for c in '<>&[]'):
            fail('%s: markup character' % k)
        n = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-,.]*", v.replace('%s2_city', 'X')))
        if k.startswith('TXT_KEY_EVENT_TRIGGER_') and not 60 <= n <= 90:
            fail('%s: %d words (want 60-90)' % (k, n))
        if k.endswith('_PEDIA') and not 60 <= n <= 100:
            fail('%s: %d words (want 60-100)' % (k, n))
        if k.endswith('_STRATEGY') and (re.search(r'\d', v) or v.count('. ') != 1 or not v.endswith('.')
                                        or 'No Events' not in v or 'single turn' not in v):
            fail('%s: strategy must be advice + the lifetime sentence (entering an era, single turn, No Events)' % k)
        if k.startswith('TXT_KEY_EVENT_HZ_AGE_') and (n > 20 or not v.endswith('.')):
            fail('%s: choice must be one short line' % k)
    for b in bld:
        nm = TEXT.get('TXT_KEY_' + b, '')
        if not nm.startswith('Spirit of '):
            fail('%s: name %r' % (b, nm))
        if nm.lower() in taken or b in taken:
            fail('%s: name or Type already exists in the game' % b)
    for t in list(trig) + list(evs):
        if t in taken:
            fail('%s: Type already exists' % t)
    want_keys = set(['TXT_KEY_EVENT_TRIGGER_HZ_AGE_%s' % c for c, _, _ in ERAS] +
                    ['TXT_KEY_' + e for e in evs] +
                    ['TXT_KEY_%s%s' % (b, s) for b in bld for s in ('', '_PEDIA', '_STRATEGY')])
    if set(TEXT) != want_keys:
        fail('text keys: missing %s, unused %s' % (sorted(want_keys - set(TEXT)), sorted(set(TEXT) - want_keys)))

    # -- art requests
    with open(os.path.join(AA, 'art_AA.tsv'), encoding='ascii') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    ev_ids = sorted(r['id'] for r in rows if r['kind'] == 'event')
    ic_ids = sorted(r['id'] for r in rows if r['kind'] == 'icon')
    if ev_ids != sorted('hz_age_%s' % c.lower() for c, _, _ in ERAS):
        fail('art: event rows %s' % ev_ids)
    if ic_ids != sorted(b[len('BUILDING_'):].lower() for b in bld):
        fail('art: icon rows do not match the 30 buildings')
    for r in rows:
        if len((r['brief'] or '').split()) < 25 or not r['subject']:
            fail('art %s: brief too short' % r['id'])
    if len(rows) != 40:
        fail('art: %d rows (want 40)' % len(rows))

    print('triggers %d, events %d, buildings %d, text keys %d, art rows %d' % (len(trig), len(evs), len(bld),
                                                                                 len(TEXT), len(rows)))
    if P:
        print('PROBLEMS: %d' % len(P))
        for p in P:
            print('  - ' + p)
        sys.exit(1)
    print('verify_aa: all checks passed')


if __name__ == '__main__':
    main()
