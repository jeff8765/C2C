# -*- coding: utf-8 -*-
"""Round 14 "Cavalcade" (r14-tools, Stage B proper, 2026-12-06): the round's batch registry and its install facts, in
one place for tools/integrate.py, tools/assemble.py, tools/test_stage.py, tools/core_units.py and art/build_art.py.

    python tools/hz_r14.py            print the registry, what each batch has staged, the tech unit, the mirror state

Registry: content/r14/BATCHES_R14.tsv (code, group, part, title, status, ...), read at import, EVERY row in its order
("reserved" / "dropped" rows stay listed so that a code is never reused, but are never staged()). HZ_R14_DIR=<folder>
reads another content/r14 (proofs).

ONE INSTALL UNIT (DECISIONS_R14 15): the 41 content batches (26 thread batches JD..NX with their technologies' texts,
infill ZI-ZN, wonders ZP-ZU, civics ZV ZW ZX) go in and out together, with the round-14 tech unit (the FIFTH
generation, content/r14/weave/out; the installed round-12 unit is archived in tools/tech_units/r12). Cross-batch
references (Film Archive ZK -> Television Archive ZL, thread wonders on other threads' technologies, civics on thread
technologies) make a part-install unsafe: gather / test_stage / remove refuse a subset (lacking()).
Round 14 has NO Python, no core patch of its own, no map, no engine change, no units / events / projects (DECISIONS_R14).

STAGING: the authors' tree is content/r14/staging/<B> (every generator finds the round's tools by its own position,
so it stays there). HZ/staging/<B> is a byte-exact MIRROR made by content/r14/tools/sync_staging_r14.py (plus
MIRROR_R14.txt); the shared tools read the mirror as for every earlier round. mirror_problems() says when it is stale;
assemble refuses then.
"""
import csv, filecmp, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
R14_DIR = os.environ.get('HZ_R14_DIR') or os.path.join(S, 'content', 'r14')
REGISTRY = os.path.join(R14_DIR, 'BATCHES_R14.tsv')
AUTHORS = os.path.join(R14_DIR, 'staging')            # the source tree (generators run there)
MIRROR_NOTE = 'MIRROR_R14.txt'
WEAVE_OUT = os.path.join(R14_DIR, 'weave', 'out')       # the round-14 tech unit (generation r14)
GRID_AFTER = os.path.join(R14_DIR, 'weave', 'grid_after.tsv')
TECH_PLAN = os.path.join(R14_DIR, 'TECH_PLAN_R14.tsv')
THREAD_PLAN = os.path.join(R14_DIR, 'plan', 'techs_r14.tsv')
FIRST_COLUMN = 40               # DECISIONS_R14 7: nothing of round 14 before column 40 (live columns)
CUTOFF_COLUMN = FIRST_COLUMN - 1
GROUPS = ('thread', 'infill', 'wonders', 'civics')
NOT_CONTENT = ('reserved', 'dropped')

# what the round adds besides module XML and texts: nothing (no pack files, payloads, core patches)
PACK_FILES = {}
OPTIONAL_PACK_FILES = ()
TOOL_PATCHES = {}
PATCH_PAYLOAD = {}
# DECISIONS_R14 36.2: NO replacement-chain step. The Watch House (ZJ) retires into the core Sheriff's Office through its
# own ObsoleteTech / ObsoletesToBuilding / ReplacementBuildings; batch XR and content/balance/replace stay as they are,
# so removing round 14 never changes an older round's files.


