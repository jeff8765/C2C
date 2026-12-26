# -*- coding: utf-8 -*-
"""Round 17 "Mosaic" (r17-tools, Stage B 2026-12-19; goes to tools/hz_r17.py): the round's batch registry and its
install facts, in one place for tools/integrate.py, tools/assemble.py, tools/test_stage.py and art/build_art.py. Loaded
BY PATH as module "hz_r17_tools": content/r17/tools has an hz_r17 of its own (the authors' tools).

    python tools/hz_r17.py            print the registry, what each batch has staged, the mirror state

Registry: content/r17/BATCHES_R17.tsv, read at import, EVERY row in its order (ZZ, the tools' probe, never).
HZ_R17_DIR=<folder> reads another content/r17 (proofs).

ONE INSTALL UNIT (DECISIONS_R17 2): the eleven infill batches FP FQ FH FL FM FR FI FT FU FO FS and the generated guide
FG go in and out together. Remove: python tools/integrate.py remove FP FQ FH FL FM FR FI FT FU FO FS FG. Round 17 is
buildings only: BuildingInfo files, each batch's OWN button art defines (Horizons_<B>_CIV4ArtDefines_Building.xml),
texts, FG's concept pages and hints; the wonders' movie defines (World AND National, DECISIONS_R17 16) are written by
the art build into the shared generated Horizons_CIV4ArtDefines_Movie.xml, the buttons and splashes packed as for every
round. NO technology (the tech unit stays round 15's), no Python, no core patch, no map, no engine, no DLL. It installs
on top of the WHOLE round 16 (+ patch 16.1 when that is in); nothing of round 16 or earlier goes while it is in.

STAGING: the authors' tree is content/r17/staging/<B>; HZ/staging/<B> is a byte-exact MIRROR made by
content/r17/tools/_stageb/sync_staging_r17.py (plus MIRROR_R17.txt). mirror_problems() says when it is stale.
"""
import csv, filecmp, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
R17_DIR = os.environ.get('HZ_R17_DIR') or os.path.join(S, 'content', 'r17')
REGISTRY = os.path.join(R17_DIR, 'BATCHES_R17.tsv')
AUTHORS = os.path.join(R17_DIR, 'staging')            # the source tree (generators run there)
MIRROR_NOTE = 'MIRROR_R17.txt'
GROUPS = ('infill', 'guide')
NOT_CONTENT = ('reserved', 'dropped')
GUIDE = 'FG'

# nothing of round 17 is a pack-owned single file, a tools-side core patch or a watched core file
PACK_FILES = {}
OPTIONAL_PACK_FILES = ()
TOOL_PATCHES = {}
PATCH_PAYLOAD = {}
EXTRA_WATCH = {}


def _registry():
    try:
        with open(REGISTRY, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    except OSError:
        raise SystemExit('tools/hz_r17.py: %s is missing - the round-17 registry is required' % REGISTRY)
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
UNIT = [c for c in CODES if c not in RESERVED]          # the one install unit (12 codes)


def staged(b):
    """A round-17 batch is staged when HZ/staging/<B> holds module XML or texts and the code is a unit code."""
    if b in RESERVED or b not in CODES:
        return False
    d = os.path.join(S, 'staging', b)
    return any(os.path.isdir(os.path.join(d, sub)) for sub in ('Modules', 'XML'))


def pack_source(b, relp):
    """staging/<B>/<relp> (relp below Assets, '/') or None (round 17 has no pack file)."""
    p = os.path.join(S, 'staging', b, *relp.split('/'))
    return p if os.path.isfile(p) else None


def payload_source(b):
    return os.path.join(S, 'staging', b, '_work')


def lacking(batches):
    """['round 17 is ONE install unit: missing ..'] when batches hold SOME but not all of the unit."""
    have = [b for b in batches if b in UNIT]
    if not have:
        return []
    miss = [b for b in UNIT if b not in batches]
    return ['round 17 is ONE install unit: missing %s' % ' '.join(miss)] if miss else []


def _files(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            if not f.endswith('.pyc'):
                out[os.path.relpath(os.path.join(dp, f), root)] = os.path.join(dp, f)
    return out


def mirror_problems(batches=None):
    """[] when HZ/staging/<B> is byte for byte content/r17/staging/<B> (+ MIRROR_R17.txt) for every unit batch."""
    out = []
    for b in (batches or UNIT):
        if b not in UNIT:
            continue
        a, m = _files(os.path.join(AUTHORS, b)), _files(os.path.join(S, 'staging', b))
        if not a:
            out.append('%s: content/r17/staging/%s is empty or missing' % (b, b))
            continue
        if MIRROR_NOTE not in m:
            out.append('%s: HZ/staging/%s is not the round-17 mirror (no %s)' % (b, b, MIRROR_NOTE))
            continue
        m.pop(MIRROR_NOTE)
        bad = [k for k in a if k not in m or not filecmp.cmp(a[k], m[k], shallow=False)] + [k for k in m if k not in a]
        if bad:
            out.append('%s: the mirror differs in %d file(s) (%s)' % (b, len(bad), ', '.join(bad[:3])))
    return out


if __name__ == '__main__':
    print('registry: %s' % REGISTRY)
    for r in ROWS:
        print('  %s  %-7s %-9s staged %-5s %s' % (r['code'], r['group'], r['status'][:9], staged(r['code']), r['title']))
    print('unit: %d batches (%s); never staged: %s' % (len(UNIT), ' '.join(UNIT), ' '.join(sorted(RESERVED)) or 'none'))
    print('technologies of its own: none (the tech unit stays round 15\'s); Python / core patch / map / engine: none')
    mp = mirror_problems()
    print('mirror: %s' % ('current' if not mp else '%d problem(s): %s' % (len(mp), '; '.join(mp[:5]))))
