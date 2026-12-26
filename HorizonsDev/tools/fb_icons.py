# -*- coding: utf-8 -*-
"""fb_icons - own painted icons for the 327 buildings of the FutureBuildings module (December 2026).

Before this, 279 of the 327 buildings borrowed the art define of some core building, with a button that had nothing to
do with them (and sometimes a wonder's star on an ordinary building); 48 had small blurred photographs.  Now every
building has its own art define, a copy of the old one with a new <Button>: the look in the city stays as it was.

    python tools/fb_icons.py table                    write art/fb/fb_icons.tsv from the installed module (once; it keeps
                                                      the donor define of every building, which `undo` needs)
    python tools/fb_icons.py apply <Modules> ...      <Modules> = a folder that holds FutureBuildings, for example
                                                      ../Assets/Modules (the game) or final/Assets/Modules (assembly).
                                                      Icons and art defines are written where the module's own art file
                                                      is (the game); the <ArtDefineTag> lines wherever a building file is
    python tools/fb_icons.py check <Modules> ...      report every difference, change nothing (exit code 1)
    python tools/fb_icons.py undo <Modules> ...       the old art defines and the 48 old icons again

Source of the pictures: scenes art/fb/icons_fb_*.py, masters art/fb/masters/<icon id>.png (64 x 64); the 26 wonders are
painted from their splash scenes.  Every file is backed up once before its first change: backups/fb_icons_20261223.
The assembly (tools/assemble.py) calls `apply final/Assets/Modules` after the balance tools, because
`integrate.py retrofit` writes final's three FutureBuildings files from their *.pre-horizons.bak copies.
"""
import csv
import io
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'art', 'fb')
TABLE = os.path.join(SRC, 'fb_icons.tsv')
MASTERS = os.path.join(SRC, 'masters')
BACKUP = os.path.join(HZ, 'backups', 'fb_icons_20261223')
ARTXML = 'FutureBuildings_CIV4ArtDefines_Building.xml'
CORE = os.path.join(MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Building.xml')
BUTTON = 'Art/Interface/Buttons/FutureBuildings/%s.dds'
sys.path.insert(0, os.path.join(HZ, 'art'))


def read(p):
    return io.open(p, encoding='latin-1', newline='').read()


def write(p, s):
    q = p + '.fb_new'
    io.open(q, 'w', encoding='latin-1', newline='').write(s)
    os.replace(q, p)


def backup(p):
    dst = os.path.join(BACKUP, *os.path.relpath(p, MOD).replace('\\', '/').split('/'))
    if not os.path.exists(p) or os.path.exists(dst):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(p, dst)
    with io.open(os.path.join(BACKUP, 'FILES.txt'), 'a', encoding='utf-8') as f:
        f.write('%s\t%s\n' % (os.path.relpath(p, MOD).replace('\\', '/'), time.strftime('%Y-%m-%d %H:%M:%S')))


def game_runs():
    try:
        t = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe'], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return 'Civ4BeyondSword' in t


def module_dir(root):
    root = os.path.abspath(root)
    d = root if os.path.basename(root).lower() == 'futurebuildings' else os.path.join(root, 'FutureBuildings')
    if not os.path.isdir(d):
        raise SystemExit('no FutureBuildings folder under ' + root)
    return d


def building_files(d):
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if re.match(r'FutureBuildings\d*_CIV4BuildingInfos\.xml$', f)]


BLOCK = re.compile(r'<BuildingInfo>.*?</BuildingInfo>', re.S)
TYPE = re.compile(r'<Type>\s*([A-Z0-9_]+)\s*</Type>')
TAG = re.compile(r'(<ArtDefineTag>\s*)([A-Z0-9_]+)(\s*</ArtDefineTag>)')
ART = re.compile(r'<BuildingArtInfo>.*?</BuildingArtInfo>', re.S)


def art_blocks(path):
    out = {}
    for m in ART.finditer(re.sub(r'<!--.*?-->', '', read(path), flags=re.S)):
        t = TYPE.search(m.group(0))
        if t:
            out.setdefault(t.group(1), m.group(0))
    return out


