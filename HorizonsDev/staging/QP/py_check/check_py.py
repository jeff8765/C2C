# -*- coding: utf-8 -*-
"""Checks batch QP (travelling troupes, MISSION_HZ_PERFORM).   python check_py.py [--no24]

 1. extracts every <Python> block from the staged unit file, strips the XML indentation with a line-by-line port of the
    DLL's preparePython() (CvOutcome.cpp:203), compares the result with py_check/<PythonName>.py, and checks that the
    18 module names are distinct and shadow nothing the game can import
 2. screens the code for anything Python 2.4 does not have (syntax tree + text) and for characters XML would mangle
 3. looks every API call up in the DLL's own binding tables (CvPython*Loader.cpp, Cy*Interface*.cpp) on the class the
    receiver really is, and compares the argument count with the C++ declaration
 4. checks the Action / Outcome structure, the numbers against the design table, the unit ladder, the gates, the AI
    exclusion, the outcome territory flags and the help texts
 5. runs stub_test.py under Python 3 and - unless --no24 - inside the game's python24.dll (32-bit PowerShell host,
    the game is not started), and compares the two result files
Everything is written to py_check/check_output.txt as well.  Exit code 1 on any failure.
"""
import ast, io, json, os, re, subprocess, sys, tokenize
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
QP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(QP))
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
MODH = os.path.join(QP, 'Modules', 'Horizons')
UNITS = os.path.join(MODH, 'Horizons_QP_CIV4UnitInfos.xml')
OUTCOMES = os.path.join(MODH, 'Horizons_QP_CIV4OutcomeInfos.xml')
MISSIONS = os.path.join(MODH, 'Horizons_QP_CIV4MissionInfos.xml')
TEXTS = os.path.join(QP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QP_CIV4GameText.xml')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
LOG = []
BAD = []

# the design, restated here on purpose (not imported from the generator):
# key: (era, tech, obsolete, upgrade, cost, culture, gold, specialist, space)
DESIGN = [
    ('BONE_FLUTE_BAND', 'TECH_CELEBRATION', 'TECH_FOLK_MUSIC', 'EPIC_SINGERS', 60, 30, 30, None, False),
    ('EPIC_SINGERS', 'TECH_FOLK_MUSIC', 'TECH_DRAMA', 'THESPIAN_WAGON', 90, 45, 45, None, False),
    ('THESPIAN_WAGON', 'TECH_DRAMA', 'TECH_CHIVALRY', 'TROUBADOURS', 200, 100, 100, None, False),
    ('TROUBADOURS', 'TECH_CHIVALRY', 'TECH_FREE_ARTISTRY', 'COMMEDIA_TROUPE', 360, 180, 180, 'SPECIALIST_ARTIST', False),
    ('COMMEDIA_TROUPE', 'TECH_FREE_ARTISTRY', 'TECH_ROMANTICISM', 'CIRCUS_CARAVAN', 410, 200, 205, 'SPECIALIST_ARTIST', False),
    ('CIRCUS_CARAVAN', 'TECH_ROMANTICISM', 'TECH_ELECTRONICS', 'TOURING_BAND', 620, 300, 310, 'SPECIALIST_CELEBRITY', False),
    ('TOURING_BAND', 'TECH_ELECTRONICS', 'TECH_HOLOGRAPHICS', 'HOLOGRAM_REVUE', 1050, 500, 525, 'SPECIALIST_CELEBRITY', False),
    ('HOLOGRAM_REVUE', 'TECH_HOLOGRAPHICS', None, None, 3000, 1500, 1500, 'SPECIALIST_CELEBRITY', False),
    ('ZERO_G_ACROBATS', 'TECH_WEIGHTLESS_FLIGHT', None, None, 5600, 2800, 2800, 'SPECIALIST_CELEBRITY', True),
]
# review of 2026-11-12: the first three troupes leave no resident (specialist None) and cost less; ticket gold is half
# the cost (the live Wealth process converts 50 percent); a show raises the host's attitude only while it is below +1
TURNS, CAP, ATT_CAP = 10, 3, 1
SPEC_OF = dict(('UNIT_HZ_' + d[0], d[7]) for d in DESIGN)
OPEN4 = ['CISLUNAR_SPACE', 'INNER_SOLAR_SYSTEM', 'OUTER_SOLAR_SYSTEM', 'TRANSNEPTUNIAN_SPACE']
SPEC_NAME = {'SPECIALIST_ARTIST': 'Artist', 'SPECIALIST_CELEBRITY': 'Celebrity'}


def say(s=''):
    LOG.append(s)
    print(s)


def check(cond, what):
    say(('  ok    ' if cond else '  FAIL  ') + what)
    if not cond:
        BAD.append(what)


def ln(e):
    return e.tag.split('}')[-1] if isinstance(e.tag, str) else ''


def child(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def kids(e, name):
    return [c for c in e if ln(c) == name]


def prepare_python(code):
    """Port of preparePython() in CvOutcome.cpp, statement by statement."""
    last = code.rfind('\n')
    if last != -1:
        code = code[:last]                    # "remove the last line so the closing tag can be separate"
    space = ''
    finished = False
    while not finished:
        pos = 0
        comment = False
        line_finished = False
        space = ''
        while not finished and not line_finished:
            if pos >= len(code):
                finished = True
                space = ''
                break
            c = code[pos]
            if c in ' \t':
                if not comment:
                    space += c
            elif c == '\r':
                pass
            elif c == '\n':
                code = code[pos + 1:]
                line_finished = True
            elif c == '#':
                comment = True
            else:
                code = code[pos:]
                finished = True
            pos += 1
    return code.replace('\n' + space, '\n'), space


# ------------------------------------------------------------------------------------------------ 1. extract
say('== 1. blocks in ' + os.path.relpath(UNITS, QP))
root = etree.parse(UNITS).getroot()
uinfo = {}            # unit type -> element
blocks = []           # (unit type, role, python name, code, outcome element, action element)
for unit in root.iter():
    if ln(unit) != 'UnitInfo':
        continue
    utype = child(unit, 'Type').text
    uinfo[utype] = unit
    acts = [a for a in unit.iter() if ln(a) == 'Action']
    check(len(acts) == 1, '%s has exactly one Action' % utype)
    for act in acts:
        ocs = [oc for oc in act.iter() if ln(oc) == 'Outcome']
        check(len(ocs) == 2, '%s: the Action has two outcomes (home show, show on tour)' % utype)
        for role, oc in zip(('home', 'tour'), ocs):
            py = child(oc, 'Python')
            nm = child(oc, 'PythonName')
            check(py is not None and nm is not None, '%s %s: Outcome has PythonName and Python' % (utype, role))
            raw = py.text
            code, space = prepare_python(raw)
            check(raw.startswith('\n') and re.search(r'\n\t+$', raw) is not None, '%s %s: code starts on its own line and </Python> stands on its own line' % (utype, role))
            check(set(space) == set('\t'), '%s %s: XML indentation is %d tabs, no spaces' % (utype, role, len(space)))
            blocks.append((utype, role, nm.text, code, oc, act))
names = [b[2] for b in blocks]
check(len(blocks) == 18 and len(set(names)) == 18, '18 blocks with 18 different PythonNames')
for utype, role, name, code, oc, act in blocks:
    p = os.path.join(HERE, name + '.py')
    disk = io.open(p, encoding='ascii').read() if os.path.exists(p) else None
    check(disk is not None and disk == code + '\n', '%s: block of %s (%s) equals py_check/%s.py (%d lines)' % (name, utype, role, name, code.count('\n') + 1))
taken = set()
for r, d, fs in os.walk(os.path.join(MOD, 'Assets', 'Python')):
    for f in fs:
        if f.lower().endswith('.py'):
            taken.add(f[:-3].lower())
std = set(m.lower() for m in sys.builtin_module_names) | set(m.lower() for m in getattr(sys, 'stdlib_module_names', ()))
other = set()
for base in (os.path.join(MOD, 'Assets'), os.path.join(HZ, 'staging')):
    for r, d, fs in os.walk(base):
        for f in fs:
            fl = f.lower()
            if fl.startswith('horizons_qp_'):
                continue            # this batch (staged) and an installed copy of it
            if fl.endswith('unitinfos.xml') or fl.endswith('unitcombatinfos.xml') or fl.endswith('promotioninfos.xml'):
                try:
                    txt = io.open(os.path.join(r, f), encoding='latin-1').read()
                except IOError:
                    continue
                other.update(m.lower() for m in re.findall(r'<PythonName>\s*([^<\s]+)\s*</PythonName>', txt))
for name in names:
    check(name.lower() not in taken and name.lower() not in std and name.lower() not in other,
          '%s: module name is free (no Assets/Python file, no standard module, no live or staged PythonName)' % name)

# ------------------------------------------------------------------------------------------------ 2. Python 2.4 screen
say('')
say('== 2. Python 2.4 screen')
BANNED_NODES = ['IfExp', 'With', 'AsyncWith', 'JoinedStr', 'FormattedValue', 'SetComp', 'DictComp', 'Set', 'Nonlocal', 'Starred',
                'YieldFrom', 'Await', 'AsyncFunctionDef', 'AsyncFor', 'NamedExpr', 'Match', 'MatMult', 'Bytes', 'Ellipsis', 'ClassDef',
                'Lambda', 'Global', 'While', 'Delete', 'Assert', 'Raise', 'GeneratorExp']
BANNED_CALLS = ['print', 'any', 'all', 'next', 'bytes', 'bytearray', 'format', 'exec', 'eval', 'open', 'input', 'min', 'max', 'sum',
                'sorted', 'reversed', 'enumerate', 'set']
HELPERS = {'home': ['merryTurns', 'residents'], 'tour': ['merryTurns', 'showCulture']}
for utype, role, name, code, oc, act in blocks:
    probs = []
    try:
        code.encode('ascii')
    except UnicodeError:
        probs.append('non-ASCII character')
    for ch, why in (('<', 'XML markup'), ('&', 'XML entity'), ('#', "comment (the DLL's indentation stripper mistakes a leading comment for code)"),
                    ('`', 'backtick'), ('%', 'percent sign')):
        if ch in code:
            probs.append('contains %r: %s' % (ch, why))
    lines = code.split('\n')
    for i, line in enumerate(lines):
        if not line.strip():
            probs.append('blank line %d' % (i + 1))
        if line[:len(line) - len(line.lstrip())].replace('\t', ''):
            probs.append('line %d is not indented with tabs only' % (i + 1))
        if line != line.rstrip():
            probs.append('trailing whitespace on line %d' % (i + 1))
    if not re.match(r'^\t+return \S', lines[-1]):
        probs.append('last line is not an indented return (the DLL compiles without a final newline)')
    # keywords are searched in the code without its string literals (the display texts say "as a resident Artist")
    bare = ' '.join(tk.string for tk in tokenize.generate_tokens(io.StringIO(code).readline) if tk.type != tokenize.STRING)
    if re.search(r'\bas\b', bare) or re.search(r'\bprint\b', bare) or re.search(r'\b(finally|with|yield|lambda|global|nonlocal)\b', bare) or '.format' in bare:
        probs.append('2.5+ keyword or print')
    try:
        tree = ast.parse(code, name)
    except SyntaxError as ex:
        probs.append('does not compile under Python 3: %s' % ex)
        tree = None
    if tree is not None:
        for node in ast.walk(tree):
            k = type(node).__name__
            if k in BANNED_NODES:
                probs.append('%s at line %d' % (k, getattr(node, 'lineno', 0)))
            if isinstance(node, ast.ExceptHandler) and node.name:
                probs.append('except ... as ... at line %d' % node.lineno)
            if isinstance(node, ast.Try) and (node.finalbody or node.orelse):
                probs.append('try with finally / else at line %d' % node.lineno)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BANNED_CALLS:
                probs.append('call of %s() at line %d' % (node.func.id, node.lineno))
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
                probs.append('true division "/" at line %d (Python 2.4 and 3 differ; use //)' % node.lineno)
            if isinstance(node, ast.FunctionDef):
                a = node.args
                if a.kwonlyargs or a.vararg or a.kwarg or a.defaults or node.decorator_list or node.returns or any(x.annotation for x in a.args):
                    probs.append('function %s has a signature feature not used by the live blocks' % node.name)
            if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex, bytes)):
                probs.append('float / bytes constant at line %d' % node.lineno)
        top = [type(n).__name__ + (':' + n.name if isinstance(n, ast.FunctionDef) else '') for n in tree.body]
        helpers = HELPERS[role]
        if role == 'home' and SPEC_OF.get(utype) is None:
            helpers = ['merryTurns']            # a troupe that leaves no resident needs no resident count
        want = ['ImportFrom'] + ['FunctionDef:' + h for h in helpers] + ['FunctionDef:isPossible', 'FunctionDef:doOutcome',
                                                                                'FunctionDef:getDisplay', 'FunctionDef:getAIValue']
        if top != want:
            probs.append('module level is %s, expected %s' % (top, want))
        imp = tree.body[0]
        if not (isinstance(imp, ast.ImportFrom) and imp.module == 'CvPythonExtensions' and [x.name for x in imp.names] == ['CyGlobalContext']):
            probs.append('first statement is not "from CvPythonExtensions import CyGlobalContext"')
        sig = dict((n.name, [x.arg for x in n.args.args]) for n in tree.body if isinstance(n, ast.FunctionDef))
        for fn, args in (('isPossible', 2), ('doOutcome', 4), ('getDisplay', 2), ('getAIValue', 2)):
            if fn in sig and len(sig[fn]) != args:
                probs.append('%s takes %d arguments, the DLL passes %d' % (fn, len(sig[fn]), args))
        for n in tree.body:
            if isinstance(n, ast.FunctionDef) and n.name in ('isPossible', 'doOutcome', 'getDisplay'):
                if not (len(n.body) == 1 and isinstance(n.body[0], ast.Try) and n.body[0].handlers and n.body[0].handlers[0].type is None):
                    probs.append('%s is not one try / bare except (an exception escaping it reaches the DLL)' % n.name)
            if isinstance(n, ast.FunctionDef) and n.name == 'getAIValue':
                if not (len(n.body) == 1 and isinstance(n.body[0], ast.Return) and isinstance(n.body[0].value, ast.Constant)
                        and type(n.body[0].value.value) is int):
                    probs.append('getAIValue does not simply return an int constant')
            if isinstance(n, ast.FunctionDef) and n.name in ('isPossible', 'doOutcome', 'getDisplay', 'getAIValue'):
                for x in ast.walk(n):
                    if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id == 'unit' and x.attr == 'plot':
                        probs.append('%s uses unit.plot() - the DLL may evaluate another plot (isPossibleInPlot)' % n.name)
    check(not probs, '%s: nothing newer than Python 2.4, XML-safe, tab-indented, guarded' % name + (': ' + '; '.join(probs) if probs else ''))

