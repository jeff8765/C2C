# -*- coding: utf-8 -*-
"""Round 16 "sunward" (r16-census, Stage B preparation 2026-12-07; goes to tools/hz_r16.py in Stage B proper): the
round's batch registry and its install facts, in one place for tools/integrate.py, tools/assemble.py,
tools/test_stage.py, tools/core_units.py and art/build_art.py. Loaded BY PATH as module "hz_r16_tools": content/r16/tools
has an hz_r16 of its own (the authors' tools).

    python tools/hz_r16.py            print the registry, what each batch has staged, the mirror state

Registry: content/r16/BATCHES_R16.tsv, read at import, EVERY row in its order. SP (pictures only: the painter's work for
the other batches) stages no game file: it is registered (never reused) but never staged(). HZ_R16_DIR=<folder> reads
another content/r16 (proofs).

ONE INSTALL UNIT (DECISIONS_R16): SW SU ST MF DY SF go in and out together. Remove: python tools/integrate.py remove SW
SU ST MF DY SF. Cross-batch references (SW's Python names ST's markers and MF's features; SF's stories are gated on ST's
markers and SW's hooks; MF's Cohort needs ST's feedstock; SU's tab reads SW's ledger) make a part-install unsafe.
Round 16 has NO technology of its own and no tech unit: the tech unit stays round 15's (generation r15). DY restates
two live entries by sparse merge entries (R16_TOOLS.md section C); one of them is a TechInfo file,
zDepend_Horizons_DY_CIV4TechInfos.xml, which is NOT part of a tech unit: tools/core_units.is_tech_file() leaves the
names in OVERRIDE_TECH_FILES out, so gather / install / remove carry it as an ordinary batch file (removing DY never
takes the core tech patch off). Python: PACK_FILES (SW's two modules, SU's tab) and ONE tools-side core patch (SW: the
"sunward" blocks in Assets/Python/EntryPoints/CvRandomEventInterface.py and Assets/Config/init.xml,
tools/apply_core_patch_sw.py, payload staging/SW/_work/blocks_SW.md); MF's model files under staging/MF/Assets/art
(integrate's round-6 art path). No map, no engine change, no DLL.

STAGING: the authors' tree is content/r16/staging/<B>; HZ/staging/<B> is a byte-exact MIRROR made by
content/r16/tools/sync_staging_r16.py (plus MIRROR_R16.txt). mirror_problems() says when it is stale.
"""
import csv, filecmp, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
R16_DIR = os.environ.get('HZ_R16_DIR') or os.path.join(S, 'content', 'r16')
REGISTRY = os.path.join(R16_DIR, 'BATCHES_R16.tsv')
AUTHORS = os.path.join(R16_DIR, 'staging')            # the source tree (generators run there)
MIRROR_NOTE = 'MIRROR_R16.txt'
FIRST_COLUMN = 171              # nothing of round 16 before live column 171
CUTOFF_COLUMN = FIRST_COLUMN - 1
GROUPS = ('python', 'xml generated', 'xml + art', 'xml', 'events', 'map')   # patch 16.1: + map (SM)
NOT_CONTENT = ('reserved', 'dropped')

# Pack-owned single files of round 16 (paths below Assets, '/'): integrate.PACK_FILES gets these
PACK_FILES = {
    'Python/Contrib/HzSunward.py': 'SW',            # the swarm: berths, ledgers, stages, mass, beam, hooks, stories
    'Python/Contrib/HzSunwardData.py': 'SW',        # its tables
    'Python/Contrib/HzSunwardScreen.py': 'SU',      # the Swarm tab of the History screen (registered by HzSunward)
    # patch 16.1 "Sun Room" (r16-census, Stage B 16.1; tools/hz_p161.py): batch SL
    'Python/Contrib/HzSolLayout.py': 'SL',          # the layout rule shared by the map script v5 and the painter
    'Python/Contrib/HzGrow.py': 'SL',               # the one-time painter of a grown map (registered first)
    'Python/Contrib/HzGrowRemap.py': 'SL',          # the record remaps it calls (r16-py)
}
OPTIONAL_PACK_FILES = ()
# the tools-side core-patch script (check | apply | revert --root R) and its payload (gathered into final/patches/SW)
TOOL_PATCHES = {'SW': ('apply_core_patch_sw.py',), 'SL': ('apply_core_patch_sl.py',)}   # SL: patch 16.1
PATCH_PAYLOAD = {'SW': ('blocks_SW.md',), 'SL': ('blocks_SL.md',)}
# files SW's script changes OUTSIDE Assets/Python (the test stage watches them too)
EXTRA_WATCH = {'SW': ('Config/init.xml',), 'SL': ('Config/init.xml',)}
# module TechInfo files that are sparse merge entries of LIVE technologies, not a tech unit (lower case; core_units)
OVERRIDE_TECH_FILES = ('zdepend_horizons_dy_civ4techinfos.xml',)
OVERRIDE_TAGS = ('Type', 'iCost')


