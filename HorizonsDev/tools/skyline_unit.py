# -*- coding: utf-8 -*-
"""Round 12 Act II "Skylines" (r12-tools, 2026-12-01): wonder models in the shared generated building art-define file.

A wonder's 3D model in its city is its building art define's <LSystem>, <fScale>, <fInterfaceScale> and <NIF>
(DECISIONS_R12 5). The art defines of the pack's buildings live in ONE generated file,
Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Building.xml (art/build_art.py pack). The real install regenerates it
with `pack --skyline=<batches>`; a TEST STAGE swaps the installed file for the same bytes that pack would write:

    new = live file with each wonder's entry  building_art_define(t, button)  replaced by  building_art_define(t, button, row)

(both strings from art/build_art.py itself, so the stage cannot drift from the art build; R12_TOOLS.md proves that
`pack --skyline=VK` and this substitution of `pack` give the same bytes). An entry that is not exactly the empty
template (a wonder that is not installed, one that has a model already, a file somebody edited) is refused.

    python tools/skyline_unit.py plan VK [VL ...]      read only: what a stage / install would change (HZ_MOD_ROOT works)

Used by tools/test_stage.py (install / remove / status) and tools/integrate.py (round 12, Act II).
"""
import hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
ART_FILE = 'Horizons_CIV4ArtDefines_Building.xml'
ENTRY = re.compile(r'\t\t<BuildingArtInfo>\n\t\t\t<Type>(ART_DEF_[A-Z0-9_]+)</Type>\n.*?\t\t</BuildingArtInfo>\n', re.S)


def _ba():
    sys.path.insert(0, os.path.join(S, 'art'))
    import build_art
    return build_art


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def model_batches(batches):
    """The batches among `batches` that carry a model table staging/<B>/_work/models_<B>.tsv (VK, VL, VM ...)."""
    return [b for b in batches if os.path.isfile(os.path.join(S, 'staging', b, '_work', 'models_%s.tsv' % b))]


def art_path(mod):
    return os.path.join(mod, 'Assets', 'Modules', 'Horizons', ART_FILE)


def transform(text, rows, forward=True, skip_installed=None):
    """text with every row's entry switched from the empty template to the model (forward) or back.
    -> (new text, [problems]). Each entry must exist exactly once and be exactly the expected template.
    Stage G3 (r12-bench3, 2026-12-02): skip_installed = a list - a forward entry that ALREADY is exactly the model entry
    (the wonder's model is installed) is left as it is and its Type appended to the list (test_stage --over-installed)."""
    ba = _ba()
    probs = []
    for t in sorted(rows):
        want = 'ART_DEF_' + t
        hits = [m for m in ENTRY.finditer(text) if m.group(1) == want]
        if len(hits) != 1:
            probs.append('%s: %d entries in %s (need exactly 1 - is the wonder installed?)' % (want, len(hits), ART_FILE))
            continue
        old = hits[0].group(0)
        btn = re.search(r'<Button>([^<]*)</Button>', old)
        if not btn:
            probs.append('%s: the entry has no <Button>' % want)
            continue
        empty = ba.building_art_define(t, btn.group(1), None)
        model = ba.building_art_define(t, btn.group(1), rows[t])
        src, dst = (empty, model) if forward else (model, empty)
        if forward and skip_installed is not None and old == model:
            skip_installed.append(t)
            continue
        if old != src:
            probs.append('%s: the entry is not %s - %s' % (want, 'the empty template the art build writes' if forward else
                                                            'the model entry this stage wrote', ' / '.join(
                l.strip() for l in old.splitlines()[2:7])))
            continue
        text = text[:hits[0].start()] + dst + text[hits[0].end():]
    return text, probs


def plan(mod, batches, over_installed=False):
    """What a stage of the model batches would change. -> dict(path, before, after (bytes), sha_before, sha_after,
    rows, nifs (the 'Art/...' paths the new entries name), problems, lines)."""
    ba = _ba()
    mb = model_batches(batches)
    rows, probs = ba.skyline_models(mb)
    p = art_path(mod)
    out = dict(path=p, batches=mb, rows=rows, problems=list(probs), lines=[], before=None, after=None,
               sha_before=None, sha_after=None, nifs=sorted(r['nif'] for r in rows.values()))
    if not mb:
        return out
    if not os.path.isfile(p):
        out['problems'].append('%s does not exist (the pack is not installed)' % p)
        return out
    raw = open(p, 'rb').read()
    try:
        text = raw.decode('ascii')
    except UnicodeDecodeError:
        out['problems'].append('%s is not ASCII - not a file the art build wrote' % ART_FILE)
        return out
    if '\r' in text:
        out['problems'].append('%s has CR line ends - not a file the art build wrote' % ART_FILE)
        return out
    same = [] if over_installed else None
    new, pr = transform(text, rows, True, same)
    out['problems'] += pr
    out['installed_rows'] = same or []
    if not pr:
        # (Stage G3: only the rows this stage switched are switched back for the check)
        back, pr2 = transform(new, dict((t, r) for t, r in rows.items() if t not in (same or [])), False)
        if pr2 or back != text:
            out['problems'].append('the switch back does not give the installed bytes (%s)' % '; '.join(pr2))
    # a model Type defined in another module art-define file would win or clash: refuse
    mdir = os.path.dirname(p)
    for f in sorted(os.listdir(mdir)):
        if f != ART_FILE and 'artdefines_building' in f.lower():
            other = open(os.path.join(mdir, f), 'rb').read().decode('latin-1')
            other = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), other, flags=re.S)
            for t in rows:
                if '<Type>ART_DEF_%s</Type>' % t in other:
                    out['problems'].append('ART_DEF_%s is also defined in %s' % (t, f))
    out['before'], out['after'] = raw, new.encode('ascii')
    out['sha_before'] = hashlib.sha256(raw).hexdigest()
    out['sha_after'] = hashlib.sha256(out['after']).hexdigest()
    for t in sorted(rows):
        r = rows[t]
        out['lines'].append('%s (%s): %s, fScale %s, fInterfaceScale %s, %s' % (t, r['batch'], r['lsystem'], r['fscale'],
                                                                             r['finterfacescale'], r['nif']))
    return out


