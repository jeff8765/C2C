# -*- coding: utf-8 -*-
"""verify_eb.py - batch EB's own rules, read from the STAGED files (not from the generator's table).

Checks: XML parses; 20 triggers, each with exactly one event; two per era 01..10 and ranks {2, 3} in every era
(stories_EB.tsv); two per thread; the trigger's era number = the era of its technology (plan / draft / live
registry); the technology is the thread's own (plan / draft batch) or a live non-dead technology at new-grid column
>= 25 when the thread has none in that era; iWeight -1, PythonCanDo hzGrandeurStoryTurn, bPickCity 1, not
recurring, iPercentGamesActive 100; ObsoleteTechs = the gateway two eras later (none for eras 9 and 10); the one
event costs nothing (no negative gold, no culture, no tech, no population loss) and gives something; no forbidden
tag anywhere (PRIMER_R11 4.12); every text key referenced is present in the batch's GameText and every GameText key
is used; texts ASCII, no percent sign other than placeholders, no markup; art_EB.tsv has one event picture per
trigger and the EventArt path matches it.
Run:  python verify_eb.py      (exit 1 on any problem)
"""
import os, re, sys, csv, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
R11 = os.path.join(HZ, 'content', 'r11')
NS = {'c': 'x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml'}
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
THREADS = ['RK', 'RO', 'RD', 'RA', 'RT', 'RE', 'RL', 'RY', 'RN', 'RZ']
FORBIDDEN_EVENT = ('iTechPercent', 'iTechCostPercent', 'iFood', 'iFoodPercent', 'Properties', 'BuildingExtraHappies',
                   'BuildingExtraHealths', 'iMaxPillage', 'iCulture', 'Tech', 'iPopulationChange', 'iRevoltTurns',
                   'iHurryAnger', 'iUnhappy', 'AdditionalEvents', 'iConvertOwnCities', 'BonusType', 'FeatureType',
                   'ImprovementType', 'RouteType', 'iUnitExperience', 'UnitPromotion', 'iMaxNumReligions',
                   'BuildingType', 'Building', 'iBuildingChange')
FORBIDDEN_TRIGGER = ('bRecurring', 'BuildingsRequired', 'iNumBuildings', 'iNumBuildingsGlobal', 'PrereqOrBuildings')
ALLOWED_EVENT = {'Type', 'Description', 'bPickCity', 'iGold', 'iRandomGold', 'bGameSpeedScale', 'iHappy',
                 'iHealth', 'iHappyTurns', 'FreeSpecialistCounts', 'Button', 'iAIValue'}
PROBLEMS = []


def bad(msg):
    PROBLEMS.append(msg)


def tag(e):
    return e.tag.split('}')[-1]


def child(e, name):
    for c in e:
        if tag(c) == name:
            return c
    return None


def text(e, name, default=''):
    c = child(e, name)
    return (c.text or '').strip() if c is not None and c.text else default


