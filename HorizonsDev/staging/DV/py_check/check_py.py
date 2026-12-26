# -*- coding: utf-8 -*-
"""Checks the embedded Python of batch DV (seedships, batch AX's MISSION_HZ_DEPART).   python check_py.py [--no24]

Copied from staging\\AX\\py_check\\check_py.py (itself adapted from QP); only the batch, the design table, the
outcome and the text keys changed:
 1. extracts every <Python> block from the staged unit file, strips the XML indentation with a line-by-line port of the
    DLL's preparePython() (CvOutcome.cpp), compares the result with py_check/<PythonName>.py, and checks that the six
    module names are distinct and shadow nothing the game can import
 2. screens the code for anything Python 2.4 does not have (syntax tree + text) and for characters XML would mangle
 3. looks every API call up in the DLL's own binding tables (CvPython*Loader.cpp, Cy*Interface*.cpp) on the class the
    receiver really is, and compares the argument count with the C++ declaration; CyInterface lives in the closed exe,
    so its one call (addMessage, 12 arguments) is compared with the live Python that uses it
 4. checks the Action / Outcome structure and every number inside the Python against the design restated below
 5. runs stub_test.py under Python 3 and - unless --no24 - inside the game's python24.dll (32-bit PowerShell host,
    the game is not started), and compares the two result files
Everything is written to py_check/check_output.txt as well.  Exit code 1 on any failure.
"""
import ast, io, os, re, subprocess, sys, tokenize
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AX = os.path.dirname(HERE)          # = the DV batch folder (name kept from the AX original)
HZ = os.path.dirname(os.path.dirname(AX))
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
UNITS = os.path.join(AX, 'Modules', 'Horizons', 'Horizons_DV_CIV4UnitInfos.xml')
LOG = []
BAD = []

# the design, restated on purpose (not imported from the generator): key, citizens, culture, voyage years, star, ly
DESIGN = [('LALANDE_21185', 10, 6000, 200, 'Lalande 21185', '8.3'),
          ('GLIESE_1061', 12, 7000, 280, 'Gliese 1061', '12.0'),
          ('LUYTENS_STAR', 12, 8000, 290, "Luyten's Star", '12.3'),
          ('WOLF_1061', 14, 9000, 340, 'Wolf 1061', '14.1'),
          ('GLIESE_1002', 16, 10000, 380, 'Gliese 1002', '15.8'),
          ('TRAPPIST_1', 18, 11000, 970, 'TRAPPIST-1', '40.7')]
KEEP, FEAST = 100, 20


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


def prepare_python(code):
    """Port of preparePython() in CvOutcome.cpp, statement by statement (as in batches OU and QP)."""
    last = code.rfind('\n')
    if last != -1:
        code = code[:last]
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
say('== 1. blocks in ' + os.path.relpath(UNITS, AX))
root = etree.parse(UNITS).getroot()
uinfo = {}
blocks = []           # (unit type, python name, code, outcome element, action element)
for unit in root.iter():
    if ln(unit) != 'UnitInfo':
        continue
    utype = child(unit, 'Type').text
    uinfo[utype] = unit
    acts = [a for a in unit.iter() if ln(a) == 'Action']
    check(len(acts) == 1, '%s has exactly one Action' % utype)
    for act in acts:
        ocs = [oc for oc in act.iter() if ln(oc) == 'Outcome']
        check(len(ocs) == 1, '%s: the Action has one outcome' % utype)
        oc = ocs[0]
        py = child(oc, 'Python')
        nm = child(oc, 'PythonName')
        check(py is not None and nm is not None, '%s: Outcome has PythonName and Python' % utype)
        raw = py.text
        code, space = prepare_python(raw)
        check(raw.startswith('\n') and re.search(r'\n\t+$', raw) is not None, '%s: code starts on its own line and </Python> stands on its own line' % utype)
        check(set(space) == set('\t'), '%s: XML indentation is %d tabs, no spaces' % (utype, len(space)))
        blocks.append((utype, nm.text, code, oc, act))
