# -*- coding: utf-8 -*-
"""Round 15 "The Long Voyages" (r14-tools, Stage B preparation 2026-12-06; goes to tools/hz_r15.py in Stage B proper):
the round's batch registry and its install facts, in one place for tools/integrate.py, tools/assemble.py,
tools/test_stage.py, tools/core_units.py, tools/build_refs_r11.py and art/build_art.py.

    python tools/hz_r15.py            print the registry, what each batch has staged, the tech unit, the mirror state

Registry: content/r15/BATCHES_R15.tsv, read at import, EVERY row in its order. LI (pictures only: the painters' work for
the other batches) stages no game file: it is registered (never reused) but never staged(). HZ_R15_DIR=<folder> reads
another content/r15 (proofs).

ONE INSTALL UNIT (DECISIONS_R15 9): LV LO LT LH LW LK LS LP go in and out together, with the round-15 tech unit (the
SIXTH generation, content/r15/weave/out = round 14's 652 technologies unchanged but 5 AND lists + round 15's 9; the
installed round-14 unit is archived in tools/tech_units/r14). Remove: python tools/integrate.py remove LV LO LT LH LW LK
LS LP. Cross-batch references (LP / LS stories gated on LH / LK / LW buildings and read by LV's Python; LO's tab reads
LV's ledger; LT's texts are the TX unit's) make a part-install unsafe: gather / test_stage / remove refuse a subset.
Round 15 has Python (PACK_FILES: LV's two modules, LO's tab) and ONE tools-side core patch (LV: the "voyages" blocks in
Assets/Python/EntryPoints/CvRandomEventInterface.py and Assets/Config/init.xml, tools/apply_core_patch_lv.py, payload
staging/LV/_work/blocks_LV.md); no map, no engine change, no DLL.

STAGING: the authors' tree is content/r15/staging/<B>; HZ/staging/<B> is a byte-exact MIRROR made by
content/r15/tools/sync_staging_r15.py (plus MIRROR_R15.txt). mirror_problems() says when it is stale.
"""
import csv, filecmp, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
R15_DIR = os.environ.get('HZ_R15_DIR') or os.path.join(S, 'content', 'r15')
REGISTRY = os.path.join(R15_DIR, 'BATCHES_R15.tsv')
AUTHORS = os.path.join(R15_DIR, 'staging')            # the source tree (generators run there)
MIRROR_NOTE = 'MIRROR_R15.txt'
WEAVE_OUT = os.path.join(R15_DIR, 'weave', 'out')       # the round-15 tech unit (generation r15)
GRID_AFTER = os.path.join(R15_DIR, 'weave', 'grid_after.tsv')
TECH_PLAN = os.path.join(R15_DIR, 'TECH_PLAN_R15.tsv')
THREAD_PLAN = os.path.join(R15_DIR, 'plan', 'techs_r15.tsv')
FIRST_COLUMN = 171              # DECISIONS_R15 4: nothing of round 15 before live column 171
CUTOFF_COLUMN = FIRST_COLUMN - 1
GROUPS = ('python', 'thread', 'xml', 'xml generated', 'events')
NOT_CONTENT = ('reserved', 'dropped')

# Pack-owned single files of round 15 (paths below Assets, '/'): integrate.PACK_FILES gets these
PACK_FILES = {
    'Python/Contrib/HzVoyages.py': 'LV',            # the ledger, pulse, markers, bursts, rivals, Landfall rule, stories
    'Python/Contrib/HzVoyagesData.py': 'LV',        # its tables (ships, stage years, constants)
    'Python/Contrib/HzVoyagesScreen.py': 'LO',      # the Voyages tab of the History screen (registered by HzVoyages)
}
OPTIONAL_PACK_FILES = ()
# the tools-side core-patch script (check | apply | revert --root R) and its payload (gathered into final/patches/LV)
TOOL_PATCHES = {'LV': ('apply_core_patch_lv.py',)}
PATCH_PAYLOAD = {'LV': ('blocks_LV.md',)}
# files LV's script changes OUTSIDE Assets/Python (the test stage watches them too)
EXTRA_WATCH = {'LV': ('Config/init.xml',)}


