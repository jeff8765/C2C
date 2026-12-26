# -*- coding: utf-8 -*-
"""Checker of batch AY (the Great Survey): the rules hz_validate.py cannot know.   python verify_ay.py

 1. HzAtlas.py name tables == ROUND6_GUIDE.md tables AN (28) and AS (18); quota table == the guide and covers every
    WorldInfo Type of XML/GameInfo/CIV4WorldInfo.xml; if batches AN / AS are staged, their FeatureInfo Types match
 2. the trigger / events: global, not recurring, iWeight -1, the Python names; choice 2 has no effect at all
 3. every Python name in the XML is defined in CvRandomEventInterface.py AS PATCHED (in memory) and the HzAtlas
    function each wrapper calls exists
 4. texts: every TXT_KEY HzAtlas uses is defined, ASCII only, no < > &, no % except placeholders, and the placeholders
    match the arguments HzAtlas passes
 5. Python 2.4 screen (syntax tree) of HzAtlas.py and of the inserted blocks; the authoritative test is the compile
    inside python24.dll (py_check/run_tests_ay.py)
 6. art_AY.tsv: the one event picture the trigger names
 7. apply_core_patch_ay.py: every anchor found exactly once in the live files (or the block already applied)
"""
import ast, glob, importlib.util, io, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AY = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AY))
MOD = os.path.dirname(HZ)
ATLAS = os.path.join(AY, 'Python', 'Contrib', 'HzAtlas.py')
TRIG = os.path.join(AY, 'Modules', 'Horizons', 'Horizons_AY_CIV4EventTriggerInfos.xml')
EVTS = os.path.join(AY, 'Modules', 'Horizons', 'Horizons_AY_CIV4EventInfos.xml')
TEXT = os.path.join(AY, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AY_CIV4GameText.xml')
ART = os.path.join(AY, 'art_AY.tsv')
GUIDE = os.path.join(HZ, 'content', 'ROUND6_GUIDE.md')
WORLD = os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4WorldInfo.xml')
BAD = []
N = [0]


def check(cond, what):
    N[0] += 1
    print(('  ok    ' if cond else '  FAIL  ') + what)
    if not cond:
        BAD.append(what)


def ln(e):
    if not isinstance(e.tag, str):
        return None        # comments, processing instructions
    return etree.QName(e).localname


def kids(e):
    return [c for c in e if isinstance(c.tag, str)]


def txt(e):
    return (e.text or '').strip() if e is not None else None


def load_patch_module():
    spec = importlib.util.spec_from_file_location('apply_core_patch_ay', os.path.join(HERE, 'apply_core_patch_ay.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def guide_names(section):
    lines = io.open(GUIDE, encoding='utf-8').read().split('\n')
    out, on = [], False
    for l in lines:
        if l.startswith('### '):
            on = l.startswith('### ' + section + ' ')
            continue
        if on and l.startswith('| ') and not l.startswith('| NAME') and not l.startswith('|---'):
            out.append(l.split('|')[1].strip())
    return out


def atlas_consts():
    tree = ast.parse(io.open(ATLAS, encoding='latin-1').read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except Exception:
                pass
    funcs = set(n.name for n in tree.body if isinstance(n, ast.FunctionDef))
    return out, funcs, tree


def main():
    consts, funcs, tree = atlas_consts()
    src = io.open(ATLAS, encoding='latin-1').read()

    print('== 1. name and quota tables')
    an, as_ = guide_names('AN'), guide_names('AS')
    check(list(consts['EARTH_NAMES']) == an and len(an) == 28, 'EARTH_NAMES == guide table AN (%d names, same order)' % len(an))
    check(list(consts['SPACE_NAMES']) == as_ and len(as_) == 18, 'SPACE_NAMES == guide table AS (%d names, same order)' % len(as_))
    check(not set(an) & set(as_), 'no name in both tables')
    check(consts['PREFIX'] == 'FEATURE_PLATY_HZ_NW_', 'PREFIX is FEATURE_PLATY_HZ_NW_ (guide naming table)')
    q = consts['EARTH_QUOTA']
    check(q == {'WORLDSIZE_DUEL': 8, 'WORLDSIZE_TINY': 12, 'WORLDSIZE_SMALL': 16, 'WORLDSIZE_STANDARD': 20,
                'WORLDSIZE_LARGE': 24}, 'quota Duel 8 / Tiny 12 / Small 16 / Standard 20 / Large 24 (guide, AY)')
    wt = [txt(e) for e in etree.parse(WORLD).getroot().iter() if ln(e) == 'Type']
    check(set(q) | set(consts['EARTH_ALL_SIZES']) == set(wt),
          'every WorldInfo Type is covered (quota or "all"): %s' % ', '.join(wt))
    check(set(consts['EARTH_ALL_SIZES']) == {'WORLDSIZE_HUGE', 'WORLDSIZE_GIANT', 'WORLDSIZE_GIGANTIC'},
          'Huge and larger get all of them')
    for b, names in (('AN', an), ('AS', as_)):
        f = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4FeatureInfos.xml' % b)
        if not os.path.exists(f):
            print('  --    batch %s not staged yet: its FeatureInfo Types cannot be compared' % b)
            continue
        infos = [e for e in etree.parse(f).getroot().iter() if ln(e) == 'FeatureInfo']
        types = [txt(kids(e)[0]) for e in infos]
        check(sorted(types) == sorted('FEATURE_PLATY_HZ_NW_' + n for n in names), 'batch %s Types == the table' % b)
        nocity = [txt(kids(e)[0]) for e in infos if not [c for c in kids(e) if ln(c) == 'bNoCity' and txt(c) == '1']]
        check(not nocity, 'batch %s: every wonder has bNoCity 1 %s' % (b, nocity or ''))

    print('== 2. trigger and events')
    trs = [e for e in etree.parse(TRIG).getroot().iter() if ln(e) == 'EventTriggerInfo']
    evs = [e for e in etree.parse(EVTS).getroot().iter() if ln(e) == 'EventInfo']
    check(len(trs) == 1 and len(evs) == 3, 'one trigger, three events')
    t = dict((ln(c), c) for c in kids(trs[0]))
    check(txt(t['Type']) == 'EVENTTRIGGER_HZ_GREAT_SURVEY', 'trigger Type')
    check(txt(t.get('iWeight')) == '-1' and txt(t.get('bGlobal')) == '1' and txt(t.get('bRecurring')) == '0' and
          txt(t.get('iPercentGamesActive')) == '100', 'iWeight -1, bGlobal 1, bRecurring 0, iPercentGamesActive 100')
    check(txt(t.get('PythonCanDo')) == 'hzAtlasCanDoSurvey' and 'PythonCallback' not in t, 'trigger PythonCanDo hzAtlasCanDoSurvey, no trigger callback')
    plotty = [k for k in ('bPickCity', 'iNumPlotsRequired', 'FeaturesRequired', 'TerrainsRequired', 'bPickPlayer',
                          'OrPreReqs', 'AndPreReqs', 'ObsoleteTechs', 'BuildingsRequired', 'UnitsRequired') if k in t]
    check(not plotty, 'no city / plot / player / tech condition (the Python decides alone) %s' % (plotty or ''))
    check([txt(c) for c in kids(t['Events'])] == ['EVENT_HZ_GREAT_SURVEY_1', 'EVENT_HZ_GREAT_SURVEY_3',
                                                   'EVENT_HZ_GREAT_SURVEY_2'],
          'choices in the popup order 1, 3, 2 (CvDLLButtonPopup.cpp 2357-2366 and AI_chooseEvent follow the list)')
    check(txt(t.get('EventArt')) == 'Art/Event_Images/Horizons/hz_great_survey.dds', 'EventArt hz_great_survey')
    byType = dict((txt([c for c in kids(e) if ln(c) == 'Type'][0]), dict((ln(c), c) for c in kids(e))) for e in evs)
    e1 = byType['EVENT_HZ_GREAT_SURVEY_1']
    e2 = byType['EVENT_HZ_GREAT_SURVEY_2']
    e3 = byType['EVENT_HZ_GREAT_SURVEY_3']
    for nm, e in (('1', e1), ('3', e3)):
        check(txt(e['PythonCallback']) == 'hzAtlasDoSurvey' and txt(e['PythonHelp']) == 'hzAtlasSurveyHelp' and
              txt(e['PythonCanDo']) == 'hzAtlasCanCommission', 'choice %s: callback, help, can-do (the same three '
              'entry points; HzAtlas tells the choices apart by the event id)' % nm)
        allowed = {'Type', 'Description', 'bGlobal', 'PythonCallback', 'PythonCanDo', 'PythonHelp', 'Button', 'iAIValue'}
        check(set(e) <= allowed, 'choice %s has no XML effect (no gold): %s' % (nm, sorted(set(e) - allowed)))
    check(set(e2) == {'Type', 'Description', 'bGlobal', 'Button', 'iAIValue'}, 'choice 2: no effect, no Python (always possible)')
    check(txt(e1['bGlobal']) == '1' and txt(e2['bGlobal']) == '1' and txt(e3['bGlobal']) == '1',
          'all three events bGlobal 1 (every civilization records the answer)')
    check(consts.get('EVENT_COMMISSION') == 'EVENT_HZ_GREAT_SURVEY_1' and consts.get('EVENT_RESERVES') == 'EVENT_HZ_GREAT_SURVEY_3',
          'HzAtlas EVENT_COMMISSION / EVENT_RESERVES name the staged events')

    print('== 2b. reserves (choice 3): HzAtlas constants against the XML')
    fl = {}
    for b in ('AN', 'AS'):
        fx = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4FeatureInfos.xml' % b)
        if not os.path.exists(fx):
            print('  --    batch %s not staged: its flags not compared' % b)
            continue
        for e in etree.parse(fx).getroot().iter():
            if ln(e) == 'FeatureInfo':
                tags = dict((ln(c), txt(c)) for c in kids(e))
                fl[tags['Type'][len('FEATURE_PLATY_HZ_NW_'):]] = tags
    if fl:
        check(sorted(fl) == sorted(list(consts['EARTH_NAMES']) + list(consts['SPACE_NAMES'])),
              'the flag lists are compared over all %d staged wonders (AN + AS)' % len(fl))
        for const, tag in (('HZ_NO_COAST', 'bNoCoast'), ('HZ_COASTAL_ONLY', 'bCoastalOnly'), ('HZ_NO_ADJACENT', 'bNoAdjacent')):
            want = sorted(n for n, tags in fl.items() if tags.get(tag) == '1')
            check(sorted(consts.get(const, ())) == want, '%s == the wonders with %s %s' % (const, tag, want))
        want = sorted(n for n, tags in fl.items() if tags.get('bNoBonus') != '1')
        check(sorted(consts.get('HZ_BONUS_ALLOWED', ())) == want, 'HZ_BONUS_ALLOWED == the wonders without bNoBonus %s' % want)
    # no put-back path: the only improvement change HzAtlas may make is a removal
    calls = re.findall(r'setImprovementType\(([^)]*)\)', src)
    check(calls == ['-1'], 'HzAtlas never re-adds an improvement: its only setImprovementType call is (-1) %s' % calls)
    live = {}
    for f in [os.path.join(MOD, 'Assets', 'XML', 'Terrain', 'CIV4FeatureInfos.xml')] + glob.glob(
            os.path.join(MOD, 'Assets', 'Modules', '**', '*CIV4FeatureInfos.xml'), recursive=True):
        for e in etree.parse(f, etree.XMLParser(remove_comments=True)).getroot().iter():
            if ln(e) == 'FeatureInfo':
                live[txt(kids(e)[0])] = 1
    veg = list(consts.get('RESERVE_VEGETATION', ()))
    check(len(veg) == 10 and all(v in live for v in veg) and not [v for v in veg if '_PLATY_' in v],
          'RESERVE_VEGETATION: the 10 vegetation features of the brief, all in the live XML, no natural wonder %s'
          % [v for v in veg if v not in live])
    imps = []
    for f in [os.path.join(MOD, 'Assets', 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')] + glob.glob(
            os.path.join(MOD, 'Assets', 'Modules', '**', '*CIV4ImprovementInfos.xml'), recursive=True):
        for e in etree.parse(f, etree.XMLParser(remove_comments=True)).getroot().iter():
            if ln(e) == 'ImprovementInfo':
                imps.append(e)
    perm = [txt(kids(e)[0]) for e in imps if [c for c in kids(e) if ln(c) == 'bPermanent' and txt(c) == '1']]
    check(not perm, 'no improvement of the live XML is bPermanent (%d read; isPermanent has no Python binding) %s'
          % (len(imps), perm))
    fmv = [txt(kids(e)[0]) for e in imps for c in e.iter() if ln(c) == 'FeatureType' and (txt(c) or '').startswith('FEATURE_PLATY_HZ_')]
    check(not fmv, 'no improvement lists a Horizons wonder in FeatureMakesValids (so any improvement blocks canHaveFeature) %s' % fmv)

    print('== 3. Python names: patched CvRandomEventInterface.py -> HzAtlas')
    P = load_patch_module()
    plan = dict((rel, new) for rel, path, raw, crlf, s, new, states in P.plan(MOD))
    rei = plan['Assets/Python/EntryPoints/CvRandomEventInterface.py']
    defs = set(re.findall(r'^def (\w+)\(argsList\):', rei, re.M))
    names = [txt(t['PythonCanDo']), txt(e1['PythonCallback']), txt(e1['PythonHelp']), txt(e1['PythonCanDo'])]
    for n in names:
        check(n in defs and rei.count('\ndef %s(' % n) == 1, '%s defined once in the patched CvRandomEventInterface.py' % n)
    called = re.findall(r'return HzAtlas\.(\w+)\(argsList\)|\tHzAtlas\.(\w+)\(argsList\)', rei)
    called = [a or b for a, b in called]
    check(sorted(called) == sorted(['canDoSurvey', 'canCommission', 'doSurvey', 'getSurveyHelp', 'storyTurn']) and
          all(c in funcs for c in called), 'the wrappers call HzAtlas.%s - all defined' % ', '.join(called))
    check('HzAtlas.isNaturalWonderPlot(pPlot)' in rei and 'isNaturalWonderPlot' in funcs, 'volcano guard calls HzAtlas.isNaturalWonderPlot')
    nw = plan['Assets/Python/Platyping/NaturalWonders.py']
    check('HzAtlas.earthPlan()' in nw and 'earthPlan' in funcs and 'earthQuotaSkips' in funcs,
          'NaturalWonders.py calls HzAtlas.earthPlan (earthQuotaSkips kept for a not yet upgraded first version)')
    others = [n for n in re.findall(r'^def (hzAtlas\w*)', rei, re.M)]
    check(sorted(others) == sorted(names + ['hzAtlasStoryTurn']), 'appended: the survey wrappers + hzAtlasStoryTurn, nothing else: %s' % others)
    ws = re.search(r'def hzAtlasStoryTurn\(argsList\):\n\ttry:\n\t\timport HzAtlas\n\texcept:\n\t\treturn True\n', rei)
    check(ws is not None, 'hzAtlasStoryTurn returns True if HzAtlas cannot be imported')
    pace = consts.get('STORY_PACE')
    check(pace == (('EVENTTRIGGER_HZ_AV_', 12, 1), ('EVENTTRIGGER_HZ_AO_', 30, 2)),
          'STORY_PACE: AV period 12 step 1, AO 30 step 2 (review A); AX letters timed from the departure')
    letters = list(consts.get('AX_LETTERS', ()))
    check(len(letters) == 8 and consts.get('AX_SPACING') == 12, 'AX_LETTERS: 8 letters, 12 turns apart')
    fx = os.path.join(HZ, 'staging', 'AX', 'Modules', 'Horizons', 'Horizons_AX_CIV4EventTriggerInfos.xml')
    if os.path.exists(fx):
        axTypes = [txt(kids(e)[0]) for e in etree.parse(fx).getroot().iter() if ln(e) == 'EventTriggerInfo']
        check(axTypes == letters, 'AX_LETTERS == the staged AX triggers in file order %s' % ('' if axTypes == letters else axTypes))
    halls = list(consts.get('AX_HALLS', ()))
    fb = os.path.join(HZ, 'staging', 'AX', 'Modules', 'Horizons', 'Horizons_AX_CIV4BuildingInfos.xml')
    if os.path.exists(fb):
        bTypes = set(txt(kids(e)[0]) for e in etree.parse(fb).getroot().iter() if ln(e) == 'BuildingInfo')
        check(len(halls) == 6 and set(halls) <= bTypes, 'AX_HALLS: the six Departure Halls exist in staged AX %s'
              % sorted(set(halls) - bTypes))
    # the staged story triggers that ask for the pacer: right prefix, iWeight -1, not recurring
    for b in ('AV', 'AW', 'AO', 'AX'):
        f = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % b)
        if not os.path.exists(f):
            print('  --    batch %s not staged' % b)
            continue
        trs = [dict((ln(c), c) for c in kids(e)) for e in etree.parse(f).getroot().iter() if ln(e) == 'EventTriggerInfo']
        paced = [t for t in trs if txt(t.get('PythonCanDo')) == 'hzAtlasStoryTurn']
        bad = [txt(t['Type']) for t in paced if not (txt(t['Type']).startswith(tuple(p for p, a, s in pace)) or
                                                    txt(t['Type']) in letters) or
               txt(t.get('iWeight')) != '-1' or txt(t.get('bRecurring')) == '1']
        print('  info  batch %s: %d of %d triggers use hzAtlasStoryTurn' % (b, len(paced), len(trs)))
        check(not bad, 'batch %s: every paced trigger has a paced prefix, iWeight -1, not recurring %s' % (b, bad or ''))

    print('== 4. texts')
    root = etree.parse(TEXT).getroot()
    texts = dict((txt([c for c in kids(e) if ln(c) == 'Tag'][0]), [c for c in kids(e) if ln(c) == 'English'][0].text)
                 for e in root if isinstance(e.tag, str) and ln(e) == 'TEXT')
    used = set(re.findall(r'"(TXT_KEY_\w+)"', src))
    check(used <= set(texts), 'every key HzAtlas uses is defined: %s' % sorted(used))
    for k in ('TXT_KEY_EVENT_TRIGGER_HZ_GREAT_SURVEY_1', 'TXT_KEY_EVENT_HZ_GREAT_SURVEY_1', 'TXT_KEY_EVENT_HZ_GREAT_SURVEY_2'):
        check(k in texts, '%s defined' % k)
    for k, v in sorted(texts.items()):
        ok = all(ord(ch) < 128 for ch in v) and not re.search('[<>&]', v) and '%' not in re.sub(r'%[ds]\d', '', v)
        check(ok, '%s: ASCII, no < > &, no bare percent' % k)
    want = {'TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP': ['%d1'], 'TXT_KEY_HZ_ATLAS_SURVEY_DONE': ['%d1', '%d2'],
            'TXT_KEY_HZ_ATLAS_SURVEY_NONE': [], 'TXT_KEY_HZ_ATLAS_CHARTED': ['%s1'],
            'TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP': ['%d1'],
            'TXT_KEY_HZ_ATLAS_SURVEY_DONE_RESERVES': ['%d1', '%d2', '%d3', '%d4']}
    for k, ph in want.items():
        check(sorted(set(re.findall(r'%[ds]\d', texts[k]))) == ph, '%s placeholders %s' % (k, ph))
    # the argument tuples HzAtlas passes
    nargs = {}
    for n in ast.walk(tree):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'getText' and
                len(n.args) == 2 and isinstance(n.args[0], ast.Constant) and isinstance(n.args[1], ast.Tuple)):
            nargs[n.args[0].value] = len(n.args[1].elts)
    check(nargs == {'TXT_KEY_HZ_ATLAS_SURVEY_DONE': 2, 'TXT_KEY_HZ_ATLAS_SURVEY_NONE': 0, 'TXT_KEY_HZ_ATLAS_CHARTED': 1,
                    'TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP': 1, 'TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP': 1,
                    'TXT_KEY_HZ_ATLAS_SURVEY_DONE_RESERVES': 4},
          'HzAtlas passes as many arguments as each text has placeholders %s' % nargs)
    words = len(texts['TXT_KEY_EVENT_TRIGGER_HZ_GREAT_SURVEY_1'].split())
    check(60 <= words <= 110, 'popup text %d words' % words)

    print('== 5. Python 2.4 screen')
    blocks = []
    for rel, anchor, where, text in [(p[0], p[2], p[3], p[4]) for p in P.PATCHES]:
        blocks.append(text)
    for name, code in [('HzAtlas.py', src)] + [('inserted block %d' % (i + 1), b) for i, b in enumerate(blocks)]:
        probs = screen24(code, name.startswith('inserted'))
        check(not probs, '%s: nothing newer than Python 2.4 %s' % (name, probs or ''))
    lines = src.split('\n')
    check(not [l for l in lines if l[:1] == ' '], 'HzAtlas.py: indentation by tabs only')

    print('== 6. art')
    rows = [l.split('\t') for l in io.open(ART, encoding='utf-8').read().strip().split('\n')]
    check(rows[0] == ['id', 'kind', 'subject', 'brief'] and len(rows) == 2 and rows[1][:2] == ['hz_great_survey', 'event'],
          'art_AY.tsv: header id kind subject brief, one event row hz_great_survey')

    print('== 7. patch anchors on the live files')
    for rel, path, raw, crlf, s, new, states in P.plan(MOD):
        for label, st in states:
            check(st in ('pending', 'applied') or st.startswith('upgrade'), '%s / %s: %s' % (os.path.basename(rel), label, st))

    print('')
    print('verify_ay: %d checks, %s' % (N[0], 'all passed' if not BAD else '%d FAILED' % len(BAD)))
    return 1 if BAD else 0


def screen24(code, dedent):
    """Constructs Python 2.4 does not have (2.5+: conditional expression, with, try/except/finally in one statement,
    any/all; 2.6+: str.format, except-as, class decorators, b'' ...; 2.7+/3: set and dict comprehensions, set literals)."""
    if dedent:
        # blocks inside a function or method are indented: put them under "if 1:" blocks so that they parse
        code = 'if 1:\n if 1:\n  if 1:\n' + '\n'.join('\t\t\t' + l if l else l for l in code.split('\n'))
    probs = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return ['does not parse as Python 3 either: %s' % e]
    for n in ast.walk(tree):
        if isinstance(n, ast.IfExp):
            probs.append('conditional expression line %d' % n.lineno)
        elif isinstance(n, ast.With):
            probs.append('with line %d' % n.lineno)
        elif isinstance(n, (ast.SetComp, ast.DictComp, ast.Set)):
            probs.append('set / dict comprehension or set literal line %d' % n.lineno)
        elif isinstance(n, ast.Try) and n.handlers and n.finalbody:
            probs.append('try / except / finally in one statement line %d' % n.lineno)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            probs.append('except ... as line %d' % n.lineno)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ('any', 'all', 'print', 'next', 'bin', 'format'):
            probs.append('%s() line %d' % (n.func.id, n.lineno))
        elif isinstance(n, ast.Attribute) and n.attr == 'format':
            probs.append('.format line %d' % n.lineno)
        elif isinstance(n, ast.JoinedStr):
            probs.append('f-string line %d' % n.lineno)
        elif isinstance(n, ast.ClassDef) and n.decorator_list:
            probs.append('class decorator line %d' % n.lineno)
        elif isinstance(n, ast.ImportFrom) and n.level:
            probs.append('relative import line %d' % n.lineno)
        elif isinstance(n, ast.Constant) and isinstance(n.value, bytes):
            probs.append("b'' literal line %d" % n.lineno)
        elif isinstance(n, (ast.Nonlocal, ast.AsyncFunctionDef, ast.Await)):
            probs.append('Python 3 construct line %d' % n.lineno)
        elif isinstance(n, ast.arguments) and (n.kwonlyargs or getattr(n, 'posonlyargs', None)):
            probs.append('keyword-only / positional-only arguments')
    return probs


if __name__ == '__main__':
    sys.exit(main())
