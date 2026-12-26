# -*- coding: utf-8 -*-
import os, re, csv, glob, collections
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
EV = os.path.join(S, 'staging', 'EV')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()


def kids(e):
    return [c for c in e if ln(c)]


def first(e, n):
    for c in kids(e):
        if ln(c) == n:
            return c
    return None


def t(e, n, d=None):
    c = first(e, n)
    return (c.text or '').strip() if c is not None else d


def alltext(e, n):
    return [(c.text or '').strip() for c in e.iter() if ln(c) == n]


trig = parse(os.path.join(EV, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventTriggerInfos.xml'))
evs = parse(os.path.join(EV, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventInfos.xml'))
txtroot = parse(os.path.join(EV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EV_CIV4GameText.xml'))
TEXT = {}
for x in txtroot.iter():
    if ln(x) == 'TEXT':
        TEXT[t(x, 'Tag')] = t(x, 'English')
E = {}
for e in evs.iter():
    if ln(e) == 'EventInfo':
        E[t(e, 'Type')] = e
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
B = {r['Type']: r for r in rows}
# tech info
TECH = {}
for x in parse(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')).iter():
    if ln(x) == 'TechInfo':
        TECH[t(x, 'Type')] = (t(x, 'Era'), t(x, 'iGridX'), t(x, 'bDisable', '0'))

CITY_EFFECTS = {'iHappy', 'iHealth', 'iHurryAnger', 'iHappyTurns', 'iRevoltTurns', 'iFood', 'iFoodPercent', 'iPopulationChange',
                'Building', 'iBuildingChange', 'FreeSpecialistCounts', 'iCulture', 'iMinPillage', 'iMaxPillage', 'iConvertOwnCities',
                'Properties'}
PH = re.compile(r'%[sdSD]\d+(:\d+)?(_[a-z_]+)?')
used_events = set()
out = []
for tr in trig.iter():
    if ln(tr) != 'EventTriggerInfo':
        continue
    ty = t(tr, 'Type')
    w = int(t(tr, 'iWeight', '0'))
    rec = t(tr, 'bRecurring', '0') == '1'
    pick = t(tr, 'bPickCity', '0') == '1'
    blds = alltext(first(tr, 'BuildingsRequired'), 'Building') if first(tr, 'BuildingsRequired') is not None else []
    nb = int(t(tr, 'iNumBuildings', '0'))
    issues = []
    if t(tr, 'iPercentGamesActive') != '100':
        issues.append('iPercentGamesActive=%s' % t(tr, 'iPercentGamesActive'))
    if w == 0:
        issues.append('weight 0')
    if w < 0 and rec:
        issues.append('NEG WEIGHT + RECURRING')
    if w < 0 and w != -1:
        issues.append('weight %d (only -1 fires)' % w)
    if blds and nb < 1:
        issues.append('BuildingsRequired ignored (iNumBuildings 0)')
    if t(tr, 'bShowPlot', '1') != '0' and not t(tr, 'iNumPlotsRequired'):
        issues.append('bShowPlot default 1')
    for k in ('PythonCanDo', 'PythonCanDoCity', 'PythonCallback', 'NotImprovementsRequired', 'bNotOnCity'):
        if first(tr, k) is not None:
            issues.append('uses ' + k)
    # building eras
    beras = []
    for b in blds:
        r = B.get(b)
        if not r:
            issues.append('unknown building ' + b)
            continue
        if r['Buildable'] != '1':
            issues.append('DEAD building ' + b)
        beras.append('%s:%s/%s/x%s/%s/%s' % (b.replace('BUILDING_', ''), r['Class'], r['EffEra'], r['EffGridX'], r['MapCategories'], ('obs ' + r['ObsoleteTech']) if r['ObsoleteTech'] else ''))
    techs = alltext(tr, 'PrereqTech') + alltext(tr, 'ObsoleteTech')
    for tk in techs:
        if tk not in TECH:
            issues.append('unknown tech ' + tk)
        elif TECH[tk][2] == '1':
            issues.append('DISABLED tech ' + tk)
    chs = alltext(first(tr, 'Events'), 'Event')
    used_events.update(chs)
    # texts
    for k in alltext(first(tr, 'TriggerTexts'), 'Text') if first(tr, 'TriggerTexts') is not None else []:
        s = TEXT.get(k)
        if s is None:
            issues.append('missing text ' + k)
            continue
        for m in PH.finditer(s):
            num = int(re.match(r'%[sdSD](\d+)', m.group(0)).group(1))
            if num != 2 or not pick:
                if num not in (2, 5):
                    issues.append('TriggerText placeholder %s' % m.group(0))
                if num == 5 and nb < 1:
                    issues.append('%s5 building with no building pick')
    for k in alltext(first(tr, 'WorldNewsTexts'), 'Text') if first(tr, 'WorldNewsTexts') is not None else []:
        s = TEXT.get(k)
        if s is None:
            issues.append('missing text ' + k)
            continue
        for m in PH.finditer(s):
            num = int(re.match(r'%[sdSD](\d+)', m.group(0)).group(1))
            if num not in (1, 2):
                issues.append('WorldNews placeholder %s' % m.group(0))
            if num == 2 and not pick:
                issues.append('WorldNews city with no city')
    always = []
    chlines = []
    for c in chs:
        e = E.get(c)
        if e is None:
            issues.append('missing event ' + c)
            continue
        tags = set(ln(x) for x in kids(e))
        ep = t(e, 'bPickCity', '0') == '1'
        ce = tags & CITY_EFFECTS
        if ce and not (ep and pick):
            issues.append('%s city effects %s without bPickCity both' % (c, sorted(ce)))
        gold = int(t(e, 'iGold', '0')); rg = int(t(e, 'iRandomGold', '0'))
        if (gold < 0 or rg < 0) and t(e, 'bGameSpeedScale', '0') != '1':
            issues.append('%s gold cost w/o bGameSpeedScale' % c)
        can_fail = gold < 0 or rg < 0 or first(e, 'PrereqTech') is not None or first(e, 'iSpaceProductionMod') is not None \
            or int(t(e, 'iPopulationChange', '0')) < 0 or first(e, 'iBuildingChange') is not None or first(e, 'iTechPercent') is not None \
            or first(e, 'PythonCanDo') is not None
        if not can_fail:
            always.append(c)
        d = t(e, 'Description')
        if d not in TEXT:
            issues.append('missing desc ' + d)
        elif '%' in TEXT[d]:
            issues.append('%s description has %%' % c)
        for k in alltext(e, 'Text'):
            if k not in TEXT:
                issues.append('missing ' + k)
        effects = []
        for x in kids(e):
            n = ln(x)
            if n in ('Type', 'Description', 'Button', 'iAIValue', 'bPickCity'):
                continue
            if kids(x):
                effects.append('%s{%s}' % (n, ' '.join((y.text or '').strip() for y in x.iter() if not kids(y) and (y.text or '').strip())))
            else:
                effects.append('%s=%s' % (n, (x.text or '').strip()))
        chlines.append('    %s: %s' % (c.replace('EVENT_HZ_', ''), '; '.join(effects)))
        for ae in alltext(first(e, 'AdditionalEvents'), 'Event') if first(e, 'AdditionalEvents') is not None else []:
            used_events.add(ae)
            if ae not in E:
                issues.append('missing follow-up ' + ae)
    if not always:
        issues.append('NO ALWAYS-AVAILABLE CHOICE')
    meta = 'w=%d rec=%d glob=%s pick=%d nb=%d minpop=%s obs=%s pre=%s' % (w, rec, t(tr, 'bGlobal', '0'), pick, nb, t(tr, 'iMinPopulation'), alltext(tr, 'ObsoleteTech'), alltext(first(tr, 'OrPreReqs'), 'PrereqTech') + alltext(first(tr, 'AndPreReqs'), 'PrereqTech') if (first(tr, 'OrPreReqs') is not None or first(tr, 'AndPreReqs') is not None) else [])
    out.append('== %s  %s' % (ty, meta))
    out.append('   bld: ' + ' | '.join(beras))
    out.append('   art: ' + str(t(tr, 'EventArt')))
    out.extend(chlines)
    for i in issues:
        out.append('   !! ' + i)
for c in E:
    if c not in used_events:
        out.append('ORPHAN event ' + c)
# forbidden text
for k, s in TEXT.items():
    if re.search(r'[^\x20-\x7e]', s or ''):
        out.append('NONASCII ' + k)
    for bad in ('faster-than-light', 'faster than light', 'FTL', 'warp', 'hyperspace', 'alien', 'other star', 'interstellar', 'exoplanet', 'galaxy', 'Alpha Centauri', 'wormhole'):
        if bad.lower() in (s or '').lower():
            out.append('WORD %r in %s' % (bad, k))
    if re.search(r'[<>&]', s or ''):
        out.append('MARKUPCHAR ' + k)
    for m in re.finditer(r'\[[^\]]*\]', s or ''):
        out.append('BRACKET %s %s' % (k, m.group(0)))
open(os.path.join(S, 'review', 'ev_out.txt'), 'w').write('\n'.join(out))
print(len(out))
