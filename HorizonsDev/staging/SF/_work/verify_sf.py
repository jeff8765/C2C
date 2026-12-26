# Verifier of batch SF (round 16): every plan row present, gates as the plan (departures listed), XML sound.
#   python -B verify_sf.py        last line "verify_sf: N problems"
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SF = os.path.dirname(HERE)
R16 = os.path.dirname(os.path.dirname(SF))
MOD = os.path.dirname(os.path.dirname(os.path.dirname(R16)))
NS = '{x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml}'
TNS = '{http://www.firaxis.com}'

# plan gate -> what is staged instead, with the reason (notes_SF.md "Departures")
DEPART = {
    'BUILDING_HZ_SW_BEAM_M_B1': 'any of BEAM_M_B1..B16 (B1 alone is held only while the mirror value is odd)',
}
PALACE_FOR_TECH = 'BUILDING_PALACE'
# decision 11.2: the five stage stories carry PythonCanDo (HzSunwardData.STORIES: stage_1..stage_5); the plan rows say "none"
STAGE_RULE = ('EVENTTRIGGER_HZ_SW_GLITTER', 'EVENTTRIGGER_HZ_SW_ARCS', 'EVENTTRIGGER_HZ_SW_RINGS',
              'EVENTTRIGGER_HZ_SW_VEIL', 'EVENTTRIGGER_HZ_SW_ENTIRE')


def plan_rows():
    with io.open(os.path.join(R16, 'plan', 'events_r16.tsv'), encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def live_types(tag_type, folder_glob_words):
    """Types of a kind in the live XML (comments dropped by the parser)."""
    out = set()
    for base, dirs, files in os.walk(os.path.join(MOD, 'Assets')):
        for fn in files:
            if fn.endswith('.xml') and any(w in fn for w in folder_glob_words):
                try:
                    root = ET.parse(os.path.join(base, fn)).getroot()
                except Exception:
                    continue
                for el in root.iter():
                    if el.tag.split('}')[-1] == 'Type' and el.text and el.text.startswith(tag_type):
                        out.add(el.text.strip())
    return out


def main():
    probs = []
    trig = ET.parse(os.path.join(SF, 'Modules', 'Horizons', 'Horizons_SF_CIV4EventTriggerInfos.xml')).getroot()
    evs = ET.parse(os.path.join(SF, 'Modules', 'Horizons', 'Horizons_SF_CIV4EventInfos.xml')).getroot()
    txt = ET.parse(os.path.join(SF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SF_CIV4GameText.xml')).getroot()
    T = {}
    for t in trig.iter(NS + 'EventTriggerInfo'):
        T[t.find(NS + 'Type').text] = t
    E = {}
    for e in evs.iter(NS + 'EventInfo'):
        E[e.find(NS + 'Type').text] = e
    keys = set(x.find(TNS + 'Tag').text for x in txt.iter(TNS + 'TEXT'))
    items = set()
    with io.open(os.path.join(R16, 'plan', 'items_r16.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            items.add(r['type'])
    specs = live_types('SPECIALIST_', ['SpecialistInfos'])
    techs = live_types('TECH_', ['TechInfos'])
    rows = plan_rows()
    if len(rows) != 18:
        probs.append('plan has %d rows' % len(rows))
    seen = set()
    for r in rows:
        ty = r['trigger']
        seen.add(ty)
        t = T.get(ty)
        if t is None:
            probs.append('missing trigger ' + ty)
            continue
        blds = [b.text for b in t.iter(NS + 'Building')]
        tech = [p.text for p in t.iter(NS + 'PrereqTech')]
        gate = r['xml_gate'].split()
        if gate[0] == 'BuildingsRequired':
            want = gate[1]
            if want not in blds:
                if want in DEPART and len(blds) > 1:
                    pass
                else:
                    probs.append('%s: plan gate %s not staged (%s)' % (ty, want, blds))
            if tech:
                probs.append('%s: tech gate %s not in the plan' % (ty, tech))
        elif gate[0] == 'PrereqOrTechs':
            if tech != [gate[1]]:
                probs.append('%s: plan tech %s, staged %s' % (ty, gate[1], tech))
            if blds != [PALACE_FOR_TECH]:
                probs.append('%s: a tech-only plan gate should pick the capital by the Palace (%s)' % (ty, blds))
        else:
            probs.append('%s: unknown plan gate %r' % (ty, r['xml_gate']))
        for b in blds:
            if b not in items and b != PALACE_FOR_TECH:
                probs.append('%s: building %s is not a plan item' % (ty, b))
        for x in tech:
            if x not in techs:
                probs.append('%s: tech %s not live' % (ty, x))
        has_py = t.find(NS + 'PythonCanDo') is not None
        want_py = r['python_rule'].strip().lower() not in ('none', 'none (the gate is exact)') and \
            not r['python_rule'].strip().lower().startswith('none')
        if ty in STAGE_RULE:
            want_py = True     # decision 11.2 (review r16-rev-x, FIXLIST X3): rule stage_k on the five stage triggers
        if has_py != want_py:
            probs.append('%s: PythonCanDo %s, plan rule %r' % (ty, has_py, r['python_rule']))
        if has_py and t.find(NS + 'PythonCanDo').text != 'hzSunwardStory':
            probs.append('%s: wrong python hook' % ty)
        for tag, val in (('iWeight', '-1'), ('bRecurring', '0'), ('bPickCity', '1'), ('iNumBuildings', '1')):
            el = t.find(NS + tag)
            if el is None or el.text != val:
                probs.append('%s: %s should be %s' % (ty, tag, val))
        for tt in t.iter(NS + 'Text'):
            if tt.text not in keys:
                probs.append('%s: text key %s missing' % (ty, tt.text))
        names = [e.text for e in t.iter(NS + 'Event')]
        free = 0
        for n in names:
            e = E.get(n)
            if e is None:
                probs.append('%s: event %s missing' % (ty, n))
                continue
            if e.find(NS + 'Description').text not in keys:
                probs.append('%s: label key missing' % n)
            if e.find(NS + 'bPickCity') is None:
                probs.append('%s: no bPickCity' % n)
            for s in e.iter(NS + 'SpecialistType'):
                if s.text not in specs:
                    probs.append('%s: specialist %s not live' % (n, s.text))
            g = e.find(NS + 'iGold')
            g = int(g.text) if g is not None else 0
            if g and e.find(NS + 'bGameSpeedScale') is None:
                probs.append('%s: gold without bGameSpeedScale' % n)
            for bad in ('iTechPercent', 'iFood', 'iFoodPercent', 'Properties', 'BuildingExtraHappies',
                        'BuildingExtraHealths', 'iPopulationChange', 'Tech', 'iMaxPillage'):
                if e.find(NS + bad) is not None:
                    probs.append('%s: forbidden tag %s' % (n, bad))
            if g >= 0 and e.find(NS + 'iCulture') is None:
                free += 1
        if not free:
            probs.append('%s: no free choice' % ty)
    for ty in T:
        if ty not in seen:
            probs.append('staged trigger %s is not in the plan' % ty)
    for p in probs:
        print('  ' + p)
    print('verify_sf: %d problems (%d plan rows, %d triggers, %d choices, %d text keys)' % (
        len(probs), len(rows), len(T), len(E), len(keys)))
    return 1 if probs else 0


if __name__ == '__main__':
    sys.exit(main())
