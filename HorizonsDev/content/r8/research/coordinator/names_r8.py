# -*- coding: utf-8 -*-
"""Name search for round 8: is a display name or a Type already taken?

    python names_r8.py "Census Office" [more names or Types ...]
    python names_r8.py BUILDING_HZ_CENSUS_OFFICE
    python names_r8.py BUILDING_HZ_CENSUS_OFFICE="Census Office"     (a Type and its name: the same Type is no clash)
    python names_r8.py --batch CD          every name and Type staged in HZ\\staging\\CD against everything else
    options: --mine <B>   ignore what batch <B> itself has staged (use it for your own batch)
             --all        print every near match (default: the 8 best per query)
             --exact      exact matches only

Searched (case- and punctuation-insensitive; a leading "The" is ignored):
  content\\r8\\names_existing_r8.tsv  every Type and display name of the game today, all kinds, dead rows too
  HZ\\staging\\<B> for every round-8 batch of ROUND8_GUIDE 1.1: display names of the GameText files (the name keys:
                   Description texts of the entries, and keys without a _PEDIA / _STRATEGY / _HELP ... ending) and the
                   Types of the module files (zDepend_ merge files are skipped: their Types are live ones)
  planned names:   the round-8 technologies (TECH_PLAN_R8.tsv, or the draft while the plan has none), the civics plan
                   (CIVICS_PLAN_R8.tsv when it exists), the fixed Types and names of guide 1.3 / 5.2
Output: EXACT lines (a clash unless it is the same Type) and near lines (similarity, contained words).
Exit code: 1 if any EXACT display-name clash, or a Type that exists already (live or staged by another batch);
           2 on bad usage; else 0.
"""
import collections
import csv
import difflib
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'tools')),
           os.path.normpath(os.path.join(HERE, '..', '..', 'tools_wip'))):
    if os.path.exists(os.path.join(_p, 'hz_r8.py')):
        sys.path.insert(0, _p)
        break
import hz_r8  # noqa: E402

try:
    from lxml import etree
except ImportError:                     # pragma: no cover
    etree = None

IDENT = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$')
NAME_SUFFIXES = ('_PEDIA', '_STRATEGY', '_HELP', '_QUOTE', '_CIVILOPEDIA', '_TEXT', '_DESC', '_SHORT', '_ADJECTIVE',
                 '_ADJ', '_TITLE', '_POPUP', '_MESSAGE', '_MSG', '_SPLASH', '_HISTORY', '_BODY', '_LETTER', '_INFO',
                 '_SOUND', '_DESCRIPTION', '_PLURAL', '_REMINDER', '_DIPLO', '_NOTE', '_GREETING')
MAX_NAME_LEN = 70


def keyof(s):
    """case- and punctuation-insensitive key; markup and a leading article dropped"""
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'&#\d+;', '', s)
    s = re.sub(r'^(the|le|la|les|el|al) ', '', s)
    return re.sub(r'[^a-z0-9]+', '', s)


def spaced(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la|les|el|al) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def kind_of_file(fn):
    m = re.search(r'_CIV4(\w+?)\.xml$', fn, re.I)
    if not m:
        return None
    k = m.group(1).lower()
    if k.startswith('artdefines') or k == 'gametext':
        return k
    return re.sub(r'infos?$', '', k)


# ================================================================ the records
# rec = (key, name, kind, Type, where, batch, flags)   where: 'live' | 'staged' | 'plan'
class Index(object):
    def __init__(self):
        self.recs = []
        self.by_key = collections.defaultdict(list)
        self.by_type = collections.defaultdict(list)
        self.tri = collections.defaultdict(set)
        self.unread = []

    def add(self, name, kind, typ, where, batch='', flags=''):
        name = (name or '').strip()
        k = keyof(name) if name else ''
        rec = (k, name, kind, typ, where, batch, flags)
        i = len(self.recs)
        self.recs.append(rec)
        if k:
            self.by_key[k].append(i)
            for g in trigrams(k):
                self.tri[g].add(i)
        if typ:
            self.by_type[typ].append(i)


