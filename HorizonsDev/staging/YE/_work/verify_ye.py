# -*- coding: utf-8 -*-
"""Checker for batch YE (round 8): eight espionage missions. hz_validate.py has no EspionageMissionInfo kind, so this
script checks the shape against the live file and the engine rules read in HZ\\engine\\c2c\\Sources (notes_YE.md).

    python verify_ye.py          -> every finding, last line "verify_ye: N errors, M warnings"
"""
import csv
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
YE = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(YE))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
import gen_ye  # noqa: E402

MIS_XML = os.path.join(YE, 'Modules', 'Horizons', 'Horizons_YE_CIV4EspionageMissionInfo.xml')
TEXT_XML = os.path.join(YE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_YE_CIV4GameText.xml')
LIVE = os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4EspionageMissionInfo.xml')
NAMES = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')
DRAFT = os.path.join(HZ, 'content', 'r8', 'TECH_DRAFT_R8.tsv')
TREE = os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv')

ADV = 'GAMEOPTION_ADVANCED_ESPIONAGE'
# effects the live file only uses behind Advanced Espionage (CIV4EspionageMissionInfo.xml, 9 entries)
ADV_ONLY = ['bNuke', 'bRevolt', 'bDisablePower', 'iWarWearinessCounter', 'iSabatogeResearchCostFactor',
            'iRemoveReligionsCostFactor', 'iRemoveCorporationsCostFactor', 'iPlayerAnarchyCounter',
            'iBuyCityCostFactor']
# fields that make the target popup ask for a choice (CvDLLButtonPopup.cpp 1825-1951, first one wins)
DATA_FIELDS = ['iDestroyBuildingCostFactor', 'iDestroyUnitCostFactor', 'iDestroyProjectCostFactor',
               'iBuyTechCostFactor', 'iSwitchCivicCostFactor', 'iSwitchReligionCostFactor',
               'iRemoveReligionsCostFactor', 'iRemoveCorporationsCostFactor']
STACKING = ['iCityUnhappinessCounter', 'iCityRevoltCounter', 'iWarWearinessCounter', 'iCityPoisonWaterCounter']
GUARDED_BRANCHES = {'iCityPoisonWaterCounter', 'iCityUnhappinessCounter', 'iCityRevoltCounter'}
# AI_bestPlotEspionage (CvPlayerAI.cpp 15549-15897): a mission is considered only with one of these
AI_TRIGGERS = ['bDestroyImprovement', 'iBuyUnitCostFactor', 'bRevolt', 'bDisablePower', 'iWarWearinessCounter',
               'iBuyCityCostFactor', 'bNuke', 'iCityInsertCultureAmountFactor', 'iDestroyBuildingCostFactor',
               'iDestroyProjectCostFactor', 'iCityPoisonWaterCounter', 'iDestroyProductionCostFactor',
               'iStealTreasuryTypes', 'iCityRevoltCounter', 'iPlayerAnarchyCounter', 'iDestroyUnitCostFactor',
               'iCounterespionageNumTurns', 'iBuyTechCostFactor']

errors = []
warns = []
info = []


def err(m):
    errors.append(m)


def warn(m):
    warns.append(m)


def ns_strip(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def blank_comments(text):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), text, flags=re.S)


def ival(e, tag):
    v = e.findtext(tag)
    if v is None:
        return 0
    v = v.strip()
    return int(v) if re.match(r'^-?\d+$', v) else v


