# -*- coding: utf-8 -*-
"""Round 13 "Deep Time" (tools, 2026-12-05): the round's batch registry and its install facts, in one place for
tools/integrate.py, tools/assemble.py, tools/test_stage.py, tools/validate_r13.py and tools/names_r13.py.

    python tools/hz_r13.py            print the registry, what each batch has staged, and the live map script

Registry: content/r13/BATCHES_R13.tsv (code, act I | II | III, kind, status, note), read at import, every row in its
order ("dropped" rows stay listed - an installed batch can always be removed - but are never staged()).
HZ_R13_DIR=<folder> reads another content/r13 (proofs). Without the file: the list of DECISIONS_R13 14.

Acts (DECISIONS_R13 14, coordinator's brief 2026-12-05): I = DT DM FD (+ DX), II = YA, III = NC. DX (GUIDE_BATCH, the
guide pages written by tools/gen_dx.py) is the companion of Acts I AND II: gathered whenever either is. DT (the run time, the
shelf terrain, the markers) is needed by EVERY act: an assembly that takes any round-13 batch takes DT too
(CORE_BATCH), and DT is removed last. DM (the map script + the pure rules) without DT is harmless: the script falls
back to the Holocene when TERRAIN_HZ_SHELF does not exist.

Layout of a staged batch: as round 12 (hz_r12.pack_source): a pack file as staging/<B>/<path below Assets> or
staging/<B>/Assets/<path>, never both. DM's map script is NOT staged: its one source is HZ/mapfix/v4/C2C_Sol.py
(MAP_VERSION), owned by r13-map; assemble.py stages it into final/PrivateMaps when DM is assembled, mapfix/v3
otherwise.
"""
import csv, hashlib, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
R13_DIR = os.environ.get('HZ_R13_DIR') or os.path.join(S, 'content', 'r13')
REGISTRY = os.path.join(R13_DIR, 'BATCHES_R13.tsv')
FALLBACK = [('DT', 'I', 'core'), ('DM', 'I', 'map'), ('FD', 'I', 'xml'), ('DX', 'I', 'guide'), ('YA', 'II', 'xml'),
            ('NC', 'III', 'xml')]
ACTS = ('I', 'II', 'III')
CORE_BATCH = 'DT'               # shipped with every act, removed last
MAP_BATCH = 'DM'
GUIDE_BATCH = 'DX'
CUTOFF_COLUMN = 34              # DECISIONS_R13 5: nothing buildable of round 13 at column 34 or earlier unless Ice-Age gated
ICE_AGE_MARKER = 'BUILDING_HZ_MARK_ICE_AGE'         # DECISIONS_R13 11: every FD item needs it
EPOCH_MARKER_PREFIX = 'BUILDING_HZ_MARK_EPOCH_'     # ... and every YA buildable one of these (or _SEEN_ ones)
SHELF_TERRAIN = 'TERRAIN_HZ_SHELF'                  # DECISIONS_R13 7: the one new terrain
# the story pacer (turn % 48 == 8 * rank + shift): shifts taken by earlier rounds (CENSUS_R13 E)
STORY_SHIFTS_TAKEN = {0: 'r7 HzTapestry', 2: 'r11 HzGrandeur', 3: 'r12 HzWorldwright', 4: 'r8 HzCrescendo'}

# Pack-owned single files of round 13 (paths below Assets, '/'): integrate.PACK_FILES gets these
PACK_FILES = {
    'Python/Contrib/HzDeepTime.py': 'DT',           # the run time: states, pulses, forecast, markers, the question
    'Python/Contrib/HzDeepTimeData.py': 'DT',       # its tables
    'Python/Contrib/HzDeepTimeRules.py': 'DT',      # the pure rules shared by the map script and the run time
}
# DECISIONS_R13 19: a pack file installed with one batch but AUTHORED in another batch's staging folder (r13-map writes
# the rules module; it installs and goes with DT, in every game). pack_source reads it from there; gather / the test
# stage copy it with its owner; the author's folder never ships it itself.
SOURCE_OF = {'Python/Contrib/HzDeepTimeRules.py': 'DM'}
OPTIONAL_PACK_FILES = ()
# tools-side core-patch scripts (check | apply | revert --root R)
TOOL_PATCHES = {'DT': ('apply_core_patch_dt.py',)}
# the payload of a batch's core-patch script (gathered into final/patches/<B>; read from staging/<B>/Python, else
# staging/<B>/_work/blocks). OPTIONAL_PAYLOAD: copied when staged, the script works without it
PATCH_PAYLOAD = {'DT': ('wrappers_DT.py', 'patch_init_DT.md')}
OPTIONAL_PAYLOAD = {'DT': ('patch_history_DT.md',)}
# files a round-13 script changes OUTSIDE Assets/Python (the test stage watches them too)
EXTRA_WATCH = {'DT': ('Config/init.xml',)}
# what must ship together (gather, test stage, remove): everything needs DT
NEEDS = {'DM': ('DT',), 'FD': ('DT',), 'DX': ('DT',), 'YA': ('DT',), 'NC': ('DT',)}
# remove order when several go at once (dependents first, DT last)
REMOVE_ORDER = ('NC', 'YA', 'FD', 'DX', 'DM', 'DT')