def _registry():
    try:
        with open(REGISTRY, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    except OSError:
        raise SystemExit('tools/hz_r14.py: %s is missing - the round-14 registry is required' % REGISTRY)
    out, seen = [], set()
    for r in rows:
        c = (r.get('code') or '').strip().upper()
        if not re.match(r'^[A-Z]{2}$', c) or c in seen or c == 'ZZ':
            continue
        seen.add(c)
        out.append(dict(code=c, group=(r.get('group') or '').strip().lower(), status=(r.get('status') or '').strip().lower(),
                        title=(r.get('title') or '').strip()))
    return out


ROWS = _registry()
CODES = [r['code'] for r in ROWS]
GROUP_OF = dict((r['code'], r['group']) for r in ROWS)
RESERVED = set(r['code'] for r in ROWS if r['status'].startswith(NOT_CONTENT) or r['group'] not in GROUPS)
DROPPED = RESERVED                                      # integrate's name for "never staged"
UNIT = [c for c in CODES if c not in RESERVED]          # the one install unit (41 codes)
THREADS = [c for c in UNIT if GROUP_OF[c] == 'thread']  # their GameText holds the round-14 technologies' texts
NEEDS = dict((c, tuple(x for x in UNIT if x != c)) for c in UNIT)


def staged(b):
    """A round-14 batch is staged when HZ/staging/<B> holds module XML or texts and the code is a content code."""
    if b in RESERVED or b not in CODES:
        return False
    d = os.path.join(S, 'staging', b)
    return any(os.path.isdir(os.path.join(d, sub)) for sub in ('Modules', 'XML'))


def pack_source(b, relp):
    return None                 # round 14 has no pack files


def tool_patches(b):
    return []


def lacking(batches):
    """['ZK (needs the whole round-14 unit: ZL ...)'] when batches hold SOME but not all of the unit."""
    have = [b for b in batches if b in UNIT]
    if not have:
        return []
    miss = [b for b in UNIT if b not in batches]
    return ['round 14 is ONE install unit (DECISIONS_R14 15): missing %s' % ' '.join(miss)] if miss else []


def _files(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            if not f.endswith('.pyc'):
                out[os.path.relpath(os.path.join(dp, f), root)] = os.path.join(dp, f)
    return out


def mirror_problems(batches=None):
    """[] when HZ/staging/<B> is byte for byte content/r14/staging/<B> (+ MIRROR_R14.txt) for every unit batch."""
    out = []
    for b in (batches or UNIT):
        if b not in UNIT:
            continue
        a, m = _files(os.path.join(AUTHORS, b)), _files(os.path.join(S, 'staging', b))
        if not a:
            out.append('%s: content/r14/staging/%s is empty or missing' % (b, b))
            continue
        if MIRROR_NOTE not in m:
            out.append('%s: HZ/staging/%s is not the round-14 mirror (no %s)' % (b, b, MIRROR_NOTE))
            continue
        m.pop(MIRROR_NOTE)
        bad = [k for k in a if k not in m or not filecmp.cmp(a[k], m[k], shallow=False)] + [k for k in m if k not in a]
        if bad:
            out.append('%s: the mirror differs in %d file(s) (%s)' % (b, len(bad), ', '.join(bad[:3])))
    return out


def _tsv(p):
    try:
        with open(p, encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    except OSError:
        return []


def _i(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def cost_rows():
    """[(Type, cost_col, pos, name, era, x_new)] of round 14's technologies (TECH_PLAN_R14.tsv rows with round 14):
    pos = cost_col + 0.5 in a column a weave inserted (the rounds-7..12 convention), else cost_col."""
    ins = set(_i(r.get('x_new')) for r in _tsv(os.path.join(R14_DIR, 'weave', 'columns.tsv')))
    out = []
    for r in _tsv(TECH_PLAN):
        t = (r.get('type') or '').strip()
        cc = _i(r.get('cost_col'))
        if t.startswith('TECH_') and (r.get('round') or '').strip() == '14' and cc is not None:
            x = _i(r.get('x_new'))
            out.append((t, cc, cc + 0.5 if x in ins else float(cc), r.get('name', ''), r.get('era', ''), x))
    return out


def patch_cost_view(hz_r7):
    """hz_r7.cost_columns_view() completed with round 14's technologies ONCE THEY ARE LIVE (the installed module tech
    file names them; before the install nothing is added, so a judging base built now is unchanged) - as
    hz_r12.patch_cost_view does for round 12. Idempotent. Used by tools/build_refs_r11.py."""
    if getattr(hz_r7, '_r14_patched', False):
        return
    prev = hz_r7.cost_columns_view
    live_tx = os.path.join(os.path.dirname(S), 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')

    def view():
        fc, notes = prev()
        if fc is None:
            return fc, notes
        try:
            live = open(live_tx, encoding='latin-1').read()
        except OSError:
            live = ''
        n = 0
        for t, cc, pos, name, era, x in cost_rows():
            if t not in fc and ('<Type>%s</Type>' % t) in live:
                fc[t] = {'cc': cc, 'pos': pos, 'source': 'round-14 plan'}
                n += 1
        if n:
            notes = list(notes) + ['%d round-14 technologies from content/r14/TECH_PLAN_R14.tsv' % n]
        return fc, notes
    hz_r7.cost_columns_view = view
    hz_r7._r14_patched = True


if __name__ == '__main__':
    print('registry: %s' % REGISTRY)
    for r in ROWS:
        print('  %s  %-8s %-9s staged %-5s %s' % (r['code'], r['group'], r['status'], staged(r['code']), r['title']))
    print('unit: %d batches (%d threads); reserved: %s' % (len(UNIT), len(THREADS), ' '.join(sorted(RESERVED))))
    print('round-14 technologies in the plan: %d' % len(cost_rows()))
    print('tech unit: %s (%s)' % (WEAVE_OUT, 'present' if os.path.isdir(WEAVE_OUT) else 'NOT EMITTED'))
    mp = mirror_problems()
    print('mirror: %s' % ('current' if not mp else '%d problem(s): %s' % (len(mp), '; '.join(mp[:5]))))
