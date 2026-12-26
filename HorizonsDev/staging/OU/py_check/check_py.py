# -*- coding: utf-8 -*-
"""Checks the Python embedded in Horizons_OU_CIV4UnitInfos.xml.   python check_py.py [--no24]

 1. extracts every <Python> block from the staged unit file and strips the XML indentation with a line-by-line port
    of the DLL's preparePython() (CvOutcome.cpp), then compares the result with py_check/<PythonName>.py
 2. screens the code for anything Python 2.4 does not have (syntax tree + text), and for characters XML would mangle
 3. looks every API call up in the DLL's own binding tables (CvPython*Loader.cpp) and compares the argument count
    with the C++ declaration (Cy*.h)
 4. checks the Action / Outcome structure around each block
 5. runs stub_test.py under Python 3 and - unless --no24 - inside the game's python24.dll (32-bit PowerShell host,
    the game is not started), and compares the two result files
Everything is written to py_check/check_output.txt as well.  Exit code 1 on any failure.
"""
import ast, io, os, re, subprocess, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OU = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OU))
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
UNITS = os.path.join(OU, 'Modules', 'Horizons', 'Horizons_OU_CIV4UnitInfos.xml')
LOG = []
BAD = []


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
say('== 1. blocks in ' + os.path.relpath(UNITS, OU))
root = etree.parse(UNITS).getroot()
blocks = []          # (unit type, python name, code, outcome element, action element)
for unit in root.iter():
    if ln(unit) != 'UnitInfo':
        continue
    utype = child(unit, 'Type').text
    acts = [a for a in unit.iter() if ln(a) == 'Action']
    check(len(acts) == 1, '%s has exactly one Action' % utype)
    for act in acts:
        for oc in act.iter():
            if ln(oc) != 'Outcome':
                continue
            py = child(oc, 'Python')
            nm = child(oc, 'PythonName')
            check(py is not None and nm is not None, '%s: Outcome has PythonName and Python' % utype)
            raw = py.text
            code, space = prepare_python(raw)
            check(raw.startswith('\n') and re.search(r'\n\t+$', raw) is not None, '%s: code starts on its own line and </Python> stands on its own line' % utype)
            check(set(space) == set('\t'), '%s: XML indentation is %d tabs, no spaces' % (utype, len(space)))
            blocks.append((utype, nm.text, code, oc, act))
names = [b[1] for b in blocks]
check(len(blocks) == 5 and len(set(names)) == 5, 'five blocks with five different PythonNames: ' + ', '.join(names))
for utype, name, code, oc, act in blocks:
    p = os.path.join(HERE, name + '.py')
    disk = io.open(p, encoding='ascii').read() if os.path.exists(p) else None
    check(disk is not None and disk == code + '\n', '%s: block of %s equals py_check/%s.py (%d lines)' % (name, utype, name, code.count('\n') + 1))
# module names must not shadow anything the game can import
taken = set()
for base in (os.path.join(MOD, 'Assets', 'Python'),):
    for r, d, fs in os.walk(base):
        for f in fs:
            if f.lower().endswith('.py'):
                taken.add(f[:-3].lower())
std = set(m.lower() for m in sys.builtin_module_names) | set(m.lower() for m in getattr(sys, 'stdlib_module_names', ()))
other = set()
for r, d, fs in os.walk(os.path.join(MOD, 'Assets')):
    for f in fs:
        if f.lower().startswith('horizons_ou_'):
            continue            # the installed copy of this very batch (the coordinator installs it for in-game runs)
        if f.lower().endswith('unitinfos.xml') or f.lower().endswith('unitcombatinfos.xml') or f.lower().endswith('promotioninfos.xml'):
            try:
                txt = io.open(os.path.join(r, f), encoding='latin-1').read()
            except IOError:
                continue
            other.update(m.lower() for m in re.findall(r'<PythonName>\s*([^<\s]+)\s*</PythonName>', txt))
for name in names:
    check(name.lower() not in taken and name.lower() not in std and name.lower() not in other,
          '%s: module name is free (no Assets/Python file, no standard module, no live PythonName)' % name)