names = [b[1] for b in blocks]
check(len(blocks) == 6 and len(set(names)) == 6, 'six blocks with six different PythonNames')
for utype, name, code, oc, act in blocks:
    p = os.path.join(HERE, name + '.py')
    disk = io.open(p, encoding='ascii').read() if os.path.exists(p) else None
    check(disk is not None and disk == code + '\n', '%s: block of %s equals py_check/%s.py (%d lines)' % (name, utype, name, code.count('\n') + 1))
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
            if fl.startswith('horizons_dv_'):
                continue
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
                'Lambda', 'Global', 'While', 'Delete', 'Assert', 'Raise', 'GeneratorExp', 'ListComp']
BANNED_CALLS = ['print', 'any', 'all', 'next', 'bytes', 'bytearray', 'format', 'exec', 'eval', 'open', 'input', 'min', 'max', 'sum',
                'sorted', 'reversed', 'enumerate', 'set']
for utype, name, code, oc, act in blocks:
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
                probs.append('true division "/" at line %d (use //)' % node.lineno)
            if isinstance(node, ast.FunctionDef):
                a = node.args
                if a.kwonlyargs or a.vararg or a.kwarg or a.defaults or node.decorator_list or node.returns or any(x.annotation for x in a.args):
                    probs.append('function %s has a signature feature not used by the live blocks' % node.name)
            if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex, bytes)):
                probs.append('float / bytes constant at line %d' % node.lineno)
        top = [type(n).__name__ + (':' + n.name if isinstance(n, ast.FunctionDef) else '') for n in tree.body]
        want = ['ImportFrom', 'FunctionDef:feastTurns', 'FunctionDef:news', 'FunctionDef:isPossible', 'FunctionDef:doOutcome',
                'FunctionDef:getDisplay', 'FunctionDef:getAIValue']
        if top != want:
            probs.append('module level is %s, expected %s' % (top, want))
        imp = tree.body[0]
        if not (isinstance(imp, ast.ImportFrom) and imp.module == 'CvPythonExtensions' and [x.name for x in imp.names] == ['CyGlobalContext', 'CyInterface', 'CyTranslator']):
            probs.append('first statement is not "from CvPythonExtensions import CyGlobalContext, CyInterface, CyTranslator"')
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
            if isinstance(n, ast.FunctionDef):
                for x in ast.walk(n):
                    if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id == 'unit' and x.attr == 'plot':
                        probs.append('%s uses unit.plot() - the DLL may evaluate another plot (isPossibleInPlot)' % n.name)
    check(not probs, '%s: nothing newer than Python 2.4, XML-safe, tab-indented, guarded' % name + (': ' + '; '.join(probs) if probs else ''))

# ------------------------------------------------------------------------------------------------ 3. API names
say('')
say('== 3. API calls against the DLL binding tables (receiver class inferred, argument count from the C++ declaration)')
BIND = {'CyUnit': ('CvPythonUnitLoader.cpp', 'CyUnit.h'), 'CyPlot': ('CvPythonPlotLoader.cpp', 'CyPlot.h'),
        'CyCity': ('CvPythonCityLoader.cpp', 'CyCity.h'), 'CyPlayer': ('CvPythonPlayerLoader.cpp', 'CyPlayer.h'),
        'CyGlobalContext': ('CvPythonGlobalContextLoader.cpp', 'CyGlobalContext.h'),
        'CyGame': ('CyGameInterface.cpp', 'CyGame.h'), 'CvGameSpeedInfo': ('CyInfoInterface2.cpp', 'CvInfos.h')}
NAME_CLASS = {'unit': 'CyUnit', 'plot': 'CyPlot', 'city': 'CyCity', 'gc': 'CyGlobalContext', 'tr': 'CyTranslator'}
RETURNS = {'getPlayer': 'CyPlayer', 'getGame': 'CyGame', 'getGameSpeedInfo': 'CvGameSpeedInfo', 'getPlotCity': 'CyCity'}
_src = {}


