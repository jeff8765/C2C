# -*- coding: utf-8 -*-
"""Round 12 "Worldwright": the accepted re-homes of round 12 (r12-tools, 2026-12-01; DECISIONS_R12 11.1 and 11.4).

    python tools\\rehome_r12.py check      what apply would do, row by row (the default; writes nothing)
    python tools\\rehome_r12.py apply      marked lines in the pack's staged XML (idempotent)
    python tools\\rehome_r12.py revert     every round-12 mark taken out (the staged files byte-identical to before)

Table content\\r12\\rehome_r12.tsv (kind, type, old_tech - "*" = whatever it is now -, new_tech, decision). Every row is a
PACK Type of an earlier round (own mode, as rounds 7, 8 and 11 did for the pack's own buildings): the technology tag of
its entry in the staged file that defines it (staging\\<B>\\Modules\\Horizons\\*.xml, not a zDepend_ merge file) becomes
    <PrereqTech>NEW</PrereqTech><!-- hz-rehome r12: was OLD -->
An older round's mark on the same line stays behind it (tools/integrate.unmark_rehomes takes the newest first). The
owner of round 12's marks is batch KT (integrate.REHOME_OWNERS['r12']): `integrate.py remove KT` puts every marked line
of the installed files back, and an assembly without Act I takes them back in final/ (integrate.gather). A core Type
(merge entry) is not handled here - none is decided for round 12.
Refused (nothing written): a Type that no staged file or more than one defines; an entry without exactly one direct
<PrereqTech> (BuildingInfo, BuildInfo, ImprovementInfo, UnitInfo, RouteInfo) or <TechPrereq> (other kinds); a present
technology that is not the row's old_tech; a new technology that is not in content\\r12\\plan\\techs.tsv at column 27 or
later. Writes only HZ\\staging (and the ledger content\\r12\\rehome_applied_r12.tsv). Nothing under <mod>\\Assets.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hz_r12   # noqa: E402

STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
TABLE = os.path.join(hz_r12.R12_DIR, 'rehome_r12.tsv')
LEDGER = os.path.join(hz_r12.R12_DIR, 'rehome_applied_r12.tsv') if not os.environ.get('HZ_STAGING') else \
    os.path.join(STAGING, 'rehome_applied_r12.tsv')        # (a proof on a scratch staging keeps its ledger there)
MARK = 'hz-rehome r12'
TAG_OF = {'BuildingInfo': 'PrereqTech', 'BuildInfo': 'PrereqTech', 'ImprovementInfo': 'PrereqTech', 'UnitInfo': 'PrereqTech',
          'RouteInfo': 'PrereqTech'}
ENTRY = re.compile(r'<(\w+Info)>\s*<Type>\s*(\w+)\s*</Type>.*?</\1>', re.S)


KIND_WORD = {'improvement': 'ImprovementInfo', 'build': 'BuildInfo', 'building': 'BuildingInfo', 'unit': 'UnitInfo',
             'route': 'RouteInfo'}
CONFLICTS = []


def rows():
    """The rows of content/r12/rehome_r12.tsv (kind, type, old_tech, new_tech, decision) and of every round-12 batch's
    own table staging/<B>/rehome_<B>.tsv (type, kind - improvement / build / building / unit -, old_tech, new_tech,
    why; DECISIONS_R12 16: KA's Polder rows). A Type in two tables with other technologies is a CONFLICT (refused)."""
    out, seen = [], {}
    tables = [(TABLE, 'content')] + [(os.path.join(STAGING, b, 'rehome_%s.tsv' % b), b) for b in hz_r12.CODES]
    for path, src in tables:
        if not os.path.isfile(path):
            continue
        lines = io.open(path, encoding='utf-8-sig').read().splitlines()
        head = [h.strip() for h in lines[0].split('\t')] if lines else []
        for line in lines[1:]:
            r = dict(zip(head, [x.strip() for x in line.split('\t')]))
            t = r.get('type', '')
            if not t:
                continue
            kind = r.get('kind', '')
            row = dict(kind=KIND_WORD.get(kind.lower(), kind), type=t, old=r.get('old_tech', ''), new=r.get('new_tech', ''),
                       why=r.get('decision') or r.get('why', ''), src=src)
            if t in seen:
                if (seen[t]['new'], seen[t]['old']) != (row['new'], row['old']) and '*' not in (seen[t]['old'], row['old']):
                    CONFLICTS.append('%s: %s says %s -> %s, %s says %s -> %s' % (t, seen[t]['src'], seen[t]['old'],
                                                                              seen[t]['new'], src, row['old'], row['new']))
                elif seen[t]['new'] != row['new']:
                    CONFLICTS.append('%s: %s and %s name other new technologies' % (t, seen[t]['src'], src))
                continue
            seen[t] = row
            out.append(row)
    return out


def plan_cols():
    """Type -> column of every round-12 technology: TECH_PLAN_R12.tsv (round 12, x_new) when it exists, else
    plan/techs.tsv (col)."""
    sys.path.insert(0, HERE)
    import r12_as_r11
    techs, src = r12_as_r11.load_tech_plan()
    if techs:
        return dict((t, p['x']) for t, p in techs.items())
    out = {}
    p = os.path.join(hz_r12.R12_DIR, 'plan', 'techs.tsv')
    lines = io.open(p, encoding='utf-8-sig').read().splitlines() if os.path.isfile(p) else []
    if lines:
        head = lines[0].split('\t')
        for line in lines[1:]:
            r = dict(zip(head, line.split('\t')))
            try:
                out[r.get('type', '').strip()] = int(float(r.get('col', '')))
            except ValueError:
                out[r.get('type', '').strip()] = None
    return out


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def find(t):
    """[(path, text, start, end, kind)] of the entries defining Type t in the staged module files (no zDepend_)."""
    out = []
    for b in sorted(os.listdir(STAGING)):
        d = os.path.join(STAGING, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith('.xml') or f.lower().startswith('zdepend_'):
                continue
            p = os.path.join(d, f)
            raw = io.open(p, encoding='latin-1', newline='').read()
            if t not in raw:
                continue
            bl = blank(raw)
            for m in ENTRY.finditer(bl):
                if m.group(2) == t:
                    out.append((p, raw, m.start(), m.end(), m.group(1)))
    return out


def plan_row(r, cols):
    """(state, path, new text or None, message)"""
    hits = find(r['type'])
    if len(hits) != 1:
        return 'REFUSED', None, None, '%d staged entries define %s (need exactly 1)' % (len(hits), r['type'])
    p, raw, a, z, kind = hits[0]
    if r['kind'] and kind != r['kind']:
        return 'REFUSED', p, None, '%s is a %s, the table says %s' % (r['type'], kind, r['kind'])
    tag = TAG_OF.get(kind, 'TechPrereq')
    ent, bl = raw[a:z], blank(raw[a:z])
    # direct children only: the depth of every <tag> occurrence
    found = []
    for m in re.finditer(r'<%s>\s*(\w+)\s*</%s>' % (tag, tag), bl):
        depth = len(re.findall(r'<\w[^/>]*>', bl[:m.start()])) - len(re.findall(r'</\w+>', bl[:m.start()]))
        if depth == 1:
            found.append(m)
    if len(found) != 1:
        return 'REFUSED', p, None, '%s: %d direct <%s> in its entry (need exactly 1)' % (r['type'], len(found), tag)
    m = found[0]
    cur = m.group(1)
    after = ent[m.end():m.end() + 200]
    if after.startswith('<!-- %s:' % MARK):
        was = re.match(r'<!-- %s: was (\w+) -->' % MARK, after)
        if cur == r['new'] and was and (r['old'] in ('*', was.group(1))):
            return 'applied', p, None, '%s: %s (was %s)' % (r['type'], cur, was.group(1))
        return 'REFUSED', p, None, '%s: a round-12 mark that is not this row\'s (%s)' % (r['type'], after[:80])
    if r['old'] not in ('*', cur):
        return 'REFUSED', p, None, '%s: its technology is %s, the table says %s' % (r['type'], cur, r['old'])
    c = cols.get(r['new'])
    if c is None or c <= hz_r12.CUTOFF_COLUMN:
        return 'REFUSED', p, None, '%s: the new technology %s is %s' % (
            r['type'], r['new'], 'not in content/r12/plan/techs.tsv' if r['new'] not in cols else 'at column %s' % c)
    line = '<%s>%s</%s><!-- %s: was %s -->' % (tag, r['new'], tag, MARK, cur)
    new_ent = ent[:m.start()] + line + ent[m.end():]
    return 'pending', p, raw[:a] + new_ent + raw[z:], '%s: %s -> %s (column %d; %s)' % (r['type'], cur, r['new'], c,
                                                                                    os.path.relpath(p, STAGING))


def write(p, text):
    tmp = p + '.hz-tmp'
    with io.open(tmp, 'w', encoding='latin-1', newline='') as f:
        f.write(text)
    os.replace(tmp, p)


def main(argv):
    mode = argv[0] if argv else 'check'
    if mode == 'revert':
        n = 0
        pat = re.compile(r'<([A-Za-z]\w*)>\w+</\1><!-- %s: was (\w+) -->' % MARK)
        for b in sorted(os.listdir(STAGING)):
            d = os.path.join(STAGING, b, 'Modules', 'Horizons')
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                p = os.path.join(d, f)
                if not f.lower().endswith('.xml'):
                    continue
                raw = io.open(p, encoding='latin-1', newline='').read()
                if MARK not in raw:
                    continue
                new, k = pat.subn(lambda m: '<%s>%s</%s>' % (m.group(1), m.group(2), m.group(1)), raw)
                write(p, new)
                n += k
                print('%s: %d round-12 re-home lines put back' % (os.path.relpath(p, STAGING), k))
        print('revert: %d lines' % n)
        return 0
    if mode not in ('check', 'apply'):
        print(__doc__)
        return 2
    cols = plan_cols()
    bad = 0
    done = []
    allrows = rows()
    for c in CONFLICTS:
        print('REFUSED  CONFLICT ' + c)
        bad += 1
    if CONFLICTS and mode == 'apply':
        print('apply: nothing written (conflicting tables)')
        return 1
    for r in allrows:
        st, p, new, msg = plan_row(r, cols)
        print('%-8s %s' % (st, msg))
        if st == 'REFUSED':
            bad += 1
        elif st == 'pending' and mode == 'apply':
            write(p, new)
            done.append(r)
    if mode == 'apply':
        with io.open(LEDGER, 'w', encoding='utf-8', newline='\n') as f:
            f.write('kind\ttype\tnew_tech\tstate\n')
            for r in rows():
                st, p, new, msg = plan_row(r, cols)
                f.write('%s\t%s\t%s\t%s\n' % (r['kind'], r['type'], r['new'], st))
        print('apply: %d lines written, %d refused (ledger %s)' % (len(done), bad, os.path.relpath(LEDGER, HZ)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
