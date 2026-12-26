# -*- coding: utf-8 -*-
"""Checker for batch YS (round 8): the rules of guide 9.2 / 3.3, YP preparedness_block.md section 2 and
ENGINE_FACTS_R8_SOCIETY section 3 that hz_validate.py does not know (it has no SpecialistInfos kind).

    python verify_ys.py          -> prints every finding, last line "verify_ys: N errors, M warnings"
"""
import csv
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
YS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(YS))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
import gen_ys  # noqa: E402

SPEC_XML = os.path.join(YS, 'Modules', 'Horizons', 'Horizons_YS_CIV4SpecialistInfos.xml')
TEXT_XML = os.path.join(YS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_YS_CIV4GameText.xml')
ART = os.path.join(YS, 'art_YS.tsv')
SLOTS = os.path.join(YS, 'specialists_YS.tsv')
LIVE_SPEC = os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4SpecialistInfos.xml')
NAMES = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')

FIXED = ['SPECIALIST_HZ_ENVOY', 'SPECIALIST_HZ_ATHLETE', 'SPECIALIST_HZ_WARDEN']   # guide 1.3
# Envoy -> Statesman; Athlete -> Artist (no Great Entertainer unit exists); Warden -> Doctor or General (guide 9.2)
GP_ALLOWED = {'SPECIALIST_HZ_ENVOY': {'UNIT_GREAT_STATESMAN'},
              'SPECIALIST_HZ_ATHLETE': {'UNIT_ARTIST'},
              'SPECIALIST_HZ_WARDEN': {'UNIT_DOCTOR', 'UNIT_GREAT_GENERAL'}}
HOUSE_ORDER = ['Type', 'Description', 'Civilopedia', 'Help', 'Texture', 'bVisible', 'Categories',
               'GreatPeopleUnitType', 'iGreatPeopleRateChange', 'Yields', 'Commerces', 'iHealthPercent',
               'iHappinessPercent', 'UnitCombatExperienceTypes', 'Button', 'PropertyManipulators']
# tags no live specialist uses but the reader takes: Help (CvInfoBase::read, CvInfos.cpp 178; shown by
# CvGameTextMgr::parseSpecialistHelpActual 12156-12160)
EXTRA_OK = {'Help'}

errors = []
warns = []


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


def tag_paths(el, prefix=''):
    out = set()
    for c in el:
        p = prefix + '/' + c.tag if prefix else c.tag
        out.add(p)
        out |= tag_paths(c, p)
    return out


def main():
    # ---- names table
    names = {}
    display = {}
    with io.open(NAMES, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            names.setdefault(row['type'], row['kind'])
            if row['name']:
                display.setdefault(row['name'].strip().lower(), []).append(row['type'])

    # ---- live specialists: tag paths used
    live = ns_strip(ET.fromstring(blank_comments(io.open(LIVE_SPEC, encoding='utf-8').read()).encode('utf-8')))
    live_paths = set()
    for si in live.iter('SpecialistInfo'):
        live_paths |= tag_paths(si)

    # ---- our XML
    raw = io.open(SPEC_XML, encoding='ascii').read()
    root = ns_strip(ET.fromstring(raw.encode('ascii')))
    if root.tag != 'Civ4SpecialistInfos':
        err('root element %s, expected Civ4SpecialistInfos (CvXMLLoadUtilitySet.cpp 797)' % root.tag)
    infos = list(root.iter('SpecialistInfo'))
    types = [si.findtext('Type') for si in infos]
    if types != FIXED:
        err('Types %s differ from the fixed Types of guide 1.3 %s' % (types, FIXED))

    # ---- texts
    troot = ns_strip(ET.fromstring(io.open(TEXT_XML, encoding='ascii').read().encode('ascii')))
    texts = {}
    for t in troot.iter('TEXT'):
        k = t.findtext('Tag')
        if k in texts:
            err('text key %s twice' % k)
        texts[k] = t.findtext('English') or ''
    for k, v in texts.items():
        if re.search(r'[^\x20-\x7e]', v):
            err('%s: non-ASCII or control character' % k)
        for bad in ('%', '<', '>', '&', '--'):
            if bad in v:
                err('%s: forbidden "%s" in text (guide 1.2)' % (k, bad))
        if not k.startswith('TXT_KEY_SPECIALIST_HZ_'):
            err('%s: key outside the batch prefix' % k)

    # ---- art
    art = {}
    with io.open(ART, encoding='ascii') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            art[row['id']] = row
            if len(row['brief'].split('. ')) < 2:
                warn('art %s: brief shorter than two sentences' % row['id'])

    by_type = dict((gen_ys.stype(s), s) for s in gen_ys.SPECIALISTS)
    for si in infos:
        t = si.findtext('Type')
        s = by_type.get(t)
        if s is None:
            err('%s: not in the generator table' % t)
            continue
        # tag paths
        paths = tag_paths(si)
        for p in sorted(paths):
            top = p.split('/')[0]
            if p not in live_paths and top not in EXTRA_OK:
                err('%s: tag path %s is used by no live specialist' % (t, p))
        order = [c.tag for c in si]
        idx = [HOUSE_ORDER.index(x) if x in HOUSE_ORDER else -1 for x in order]
        if -1 in idx or idx != sorted(idx):
            warn('%s: tag order %s differs from the house order' % (t, order))
        if len(order) != len(set(order)):
            err('%s: a tag appears twice (the reader takes the first only)' % t)
        # keys
        for tag, suffix in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Help', '_HELP')):
            key = si.findtext(tag)
            if key != 'TXT_KEY_%s%s' % (t, suffix):
                err('%s: %s is %s' % (t, tag, key))
            if key not in texts:
                err('%s: text %s missing' % (t, key))
        name = texts.get('TXT_KEY_%s' % t, '')
        clash = [x for x in display.get(name.strip().lower(), []) if x != t]
        if clash:
            err('%s: display name "%s" clashes with %s (guide 1.3)' % (t, name, clash))
        # art
        aid = 'hz_spec_%s' % t[len('SPECIALIST_HZ_'):].lower()
        path = 'Art/Interface/Buttons/Horizons/%s.dds' % aid
        if si.findtext('Texture') != path or si.findtext('Button') != path:
            err('%s: Texture / Button must both be %s' % (t, path))
        if aid not in art or art[aid]['kind'] != 'icon':
            err('%s: no icon row %s in art_YS.tsv' % (t, aid))
        # visible, categories
        if si.findtext('bVisible') != '1':
            err('%s: must be visible (assignable in the city screen)' % t)
        cats = [c.text for c in si.iter('Category')]
        if 'CATEGORY_ASSIGNABLE_SPECIALISTS' not in cats:
            err('%s: CATEGORY_ASSIGNABLE_SPECIALISTS missing' % t)
        for c in cats:
            if names.get(c) != 'category':
                err('%s: unknown category %s' % (t, c))
        # yields / commerces
        ys = [int(x.text) for x in si.find('Yields')]
        cs = [int(x.text) for x in si.find('Commerces')]
        if len(ys) != 3 or len(cs) != 4:
            err('%s: Yields must have 3 and Commerces 4 entries (%d, %d)' % (t, len(ys), len(cs)))
        if min(ys + cs) < 0:
            err('%s: negative yield or commerce' % t)
        plain = sum(ys) + sum(cs)
        if plain > 5:
            err('%s: plain yields + commerces %d > 5 (live visible specialists give 2-5)' % (t, plain))
        if sum(ys) > 1:
            err('%s: %d yields (food / production) - the governor would prefer it to the Engineer (2 hammers) '
                'in megacities; keep yields at most 1' % (t, sum(ys)))
        # GP
        gp = si.findtext('GreatPeopleUnitType')
        if gp not in GP_ALLOWED.get(t, ()):
            err('%s: GreatPeopleUnitType %s not allowed by guide 9.2' % (t, gp))
        if names.get(gp) != 'unit':
            err('%s: %s is not a live unit' % (t, gp))
        rate = int(si.findtext('iGreatPeopleRateChange') or 0)
        if not 1 <= rate <= 3:
            err('%s: GP rate %d outside 1..3 (live visible specialists: 3)' % (t, rate))
        # health / happiness: AI reads percent / 100 (CvCityAI.cpp 724-725)
        for tag in ('iHealthPercent', 'iHappinessPercent'):
            v = si.findtext(tag)
            if v is not None and int(v) % 100:
                err('%s: %s %s is not a multiple of 100 - the AI would see only %d' % (t, tag, v, int(v) // 100))
        # XP unit combats
        for uc in si.iter('UnitCombatType'):
            if names.get(uc.text) != 'unitcombat':
                err('%s: unknown unit combat %s' % (t, uc.text))
        # Preparedness
        pm = si.find('PropertyManipulators')
        srcs = list(pm) if pm is not None else []
        if t == 'SPECIALIST_HZ_WARDEN' and gen_ys.USE_PREPAREDNESS:
            if len(srcs) != 1 or srcs[0].tag != 'PropertySource':
                err('%s: exactly one PropertySource expected (YP block 2)' % t)
            else:
                ps = srcs[0]
                want = {'PropertySourceType': 'PROPERTYSOURCE_CONSTANT', 'PropertyType': 'PROPERTY_HZ_PREPAREDNESS',
                        'GameObjectType': 'GAMEOBJECT_CITY', 'iAmountPerTurn': '2'}
                got = dict((c.tag, (c.text or '').strip()) for c in ps)
                if got != want:
                    err('%s: Preparedness source %s, expected %s (YP block 2 + GameObjectType for the AI, '
                        'CvCityAI.cpp 748-749; no RelationType)' % (t, got, want))
            if 'Preparedness' not in texts.get('TXT_KEY_%s_PEDIA' % t, ''):
                err('%s: pedia does not mention Preparedness although the switch is on' % t)
        else:
            if srcs:
                err('%s: PropertyManipulators present (only the Warden, only with USE_PREPAREDNESS)' % t)
            if 'Preparedness' in texts.get('TXT_KEY_%s_PEDIA' % t, ''):
                err('%s: pedia mentions Preparedness but the source is off' % t)

    # ---- slots table for the thread authors
    with io.open(SLOTS, encoding='ascii') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    if [r['type'] for r in rows] != FIXED:
        err('specialists_YS.tsv Types differ from %s' % FIXED)
    for r in rows:
        if texts.get('TXT_KEY_%s' % r['type']) != r['name']:
            err('specialists_YS.tsv: name of %s differs from the GameText' % r['type'])
        if r['type'] not in r['slot_tag']:
            err('specialists_YS.tsv: slot block of %s names another specialist' % r['type'])

    for m in errors:
        print('ERROR ' + m)
    for m in warns:
        print('WARN  ' + m)
    print('verify_ys: %d errors, %d warnings (USE_PREPAREDNESS=%s)'
          % (len(errors), len(warns), gen_ys.USE_PREPAREDNESS))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
