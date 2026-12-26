# -*- coding: utf-8 -*-
"""Batch XB (r10-tools, 2026-11-17): the "great person born" texts of every Horizons great person.

    python tools/gen_xb.py            write staging/XB/XML/GameText/Modules/Horizons/Horizons_XB_CIV4GameText.xml
    python tools/gen_xb.py --check    write nothing; exit 1 when a name has no table row or the file is not current
    python tools/gen_xb.py --verify <mod root>   every <UniqueName> of <mod root>'s Horizons module has its name text
                                      AND its _PEDIA text in the module's text files (exit 1 otherwise)

Why: Assets/Python/Sparth/GreatPersonBornDisplay.py line 92 shows TXT_KEY_<name key without TXT_KEY_>_PEDIA in the popup
when a great person is born; the base mod has one for each of its names (Assets/XML/GameText/
CIV4GameTextInfos_GreatPeople.xml), the pack had none for its 750 (raw keys on screen, 2026-11-17).

Sources (read only):
  * the unique-name KEYS: every <UniqueName> of the installed Horizons module (<mod>/Assets/Modules/Horizons) and of every
    staged batch (staging/<B>/Modules/Horizons) - the keys are taken as they are, never derived;
  * the English NAME of each key: the module's own name texts (installed + staged GameText files of the pack);
  * the facts: every staging/<B>/gp_names_<B>.tsv and staging/<B>/_work/gp_names_<B>.tsv. Their columns differ by round:
      unit_type name years who | unit_type name years why source | unit_type name why | unit name note
    The entry: [BOLD][H1]<name>[\\H1][\\BOLD][NEWLINE]<years>. <who>   (who / why / note with a capital first letter and a
    full stop; the "note" tables carry their years inside the note).
Only English: the pack's name texts are English only. Escaping as the pack's guide generators (gen_ky.py clean): & ->
"and", < > -> ( ), %% refused, every non-ASCII character as &#N; (the loader reads the file as UTF-8 and the game shows
code points up to 255); a character above 255 cannot be shown - it is folded to its base letter and reported.
"""
import collections, csv, glob, html, io, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
MOD = os.environ.get('HZ_MOD_ROOT') or os.path.dirname(S)
STAGING = os.path.join(S, 'staging')
OUT = os.path.join(STAGING, 'XB', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_XB_CIV4GameText.xml')
OWN = os.path.basename(OUT)


def unit_files(root):
    return sorted(glob.glob(os.path.join(root, '*CIV4UnitInfos.xml')))


def unique_keys(roots):
    keys = collections.OrderedDict()
    for r in roots:
        for p in unit_files(r):
            t = re.sub(r'<!--.*?-->', '', io.open(p, encoding='latin-1').read(), flags=re.S)
            for k in re.findall(r'<UniqueName>\s*([A-Z0-9_]+)\s*</UniqueName>', t):
                keys.setdefault(k, os.path.relpath(p, os.path.dirname(S)))
    return keys


def texts(roots, skip=()):
    """{key: English} of every text file below roots (own output skipped)."""
    out = {}
    for r in roots:
        for p in sorted(glob.glob(os.path.join(r, '*.xml'))):
            if os.path.basename(p) in skip:
                continue
            t = re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
            for m in re.finditer(r'<TEXT>\s*<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', t, re.S):
                out[m.group(1).strip()] = html.unescape(m.group(2))
    return out


def norm(name):
    s = unicodedata.normalize('NFKD', html.unescape(name)).encode('ascii', 'ignore').decode('ascii')
    return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()


def table_rows():
    rows = collections.OrderedDict()
    for p in sorted(glob.glob(os.path.join(STAGING, '*', 'gp_names_*.tsv')) + glob.glob(os.path.join(STAGING, '*', '_work', 'gp_names_*.tsv'))):
        with io.open(p, encoding='utf-8-sig') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                nm = (r.get('name') or '').strip()
                if not nm:
                    continue
                years = (r.get('years') or '').strip()
                who = (r.get('who') or r.get('why') or r.get('note') or '').strip()
                rows.setdefault(norm(nm), []).append({'name': nm, 'years': years, 'who': who,
                                                      'src': os.path.relpath(p, S)})
    return rows


def sentence(s):
    s = s.strip()
    if not s:
        return ''
    s = s[0].upper() + s[1:]
    return s if s[-1] in '.!?' else s + '.'


FOLDED = []


def clean(s, key):
    if '%' in s:
        raise SystemExit('percent sign in the text of %s: %r' % (key, s))
    s = s.replace('&', 'and').replace('<', '(').replace('>', ')')
    out = []
    for ch in s:
        o = ord(ch)
        if o < 128:
            out.append(ch)
        elif o < 256:
            out.append('&#%d;' % o)
        else:
            base = unicodedata.normalize('NFKD', ch).encode('ascii', 'ignore').decode('ascii')
            FOLDED.append((key, ch, base))
            out.append(base)
    return ''.join(out)


def build(mod=MOD):
    mroots = [os.path.join(mod, 'Assets', 'Modules', 'Horizons')] + sorted(glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons')))
    troots = [os.path.join(mod, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')] + \
        sorted(glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons')))
    keys = unique_keys(mroots)
    tx = texts(troots, skip=(OWN,))
    rows = table_rows()
    entries, no_text, no_row, multi = [], [], [], []
    for k in sorted(keys):
        nm = tx.get(k)
        if nm is None:
            no_text.append(k)
            continue
        cand = rows.get(norm(nm))
        if not cand:
            no_row.append((k, nm))
            continue
        facts = set((c['years'], c['who']) for c in cand)
        if len(facts) > 1:
            multi.append((k, nm, [c['src'] for c in cand]))
        c = cand[0]
        body = ('%s. %s' % (c['years'], sentence(c['who']))) if c['years'] else sentence(c['who'])
        entries.append((k + '_PEDIA', '[BOLD][H1]%s[\\H1][\\BOLD][NEWLINE]%s' % (clean(nm, k), clean(body, k))))
    return keys, entries, no_text, no_row, multi


def render(entries):
    lines = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch XB: the "great person born" texts (TXT_KEY_<name>_PEDIA, read by',
             '     Python/Sparth/GreatPersonBornDisplay.py) of every Horizons great person. GENERATED by tools/gen_xb.py from the',
             '     batches\' gp_names tables and the module\'s own name texts - do not edit. -->',
             '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
             'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng in entries:
        lines += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    lines.append('</Civ4GameText>')
    return ('\n'.join(lines) + '\n').encode('ascii')


def verify(mod):
    """Every <UniqueName> of <mod>'s Horizons module has a name text and a _PEDIA text there. -> [problem]."""
    keys = unique_keys([os.path.join(mod, 'Assets', 'Modules', 'Horizons')])
    tx = texts([os.path.join(mod, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')])
    out = []
    for k, f in keys.items():
        if k not in tx:
            out.append('%s (%s): no name text' % (k, f))
        if k + '_PEDIA' not in tx:
            out.append('%s (%s): no %s_PEDIA text (the great-person popup shows the raw key)' % (k, f, k))
    return len(keys), out


def main(argv):
    if '--verify' in argv:
        mod = argv[argv.index('--verify') + 1]
        n, probs = verify(mod)
        for p in probs[:20]:
            print('  MISSING ' + p)
        print('%d unique names in %s: %d problems' % (n, mod, len(probs)))
        return 1 if probs else 0
    keys, entries, no_text, no_row, multi = build()
    print('unique-name keys (installed + staged): %d; entries written: %d' % (len(keys), len(entries)))
    for k in no_text:
        print('  NO NAME TEXT: %s (%s)' % (k, keys[k]))
    for k, nm in no_row:
        print('  NO TABLE ROW: %s "%s" (%s)' % (k, nm, keys[k]))
    for k, nm, srcs in multi:
        print('  note: %s "%s" has differing rows in %s - the first is used' % (k, nm, ', '.join(srcs)))
    for k, ch, base in FOLDED:
        print('  FOLDED: %s - %r (U+%04X) cannot be shown by the game, written as %r' % (k, ch, ord(ch), base))
    data = render(entries)
    cur = open(OUT, 'rb').read() if os.path.isfile(OUT) else None
    if '--check' in argv:
        print('the staged file is %s' % ('current' if cur == data else 'NOT current - run python tools/gen_xb.py'))
        return 1 if (no_text or no_row or cur != data) else 0
    if cur != data:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT + '.tmp', 'wb') as f:
            f.write(data)
        os.replace(OUT + '.tmp', OUT)
        print('wrote %s (%d bytes)' % (os.path.relpath(OUT, S), len(data)))
    else:
        print('%s unchanged' % os.path.relpath(OUT, S))
    return 1 if (no_text or no_row) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
