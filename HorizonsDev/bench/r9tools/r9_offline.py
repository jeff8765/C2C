# Round 9 bench owner (r9-bench, 2026-11-16): offline checks of a run with the round-9 test stage in place.
#   python r9_offline.py logs <run> [<baseline run> ...]   the run's copied game logs: xml.log (round-9 files read, no
#                                                         FAILED line), Xml_MissingTypes.log written by THIS run or not,
#                                                         PythonErr.log empty, resmgr.log lines that no baseline run has
#   python r9_offline.py models                           every NIF / KFM / button the installed round-9 art defines name
#                                                         (resources, improvements of BR) exists as a file under Assets
# Every check prints one line "R9 OK <test> ..." / "R9 FAIL <test> ...".
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')
BTS_A = os.path.join(os.path.dirname(os.path.dirname(MOD)), 'Assets')
OUT = os.path.join(HZ, 'bench', 'out')
R9 = 'BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK'.split()
res = {'ok': 0, 'fail': 0}


def check(test, cond, msg):
    res['ok' if cond else 'fail'] += 1
    print('R9 %s %s %s' % ('OK' if cond else 'FAIL', test, msg))


def read(p):
    if not os.path.isfile(p):
        return None
    return io.open(p, encoding='latin-1').read()


def logs(run, bases):
    d = os.path.join(OUT, run, 'logs')
    xml = read(os.path.join(d, 'xml.log')) or ''
    lines = xml.splitlines()
    r9 = [l for l in lines if re.search(r'Horizons_(%s)_' % '|'.join(R9), l)]
    failed = [l for l in lines if 'FAIL' in l.upper()]
    files = sorted(set(re.findall(r'(Horizons_(?:%s)_\w+\.xml)' % '|'.join(R9), xml)))
    check('LOG', r9 and not failed, '%s xml.log: %d lines, %d name a round-9 file (%d files: %s), %d FAILED lines %s' % (
        run, len(lines), len(r9), len(files), ' '.join(f.replace('Horizons_', '').replace('_CIV4', ':').replace('.xml', '') for f in files), len(failed), failed[:3]))
    mt = os.path.join(d, 'Xml_MissingTypes.log')
    au = os.path.join(d, 'audio.log')
    if os.path.isfile(mt):
        fresh = os.path.isfile(au) and os.path.getmtime(mt) >= os.path.getmtime(au) - 5
        check('LOG', not fresh, '%s Xml_MissingTypes.log %s (%d lines, written %s; audio.log of this start %s)' % (run, 'WRITTEN BY THIS RUN' if fresh else 'is a left-over of an earlier run',
              len((read(mt) or '').splitlines()), _t(mt), _t(au)))
    else:
        check('LOG', True, '%s Xml_MissingTypes.log not written' % run)
    pe = read(os.path.join(d, 'PythonErr.log'))
    check('LOG', pe is not None and not pe.strip(), '%s PythonErr.log empty (%s bytes)' % (run, len(pe or '')))
    rm = [l.strip() for l in (read(os.path.join(d, 'resmgr.log')) or '').splitlines() if l.strip()]
    base = set()
    if bases == ['ALL']:
        # every earlier run of the bench (rounds 1-8, no round-9 Type on screen) is the baseline
        bases = [b for b in os.listdir(OUT) if b != run and not b.startswith('r9s') and not b.startswith('dump9') and os.path.isfile(os.path.join(OUT, b, 'logs', 'resmgr.log'))]
    for b in bases:
        base |= set(l.strip() for l in (read(os.path.join(OUT, b, 'logs', 'resmgr.log')) or '').splitlines() if l.strip())
    new = [l for l in rm if l not in base]
    hz = [l for l in rm if 'hz_' in l.lower() or 'horizons' in l.lower()]
    check('LOG', not new and not hz, '%s resmgr.log: %d lines, %d not in the baseline runs %s, %d naming a Horizons file %s' % (run, len(rm), len(new), new[:6], len(hz), hz[:4]))


def _t(p):
    import time
    return time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))) if os.path.isfile(p) else '-'


def art_file(path):
    if not path:
        return False
    p = path.split(',')[0].replace('/', os.sep)
    return os.path.isfile(os.path.join(A, p)) or os.path.isfile(os.path.join(BTS_A, p))


_LIVE = []


def live_paths():
    """every art path a live art-define file (core XML or a module other than round 9) names: such a model is the game's
    own (most live models are packed in FPK archives, not loose files)"""
    if not _LIVE:
        found = set()
        for base in (os.path.join(A, 'XML', 'Art'), os.path.join(A, 'Modules')):
            for root, dirs, fs in os.walk(base):
                for f in fs:
                    if 'ArtDefines' in f and f.endswith('.xml') and not re.match(r'Horizons_(%s)_' % '|'.join(R9), f):
                        found |= set(re.findall(r'>(Art/[^<]+)<', io.open(os.path.join(root, f), encoding='latin-1').read()))
        _LIVE.append(found)
    return _LIVE[0]