# ------------------------------------------------------------------------------------------------ 3. API names
say('')
say('== 3. API calls against the DLL binding tables (receiver class inferred, argument count from the C++ declaration)')
BIND = {'CyUnit': ('CvPythonUnitLoader.cpp', 'CyUnit.h'), 'CyPlot': ('CvPythonPlotLoader.cpp', 'CyPlot.h'),
        'CyCity': ('CvPythonCityLoader.cpp', 'CyCity.h'), 'CyPlayer': ('CvPythonPlayerLoader.cpp', 'CyPlayer.h'),
        'CyGlobalContext': ('CvPythonGlobalContextLoader.cpp', 'CyGlobalContext.h'), 'CyTeam': ('CyTeamInterface.cpp', 'CyTeam.h'),
        'CyGame': ('CyGameInterface.cpp', 'CyGame.h'), 'CvGameSpeedInfo': ('CyInfoInterface2.cpp', 'CvInfos.h')}
NAME_CLASS = {'unit': 'CyUnit', 'plot': 'CyPlot', 'city': 'CyCity', 'gc': 'CyGlobalContext', 'host': 'CyPlayer'}
RETURNS = {'getPlayer': 'CyPlayer', 'getTeam@CyGlobalContext': 'CyTeam', 'getGame': 'CyGame', 'getGameSpeedInfo': 'CvGameSpeedInfo',
           'getPlotCity': 'CyCity'}
