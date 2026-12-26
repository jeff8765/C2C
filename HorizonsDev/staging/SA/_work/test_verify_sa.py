# -*- coding: utf-8 -*-
"""test_verify_sa.py - mutation test of verify_sa.py: copies the generated batch to a scratch folder, plants one known
defect per rule in different entries, runs verify_sa.py on the copy (SA_DIR) and requires every defect to be reported,
then runs it on the real batch and requires a clean pass.
    python test_verify_sa.py <scratch folder>"""
import os, sys, shutil, subprocess, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
dst = os.path.join(sys.argv[1], 'SA_mut')
if os.path.isdir(dst):
    shutil.rmtree(dst)
for sub in ('Modules', 'XML'):
    shutil.copytree(os.path.join(OUT, sub), os.path.join(dst, sub))
shutil.copy(os.path.join(OUT, 'art_requests_SA.tsv'), dst)
MH = os.path.join(dst, 'Modules', 'Horizons')
TRIG = os.path.join(MH, 'Horizons_SA_CIV4EventTriggerInfos.xml')
EVTS = os.path.join(MH, 'Horizons_SA_CIV4EventInfos.xml')
BLDG = os.path.join(MH, 'Horizons_SA_CIV4BuildingInfos.xml')
TEXT = os.path.join(dst, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SA_CIV4GameText.xml')


def entry_sub(path, typ, old, new, tag='EventInfo'):
    s = open(path, encoding='ascii').read()
    m = re.search(r'<%s>\s*<Type>%s</Type>.*?</%s>' % (tag, re.escape(typ), tag), s, re.S)
    assert m, typ
    block = m.group(0)
    assert old in block, (typ, old)
    s = s[:m.start()] + block.replace(old, new, 1) + s[m.end():]
    open(path, 'w', encoding='ascii', newline='\n').write(s)


def text_sub(key, old, new):
    s = open(TEXT, encoding='ascii').read()
    m = re.search(r'<Tag>%s</Tag>\s*<English>(.*?)</English>' % re.escape(key), s, re.S)
    assert m and old in m.group(1), key
    s = s[:m.start(1)] + m.group(1).replace(old, new, 1) + s[m.end(1):]
    open(TEXT, 'w', encoding='ascii', newline='\n').write(s)


def text_add(key, english):
    s = open(TEXT, encoding='ascii').read()
    s = s.replace('</Civ4GameText>', '\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n</Civ4GameText>'
                  % (key, english), 1)
    open(TEXT, 'w', encoding='ascii', newline='\n').write(s)


Q = '<iEventChance>100</iEventChance>'
MUTATIONS = [
    # (what, expected message fragment)
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_LIBRARY_C1_2', '<ClearEvents>', '<ClearEventsX>'.replace('X', '') + '<!-- -->'),
     None),  # harmless edit (comment) - keeps the file valid, no expectation
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_LIBRARY_C2_1', 'EVENT_HZ_SA_LIBRARY_Q3</Event>\n\t\t\t\t\t' + Q,
                       'EVENT_HZ_SA_LIBRARY_Q3</Event>\n\t\t\t\t\t<iEventChance>50</iEventChance>'),
     'EVENT_HZ_SA_LIBRARY_C2_1: AdditionalEvents must be exactly'),
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_STARS_C3_2', 'EVENT_HZ_SA_STARS_Q3</Event>\n\t\t\t\t\t' + Q,
                       'EVENT_HZ_SA_STARS_Q2</Event>\n\t\t\t\t\t' + Q),
     'EVENT_HZ_SA_STARS_C3_2: ClearEvents must be exactly'),
    (lambda: entry_sub(TRIG, 'EVENTTRIGGER_HZ_SA_FLIGHT_C3', '<bPickCity>1</bPickCity>',
                       '<ObsoleteTechs>\n\t\t\t\t<ObsoleteTech>TECH_STELLAR_ENGINE</ObsoleteTech>\n\t\t\t</ObsoleteTechs>\n'
                       '\t\t\t<bPickCity>1</bPickCity>', 'EventTriggerInfo'),
     'EVENTTRIGGER_HZ_SA_FLIGHT_C3: <ObsoleteTechs> on a chapter trigger'),
    (lambda: entry_sub(BLDG, 'BUILDING_HZ_EYE_OF_SOL', '<bNeverCapture>1</bNeverCapture>', '', 'BuildingInfo'),
     'BUILDING_HZ_EYE_OF_SOL: a crown is bNeverCapture'),
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_FLIGHT_C4_1', '<FreeUnit>', '<iTechPercent>5</iTechPercent>\n\t\t\t<FreeUnit>'),
     'EVENT_HZ_SA_FLIGHT_C4_1: forbidden tag <iTechPercent>'),
    (lambda: entry_sub(TRIG, 'EVENTTRIGGER_HZ_SA_LIBRARY_C4', '<Event>EVENT_HZ_SA_LIBRARY_Q4</Event>',
                       '<Event>EVENT_HZ_SA_LIBRARY_Q3</Event>', 'EventTriggerInfo'),
     'EVENTTRIGGER_HZ_SA_LIBRARY_C4: PrereqEvents must be exactly'),
    (lambda: entry_sub(TRIG, 'EVENTTRIGGER_HZ_SA_STARS_C1', '<Building>BUILDING_OBSERVATORY</Building>', '',
                       'EventTriggerInfo'),
     'EVENTTRIGGER_HZ_SA_STARS_C1: goal list misses successors'),
    (lambda: entry_sub(TRIG, 'EVENTTRIGGER_HZ_SA_FLIGHT_START', '<bShowPlot>0</bShowPlot>',
                       '<bGlobal>1</bGlobal>\n\t\t\t<bShowPlot>0</bShowPlot>', 'EventTriggerInfo'),
     'EVENTTRIGGER_HZ_SA_FLIGHT_START: <bGlobal> on an opening trigger'),
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_STARS_Q4', '<bQuest>1</bQuest>', '<bQuest>1</bQuest>\n\t\t\t<bPickCity>1</bPickCity>'),
     'EVENT_HZ_SA_STARS_Q4: a quest event carries effects or tags'),
    (lambda: text_sub('TXT_KEY_EVENT_HZ_SA_FLIGHT_Q2', '[PARAGRAPH:1]', ' - '),
     'TXT_KEY_EVENT_HZ_SA_FLIGHT_Q2: a quest line is Title[PARAGRAPH:1]Goal'),
    (lambda: text_sub('TXT_KEY_EVENT_HZ_SA_LIBRARY_Q3', 'at least 10 citizens', 'at least ten citizens'),
     'EVENT_HZ_SA_LIBRARY_Q3: quest goal does not state the population'),
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_LIBRARY_C6_3', '<Building>BUILDING_HZ_LIBRARY_OF_SOL</Building>\n'
                       '\t\t\t<iBuildingChange>1</iBuildingChange>\n', ''),
     'EVENT_HZ_SA_LIBRARY_C6_3: every choice of the last chapter must grant the crown'),
    (lambda: entry_sub(TRIG, 'EVENTTRIGGER_HZ_SA_LIBRARY_C2', '<iNumBuildings>1</iNumBuildings>',
                       '<iNumBuildings>1</iNumBuildings>\n\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>\n'
                       '\t\t\t<bOwnPlot>1</bOwnPlot>\n\t\t\t<iPlotType>1</iPlotType>', 'EventTriggerInfo'),
     'EVENTTRIGGER_HZ_SA_LIBRARY_C2: plot condition on an empire chapter'),
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_STARS_C2_2', '<FreeUnit>UNIT_SCIENTIST</FreeUnit>\n\t\t\t<iNumFreeUnits>1</iNumFreeUnits>',
                       '<iCulture>100</iCulture>'),
     None),
    (lambda: entry_sub(EVTS, 'EVENT_HZ_SA_STARS_C2_3', '<iHappyTurns>10</iHappyTurns>', '<iCulture>100</iCulture>'),
     'EVENTTRIGGER_HZ_SA_STARS_C2: no choice free of every cost'),
    (lambda: entry_sub(TRIG, 'EVENTTRIGGER_HZ_SA_STARS_C6', '<PrereqTech>TECH_PLANET_SCANNING</PrereqTech>',
                       '<PrereqTech>TECH_ASTROIMPERIALISM</PrereqTech>', 'EventTriggerInfo'),
     'tech TECH_ASTROIMPERIALISM is disabled'),
    # review R5 note 9 and finding 8: SB's quest numbering and fail wording, the crown's capture rule told to the player
    (lambda: text_sub('TXT_KEY_EVENT_HZ_SA_STARS_Q3', '(3 of 6)', '(2 of 6)'),
     'EVENT_HZ_SA_STARS_Q3: quest line must open'),
    (lambda: text_sub('TXT_KEY_EVENT_HZ_SA_LIBRARY_Q5_FAIL', 'has been lost to us', 'has been lost'),
     'EVENT_HZ_SA_LIBRARY_Q5: fail text must say'),
    (lambda: text_sub('TXT_KEY_BUILDING_HZ_WINGS_OF_SOL_STRATEGY',
                      ' It can never be captured: if its city falls, the crown is lost.', ''),
     'BUILDING_HZ_WINGS_OF_SOL: the crown strategy text must say it can never be captured'),
    # a key of another live file is still a collision once SA's own installed text file is exempt
    (lambda: text_add('TXT_KEY_BUILDING_HZ_NEBRA_SKY_DISC', 'Nebra Sky Disc'),
     'text key TXT_KEY_BUILDING_HZ_NEBRA_SKY_DISC already exists in the live mod'),
]
expect = []
for fn, msg in MUTATIONS:
    fn()
    if msg:
        expect.append(msg)
env = dict(os.environ, SA_DIR=dst, PYTHONIOENCODING='utf-8')
r = subprocess.run([sys.executable, os.path.join(HERE, 'verify_sa.py')], env=env, capture_output=True, text=True)
out = r.stdout + r.stderr
missed = [m for m in expect if m not in out]
print('mutated copy: exit %d, %d planted defects, %d reported, %d missed' % (r.returncode, len(expect),
                                                                          len(expect) - len(missed), len(missed)))
for m in missed:
    print('  MISSED: ' + m)
env2 = dict(os.environ, PYTHONIOENCODING='utf-8')
env2.pop('SA_DIR', None)
r2 = subprocess.run([sys.executable, os.path.join(HERE, 'verify_sa.py')], env=env2, capture_output=True, text=True)
print('real batch: exit %d, last line: %s' % (r2.returncode, (r2.stdout.strip().splitlines() or [''])[-1]))
sys.exit(1 if missed or r.returncode == 0 or r2.returncode != 0 else 0)