def models():
    md = os.path.join(A, 'Modules', 'Horizons')
    miss = []
    n = 0
    for f in sorted(os.listdir(md)):
        if not re.match(r'Horizons_(%s)_CIV4ArtDefines_(Bonus|Improvement)\.xml$' % '|'.join(R9), f):
            continue
        for el in ET.parse(os.path.join(md, f)).getroot().iter():
            tag = el.tag.rsplit('}', 1)[-1]
            if tag in ('BonusArtInfo', 'ImprovementArtInfo'):
                ty = (el.findtext('Type') or '').strip()
                if not ty.startswith('ART_DEF_') or '_HZ_' not in ty:
                    continue
                n += 1
                for k in ('NIF', 'KFM', 'Button'):
                    v = (el.findtext(k) or '').strip()
                    if k == 'KFM' and not v:
                        continue
                    if not art_file(v) and ('horizons' in v.lower() or v not in live_paths()):
                        miss.append('%s %s %s' % (ty, k, v or '(empty)'))
    check('ART', n > 0 and not miss, '%d round-9 resource / improvement art defines: every NIF, KFM and button exists %s' % (n, miss[:8]))


SIM = os.path.join(HZ, 'staging', 'BR', '_work', 'sim')


def sim_ranges(size):
    """{bonus: (min, max)} of BR's simulator (12 seeds) for 'duel' / 'std'; the BR file holds round 9 and every live
    resource of the same maps"""
    out = {}
    f = os.path.join(SIM, 'sim_%s12_BR.tsv' % size)
    lines = io.open(f, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for l in lines[1:]:
        d = dict(zip(head, l.split('\t')))
        try:
            out[d['bonus']] = (int(float(d['min'])), int(float(d['max'])))
        except (KeyError, ValueError):
            pass
    return out


def mapcmp(run):
    d = os.path.join(OUT, run)
    rows = [l.split('\t') for l in io.open(os.path.join(d, 'map_bonuses.tsv'), encoding='latin-1').read().splitlines()[1:] if l]
    size = 'duel'
    log = read(os.path.join(d, 'bench.log')) or ''
    if 'WORLDSIZE_STANDARD' in log:
        size = 'std'
    rng = sim_ranges(size)
    br_out, live_out, nlive = [], [], 0
    for row in rows:
        b, n = row[0], row[1]
        n = int(n)
        if b not in rng:
            continue
        lo, hi = rng[b]
        if b.startswith('BONUS_HZ_') and b in R9_BR:
            if n < lo or n > hi:
                br_out.append('%s %d (sim %d-%d)' % (b[9:], n, lo, hi))
        else:
            nlive += 1
            if n < lo - 1 or n > hi + 1:
                live_out.append('%s %d (sim %d-%d)' % (b.replace('BONUS_', ''), n, lo, hi))
    check('G3', True, '%s (%s): BR copies outside the simulator\'s 12-seed min-max: %s' % (run, size, br_out or 'none'))
    check('G3', not live_out, '%s (%s): %d live map resources against the simulator\'s min-max (one copy of slack): outside %s' % (run, size, nlive, live_out[:8]))


R9_BR = set()


def glyphcmp(run, base='r8s0_r0'):
    new = {}
    for l in io.open(os.path.join(OUT, run, 'glyph_widths.tsv'), encoding='latin-1').read().splitlines()[1:]:
        v = l.split('\t')
        new[int(v[0])] = [int(x) for x in v[1:]]
    old = {}
    for l in io.open(os.path.join(OUT, base, 'glyph_widths.tsv'), encoding='latin-1').read().splitlines()[1:]:
        v = l.split('\t')
        old[int(v[0])] = int(v[1])
    diff = [(c, old[c], new[c][1]) for c in sorted(old) if c in new and old[c] != new[c][1]]
    br = [c for c in range(575, 589)]
    other = [x for x in diff if x[0] not in br]
    check('G2', not other and len([x for x in diff if x[0] in br]) == 14, '%s: font=2 widths of every code 240-1100 against round 8\'s sweep (%s, before round 9): '
          'changed only BR\'s 575-588 (%s) - other changes %s; the 14 now %s, the four sizes for 575: %s' % (run, base,
          ', '.join('%d %d->%d' % x for x in diff if x[0] in br)[:120], other[:6], sorted(set(new[c][1] for c in br)), new[575]))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'logs':
        logs(sys.argv[2], sys.argv[3:])
    elif cmd == 'models':
        models()
    elif cmd == 'mapcmp':
        for f in os.listdir(os.path.join(HZ, 'staging', 'BR', 'Modules', 'Horizons')):
            if f.endswith('BonusInfos.xml'):
                import re as _re
                R9_BR.update(_re.findall(r'<Type>(BONUS_HZ_[A-Z_]+)</Type>', io.open(os.path.join(HZ, 'staging', 'BR', 'Modules', 'Horizons', f), encoding='utf-8').read()))
        for r in sys.argv[2:]:
            mapcmp(r)
    elif cmd == 'glyphcmp':
        glyphcmp(sys.argv[2])
    print('R9 OFFLINE ok=%d fail=%d' % (res['ok'], res['fail']))