# ------------------------------------------------------------------------------------------------ 2. Python 2.4 screen
say('')
say('== 2. Python 2.4 screen')
BANNED_NODES = ['IfExp', 'With', 'AsyncWith', 'JoinedStr', 'FormattedValue', 'SetComp', 'DictComp', 'Set', 'Nonlocal', 'Starred',
                'YieldFrom', 'Await', 'AsyncFunctionDef', 'AsyncFor', 'NamedExpr', 'Match', 'MatMult', 'Bytes', 'Ellipsis', 'ClassDef',
                'Lambda', 'Global', 'While', 'Delete', 'Assert', 'Raise']
BANNED_CALLS = ['print', 'any', 'all', 'next', 'bytes', 'bytearray', 'format', 'exec', 'eval', 'open', 'input', 'min', 'max', 'sum']
for utype, name, code, oc, act in blocks:
    probs = []
    try:
        code.encode('ascii')
    except UnicodeError:
        probs.append('non-ASCII character')
    for ch, why in (('<', 'XML markup'), ('&', 'XML entity'), ('#', "comment (the DLL's indentation stripper mistakes a leading comment for code)"),
                    ('`', 'backtick'), ('%', 'percent')):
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
        probs.append('last line is not an indented return (the live blocks end that way; the DLL compiles without a final newline)')
    if re.search(r'\bas\b', code) or re.search(r'^\s*print\b', code, re.M) or re.search(r'\bfinally\b', code) or '.format(' in code:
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
            if isinstance(node, ast.FunctionDef):
                a = node.args
                if a.kwonlyargs or a.vararg or a.kwarg or a.defaults or node.decorator_list or node.returns or any(x.annotation for x in a.args):
                    probs.append('function %s has a signature feature not used by the live blocks' % node.name)
            if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex, bytes)):
                probs.append('float / bytes constant at line %d' % node.lineno)
        top = [type(n).__name__ + (':' + n.name if isinstance(n, ast.FunctionDef) else '') for n in tree.body]
        want = ['ImportFrom', 'FunctionDef:isPossible'] + (['FunctionDef:doOutcome'] if 'Seed' in name else []) + ['FunctionDef:getDisplay', 'FunctionDef:getAIValue']
        if top != want:
            probs.append('module level is %s, expected %s' % (top, want))
        sig = dict((n.name, [x.arg for x in n.args.args]) for n in tree.body if isinstance(n, ast.FunctionDef))
        for fn, args in (('isPossible', 2), ('doOutcome', 4), ('getDisplay', 2), ('getAIValue', 2)):
            if fn in sig and len(sig[fn]) != args:
                probs.append('%s takes %d arguments, the DLL passes %d' % (fn, len(sig[fn]), args))
        for n in tree.body:
            if isinstance(n, ast.FunctionDef) and n.name in ('isPossible', 'doOutcome'):
                if not (len(n.body) == 1 and isinstance(n.body[0], ast.Try) and n.body[0].handlers and n.body[0].handlers[0].type is None):
                    probs.append('%s is not one try / bare except (an exception escaping it reaches the DLL)' % n.name)
    check(not probs, '%s: nothing newer than Python 2.4, XML-safe, tab-indented, guarded' % name + (': ' + '; '.join(probs) if probs else ''))

# ------------------------------------------------------------------------------------------------ 3. API names
say('')
say('== 3. API calls against the DLL binding tables')
KIND = {'unit': ('CvPythonUnitLoader.cpp', 'CyUnit'), 'plot': ('CvPythonPlotLoader.cpp', 'CyPlot'), 'city': ('CvPythonCityLoader.cpp', 'CyCity'),
        'player': ('CvPythonPlayerLoader.cpp', 'CyPlayer'), 'gc': ('CvPythonGlobalContextLoader.cpp', 'CyGlobalContext')}
_src = {}


def src(f):
    if f not in _src:
        _src[f] = io.open(os.path.join(SRC, f), encoding='latin-1').read()
    return _src[f]