_src = {}


def src(f):
    if f not in _src:
        _src[f] = io.open(os.path.join(SRC, f), encoding='latin-1').read()
    return _src[f]


def recv_class(node):
    if isinstance(node, ast.Name):
        return NAME_CLASS.get(node.id)
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id == 'CyGlobalContext':
            return 'CyGlobalContext'
        if isinstance(node.func, ast.Attribute):
            owner = recv_class(node.func.value)
            return RETURNS.get('%s@%s' % (node.func.attr, owner)) or (RETURNS.get(node.func.attr) if node.func.attr != 'getTeam' else None)
    return None


def arity(cls, pyname):
    loader, header = BIND[cls]
    m = re.search(r'\.def\(\s*"%s"\s*,\s*&%s::(\w+)' % (re.escape(pyname), cls), src(loader))
    if not m:
        return None
    member = m.group(1)
    hdr = re.sub(r'/\*.*?\*/', '', src(header), flags=re.S)
    hdr = re.sub(r'//[^\n]*', '', hdr)
    if cls == 'CvGameSpeedInfo':           # CvInfos.h holds many classes: only look inside class CvGameSpeedInfo
        i = hdr.index('class CvGameSpeedInfo')
        hdr = hdr[i:hdr.index('\nclass ', i + 10)]
    best = None
    for d in re.finditer(r'\b%s\s*\(([^;{}]*?)\)\s*(const)?\s*[;{]' % re.escape(member), hdr):
        params = [p for p in d.group(1).split(',') if p.strip() and p.strip() != 'void']
        mx = len(params)
        mn = len([p for p in params if '=' not in p])
        best = (mn, mx) if best is None else (min(best[0], mn), max(best[1], mx))
    return best