def table_rows(batches):
    """{building type: row} of the model tables of these batches as written (no staged-file test: for removal)."""
    import csv
    out = {}
    for b in batches:
        p = os.path.join(S, 'staging', b, '_work', 'models_%s.tsv' % b)
        if os.path.isfile(p):
            with open(p, encoding='ascii', newline='') as fh:
                for r in csv.DictReader(fh, delimiter='\t'):
                    if r.get('building_type'):
                        out[r['building_type'].strip()] = dict(r, batch=b)
    return out


def _entry(text, t):
    hits = [m for m in ENTRY.finditer(text) if m.group(1) == 'ART_DEF_' + t]
    return hits[0] if len(hits) == 1 else None


def state(mod, batches):
    """{'model': [types whose entry carries their table's model], 'empty': [... the empty template], 'missing': [types
    whose entry carries neither], 'absent': [types without exactly one entry]} in the installed shared file."""
    ba = _ba()
    rows = table_rows(batches)
    out = dict(model=[], empty=[], missing=[], absent=[])
    p = art_path(mod)
    text = open(p, 'rb').read().decode('latin-1') if os.path.isfile(p) else ''
    for t in sorted(rows):
        m = _entry(text, t)
        if not m:
            out['absent'].append(t)
            continue
        btn = re.search(r'<Button>([^<]*)</Button>', m.group(0))
        b = btn.group(1) if btn else ''
        if m.group(0) == ba.building_art_define(t, b, rows[t]):
            out['model'].append(t)
        else:
            out['empty' if m.group(0) == ba.building_art_define(t, b, None) else 'missing'].append(t)
    return out


def revert_live(mod, batches):
    """Removal of model batches (integrate.py remove VK ...): every entry of their tables goes back to the empty
    template the art build writes without --skyline (whatever model it carries now - also one of an older table).
    Written complete or not at all. -> (lines, problems)."""
    ba = _ba()
    rows = table_rows(batches)
    p = art_path(mod)
    if not rows or not os.path.isfile(p):
        return [], []
    raw = open(p, 'rb').read()
    text = raw.decode('latin-1')
    lines, probs, n = [], [], 0
    for t in sorted(rows):
        m = _entry(text, t)
        if not m:
            lines.append('%s: no entry in %s (left alone)' % (t, ART_FILE))
            continue
        btn = re.search(r'<Button>([^<]*)</Button>', m.group(0))
        if not btn:
            probs.append('%s: its entry has no <Button>' % t)
            continue
        empty = ba.building_art_define(t, btn.group(1), None)
        if m.group(0) != empty:
            text = text[:m.start()] + empty + text[m.end():]
            n += 1
    if probs:
        return lines, probs
    if n:
        new = text.encode('latin-1')
        tmp = p + '.hz-tmp'
        with open(tmp, 'wb') as f:
            f.write(new)
        os.replace(tmp, p)
        lines.append('%s: %d wonder models taken out of their art defines (%s)' % (ART_FILE, n, ' '.join(batches)))
    else:
        lines.append('%s: no model of %s in it' % (ART_FILE, ' '.join(batches)))
    return lines, probs


def staged_art(batch):
    """[(source file, path below Assets/art with '/')] of a batch's staged Assets/art."""
    root = os.path.join(S, 'staging', batch, 'Assets', 'art')
    out = []
    for base, dirs, files in os.walk(root):
        for f in sorted(files):
            q = os.path.join(base, f)
            out.append((q, os.path.relpath(q, root).replace(os.sep, '/')))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'plan':
        mod = os.environ.get('HZ_MOD_ROOT') or os.path.dirname(S)
        pl = plan(mod, [x.upper() for x in a[1:]])
        print('model batches: %s' % (' '.join(pl['batches']) or 'none'))
        for l in pl['lines']:
            print('  ' + l)
        for l in pl['problems']:
            print('  PROBLEM: ' + l)
        if pl['after'] is not None:
            print('%s: %s -> %s (%d -> %d bytes)' % (ART_FILE, pl['sha_before'][:16], pl['sha_after'][:16],
                                                    len(pl['before']), len(pl['after'])))
        sys.exit(1 if pl['problems'] else 0)
    raise SystemExit(__doc__)