def arity(cls, pyname):
    """(min, max) number of arguments of the C++ member bound to Python name pyname, or None."""
    m = re.search(r'\.def\(\s*"%s"\s*,\s*&%s::(\w+)' % (re.escape(pyname), cls), src(KIND_FILE[cls]))
    if not m:
        return None
    member = m.group(1)
    hdr = re.sub(r'/\*.*?\*/', '', src(cls + '.h'), flags=re.S)
    hdr = re.sub(r'//[^\n]*', '', hdr)
    best = None
    for d in re.finditer(r'\b%s\s*\(([^;{}]*?)\)\s*(const)?\s*[;{]' % re.escape(member), hdr):
        params = [p for p in d.group(1).split(',') if p.strip() and p.strip() != 'void']
        mx = len(params)
        mn = len([p for p in params if '=' not in p])
        best = (mn, mx) if best is None else (min(best[0], mn), max(best[1], mx))
    return best


KIND_FILE = dict((v[1], v[0]) for v in KIND.values())
seen_calls = {}
for utype, name, code, oc, act in blocks:
    tree = ast.parse(code, name)
    probs = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        recv, meth = node.func.value, node.func.attr
        if isinstance(recv, ast.Name) and recv.id in KIND:
            kind = recv.id
        elif isinstance(recv, ast.Call) and isinstance(recv.func, ast.Name) and recv.func.id == 'CyGlobalContext':
            kind = 'gc'
        elif isinstance(recv, ast.Call) and isinstance(recv.func, ast.Attribute) and recv.func.attr == 'getPlayer':
            kind = 'player'
        elif isinstance(recv, ast.Name) and recv.id == 'traceback' and meth == 'print_exc':
            continue
        else:
            probs.append('call on an unknown receiver: .%s at line %d' % (meth, node.lineno))
            continue
        cls = KIND[kind][1]
        ar = arity(cls, meth)
        n = len(node.args)
        if ar is None:
            probs.append('%s.%s is not bound to Python in %s' % (cls, meth, KIND[kind][0]))
        elif node.keywords or not (ar[0] <= n <= ar[1]):
            probs.append('%s.%s called with %d arguments, C++ takes %d..%d' % (cls, meth, n, ar[0], ar[1]))
        else:
            seen_calls['%s.%s/%d' % (cls, meth, n)] = ar
    check(not probs, '%s: every call exists in the DLL with that many arguments' % name + (': ' + '; '.join(probs) if probs else ''))
say('  calls used: ' + ', '.join(sorted(seen_calls)))

# ------------------------------------------------------------------------------------------------ 4. XML structure
say('')
say('== 4. Action / Outcome structure')
EXPECT = {'HzSeedHabitat': ('UNIT_HZ_HABITAT_SEEDSHIP', 'MISSION_PLANET_LAND', 'OUTCOME_UPGRADE_TO_PLANET_SETTLER', None),
          'HzSeedArk': ('UNIT_HZ_COLONY_ARK', 'MISSION_PLANET_LAND', 'OUTCOME_UPGRADE_TO_PLANET_SETTLER', None),
          'HzSeedSwarm': ('UNIT_HZ_SWARM_SEEDER', 'MISSION_PLANET_LAND', 'OUTCOME_UPGRADE_TO_PLANET_SETTLER', None),
          'HzLinerEmigrant': ('UNIT_HZ_EMIGRANT_LINER', 'MISSION_HZ_SETTLE_PASSENGERS', 'OUTCOME_JOIN_CITY_POPULATION', '3'),
          'HzLinerExodus': ('UNIT_HZ_EXODUS_FLEET', 'MISSION_HZ_SETTLE_PASSENGERS', 'OUTCOME_JOIN_CITY_POPULATION', '10')}
