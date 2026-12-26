# -*- coding: ascii -*-
"""Patch 15.1 F7: the eight missing civic buttons of the August civics round (2026-12-06, round 15 decision 24).

Eight civics of the mod's own Assets/XML/Civilizations/CIV4CivicInfos.xml (written by the August 2026 civics round, not by
the Horizons pack) point at art/Interface/buttons/civics/sparth/<name>.dds, and no such file exists - neither loose nor
in the mod's FPK packs - so the game drew magenta squares. r14-art-t5 painted them (HorizonsDev/art/out/p151, README.md
there: 64 x 64 DXT1). This tool places them as LOOSE files at exactly the path the XML names (the game finds loose art
before or beside the packs; the Horizons pack's own buttons are loose files too).

They are not part of the Horizons pack: tools/integrate.py neither installs, checks nor removes them (its own folders
are PRUNE_DIRS: .../Buttons/Horizons and the like; civics/sparth is not among them), so removing any round leaves them,
and a pack install never prunes them. They belong to the civics round, like tools/flu_gate.py's gate.

    python tools/civic_buttons_p151.py            place the eight (a file already there with other bytes: refused)
    python tools/civic_buttons_p151.py --check    report only: each civic, its XML path, the file, its sha1
    python tools/civic_buttons_p151.py --undo     delete exactly these eight files (only if their bytes are ours)
"""
import hashlib, io, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..'))
MOD = os.path.normpath(os.path.join(HZ, '..'))
SRC = os.path.join(HZ, 'art', 'out', 'p151', 'art', 'Interface', 'buttons', 'civics', 'sparth')
CIVICS = os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
DEST_ROOT = os.path.join(MOD, 'Assets')
REL = 'art/Interface/buttons/civics/sparth/'
FILES = [  # civic Type, file, sha1 (README.md of art/out/p151)
    ('CIVIC_AUTONOMOUS_SWARMS', 'military_autonomous_swarms.dds', '94de2734e884af1602fd9843bb446b8e4d2759cb'),
    ('CIVIC_EMULATED_LABOR', 'workforce_emulated_labor.dds', '2c0469bf8fd2addcc7849a8e154fbf91fff9dc7c'),
    ('CIVIC_AUTARKY', 'economy_habitat_autarky.dds', '9c59776ae0207f21d40cef8ea2e95095a1673841'),
    ('CIVIC_ECOSYNTHETIC', 'agriculture_ecosynthetic.dds', '3bb4666af1dd79fcdcc707ac965392249712570b'),
    ('CIVIC_ASCENDANCY', 'power_ascendancy.dds', '9ccf604e2cf60876a27bce0320e94a0c08964bc3'),
    ('CIVIC_ADAPTED_LINEAGES', 'society_adapted_lineages.dds', '39c4a57e08431d927f12fee9dc73b59f7178eb99'),
    ('CIVIC_TOTAL_ARCHIVE', 'education_total_archive.dds', '067943dc7220e6dfd95fbcf6064da18cae2a75ec'),
    ('CIVIC_CLOSED_LOOP', 'garbage_closed_loop.dds', '5e9ec63d3e3a37d9c421b67ea663785d714fd81a'),
]


def sha(p):
    h = hashlib.sha1()
    f = open(p, 'rb')
    h.update(f.read())
    f.close()
    return h.hexdigest()


def dest(fn):
    return os.path.join(DEST_ROOT, *(REL + fn).split('/'))


def xml_buttons():
    """civic Type -> its <Button> path, from the live civic file"""
    raw = re.sub(r'<!--.*?-->', '', io.open(CIVICS, encoding='latin-1').read(), flags=re.S)
    out = {}
    for block in raw.split('<CivicInfo>')[1:]:
        block = block.split('</CivicInfo>')[0]
        t = re.search(r'<Type>\s*(\w+)\s*</Type>', block)
        b = re.search(r'<Button>\s*([^<]+?)\s*</Button>', block)
        if t and b:
            out[t.group(1)] = b.group(1)
    return out


def report():
    xb = xml_buttons()
    bad = 0
    for civic, fn, want in FILES:
        path = xb.get(civic)
        okx = path is not None and path.replace('\\', '/').lower() == (REL + fn).lower()
        d = dest(fn)
        state = 'missing'
        if os.path.isfile(d):
            state = 'placed' if sha(d) == want else 'FOREIGN FILE (other bytes)'
        resolves = okx and os.path.isfile(os.path.join(DEST_ROOT, *path.replace('\\', '/').split('/')))
        bad += (not okx) + (state.startswith('FOREIGN'))
        print('%-24s XML %-58s %s; file %s%s' % (civic, path, 'ok' if okx else 'DIFFERS', state,
                                                   ', resolves' if resolves else ''))
    return bad


def main():
    if not os.path.isfile(CIVICS):
        sys.exit('no civic file: %s' % CIVICS)
    for civic, fn, want in FILES:
        s = os.path.join(SRC, fn)
        if not os.path.isfile(s) or sha(s) != want:
            sys.exit('source %s missing or not the painted file (sha1 %s expected)' % (s, want))
    if '--check' in sys.argv:
        bad = report()
        sys.exit(1 if bad else 0)
    if '--undo' in sys.argv:
        n = 0
        for civic, fn, want in FILES:
            d = dest(fn)
            if os.path.isfile(d):
                if sha(d) != want:
                    print('kept %s: its bytes are not ours' % d)
                    continue
                os.remove(d)
                n += 1
        for sub in ('sparth', ''):
            p = os.path.join(DEST_ROOT, 'art', 'Interface', 'buttons', 'civics', sub) if sub else \
                os.path.join(DEST_ROOT, 'art', 'Interface', 'buttons', 'civics')
            if os.path.isdir(p) and not os.listdir(p):
                os.rmdir(p)
        print('removed %d of 8 civic buttons' % n)
        return
    if report():
        sys.exit('refused: an XML path differs or a file with other bytes is in the way - nothing placed')
    n = 0
    for civic, fn, want in FILES:
        d = dest(fn)
        if os.path.isfile(d):
            continue
        if not os.path.isdir(os.path.dirname(d)):
            os.makedirs(os.path.dirname(d))
        shutil.copy2(os.path.join(SRC, fn), d)
        n += 1
    print('placed %d of 8 civic buttons' % n)
    sys.exit(1 if report() else 0)


if __name__ == '__main__':
    main()