def src(f):
    if f not in _src:
        _src[f] = io.open(os.path.join(SRC, f), encoding='latin-1').read()
    return _src[f]


def recv_class(node):
    if isinstance(node, ast.Name):
        return NAME_CLASS.get(node.id)
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id in ('CyGlobalContext', 'CyInterface', 'CyTranslator'):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return RETURNS.get(node.func.attr)
    return None


def arity(cls, pyname):
    loader, header = BIND[cls]
    m = re.search(r'\.def\(\s*"%s"\s*,\s*&%s::(\w+)' % (re.escape(pyname), cls), src(loader))
    if not m:
        return None
    member = m.group(1)
    hdr = re.sub(r'/\*.*?\*/', '', src(header), flags=re.S)
    hdr = re.sub(r'//[^\n]*', '', hdr)
    if cls == 'CvGameSpeedInfo':
        i = hdr.index('class CvGameSpeedInfo')
        hdr = hdr[i:hdr.index('\nclass ', i + 10)]
    best = None
    for d in re.finditer(r'\b%s\s*\(([^;{}]*?)\)\s*(const)?\s*[;{]' % re.escape(member), hdr):
        params = [p for p in d.group(1).split(',') if p.strip() and p.strip() != 'void']
        mx = len(params)
        mn = len([p for p in params if '=' not in p])
        best = (mn, mx) if best is None else (min(best[0], mn), max(best[1], mx))
    return best


# CyInterface is bound by the closed-source exe: compare with live calls instead
live_addmessage = []
for r, d, fs in os.walk(os.path.join(MOD, 'Assets', 'Python')):
    for f in fs:
        if f.endswith('.py'):
            t = io.open(os.path.join(r, f), encoding='latin-1').read()
            for m in re.finditer(r'CyInterface\(\)\.addMessage\(([^\n]*)\)\s*$', t, re.M):
                live_addmessage.append((f, m.group(1)))
nargs = set()
for f, a in live_addmessage:
    depth, n = 0, 1
    for ch in a:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif ch == ',' and depth == 0:
            n += 1
    nargs.add(n)
check(nargs == {12} and len(live_addmessage) >= 5, 'CyInterface().addMessage: %d live calls in Assets/Python, all with 12 arguments (%s)'
      % (len(live_addmessage), ', '.join(sorted(set(f for f, a in live_addmessage))[:6])))
dcn = [a for f, a in live_addmessage if f == 'DynamicCivNames.py']
check(any('None' in a and 'getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")' in a for a in dcn),
      'live precedent for None as sound and icon and an int colour from getInfoTypeForString("COLOR_HIGHLIGHT_TEXT"): DynamicCivNames.py')
live_gettext = 0
for r, d, fs in os.walk(os.path.join(MOD, 'Assets', 'Python')):
    for f in fs:
        if f.endswith('.py'):
            t = io.open(os.path.join(r, f), encoding='latin-1').read()
            live_gettext += len(re.findall(r'CyTranslator\(\)\.getText\("TXT_KEY_\w+",\s*\([^()]*\)\)', t))
check(live_gettext >= 20, 'CyTranslator().getText(key, (args)): %d live calls of that shape in Assets/Python (CyTranslator is bound by the exe)' % live_gettext)
seen_calls = {}
for utype, name, code, oc, act in blocks:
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
        n = len(node.args)
        if cls == 'CyInterface':
            if meth != 'addMessage' or n != 12:
                probs.append('CyInterface.%s with %d arguments' % (meth, n))
            else:
                seen_calls['CyInterface.addMessage/12'] = (12, 12)
            continue
        if cls == 'CyTranslator':
            if meth != 'getText' or n != 2 or not isinstance(node.args[1], ast.Tuple):
                probs.append('CyTranslator.%s with %d arguments (want getText(key, tuple))' % (meth, n))
            else:
                seen_calls['CyTranslator.getText/2'] = (2, 2)
            continue
        ar = arity(cls, meth)
        if ar is None:
            probs.append('%s.%s is not bound to Python in %s' % (cls, meth, BIND[cls][0]))
        elif node.keywords or not (ar[0] <= n <= ar[1]):
            probs.append('%s.%s called with %d arguments, C++ takes %d..%d' % (cls, meth, n, ar[0], ar[1]))
        else:
            seen_calls['%s.%s/%d' % (cls, meth, n)] = ar
    check(not probs, '%s: every call exists in the DLL on that class with that many arguments' % name + (': ' + '; '.join(probs) if probs else ''))