def trigrams(k):
    k = '^' + k + '$'
    return set(k[i:i + 3] for i in range(len(k) - 2))


def load_live(ix):
    with open(hz_r8.NAMES, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            flags = ' '.join(x for x in (r.get('dead') or '', r.get('state') or '') if x)
            src = r.get('source') or ''
            if r.get('hz_batch'):
                src += ' ' + r['hz_batch']
            ix.add(r.get('name'), r.get('kind'), r.get('type'), 'live', src, flags)


def load_plan(ix):
    plan, src = hz_r8.load_tech_plan()
    for t, p in plan.items():
        ix.add(p['name'], 'tech', t, 'plan', 'tech %s %s' % (src, p['thread']))
    for t, p in hz_r8.load_proposed_techs(plan).items():
        ix.add(p['name'], 'tech', t, 'plan', 'tech proposed in %s' % p['source'])
    for t, c in hz_r8.load_civics_plan().items():
        ix.add(c['name'], 'civic', t, 'plan', 'civics plan %s' % c['batch'])
    for t, (kind, name, b) in hz_r8.FIXED.items():
        ix.add(name, kind, t, 'plan', 'fixed (guide 1.3/5.2) %s' % b)


def parse(path):
    parser = etree.XMLParser(recover=True, remove_comments=True, huge_tree=True)
    try:
        return etree.parse(path, parser).getroot()
    except Exception:
        return None


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def staged_batch(b):
    """(entries, texts) of one round-8 staging folder: entries = [(kind, Type, desc key, file)], texts = {key: str}"""
    root = os.path.join(hz_r8.STAGING, b)
    entries, texts, unread = [], {}, []
    for path in glob.glob(os.path.join(root, '**', '*.xml'), recursive=True):
        rel = os.path.relpath(path, root)
        if rel.split(os.sep)[0].startswith('_'):          # _work and other scratch
            continue
        fn = os.path.basename(path)
        kind = kind_of_file(fn)
        if kind is None:
            continue
        r = parse(path)
        if r is None:
            unread.append(path)
            continue
        if kind == 'gametext':
            for t in r.iter():
                if ln(t) != 'TEXT':
                    continue
                tag = eng = None
                for c in t:
                    n = ln(c)
                    if n == 'Tag':
                        tag = (c.text or '').strip()
                    elif n == 'English':
                        eng = ''.join(c.itertext()).strip()
                if tag:
                    texts[tag] = eng or ''
            continue
        if kind.startswith('artdefines') or fn.lower().startswith('zdepend_'):
            continue
        for el in r.iter():
            if not isinstance(el.tag, str):
                continue
            typ = desc = None
            for c in el:
                n = ln(c)
                if n == 'Type':
                    typ = (c.text or '').strip()
                elif n == 'Description':
                    desc = (c.text or '').strip()
            if typ and IDENT.match(typ):
                entries.append((kind, typ, desc, fn))
    return entries, texts, unread


def load_staged(ix, skip=None):
    batches = {}
    for b in hz_r8.R8_BATCHES:
        if not os.path.isdir(os.path.join(hz_r8.STAGING, b)):
            continue
        entries, texts, unread = staged_batch(b)
        ix.unread.extend(unread)
        batches[b] = (entries, texts)
        if b == skip:
            continue
        add_batch(ix, b, entries, texts)
    return batches


def add_batch(ix, b, entries, texts):
    used = set()
    for kind, typ, desc, fn in entries:
        name = texts.get(desc) if desc else None
        if desc:
            used.add(desc)
        if name is not None and len(name) > MAX_NAME_LEN:
            name = None
        ix.add(name or '', kind, typ, 'staged', b, fn)
    for key, s in texts.items():
        if key in used or not key.startswith('TXT_KEY_') or key.endswith(NAME_SUFFIXES):
            continue
        if not s or len(s) > MAX_NAME_LEN or len(s.split()) > 9:
            continue
        typ = key[len('TXT_KEY_'):]
        kind = typ.split('_', 1)[0].lower()
        ix.add(s, kind + ' (text)', typ, 'staged', b, 'GameText')


# ================================================================ search
def near(ix, k, limit):
    """[(score, i, why)] of records whose key is similar to k or contains / is contained in it"""
    if len(k) < 3:
        return []
    tq = trigrams(k)
    counts = collections.Counter()
    for g in tq:
        for i in ix.tri.get(g, ()):
            counts[i] += 1
    out = []
    sp = None
    for i, c in counts.items():
        rk = ix.recs[i][0]
        if rk == k:
            continue
        sentence = len(ix.recs[i][1].split()) > 6        # event choices and story titles: no 'contains' matches
        dice = 2.0 * c / (len(tq) + len(trigrams(rk)))
        why = None
        if len(k) >= 4 and len(rk) >= 4 and (k in rk or rk in k) and not sentence:
            why = 'contains' if k in rk else 'inside'
            score = 0.7 + 0.3 * min(len(k), len(rk)) / max(len(k), len(rk))
        elif dice >= 0.45:
            score = difflib.SequenceMatcher(None, k, rk).ratio()
            if score < 0.8:
                if k.rstrip('s') == rk.rstrip('s'):
                    score = 0.95
                else:
                    continue
            why = 'similar'
        else:
            continue
        out.append((score, i, why))
    out.sort(key=lambda x: (-x[0], ix.recs[x[1]][1]))
    # one line per (name, Type)
    seen, res = set(), []
    for s, i, w in out:
        r = ix.recs[i]
        if (r[0], r[3]) in seen:
            continue
        seen.add((r[0], r[3]))
        res.append((s, i, w))
    return res if limit is None else res[:limit]


def fmt(r):
    k, name, kind, typ, where, batch, flags = r
    tail = where + (' ' + batch if batch else '') + (' [' + flags + ']' if flags and where != 'staged' else '')
    return '%-14s %-46s "%s"  (%s)' % (kind, typ or '-', name, tail)


def query(ix, arg, limit, exact_only, mine_types=()):
    """prints one block; returns True if it is a clash"""
    typ, name = None, None
    if '=' in arg and IDENT.match(arg.split('=', 1)[0].strip()):
        typ, name = [x.strip() for x in arg.split('=', 1)]
    elif IDENT.match(arg.strip()):
        typ = arg.strip()
    else:
        name = arg.strip()
    clash = False
    lines = []
    same = set([typ]) | set(mine_types) if typ else set(mine_types)
    if typ:
        hits = [ix.recs[i] for i in ix.by_type.get(typ, ())]
        for r in hits:
            if r[4] == 'plan':
                lines.append('  reserved  ' + fmt(r))
                continue
            lines.append('  EXACT TYPE ' + fmt(r))
            clash = True
        bare = typ.replace('_HZ_', '_', 1)
        if bare != typ:
            for i in ix.by_type.get(bare, ()):
                lines.append('  note      the same Type without _HZ_: ' + fmt(ix.recs[i]))
                break
        if not name:
            # the Type's own name, where known, is searched too
            for r in hits:
                if r[1]:
                    name = r[1]
                    break
    if name:
        k = keyof(name)
        if not k:
            print('"%s": nothing to compare (empty after normalising)' % name)
            return False
        # a name the plan / guide fixed for this very Type: a clash is the coordinator's to settle, not the author's
        planned = typ and any(ix.recs[i][4] == 'plan' and ix.recs[i][0] == k for i in ix.by_type.get(typ, ()))
        seen = set()
        for i in ix.by_key.get(k, ()):
            r = ix.recs[i]
            if (r[3], r[4], r[5]) in seen:
                continue
            seen.add((r[3], r[4], r[5]))
            if r[3] in same:
                continue
            if planned:
                lines.append('  EXACT (name fixed by the plan - for the coordinator) ' + fmt(r))
                continue
            lines.append('  EXACT     ' + fmt(r))
            clash = True
        if not exact_only:
            for s, i, why in near(ix, k, limit):
                r = ix.recs[i]
                if r[3] in same:
                    continue
                lines.append('  near %.2f %-8s %s' % (s, why, fmt(r)))
    head = '%s%s' % (typ or '', ('  "%s"' % name) if name else '')
    print('%s %s' % ('CLASH' if clash else 'free ', head))
    for l in lines:
        print(l)
    return clash


def batch_mode(ix, b, batches, limit, exact_only):
    if b not in batches:
        print('no staged folder for batch %s under %s' % (b, hz_r8.STAGING))
        return 0
    entries, texts = batches[b]
    # everything else: the index was built without b; b's own entries are compared with each other below
    clashes = 0
    used = set()
    own = []
    for kind, typ, desc, fn in entries:
        name = texts.get(desc) if desc else None
        if desc:
            used.add(desc)
        if name is not None and len(name) > MAX_NAME_LEN:
            name = None
        own.append((typ, name or '', kind, desc))
    for key, s in texts.items():
        if key in used or not key.startswith('TXT_KEY_') or key.endswith(NAME_SUFFIXES):
            continue
        if not s or len(s) > MAX_NAME_LEN or len(s.split()) > 9:
            continue
        own.append((key[len('TXT_KEY_'):], s, 'text', key))
    print('batch %s: %d entries with a Type, %d name texts' % (b, len(entries), len(own) - len(entries)))
    # inside the batch
    byk = collections.defaultdict(list)
    for typ, name, kind, desc in own:
        if name:
            byk[keyof(name)].append((typ, name, kind, desc))
    for k, lst in sorted(byk.items()):
        keys = set(d for _t, _n, _k, d in lst)
        if len(keys) > 1:       # two text keys with one name; one key named by two entries (a religion) is one name
            print('CLASH inside %s: "%s" is the name of %s' % (b, lst[0][1], ', '.join(sorted(set(x[0] for x in lst)))))
            clashes += 1
    typecount = collections.Counter(x[0] for x in own if x[2] != 'text')
    for t, n in sorted(typecount.items()):
        if n > 1:
            print('CLASH inside %s: Type %s defined %d times' % (b, t, n))
            clashes += 1
    for typ, name, kind, desc in own:
        arg = '%s=%s' % (typ, name) if name else typ
        same = [desc[len('TXT_KEY_'):]] if desc and desc.startswith('TXT_KEY_') else []
        if query(ix, arg, limit, exact_only, same):
            clashes += 1
    print('batch %s: %d clash(es)' % (b, clashes))
    return clashes


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    args, batch, mine, limit, exact_only = [], None, None, 8, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--batch' and i + 1 < len(argv):
            batch = argv[i + 1].upper()
            i += 2
            continue
        if a == '--mine' and i + 1 < len(argv):
            mine = argv[i + 1].upper()
            i += 2
            continue
        if a == '--all':
            limit = None
        elif a == '--exact':
            exact_only = True
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        else:
            args.append(a)
        i += 1
    if not args and not batch:
        print(__doc__)
        return 2
    if etree is None:
        print('lxml is missing: python -m pip install lxml')
        return 2
    ix = Index()
    load_live(ix)
    load_plan(ix)
    skip = batch or mine
    batches = load_staged(ix, skip=skip)
    clash = 0
    if batch:
        clash += batch_mode(ix, batch, batches, limit, exact_only)
    for a in args:
        if query(ix, a, limit, exact_only):
            clash += 1
    for p in ix.unread:
        print('NOTE: could not read %s just now (being written?) - run again' % p)
    return 1 if clash else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
