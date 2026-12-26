# -*- coding: utf-8 -*-
"""test_verify_sr.py - proves that verify_sr.py refuses broken copies of the SR output.

For each case the five output files are copied to _work/_mut/<n>/ (same layout as staging/SR), one thing is broken
with an exact text replacement (the anchor must occur exactly once), and verify_sr.py is run on the copy through
SR_VERIFY_OUT. A broken copy must fail with the expected message; the unbroken control copy must pass. The copies
are deleted afterwards.

The first group covers the race shape the coordinator approved on 2026-11-12 (review finding 6, the base game's own
quest shape): opener (not global, no world news) -> OPEN (not global, no effect, always doable) -> AdditionalEvents =
exactly the quest (not global) at 100, one level deep; the done trigger and the done events global. The second group
covers the other review fixes (Everest terrains, "Space maps only", no plot search on a city race) and older rules.

Run:  python test_verify_sr.py
"""
import os, sys, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SR = os.path.dirname(HERE)
MUT = os.path.join(HERE, '_mut')
FILES = {
    'trig': os.path.join('Modules', 'Horizons', 'Horizons_SR_CIV4EventTriggerInfos.xml'),
    'evts': os.path.join('Modules', 'Horizons', 'Horizons_SR_CIV4EventInfos.xml'),
    'bldg': os.path.join('Modules', 'Horizons', 'Horizons_SR_CIV4BuildingInfos.xml'),
    'text': os.path.join('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SR_CIV4GameText.xml'),
    'art': 'art_requests_SR.tsv',
}
N = '\n'


def t(n):
    return '\t' * n


THULE_OPEN_HEAD = '<Description>TXT_KEY_EVENT_HZ_SR_THULE_OPEN</Description>'
THULE_OPEN_ADD = ('<AdditionalEvents>' + N + t(4) + '<EventChance>' + N + t(5) + '<Event>EVENT_HZ_SR_THULE_QUEST</Event>'
                  + N + t(5) + '<iEventChance>100</iEventChance>')
THULE_QUEST_TAIL = '<QuestFailText>TXT_KEY_EVENT_HZ_SR_THULE_FAIL</QuestFailText>' + N + t(3) + '<bQuest>1</bQuest>'
THULE_OPENER_TAIL = ('<PrereqTech>TECH_SHIP_BUILDING</PrereqTech>' + N + t(3) + '</AndPreReqs>' + N + t(3)
                     + '<bShowPlot>0</bShowPlot>')
THULE_OPENER_HEAD = '<Type>EVENTTRIGGER_HZ_SR_THULE</Type>'
THULE_DONE_TAIL = ('<PrereqEvents>' + N + t(4) + '<Event>EVENT_HZ_SR_THULE_QUEST</Event>' + N + t(3)
                   + '</PrereqEvents>' + N + t(3) + '<bGlobal>1</bGlobal>')
THULE_DONE2_HEAD = '<Description>TXT_KEY_EVENT_HZ_SR_THULE_DONE_2</Description>' + N + t(3) + '<bGlobal>1</bGlobal>'
NORTH_DONE_TAIL = ('<PrereqEvents>' + N + t(4) + '<Event>EVENT_HZ_SR_NORTH_POLE_QUEST</Event>' + N + t(3)
                   + '</PrereqEvents>' + N + t(3) + '<bGlobal>1</bGlobal>')
NORTH_UNITS = (t(4) + '<UnitType>UNIT_UBOAT</UnitType>' + N + t(4) + '<UnitType>UNIT_UNMANNED_SUBMARINE</UnitType>' + N
               + t(3) + '</UnitsRequired>' + N + t(3) + '<iNumUnits>1</iNumUnits>' + N + t(3) + '<bUnitsOnPlot>1</bUnitsOnPlot>'
               + N + t(3) + '<iNumPlotsRequired>1</iNumPlotsRequired>' + N + t(3) + '<FeaturesRequired>' + N + t(4)
               + '<FeatureType>FEATURE_ICE</FeatureType>')
THULE_DONE2_CLEAR = ('<bGoldenAge>1</bGoldenAge>' + N + t(3) + '<ClearEvents>' + N + t(4) + '<EventChance>' + N + t(5)
                     + '<Event>EVENT_HZ_SR_THULE_QUEST</Event>' + N + t(5) + '<iEventChance>100</iEventChance>')
ASTEROID_GATE = (t(3) + '<BuildingsRequired>' + N + t(4) + '<Building>BUILDING_SPACE_COLONY_CISLUNAR</Building>' + N + t(3)
                 + '</BuildingsRequired>' + N + t(3) + '<iNumBuildings>1</iNumBuildings>' + N + t(3) + '<Events>' + N + t(4)
                 + '<Event>EVENT_HZ_SR_ASTEROID_OPEN</Event>')