def _registry():
    try:
        with open(REGISTRY, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    except OSError:
        raise SystemExit('tools/hz_r16.py: %s is missing - the round-16 registry is required' % REGISTRY)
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
DROPPED = RESERVED                                      # integrate's name for "never staged" (SP: pictures only)
# patch 16.1 "Sun Room" (r16-census, Stage B 16.1): SL + SM are a SECOND unit on top of the whole round 16, in and
# out together (tools/hz_p161.py: the files it replaces are kept at install and put back by remove SL SM)
P161 = [c for c in CODES if c in ('SL', 'SM')]
P161_MAP = 'v5'                                         # SM's map script: HZ/mapfix/v5/C2C_Sol.py
UNIT = [c for c in CODES if c not in RESERVED and c not in P161]   # the one install unit (6 codes)


def staged(b):
    """A round-16 batch is staged when HZ/staging/<B> holds module XML, texts or Python and the code is a unit code."""
    if b in RESERVED or b not in CODES:
        return False
    d = os.path.join(S, 'staging', b)
    if b == 'SM':                   # patch 16.1: the map script alone
        return os.path.isfile(os.path.join(d, 'PrivateMaps', 'C2C_Sol.py'))
    return any(os.path.isdir(os.path.join(d, sub)) for sub in ('Modules', 'XML', 'Python'))


def pack_source(b, relp):
    """staging/<B>/<relp> (relp below Assets, '/') or None."""
    p = os.path.join(S, 'staging', b, *relp.split('/'))
    return p if os.path.isfile(p) else None


def payload_source(b):
    """SW's payload blocks_SW.md is staged in staging/SW/_work (the author's file, mirrored byte for byte)."""
    return os.path.join(S, 'staging', b, '_work')


def tool_patches(b):
    return [os.path.join(HERE, f) for f in TOOL_PATCHES.get(b, ()) if os.path.isfile(os.path.join(HERE, f))]


def lacking(batches):
    """['round 16 is ONE install unit ...: missing ..'] when batches hold SOME but not all of the unit."""
    out = []
    p = [b for b in batches if b in P161]
    if p and len(p) != len(P161):
        out.append('patch 16.1 is ONE install unit: missing %s' % ' '.join(b for b in P161 if b not in batches))
    have = [b for b in batches if b in UNIT]
    if not have:
        return out
    miss = [b for b in UNIT if b not in batches]
    return out + (['round 16 is ONE install unit: missing %s' % ' '.join(miss)] if miss else [])


def is_override_tech_file(name):
    return os.path.basename(name).lower() in OVERRIDE_TECH_FILES


def override_problems(path):
    """[problem] for a module TechInfo file of OVERRIDE_TECH_FILES: every entry restates a LIVE (non-pack) technology
    with exactly Type + iCost (R16_TOOLS.md section C). Comments are blanked first."""
    try:
        t = re.sub(r'<!--.*?-->', '', open(path, encoding='latin-1').read(), flags=re.S)
    except OSError as e:
        return ['%s: %s' % (os.path.basename(path), e)]
    out = []
    ents = re.findall(r'<TechInfo>(.*?)</TechInfo>', t, re.S)
    if not ents:
        out.append('%s holds no TechInfo' % os.path.basename(path))
    for e in ents:
        tags = re.findall(r'<(\w+)>', e)
        m = re.search(r'<Type>\s*(\w+)\s*</Type>', e)
        typ = m.group(1) if m else '?'
        if sorted(tags) != sorted(OVERRIDE_TAGS):
            out.append('%s: %s holds %s, not exactly %s' % (os.path.basename(path), typ, '+'.join(tags), '+'.join(OVERRIDE_TAGS)))
        if typ.startswith('TECH_HZ_'):
            out.append('%s: %s is a pack technology (a tech-unit Type), not a live core one' % (os.path.basename(path), typ))
    return out


def _files(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            if not f.endswith('.pyc'):
                out[os.path.relpath(os.path.join(dp, f), root)] = os.path.join(dp, f)
    return out


def mirror_problems(batches=None):
    """[] when HZ/staging/<B> is byte for byte content/r16/staging/<B> (+ MIRROR_R16.txt) for every unit batch."""
    out = []
    for b in (batches or UNIT + P161):
        if b not in UNIT and b not in P161:
            continue
        a, m = _files(os.path.join(AUTHORS, b)), _files(os.path.join(S, 'staging', b))
        if not a:
            out.append('%s: content/r16/staging/%s is empty or missing' % (b, b))
            continue
        if MIRROR_NOTE not in m:
            out.append('%s: HZ/staging/%s is not the round-16 mirror (no %s)' % (b, b, MIRROR_NOTE))
            continue
        m.pop(MIRROR_NOTE)
        bad = [k for k in a if k not in m or not filecmp.cmp(a[k], m[k], shallow=False)] + [k for k in m if k not in a]
        if bad:
            out.append('%s: the mirror differs in %d file(s) (%s)' % (b, len(bad), ', '.join(bad[:3])))
    return out


if __name__ == '__main__':
    print('registry: %s' % REGISTRY)
    for r in ROWS:
        pf = [p.split('/')[-1] for p, b in sorted(PACK_FILES.items()) if b == r['code'] and pack_source(b, p)]
        print('  %s  %-14s %-9s staged %-5s %s%s' % (r['code'], r['group'], r['status'][:9], staged(r['code']), r['title'],
                                                   ('  pack files: ' + ', '.join(pf)) if pf else ''))
    print('unit: %d batches (%s); never staged: %s' % (len(UNIT), ' '.join(UNIT), ' '.join(sorted(RESERVED)) or 'none'))
    print('technologies of its own: none (the tech unit stays round 15\'s); override tech files: %s'
          % ', '.join(OVERRIDE_TECH_FILES))
    mp = mirror_problems()
    print('mirror: %s' % ('current' if not mp else '%d problem(s): %s' % (len(mp), '; '.join(mp[:5]))))
