"""Round 16 Stage B (r16-census, 2026-12-08): cross-reference pass over HZ\\final for the six batches (read only).
  * every Art/... path (Button, NIF, KFM, event picture) a round-16 module file names exists in final\\Assets or in
    the installed game (case-insensitive, as Windows);
  * every ArtDefineTag of a round-16 building / feature / unit is defined in final's module files;
  * every TXT_KEY_ a round-16 module file names has a TEXT in final's text files or in the installed game's.
    python -B xref_final_r16.py     -> last line "XREF: PASS" / "XREF: FAIL (n)"
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
MOD = os.path.dirname(HZ)
FA = os.path.join(HZ, 'final', 'Assets')
LA = os.path.join(MOD, 'Assets')
CODES = ('SW', 'SU', 'ST', 'MF', 'DY', 'SF')


def files_under(root):
    out = set()
    for dp, dns, fns in os.walk(root):
        for f in fns:
            out.add(os.path.relpath(os.path.join(dp, f), root).replace('\\', '/').lower())
    return out


def nocomment(t):
    # blank XML comments before any search
    return re.sub(r'<!--.*?-->', '', t, flags=re.S)


def main():
    have = files_under(FA) | files_under(os.path.join(LA, 'art')) and (files_under(FA) | set(
        'art/' + p for p in files_under(os.path.join(LA, 'art'))))
    mod = os.path.join(FA, 'Modules', 'Horizons')
    ours = [f for f in os.listdir(mod) if re.match(r'(zDepend_)?Horizons_(%s)_' % '|'.join(CODES), f, re.I)]
    # all art define Types in final's module files (any file) and the core art defines are not needed: our tags are HZ ones
    defined = set()
    for f in os.listdir(mod):
        if 'artdefines' in f.lower():
            defined |= set(re.findall(r'<Type>\s*(ART_DEF_[A-Z0-9_]+)\s*</Type>', nocomment(open(os.path.join(mod, f), encoding='latin-1').read())))
    texts = set()
    for root in (os.path.join(FA, 'XML', 'GameText'), os.path.join(LA, 'XML', 'GameText'), os.path.join(LA, 'XML', 'Text')):
        for dp, dns, fns in os.walk(root):
            for f in fns:
                if f.lower().endswith('.xml'):
                    texts |= set(re.findall(r'<Tag>\s*(TXT_KEY_[A-Za-z0-9_]+)\s*</Tag>',
                                            nocomment(open(os.path.join(dp, f), encoding='latin-1', errors='replace').read())))
    # what the installed game already uses: art paths named by its art-define files (the packed FPK art resolves
    # through them) and the core art define Types (Assets/XML/Art)
    for dp, dns, fns in list(os.walk(os.path.join(LA, 'XML', 'Art'))) + list(os.walk(os.path.join(LA, 'Modules'))):
        for f in fns:
            if 'artdefines' in f.lower() and f.lower().endswith('.xml'):
                t0 = nocomment(open(os.path.join(dp, f), encoding='latin-1', errors='replace').read())
                have |= set(p.lower() for p in re.findall(r'>\s*(Art/[^<]+?\.(?:dds|nif|kfm))\s*<', t0, re.I))
                defined |= set(re.findall(r'<Type>\s*(ART_DEF_[A-Z0-9_]+)\s*</Type>', t0))
    bad, n_art, n_def, n_txt = [], 0, 0, 0
    for f in sorted(ours):
        t = nocomment(open(os.path.join(mod, f), encoding='latin-1').read())
        for p in re.findall(r'>\s*(Art/[^<]+?\.(?:dds|nif|kfm))\s*<', t, re.I):
            n_art += 1
            if p.lower() not in have:
                bad.append('%s: path %s not in final or the game' % (f, p))
        for a in re.findall(r'<ArtDefineTag>\s*(ART_DEF_[A-Z0-9_]+)\s*</ArtDefineTag>', t):
            n_def += 1
            if a not in defined:
                bad.append('%s: ArtDefineTag %s not defined in final' % (f, a))
        for k in re.findall(r'>\s*(TXT_KEY_[A-Za-z0-9_]+)\s*<', t):
            n_txt += 1
            if k not in texts:
                bad.append('%s: %s has no TEXT' % (f, k))
    for b in bad[:30]:
        print('  ' + b)
    print('%d round-16 module files: %d art paths, %d ArtDefineTags, %d text keys checked; %d problems'
          % (len(ours), n_art, n_def, n_txt, len(bad)))
    print('XREF: %s' % ('PASS' if not bad else 'FAIL (%d)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
