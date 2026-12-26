# Batch LP's own verifier (round 15).   python -B verify_lp.py      last line "VERIFY LP: n problem(s)"
# Reads the STAGED XML (not the generator) and checks it against plan/events_r15.tsv and the event rules.
import csv, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
LP = os.path.dirname(HERE)
R15 = os.path.normpath(os.path.join(LP, '..', '..'))
MOD = os.path.join(LP, 'Modules', 'Horizons')
NS = re.compile(r'\{[^}]*\}')
FORBIDDEN = {'iTechPercent', 'iFood', 'iFoodPercent', 'Properties', 'PropertiesAllCities', 'BuildingExtraHappies',
             'BuildingExtraHealths', 'iMaxPillage', 'iPopulationChange', 'Tech', 'AdditionalEvents', 'bDeclareWar'}
COSTLY = {'iGold', 'iCulture', 'Tech', 'iTechPercent', 'iPopulationChange'}
problems = []


def bad(msg):
    problems.append(msg)


def load(fn):
    root = ET.parse(os.path.join(MOD, fn)).getroot()
    for el in root.iter():
        el.tag = NS.sub('', el.tag)
    return root


def main():
    plan = [r for r in csv.DictReader(open(os.path.join(R15, 'plan', 'events_r15.tsv'), encoding='utf-8'), delimiter='\t')
            if r['batch'] == 'LP']
    trig = {t.findtext('Type'): t for t in load('Horizons_LP_CIV4EventTriggerInfos.xml').iter('EventTriggerInfo')}
    evs = {e.findtext('Type'): e for e in load('Horizons_LP_CIV4EventInfos.xml').iter('EventInfo')}
    txt_root = ET.parse(os.path.join(LP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LP_CIV4GameText.xml')).getroot()
    texts = {}
    for t in txt_root.iter():
        if NS.sub('', t.tag) == 'TEXT':
            kids = {NS.sub('', c.tag): (c.text or '') for c in t}
            texts[kids['Tag']] = kids['English']
    live = set(open(os.path.join(R15, 'plan', '_work', 'types_live_r15.txt'), encoding='utf-8').read().split())
    lk = set()
    lkdir = os.path.join(R15, 'staging', 'LK', 'Modules', 'Horizons')
    if os.path.isdir(lkdir):
        for fn in os.listdir(lkdir):
            if fn.endswith('.xml'):
                lk |= set(re.findall(r'<Type>(BUILDING_HZ_LV_[A-Z0-9_]+_S[1-4])</Type>', open(os.path.join(lkdir, fn), encoding='utf-8').read()))
    planned_markers = set(r['type'] for r in csv.DictReader(open(os.path.join(R15, 'plan', 'items_r15.tsv'), encoding='utf-8'), delimiter='\t')
                          if r['batch'] == 'LK')
    planned_techs = set(r['type'] for r in csv.DictReader(open(os.path.join(R15, 'plan', 'techs_r15.tsv'), encoding='utf-8'), delimiter='\t'))

    if len(plan) != 18:
        bad('plan has %d LP rows, expected 18' % len(plan))
    for r in plan:
        t = r['trigger']
        if t not in trig:
            bad('plan row %s (%s) not staged' % (t, r['name']))
            continue
        T = trig[t]
        if T.findtext('iWeight') != '-1':
            bad('%s iWeight is not -1' % t)
        if T.findtext('bRecurring') not in (None, '0'):
            bad('%s is recurring' % t)
        wants_py = 'hzVoyagesStory' in r['python_rule'] and 'none (the gate is exact)' not in r['python_rule']
        has_py = T.findtext('PythonCanDo') == 'hzVoyagesStory'
        if wants_py != has_py:
            bad('%s PythonCanDo %s, plan rule "%s"' % (t, T.findtext('PythonCanDo'), r['python_rule'][:40]))
        for tech in re.findall(r'TECH_[A-Z0-9_]+', r['xml_gate']):
            if tech not in [x.text for x in T.iter('PrereqTech')]:
                bad('%s lacks the plan gate %s' % (t, tech))
        blds = [b.text for b in T.iter('Building')]
        if not blds:
            bad('%s has no BuildingsRequired' % t)
        for b in blds:
            if b not in live and b not in lk and b not in planned_markers:
                bad('%s names unknown building %s' % (t, b))
        if 'BUILDING_HZ_WORLDSHIP_YARD' in r['xml_gate'] and blds != ['BUILDING_HZ_WORLDSHIP_YARD']:
            bad('%s should be gated by the yard' % t)
        if 'Departure Hall' in r['xml_gate'] and not all(b.startswith('BUILDING_HZ_DEPARTURE_') for b in blds):
            bad('%s should be gated by the halls' % t)
        for tech in [x.text for x in T.iter('PrereqTech')]:
            if tech not in live and tech not in planned_techs:
                bad('%s names unknown tech %s' % (t, tech))
        pick = T.findtext('bPickCity') == '1'
        num = int(T.findtext('iNumBuildings') or 0)
        if pick and num != 1:
            bad('%s bPickCity with iNumBuildings %d' % (t, num))
        body = texts.get('TXT_KEY_EVENT_TRIGGER_HZ_LP_%s_1' % t[len('EVENTTRIGGER_HZ_LP_'):])
        if body is None:
            bad('%s has no body text' % t)
        else:
            nw = len(body.split())
            if not 60 <= nw <= 110:
                bad('%s body %d words' % (t, nw))
            if not pick and ('%s2_city' in body or '%s5_building' in body):
                bad('%s names a city without bPickCity' % t)
        for w in T.iter('Text'):
            if w.text not in texts:
                bad('%s text key %s missing' % (t, w.text))
        names = [e.text for e in T.find('Events')]
        free = 0
        for n in names:
            E = evs.get(n)
            if E is None:
                bad('%s names missing event %s' % (t, n))
                continue
            tags = set(c.tag for c in E)
            if tags & FORBIDDEN:
                bad('%s uses forbidden %s' % (n, sorted(tags & FORBIDDEN)))
            if (E.findtext('bPickCity') == '1') != pick:
                bad('%s bPickCity differs from its trigger' % n)
            if not pick and tags & {'iCulture', 'iHappy', 'iHappyTurns', 'FreeSpecialistCounts'}:
                bad('%s city effect without a city' % n)
            if E.findtext('iGold') and E.findtext('bGameSpeedScale') != '1':
                bad('%s gold not scaled by speed' % n)
            if not (tags & COSTLY):
                free += 1
            d = texts.get(E.findtext('Description'))
            if d is None:
                bad('%s has no label' % n)
            elif ':' in d:
                bad('%s label has a colon' % n)
        if not free:
            bad('%s has no free choice' % t)
    for t in trig:
        if t not in [r['trigger'] for r in plan]:
            bad('staged trigger %s is not in the plan' % t)
    used = set(evs) - set(e.text for T in trig.values() for e in T.find('Events'))
    if used:
        bad('events not used by any trigger: %s' % sorted(used))
    for k, v in texts.items():
        if re.search(r'[^\x20-\x7e]', v) or '%' in re.sub(r'%[sd]\d+_[a-z_]+', '', v):
            bad('text %s has a non-ASCII or bare percent character' % k)
    for p in problems:
        print('  ' + p)
    print('plan rows %d, staged triggers %d, events %d, text keys %d, LK markers seen %d' % (
        len(plan), len(trig), len(evs), len(texts), len(lk)))
    print('VERIFY LP: %d problem(s)' % len(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