for utype, name, code, oc, act in blocks:
    e = EXPECT.get(name)
    boost = child(oc, 'iPopulationBoost')
    ok = (e is not None and e[0] == utype and child(act, 'MissionType').text == e[1] and child(oc, 'OutcomeType').text == e[2]
          and child(oc, 'iChance').text == '100' and (boost.text if boost is not None else None) == e[3]
          and child(act, 'bKill') is None and len([x for x in act.iter() if ln(x) == 'Outcome']) == 1)
    check(ok, '%s: %s, %s, chance 100, iPopulationBoost %s, the Action keeps the default bKill (unit is consumed)' % ((utype,) + tuple(e[1:3]) + (e[3],)))
    if e is not None and e[3] is not None:
        # liners: the food ceiling of isPossible must use the very number the XML adds (they live in different places)
        cmp = [n for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Compare) and isinstance(n.left, ast.Call)
               and isinstance(n.left.func, ast.Attribute) and n.left.func.attr == 'foodConsumption']
        okf = False
        if len(cmp) == 1 and len(cmp[0].ops) == 1 and isinstance(cmp[0].ops[0], ast.Gt):
            la = cmp[0].left.args
            rc = cmp[0].comparators[0]
            okf = (len(la) == 2 and isinstance(la[0], ast.Constant) and la[0].value is False
                   and isinstance(la[1], ast.Constant) and type(la[1].value) is int and la[1].value == int(e[3])
                   and isinstance(rc, ast.Call) and isinstance(rc.func, ast.Attribute) and rc.func.attr == 'getYieldRate'
                   and len(rc.args) == 1 and isinstance(rc.args[0], ast.Constant) and type(rc.args[0].value) is int and rc.args[0].value == 0)
        check(okf, '%s: food ceiling in isPossible is foodConsumption(False, %s) > getYieldRate(0) - the same number as iPopulationBoost' % (name, e[3]))

# no unit may be trapped where it can be built: every terrain it cannot enter, except the Sun, opens with a tech
# (review of 2026-11-12: a Habitat Seedship built in a trans-Neptunian city could not move)
for unit in root.iter():
    if ln(unit) != 'UnitInfo':
        continue
    imp = [c.text for c in unit.iter() if ln(c) == 'TerrainType' and ln(c.getparent()) == 'TerrainImpassableTypes']
    opens = dict((child(p, 'TerrainType').text, child(p, 'PassableTech').text) for p in unit.iter() if ln(p) == 'TerrainPassableTech')
    shut = [t for t in imp if t != 'TERRAIN_SUN' and t not in opens]
    check(not shut and 'TERRAIN_SUN' in imp, '%s: impassable %s; opened by tech: %s; never passable: %s' % (
        child(unit, 'Type').text, ', '.join(imp), ', '.join('%s (%s)' % kv for kv in sorted(opens.items())) or 'none',
        ', '.join(['TERRAIN_SUN'] + shut)))