seen_calls = {}
for utype, role, name, code, oc, act in blocks:
    tree = ast.parse(code, name)
    probs = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        recv, meth = node.func.value, node.func.attr
        if isinstance(recv, ast.Name) and recv.id == 'traceback' and meth == 'print_exc':
            continue
        cls = recv_class(recv)
        if cls is None:
            probs.append('call on an unknown receiver: .%s at line %d' % (meth, node.lineno))
            continue
        ar = arity(cls, meth)
        n = len(node.args)
        if ar is None:
            probs.append('%s.%s is not bound to Python in %s' % (cls, meth, BIND[cls][0]))
        elif node.keywords or not (ar[0] <= n <= ar[1]):
            probs.append('%s.%s called with %d arguments, C++ takes %d..%d' % (cls, meth, n, ar[0], ar[1]))
        else:
            seen_calls['%s.%s/%d' % (cls, meth, n)] = ar
    check(not probs, '%s: every call exists in the DLL on that class with that many arguments' % name + (': ' + '; '.join(probs) if probs else ''))
say('  calls used: ' + ', '.join(sorted(seen_calls)))
# the class binding of CyGame / CvGameSpeedInfo / CyTeam is really published (CvDLLPython.cpp calls the interface functions)
dllpy = src('CvDLLPython.cpp')
check('CyGamePythonInterface();' in dllpy and 'CyTeamPythonInterface();' in dllpy and 'CyInfoPythonInterface2();' in dllpy,
      'CyGame (CyGameInterface.cpp), CyTeam (CyTeamInterface.cpp) and CvGameSpeedInfo (CyInfoInterface2.cpp) are published by DLLPublishToPython')
check(re.search(r'class_<CvGameSpeedInfo', src('CyInfoInterface2.cpp')) is not None and re.search(r'class_<CyTeam>', src('CyTeamInterface.cpp')) is not None
      and re.search(r'class_<CyGame>', src('CyGameInterface.cpp')) is not None, 'those three files define the classes the receivers are')

