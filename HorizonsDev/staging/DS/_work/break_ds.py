# -*- coding: ascii -*-
"""Break tests for verify_ds.py: copies the generated batch to a temporary folder, plants one fault at a time and
checks that verify_ds.py reports it (exit 1, the expected rule id in the output).

    python break_ds.py
"""
import io, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DS = os.path.dirname(HERE)
B = 'Modules/Horizons/Horizons_DS_CIV4BuildingInfos.xml'
E = 'Modules/Horizons/Horizons_DS_CIV4EventInfos.xml'
T = 'Modules/Horizons/Horizons_DS_CIV4EventTriggerInfos.xml'
P = 'Modules/Horizons/Horizons_DS_CIV4ProjectInfo.xml'
U = 'Modules/Horizons/Horizons_DS_CIV4UnitInfos.xml'
G = 'XML/GameText/Modules/Horizons/Horizons_DS_CIV4GameText.xml'

# (rule expected, file, old text, new text)
FAULTS = [
    ('R5', B, '<iCost>7205</iCost>', '<iCost>7200</iCost>'),
    ('R7', B, '<BuildingType>BUILDING_HZ_CAPSTONE_MINE</BuildingType>', '<BuildingType>BUILDING_HZ_CAPSTONE_WALL</BuildingType>'),
    ('R6', B, '<iHurryCostModifier>10000</iHurryCostModifier>', '<iHurryCostModifier>100</iHurryCostModifier>'),
    ('R9', E, '<bGoldenAge>1</bGoldenAge>', '<iTechPercent>5</iTechPercent>'),
    ('R12', E, '<Building>BUILDING_HZ_KEPT_SUN</Building>', '<Building>BUILDING_HZ_SWARM_FOUNDRY</Building>'),
    ('R12', T, '<Building>BUILDING_DYSON_SWARM_COORDINATOR</Building>', '<Building>BUILDING_SOLAR_DYSON_SPHERE</Building>'),
    ('R11', T, '<iWeight>-1</iWeight>', '<iWeight>50</iWeight>'),
    ('R10', P, '<ProjectType>PROJECT_HZ_DS_INNER_SWARM</ProjectType>', '<ProjectType>PROJECT_HZ_DS_PATHFINDER_FLIGHT</ProjectType>'),
    ('R14', U, '<iCost>16000</iCost>', '<iCost>40000</iCost>'),
    ('R4', G, 'a quarter faster in its own city', 'a quarter (25%) faster in its own city'),
    ('R3', G, '" - Freeman Dyson', '" Freeman Dyson'),
    ('R15', G, '<Tag>TXT_KEY_UNIT_HZ_SWARM_RIGGER_HELP</Tag>', '<Tag>TXT_KEY_UNIT_HZ_SWARM_RIGGER_HELPX</Tag>'),
    ('R13', E, '<Building>BUILDING_HZ_SWARM_FOUNDRY</Building>\n\t\t\t\t\t<YieldType>',
     '<Building>BUILDING_HZ_FILM_DEPOSITION_MILL</Building>\n\t\t\t\t\t<YieldType>'),
]


def main():
    ok = 0
    for rule, fn, old, new in FAULTS:
        tmp = os.path.join(HERE, '_break_tmp')          # inside the batch's own folder; removed after each test
        if os.path.isdir(tmp):
            shutil.rmtree(tmp)
        root = os.path.join(tmp, 'DS')
        shutil.copytree(DS, root, ignore=shutil.ignore_patterns('_work', '__pycache__'))
        p = os.path.join(root, fn)
        s = io.open(p, encoding='utf-8').read()
        if old not in s:
            print('  CANNOT PLANT %s: %r not found in %s' % (rule, old[:50], fn))
            shutil.rmtree(tmp)
            continue
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'verify_ds.py'), '--root', root],
                           capture_output=True, text=True)
        hit = r.returncode == 1 and ('ERROR %s ' % rule) in r.stdout
        ok += hit
        print('  %-4s %-7s %s' % (rule, 'caught' if hit else 'MISSED', new[:70].replace('\n', ' ')))
        shutil.rmtree(tmp)
    print('break_ds: %d of %d planted faults caught' % (ok, len(FAULTS)))
    sys.exit(0 if ok == len(FAULTS) else 1)


if __name__ == '__main__':
    main()
