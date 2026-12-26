# -*- coding: ascii -*-
"""selftest_dc.py - proves that verify_dc.py catches what it claims: each case damages a copy of the batch in ONE way
(in a temporary folder) and expects verify_dc to report an ERROR; the undamaged copy must pass.

    python selftest_dc.py
"""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DC = os.path.dirname(HERE)
BLD = 'Modules/Horizons/Horizons_DC_CIV4BuildingInfos.xml'
VOT = 'Modules/Horizons/Horizons_DC_CIV4VoteInfo.xml'
PRJ = 'Modules/Horizons/Horizons_DC_CIV4ProjectInfo.xml'
TRG = 'Modules/Horizons/Horizons_DC_CIV4EventTriggerInfos.xml'
EVT = 'Modules/Horizons/Horizons_DC_CIV4EventInfos.xml'
TXT = 'XML/GameText/Modules/Horizons/Horizons_DC_CIV4GameText.xml'

CASES = [
    ('victory vote', VOT, '<bVictory>0</bVictory>', '<bVictory>1</bVictory>', 1),
    ('second secretary vote', VOT, '<bSecretaryGeneral>0</bSecretaryGeneral>', '<bSecretaryGeneral>1</bSecretaryGeneral>', 1),
    ('wrong forced civic', VOT, 'CIVIC_HZ_SOL_COMMONS', 'CIVIC_DEMOCRACY', 1),
    ('station 1 without scaling flag', BLD, '<bForceNoPrereqScaling>1</bForceNoPrereqScaling>', '', 1),
    ('finale missing a station', BLD, '<BuildingType>BUILDING_HZ_CONCORD_OPEN_SKIES</BuildingType>',
     '<BuildingType>BUILDING_HZ_HABITAT_LEGATION</BuildingType>', 1),
    ('marker with a technology', BLD, '<iCost>-1</iCost>', '<PrereqTech>TECH_HZ_PERPETUAL_PEACE</PrereqTech><iCost>-1</iCost>', 1),
    ('marker capturable', BLD, '<bNeverCapture>1</bNeverCapture>', '<bNeverCapture>0</bNeverCapture>', 1),
    ('VictoryPrereq', BLD, '<PrereqTech>TECH_HZ_WEIGHTED_REPRESENTATION</PrereqTech>',
     '<VictoryPrereq>VICTORY_HZ_CONCORD</VictoryPrereq><PrereqTech>TECH_HZ_WEIGHTED_REPRESENTATION</PrereqTech>', 1),
    ('wrong cost', BLD, '<iCost>8405</iCost>', '<iCost>8400</iCost>', 1),
    ('space hurry', BLD, '<iHurryCostModifier>10000</iHurryCostModifier>', '<iHurryCostModifier>100</iHurryCostModifier>', 1),
    ('threshold removed', BLD, '<VictoryType>VICTORY_HZ_CONCORD</VictoryType>', '<VictoryType>VICTORY_HZ_GARDEN</VictoryType>', 1),
    ('project chain broken', PRJ, '<ProjectType>PROJECT_HZ_DC_MUTUAL_INSPECTION</ProjectType>',
     '<ProjectType>PROJECT_HZ_DC_REPRESENTATION_CONVENTION</ProjectType>', 1),
    ('spaceship project', PRJ, '<iMaxTeamInstances>1</iMaxTeamInstances>', '<iMaxTeamInstances>1</iMaxTeamInstances><bSpaceship>1</bSpaceship>', 1),
    ('paced event', TRG, '<bShowPlot>0</bShowPlot>', '<bShowPlot>0</bShowPlot><PythonCanDo>hzCrescendoStoryTurn</PythonCanDo>', 1),
    ('recurring event', TRG, '<iWeight>-1</iWeight>', '<iWeight>-1</iWeight><bRecurring>1</bRecurring>', 1),
    ('tech percent', EVT, '<iAIValue>1</iAIValue>', '<iAIValue>1</iAIValue><iTechPercent>10</iTechPercent>', 1),
    ('percent sign in text', TXT, 'one point for every twenty citizens', 'five percent % citizens', 1),
    ('live splash define reused', BLD, '<MovieDefineTag>ART_DEF_MOVIE_HZ_SOL_ASSEMBLY_DC</MovieDefineTag>',
     '<MovieDefineTag>ART_DEF_MOVIE_HZ_SOL_ASSEMBLY</MovieDefineTag>', 1),
    ('missing text', TXT, '<Tag>TXT_KEY_BUILDING_HZ_LONG_PEACE_HELP</Tag>', '<Tag>TXT_KEY_BUILDING_HZ_LONG_PEACE_HELPX</Tag>', 1),
]


def run(folder):
    p = subprocess.run([sys.executable, os.path.join(HERE, 'verify_dc.py'), folder], capture_output=True, text=True)
    return p.returncode, p.stdout


def main():
    ok = fail = 0
    tmp = tempfile.mkdtemp(prefix='dc_selftest_')
    try:
        base = os.path.join(tmp, 'DC')
        shutil.copytree(DC, base, ignore=shutil.ignore_patterns('_work'))
        rc, out = run(base)
        if rc == 0:
            ok += 1
        else:
            fail += 1
            print('FAIL undamaged copy:\n' + out)
        for name, rel, old, new, count in CASES:
            d = os.path.join(tmp, 'case')
            if os.path.exists(d):
                shutil.rmtree(d)
            shutil.copytree(base, d)
            p = os.path.join(d, rel)
            s = open(p, encoding='ascii').read()
            if old not in s:
                fail += 1
                print('FAIL %s: anchor not found' % name)
                continue
            s = s.replace(old, new, count)
            open(p, 'w', encoding='ascii', newline='\n').write(s)
            rc, out = run(d)
            if rc != 0 and 'ERROR' in out:
                ok += 1
            else:
                fail += 1
                print('FAIL %s: not caught\n%s' % (name, out))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('selftest_dc: %d OK, %d FAIL (%d cases + the undamaged copy)' % (ok, fail, len(CASES)))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