def rows():
    with io.open(TABLE, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


# ------------------------------------------------------------------------------------------------ the table
def table():
    if os.path.exists(TABLE):
        raise SystemExit('%s exists: it holds the donor defines of the state before the first apply' % TABLE)
    d = module_dir(os.path.join(MOD, 'Assets', 'Modules'))
    own, core = art_blocks(os.path.join(d, ARTXML)), art_blocks(CORE)
    out, seen = [], set()
    for f in building_files(d):
        for m in BLOCK.finditer(re.sub(r'<!--.*?-->', '', read(f), flags=re.S)):
            t, a = TYPE.search(m.group(0)).group(1), TAG.search(m.group(0)).group(2)
            sid = t[len('BUILDING_'):]
            assert t not in seen, t
            seen.add(t)
            if a in own:
                assert BUTTON % sid.lower() in own[a], (t, a)
                out.append((t, sid.lower(), a, '', os.path.basename(f)))
                continue
            assert a in core, (t, a)
            new = 'ART_DEF_BUILDING_' + (sid if re.match(r'FB\d', sid) else 'FB_' + sid)
            assert new not in own and new not in core, new
            out.append((t, sid.lower(), new, a, os.path.basename(f)))
    os.makedirs(SRC, exist_ok=True)
    with io.open(TABLE, 'w', encoding='utf-8', newline='\n') as f:
        f.write('type\ticon\tdefine\tdonor\tfile\n' + ''.join('\t'.join(r) + '\n' for r in out))
    print('%s: %d buildings, %d of them borrowed the define of a core building' % (os.path.relpath(TABLE, HZ), len(out), sum(1 for r in out if r[3])))


# ------------------------------------------------------------------------------------------------ writing
def dds_bytes(png, tmp):
    import ddsio
    from PIL import Image
    im = Image.open(png)
    assert im.size == (64, 64), (png, im.size)
    ddsio.save_a8r8g8b8(im, tmp)
    b = open(tmp, 'rb').read()
    os.remove(tmp)
    return b


def run(roots, mode):
    R = rows()
    want = {r['type']: r for r in R}
    bad = todo = 0

    def say(s):
        nonlocal bad
        bad += 1
        if bad <= 60:
            print('  ' + s)

    for root in roots:
        d = module_dir(root)
        live = os.path.exists(os.path.join(d, ARTXML))
        if live and mode != 'check' and game_runs():
            raise SystemExit('the game is running: close it first')
        n_icon = n_def = n_tag = 0
        if live:
            # ---- 1. the pictures
            out = os.path.join(os.path.dirname(os.path.dirname(d)), 'art', 'Interface', 'Buttons', 'FutureBuildings')
            tmp = os.path.join(SRC, '_tmp_%d.dds' % os.getpid())
            for r in R:
                p, png = os.path.join(out, r['icon'] + '.dds'), os.path.join(MASTERS, r['icon'] + '.png')
                old = os.path.join(BACKUP, *os.path.relpath(p, MOD).replace('\\', '/').split('/'))
                if mode == 'undo':
                    if not r['donor']:
                        if os.path.exists(old):
                            shutil.copy2(old, p)
                            n_icon += 1
                    elif os.path.exists(p):
                        os.remove(p)
                        n_icon += 1
                    continue
                if not os.path.exists(png):
                    say('no master %s.png' % r['icon'])
                    continue
                b = dds_bytes(png, tmp)
                if os.path.exists(p) and open(p, 'rb').read() == b:
                    continue
                if mode == 'check':
                    say('icon %s.dds is %s' % (r['icon'], 'not the new one' if os.path.exists(p) else 'missing'))
                    continue
                backup(p)
                open(p + '.new', 'wb').write(b)
                os.replace(p + '.new', p)
                n_icon += 1
            # ---- 2. the art defines
            path = os.path.join(d, ARTXML)
            s = s0 = read(path)
            nl = '\r\n' if '\r\n' in s else '\n'
            have, core = art_blocks(path), art_blocks(CORE)
            for r in R:
                if not r['donor']:
                    if BUTTON % r['icon'] not in have.get(r['define'], ''):
                        say('define %s has no button %s' % (r['define'], BUTTON % r['icon']))
                    continue
                if mode == 'undo':
                    k = re.compile(r'[ \t]*<BuildingArtInfo>(?:(?!</BuildingArtInfo>).)*?<Type>%s</Type>.*?</BuildingArtInfo>\r?\n' % r['define'], re.S)
                    s, n = k.subn('', s, count=1)
                    n_def += n
                    continue
                if r['define'] in have:
                    if BUTTON % r['icon'] not in have[r['define']]:
                        say('define %s has another button' % r['define'])
                    continue
                if mode == 'check':
                    say('define %s is missing' % r['define'])
                    continue
                b = core.get(r['donor'])
                if b is None:
                    say('donor define %s not found in %s' % (r['donor'], CORE))
                    continue
                b = re.sub(r'<Type>.*?</Type>', '<Type>%s</Type>' % r['define'], b, count=1)
                b, n = re.subn(r'<Button>.*?</Button>|<Button\s*/>', '<Button>%s</Button>' % (BUTTON % r['icon']), b, count=1)
                assert n == 1, r
                lines = [x.strip() for x in re.split(r'\r?\n', b) if x.strip()]
                lines = ['\t\t' + lines[0]] + ['\t\t\t' + x for x in lines[1:-1]] + ['\t\t' + lines[-1]]
                k = s.rindex('</BuildingArtInfos>')
                k = s.rindex('\n', 0, k) + 1
                s = s[:k] + nl.join(lines) + nl + s[k:]
                n_def += 1
            if s != s0:
                backup(path)
                write(path, s)
        # ---- 3. the buildings point to their own define
        for f in building_files(d):
            s = read(f)
            pos, out_ = 0, []
            n = 0
            for m in BLOCK.finditer(s):
                t = TYPE.search(m.group(0))
                r = want.get(t.group(1)) if t else None
                if r is None:
                    if t:
                        say('%s: %s is not in the table' % (os.path.basename(f), t.group(1)))
                    continue
                g = TAG.search(m.group(0))
                if not g:
                    say('%s: no ArtDefineTag' % r['type'])
                    continue
                new = r['donor'] if mode == 'undo' and r['donor'] else r['define']
                if g.group(2) == new:
                    continue
                if g.group(2) not in (r['donor'], r['define']):
                    say('%s: ArtDefineTag is %s (table: %s or %s)' % (r['type'], g.group(2), r['donor'], r['define']))
                    continue
                if mode == 'check':
                    say('%s: ArtDefineTag is still %s' % (r['type'], g.group(2)))
                    continue
                out_ += [s[pos:m.start() + g.start(2)], new]
                pos = m.start() + g.end(2)
                n += 1
            if n:
                backup(f)
                write(f, ''.join(out_) + s[pos:])
                n_tag += n
        todo += n_icon + n_def + n_tag
        print('%s %s: %d icons, %d art defines, %d buildings %s' % (mode, os.path.relpath(d, MOD), n_icon, n_def, n_tag,
              'changed' if mode != 'check' else 'to change' if bad else 'to change: all is as it should be'))
    if bad:
        print('%d problems' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['table']:
        table()
    elif a[:1] and a[0] in ('apply', 'check', 'undo') and a[1:]:
        sys.exit(run(a[1:], a[0]))
    else:
        print(__doc__)