# ---- the map script (DM)
# HZ_R13_MAPFIX=<dir>: a frozen copy of mapfix/<version>/C2C_Sol.py for proofs while r13-map edits v4 (never for the game)
MAPFIX = os.environ.get('HZ_R13_MAPFIX') or os.path.join(S, 'mapfix')
MAP_VERSION = 'v4'              # what DM installs
BASE_MAP = 'v3'                 # what was live before round 13 (sha1 f0e068244afe..., 45,848 bytes, 2026-11-17)
MAP_REL = ('PrivateMaps', 'C2C_Sol.py')


def map_source(version=MAP_VERSION):
    return os.path.join(MAPFIX, version, 'C2C_Sol.py')


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def map_versions():
    """{sha1: 'mapfix/<dir>'} of every C2C_Sol.py under HZ/mapfix (one level)."""
    out = {}
    if os.path.isdir(MAPFIX):
        for d in sorted(os.listdir(MAPFIX)):
            h = sha1(os.path.join(MAPFIX, d, 'C2C_Sol.py'))
            if h and h not in out:
                out[h] = 'mapfix/' + d
    return out


def map_name(path):
    """What the map script at path is: 'mapfix/v3', 'mapfix/v4', 'the original (pre-Horizons)', 'missing' or 'unknown'."""
    h = sha1(path)
    if h is None:
        return 'missing'
    v = map_versions().get(h)
    if v:
        return v
    if h == sha1(path + '.pre-horizons.bak'):
        return 'the original (pre-Horizons)'
    return 'unknown (sha1 %s)' % h[:12]


def _registry():
    try:
        with open(REGISTRY, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    except OSError:
        return [dict(code=c, act=a, kind=k, status='planned', note='') for c, a, k in FALLBACK]
    out, seen = [], set()
    for r in rows:
        c = (r.get('code') or '').strip().upper()
        if not re.match(r'^[A-Z]{2}$', c) or c in seen:
            continue
        seen.add(c)
        act = (r.get('act') or '').strip().upper()
        if act not in ACTS:
            raise SystemExit('tools/hz_r13.py: BATCHES_R13.tsv row %s has act %r (I, II or III)' % (c, act))
        out.append(dict(code=c, act=act, kind=(r.get('kind') or '').strip().lower(),
                        status=(r.get('status') or '').strip().lower(), note=(r.get('note') or '').strip()))
    return out


ROWS = _registry()
CODES = [r['code'] for r in ROWS]
DROPPED = set(r['code'] for r in ROWS if r['status'].startswith('dropped'))
ACT_OF = dict((r['code'], r['act']) for r in ROWS)
KIND_OF = dict((r['code'], r['kind']) for r in ROWS)


def act_batches(act):
    return [c for c in CODES if ACT_OF[c] == act]


def staged(b):
    """A round-13 batch is staged when its folder holds something to install (module XML, texts, art, Python) and it
    is not dropped. DM is the map script alone (DECISIONS_R13 19): staged when mapfix/v4/C2C_Sol.py exists."""
    if b in DROPPED:
        return False
    if b == MAP_BATCH:
        return os.path.isfile(map_source())
    d = os.path.join(S, 'staging', b)
    if not os.path.isdir(d):
        return False
    for sub in (('Modules',), ('XML',), ('Assets', 'art'), ('Assets', 'Python'), ('Python',)):
        if os.path.isdir(os.path.join(d, *sub)):
            return True
    return False


def pack_source(b, relp):
    """The staged source of a pack file (relp below Assets, '/') of batch b, or None. SystemExit when both layouts exist.
    A file of SOURCE_OF is read from its author's folder (HzDeepTimeRules.py: staging/DM, installed with DT)."""
    b = SOURCE_OF.get(relp, b)
    a = os.path.join(S, 'staging', b, *relp.split('/'))
    c = os.path.join(S, 'staging', b, 'Assets', *relp.split('/'))
    if os.path.isfile(a) and os.path.isfile(c):
        raise SystemExit('staging/%s holds %s twice (%s and %s) - keep ONE copy' % (b, relp, a, c))
    return a if os.path.isfile(a) else (c if os.path.isfile(c) else None)


def tool_patches(b):
    return [os.path.join(HERE, f) for f in TOOL_PATCHES.get(b, ()) if os.path.isfile(os.path.join(HERE, f))]


def with_core(batches):
    """batches + DT when any round-13 batch is among them (DT ships with every act), in registry order."""
    bs = set(batches)
    if bs & set(CODES) and CORE_BATCH in CODES:
        bs.add(CORE_BATCH)
    return [c for c in CODES if c in bs] + [b for b in batches if b not in CODES]


def lacking(batches):
    """['FD (needs DT)', ...] for the round-13 batches of `batches` whose NEEDS are not among them."""
    return sorted(set('%s (needs %s)' % (b, n) for b in batches for n in NEEDS.get(b, ()) if n not in batches))


if __name__ == '__main__':
    print('registry: %s%s' % (REGISTRY, '' if os.path.isfile(REGISTRY) else ' (MISSING - fallback list)'))
    for r in ROWS:
        pf = [p for p, b in sorted(PACK_FILES.items()) if b == r['code'] and pack_source(b, p)]
        print('  %s  act %-3s %-6s %-9s staged %-5s %s' % (r['code'], r['act'], r['kind'], r['status'], staged(r['code']),
                                                         ('pack files: ' + ', '.join(p.split('/')[-1] for p in pf)) if pf else ''))
    mod = os.path.dirname(S)
    print('map script %s: %s; %s: %s' % (MAP_VERSION, 'present' if os.path.isfile(map_source()) else 'NOT WRITTEN YET',
                                         os.path.join(*MAP_REL), map_name(os.path.join(mod, *MAP_REL))))