LONGITUDE_GOAL = ('<Building>BUILDING_WATCHMAKERS_SHOP</Building>' + N + t(3) + '</BuildingsRequired>' + N + t(3)
                  + '<iNumBuildings>1</iNumBuildings>')
SEA_PLOT = (N + t(3) + '<iNumPlotsRequired>1</iNumPlotsRequired>' + N + t(3) + '<TerrainsRequired>' + N + t(4)
            + '<TerrainType>TERRAIN_OCEAN</TerrainType>' + N + t(3) + '</TerrainsRequired>')

# (description, file key, old text, new text, fragment the verifier must print)
CASES = [
    ('control: the unbroken copy passes', None, None, None, 'verify_sr: all checks passed'),
    # --- the race shape (finding 6)
    ('the quest itself as the opener\'s choice', 'trig',
     '<Event>EVENT_HZ_SR_THULE_OPEN</Event>', '<Event>EVENT_HZ_SR_THULE_QUEST</Event>',
     'EVENTTRIGGER_HZ_SR_THULE: its only choice must be EVENT_HZ_SR_THULE_OPEN'),
    ('a second choice on the opener', 'trig',
     '<Event>EVENT_HZ_SR_THULE_OPEN</Event>',
     '<Event>EVENT_HZ_SR_THULE_OPEN</Event>' + N + t(4) + '<Event>EVENT_HZ_SR_THULE_DONE_2</Event>',
     'EVENTTRIGGER_HZ_SR_THULE: its only choice must be EVENT_HZ_SR_THULE_OPEN'),
    ('the opener is global again', 'trig',
     THULE_OPENER_TAIL, THULE_OPENER_TAIL.replace('<bShowPlot>0</bShowPlot>',
                                                  '<bGlobal>1</bGlobal>' + N + t(3) + '<bShowPlot>0</bShowPlot>'),
     'EVENTTRIGGER_HZ_SR_THULE: an opening trigger must not be global'),
    ('the opener announces itself in world news', 'trig',
     THULE_OPENER_HEAD, THULE_OPENER_HEAD + N + t(3) + '<WorldNewsTexts>' + N + t(4)
     + '<Text>TXT_KEY_EVENTTRIGGER_HZ_SR_THULE_DONE</Text>' + N + t(3) + '</WorldNewsTexts>',
     'EVENTTRIGGER_HZ_SR_THULE: no world news on an opening trigger'),
    ('OPEN is global', 'evts',
     THULE_OPEN_HEAD, THULE_OPEN_HEAD + N + t(3) + '<bGlobal>1</bGlobal>',
     'EVENT_HZ_SR_THULE_OPEN: the OPEN event must not be global'),
    ('the quest is global', 'evts',
     THULE_QUEST_TAIL, THULE_QUEST_TAIL + N + t(3) + '<bGlobal>1</bGlobal>',
     'EVENT_HZ_SR_THULE_QUEST: the quest must not be global'),
    ('the done trigger is not global', 'trig',
     THULE_DONE_TAIL, THULE_DONE_TAIL.replace('<bGlobal>1</bGlobal>', '<bGlobal>0</bGlobal>'),
     'EVENTTRIGGER_HZ_SR_THULE_DONE: a done trigger must be global'),
    ('a done event is not global', 'evts',
     THULE_DONE2_HEAD, THULE_DONE2_HEAD.replace('<bGlobal>1</bGlobal>', '<bGlobal>0</bGlobal>'),
     'EVENT_HZ_SR_THULE_DONE_2: every done event must be global'),
    ('OPEN applies the quest at 50 instead of 100', 'evts',
     THULE_OPEN_ADD, THULE_OPEN_ADD.replace('<iEventChance>100</iEventChance>', '<iEventChance>50</iEventChance>'),
     'EVENT_HZ_SR_THULE_OPEN: must only apply EVENT_HZ_SR_THULE_QUEST at 100'),
    ('OPEN applies another race\'s quest', 'evts',
     THULE_OPEN_ADD, THULE_OPEN_ADD.replace('EVENT_HZ_SR_THULE_QUEST', 'EVENT_HZ_SR_EVEREST_QUEST'),
     'EVENT_HZ_SR_THULE_OPEN: must only apply EVENT_HZ_SR_THULE_QUEST at 100'),
    ('OPEN carries an effect', 'evts',
     THULE_OPEN_HEAD, THULE_OPEN_HEAD + N + t(3) + '<bGoldenAge>1</bGoldenAge>',
     'EVENT_HZ_SR_THULE_OPEN: unexpected tags'),
    ('the quest opens a second level', 'evts',
     THULE_QUEST_TAIL, THULE_QUEST_TAIL + N + t(3) + '<AdditionalEvents><EventChance><Event>EVENT_HZ_SR_THULE_DONE_2</Event>'
     '<iEventChance>100</iEventChance></EventChance></AdditionalEvents>',
     'EVENT_HZ_SR_THULE_QUEST: AdditionalEvents chain deeper than one level'),
    ('the opener picks a city', 'trig',
     THULE_OPENER_TAIL, THULE_OPENER_TAIL.replace('<bShowPlot>0</bShowPlot>',
                                                  '<bPickCity>1</bPickCity>' + N + t(3) + '<bShowPlot>0</bShowPlot>'),
     'EVENTTRIGGER_HZ_SR_THULE: opening trigger must carry no city, plot, unit or obsolete condition (<bPickCity>)'),
    # --- the other review fixes
    ('Everest without Taiga (finding 2)', 'trig',
     t(4) + '<TerrainType>TERRAIN_TAIGA</TerrainType>' + N, '',
     'EVEREST: goal terrains'),
    ('a space race says "Sol map only" again (finding 3)', 'text',
     'Footprints on an Asteroid[PARAGRAPH:1]Space maps only:', 'Footprints on an Asteroid[PARAGRAPH:1]Sol map only:',
     'ASTEROID: quest line does not say "Space maps only'),
    ('Longitude searches a sea plot in one random clock city again (finding 5)', 'trig',
     LONGITUDE_GOAL, LONGITUDE_GOAL + SEA_PLOT,
     'EVENTTRIGGER_HZ_SR_LONGITUDE_DONE: a city race must not search plots'),
    ('a unit race picks a city (limits the plot search to one city)', 'trig',
     NORTH_DONE_TAIL, NORTH_DONE_TAIL + N + t(3) + '<bPickCity>1</bPickCity>',
     'EVENTTRIGGER_HZ_SR_NORTH_POLE_DONE: a unit race must not pick a city'),
    # --- older rules
    ('a submarine left out of the North Pole list', 'trig',
     NORTH_UNITS, NORTH_UNITS.replace(t(4) + '<UnitType>UNIT_UBOAT</UnitType>' + N, ''),
     "EVENTTRIGGER_HZ_SR_NORTH_POLE_DONE: units of the line that can reach the goal but are not listed: ['UNIT_UBOAT']"),
    ('a done choice clears the quest at 50', 'evts',
     THULE_DONE2_CLEAR, THULE_DONE2_CLEAR.replace('<iEventChance>100</iEventChance>', '<iEventChance>50</iEventChance>'),
     'EVENT_HZ_SR_THULE_DONE_2: must clear exactly EVENT_HZ_SR_THULE_QUEST at 100'),
    ('a space race loses its gate', 'trig',
     ASTEROID_GATE, t(3) + '<Events>' + N + t(4) + '<Event>EVENT_HZ_SR_ASTEROID_OPEN</Event>',
     'EVENTTRIGGER_HZ_SR_ASTEROID: a Sol race needs exactly one gate building with iNumBuildings 1'),
]


