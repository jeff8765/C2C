# -*- coding: utf-8 -*-
"""verify_ea.py - independent checker of the STAGED files of batch EA (reads the XML, not the generator's table).

Rules (DECISIONS_R11 11, PRIMER_R11 4.12, memory c2c-event-authoring-gotchas):
  V1  20 triggers, 20 events; trigger Type EVENTTRIGGER_HZ_EA_E<nn>_<NAME>, its events EVENT_HZ_EA_E<nn>_<NAME>_<i>
  V2  exactly one event (choice) per trigger, and every event belongs to a trigger
  V3  exactly two triggers per era 01..10, ranks 0 and 1 in every era (stories_EA.tsv), file order = rank order
  V4  exactly two triggers per thread RW RP RH RC RF RM RG RB RU RJ (stories_EA.tsv)
  V5  <nn> = era of the AND technology (plan / draft / registry); exactly one PrereqTech, no OR techs; column >= 25
      for a live technology (grid_after.tsv)
  V6  ObsoleteTechs = the gateway two eras later (none for eras 9 and 10)
  V7  iWeight -1, PythonCanDo hzGrandeurStoryTurn, bPickCity 1, iPercentGamesActive 100, no bRecurring, iMinPopulation
  V8  the choice costs nothing: no negative iGold / iRandomGold / iHappy / iHealth, no iCulture, no Tech, no
      iTechPercent, no iPopulationChange, no iRevoltTurns / iHurryAnger / iUnhappy, no unit or building loss
  V9  no forbidden effect tag anywhere: iTechPercent, iFood, iFoodPercent, Properties, BuildingExtraHappies,
      BuildingExtraHealths, iMaxPillage, AdditionalEvents, BonusType / iBonusChange, ImprovementType / FeatureType
  V10 every text key used (world news, trigger text, choice) exists in the batch's GameText exactly once; no other keys
  V11 every trigger has an art row in art_EA.tsv with kind event and the EventArt path matches its id
Run: python verify_ea.py   (exit 1 on any problem)
"""
import os, re, sys, csv, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
R11 = os.path.join(HZ, 'content', 'r11')
B = 'EA'
THREADS = ['RW', 'RP', 'RH', 'RC', 'RF', 'RM', 'RG', 'RB', 'RU', 'RJ']
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
FORBIDDEN = ('iTechPercent', 'iFood', 'iFoodPercent', 'Properties', 'BuildingExtraHappies', 'BuildingExtraHealths',
             'iMaxPillage', 'AdditionalEvents', 'BonusType', 'iBonusChange', 'ImprovementType', 'FeatureType',
             'iCulture', 'Tech', 'iPopulationChange', 'iRevoltTurns', 'iHurryAnger', 'iUnhappy', 'UnitClass',
             'iUnitChange', 'Building', 'iBuildingChange', 'BuildingYieldChanges', 'BuildingCommerceChanges',
             'iConvertOwnCities', 'iConvertOtherCities', 'iMaxNumReligions', 'iOurAttitudeModifier')
NS = re.compile(r'^\{[^}]*\}')
probs = []


def P(msg):
    probs.append(msg)


def strip(el):
    for e in el.iter():
        e.tag = NS.sub('', e.tag)
    return el


def load(rel):
    return strip(ET.parse(os.path.join(OUT, rel)).getroot())


def tsv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


# technology eras: plan rows, else draft, else the live registry; columns from the new grid
era_of, col_of = {}, {}
for r in tsv(os.path.join(R11, 'TECH_DRAFT_R11.tsv')):
    if r.get('type'):
        era_of[r['type']] = r['era'].strip().upper()
for r in tsv(os.path.join(R11, 'TECH_PLAN_R11.tsv')):
    if r.get('type') and r.get('era'):
        era_of[r['type']] = r['era'].strip().upper()
        if (r.get('x_new') or '').strip():
            col_of[r['type']] = int(r['x_new'])
live = {}
for r in tsv(os.path.join(R11, 'names_existing_r11.tsv')):
    if r.get('kind') == 'tech':
        live[r['type']] = r
        if r['type'] not in era_of and (r.get('tech_era') or '').strip():
            era_of[r['type']] = r['tech_era'].strip().upper()
for r in tsv(os.path.join(R11, 'weave', 'grid_after.tsv')):
    if r.get('type') and r['type'] not in col_of and (r.get('x_new') or '').strip():
        col_of[r['type']] = int(r['x_new'])

trig = load('Modules/Horizons/Horizons_EA_CIV4EventTriggerInfos.xml')
evs = load('Modules/Horizons/Horizons_EA_CIV4EventInfos.xml')
txt = load('XML/GameText/Modules/Horizons/Horizons_EA_CIV4GameText.xml')
keys = collections.Counter(t.findtext('Tag') for t in txt.iter('TEXT'))
for k, n in keys.items():
    if n != 1:
        P('V10 text key %s appears %d times' % (k, n))
used_keys = set()
events = {e.findtext('Type'): e for e in evs.iter('EventInfo')}
stories = {r['trigger']: r for r in tsv(os.path.join(OUT, 'stories_EA.tsv'))}
art = {r['id']: r for r in tsv(os.path.join(OUT, 'art_EA.tsv'))}
triggers = list(trig.iter('EventTriggerInfo'))
if len(triggers) != 20 or len(events) != 20:
    P('V1 %d triggers / %d events (want 20 / 20)' % (len(triggers), len(events)))