say('  calls used: ' + ', '.join(sorted(seen_calls)))
check('std::wstring getCivilizationAdjective(int iForm) const;' in src('CyPlayer.h') and 'std::wstring CyCity::getName() const' in src('CyCity.cpp'),
      'the civilization adjective and the city name come back as std::wstring (= unicode): the message is concatenated from unicode only')

# ------------------------------------------------------------------------------------------------ 4. structure and numbers
say('')
say('== 4. Action / Outcome structure and the numbers inside the Python')
ALLOWED = {'OutcomeType', 'iChance', 'Commerces', 'PythonName', 'Python'}
for (key, n, cult, years, star, ly), (utype, name, code, oc, act) in zip(DESIGN, blocks):
    check(utype == 'UNIT_HZ_SEEDSHIP_' + key, '%s is the ship of the design in this position' % utype)
    ok = (child(act, 'MissionType').text == 'MISSION_HZ_DEPART' and not [x for x in act.iter() if ln(x) == 'bKill']
          and child(act, 'iCost') is None)
    check(ok, '%s: MISSION_HZ_DEPART, no bKill anywhere (the Action\'s default kill consumes the ship once), no gold cost' % key)
    com = child(oc, 'Commerces')
    ics = [x for x in com if ln(x) == 'iCommerce'] if com is not None else []
    vals = []
    for x in ics:
        a = child(x, 'Adapt')
        vals.append(('const', int(x.text)) if a is None else (child(a, 'ID').text, int(child(a, 'Constant').text)))
    ok = (child(oc, 'OutcomeType').text == 'OUTCOME_HZ_SEEDSHIP_DEPART' and child(oc, 'iChance').text == '100'
          and vals == [('const', 0), ('const', 0), ('ADAPT_DEFAULT', cult)] and set(ln(x) for x in oc) == ALLOWED)
    check(ok, '%s: OUTCOME_HZ_SEEDSHIP_DEPART, chance 100, native culture Adapt(ADAPT_DEFAULT, %d) to the city it stands in, nothing else native' % (key, cult))
    hallt = 'BUILDING_HZ_DEPARTURE_' + key
    ok = ("return city.getPopulation() - %d >= %d" % (n, KEEP) in code and "if %d > city.getPopulation() - %d:" % (KEEP, n) in code
          and "city.changePopulation(-%d)" % n in code and code.count('changePopulation') == 1
          and "getInfoTypeForString('%s')" % hallt in code and "getInfoTypeForString('BUILDING_HZ_WORLDSHIP_YARD')" in code
          and "iTurns = %d * " % FEAST in code)
    check(ok, '%s: Python constants = design (%d citizens leave, %d stay, both tested in isPossible AND doOutcome; hall %s; %d happy turns)' % (key, n, KEEP, hallt, FEAST))
    ok = ('city.getOwner() != unit.getOwner()' in code and code.count('city.isDisorder() or city.isOccupation()') == 1
          and 'not city.hasBuilding(iYard)' in code and 'not city.hasBuilding(iHall)' in code)
    check(ok, '%s: own city only, not in disorder or occupation, Worldship Yard present; the hall is never added twice' % key)
    i_pop = code.index('changePopulation(-')
    i_food = code.index('city.growthThreshold() // 2')
    check(i_food > i_pop and 'city.setFood(iHalf)' in code, '%s: the food store is capped at half the growth threshold AFTER the population change (the threshold of the smaller city)' % key)
    msg = ("tr.getText('TXT_KEY_HZ_DV_DEPARTURE_NEWS', (gc.getPlayer(iOwner).getCivilizationAdjective(0), tr.getText('TXT_KEY_UNIT_HZ_SEEDSHIP_%s', ()), city.getName(), %d, u\"%s\", u\"%s\", %d))" % (key, n, star, ly, years))
    check(msg in code and 'i != iOwner and gc.getPlayer(i).isAlive()' in code and 'range(gc.getMAX_PC_PLAYERS())' in code,
          '%s: news to every other living civilization: "...%s"' % (key, msg.strip()[:60]))
    u = uinfo[utype]
    g = lambda tag: (child(u, tag).text if child(u, tag) is not None else None)
    ais = [x.text for x in u.iter() if ln(x) == 'UnitAIType']
    kids = [ln(c) for c in u]
    check(kids[0] == 'Type' and kids[1] == 'iMaxGlobalInstances' and g('iMaxGlobalInstances') == '1',
          '%s: iMaxGlobalInstances 1 directly after Type (the world limit counts units ever created)' % key)
    check(g('DefaultUnitAI') == 'UNITAI_MERCHANT' and ais == ['UNITAI_MERCHANT'] and g('iAdvancedStartCost') == '-1'
          and child(u, 'Capture') is None and g('iCombat') is None and child(u, 'PropertyManipulators') is None,
          '%s: UNITAI_MERCHANT only (AI_unitValue 0: the AI never trains it), no combat, no Capture (a defeated ship is destroyed), not in advanced start' % key)