def _registry():
    try:
        with open(REGISTRY, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    except OSError:
        raise SystemExit('tools/hz_r15.py: %s is missing - the round-15 registry is required' % REGISTRY)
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
DROPPED = RESERVED                                      # integrate's name for "never staged" (LI: pictures only)
UNIT = [c for c in CODES if c not in RESERVED]          # the one install unit (8 codes)
THREADS = [c for c in UNIT if GROUP_OF[c] == 'thread']  # LT: its GameText holds the round-15 technologies' texts


def staged(b):
    """A round-15 batch is staged when HZ/staging/<B> holds module XML, texts or Python and the code is a unit code."""
    if b in RESERVED or b not in CODES:
        return False
    d = os.path.join(S, 'staging', b)
    return any(os.path.isdir(os.path.join(d, sub)) for sub in ('Modules', 'XML', 'Python'))


def pack_source(b, relp):
    """staging/<B>/<relp> (relp below Assets, '/') or None."""
    p = os.path.join(S, 'staging', b, *relp.split('/'))
    return p if os.path.isfile(p) else None


def payload_source(b):
    """LV's payload blocks_LV.md is staged in staging/LV/_work (the author's file, mirrored byte for byte)."""
    return os.path.join(S, 'staging', b, '_work')


def tool_patches(b):
    return [os.path.join(HERE, f) for f in TOOL_PATCHES.get(b, ()) if os.path.isfile(os.path.join(HERE, f))]


def lacking(batches):
    """['round 15 is ONE install unit ...: missing ..'] when batches hold SOME but not all of the unit."""
    have = [b for b in batches if b in UNIT]
    if not have:
        return []
    miss = [b for b in UNIT if b not in batches]
    return ['round 15 is ONE install unit (DECISIONS_R15 9): missing %s' % ' '.join(miss)] if miss else []


def _files(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            if not f.endswith('.pyc'):
                out[os.path.relpath(os.path.join(dp, f), root)] = os.path.join(dp, f)
    return out


def mirror_problems(batches=None):
    """[] when HZ/staging/<B> is byte for byte content/r15/staging/<B> (+ MIRROR_R15.txt) for every unit batch."""
    out = []
    for b in (batches or UNIT):
        if b not in UNIT:
            continue
        a, m = _files(os.path.join(AUTHORS, b)), _files(os.path.join(S, 'staging', b))
        if not a:
            out.append('%s: content/r15/staging/%s is empty or missing' % (b, b))
            continue
        if MIRROR_NOTE not in m:
            out.append('%s: HZ/staging/%s is not the round-15 mirror (no %s)' % (b, b, MIRROR_NOTE))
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
    """[(Type, cost_col, pos, name, era, x_new)] of round 15's technologies (TECH_PLAN_R15.tsv rows with round 15); no
    inserted column in round 15, so pos = cost_col."""
    out = []
    for r in _tsv(TECH_PLAN):
        t = (r.get('type') or '').strip()
        cc = _i(r.get('cost_col'))
        if t.startswith('TECH_') and (r.get('round') or '').strip() == '15' and cc is not None:
            out.append((t, cc, float(cc), r.get('name', ''), r.get('era', ''), _i(r.get('x_new'))))
    return out


def patch_cost_view(hz_r7):
    """hz_r7.cost_columns_view() completed with round 15's technologies ONCE THEY ARE LIVE (as hz_r14.patch_cost_view
    for round 14). Idempotent. Used by tools/build_refs_r11.py."""
    if getattr(hz_r7, '_r15_patched', False):
        return
    prev = hz_r7.cost_columns_view
    live_tx = os.path.join(os.environ.get('HZ_MOD_ROOT') or os.path.dirname(S), 'Assets', 'Modules', 'Horizons',
                           'Horizons_TX_CIV4TechInfos.xml')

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
                fc[t] = {'cc': cc, 'pos': pos, 'source': 'round-15 plan'}
                n += 1
        if n:
            notes = list(notes) + ['%d round-15 technologies from content/r15/TECH_PLAN_R15.tsv' % n]
        return fc, notes
    hz_r7.cost_columns_view = view
    hz_r7._r15_patched = True


if __name__ == '__main__':
    print('registry: %s' % REGISTRY)
    for r in ROWS:
        pf = [p.split('/')[-1] for p, b in sorted(PACK_FILES.items()) if b == r['code'] and pack_source(b, p)]
        print('  %s  %-14s %-9s staged %-5s %s%s' % (r['code'], r['group'], r['status'][:9], staged(r['code']), r['title'],
                                                   ('  pack files: ' + ', '.join(pf)) if pf else ''))
    print('unit: %d batches (%s); never staged: %s' % (len(UNIT), ' '.join(UNIT), ' '.join(sorted(RESERVED)) or 'none'))
    print('round-15 technologies in the plan: %d' % len(cost_rows()))
    print('tech unit: %s (%s)' % (WEAVE_OUT, 'present' if os.path.isdir(WEAVE_OUT) else 'NOT EMITTED'))
    mp = mirror_problems()
    print('mirror: %s' % ('current' if not mp else '%d problem(s): %s' % (len(mp), '; '.join(mp[:5]))))