# ------------------------------------------------------------------------------------------------ 4. structure, numbers, ladder
say('')
say('== 4. Action / Outcome structure, numbers, ladder, gates, AI, outcome flags, help texts')


def adapt_value(ic):
    a = child(ic, 'Adapt')
    if a is None:
        return ('const', int(ic.text))
    return (child(a, 'ID').text, int(child(a, 'Constant').text))


def const_in(code, func, pattern):
    """integer constant matched by pattern inside function func of code"""
    tree = ast.parse(code)
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == func:
            seg = ast.get_source_segment(code, n)
            m = re.search(pattern, seg)
            return int(m.group(1)) if m else None
    return None


ALLOWED_OUTCOME_TAGS = {'OutcomeType', 'iChance', 'Commerces', 'PythonName', 'Python'}
by_type = {}
for utype, role, name, code, oc, act in blocks:
    by_type.setdefault(utype, {})[role] = (name, code, oc, act)
order = list(uinfo.keys())
check(order == ['UNIT_HZ_' + d[0] for d in DESIGN], 'the file holds the nine troupes of the design in ladder order')
for i, d in enumerate(DESIGN):
    key, tech, obs, upg, cost, culture, gold, spec, space = d
    utype = 'UNIT_HZ_' + key
    u = uinfo.get(utype)
    if u is None:
        check(False, '%s exists' % utype)
        continue
    home_name, home_code, home_oc, act = by_type[utype]['home']
    tour_name, tour_code, tour_oc, _ = by_type[utype]['tour']
    # action and outcomes
    ok = (child(act, 'MissionType').text == 'MISSION_HZ_PERFORM' and child(act, 'bKill') is None
          and not [x for x in act.iter() if ln(x) == 'bKill'] and child(act, 'iCost') is None)
    check(ok, '%s: MISSION_HZ_PERFORM, no bKill anywhere (the Action\'s default kill consumes the troupe once), no gold cost' % key)
    hc = [adapt_value(x) for x in kids(child(home_oc, 'Commerces'), 'iCommerce')]
    tc = [adapt_value(x) for x in kids(child(tour_oc, 'Commerces'), 'iCommerce')]
    ok = (child(home_oc, 'OutcomeType').text == 'OUTCOME_HZ_PERFORM_HOME' and child(home_oc, 'iChance').text == '100'
          and hc == [('const', 0), ('const', 0), ('ADAPT_DEFAULT', culture)]
          and set(ln(x) for x in home_oc) == ALLOWED_OUTCOME_TAGS)
    check(ok, '%s home: OUTCOME_HZ_PERFORM_HOME, chance 100, native culture Adapt(ADAPT_DEFAULT, %d) and nothing else native' % (key, culture))
    ok = (child(tour_oc, 'OutcomeType').text == 'OUTCOME_HZ_PERFORM_TOUR' and child(tour_oc, 'iChance').text == '100'
          and tc == [('ADAPT_DEFAULT', gold)] and set(ln(x) for x in tour_oc) == ALLOWED_OUTCOME_TAGS)
    check(ok, '%s tour: OUTCOME_HZ_PERFORM_TOUR, chance 100, native gold Adapt(ADAPT_DEFAULT, %d) and nothing else native' % (key, gold))
    # numbers inside the Python
    ok = (const_in(home_code, 'merryTurns', r'iTurns = (\d+) \*') == TURNS and const_in(tour_code, 'merryTurns', r'iTurns = (\d+) \*') == TURNS
          and const_in(tour_code, 'showCulture', r'return (\d+) \*') == culture
          and (spec is None or (const_in(home_code, 'doOutcome', r"and (\d+) > residents\(city\)") == CAP
                                and const_in(home_code, 'getDisplay', r'residents\(city\) >= (\d+)') == CAP))
          and const_in(tour_code, 'doOutcome', r'if (\d+) > host\.AI_getAttitudeExtra\(iGuest\)') == ATT_CAP
          and const_in(tour_code, 'getDisplay', r'AI_getAttitudeExtra\(unit\.getOwner\(\)\) >= (\d+)') == ATT_CAP)
    check(ok, '%s: Python constants = design (happy turns %d, host culture %d = home burst, resident cap %d, attitude cap %d)' % (key, TURNS, culture, CAP, ATT_CAP))
    if spec:
        ok = ("getInfoTypeForString('%s')" % spec in home_code and ("resident %s\"" % SPEC_NAME[spec]) in home_code
              and "['SPECIALIST_ARTIST','SPECIALIST_CELEBRITY']" in home_code)
        check(ok, '%s: settles as %s; the resident count covers Artists and Celebrities; the display names the %s' % (key, spec, SPEC_NAME[spec]))
    else:
        ok = ('FreeSpecialist' not in home_code and 'SPECIALIST_' not in home_code and 'residents' not in home_code
              and 'move on to the next town' in home_code)
        check(ok, '%s: leaves no resident (no specialist call at all); the display says the players move on' % key)
    ok = ('iHost = city.getOwner()' in tour_code and 'iGuest = unit.getOwner()' in tour_code
          and 'city.changeCulture(iHost, showCulture(), True)' in tour_code and 'host = CyGlobalContext().getPlayer(iHost)' in tour_code
          and 'host.AI_changeAttitudeExtra(iGuest, 1)' in tour_code and 'changeGold' not in tour_code
          and 'getTeam(unit.getTeam()).isAtWarWith(city.getTeam())' in tour_code and 'city.isNPC()' in tour_code)
    check(ok, '%s tour: culture goes to the HOST player\'s account, the host\'s attitude towards the GUEST rises, no gold leaves the host, war and NPC refused in Python too' % key)
    ok = ('city.getOwner() != unit.getOwner()' in home_code and 'city.getOwner() == unit.getOwner()' in tour_code
          and home_code.count('city.getHappinessTimer() > 0') == 1 and tour_code.count('city.getHappinessTimer() > 0') == 1
          and 'city.isDisorder() or city.isOccupation()' in home_code and 'city.isDisorder() or city.isOccupation()' in tour_code
          and home_code.count('city.changeHappinessTimer(merryTurns())') == 1 and tour_code.count('city.changeHappinessTimer(merryTurns())') == 1)
    check(ok, '%s: home = own city only, tour = other owner only; both refuse disorder / occupation and a running happiness timer, and both set it (one show at a time)' % key)
    terr = "for t in [%s]" % ','.join("'%s'" % t for t in OPEN4)
    check((terr in home_code and terr in tour_code) == space and (('getTerrainType' in home_code) == space),
          '%s: %s' % (key, 'performs only in orbital cities (the four open-space terrains)' if space else 'no terrain test (an Earth troupe)'))
    # unit fields
    g = lambda tag: (child(u, tag).text if child(u, tag) is not None else None)
    ups = [x.text for x in u.iter() if ln(x) == 'UnitType' and ln(x.getparent()) == 'UnitUpgrades']
    ok = (g('PrereqTech') == tech and g('ObsoleteTech') == obs and ups == (['UNIT_HZ_' + upg] if upg else []) and g('iCost') == str(cost))
    check(ok, '%s: tech %s, obsolete %s, upgrades to %s, cost %d' % (key, tech, obs, upg, cost))
    if upg:
        nxt = [x for x in DESIGN if x[0] == upg][0]
        check(obs == nxt[1], '%s: becomes obsolete exactly when %s (its upgrade) becomes available' % (key, upg))
    ais = [x.text for x in u.iter() if ln(x) == 'UnitAIType']
    check(g('DefaultUnitAI') == 'UNITAI_MERCHANT' and ais == ['UNITAI_MERCHANT'] and child(u, 'PropertyManipulators') is None
          and child(u, 'Buildings') is None and g('iAdvancedStartCost') == '-1' and g('Capture') == 'UNIT_CAPTIVE_CIVILIAN',
          '%s: UNITAI_MERCHANT only, no property manipulators, no constructible buildings, not buyable in an advanced start, captured as a civilian captive' % key)
    cats = [x.text for x in u.iter() if ln(x) == 'MapCategoryType']
    check(cats == (['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'] if space else ['MAPCATEGORY_EARTH']) and g('bRivalTerritory') == '1',
          '%s: map categories %s; may enter rival territory (bRivalTerritory, as the live entertainers)' % (key, ', '.join(c.replace('MAPCATEGORY_', '') for c in cats)))
    gates = [x.text for x in kids(child(u, 'PrereqOrBuildings'), 'BuildingType')]
    live = [b for b in gates if b in R['buildings'] and R['buildings'][b]['live']]
    check(len(live) == len(gates) and len(gates) >= 2, '%s: %d gate buildings, all live: %s' % (key, len(gates), ', '.join(R['buildings'][b]['name'] for b in live)))
    if space:
        okc = all('MAPCATEGORY_CISLUNAR' in R['buildings'][b]['cats'] and 'MAPCATEGORY_SOLAR_SYSTEM' in R['buildings'][b]['cats'] for b in gates)
        check(okc, '%s: every gate building can stand in a cislunar and a solar-system city (where the unit can be trained)' % key)
    else:
        check(all(R['buildings'][b]['cats'] == ['MAPCATEGORY_EARTH'] for b in gates), '%s: every gate building is an Earth building' % key)
    # the help text names the numbers, the specialist and every gate building
    texts = {}
    for t in etree.parse(TEXTS).getroot().iter():
        if ln(t) == 'TEXT':
            texts[child(t, 'Tag').text] = child(t, 'English').text
    h = texts.get('TXT_KEY_%s_HELP' % utype, '')
    words = ['%d [ICON_CULTURE]' % culture, '%d [ICON_GOLD]' % gold, '%d turns' % TURNS, '+%d attitude, once per civilization' % ATT_CAP]
    words += (['free resident %s' % SPEC_NAME[spec]] if spec else ['then the players move on'])
    missing = [w for w in words + [R['buildings'][b]['name'] for b in gates] if w not in h]
    if not spec and 'free resident' in h:
        missing.append('(must NOT promise a resident)')
    check(not missing, '%s: help text states culture, gold, %s, turns, attitude once per civilization and names every gate building'
          % (key, spec and 'the resident' or 'no resident') + (': missing ' + ', '.join(missing) if missing else ''))

