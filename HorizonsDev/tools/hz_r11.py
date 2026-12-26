# -*- coding: utf-8 -*-
"""Round 11 "Grandeur": the tables every round-11 tool reads (names_r11.py, validate_r11.py).

    python tools\\hz_r11.py status        the batch registry, the technology source, what is staged

Everything is read at RUN time (nothing about the round is hard-coded here except the cut-off column):
  content\\r11\\BATCHES_R11.tsv        the coordinator's batch registry: code group title status note; a row with status
                                      "dropped" is ignored (as if it were not there)
  content\\r11\\TECH_PLAN_R11.tsv      the woven plan (rows with round 11; columns as TECH_PLAN_R8.tsv: thread type name
                                      era x_new y cost cost_col or and ...) - when it exists
  content\\r11\\TECH_DRAFT_R11.tsv     else the draft (thread type name era ...; no column yet) - when it exists
  content\\r11\\names_existing_r11.tsv every Type and display name of the game as installed (rounds 1-10, XB, XR;
                                      tools\\build_names_r9.py --out ...)
  tools\\hz_refs_r11_installed.json   the validator's judging base (tools\\build_refs_r11.py)
Proof-only switches: HZ_R11_DIR (another content\\r11), HZ_STAGING (another staging root).
"""
import collections
import csv
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
R11 = os.environ.get('HZ_R11_DIR') or os.path.join(HZ, 'content', 'r11')
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
NAMES = os.path.join(R11, 'names_existing_r11.tsv')
BATCHES_TSV = os.path.join(R11, 'BATCHES_R11.tsv')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
REFS = os.path.join(HERE, 'hz_refs_r11_installed.json')
INTEGRATE = os.path.join(HERE, 'integrate.py')

CUTOFF = 24             # DECISIONS_R11 3: nothing of round 11 on a technology at live column 24 or earlier
DROPPED = 'dropped'


def read_tsv(path):
    if not os.path.exists(path):
        return None
    try:
        with io.open(path, encoding='utf-8-sig', newline='') as f:
            return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                    for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]
    except (OSError, UnicodeDecodeError, csv.Error):
        # tools-B 2026-11-28: a plan the architect is rewriting at this moment must not crash a validator run
        return None


FINAL_MARKER = os.path.splitext(PLAN)[0] + '.final'


def plan_is_final():
    """DECISIONS_R11 9: the plan alone counts once content\\r11\\TECH_PLAN_R11.final exists"""
    return os.path.exists(FINAL_MARKER)


def plan_state():
    """'none' (no plan / draft), 'draft' (no round-11 row in the plan yet), 'partial' (plan rows, no marker),
    'final' (the marker exists)"""
    techs, src = load_tech_plan()
    if src == 'plan':
        return 'final' if plan_is_final() else 'partial'
    return src


