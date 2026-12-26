# -*- coding: utf-8 -*-
"""verify_da.py - the rules of batch DA (round 8 "Crescendo"). Read-only. Exit code 1 when an ERROR is found.

ERROR = must be fixed before the batch can be installed; BLOCKER = the batch must not be assembled yet (another
batch it depends on is not staged); WARN = look at it.
"""
import os, re, sys, glob
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DA))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
STAGING = os.path.join(HZ, 'staging')
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
PY = os.path.join(DA, 'Python')
sys.path.insert(0, os.path.join(PY, 'Contrib'))
sys.dont_write_bytecode = True  # no __pycache__ inside Python\Contrib (the installer copies that folder)
import HzCrescendoData as D

OUT = []
COUNT = {'ERROR': 0, 'BLOCKER': 0, 'WARN': 0}


def rep(kind, msg):
    if kind in COUNT:
        COUNT[kind] += 1
    OUT.append('%-7s %s' % (kind, msg))


def ok(msg):
    OUT.append('ok      ' + msg)


def parse(path):
    root = ET.parse(path).getroot()
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def txt(el, name, default=None):
    c = el.find(name)
    if c is None or c.text is None:
        return default
    return c.text.strip()


VIC = os.path.join(DA, 'Modules', 'Horizons', 'Horizons_DA_CIV4VictoryInfo.xml')
TRIG = os.path.join(DA, 'Modules', 'Horizons', 'Horizons_DA_CIV4EventTriggerInfos.xml')
EVT = os.path.join(DA, 'Modules', 'Horizons', 'Horizons_DA_CIV4EventInfos.xml')
TEXT = os.path.join(DA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DA_CIV4GameText.xml')
HZPY = os.path.join(PY, 'Contrib', 'HzCrescendo.py')
DATAPY = os.path.join(PY, 'Contrib', 'HzCrescendoData.py')
WRAP = os.path.join(PY, 'wrappers_DA.py')


# ------------------------------------------------------------------------------------------- 1. the victories
def check_victories():
    root = parse(VIC)
    vs = list(root.iter('VictoryInfo'))
    types = [txt(v, 'Type') for v in vs]
    if types != list(D.VICTORIES):
        rep('ERROR', 'victory order %s differs from the fixed order %s' % (types, list(D.VICTORIES)))
    else:
        ok('four victories in the fixed order: %s' % ', '.join(types))
    allowed = {'Type', 'Description', 'Civilopedia'}
    for v in vs:
        t = txt(v, 'Type')
        tags = [c.tag for c in v]
        extra = [x for x in tags if x not in allowed]
        if t == 'VICTORY_HZ_CHRONICLE':
            want = ['CityCulture', 'iNumCultureCities']
            if extra != want:
                rep('ERROR', '%s: conditions %s, expected %s' % (t, extra, want))
            elif txt(v, 'CityCulture') != D.CULTURE_LEVEL or txt(v, 'iNumCultureCities') != '3':
                rep('ERROR', '%s: CityCulture %s x %s, expected %s x 3' % (t, txt(v, 'CityCulture'),
                                                                          txt(v, 'iNumCultureCities'), D.CULTURE_LEVEL))
            else:
                ok('%s: native condition 3 cities at %s (the live Cultural victory\'s level)' % (t, D.CULTURE_LEVEL))
        elif extra:
            rep('ERROR', '%s: unexpected tags %s (no delay, movie, diplo vote, total victory)' % (t, extra))
    # other victory files: one sorting before ours would shift the switches of every later victory in old saves
    others = []
    for base in (os.path.join(ASSETS, 'Modules'), STAGING):
        for p in glob.glob(os.path.join(base, '**', '*.xml'), recursive=True):
            b = os.path.basename(p)
            if b.lower().endswith('_civ4victoryinfo.xml') and os.path.abspath(p) != os.path.abspath(VIC):
                others.append(os.path.relpath(p, MOD))
    if others:
        for o in others:
            rep('ERROR', 'another module victory file exists: %s (append-only rule, PYTHON_SPEC 1)' % o)
    else:
        ok('no other module victory file (live or staged)')


# ------------------------------------------------------------------------------------------- 2. the carriers
def building_files():
    files = glob.glob(os.path.join(ASSETS, 'Modules', '**', '*CIV4BuildingInfos.xml'), recursive=True)
    files += glob.glob(os.path.join(ASSETS, 'XML', 'Buildings', '*CIV4BuildingInfos.xml'))
    files += glob.glob(os.path.join(STAGING, '*', 'Modules', '**', '*CIV4BuildingInfos.xml'), recursive=True)
    return files


def check_carriers():
    carriers = dict((v, []) for v in D.VICTORIES)
    markers = dict((m[0], None) for m in D.MARKERS)
    prereq = []
    for path in building_files():
        raw = open(path, encoding='utf-8', errors='replace').read()
        if 'VICTORY_HZ_' not in raw and 'BUILDING_HZ_' not in raw:
            continue
        try:
            root = parse(path)
        except ET.ParseError as e:
            rep('WARN', 'cannot parse %s: %s' % (os.path.relpath(path, MOD), e))
            continue
        for b in root.iter('BuildingInfo'):
            t = txt(b, 'Type')
            vp = txt(b, 'VictoryPrereq')
            if vp in D.VICTORIES:
                prereq.append((t, vp))
            for th in b.iter('VictoryThreshold'):
                v = txt(th, 'VictoryType')
                if v in carriers:
                    carriers[v].append((t, txt(th, 'iThreshold'), os.path.relpath(path, HZ)))
            if t in markers:
                markers[t] = (b, os.path.relpath(path, HZ))
    for v in D.VICTORIES:
        if not carriers[v]:
            rep('BLOCKER', '%s has no building threshold anywhere (live or staged): it would be won by every team at '
                'once - do not assemble batch DA before the destiny batches' % v)
        else:
            ok('%s carried by %d buildings: %s' % (v, len(carriers[v]), ', '.join(c[0] for c in carriers[v])))
            for t, n, where in carriers[v]:
                if n != '1':
                    rep('ERROR', '%s: threshold %s for %s, the design says 1' % (t, n, v))
    for t, v in prereq:
        rep('ERROR', '%s has VictoryPrereq %s (guide 5.1: no VictoryPrereq on any building)' % (t, v))
    victory_of = {}
    for key, vic, stations in D.DESTINIES:
        for num, t, kind in stations:
            victory_of[t] = vic
    for m, hit in markers.items():
        if hit is None:
            OUT.append('pending marker %s (its destiny batch is not staged)' % m)
            continue
        b, where = hit
        probs = []
        if txt(b, 'iCost') != '-1':
            probs.append('iCost %s' % txt(b, 'iCost'))
        if txt(b, 'bNeverCapture') != '1':
            probs.append('bNeverCapture %s' % txt(b, 'bNeverCapture'))
        if txt(b, 'PrereqTech') not in (None, 'NONE'):
            probs.append('PrereqTech %s' % txt(b, 'PrereqTech'))
        ths = [(txt(th, 'VictoryType'), txt(th, 'iThreshold')) for th in b.iter('VictoryThreshold')]
        if (victory_of.get(m), '1') not in ths:
            probs.append('no threshold 1 for %s' % victory_of.get(m))
        if probs:
            rep('ERROR', 'marker %s (%s): %s' % (m, where, '; '.join(probs)))
        else:
            ok('marker %s: iCost -1, bNeverCapture, no technology, threshold for %s' % (m, victory_of.get(m)))


# ------------------------------------------------------------------------------------------- 3. events, wrappers
def defs(path):
    return re.findall(r'^def (\w+)\(', open(path, encoding='utf-8').read(), re.M)


def check_xml_python_names():
    wraps = set(defs(WRAP))
    used = []
    files = [TRIG, EVT] + glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*CIV4Event*Infos.xml'))
    for p in files:
        for m in re.finditer(r'<(PythonCanDo|PythonCallback|PythonHelp|PythonCanDoCity|PythonExpireCheck)>'
                             r'\s*(hz(?:Crescendo|Filter)\w*)\s*<', open(p, encoding='utf-8', errors='replace').read()):
            used.append((m.group(2), os.path.relpath(p, HZ)))
    bad = [(n, p) for n, p in used if n not in wraps]
    for n, p in bad:
        rep('ERROR', '%s names %s, which wrappers_DA.py does not define' % (p, n))
    ok('Python names used by staged event XML: %d, all defined in wrappers_DA.py: %s'
       % (len(used), not bad))
    t = parse(TRIG)
    for tr in t.iter('EventTriggerInfo'):
        typ = txt(tr, 'Type')
        if txt(tr, 'iWeight') != '-1':
            rep('ERROR', '%s: iWeight %s, expected -1' % (typ, txt(tr, 'iWeight')))
        want = {D.PULSE_TRIGGER: '0', D.BOOKS_TRIGGER: '0'}.get(typ)
        if want is not None and txt(tr, 'bRecurring') != want:
            rep('ERROR', '%s: bRecurring %s, expected %s' % (typ, txt(tr, 'bRecurring'), want))
    evs = set(txt(e, 'Type') for e in parse(EVT).iter('EventInfo'))
    for tr in t.iter('EventTriggerInfo'):
        for e in tr.iter('Event'):
            if e.text.strip() not in evs:
                rep('ERROR', '%s: event %s not defined' % (txt(tr, 'Type'), e.text.strip()))
    ok('triggers: iWeight -1, not recurring (the pulse never fires, so it stays possible); every event defined')


# ------------------------------------------------------------------------------------------- 4. texts
def check_texts():
    root = parse(TEXT)
    keys = {}
    for t in root.iter('TEXT'):
        k = txt(t, 'Tag')
        v = t.find('English').text or ''
        if k in keys:
            rep('ERROR', 'text %s defined twice' % k)
        keys[k] = v
        if any(ord(c) > 127 for c in v):
            rep('ERROR', 'text %s is not ASCII' % k)
        rest = re.sub(r'%[sd]\d', '', v)
        if '%' in rest:
            rep('ERROR', 'text %s has a raw percent sign' % k)
        if re.search(r'[<>]', v):
            rep('ERROR', 'text %s has a raw < or >' % k)
    need = set()
    for p in (VIC, TRIG, EVT):
        need |= set(re.findall(r'>(TXT_KEY_\w+)<', open(p, encoding='utf-8').read()))
    need |= set(re.findall(r'"(TXT_KEY_\w+)"', open(HZPY, encoding='utf-8').read()))
    missing = sorted(k for k in need if k not in keys)
    for k in missing:
        rep('ERROR', 'text key %s is used but not defined' % k)
    ok('texts: %d keys, %d used by the XML and the Python, all defined, ASCII, no raw percent' % (len(keys), len(need)))


# ------------------------------------------------------------------------------------------- 5. the Python
PY_BUILTIN_METHODS = {
    'append', 'get', 'keys', 'sort', 'write', 'startswith', 'pop', 'isdigit', 'join', 'extend', 'items', 'clear',
    'print_exc', 'perf_counter', 'clock', 'getText', 'addMessage', 'sdGetGlobal', 'sdSetGlobal', '_storyEra',
}
BINDING_FILES = ('CvPythonCityLoader.cpp', 'CvPythonPlayerLoader.cpp', 'CvPythonPlotLoader.cpp',
                 'CvPythonGlobalContextLoader.cpp', 'CyGameInterface.cpp', 'CyTeamInterface.cpp', 'CyMapInterface.cpp',
                 'CyInfoInterface1.cpp', 'CyInfoInterface2.cpp', 'CyInfoInterface3.cpp', 'CyInfoInterface4.cpp',
                 'CyGlobalContextInterface1.cpp', 'CyGlobalContextInterface2.cpp', 'CyGlobalContextInterface3.cpp',
                 'CyGlobalContextInterface4.cpp')


def code_only(text):
    """The source with docstrings and comments blanked (same line numbers)."""
    text = re.sub(r'"""(.*?)"""', lambda m: '"""' + re.sub(r'[^\n]', ' ', m.group(1)) + '"""', text, flags=re.S)
    text = re.sub(r'^[ \t]*#[^\n]*$', '', text, flags=re.M)
    return re.sub(r'#[^\n"]*$', '', text, flags=re.M)


def check_python():
    src = code_only(open(HZPY, encoding='utf-8').read())
    n0 = COUNT['ERROR']
    # Python 2.4 screen (the real proof is the python24.dll run of the harness)
    for pat, what in ((r'\bwith\s+\w.*:\s*$', '"with" statement'), (r'\bany\(|\ball\(', 'any() / all()'),
                      (r'\.format\(', 'str.format'), (r'^\s*print\(', 'print()'), (r'=\s*[^#\n]*\bif\b[^#\n]*\belse\b',
                                                                                    'conditional expression'),
                      (r'except\s+\w+\s+as\s+', 'except ... as')):
        for m in re.finditer(pat, src, re.M):
            line = src[:m.start()].count('\n') + 1
            rep('ERROR', 'HzCrescendo.py line %d: %s (Python 2.4)' % (line, what))
    if COUNT['ERROR'] == n0:
        ok('HzCrescendo.py: no Python 2.5+ constructs found by the screen (comments and docstrings ignored)')
    # engine method names: every .name( called must be bound in the compiled sources or be plain Python
    bound = set()
    for f in os.listdir(SRC):
        if f.startswith(('Cy', 'CvPython')) and f.endswith('.cpp'):
            bound |= set(re.findall(r'\.def\("(\w+)"', open(os.path.join(SRC, f), encoding='latin-1').read()))
    called = set(re.findall(r'\.(\w+)\(', src))
    # the name tables call the info getters by name (getattr)
    called |= set(re.findall(r'\("(getNum\w+Infos)", "(?:get\w+Info)"\)', src))
    called |= set(re.findall(r'\("getNum\w+Infos", "(get\w+Info)"\)', src))
    called -= {'D', 'HzCrescendo'}
    unknown = sorted(n for n in called if n not in bound and n not in PY_BUILTIN_METHODS)
    for n in unknown:
        rep('ERROR', 'HzCrescendo.py calls .%s(), which no compiled binding defines' % n)
    ok('HzCrescendo.py: %d method names called, all bound in the engine source or plain Python' % len(called))
    if re.search(r'\.isNone\(\)', src):
        rep('ERROR', 'HzCrescendo.py calls isNone() - CyCity has no isNone binding in this build')
    if 'setScriptData' in src:
        rep('ERROR', 'HzCrescendo.py uses setScriptData (BugData owns the game script data)')
    if re.search(r'getInfoTypeForString\("(?!COLOR_)', src):
        rep('ERROR', 'HzCrescendo.py asks getInfoTypeForString for a Type (use the name tables)')
    if 'getSorenRandNum' in src or 'import time' in src.replace('try:\n\t\timport time', ''):
        rep('WARN', 'HzCrescendo.py draws random numbers or reads the clock - check it')


# ------------------------------------------------------------------------------------------- 6. the tables
def check_tables():
    stations = set()
    for key, vic, rows in D.DESTINIES:
        for num, t, kind in rows:
            stations.add(t)
    for m, rule, gate, often in D.MARKERS:
        if m not in stations:
            rep('ERROR', 'marker %s is not a station' % m)
        if gate and gate not in stations:
            rep('ERROR', 'gate %s of %s is not a station' % (gate, m))
    if [d[1] for d in D.DESTINIES] != list(D.VICTORIES):
        rep('ERROR', 'DESTINIES order differs from VICTORIES')
    eras = [e for e, g in D.ERA_GATEWAYS]
    last = -1
    for row in D.FILTERS:
        if row[1] not in eras:
            rep('ERROR', 'filter %d: era %s has no gateway' % (row[0], row[1]))
            continue
        if eras.index(row[1]) < last:
            rep('ERROR', 'filter %d: era earlier than the filter before it (the pacing needs era order)' % row[0])
        last = eras.index(row[1])
    caps = len(D.CAPSTONES_R7) + len(D.CAPSTONES_R8)
    if caps != 39:
        rep('ERROR', 'capstones: %d, expected 39' % caps)
    ok('tables: %d stations, %d markers, %d capstones, %d halls, %d terraformed wonders, %d Martian terrains, '
       '%d filters, %d Charter votes, %d round-8 technologies' % (len(stations), len(D.MARKERS), caps,
                                                                 len(D.DEPARTURE_HALLS), len(D.TERRAFORMED_WONDERS),
                                                                 len(D.MARS_TERRAINS), len(D.FILTERS),
                                                                 len(D.CHARTER_VOTES), len(D.R8_TECHS)))
    if len(D.DEPARTURE_HALLS) < 12:
        rep('BLOCKER', 'Departure Halls: %d of 12 (batch DV not staged)' % len(D.DEPARTURE_HALLS))
    if not D.SECRETARY_VOTE or len(D.CHARTER_VOTES) != 6:
        rep('BLOCKER', 'Sol Assembly votes from batch DC: secretary %s, Charter %d of 6' % (D.SECRETARY_VOTE,
                                                                                         len(D.CHARTER_VOTES)))
    if not D.FILTERS:
        rep('BLOCKER', 'Great Filters table empty (batch DF not staged)')


def check_patches():
    """Each patch description: anchors occur exactly once in the live file (or, if the live file was patched
    already, its pre-horizons backup), and every block is fenced."""
    for md, live in (('patch_victory_screen_DA.md', os.path.join(ASSETS, 'Python', 'Screens', 'CvVictoryScreen.py')),
                     ('patch_hztapestry_DA.md', os.path.join(ASSETS, 'Python', 'Contrib', 'HzTapestry.py'))):
        parts = open(os.path.join(PY, md), encoding='utf-8').read().split('```')
        blocks = []
        for k in range(1, len(parts), 2):
            nl = parts[k].find('\n')
            kind = parts[k][:nl].strip()
            if kind in ('anchor', 'insert-before', 'insert-after'):
                blocks.append((kind, parts[k][nl + 1:]))
        src = live
        if os.path.exists(live + '.pre-horizons.bak'):
            src = live + '.pre-horizons.bak'
        text = open(src, encoding='latin-1').read().replace('\r\n', '\n')
        bad = 0
        for k in range(0, len(blocks), 2):
            anchor = blocks[k][1]
            ins = blocks[k + 1][1]
            if blocks[k][0] != 'anchor' or text.count(anchor) != 1:
                rep('ERROR', '%s: anchor %r occurs %d times in %s' % (md, anchor[:50], text.count(anchor),
                                                                    os.path.relpath(src, MOD)))
                bad += 1
            if '# horizons-crescendo begin' not in ins or '# horizons-crescendo end' not in ins:
                rep('ERROR', '%s: an inserted block is not fenced' % md)
                bad += 1
        if not bad:
            ok('%s: %d insertions, every anchor unique in %s, every block fenced' % (md, len(blocks) // 2,
                                                                                 os.path.relpath(src, MOD)))


def main():
    for f in (check_victories, check_carriers, check_xml_python_names, check_texts, check_python, check_tables,
              check_patches):
        try:
            f()
        except Exception as e:
            rep('ERROR', '%s crashed: %r' % (f.__name__, e))
    try:
        # the wrapper shape check (separate: it imports nothing from the game)
        wtext = open(WRAP, encoding='utf-8').read()
        hz = set(defs(HZPY))
        n = 0
        for name, target in re.findall(r'^def (\w+)\(argsList\):\n\ttry:\n\t\timport HzCrescendo\n\t\t(?:return )?'
                                       r'HzCrescendo\.(\w+)\(argsList\)', wtext, re.M):
            n += 1
            if target not in hz:
                rep('ERROR', 'wrapper %s calls HzCrescendo.%s, which does not exist' % (name, target))
        if n != len(re.findall(r'^def ', wtext, re.M)):
            rep('ERROR', 'wrappers_DA.py: %d of %d wrappers have the standard shape' % (n, len(re.findall(r'^def ', wtext, re.M))))
        else:
            ok('wrappers_DA.py: %d wrappers, each calls an existing HzCrescendo function' % n)
    except Exception as e:
        rep('ERROR', 'wrapper check crashed: %r' % e)
    OUT.append('')
    OUT.append('verify_da: %d ERROR, %d BLOCKER, %d WARN' % (COUNT['ERROR'], COUNT['BLOCKER'], COUNT['WARN']))
    text = '\n'.join(OUT) + '\n'
    open(os.path.join(HERE, 'verify_da.log'), 'w', encoding='utf-8').write(text)
    sys.stdout.write(text)
    return COUNT['ERROR']


if __name__ == '__main__':
    sys.exit(main() and 1 or 0)