# ------------------------------------------------------------------------------------------------ 4b. OH cross-check
say('')
say('== 4b. head-start buildings against the staged OH batch (informational if OH is not staged)')
oh_b = os.path.join(HZ, 'staging', 'OH', 'Modules', 'Horizons', 'Horizons_OH_CIV4BuildingInfos.xml')
oh_t = os.path.join(HZ, 'staging', 'OH', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_OH_CIV4GameText.xml')
my_t = os.path.join(OU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_OU_CIV4GameText.xml')


def texts(path):
    d = {}
    for t in etree.parse(path).getroot().iter():
        if ln(t) == 'TEXT':
            d[child(t, 'Tag').text] = child(t, 'English').text
    return d


if os.path.exists(oh_b) and os.path.exists(oh_t):
    oh = {}
    for b in etree.parse(oh_b, etree.XMLParser(remove_comments=True)).getroot().iter():
        if ln(b) == 'BuildingInfo':
            ncf = child(b, 'NewCityFree')
            free = [c.text for c in ncf.iter() if ln(c) == 'ID'] if ncf is not None else []

            def sub(tag):
                e = child(b, tag)
                return [c.text for c in e.iter() if ln(c) == 'BuildingType'] if e is not None else []
            # requirements that CvCity::checkBuildings keeps testing: a force-added building would arrive switched off
            cont = [t for t in ('Bonus', 'PrereqBonuses', 'bPrereqPower', 'bFreshWater', 'PrereqVicinityBonus', 'PrereqRawVicinityBonus')
                    if child(b, t) is not None and (len(child(b, t)) or (child(b, t).text or '').strip() not in ('', '0', 'NONE'))]
            oh[child(b, 'Type').text] = (child(b, 'Description').text, child(b, 'PrereqTech').text, child(b, 'iCost').text, free,
                                         child(b, 'iPrereqPopulation') is not None, child(b, 'ConstructCondition') is not None,
                                         cont, sub('PrereqInCityBuildings'), sub('ReplacementBuildings'))
    ohtext = texts(oh_t)
    mine = texts(my_t)
    for utype, name, code, oc, act in blocks:
        lits = [n.value for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.startswith('BUILDING_')]
        if not lits:
            continue
        missing = [b for b in lits if b not in oh]
        check(not missing, '%s: all %d head-start Types exist in staged OH' % (name, len(lits)) + (': missing ' + ', '.join(missing) if missing else ''))
        helptext = mine.get('TXT_KEY_%s_HELP' % utype, '')
        unnamed = [b for b in lits if b in oh and ohtext.get(oh[b][0], '?') not in helptext]
        check(not unnamed, '%s: the help text names every head-start building as OH names it' % utype + (': not named ' + ', '.join(unnamed) if unnamed else ''))
        gated = [b for b in lits if b in oh and (oh[b][4] or oh[b][5])]
        check(not gated, '%s: no head-start building has a population gate that changeHasBuilding would bypass or that would switch it off' % name
              + (': ' + ', '.join(gated) if gated else ''))
        cont = ['%s (%s)' % (b, '/'.join(oh[b][6])) for b in lits if b in oh and oh[b][6]]
        check(not cont, '%s: no head-start building has a continuous requirement (bonus, power, water) that would switch it off' % name
              + (': ' + ', '.join(cont) if cont else ''))
        order = ['%s before its prerequisite %s' % (b, p) for i, b in enumerate(lits) if b in oh for p in oh[b][7]
                 if p.startswith('BUILDING_HZ_') and p not in lits[:i]]
        check(not order, '%s: every in-city prerequisite of a head-start building stands earlier in the same list' % name
              + (': ' + ', '.join(order) if order else ''))
        repl = ['%s is replaced by %s' % (b, r) for b in lits if b in oh for r in oh[b][8] if r in lits]
        check(not repl, '%s: no head-start building replaces (and so disables) another one of the list' % name
              + (': ' + ', '.join(repl) if repl else ''))
        total = sum(int(oh[b][2]) for b in lits if b in oh)
        say('        %s: %d buildings worth %d hammers; free in any new orbital city (NewCityFree): %s' % (
            name, len(lits), total, ', '.join('%s at %s' % (ohtext.get(oh[b][0], b), '/'.join(oh[b][3])) for b in lits if b in oh and oh[b][3]) or 'none'))
else:
    say('  OH is not staged - skipped')

# ------------------------------------------------------------------------------------------------ 5. stub tests
say('')
say('== 5. stub test (fake unit / plot / city / player objects)')
stub = os.path.join(HERE, 'stub_test.py')
out3 = os.path.join(HERE, 'stub_out_py3.txt')
out24 = os.path.join(HERE, 'stub_out_py24.txt')
for p in (out3, out24):
    if os.path.exists(p):
        os.remove(p)
r = subprocess.run([sys.executable, stub, HERE, out3], capture_output=True, text=True)
t3 = io.open(out3, encoding='ascii').read() if os.path.exists(out3) else ''
check(r.returncode == 0 and 'RESULT: all' in t3, 'Python 3 run: ' + (t3.strip().split('\n')[-1] if t3 else 'no output ' + r.stderr[-400:]))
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
say('-- stub test output (%s) --' % ('python24.dll' if t24 else 'Python 3'))
for line in (t24 or t3).rstrip().split('\n'):
    say(line)
say('')
say('CHECK RESULT: ' + ('FAILED: %d' % len(BAD) if BAD else 'all checks passed'))
io.open(os.path.join(HERE, 'check_output.txt'), 'w', encoding='ascii', newline='\n').write('\n'.join(LOG) + '\n')
sys.exit(1 if BAD else 0)
