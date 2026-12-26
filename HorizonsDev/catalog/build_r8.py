# Round 8 "Crescendo" for the Horizons catalogue: read by build_data.py (which passes its globals as G).
#   early(G)  before the buildings are read: the 175 round-8 technologies of the pack's technology file (checked against
#             content\r8\TECH_PLAN_R8.tsv, the plan the weave installed) go into G['TECHS']; the display name of every
#             Type a round-8 file declares goes into G['R8_NAMES'].
#   build(G)  after every shared list is read: data['crescendo'] - technologies by thread and road, civics, the five
#             destinies and the Great Filters, units with their upgrade lines, promotions in their lines, religions,
#             corporations, Preparedness, specialists, espionage missions, animals, native cultures, improvements and
#             routes, re-homes and stories; every fact read from the installed files.
# Like build_data.py it stops on anything it does not know.
import os, re, sys, ast, csv, glob, hashlib, collections
import xml.etree.ElementTree as ET

FINDINGS = []   # things of the installed round the coordinator should know (printed, not on the page)


def _die(msg): raise SystemExit('round 8: ' + msg)
def _strip(t): return t.split('}')[-1]
def _kids(e): return [(_strip(c.tag), c) for c in e]
def _val(e): return (e.text or '').strip() if e is not None else ''
def _sha(p):
    with open(p, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()


def _cap(s): return s[:1].upper() + s[1:] if s else s


def era_type(s):
    s = (s or '').strip().upper()
    return s if s.startswith('C2C_ERA_') else ('C2C_ERA_GALACTIC' if s == 'STELLAR' else 'C2C_ERA_' + s)


THREADS = None      # tools\hz_r8.py: batch -> (word, name)
HZR8 = None


def _r8_files(G):
    """(path, batch, kind) of every installed module file of a round-8 batch (HeritageInfos.xml is WA's)."""
    out = []
    for f in G['hz_glob']('*.xml'):
        n = os.path.basename(f)
        if n == 'HeritageInfos.xml': out.append((f, 'WA', 'HeritageInfos')); continue
        m = re.match(r'^(zDepend_)?Horizons_([A-Z]{2})_(CIV4[A-Za-z]+?)(_[A-Za-z]+)?\.xml$', n)
        if not m or m.group(2) not in G['ROUND8'] or m.group(3) == 'CIV4ArtDefines': continue
        out.append((f, m.group(2), ('z:' if m.group(1) else '') + m.group(3)))
    return out


def entries(path, node=None):
    """[(Type, {tag: element}, element)] of the top-level entries of a module file (a real XML parser: comments are
    not content)."""
    out = []
    for e in ET.parse(path).getroot().iter():
        tg = _strip(e.tag)
        if (node and tg != node) or (not node and not tg.endswith('Info')): continue
        d = collections.OrderedDict(_kids(e))
        if 'Type' not in d: continue
        out.append((_val(d['Type']), d, e))
    return out


def early(G):
    global THREADS, HZR8
    tools = os.path.join(G['DEV'], 'tools')
    if tools not in sys.path: sys.path.insert(0, tools)
    import hz_r8
    HZR8 = hz_r8
    THREADS = hz_r8.THREADS
    if tuple(THREADS) != tuple(G['R8_THREADS']): _die('the thread order of hz_r8.py %s is not the builder\'s' % list(THREADS))
    TXT = G['TXT']
    R8P = G['R8PLAN']
    plan8 = collections.OrderedDict((t, r) for t, r in R8P.items() if r['round'] == '8')
    E = G['R8_TECH_ENTRIES']
    if set(E) != set(plan8): _die('installed round-8 technologies and the plan differ: %s' % sorted(set(E) ^ set(plan8)))
    # every name a round-8 file declares (Type -> its Description text)
    names = G['R8_NAMES']
    G['R8_FILES'] = _r8_files(G)
    for f, b, k in G['R8_FILES']:
        if k.startswith('z:'): continue
        for T, d, e in entries(f):
            if 'Description' not in d: continue    # spawns; WA's merge entries of live heritages
            key = _val(d['Description'])
            if key not in TXT: _die('%s: no text %s' % (T, key))
            if T in names and names[T] != TXT[key]: _die('%s is named twice: %s / %s' % (T, names[T], TXT[key]))
            names[T] = TXT[key]
    # the improvements of round 8 (WI, WT): the shared readers leave them to build() and must know they exist
    G['R8_IMPROVEMENTS'] = set(T for f, b, k in G['R8_FILES'] if k == 'CIV4ImprovementInfos' for T, d, e in entries(f))
    # what a shrine or a headquarters earns per city of its religion / corporation (read by the building reader)
    G['G_REL_COMMERCE'] = {}; G['G_CORP_COMMERCE'] = {}; G['G_REL_TECH'] = {}
    for f, b, k in G['R8_FILES']:
        if k == 'CIV4ReligionInfo':
            for T, d, e in entries(f):
                G['G_REL_COMMERCE'][T] = [int(_val(c)) for c in d['GlobalReligionCommerces']]
                G['G_REL_TECH'][T] = _val(d['TechPrereq'])
        if k == 'CIV4CorporationInfo':
            for T, d, e in entries(f): G['G_CORP_COMMERCE'][T] = [int(_val(c)) for c in d['HeadquarterCommerces']]
    # positions: the installed column of each technology, turned into the "old column units" the rest of the builder
    # orders by (live technologies: hz_refs.json; round 7: gen_ty.pos_of) - a round-8 technology takes the position of the
    # technologies in its column, or the interpolation between the nearest columns that have one
    gx_core = {}
    for p in G['loaded_xml']('techinfos'):
        for T, d, e in entries(p, 'TechInfo'):
            if 'iGridX' in d: gx_core[T] = int(_val(d['iGridX']))
    TECHS = G['TECHS']
    pos_at = collections.defaultdict(list)
    for T, g in gx_core.items():
        if T in TECHS and T not in E: pos_at[g].append(float(TECHS[T]['x']))
    cols = sorted(pos_at)
    def pos(c):
        if c in pos_at: return sum(pos_at[c]) / len(pos_at[c])
        lo = max([x for x in cols if x < c] or [None], key=lambda v: -1 if v is None else v)
        hi = min([x for x in cols if x > c] or [None], key=lambda v: 10 ** 9 if v is None else v)
        if lo is None or hi is None: _die('no technology left or right of column %d' % c)
        a, b = pos(lo), pos(hi)
        return a + (b - a) * (c - lo) / float(hi - lo)
    T8 = collections.OrderedDict()
    for t, e in E.items():
        d = dict(_kids(e)); p = plan8[t]
        g = lambda k: int(_val(d[k])) if k in d else 0
        x = {'d': d, 'era': _val(d['Era']), 'gx': g('iGridX'), 'gy': g('iGridY'), 'cost': g('iCost'),
             'or': [_val(c) for c in d['OrPreReqs']] if 'OrPreReqs' in d else [],
             'and': [_val(c) for c in d['AndPreReqs']] if 'AndPreReqs' in d else []}
        got = (x['era'], x['gx'], x['gy'], x['cost'], x['or'], x['and'])
        want = (era_type(p['era']), int(p['x_new']), int(p['y']), int(p['cost']), p['or'].split(), p['and'].split())
        if got != want: _die('%s: installed (era, column, row, cost, or, and) %s, plan %s' % (t, got, want))
        if gx_core.get(t) != x['gx']: _die('%s is not loaded with its column %d' % (t, x['gx']))
        nm = TXT.get(_val(d['Description'])) or _die('no text %s' % _val(d['Description']))
        if p['name'] != nm: FINDINGS.append('%s: the plan calls it "%s", the game "%s"' % (t, p['name'], nm))
        TECHS[t] = {'era': x['era'], 'x': pos(x['gx']), 'y': x['gy'], 'desc': nm, 'enabled': True}
        names[t] = nm
        x['thread'] = p['thread']; x['leaf'] = p.get('leaf') == '1'
        T8[t] = x
    G['R8_TECHS'] = T8


# ================================================================ helpers for build()
YN = ('food', 'production', 'commerce')
CN = ('gold', 'research', 'culture', 'espionage')


def _sg(v): return ('+' if v >= 0 else '−') + format(abs(v), ',')
def _ints(e): return [int(_val(c)) for c in e]
def _per(vals, words, fmt): return [fmt % (_sg(v), w) for v, w in zip(vals, words) if v]
def _pl(n, one, many=None): return '%s %s' % (format(n, ','), one if abs(n) == 1 else (many or one + 's'))


def _join(items, w='and'):
    items = list(items)
    return ''.join(items) if len(items) <= 1 else ', '.join(items[:-1]) + ' ' + w + ' ' + items[-1]


def _literals(path, names=None):
    """Top-level literal assignments of a Python module (read with the parser, never imported)."""
    out = {}
    for node in ast.parse(open(path, encoding='latin-1').read()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try: out[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError: pass
    for k in names or ():
        if k not in out: _die('%s has no literal %s: the page reads it' % (os.path.basename(path), k))
    return out


def _import_gen(G, batch):
    """A story batch's generator (staging\<B>\_work\gen_<b>.py, the single source of its XML), imported for its table."""
    import importlib.util
    p = os.path.join(G['STAGING'], batch, '_work', 'gen_%s.py' % batch.lower())
    spec = importlib.util.spec_from_file_location('gen_%s_catalog' % batch.lower(), p)
    m = importlib.util.module_from_spec(spec)
    cwd = os.getcwd()
    try: spec.loader.exec_module(m)
    finally: os.chdir(cwd)
    return m


_LIVE_TXT = {}
def text(G, key):
    """A text of the pack, or (round 8 reuses some) of the mod's own game text: the English of the first definition in the
    loaded GameText files (read once, on the first key the pack does not define)."""
    if key in G['TXT']: return G['TXT'][key]
    if not _LIVE_TXT:
        import html
        roots = [os.path.join(G['A'], 'XML', 'GameText')] + [os.path.join(G['A'], 'Modules', d) for d in G['LOADED'] if d != 'Horizons']
        for root in roots:
            for dp, dn, fn in os.walk(root):
                for n in sorted(fn):
                    if not n.lower().endswith('.xml'): continue
                    s = open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
                    if '<Tag>' not in s: continue
                    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
                    for k, v in re.findall(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', s, re.S):
                        if '<Text>' in v: v = re.search(r'<Text>(.*?)</Text>', v, re.S).group(1)
                        _LIVE_TXT.setdefault(k.strip(), html.unescape(v.strip()))
        _LIVE_TXT.setdefault('', '')
    if key not in _LIVE_TXT: _die('no text %s in the pack or the mod' % key)
    return _LIVE_TXT[key]


def check_staged(G):
    """Every module and text file a round-8 batch stages must be byte-identical to the installed copy and to final\'s copy
    (the page describes the installed game; the story titles come from the staged generators)."""
    A = G['CHECK_A']; n = 0   # round 9: final\ when the page is read from final\ (build_data.py --r9-final)
    for b in sorted(G['ROUND8']):
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            base = os.path.join(G['STAGING'], b, *sub)
            for p in glob.glob(os.path.join(base, '*.xml')):
                q = os.path.join(A, *sub, os.path.basename(p))
                fin = os.path.join(G['DEV'], 'final', 'Assets', *sub, os.path.basename(p))
                if not os.path.exists(q): _die('the staged file %s/%s is not installed' % (b, os.path.basename(p)))
                # art defines are rewritten by the art build (pictures and donor models); the page reads none of them
                if 'ArtDefines' not in os.path.basename(p) and _sha(p) != _sha(q): _die('the staged file %s/%s differs from the installed one' % (b, os.path.basename(p)))
                if not os.path.exists(fin) or _sha(fin) != _sha(q): _die('%s is not the copy in final/' % os.path.basename(p))
                n += 1
    return n


TECH_KNOWN = set('Type Description Civilopedia Strategy Advisor iCost Era iAsset bTrade bGoodyTech iGridX iGridY Flavors '
                 'OrPreReqs AndPreReqs Quote Sound SoundMP Button FirstFreeProphet bGlobal'.split())
TECH_EFFECT = {'iHappiness': '%s happiness in every city', 'iHealth': '%s health in every city',
               'iTradeRoutes': '%s trade route in every city', 'iWorkerSpeedModifier': 'Workers work %s%% faster',
               'iGlobalTradeModifier': '%s%% yield of all trade routes', 'iGlobalForeignTradeModifier': '%s%% yield of foreign trade routes'}


def build(G):
    """data['crescendo']: build_r8x.py (units, technologies, civics, promotions, faith, society), then build_r8y.py."""
    import build_r8x
    return build_r8x.build(G)