def main():
    names = {}
    display = {}
    with io.open(NAMES, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            names.setdefault(row['type'], row['kind'])
            if row['name']:
                display.setdefault(row['name'].strip().lower(), []).append(row['type'])
    shadow = set()
    with io.open(DRAFT, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            if row['thread'] == 'CH':
                shadow.add(row['type'])
    live_tech = {}
    with io.open(TREE, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            live_tech[row['type']] = row['enabled']

    # live shape and value ranges
    live = ns_strip(ET.fromstring(blank_comments(io.open(LIVE, encoding='utf-8').read()).encode('utf-8')))
    live_entries = list(live.iter('EspionageMissionInfo'))
    live_orders = set(tuple(c.tag for c in e) for e in live_entries)
    live_tags = set(t for o in live_orders for t in o)
    lo = {}
    hi = {}
    for e in live_entries:
        for c in e:
            v = ival(e, c.tag)
            if isinstance(v, int) and v not in (0, -1):
                lo[c.tag] = min(lo.get(c.tag, v), v)
                hi[c.tag] = max(hi.get(c.tag, v), v)

    root = ns_strip(ET.fromstring(io.open(MIS_XML, encoding='ascii').read().encode('ascii')))
    if root.tag != 'Civ4EspionageMissionInfo':
        err('root %s, expected Civ4EspionageMissionInfo (CvXMLLoadUtilitySet.cpp 1048)' % root.tag)
    entries = list(root.iter('EspionageMissionInfo'))
    if len(entries) != 8:
        err('%d missions, the guide asks for eight' % len(entries))

    troot = ns_strip(ET.fromstring(io.open(TEXT_XML, encoding='ascii').read().encode('ascii')))
    texts = {}
    for t in troot.iter('TEXT'):
        k = t.findtext('Tag')
        if k in texts:
            err('text key %s twice' % k)
        texts[k] = t.findtext('English') or ''
    for k, v in texts.items():
        if re.search(r'[^\x20-\x7e]', v):
            err('%s: non-ASCII' % k)
        for bad in ('%', '<', '>', '&', '--'):
            if bad in v:
                err('%s: forbidden "%s"' % (k, bad))

    seen_types = set()
    for e in entries:
        t = e.findtext('Type')
        if not t.startswith('ESPIONAGEMISSION_HZ_'):
            err('%s: Type outside ESPIONAGEMISSION_HZ_' % t)
        if t in seen_types or t in names:
            err('%s: Type exists already' % t)
        seen_types.add(t)
        order = tuple(c.tag for c in e)
        if len(order) != len(set(order)):
            err('%s: a tag twice' % t)
        for tag in order:
            if tag not in live_tags:
                err('%s: tag %s used by no live mission' % (t, tag))
        if order not in live_orders:
            err('%s: tag order is not one of the live entries\' orders' % t)
        key = e.findtext('Description')
        if key not in texts:
            err('%s: no text for %s' % (t, key))
        name = texts.get(key, '')
        clash = [x for x in display.get(name.strip().lower(), []) if x != t]
        if clash:
            err('%s: name "%s" clashes with %s' % (t, name, clash))
        f = dict((c.tag, ival(e, c.tag)) for c in e if c.tag not in ('Type', 'Description'))

        # passive missions are read by the Espionage Advisor as its four fixed constants (CvEspionageAdvisor.py
        # 117-127: the last passive mission of each kind wins) - never add one
        if f.get('bIsPassive'):
            err('%s: passive mission - would replace an advisor constant' % t)
        if not f.get('bTargetsCity'):
            err('%s: active missions of this batch target a city (bTargetsCity 1)' % t)
        cost = f.get('iCost', 0)
        if not 30 <= cost <= 45000:
            err('%s: iCost %s outside the live range 30..45000' % (t, cost))
        # magnitudes: new numbers are the point of a recombination; more than four times the live maximum (or a
        # sign the live file never uses) is an error, anything outside the live values is listed
        for tag, v in f.items():
            if isinstance(v, int) and v not in (0, -1) and tag in lo and tag not in ('iCost',):
                if v > 4 * max(hi[tag], 1) or (v < 0 and lo[tag] >= 0):
                    err('%s: %s %d far outside the live range %d..%d' % (t, tag, v, lo[tag], hi[tag]))
                elif not lo[tag] <= v <= hi[tag]:
                    info.append('%s: %s %d (live %d..%d)' % (t, tag, v, lo[tag], hi[tag]))

        # tech
        tech = f.get('TechPrereq')
        if tech in (None, 'NONE', 0):
            err('%s: no TechPrereq' % t)
        elif tech in shadow:
            pass
        elif live_tech.get(tech) == 'yes':
            pass
        else:
            err('%s: TechPrereq %s is neither a Shadow (CH) technology of the draft nor an enabled live one'
                % (t, tech))

        # option
        opt = f.get('PrereqGameOption', 'NONE')
        uses_adv = [x for x in ADV_ONLY if f.get(x)]
        if uses_adv and opt != ADV:
            err('%s: uses %s (live: only behind %s) without that option' % (t, uses_adv, ADV))
        if opt not in ('NONE', 0, ADV):
            err('%s: unknown option %s' % (t, opt))
        if not uses_adv and opt == ADV:
            warn('%s: gated on Advanced Espionage without an advanced effect' % t)

        # pricing branch and safety
        branch = None
        for fld in gen_ye.COST_ORDER:
            if f.get(fld):
                branch = fld
                break
        if branch is None:
            branch = 'fallback'
        effects = [x for x in gen_ye.COST_ORDER + ['bDisablePower', 'iWarWearinessCounter', 'bNuke', 'bRevolt',
                                                   'iCounterespionageNumTurns'] if f.get(x)]
        if len(set(effects) - {'iCounterespionageNumTurns'}) < 1:
            err('%s: no effect' % t)
        if f.get('iSabatogeResearchCostFactor') and branch != 'iSabatogeResearchCostFactor':
            err('%s: sabotage research outside its own price branch (NO_TECH read, CvPlayer.cpp 16647-16655)' % t)
        if (f.get('iCounterespionageMod') or f.get('iCounterespionageNumTurns')):
            if branch != 'iCounterespionageMod':
                err('%s: counterespionage priced by %s - its team modifier would stack (CvTeam.cpp 6319)' % (t, branch))
            if not (f.get('iCounterespionageMod') and f.get('iCounterespionageNumTurns')):
                err('%s: counterespionage needs both turns and modifier (CvPlayer.cpp 16836)' % t)
        stacking = [x for x in STACKING if f.get(x)]
        if stacking and branch not in GUARDED_BRANCHES and not f.get('bDisablePower'):
            err('%s: stacking counters %s priced by unguarded branch %s' % (t, stacking, branch))
        if f.get('iCityRevoltCounter') and f.get('iCityUnhappinessCounter') and branch == 'iCityUnhappinessCounter':
            if f['iCityRevoltCounter'] >= f['iCityUnhappinessCounter']:
                err('%s: revolt must be shorter than the unhappiness that guards it' % t)
        if f.get('iDestroyProductionCostFactor') and branch not in ('iDestroyProductionCostFactor',
                                                                    'iBuyTechCostFactor'):
            err('%s: destroy production priced by %s (cheap for a big build)' % (t, branch))
        scaling = [x for x in ('iStealTreasuryTypes', 'iBuyTechCostFactor', 'iCityInsertCultureCostFactor',
                               'iDestroyBuildingCostFactor', 'iDestroyProjectCostFactor', 'iBuyCityCostFactor',
                               'iSwitchCivicCostFactor', 'iSwitchReligionCostFactor') if f.get(x)]
        if len(scaling) > 1:
            err('%s: two scaling effects %s - only the first is priced' % (t, scaling))
        data = [x for x in DATA_FIELDS if f.get(x)]
        if len(data) > 1:
            err('%s: two target-choice fields %s (iExtraData would mean two things)' % (t, data))
        if bool(data) != bool(f.get('bIsTwoPhases')):
            err('%s: bIsTwoPhases must be set exactly when a target-choice field is used %s' % (t, data))
        if f.get('iCityInsertCultureAmountFactor') or f.get('iCityInsertCultureCostFactor'):
            if branch != 'iCityInsertCultureCostFactor':
                err('%s: insert culture priced by %s' % (t, branch))
        if not any(f.get(x) for x in AI_TRIGGERS):
            warn('%s: the AI never considers it (no trigger field of AI_bestPlotEspionage)' % t)

    # the table in the generator and the XML agree
    if [gen_ye.mtype(m) for m in gen_ye.MISSIONS] != [e.findtext('Type') for e in entries]:
        err('XML out of date - run gen_ye.py')

    for m in info:
        print('INFO  new magnitude ' + m)
    for m in errors:
        print('ERROR ' + m)
    for m in warns:
        print('WARN  ' + m)
    print('verify_ye: %d errors, %d warnings' % (len(errors), len(warns)))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