# tech reachability: at its own tech every troupe can be trained somewhere (one gate building's tech is implied)
tt = io.open(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'), encoding='latin-1').read()
tt = re.sub(r'<!--.*?-->', '', tt, flags=re.S)
AND, OR = {}, {}
for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', tt, re.S):
    b = m.group(1)
    ty = re.search(r'<Type>\s*(.*?)\s*</Type>', b).group(1)
    a = re.search(r'<AndPreReqs>(.*?)</AndPreReqs>', b, re.S)
    o = re.search(r'<OrPreReqs>(.*?)</OrPreReqs>', b, re.S)
    AND[ty] = re.findall(r'(TECH_[A-Z0-9_]+)', a.group(1)) if a else []
    OR[ty] = re.findall(r'(TECH_[A-Z0-9_]+)', o.group(1)) if o else []
memo = {}


def implied(tech):
    if tech in memo:
        return memo[tech]
    memo[tech] = set()
    s = set()
    for x in AND.get(tech, []):
        s |= {x} | implied(x)
    if OR.get(tech):
        common = None
        for x in OR[tech]:
            y = {x} | implied(x)
            common = y if common is None else (common & y)
        s |= common or set()
    memo[tech] = s
    return s


for d in DESIGN:
    utype = 'UNIT_HZ_' + d[0]
    gates = [x.text for x in kids(child(uinfo[utype], 'PrereqOrBuildings'), 'BuildingType')]
    reach = [R['buildings'][b]['name'] for b in gates if R['buildings'][b]['tech'] == d[1] or R['buildings'][b]['tech'] in implied(d[1])]
    check(reach, '%s: at %s a gate building is already available: %s' % (d[0], d[1], ', '.join(reach) or 'NONE'))
    for t in (d[1], d[2]):
        if t:
            check(t in R['techs'] and R['techs'][t]['enabled'], '%s: %s is an enabled tech (x%s, %s)' % (d[0], t, R['techs'].get(t, {}).get('x'), R['techs'].get(t, {}).get('era')))

# the AI: UNITAI_MERCHANT is never valid in CvPlayerAI::AI_unitValue (so the AI never trains these units), and
# AI_outcomeMission is only reached from the worker and subdued-animal moves (so an AI never performs)
pai = src('CvPlayerAI.cpp')
m = re.search(r'case UNITAI_ARTIST:\s*case UNITAI_SCIENTIST:\s*case UNITAI_GENERAL:\s*case UNITAI_GREAT_HUNTER:\s*case UNITAI_GREAT_ADMIRAL:\s*case UNITAI_MERCHANT:\s*case UNITAI_ENGINEER:\s*case UNITAI_SPY:\s*\{\s*break;\s*\}', pai)
check(m is not None and 'if (!bValid || !bUndefinedValid && !kUnitInfo.getUnitAIType(eUnitAI))' in pai,
      'CvPlayerAI::AI_unitValue: UNITAI_MERCHANT leaves bValid false -> value 0 for every unit AI of a MERCHANT-only unit (the AI never trains a troupe)')
callers = set()
for f in os.listdir(SRC):
    if not f.lower().endswith('.cpp'):
        continue
    s = src(f)
    if 'AI_outcomeMission' not in s:
        continue
    defs = [(dm.start(), dm.group(1)) for dm in re.finditer(r'\n[\w:<>\*& ]*?\b\w+::(\w+)\s*\([^;{)]*\)\s*(?:const)?\s*\{', s)]
    for cm in re.finditer(r'\bAI_outcomeMission\s*\(\s*\)', s):
        if s[cm.start() - 2:cm.start()] == '::':
            continue                        # the definition itself
        prev = [d for d in defs if d[0] < cm.start()]
        callers.add('%s:%s' % (f, prev[-1][1] if prev else '?'))
check(callers == {'CvUnitAI.cpp:AI_workerMove', 'CvUnitAI.cpp:AI_subduedAnimalMove'},
      'AI_outcomeMission is called only from CvUnitAI::AI_workerMove and AI_subduedAnimalMove (an AI never runs MISSION_HZ_PERFORM): ' + ', '.join(sorted(callers)))

# outcome infos and the mission
oroot = etree.parse(OUTCOMES).getroot()
oinf = dict((child(e, 'Type').text, e) for e in oroot.iter() if ln(e) == 'OutcomeInfo')
want = {'OUTCOME_HZ_PERFORM_HOME': ('1', '0', '0', '1'), 'OUTCOME_HZ_PERFORM_TOUR': ('1', '1', '0', '1')}
for t, w in sorted(want.items()):
    e = oinf.get(t)
    got = tuple(child(e, x).text if e is not None and child(e, x) is not None else None for x in ('bFriendlyTerritory', 'bNeutralTerritory', 'bHostileTerritory', 'bCity'))
    check(got == w and child(e, 'bBarbarianTerritory') is None and child(e, 'PrereqTech') is None and child(e, 'Message') is not None,
          '%s: friendly %s, neutral %s, hostile %s, city %s; barbarian territory left at its default (0); no tech; a message' % ((t,) + w))
mroot = etree.parse(MISSIONS).getroot()
mi = [e for e in mroot.iter() if ln(e) == 'MissionInfo']
check(len(mi) == 1 and child(mi[0], 'Type').text == 'MISSION_HZ_PERFORM' and child(mi[0], 'EntityEventType').text == 'NONE'
      and child(mi[0], 'Button').text == 'Art/Interface/Buttons/Horizons/hz_perform.dds',
      'MISSION_HZ_PERFORM: EntityEventType NONE, own button hz_perform.dds (requested in art_requests_QP.tsv)')
req = io.open(os.path.join(QP, 'art_requests_QP.tsv'), encoding='ascii').read().split('\n')
ids = [r.split('\t')[0] for r in req[1:] if r.strip()]
check(sorted(ids) == sorted(['hz_' + d[0].lower() for d in DESIGN] + ['hz_perform', 'hz_perform_auto']) and all(len(r.split('\t')) == 6 for r in req if r.strip()),
      'art_requests_QP.tsv: one icon row per unit, the mission button and the automation button, six columns each')
# "Automate Tour" (2026-11-12): one type-less module AutomateInfo for AUTOMATE_PERFORM, own button, text defined
aroot = etree.parse(os.path.join(QP, 'Modules', 'Horizons', 'Horizons_QP_CIV4AutomateInfos.xml')).getroot()
ai = [e for e in aroot.iter() if ln(e) == 'AutomateInfo']
check(len(ai) == 1 and child(ai[0], 'Type') is None and child(ai[0], 'Command').text == 'COMMAND_AUTOMATE'
      and child(ai[0], 'Automate').text == 'AUTOMATE_PERFORM' and child(ai[0], 'bVisible').text == '1'
      and child(ai[0], 'Button').text == 'Art/Interface/Buttons/Horizons/hz_perform_auto.dds',
      'AutomateInfo: exactly one, no <Type> (appended after the 19 core entries = index AUTOMATE_PERFORM), own button')
gt = io.open(os.path.join(QP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QP_CIV4GameText.xml'), encoding='utf-8').read()
check(all(('<Tag>%s</Tag>' % child(ai[0], x).text) in gt for x in ('Description', 'Help')),
      'AutomateInfo: description and help keys are defined in the batch text file')

# ------------------------------------------------------------------------------------------------ 5. stub tests
say('')
say('== 5. stub test (fake unit / plot / city / player / team / game objects)')
stub = os.path.join(HERE, 'stub_test.py')
out3 = os.path.join(HERE, 'stub_out_py3.txt')
out24 = os.path.join(HERE, 'stub_out_py24.txt')
for p in (out3, out24):
    if os.path.exists(p):
        os.remove(p)
r = subprocess.run([sys.executable, stub, HERE, out3], capture_output=True, text=True)
t3 = io.open(out3, encoding='ascii').read() if os.path.exists(out3) else ''
check(r.returncode == 0 and 'RESULT: all' in t3, 'Python 3 run: ' + (t3.strip().split('\n')[-1] if t3 else 'no output ' + r.stderr[-600:]))
t24 = ''
if '--no24' not in sys.argv:
    ps32 = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'SysWOW64', 'WindowsPowerShell', 'v1.0', 'powershell.exe')
    r = subprocess.run([ps32, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(HERE, 'run_py24.ps1'),
                        '-Script', stub, '-Dir', HERE, '-Out', out24], capture_output=True, text=True)
    for line in (r.stdout or '').strip().split('\n'):
        say('  host: ' + line.strip())
    if r.stderr.strip():
        say('  host stderr: ' + r.stderr.strip()[-600:])
    t24 = io.open(out24, encoding='ascii').read() if os.path.exists(out24) else ''
    check(r.returncode == 0 and 'RESULT: all' in t24, "game's python24.dll run: " + (t24.strip().split('\n')[-1] if t24 else 'no output'))
    check(t24.startswith('interpreter: Python 2.4'), 'that run really was Python 2.4: ' + (t24.split('\n')[0] if t24 else '-'))
    check(t3.split('\n')[1:] == t24.split('\n')[1:], 'Python 2.4 and Python 3 result files are identical apart from the interpreter line')
say('')
say('-- stub test output (%s), "ok" lines summarised per block --' % ('python24.dll' if t24 else 'Python 3'))
cnt = 0
for line in (t24 or t3).rstrip().split('\n'):
    if line.startswith('  ok'):
        cnt += 1
        continue
    if cnt:
        say('      (%d ok)' % cnt)
        cnt = 0
    say(line)
if cnt:
    say('      (%d ok)' % cnt)
say('')
say('CHECK RESULT: ' + ('FAILED: %d' % len(BAD) if BAD else 'all checks passed'))
io.open(os.path.join(HERE, 'check_output.txt'), 'w', encoding='ascii', newline='\n').write('\n'.join(LOG) + '\n')
sys.exit(1 if BAD else 0)