per_era, per_thread, claimed = collections.defaultdict(list), collections.Counter(), set()
for t in triggers:
    ty = t.findtext('Type')
    m = re.match(r'^EVENTTRIGGER_HZ_EA_E(\d\d)_([A-Z0-9_]+)$', ty or '')
    if not m:
        P('V1 bad trigger Type %s' % ty)
        continue
    nn, name = int(m.group(1)), m.group(2)
    ch = [e.text for e in t.iter('Event')]
    if len(ch) != 1:
        P('V2 %s has %d choices' % (ty, len(ch)))
    for c in ch:
        claimed.add(c)
        if c != 'EVENT_HZ_EA_E%02d_%s_1' % (nn, name):
            P('V1 %s: choice Type %s does not follow the trigger' % (ty, c))
        e = events.get(c)
        if e is None:
            P('V2 %s: choice %s missing in EventInfos' % (ty, c))
            continue
        tags = set(x.tag for x in e.iter())
        bad = tags & set(FORBIDDEN)
        if bad:
            P('V8/V9 %s: forbidden tag(s) %s' % (c, sorted(bad)))
        for tg in ('iGold', 'iRandomGold', 'iHappy', 'iHealth', 'iHappyTurns'):
            v = e.findtext(tg)
            if v is not None and int(v) < 0:
                P('V8 %s: %s %s is a cost' % (c, tg, v))
        if e.findtext('iRandomGold') and not e.findtext('iGold'):
            P('V8 %s: iRandomGold without iGold' % c)
        if e.findtext('bPickCity') != '1':
            P('V7 %s: choice is not a city event' % c)
        if not any(e.findtext(tg) for tg in ('iGold', 'iHappy', 'iHealth', 'iHappyTurns')) and e.find('FreeSpecialistCounts') is None:
            P('V8 %s: the choice gives nothing' % c)
        k = e.findtext('Description')
        used_keys.add(k)
        if keys.get(k) != 1:
            P('V10 %s: description key %s missing' % (c, k))
    bad = set(x.tag for x in t.iter()) & set(FORBIDDEN)
    if bad:
        P('V9 %s: forbidden tag(s) on the trigger %s' % (ty, sorted(bad)))
    for tg, want in (('iWeight', '-1'), ('PythonCanDo', 'hzGrandeurStoryTurn'), ('bPickCity', '1'),
                     ('iPercentGamesActive', '100')):
        if (t.findtext(tg) or '').strip() != want:
            P('V7 %s: %s is %r (want %s)' % (ty, tg, t.findtext(tg), want))
    if t.findtext('bRecurring') == '1':
        P('V7 %s: recurring' % ty)
    if not t.findtext('iMinPopulation'):
        P('V7 %s: no iMinPopulation' % ty)
    ands = [x.text for x in t.iter('PrereqTech')]
    ors = [x.text for x in t.iter('OrPreReqs')]
    if len(ands) != 1 or ors:
        P('V5 %s: AND techs %s, OR block %s (want exactly one AND tech)' % (ty, ands, bool(ors)))
        continue
    tech = ands[0]
    era = era_of.get(tech)
    if era is None or ERAS.index(era) != nn:
        P('V5 %s: technology %s has era %s, not %02d' % (ty, tech, era, nn))
    if not tech.startswith('TECH_HZ_') or tech in live:
        lr = live.get(tech)
        if lr is None or (lr.get('dead') or '').strip() or (lr.get('state') or '').strip() == 'disabled':
            P('V5 %s: live technology %s unknown, dead or disabled' % (ty, tech))
    c = col_of.get(tech)
    if c is not None and c < 25:
        P('V5 %s: technology %s at column %d (cut-off 24)' % (ty, tech, c))
    obs = [x.text for x in t.iter('ObsoleteTech')]
    want = [GATEWAYS[nn + 2]] if nn + 2 < len(GATEWAYS) else []
    if obs != want:
        P('V6 %s: ObsoleteTechs %s (want %s)' % (ty, obs, want))
    for tag in ('WorldNewsTexts', 'TriggerTexts'):
        for x in t.find(tag).iter('Text'):
            used_keys.add(x.text)
            if keys.get(x.text) != 1:
                P('V10 %s: text key %s missing' % (ty, x.text))
    st = stories.get(ty)
    if st is None:
        P('V3 %s missing in stories_EA.tsv' % ty)
    else:
        if int(st['era']) != nn or st['tech'] != tech:
            P('V3 %s: stories_EA.tsv says era %s tech %s' % (ty, st['era'], st['tech']))
        per_era[nn].append(int(st['rank']))
        per_thread[st['thread']] += 1
    aid = 'hz_ea_' + name.lower()
    if aid not in art or art[aid]['kind'] != 'event':
        P('V11 %s: no event art row %s' % (ty, aid))
    if t.findtext('EventArt') != 'Art/Event_Images/Horizons/%s.dds' % aid:
        P('V11 %s: EventArt %s' % (ty, t.findtext('EventArt')))
for c in set(events) - claimed:
    P('V2 event %s belongs to no trigger' % c)
for nn in range(1, 11):
    if per_era.get(nn) != [0, 1]:
        P('V3 era %02d: ranks in file order %s (want [0, 1])' % (nn, per_era.get(nn)))
for th in THREADS:
    if per_thread.get(th) != 2:
        P('V4 thread %s has %s stories' % (th, per_thread.get(th)))
for k in set(keys) - used_keys:
    P('V10 unused text key %s' % k)
if len(stories) != 20:
    P('V3 stories_EA.tsv has %d rows' % len(stories))

for p in probs:
    print('PROBLEM ' + p)
print('verify_ea: %d triggers, %d events, %d text keys; eras %s; threads %s' % (
    len(triggers), len(events), len(keys), ' '.join('E%02d=%d' % (e, len(per_era[e])) for e in sorted(per_era)),
    ' '.join('%s=%d' % (t, per_thread[t]) for t in THREADS)))
print('VERIFY_EA: %s (%d problems)' % ('OK' if not probs else 'FAIL', len(probs)))
sys.exit(1 if probs else 0)