def draft_rows():
    """every TECH_ row of TECH_DRAFT_R11.tsv (must AND spare): Type -> {thread, name, era, priority}"""
    out = collections.OrderedDict()
    for r in read_tsv(DRAFT) or []:
        t = r.get('type', '')
        if t.startswith('TECH_'):
            out[t] = {'thread': r.get('thread', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                      'priority': r.get('priority', 'must') or 'must'}
    return out


def _int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def load_registry():
    """(active, dropped): active = OrderedDict code -> {group, title, status, note} of every row that is not dropped;
    dropped = set of codes. Codes are two upper-case letters; other rows are skipped."""
    active, dropped = collections.OrderedDict(), set()
    for r in read_tsv(BATCHES_TSV) or []:
        c = (r.get('code') or '').strip().upper()
        if not re.match(r'^[A-Z]{2}$', c):
            continue
        st = (r.get('status') or '').strip().lower()
        if st.startswith(DROPPED):     # (a row whose status and note lost their tab: 'droppedreason')
            dropped.add(c)
            active.pop(c, None)
            continue
        active[c] = {'group': r.get('group', ''), 'title': r.get('title', ''), 'status': st, 'note': r.get('note', '')}
    return active, dropped


def r11_batches():
    return list(load_registry()[0])


def installed_codes():
    """the batch codes of integrate.BATCHES (read as text, never imported): rounds 1-10, XB, XR"""
    try:
        s = io.open(INTEGRATE, encoding='utf-8', errors='replace').read()
    except OSError:
        return []
    m = re.search(r'^BATCHES = \[(.*?)\]', s, re.S | re.M)
    if not m:
        return []
    body = re.sub(r'#[^\n]*', '', m.group(1))
    return re.findall(r"'([A-Z]{2})'", body)


def load_tech_plan():
    """(techs, source): Type -> {thread, name, era, x, y, cost_col, cost, state} of every round-11 technology.

    source 'plan' (TECH_PLAN_R11.tsv rows with round 11 - all rows when the file has no round column; state
    'final', x = x_new = the live column after the weave), else 'draft' (TECH_DRAFT_R11.tsv; state 'draft', x from
    an x_new / x / col column when the draft has one, else None), else 'none'."""
    out = collections.OrderedDict()
    plan = read_tsv(PLAN)
    if plan:
        rows = [r for r in plan if r.get('type', '').startswith('TECH_')]
        if any('round' in r for r in rows):
            rows = [r for r in rows if r.get('round') == '11']
        if rows:
            for r in rows:
                out[r['type']] = {'thread': r.get('thread', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                                  'x': _int(r.get('x_new') or r.get('x')), 'y': _int(r.get('y')),
                                  'cost_col': _int(r.get('cost_col')), 'cost': _int(r.get('cost')), 'state': 'final'}
            # coordinator 2026-11-28: while the architect is still placing (no marker file
            # TECH_PLAN_R11.final beside the plan), a draft technology the plan does not hold yet stays
            # known as 'draft' - otherwise every half-built plan turns the unplaced ones into "unknown".
            if plan_is_final():
                return out, 'plan'
            for r in read_tsv(DRAFT) or []:
                t = r.get('type', '')
                if t.startswith('TECH_') and t not in out and (r.get('priority') or 'must') == 'must':
                    out[t] = {'thread': r.get('thread', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                              'x': None, 'y': None, 'cost_col': None, 'cost': None, 'state': 'draft'}
            return out, 'plan'
    for r in read_tsv(DRAFT) or []:
        t = r.get('type', '')
        if not t.startswith('TECH_'):
            continue
        out[t] = {'thread': r.get('thread', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                  'x': _int(r.get('x_new') or r.get('x') or r.get('col')), 'y': None,
                  'cost_col': _int(r.get('cost_col')), 'cost': None, 'state': 'draft'}
    return out, ('draft' if out else 'none')


def no_r11():
    """HZ_NO_R11=1 / --no-r11: a tool run for a round-10 assembly - the older tools are NOT taught round 11 then"""
    return os.environ.get('HZ_NO_R11') == '1' or '--no-r11' in sys.argv


def inserted_x():
    """live x of every column the weave inserted (content\\r11\\weave\\columns.tsv, all rounds)"""
    return set(_int(r.get('x_new')) for r in read_tsv(os.path.join(R11, 'weave', 'columns.tsv')) or [])


def cost_rows():
    """[(Type, cost_col, pos, name, era, x_new)] of every PLACED round-11 technology (a plan row with a cost_col): pos =
    cost_col + 0.5 in a column the weave inserted (the rounds-7/8 convention), else cost_col (an existing column).
    Draft-only technologies have no row (no column yet). Tools-B Part 3: what the older tools learn of round 11."""
    techs, src = load_tech_plan()
    ins = inserted_x()
    out = []
    for t, p in techs.items():
        if p['state'] == 'final' and p.get('cost_col') is not None:
            cc = p['cost_col']
            out.append((t, cc, cc + 0.5 if p.get('x') in ins else float(cc), p['name'], p['era'], p.get('x')))
    return out


def tech_name(t):
    """display name of a round-11 technology (plan, else draft - must or spare), or None"""
    techs, src = load_tech_plan()
    if t in techs:
        return techs[t]['name']
    d = draft_rows().get(t)
    return d['name'] if d else None


def patch_cost_view(hz_r7):
    """hz_r7.cost_columns_view() completed with the placed round-11 technologies (as hz_r9.patch_cost_view did for
    round 8): rows the frozen table lacks are added, nothing of it is changed. Idempotent; a no-op with no_r11()."""
    if no_r11() or getattr(hz_r7, '_r11_patched', False):
        return
    prev = hz_r7.cost_columns_view

    def view():
        fc, notes = prev()
        if fc is None:
            return fc, notes
        n = 0
        for t, cc, pos, name, era, x in cost_rows():
            if t not in fc:
                fc[t] = {'cc': cc, 'pos': pos, 'source': 'round-11 plan'}
                n += 1
        if n:
            notes = list(notes) + ['%d round-11 technologies from content\\r11\\TECH_PLAN_R11.tsv%s' % (
                n, '' if plan_is_final() else ' (plan NOT final: provisional columns)')]
        return fc, notes
    hz_r7.cost_columns_view = view
    hz_r7._r11_patched = True


_city_cache = []


def load_city_names():
    """[(text key, English, file name)] of every TXT_KEY_CITY_NAME_* text of the INSTALLED game (core GameText and
    every module GameText, the Horizons module's civilizations included; about 7,000 texts, read in about a second).
    tools-B 2026-11-28: the base validator (hz_validate's hz_names.json check) refuses a display name equal to a core
    city name - batch PA renamed "Fasil Ghebbi" for it; names_existing_r11.tsv has no city names, so names_r11.py and
    R11-NAME read them here. Leaders, civilizations (+ short / adjective) and great-person names ARE in the registry."""
    if _city_cache:
        return _city_cache[0]
    out = []
    roots = [os.path.join(MOD, 'Assets', 'XML', 'GameText'), os.path.join(MOD, 'Assets', 'Modules')]
    pat = re.compile(r'<Tag>\s*(TXT_KEY_CITY_NAME_\w+)\s*</Tag>\s*<English>(.*?)</English>', re.S)
    for root in roots:
        for base, dirs, files in os.walk(root):
            for f in files:
                if not f.lower().endswith('.xml'):
                    continue
                p = os.path.join(base, f)
                try:
                    raw = io.open(p, 'rb').read()
                except OSError:
                    continue
                if b'TXT_KEY_CITY_NAME_' not in raw:
                    continue
                s = raw.decode('utf-8', 'replace')
                s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
                for m in pat.finditer(s):
                    eng = re.sub(r'\s+', ' ', m.group(2)).strip()
                    if eng:
                        out.append((m.group(1), eng, f))
    _city_cache.append(out)
    return out


def thread_word(title):
    """'the Sword' -> 'SWORD' (the word of BUILDING_HZ_CAPSTONE_<W> / PROMOTION_HZ_TRADITION_<W>)"""
    t = re.sub(r'^the\s+', '', (title or '').strip(), flags=re.I)
    return re.sub(r'[^A-Z0-9]+', '_', t.upper()).strip('_')


def fixed_types():
    """DECISIONS_R11 9 (tools-B 2026-11-28): the only Types one round-11 batch may name from ANOTHER round-11 batch:
    Type -> owner batch.  Per thread (group "thread") BUILDING_HZ_CAPSTONE_<W> (owner: the thread) and
    PROMOTION_HZ_TRADITION_<W> (owner: the promotions batch whose title names traditions, NA); the new civic
    categories in the "note" cell of the civics rows (CIVICOPTION_HZ_FAMILY / _CITIES / _DOCTRINE)."""
    act, _dropped = load_registry()
    trad = [c for c, v in act.items() if v['group'] == 'promotions' and 'tradition' in v['title'].lower()]
    trad = trad[0] if trad else 'NA'
    out = collections.OrderedDict()
    for c, v in act.items():
        if v['group'] == 'thread':
            w = thread_word(v['title'])
            if w:
                out['BUILDING_HZ_CAPSTONE_' + w] = c
                out['PROMOTION_HZ_TRADITION_' + w] = trad
        if v['group'] == 'civics':
            for t in re.findall(r'\bCIVICOPTION_[A-Z0-9_]+', v.get('note', '')):
                out[t] = c
    return out


def era_type(s):
    s = (s or '').strip().upper()
    if s.startswith('C2C_ERA_'):
        return s
    if s == 'STELLAR':
        return 'C2C_ERA_GALACTIC'
    return 'C2C_ERA_' + s if s else ''


def status():
    act, dropped = load_registry()
    groups = collections.OrderedDict()
    for c, v in act.items():
        groups.setdefault(v['group'], []).append(c)
    print('registry %s: %d active batches, %d dropped' % (BATCHES_TSV, len(act), len(dropped)))
    for g, cs in groups.items():
        print('  %-12s %s' % (g, ' '.join(cs)))
    if dropped:
        print('  dropped      %s' % ' '.join(sorted(dropped)))
    clash = [c for c in act if c in installed_codes()]
    if clash:
        print('  WARNING: codes already used by an installed batch: %s' % ' '.join(clash))
    techs, src = load_tech_plan()
    print('technologies: %d from %s' % (len(techs), {'plan': PLAN, 'draft': DRAFT}.get(src, 'nowhere (no plan, no draft)')))
    st = plan_state()
    n_final = sum(1 for p in techs.values() if p['state'] == 'final')
    print('plan state: %s (%d placed, %d draft-only%s)' % (
        st, n_final, len(techs) - n_final,
        '; marker %s present: only the plan counts' % os.path.basename(FINAL_MARKER) if st == 'final' else
        '; no marker %s: unplaced must rows of the draft stay known' % os.path.basename(FINAL_MARKER)
        if st == 'partial' else ''))
    present = [c for c in act if os.path.isdir(os.path.join(STAGING, c))]
    print('staged folders: %s' % (' '.join(present) or 'none'))
    print('names file: %s (%s)' % (NAMES, 'present' if os.path.exists(NAMES) else 'MISSING'))
    print('refs cache: %s (%s)' % (REFS, 'present' if os.path.exists(REFS) else 'MISSING: python tools\\build_refs_r11.py'))
    print('cut-off: live column %d (DECISIONS_R11 3)' % CUTOFF)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if len(sys.argv) > 1 and sys.argv[1] == 'status':
        status()
    else:
        print(__doc__)