def main():
    if os.path.isdir(MUT):
        shutil.rmtree(MUT)
    ok, failed = 0, []
    try:
        for n, (desc, key, old, new, expect) in enumerate(CASES):
            d = os.path.join(MUT, '%02d' % n)
            for rel in FILES.values():
                os.makedirs(os.path.dirname(os.path.join(d, rel)) or d, exist_ok=True)
                shutil.copyfile(os.path.join(SR, rel), os.path.join(d, rel))
            if key:
                p = os.path.join(d, FILES[key])
                s = open(p, encoding='ascii', newline='').read()
                if s.count(old) != 1:
                    failed.append('%s: BROKEN TEST - anchor found %d times' % (desc, s.count(old)))
                    print('  FAIL  %s (anchor)' % desc)
                    continue
                with open(p, 'w', encoding='ascii', newline='') as f:
                    f.write(s.replace(old, new))
            env = dict(os.environ, SR_VERIFY_OUT=d, PYTHONIOENCODING='utf-8')
            r = subprocess.run([sys.executable, os.path.join(HERE, 'verify_sr.py')], env=env, cwd=HERE,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True,
                               encoding='utf-8', errors='replace')
            want_rc_ok = key is None
            if (r.returncode == 0) == want_rc_ok and expect in r.stdout:
                ok += 1
                print('  ok    %s' % desc)
            else:
                tail = [l for l in r.stdout.splitlines() if l.startswith('  - ') or 'Traceback' in l or 'Error' in l][:6]
                failed.append('%s: exit %d, expected "%s"; got %s' % (desc, r.returncode, expect, tail))
                print('  FAIL  %s' % desc)
    finally:
        if os.path.isdir(MUT) and os.path.dirname(os.path.abspath(MUT)) == HERE:
            shutil.rmtree(MUT)
    print('test_verify_sr: %d/%d cases behaved as expected' % (ok, len(CASES)))
    for f in failed:
        print('  - ' + f)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
