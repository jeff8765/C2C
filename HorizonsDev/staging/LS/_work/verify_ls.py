# Batch LS's own checks (read only).   python verify_ls.py
# 1 every LS row of plan\events_r15.tsv present with its gate and Python rule; nothing extra
# 2 every EventInfo / text key referenced exists, nothing orphaned; 3 choices per trigger; one free choice each
# 3 forbidden tags (iTechPercent, iFood, iFoodPercent, Properties, BuildingExtraHappies/Healths, bRecurring)
# 4 BuildingExtraCommerces only on the trigger's single required building; bPickCity on trigger and every choice
# 5 Types new to the live game; every referenced live Type exists (Departure Halls, specialists); LV markers = batch LK
import csv, glob, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
LS = os.path.dirname(HERE)
R15 = os.path.dirname(os.path.dirname(LS))
MOD = os.path.dirname(os.path.dirname(os.path.dirname(R15)))
LIVE = os.path.join(MOD, 'Assets')
bad, info = [], []


def strip_ns(root):
    for e in root.iter():
        if '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return root


trs = strip_ns(ET.parse(os.path.join(LS, 'Modules', 'Horizons', 'Horizons_LS_CIV4EventTriggerInfos.xml')).getroot())
evs = strip_ns(ET.parse(os.path.join(LS, 'Modules', 'Horizons', 'Horizons_LS_CIV4EventInfos.xml')).getroot())
txt = strip_ns(ET.parse(os.path.join(LS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LS_CIV4GameText.xml')).getroot())
keys = {t.findtext('Tag'): t.findtext('English') for t in txt.iter('TEXT')}
E = {e.findtext('Type'): e for e in evs.iter('EventInfo')}
TR = {t.findtext('Type'): t for t in trs.iter('EventTriggerInfo')}

# 1 plan rows
rows = [r for r in csv.DictReader(open(os.path.join(R15, 'plan', 'events_r15.tsv'), encoding='utf-8'), delimiter='\t') if r['batch'] == 'LS']
plan = {r['trigger']: r for r in rows}
for t in plan:
    if t not in TR:
        bad.append('plan row missing: ' + t)
for t in TR:
    if t not in plan:
        bad.append('trigger not in the plan: ' + t)
for t, r in plan.items():
    if t not in TR:
        continue
    x = TR[t]
    want = r['xml_gate'].split()[0]
    got = [b.text for b in x.iter('Building')]
    if got != [want]:
        bad.append('%s gate %s, plan %s' % (t, got, want))
    py = x.findtext('PythonCanDo')
    if r['python_rule'].startswith('hzVoyagesStory') != (py == 'hzVoyagesStory'):
        bad.append('%s PythonCanDo %r against plan %r' % (t, py, r['python_rule'][:30]))
    if x.findtext('bPickCity') != '1' or x.findtext('iWeight') != '-1' or x.findtext('iNumBuildings') != '1':
        bad.append(t + ' needs bPickCity 1, iWeight -1, iNumBuildings 1')
    if x.find('bRecurring') is not None:
        bad.append(t + ' must not recur')
    for tag in ('TXT_KEY_' + t, x.find('TriggerTexts/TriggerText/Text').text):
        if tag not in keys:
            bad.append('missing text ' + tag)
    names = [e.text for e in x.iter('Event')]
    if len(names) != 3:
        bad.append(t + ' has %d choices' % len(names))
    nfree = 0
    for n in names:
        e = E.get(n)
        if e is None:
            bad.append('missing EventInfo ' + n)
            continue
        if e.findtext('Description') not in keys:
            bad.append('missing text ' + e.findtext('Description'))
        if e.findtext('bPickCity') != '1':
            bad.append(n + ' lacks bPickCity')
        for f in ('iTechPercent', 'iFood', 'iFoodPercent', 'Properties', 'BuildingExtraHappies', 'BuildingExtraHealths', 'Tech', 'iPopulationChange'):
            if e.find(f) is not None:
                bad.append('%s uses %s' % (n, f))
        for b in e.findall('BuildingExtraCommerces/BuildingExtraCommerce/Building'):
            if b.text != want:
                bad.append('%s BuildingExtraCommerce on %s, trigger requires %s' % (n, b.text, want))
        if all(e.find(f) is None for f in ('iGold', 'iCulture', 'BuildingExtraCommerces', 'FreeSpecialistCounts')):
            nfree += 1
    if nfree < 1:
        bad.append(t + ' has no free choice')
    # text facts the plan pins
    body = keys.get(x.find('TriggerTexts/TriggerText/Text').text, '')
    star = r['scope'].replace('star: ', '')
    if star not in body:
        bad.append(t + ' body does not name ' + star)
for n in E:
    if not any(n in [e.text for e in x.iter('Event')] for x in TR.values()):
        bad.append('orphan EventInfo ' + n)
used = set(['TXT_KEY_' + t for t in TR] + [x.find('TriggerTexts/TriggerText/Text').text for x in TR.values()] +
           [e.findtext('Description') for e in E.values()])
for k in keys:
    if k not in used:
        bad.append('orphan text key ' + k)


# 5 live Types
def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


live_types = set()
for f in glob.glob(os.path.join(LIVE, 'Modules', '**', '*.xml'), recursive=True) + glob.glob(os.path.join(LIVE, 'XML', '**', '*.xml'), recursive=True):
    if 'GameText' in f or 'Schema' in f:
        continue
    try:
        s = blank_comments(open(f, encoding='utf-8', errors='replace').read())
    except OSError:
        continue
    live_types.update(re.findall(r'<Type>([A-Z0-9_]+)</Type>', s))
for t in list(TR) + list(E):
    if t in live_types:
        bad.append('Type already live: ' + t)
pending = set()
for x in TR.values():
    for b in x.iter('Building'):
        if b.text not in live_types:
            if re.match(r'BUILDING_HZ_LV_[A-Z0-9_]+_S[14]$', b.text):
                pending.add(b.text)
            else:
                bad.append('gate building not live: ' + b.text)
for e in E.values():
    for s in e.iter('SpecialistType'):
        if s.text not in live_types:
            bad.append('specialist not live: ' + s.text)
info.append('%d stage markers (BUILDING_HZ_LV_*_S1 / _S4) belong to batch LK (the gates of Word from / A Voice from)' % len(pending))
lk = glob.glob(os.path.join(R15, 'staging', 'LK', 'Modules', 'Horizons', '*BuildingInfos*.xml'))
if lk:
    s = blank_comments(open(lk[0], encoding='utf-8').read())
    lkt = set(re.findall(r'<Type>([A-Z0-9_]+)</Type>', s))
    miss = sorted(pending - lkt)
    info.append('LK staged: %d of %d markers found there%s' % (len(pending) - len(miss), len(pending), (' MISSING ' + ' '.join(miss)) if miss else ''))
    if miss:
        bad.append('markers not in LK: ' + ' '.join(miss))

for i in info:
    print('INFO ' + i)
for b in bad:
    print('BAD  ' + b)
print('verify_ls: %d plan rows, %d triggers, %d choices, %d text keys; ERRORS: %d' % (len(plan), len(TR), len(E), len(keys), len(bad)))
sys.exit(1 if bad else 0)