def techs():
    rows = {}
    # reviewer r11-rev-m2: once TECH_PLAN_R11.final exists only plan rows exist; before it, unplaced SPARE rows do
    # not exist either (DECISIONS_R11 9)
    final = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
    with open(os.path.join(R11, 'TECH_DRAFT_R11.tsv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['type'].strip() and not final and (r.get('priority') or '').strip() != 'spare':
                rows[r['type'].strip()] = (r['era'].strip().upper(), None, r['batch'].strip(), 'draft')
    with open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['round'].strip() == '11':
                rows[r['type'].strip()] = (r['era'].strip().upper(), int(r['x_new']), r['thread'].strip(), 'plan')
    grid = {}
    with open(os.path.join(R11, 'weave', 'grid_after.tsv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            grid[r['type']] = int(r['x_new'])
    live = {}
    with open(os.path.join(R11, 'names_existing_r11.tsv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['kind'] == 'tech':
                live[r['type']] = (r['tech_era'].strip().upper(), grid.get(r['type']), 'live',
                                   'dead' if (r['dead'] or r['state']) else 'live')
    return rows, live


def main():
    mod = os.path.join(OUT, 'Modules', 'Horizons')
    trig_root = ET.parse(os.path.join(mod, 'Horizons_EB_CIV4EventTriggerInfos.xml')).getroot()
    ev_root = ET.parse(os.path.join(mod, 'Horizons_EB_CIV4EventInfos.xml')).getroot()
    txt_root = ET.parse(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EB_CIV4GameText.xml')).getroot()
    events = {}
    for e in ev_root.iter():
        if tag(e) == 'EventInfo':
            events[text(e, 'Type')] = e
    gtext = {}
    for t in txt_root.iter():
        if tag(t) == 'TEXT':
            gtext[text(t, 'Tag')] = text(t, 'English')
    rows, live = techs()
    stories = {}
    with open(os.path.join(OUT, 'stories_EB.tsv'), encoding='utf-8') as f:
        rd = csv.DictReader(f, delimiter='\t')
        if rd.fieldnames != ['trigger', 'era', 'rank', 'thread', 'tech']:
            bad('stories_EB.tsv header %s' % rd.fieldnames)
        for r in rd:
            stories[r['trigger']] = r
    art = {}
    with open(os.path.join(OUT, 'art_EB.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['kind'] != 'event':
                bad('art row %s is not of kind event' % r['id'])
            art[r['id']] = r
    used_keys = set()
    triggers = [e for e in trig_root.iter() if tag(e) == 'EventTriggerInfo']
    per_era = collections.defaultdict(list)
    per_thread = collections.Counter()
    used_events = set()
    for t in triggers:
        ty = text(t, 'Type')
        m = re.match(r'^EVENTTRIGGER_HZ_EB_E(\d\d)_([A-Z0-9_]+)$', ty)
        if not m:
            bad('%s: Type shape' % ty)
            continue
        era, name = int(m.group(1)), m.group(2)
        st = stories.get(ty)
        if st is None:
            bad('%s: not in stories_EB.tsv' % ty)
            continue
        if int(st['era']) != era:
            bad('%s: stories_EB.tsv era %s' % (ty, st['era']))
        per_era[era].append(int(st['rank']))
        per_thread[st['thread']] += 1
        for f in FORBIDDEN_TRIGGER:
            if child(t, f) is not None:
                bad('%s: forbidden trigger tag %s' % (ty, f))
        if text(t, 'iWeight') != '-1':
            bad('%s: iWeight %s' % (ty, text(t, 'iWeight')))
        if text(t, 'PythonCanDo') != 'hzGrandeurStoryTurn':
            bad('%s: PythonCanDo %s' % (ty, text(t, 'PythonCanDo')))
        if text(t, 'bPickCity') != '1':
            bad('%s: bPickCity' % ty)
        if text(t, 'iPercentGamesActive') != '100':
            bad('%s: iPercentGamesActive' % ty)
        pre = [x.text.strip() for x in t.iter() if tag(x) == 'PrereqTech']
        if len(pre) != 1 or pre[0] != st['tech']:
            bad('%s: AndPreReqs %s, stories_EB.tsv %s' % (ty, pre, st['tech']))
            continue
        tech = pre[0]
        if tech in rows:
            trow = rows[tech]
            if trow[2] != st['thread']:
                bad('%s: %s belongs to %s, not %s' % (ty, tech, trow[2], st['thread']))
            if ERAS.index(trow[0]) != era:
                bad('%s: %s is %s (%s), not era %02d' % (ty, tech, trow[0], trow[3], era))
        elif tech in live:
            lv = live[tech]
            if lv[3] != 'live' or lv[1] is None or lv[1] < 25:
                bad('%s: live tech %s dead or before column 25 (%s)' % (ty, tech, lv))
            if ERAS.index(lv[0]) != era:
                bad('%s: live %s is %s, not era %02d' % (ty, tech, lv[0], era))
            if any(r[2] == st['thread'] and ERAS.index(r[0]) == era for r in rows.values()):
                bad('%s: thread %s has its own technology in era %02d' % (ty, st['thread'], era))
        else:
            bad('%s: unknown technology %s' % (ty, tech))
        obs = [x.text.strip() for x in t.iter() if tag(x) == 'ObsoleteTech']
        want = [GATEWAYS[era + 2]] if era + 2 < len(GATEWAYS) else []
        if obs != want:
            bad('%s: ObsoleteTechs %s, want %s' % (ty, obs, want))
        evl = [x.text.strip() for x in t.iter() if tag(x) == 'Event']
        if len(evl) != 1:
            bad('%s: %d events (want 1)' % (ty, len(evl)))
        for evt in evl:
            used_events.add(evt)
            e = events.get(evt)
            if e is None:
                bad('%s: event %s missing' % (ty, evt))
                continue
            for c in e:
                if tag(c) not in ALLOWED_EVENT:
                    bad('%s: tag %s not in the allowed list' % (evt, tag(c)))
                if tag(c) in FORBIDDEN_EVENT:
                    bad('%s: forbidden tag %s' % (evt, tag(c)))
            if int(text(e, 'iGold', '0')) < 0 or int(text(e, 'iRandomGold', '0')) < 0:
                bad('%s: costs gold' % evt)
            gives = [x for x in ('iGold', 'iHappy', 'iHealth', 'iHappyTurns', 'FreeSpecialistCounts') if child(e, x) is not None]
            if not gives:
                bad('%s: gives nothing' % evt)
            if text(e, 'bPickCity') != '1':
                bad('%s: bPickCity' % evt)
            used_keys.add(text(e, 'Description'))
        for x in t.iter():
            if tag(x) == 'Text' and x.text:
                used_keys.add(x.text.strip())
        ea = text(t, 'EventArt')
        aid = 'hz_eb_' + name.lower()
        if ea != 'Art/Event_Images/Horizons/%s.dds' % aid or aid not in art:
            bad('%s: EventArt %s / art row %s' % (ty, ea, aid))
    if len(triggers) != 20:
        bad('%d triggers (want 20)' % len(triggers))
    for era in range(1, 11):
        if sorted(per_era.get(era, [])) != [2, 3]:
            bad('era %02d ranks %s (want [2, 3])' % (era, sorted(per_era.get(era, []))))
    for th in THREADS:
        if per_thread.get(th) != 2:
            bad('thread %s: %s stories' % (th, per_thread.get(th)))
    if set(events) - used_events:
        bad('events not used by a trigger: %s' % sorted(set(events) - used_events))
    for k in sorted(used_keys):
        if k not in gtext:
            bad('text key %s missing' % k)
    for k in sorted(set(gtext) - used_keys):
        bad('text key %s not used' % k)
    for k, v in gtext.items():
        try:
            v.encode('ascii')
        except UnicodeEncodeError:
            bad('%s: non-ASCII' % k)
        if re.search(r'%(?![sd]\d)', v) or re.search(r'[<>&]', v):
            bad('%s: percent sign or markup' % k)
    if len(art) != len(triggers):
        bad('art rows %d, triggers %d' % (len(art), len(triggers)))
    print('triggers %d, events %d, text keys %d, art rows %d; per era %s; per thread %s' % (
        len(triggers), len(events), len(gtext), len(art),
        ' '.join('%02d:%s' % (e, ''.join(str(r) for r in sorted(per_era[e]))) for e in sorted(per_era)),
        ' '.join('%s:%d' % (t, per_thread[t]) for t in THREADS)))
    if PROBLEMS:
        print('VERIFY_EB: %d problem(s)' % len(PROBLEMS))
        for p in PROBLEMS:
            print('  - ' + p)
        return 1
    print('VERIFY_EB: 0 problems')
    return 0


if __name__ == '__main__':
    sys.exit(main())