# the AI: UNITAI_MERCHANT is never valid in CvPlayerAI::AI_unitValue, AI_outcomeMission only for workers / subdued animals
pai = src('CvPlayerAI.cpp')
m = re.search(r'case UNITAI_ARTIST:\s*case UNITAI_SCIENTIST:\s*case UNITAI_GENERAL:\s*case UNITAI_GREAT_HUNTER:\s*case UNITAI_GREAT_ADMIRAL:\s*case UNITAI_MERCHANT:\s*case UNITAI_ENGINEER:\s*case UNITAI_SPY:\s*\{\s*break;\s*\}', pai)
check(m is not None, 'CvPlayerAI::AI_unitValue: UNITAI_MERCHANT leaves bValid false -> value 0 (the AI never trains a seedship)')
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
            continue
        prev = [d for d in defs if d[0] < cm.start()]
        callers.add('%s:%s' % (f, prev[-1][1] if prev else '?'))
check(callers == {'CvUnitAI.cpp:AI_workerMove', 'CvUnitAI.cpp:AI_subduedAnimalMove'},
      'AI_outcomeMission is called only from AI_workerMove and AI_subduedAnimalMove (an AI never departs): ' + ', '.join(sorted(callers)))
cc = src('CvCity.cpp')
check(re.search(r'void CvCity::changePopulation\(int iChange\)\s*\{\s*setPopulation\(getPopulation\(\) \+ iChange\);', cc) is not None,
      'CvCity::changePopulation = setPopulation(pop + n) with no lower clamp: the Python keeps the city at %d or more itself' % KEEP)
check('while (extraPopulation() < 0)' in src('CvCityAI.cpp'),
      'CvCityAI::AI_assignWorkingPlots removes the worst citizens until the work force fits the new population (worked plots and specialists of the departed)')

gt = io.open(os.path.join(AX, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DV_CIV4GameText.xml'), encoding='utf-8').read()
m = re.search(r'<Tag>TXT_KEY_HZ_DV_DEPARTURE_NEWS</Tag>\s*<English>([^<]*)</English>', gt)
st = io.open(os.path.join(HERE, 'stub_test.py'), encoding='ascii').read()
check(m is not None and ("NEWS_TEXT = '%s'" % m.group(1)) in st,
      'the stub fills the very news text of the text file: ' + (m.group(1)[:70] if m else 'TXT_KEY_HZ_DV_DEPARTURE_NEWS missing'))

# ------------------------------------------------------------------------------------------------ 5. stub tests
say('')
say('== 5. stub test (fake unit / plot / city / player / game / interface objects)')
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
