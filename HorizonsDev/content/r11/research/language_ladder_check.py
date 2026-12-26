# -*- coding: ascii -*-
"""Round 11, decision 1: prove the language ladder from the INSTALLED files (read-only).

Reads Assets/XML/Civilizations/CIV4CivicInfos.xml and every *_CIV4CivicInfos.xml under Assets/Modules (a real XML
parser, so commented-out XML is ignored), the technologies from Assets/XML/Technologies/CIV4TechInfos.xml and every
*_CIV4TechInfos.xml under Assets/Modules (a module entry of the same Type overrides the core one's grid column).
Prints every CIVICOPTION_LANGUAGE civic ordered by its technology's grid column (Nonverbal, without technology, first)
with gold / research / culture / espionage, upkeep, happiness and maintenance lines, and asserts:
  * gold and research rise strictly from rung to rung;
  * each baseline (core) civic gains at least 5 gold and 5 research over the previous baseline civic.
Exit 0 = the ladder holds; 1 = an assertion failed.

    python content\\r11\\research\\language_ladder_check.py
"""
import os, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')
CORE_CIVICS = os.path.join(ASSETS, 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
CORE_TECHS = os.path.join(ASSETS, 'XML', 'Technologies', 'CIV4TechInfos.xml')
OPTION = 'CIVICOPTION_LANGUAGE'
HAPPY = ['iCivicHappiness', 'iStateReligionHappiness', 'iNonStateReligionHappiness', 'iLargestCityHappiness',
         'iCivicPercentAnger', 'iHappyPerMilitaryUnit']
MAINT = ['iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier']
SHORT = {'iCivicHappiness': 'happy', 'iStateReligionHappiness': 'SR happy', 'iNonStateReligionHappiness': 'non-SR happy',
         'iLargestCityHappiness': 'largest-city happy', 'iCivicPercentAnger': 'anger %', 'iHappyPerMilitaryUnit': 'happy/unit',
         'iDistanceMaintenanceModifier': 'distance', 'iNumCitiesMaintenanceModifier': 'cities',
         'iHomeAreaMaintenanceModifier': 'home area', 'iOtherAreaMaintenanceModifier': 'other area',
         'iCorporationMaintenanceModifier': 'corporations'}


def local(tag):
    return tag.split('}', 1)[1] if '}' in tag else tag


def child(e, name):
    for c in e:
        if isinstance(c.tag, str) and local(c.tag) == name:
            return c
    return None


def text(e, name, default=None):
    c = child(e, name)
    return c.text.strip() if c is not None and c.text else default


def infos(path, name):
    root = ET.parse(path).getroot()
    return [e for e in root.iter() if isinstance(e.tag, str) and local(e.tag) == name]


def module_files(suffix):
    out = []
    for base, dirs, files in os.walk(os.path.join(ASSETS, 'Modules')):
        for f in sorted(files):
            if f.endswith(suffix):
                out.append(os.path.join(base, f))
    return sorted(out)


def load_techs():
    cols = {}
    for p in [CORE_TECHS] + module_files('_CIV4TechInfos.xml'):
        for e in infos(p, 'TechInfo'):
            t = text(e, 'Type')
            x = text(e, 'iGridX')
            if t and x is not None:
                cols[t] = int(x)
    return cols


def load_civics():
    out, seen = [], {}
    for p in [CORE_CIVICS] + module_files('_CIV4CivicInfos.xml'):
        src = 'core' if p == CORE_CIVICS else os.path.relpath(p, os.path.join(ASSETS, 'Modules'))
        for e in infos(p, 'CivicInfo'):
            t = text(e, 'Type')
            if text(e, 'CivicOptionType') != OPTION:
                continue
            if t in seen:
                raise SystemExit('!!! %s is defined twice (%s and %s)' % (t, seen[t], src))
            seen[t] = src
            cm = child(e, 'CommerceModifiers')
            vals = [int(c.text) for c in cm if isinstance(c.tag, str)] if cm is not None else []
            vals = (vals + [0, 0, 0, 0])[:4]
            out.append({'type': t, 'src': src, 'tech': text(e, 'TechPrereq', 'NONE'), 'gold': vals[0], 'research': vals[1],
                        'culture': vals[2], 'esp': vals[3], 'upkeep': (text(e, 'Upkeep', 'NONE') or 'NONE').replace('UPKEEP_', ''),
                        'happy': [(k, int(text(e, k))) for k in HAPPY if text(e, k) not in (None, '0')],
                        'maint': [(k, int(text(e, k))) for k in MAINT if text(e, k) not in (None, '0')]})
    return out


def main():
    cols = load_techs()
    civics = load_civics()
    for c in civics:
        c['col'] = -1 if c['tech'] in ('NONE', '') else cols.get(c['tech'])
        if c['col'] is None:
            raise SystemExit('!!! %s: technology %s not found' % (c['type'], c['tech']))
    civics.sort(key=lambda c: (c['col'], c['gold'], c['research']))
    print('Language civics in the installed game (%s): %d' % (MOD, len(civics)))
    print('%-4s %-29s %-5s %-28s %4s %-15s %-8s %-22s %s' % ('rung', 'civic', 'src', 'technology', 'col', 'G/R/C/E', 'upkeep',
                                                          'happiness', 'maintenance'))
    problems = []
    prev = prev_base = None
    for i, c in enumerate(civics):
        happy = ', '.join('%s %+d' % (SHORT[k], v) for k, v in c['happy']) or '-'
        maint = ', '.join('%s %+d%%' % (SHORT[k], v) for k, v in c['maint']) or '-'
        print('%-4d %-29s %-5s %-28s %4s %-15s %-8s %-22s %s' % (
            i, c['type'], 'core' if c['src'] == 'core' else 'pack', c['tech'], c['col'] if c['col'] >= 0 else '-',
            '%d/%d/%d/%d' % (c['gold'], c['research'], c['culture'], c['esp']), c['upkeep'], happy, maint))
        if prev is not None and not (c['gold'] > prev['gold'] and c['research'] > prev['research']):
            problems.append('%s %d/%d does not rise over %s %d/%d' % (c['type'], c['gold'], c['research'], prev['type'],
                                                                     prev['gold'], prev['research']))
        if c['src'] == 'core':
            if prev_base is not None and (c['gold'] - prev_base['gold'] < 5 or c['research'] - prev_base['research'] < 5):
                problems.append('baseline %s gains %+d/%+d over baseline %s (at least +5/+5 wanted)' % (
                    c['type'], c['gold'] - prev_base['gold'], c['research'] - prev_base['research'], prev_base['type']))
            prev_base = c
        prev = c
    print('')
    if problems:
        for p in problems:
            print('FAIL  ' + p)
        print('language ladder: %d problem(s)' % len(problems))
        return 1
    print('language ladder: OK - %d rungs, gold and research rise strictly at every rung; every baseline civic gains at '
          'least +5/+5 over the previous one' % len(civics))
    return 0


if __name__ == '__main__':
    sys.exit(main())
