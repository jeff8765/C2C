# -*- coding: utf-8 -*-
"""Proof (b) of batch LG: every engine call of HzGrandeur.py exists, with that receiver, in the DLL's COMPILED Python
bindings (HZ/engine/c2c/Sources, the files CvDLLPython.cpp really calls - CvPythonMiscLoader.cpp's CyGame block is NOT
called, CvDLLPython.cpp 114 calls CyGameInterface.cpp's), or in the exe (CyInterface, CyTranslator: shown by their use
in the installed Python), or in the pack's own Python (HzTapestry, SdToolKit).

    python staging/LG/_work/bindings_lg.py          -> _work/bindings_lg.txt (call -> file:line  signature)

Every ".name(" in HzGrandeur.py must be in CALLS (receiver class) or PLAIN (Python's own methods / the module's own
functions); an unknown name is a FAIL, a name without a binding of that class is a FAIL."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(LG))
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
PY = os.path.join(MOD, 'Assets', 'Python')
MODULE = os.path.join(LG, 'Python', 'Contrib', 'HzGrandeur.py')

COMPILED = ['CvPythonCityLoader.cpp', 'CvPythonPlotLoader.cpp', 'CvPythonPlayerLoader.cpp', 'CvPythonUnitLoader.cpp',
            'CvPythonEnumLoader.cpp', 'CvPythonGlobalContextLoader.cpp', 'CyGameInterface.cpp', 'CyTeamInterface.cpp',
            'CyMapInterface.cpp', 'CyAreaInterface.cpp', 'CyStructsInterface1.cpp', 'CyInfoInterface1.cpp',
            'CyInfoInterface2.cpp', 'CyInfoInterface3.cpp', 'CyInfoInterface4.cpp']
# name -> receiver classes as they appear in "&Class::name" (an info getter may be bound on a base class)
CALLS = {
    # CyGlobalContext (GC)
    'getMAX_PC_PLAYERS': ['CyGlobalContext'], 'getMAX_PLAYERS': ['CyGlobalContext'],
    'getPlayer': ['CyGlobalContext'], 'getTeam': ['CyGlobalContext', 'CyPlayer'], 'getGame': ['CyGlobalContext'],
    'getMap': ['CyGlobalContext'], 'getNumBuildingInfos': ['CyGlobalContext'], 'getBuildingInfo': ['CyGlobalContext'],
    'getNumEventTriggerInfos': ['CyGlobalContext'], 'getEventTriggerInfo': ['CyGlobalContext'],
    'getNumTerrainInfos': ['CyGlobalContext'], 'getTerrainInfo': ['CyGlobalContext'],
    'getNumMapBonuses': ['CyGlobalContext'], 'getMapBonus': ['CyGlobalContext'], 'getBonusInfo': ['CyGlobalContext'],
    'getCivilizationInfo': ['CyGlobalContext'], 'getInfoTypeForString': ['CyGlobalContext'],
    # CyGame
    'getGameTurn': ['CyGame'], 'addReplayMessage': ['CyGame'], 'GetWorldBuilderMode': ['CyGame'],
    'getSorenRandNum': ['CyGame'],
    # CyPlayer
    'isAlive': ['CyPlayer'], 'isNPC': ['CyPlayer'], 'getBuildingCount': ['CyPlayer'],
    'getGoldenAgeLength': ['CyPlayer'], 'getGoldenAgeTurns': ['CyPlayer'], 'changeGoldenAgeTurns': ['CyPlayer'],
    'getCivilizationType': ['CyPlayer'], 'getCivilizationShortDescription': ['CyPlayer'],
    'getCapitalCity': ['CyPlayer'], 'cities': ['CyPlayer'], 'isHuman': ['CyPlayer'],
    'isHumanDisabled': ['CyPlayer'],                     # review LG: AI autoplay counts as a human seat
    # CyArea
    'getNumTiles': ['CyArea'],
    # CyTeam
    'isHasMet': ['CyTeam'], 'isHasTech': ['CyTeam'],
    # CyCity
    'hasBuilding': ['CyCity'], 'getName': ['CyCity'], 'isWorkingPlot': ['CyCity'],
    # CyCity and CyPlot
    'getX': ['CyCity', 'CyPlot'], 'getY': ['CyCity', 'CyPlot'], 'getOwner': ['CyCity', 'CyPlot'],
    # CyMap
    'numPlots': ['CyMap'], 'getGridWidth': ['CyMap'], 'getGridHeight': ['CyMap'], 'isWrapX': ['CyMap'],
    'isWrapY': ['CyMap'], 'plotByIndex': ['CyMap'], 'plot': ['CyMap'], 'getNumBonuses': ['CyMap'],
    'getNumBonusesOnLand': ['CyMap'], 'getWorldSize': ['CyMap'],
    # CyPlot
    'getTerrainType': ['CyPlot'], 'getBonusType': ['CyPlot'], 'canHaveBonus': ['CyPlot'], 'isCity': ['CyPlot'],
    'getImprovementType': ['CyPlot'], 'getArea': ['CyPlot', 'CyMap'], 'isWater': ['CyPlot'], 'setBonusType': ['CyPlot'],
    'isRevealed': ['CyPlot'], 'getFeatureType': ['CyPlot'],
    'getActivePlayer': ['CyGame'], 'getEventInfo': ['CyGlobalContext'],
    # infos
    'getType': ['CvInfoBase'], 'getButton': ['CvInfoBase', 'CvBonusInfo', 'CvBuildingInfo'],
    'getDescription': ['CvInfoBase'], 'getMinLandPercent': ['CvBonusInfo'], 'getBonusClassType': ['CvBonusInfo'],
    'getTechReveal': ['CvBonusInfo'],
}
# the exe's own classes (not in the DLL): shown by a use in the installed Python with the same arguments
EXE = {'addMessage': ('CyInterface', r'CyInterface\(\)\.addMessage\([^,]+, False, [^,]+, [^,]+, None, '
                      r'InterfaceMessageTypes\.MESSAGE_TYPE_INFO, [^,]+, [^,]+, [^,]+, [^,]+, (True|False), (True|False)\)'),
       'getText': ('CyTranslator', r'getText\("TXT_KEY_AUTOLOG_DECLARES_WAR", \(zsCiv1, zsCiv2\)\)')}
ENUMS = [('InterfaceMessageTypes', 'MESSAGE_TYPE_MAJOR_EVENT'), ('InterfaceMessageTypes', 'MESSAGE_TYPE_INFO'),
         ('ReplayMessageTypes', 'REPLAY_MESSAGE_MAJOR_EVENT')]
STRUCT = [('EventTriggeredData', 'ePlayer'), ('EventTriggeredData', 'eTrigger')]
PACK = {'_bonusTerrains': 'HzTapestry', '_target': 'HzTapestry', '_ranges': 'HzTapestry', '_newMapBonuses': 'HzTapestry',
        '_missing': 'HzTapestry', '_cityPlots': 'HzFirmament', '_lodes': 'HzFirmament', '_missingLodes': 'HzFirmament',
        'sdGetGlobal': 'SdToolKit', 'sdSetGlobal': 'SdToolKit'}
# review LG: bindings of OUR engine patches that the working tree HZ/engine/c2c/Sources does not carry (round 10's
# layers, rebuilt8 and every later build): the binding in the patch script AND its name in the installed DLL. HzGrandeur
# looks such a call up with hasattr first, so an engine without it falls back to getImprovementType.
PATCHED = {'hasAnyImprovement': (os.path.join(HZ, 'content', 'r10', 'engine', 'apply_patches8core1.py'),
                                 r'\.def\("hasAnyImprovement", &CyPlot::hasAnyImprovement')}
DLL = os.path.join(MOD, 'Assets', 'CvGameCoreDLL.dll')
PLAIN = set('get keys values items append remove pop sort write split join startswith getText print_exc exc_info'.split()) | \
    set(['addMessage'])
OUT = []
FAIL = []


def say(s):
    OUT.append(s)


def defs():
    """{name: [(file, line, class, signature text)]} of the compiled bindings."""
    out = {}
    for f in COMPILED:
        for i, line in enumerate(open(os.path.join(SRC, f), encoding='latin-1'), 1):
            for m in re.finditer(r'\.def\("(\w+)",\s*&(\w+)::(\w+)\s*(?:,\s*(.*))?', line):
                out.setdefault(m.group(1), []).append((f, i, m.group(2), (m.group(4) or '').strip()[:90]))
    return out


def find_line(path, pattern):
    for i, line in enumerate(open(path, encoding='latin-1'), 1):
        if re.search(pattern, line):
            return i, line.strip()
    return None, None


def main():
    src = open(MODULE, encoding='latin-1').read()
    code = re.sub(r'(?m)^\s*#.*$', '', src)
    code = re.sub(r'"""(?:.|\n)*?"""', '', code)
    called = sorted(set(re.findall(r'\.(\w+)\(', code)))
    D = defs()
    # the CyGame block that IS compiled
    n, l = find_line(os.path.join(SRC, 'CvDLLPython.cpp'), r'^\s*CyGamePythonInterface\(\);')
    n2, l2 = find_line(os.path.join(SRC, 'CyGameInterface.cpp'), r'^void CyGamePythonInterface\(\)')
    say('CyGame bindings: CvDLLPython.cpp:%s "%s" -> CyGameInterface.cpp:%s "%s"' % (n, l, n2, l2))
    say('')
    say('%d method names called in HzGrandeur.py' % len(called))
    for name in called:
        if name in CALLS:
            hits = [h for h in D.get(name, []) if h[2] in CALLS[name]]
            if not hits:
                FAIL.append(name)
                say('FAIL  %-32s no compiled binding on %s' % (name, '/'.join(CALLS[name])))
                continue
            for f, i, cls, sig in hits:
                say('OK    %-32s %s:%d  %s::%s  %s' % (name, f, i, cls, name, sig))
        elif name in PACK:
            mod = PACK[name]
            p = os.path.join(PY, 'Contrib', mod + '.py')
            i, line = find_line(p, r'^def %s\(' % name)
            if i is None:
                FAIL.append(name)
                say('FAIL  %-32s not defined in the installed %s.py' % (name, mod))
            else:
                say('OK    %-32s Contrib/%s.py:%d  %s   (pack Python, installed)' % (name, mod, i, line))
        elif name in EXE:
            cls, pat = EXE[name]
            hit = None
            for root, dirs, files in os.walk(PY):
                for f in sorted(files):
                    if f.endswith('.py'):
                        i, line = find_line(os.path.join(root, f), pat)
                        if i is not None:
                            hit = (os.path.relpath(os.path.join(root, f), PY), i, line)
                            break
                if hit:
                    break
            if hit is None:
                FAIL.append(name)
                say('FAIL  %-32s exe class %s: no use with these arguments in the installed Python' % (name, cls))
            else:
                say('OK    %-32s exe class %s - used the same way in Assets/Python/%s:%d' % (name, cls, hit[0], hit[1]))
        elif name in PATCHED:
            p, pat = PATCHED[name]
            i, line = find_line(p, pat)
            inDll = os.path.isfile(DLL) and name.encode('ascii') in open(DLL, 'rb').read()
            if i is None or not inDll:
                FAIL.append(name)
                say('FAIL  %-32s patch binding %s, name in the installed DLL %s' % (name, i and 'found' or 'MISSING',
                                                                                    inDll))
            else:
                say('OK    %-32s %s:%d (CyPlot, our engine patch) + name in the installed CvGameCoreDLL.dll' % (
                    name, os.path.relpath(p, HZ), i))
        elif name in PLAIN:
            say('ok    %-32s Python\'s own (list / dict / str / sys / traceback)' % name)
        else:
            FAIL.append(name)
            say('FAIL  %-32s unknown: not in this checker\'s table' % name)
    say('')
    enum_src = os.path.join(SRC, 'CvPythonEnumLoader.cpp')
    for enum, value in ENUMS:
        i, line = find_line(enum_src, r'\.value\("%s"' % value)
        j, l2 = find_line(enum_src, r'enum_<%s>\("%s"\)' % (enum, enum))
        if i is None or j is None:
            FAIL.append(value)
            say('FAIL  %s.%s not in CvPythonEnumLoader.cpp' % (enum, value))
        else:
            say('OK    %s.%s  CvPythonEnumLoader.cpp:%d (enum declared at line %d)' % (enum, value, i, j))
    st_src = os.path.join(SRC, 'CyStructsInterface1.cpp')
    for cls, field in STRUCT:
        i, line = find_line(st_src, r'def_read\w*\("%s"' % field)
        if i is None:
            FAIL.append(field)
            say('FAIL  %s.%s not bound' % (cls, field))
        else:
            say('OK    %s.%s  CyStructsInterface1.cpp:%d  %s' % (cls, field, i, line[:80]))
    say('')
    say('RESULT: %d method names, %d enum values, %d struct fields checked; %d FAIL' % (len(called), len(ENUMS),
                                                                                       len(STRUCT), len(FAIL)))
    text = '\n'.join(OUT) + '\n'
    open(os.path.join(HERE, 'bindings_lg.txt'), 'w', encoding='utf-8').write(text)
    sys.stdout.write(text)
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main())
