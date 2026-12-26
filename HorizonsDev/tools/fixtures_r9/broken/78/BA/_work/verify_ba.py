# -*- coding: utf-8 -*-
"""Checker of batch BA (round 9 "Firmament", the Lodes survey). Read-only towards the game: everything that patches
runs on a scratch copy in the system temp folder, which is deleted afterwards.

    python -B staging/BA/_work/verify_ba.py

 1. XML: the trigger and its two events carry exactly round 7's Prospectors flags (bGlobal, bRecurring 0, iWeight -1,
    iPercentGamesActive 100, PythonCanDo; events bGlobal, choice 1 callback + canDo + help, choice 2 help only);
    the picture path matches art_BA.tsv.
 2. Names: the Types and text keys are new (live Assets XML and every other staged batch), every key the XML and the
    Python use is defined, texts ASCII, no percent sign except the engine's %d1 / %s1 placeholders, no raw < > &.
 3. Hooks: the four functions named in the XML are exactly the defs of wrappers_BA.py, none exists in the live
    CvRandomEventInterface.py.
 4. LODES in HzFirmament.py = the Types of batch BR's bonus file, in file order, all map resources of class MISC.
 5. Python: a Python 2.4 screen (the proof is the python24.dll run of py_check/test_ba.py), every engine method
    called is bound in the engine source (engine/c2c/Sources Cy*.cpp / CvPython*.cpp .def(...)).
 6. The HzTapestry patch: each anchor exactly once in round 7's staged file, in the installed (DA-patched) file and in
    the staged file after DA's patch; it touches no DA insertion.
 7. Install sandbox: the mod's Python as integrate's scratch copy makes it (originals from *.pre-horizons.bak, pack
    files taken out, then the pack files copied in), the core-patch scripts run in integrate.BATCHES order AY, TX, DA,
    BA - twice: the second pass changes no byte, every check says "applied"; the wrapper order is DA, BA, TX, AY; the
    hooks BA adds are exactly the four; HzTapestry.py after the install = the gather-side patch_text chain (TX staged
    copy + DA + BA); revert BA = the state before BA, byte for byte; a scratch without HzTapestry.py ("absent") is
    fine; a second BA apply after DA re-applies keeps everything "applied".
 8. py_check/out_py24.txt and out_py3.txt exist and end "RESULT: 0 checks failed" (the offline test was run).
"""
import os, re, shutil, subprocess, sys, tempfile, hashlib
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
BA = os.path.dirname(HERE)
STAGING = os.path.dirname(BA)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
HZPY = os.path.join(BA, 'Python', 'Contrib', 'HzFirmament.py')
WRAP = os.path.join(BA, 'Python', 'wrappers_BA.py')
MD = os.path.join(BA, 'Python', 'patch_hztapestry_BA.md')
TRIG = os.path.join(BA, 'Modules', 'Horizons', 'Horizons_BA_CIV4EventTriggerInfos.xml')
EVT = os.path.join(BA, 'Modules', 'Horizons', 'Horizons_BA_CIV4EventInfos.xml')
TXT = os.path.join(BA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BA_CIV4GameText.xml')
ART = os.path.join(BA, 'art_BA.tsv')
BR_BONUS = os.path.join(STAGING, 'BR', 'Modules', 'Horizons', 'Horizons_BR_CIV4BonusInfos.xml')
TX_TAP = os.path.join(STAGING, 'TX', 'Python', 'Contrib', 'HzTapestry.py')
LIVE_TAP = os.path.join(ASSETS, 'Python', 'Contrib', 'HzTapestry.py')
LIVE_REI = os.path.join(ASSETS, 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
DA_SCRIPT = os.path.join(HZ, 'tools', 'apply_core_patch_da.py')
TX_SCRIPT = os.path.join(STAGING, 'TX', '_work', 'apply_core_patch_tx.py')
AY_SCRIPT = os.path.join(STAGING, 'AY', '_work', 'apply_core_patch_ay.py')
BA_SCRIPT = os.path.join(HERE, 'apply_core_patch_ba.py')
PACK = {'Python/Contrib/HzAtlas.py': os.path.join(STAGING, 'AY', 'Python', 'Contrib', 'HzAtlas.py'),
        'Python/Contrib/HzTapestry.py': None,           # written by TX's script
        'Python/Contrib/HzCrescendo.py': os.path.join(STAGING, 'DA', 'Python', 'Contrib', 'HzCrescendo.py'),
        'Python/Contrib/HzCrescendoData.py': os.path.join(STAGING, 'DA', 'Python', 'Contrib', 'HzCrescendoData.py'),
        'Python/Contrib/HzFirmament.py': HZPY}
REI_REL = os.path.join('Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
TAP_REL = os.path.join('Assets', 'Python', 'Contrib', 'HzTapestry.py')
HOOKS = ['hzFirmamentCanSurvey', 'hzFirmamentCanSend', 'hzFirmamentDoSurvey', 'hzFirmamentSurveyHelp']

COUNT = {'ERROR': 0, 'OK': 0}


def rep(level, msg):
    COUNT[level] = COUNT.get(level, 0) + 1
    print('%-5s %s' % (level, msg))


def ok(msg):
    rep('OK', msg)


def blank_comments(text):
    return re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)


def local(tag):
    return tag.split('}', 1)[-1]


def kids(el):
    return dict((local(c.tag), (c.text or '').strip()) for c in el)


def parse(path):
    return ET.fromstring(blank_comments(open(path, encoding='utf-8').read()))


def entries(path, name):
    return [e for e in parse(path).iter() if local(e.tag) == name]


# ------------------------------------------------------------------------------------------------ 1. the XML
def check_xml():
    n0 = COUNT['ERROR']
    trig = entries(TRIG, 'EventTriggerInfo')
    evs = entries(EVT, 'EventInfo')
    if len(trig) != 1 or len(evs) != 2:
        rep('ERROR', 'want 1 trigger and 2 events, have %d and %d' % (len(trig), len(evs)))
        return
    t = kids(trig[0])
    want = {'Type': 'EVENTTRIGGER_HZ_LODES_SURVEY', 'iPercentGamesActive': '100', 'iWeight': '-1', 'bRecurring': '0',
            'bGlobal': '1', 'bShowPlot': '0', 'PythonCanDo': HOOKS[0]}
    for k, v in want.items():
        if t.get(k) != v:
            rep('ERROR', 'trigger %s = %r, want %r' % (k, t.get(k), v))
    names = [e.text.strip() for e in trig[0].iter() if local(e.tag) == 'Event']
    if names != ['EVENT_HZ_LODES_SURVEY_1', 'EVENT_HZ_LODES_SURVEY_2']:
        rep('ERROR', 'trigger events %s' % names)
    extra = set(t) - set(want) - {'TriggerTexts', 'EventArt', 'Events'}
    if extra:
        rep('ERROR', 'trigger carries further conditions %s (round 7\'s has none)' % sorted(extra))
    # round 7's trigger for comparison (the same flags)
    tx = [e for e in entries(os.path.join(STAGING, 'TX', 'Modules', 'Horizons', 'Horizons_TX_CIV4EventTriggerInfos.xml'),
                             'EventTriggerInfo') if kids(e).get('Type') == 'EVENTTRIGGER_HZ_PROSPECTORS'][0]
    k7 = kids(tx)
    for k in ('iPercentGamesActive', 'iWeight', 'bRecurring', 'bGlobal', 'bShowPlot'):
        if k7.get(k) != t.get(k):
            rep('ERROR', 'flag %s differs from round 7\'s Prospectors (%r against %r)' % (k, t.get(k), k7.get(k)))
    e1, e2 = kids(evs[0]), kids(evs[1])
    for k, v in (('Type', 'EVENT_HZ_LODES_SURVEY_1'), ('bGlobal', '1'), ('PythonCallback', HOOKS[2]),
                 ('PythonCanDo', HOOKS[1]), ('PythonHelp', HOOKS[3]), ('Description', 'TXT_KEY_EVENT_HZ_LODES_SURVEY_1')):
        if e1.get(k) != v:
            rep('ERROR', 'choice 1 %s = %r, want %r' % (k, e1.get(k), v))
    for k, v in (('Type', 'EVENT_HZ_LODES_SURVEY_2'), ('bGlobal', '1'), ('PythonHelp', HOOKS[3]),
                 ('Description', 'TXT_KEY_EVENT_HZ_LODES_SURVEY_2')):
        if e2.get(k) != v:
            rep('ERROR', 'choice 2 %s = %r, want %r' % (k, e2.get(k), v))
    for k in ('PythonCanDo', 'PythonCallback', 'iGold', 'Tech', 'iTechPercent', 'iCulture', 'iPopulationChange'):
        if k in e2:
            rep('ERROR', 'choice 2 must have no condition, cost or effect: it has %s' % k)
    art = t.get('EventArt', '')
    rows = [l.split('\t') for l in open(ART, encoding='utf-8').read().splitlines()]
    if rows[0] != ['id', 'kind', 'subject', 'brief'] or len(rows) != 2 or rows[1][1] != 'event':
        rep('ERROR', 'art_BA.tsv: want the header and ONE event row')
    elif art != 'Art/Event_Images/Horizons/%s.dds' % rows[1][0]:
        rep('ERROR', 'EventArt %s does not match the art id %s' % (art, rows[1][0]))
    if COUNT['ERROR'] == n0:
        ok('XML: trigger EVENTTRIGGER_HZ_LODES_SURVEY with round 7\'s flags (global, once, iWeight -1), choice 1 '
           'callback / canDo / help, choice 2 help only; picture %s requested in art_BA.tsv' % art)


# ------------------------------------------------------------------------------------------------ 2. names and texts
def xml_files(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('_work', '__pycache__')]
        for f in files:
            if f.lower().endswith('.xml'):
                yield os.path.join(base, f)


def check_names():
    n0 = COUNT['ERROR']
    texts = {}
    for e in parse(TXT).iter():
        if local(e.tag) == 'TEXT':
            k = kids(e)
            texts[k['Tag']] = k.get('English', '')
    ours_types = ['EVENTTRIGGER_HZ_LODES_SURVEY', 'EVENT_HZ_LODES_SURVEY_1', 'EVENT_HZ_LODES_SURVEY_2']
    ours = set(texts) | set(ours_types)
    # every key the XML and the Python use
    used = set(re.findall(r'TXT_KEY_[A-Z0-9_]+', open(TRIG, encoding='utf-8').read() + open(EVT, encoding='utf-8').read()))
    used |= set(re.findall(r'"(TXT_KEY_[A-Z0-9_]+)"', open(HZPY, encoding='utf-8').read()))
    for k in sorted(used - set(texts)):
        rep('ERROR', 'text key %s is used but not defined' % k)
    for k in sorted(set(texts) - used):
        rep('ERROR', 'text key %s is defined but never used' % k)
    for k, v in texts.items():
        if any(ord(ch) > 127 for ch in v):
            rep('ERROR', '%s: not ASCII' % k)
        if re.sub(r'%[ds][0-9]', '', v).count('%'):
            rep('ERROR', '%s: a percent sign beyond the engine placeholders' % k)
    raw = open(TXT, encoding='utf-8').read()
    for m in re.finditer(r'<English>(.*?)</English>', raw, re.S):
        if re.search(r'[<>]|&(?!amp;|lt;|gt;|#\d+;)', m.group(1)):
            rep('ERROR', 'raw < > or & in a text: %s' % m.group(1)[:50])
    # clashes: live XML (Assets) and every other staged batch
    hits = []
    pat = re.compile(r'<(?:Type|Tag)>(%s)</(?:Type|Tag)>' % '|'.join(re.escape(x) for x in sorted(ours)))
    roots = [os.path.join(ASSETS, 'XML'), os.path.join(ASSETS, 'Modules')]
    roots += [os.path.join(STAGING, b) for b in os.listdir(STAGING) if b != 'BA' and os.path.isdir(os.path.join(STAGING, b))]
    nfiles = 0
    for r in roots:
        for p in xml_files(r):
            nfiles += 1
            try:
                s = open(p, encoding='utf-8', errors='replace').read()
            except OSError:
                continue
            for m in pat.finditer(s):
                hits.append((m.group(1), p))
    for k, p in hits:
        rep('ERROR', '%s is already defined in %s' % (k, p))
    if COUNT['ERROR'] == n0:
        ok('names: %d text keys, all used and defined, ASCII, no stray percent sign; the 3 Types and the keys are new '
           '(%d XML files of the live game and the other staged batches searched)' % (len(texts), nfiles))


# ------------------------------------------------------------------------------------------------ 3. hooks
def check_hooks():
    n0 = COUNT['ERROR']
    defs = re.findall(r'(?m)^def (\w+)\(', open(WRAP, encoding='utf-8').read())
    xml = set(re.findall(r'<Python(?:CanDo|Callback|Help)>(\w+)<', open(TRIG, encoding='utf-8').read() +
                         open(EVT, encoding='utf-8').read()))
    if sorted(defs) != sorted(HOOKS) or xml != set(HOOKS):
        rep('ERROR', 'hooks: wrappers define %s, the XML names %s' % (defs, sorted(xml)))
    live = set(re.findall(r'(?m)^def (\w+)\(', open(LIVE_REI, encoding='latin-1').read()))
    for d in defs:
        if d in live:
            rep('ERROR', 'hook %s already exists in the live CvRandomEventInterface.py' % d)
    w = open(WRAP, encoding='utf-8').read()
    if not (w.startswith('# horizons-firmament begin') and w.rstrip('\n').endswith('# horizons-firmament end')):
        rep('ERROR', 'wrappers_BA.py is not one fenced block')
    if re.search(r'(?m)^# horizons-(?!firmament)', w):
        rep('ERROR', 'wrappers_BA.py holds a line starting "# horizons-" inside its fence')
    for d in defs:
        body = re.search(r'(?ms)^def %s\(argsList\):\n(.*?)(?=^def |^# horizons-firmament end)' % d, w).group(1)
        if 'try:' not in body or 'except:' not in body or 'import HzFirmament' not in body:
            rep('ERROR', '%s: not a guarded lazy wrapper' % d)
    if COUNT['ERROR'] == n0:
        ok('hooks: the XML names exactly the 4 wrappers of wrappers_BA.py, each a try / import / except wrapper, none '
           'in the live CvRandomEventInterface.py')


# ------------------------------------------------------------------------------------------------ 4. LODES
def check_lodes():
    n0 = COUNT['ERROR']
    br = [kids(e) for e in entries(BR_BONUS, 'BonusInfo')]
    types = [b['Type'] for b in br]
    m = re.search(r'LODES = \((.*?)\)', open(HZPY, encoding='utf-8').read(), re.S)
    lodes = re.findall(r'"(BONUS_\w+)"', m.group(1))
    if lodes != types:
        rep('ERROR', 'HzFirmament.LODES %s differs from BR %s - run gen_ba.py' % (lodes, types))
    for b in br:
        if b.get('BonusClassType') != 'BONUSCLASS_MISC':
            rep('ERROR', '%s: class %s - the first copy assumes no class range (MISC)' % (b['Type'], b.get('BonusClassType')))
        if int(b.get('iPlacementOrder', '-1')) < 0:
            rep('ERROR', '%s: not a map resource' % b['Type'])
        if b.get('iMinLatitude') or b.get('iMaxLatitude') or b.get('iGroupRange'):
            rep('ERROR', '%s: latitude or group limits (prospectors_BR.md 3.1 assumes none)' % b['Type'])
    if COUNT['ERROR'] == n0:
        ok('LODES: the 14 Types of batch BR in file order, all map resources of class MISC without latitude or '
           'cluster settings')


# ------------------------------------------------------------------------------------------------ 5. the Python
PY_BUILTIN_METHODS = {'append', 'get', 'keys', 'sort', 'write', 'startswith', 'pop', 'join', 'items', 'fromkeys',
                      'print_exc', 'perf_counter', 'clock', 'getText', 'sendMessage', 'firstCopy', 'canSurvey', 'canSend',
                      'doSurvey', 'getSurveyHelp', 'HzTapestry', 'HzFirmament', 'exc_info'}
ROUND7_FUNCS = {'_newMapBonuses', '_missing', '_scanFor', '_target', '_placeBonus', '_setBonus'}


def code_only(text):
    text = re.sub(r'"""(.*?)"""', lambda m: '"""' + re.sub(r'[^\n]', ' ', m.group(1)) + '"""', text, flags=re.S)
    text = re.sub(r'^[ \t]*#[^\n]*$', '', text, flags=re.M)
    return re.sub(r'#[^\n"]*$', '', text, flags=re.M)


def md_inserts():
    s = open(MD, encoding='utf-8').read().replace('\r\n', '\n')
    return re.findall(r'^```(anchor|insert-before|insert-after)[ \t]*\n(.*?)^```[ \t]*$', s, re.M | re.S)


def check_python():
    n0 = COUNT['ERROR']
    sources = [('HzFirmament.py', open(HZPY, encoding='utf-8').read()), ('wrappers_BA.py', open(WRAP, encoding='utf-8').read())]
    sources += [('patch insertion %d' % i, b) for i, (k, b) in enumerate(md_inserts()) if k != 'anchor']
    bound = set()
    for f in os.listdir(SRC):
        if f.startswith(('Cy', 'CvPython')) and f.endswith('.cpp'):
            bound |= set(re.findall(r'\.def\("(\w+)"', open(os.path.join(SRC, f), encoding='latin-1').read()))
    tap = set(re.findall(r'(?m)^def (\w+)\(', open(LIVE_TAP, encoding='latin-1').read()))
    called_all = set()
    for name, text in sources:
        src = code_only(text)
        for pat, what in ((r'\bwith\s+\w.*:\s*$', '"with" statement'), (r'\bany\(|\ball\(', 'any() / all()'),
                          (r'\.format\(', 'str.format'), (r'^\s*print\(', 'print()'),
                          (r'=\s*[^#\n]*\bif\b[^#\n]*\belse\b', 'conditional expression'),
                          (r'except\s+\w+\s+as\s+', 'except ... as'), (r'\bnonlocal\b|\byield\b', 'nonlocal / yield'),
                          (r'try:(?:(?!\n\S).)*?\n\s*except[^\n]*\n(?:(?!\n\S).)*?\n\s*finally:', 'try / except / finally')):
            for m in re.finditer(pat, src, re.M | re.S):
                rep('ERROR', '%s line %d: %s (Python 2.4)' % (name, src[:m.start()].count('\n') + 1, what))
        called = set(re.findall(r'\.(\w+)\(', src))
        called_all |= called
        for n in sorted(called):
            if n in bound or n in PY_BUILTIN_METHODS:
                continue
            if n.startswith('_') and (n in ROUND7_FUNCS or n in tap):
                continue
            rep('ERROR', '%s calls .%s(), which no compiled binding defines' % (name, n))
        if re.search(r'\.isNone\(\)', src):
            rep('ERROR', '%s calls isNone() - CyCity has no isNone binding in this build' % name)
        if re.search(r'getInfoTypeForString\("(?!COLOR_)', src):
            rep('ERROR', '%s asks getInfoTypeForString for a Type (use the name tables)' % name)
        try:
            compile(text if name.endswith('.py') else 'def _f():\n' + '\n'.join('\t' + l for l in text.splitlines()),
                    name, 'exec')
        except SyntaxError as e:
            if name.endswith('.py'):
                rep('ERROR', '%s: %s' % (name, e))
    # argument count and object arguments against the C++ declarations of the Python wrappers (Cy*.h): a method whose
    # parameter is a CyPlot / CyCity / CyUnit must not get an index (the bench's fault of 2026-11-16: isWorkingPlot(i))
    # Python name -> C++ member through the loaders' .def("name", &CyClass::member ...), then the member's declaration
    # in CyClass.h (only the Cy* wrapper classes: the Cv*Info getters are not wrapped and take no object arguments)
    heads = {}
    decl = {}
    for f in os.listdir(SRC):
        if not (f.startswith(('Cy', 'CvPython')) and f.endswith('.cpp')):
            continue
        for m in re.finditer(r'\.def\("(\w+)",\s*&(Cy\w+)::(\w+)', open(os.path.join(SRC, f), encoding='latin-1').read()):
            py, cls, cpp = m.groups()
            if cls not in heads:
                hp = os.path.join(SRC, cls + '.h')
                heads[cls] = open(hp, encoding='latin-1').read() if os.path.isfile(hp) else ''
            for d in re.finditer(r'^[^\n;(]*?\b%s\(([^()]*)\)[^;{\n]*[;{]' % re.escape(cpp), heads[cls], re.M):
                params = [p.strip() for p in re.sub(r'/\*.*?\*/', '', d.group(1)).split(',')
                          if p.strip() and p.strip() != 'void']
                lo = len([p for p in params if '=' not in p])
                decl.setdefault(py, []).append((lo, len(params), params, '%s::%s' % (cls, cpp)))
    nCalls = 0
    for name, text in sources:
        src = code_only(text)
        for m in re.finditer(r'\.(\w+)\(', src):
            n = m.group(1)
            if n not in decl or n in PY_BUILTIN_METHODS:
                continue
            depth, j, args, cur = 1, m.end(), [], ''
            while depth and j < len(src):
                ch = src[j]
                if ch in '([{':
                    depth += 1
                elif ch in ')]}':
                    depth -= 1
                if depth == 1 and ch == ',':
                    args.append(cur.strip())
                    cur = ''
                elif depth:
                    cur += ch
                j += 1
            if cur.strip():
                args.append(cur.strip())
            nCalls += 1
            fits = [d for d in decl[n] if d[0] <= len(args) <= d[1]]
            if not fits:
                rep('ERROR', '%s: .%s() with %d argument(s); the wrappers declare %s' % (name, n, len(args),
                    sorted(set((d[0], d[1]) for d in decl[n]))))
                continue
            for d in fits:
                for a, p in zip(args, d[2]):
                    if re.search(r'\bCy(Plot|City|Unit)\b', p) and re.match(r'^(\d+|[ijkn]|i[A-Z]\w*|len\(.*\))$', a):
                        rep('ERROR', '%s: .%s(%s) passes an index where %s (%s) wants an object' % (name, n, a, d[3], p))
    for f in ROUND7_FUNCS:
        if f not in tap:
            rep('ERROR', 'round 7\'s %s is not in the installed HzTapestry.py' % f)
    if 'PROSPECT_SHARE' not in open(LIVE_TAP, encoding='latin-1').read():
        rep('ERROR', 'HzTapestry.PROSPECT_SHARE missing')
    if COUNT['ERROR'] == n0:
        ok('Python: no 2.5+ construct found by the screen in HzFirmament.py, the wrappers and the two patch insertions; '
           '%d method names called, all bound in the engine source, plain Python or round 7\'s own functions (%s); '
           '%d calls match the argument count of a Cy*.h declaration and pass no index where a CyPlot / CyCity / CyUnit '
           'is wanted' % (len(called_all), ', '.join(sorted(ROUND7_FUNCS)), nCalls))


# ------------------------------------------------------------------------------------------------ 6. the anchors
def load_script(path, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_anchors():
    n0 = COUNT['ERROR']
    BAP = load_script(BA_SCRIPT, 'apply_core_patch_ba')
    DAP = load_script(DA_SCRIPT, 'apply_core_patch_da')
    tx = open(TX_TAP, 'rb').read()
    live = open(LIVE_TAP, 'rb').read()
    tx_da = DAP.patch_text(DAP.TAPESTRY, tx, os.path.join(STAGING, 'DA', 'Python'))
    if tx_da != live:
        rep('ERROR', 'the installed HzTapestry.py is not TX\'s staged copy + DA\'s patch (an unknown change - check '
                     'the anchors by hand)')
    ps = BAP.patches(os.path.join(BA, 'Python'))[BAP.TAPESTRY]
    for label, anchor, where, text in ps:
        for nm, data in (('TX staged', tx), ('installed', live), ('TX + DA', tx_da)):
            n = len(re.findall(BAP._at_line_start(anchor), data.decode('latin-1')))
            if n != 1:
                rep('ERROR', '%s: anchor found %d times in %s' % (label, n, nm))
        if 'horizons-crescendo' in anchor:
            rep('ERROR', '%s: the anchor is part of a DA insertion' % label)
    # the BA insertions do not land inside a DA fence
    out = BAP.patch_text(BAP.TAPESTRY, live, os.path.join(BA, 'Python')).decode('latin-1')
    depth = None
    for line in out.splitlines():
        s = line.strip()
        if s.startswith('# horizons-crescendo begin'):
            depth = 'DA'
        elif s.startswith('# horizons-crescendo end'):
            depth = None
        elif s.startswith('# horizons-firmament begin') and depth:
            rep('ERROR', 'a BA insertion lands inside a DA block')
    if DAP.patch_text(DAP.TAPESTRY, out.encode('latin-1'), os.path.join(STAGING, 'DA', 'Python')) != out.encode('latin-1'):
        rep('ERROR', 'DA\'s patch_text changes the BA-patched file (DA would not report "applied")')
    if COUNT['ERROR'] == n0:
        ok('HzTapestry patch: both anchors exactly once in round 7\'s staged file, in the installed file and in TX + DA; '
           'the installed file = TX + DA byte for byte; no BA block inside a DA block; DA still "applied" afterwards')
    return BAP, DAP


# ------------------------------------------------------------------------------------------------ 7. sandbox
def tree_hash(root):
    h = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for f in files:
            p = os.path.join(base, f)
            h[os.path.relpath(p, root)] = hashlib.sha1(open(p, 'rb').read()).hexdigest()
    return h


def scratch_python(tmp, with_pack=True):
    """integrate._scratch_python: the mod's Python with every *.pre-horizons.bak original, the pack files removed;
    then (with_pack) the pack files copied in as the install does (HzTapestry.py comes from TX's script)."""
    src = os.path.join(ASSETS, 'Python')
    dst = os.path.join(tmp, 'Assets', 'Python')
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        have = set(files)
        for f in files:
            if f.endswith('.pre-horizons.bak') or not f.lower().endswith('.py'):
                continue
            p = os.path.join(base, f)
            q = os.path.join(dst, os.path.relpath(p, src))
            os.makedirs(os.path.dirname(q), exist_ok=True)
            shutil.copy2(p + '.pre-horizons.bak' if f + '.pre-horizons.bak' in have else p, q)
    for rel, frm in PACK.items():
        q = os.path.join(tmp, 'Assets', *rel.split('/'))
        if os.path.exists(q):
            os.remove(q)
        if with_pack and frm:
            shutil.copy2(frm, q)


def run(script, mode, root):
    r = subprocess.run([sys.executable, '-B', script, mode, '--root', root], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def defs(path):
    return set(re.findall(r'(?m)^def (\w+)\(', open(path, encoding='latin-1').read()))


def block_order(path):
    return re.findall(r'(?m)^# horizons-([a-z0-9-]+) begin', open(path, encoding='latin-1').read())


def check_sandbox(BAP, DAP):
    n0 = COUNT['ERROR']
    tmp = tempfile.mkdtemp(prefix='hz_ba_verify_')
    try:
        scratch_python(tmp)
        rei = os.path.join(tmp, REI_REL)
        tap = os.path.join(tmp, TAP_REL)
        d0 = defs(rei)
        order = [('AY', AY_SCRIPT), ('TX', TX_SCRIPT), ('DA', DA_SCRIPT), ('BA', BA_SCRIPT)]
        before_ba = None
        for b, s in order:
            if b == 'BA':
                before_ba = tree_hash(tmp)
                d_da = defs(rei)
            rc, out = run(s, 'apply', tmp)
            if rc != 0:
                rep('ERROR', 'pass 1: %s apply exit %d\n%s' % (b, rc, out[-800:]))
        added = defs(rei) - d_da
        if added != set(HOOKS):
            rep('ERROR', 'BA added the hooks %s, want %s' % (sorted(added), HOOKS))
        if not set(HOOKS) <= defs(rei) - d0:
            rep('ERROR', 'the hooks are missing after the install')
        ordr = [x for x in block_order(rei) if x in ('crescendo', 'firmament', 'tapestry', 'atlas')]
        tail = ordr[-4:]
        if tail != ['crescendo', 'firmament', 'tapestry', 'atlas']:
            rep('ERROR', 'wrapper blocks end %s, want DA, BA, TX, AY' % tail)
        # HzTapestry: = the gather-side chain TX staged + DA + BA
        chain = BAP.patch_text(BAP.TAPESTRY, DAP.patch_text(DAP.TAPESTRY, open(TX_TAP, 'rb').read(),
                                                            os.path.join(STAGING, 'DA', 'Python')),
                               os.path.join(BA, 'Python'))
        if open(tap, 'rb').read() != chain:
            rep('ERROR', 'HzTapestry.py after the install differs from the gather-side chain TX + DA + BA')
        after1 = tree_hash(tmp)
        # pass 2: nothing changes, every check "applied"
        for b, s in order:
            rc, out = run(s, 'apply', tmp)
            if rc != 0:
                rep('ERROR', 'pass 2: %s apply exit %d' % (b, rc))
        after2 = tree_hash(tmp)
        diff = sorted(k for k in set(after1) | set(after2) if after1.get(k) != after2.get(k))
        if diff:
            rep('ERROR', 'pass 2 changed %s' % diff)
        for b, s, nWant in (('DA', DA_SCRIPT, 5), ('BA', BA_SCRIPT, 3)):
            rc, out = run(s, 'check', tmp)
            nApplied = len(re.findall(r'(?m) applied$', out))
            if rc != 0 or 'pending' in out or 'CHECK FAILED' in out or nApplied != nWant:
                rep('ERROR', '%s check after two installs: exit %d, %d of %d insertions "applied"\n%s'
                    % (b, rc, nApplied, nWant, out[-600:]))
        # revert BA: back to the state before BA, byte for byte (the backup of CvRandomEventInterface.py is AY's)
        rc, out = run(BA_SCRIPT, 'revert', tmp)
        now = tree_hash(tmp)
        diff = sorted(k for k in set(before_ba) | set(now) if before_ba.get(k) != now.get(k) and
                      not k.endswith('HzFirmament.py'))
        if rc != 0 or diff:
            rep('ERROR', 'revert BA: exit %d, differs from the state before BA: %s' % (rc, diff))
        # BA again, then DA again, then BA check: still applied (the order of the two scripts does not matter)
        run(BA_SCRIPT, 'apply', tmp)
        run(DA_SCRIPT, 'apply', tmp)
        rc, out = run(BA_SCRIPT, 'check', tmp)
        if rc != 0 or 'pending' in out or len(re.findall(r'(?m) applied$', out)) != 3:
            rep('ERROR', 'BA after a DA re-apply is not "applied":\n%s' % out[-600:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # integrate's scratch copy has no pack files: HzTapestry.py absent is fine
    tmp = tempfile.mkdtemp(prefix='hz_ba_verify_')
    try:
        scratch_python(tmp, with_pack=False)
        rc, out = run(BA_SCRIPT, 'check', tmp)
        if rc != 0 or 'absent (nothing to patch)' not in out:
            rep('ERROR', 'BA check on a scratch copy without HzTapestry.py: exit %d' % rc)
        rc, out = run(BA_SCRIPT, 'apply', tmp)
        if rc != 0 or not set(HOOKS) <= defs(os.path.join(tmp, REI_REL)):
            rep('ERROR', 'BA apply on integrate\'s kind of scratch copy: exit %d' % rc)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if COUNT['ERROR'] == n0:
        ok('install sandbox (AY, TX, DA, BA applied twice to the originals): the second pass changes no byte, DA and BA '
           'report "applied"; the wrappers end DA, BA, TX, AY; BA adds exactly the 4 hooks; HzTapestry.py = TX + DA + '
           'BA as gather would write it; revert BA = the state before BA; BA / DA order free; without HzTapestry.py '
           '"absent" and the hooks still go in')


# ------------------------------------------------------------------------------------------------ 8. offline test
def check_test_runs():
    n0 = COUNT['ERROR']
    for f, interp in (('out_py24.txt', 'Python 2.4.1'), ('out_py3.txt', 'Python 3')):
        p = os.path.join(HERE, 'py_check', f)
        if not os.path.isfile(p):
            rep('ERROR', '%s missing: run the offline test' % f)
            continue
        s = open(p, encoding='utf-8', errors='replace').read()
        if interp not in s.splitlines()[0] or not s.rstrip().endswith('RESULT: 0 checks failed'):
            rep('ERROR', '%s: not a clean run of %s' % (f, interp))
        for src in (HZPY, WRAP, MD, os.path.join(HERE, 'py_check', 'test_ba.py')):
            if os.path.getmtime(src) > os.path.getmtime(p) + 1:
                rep('ERROR', '%s is newer than %s: run the offline test again' % (os.path.basename(src), f))
    if COUNT['ERROR'] == n0:
        ok('offline test: python24.dll and Python 3 runs both "RESULT: 0 checks failed", newer than every source')


def main():
    check_xml()
    check_names()
    check_hooks()
    check_lodes()
    check_python()
    BAP, DAP = check_anchors()
    check_sandbox(BAP, DAP)
    check_test_runs()
    print('BA CHECK: %d problem(s), %d checks passed' % (COUNT['ERROR'], COUNT['OK']))
    return 1 if COUNT['ERROR'] else 0


if __name__ == '__main__':
    sys.exit(main())
