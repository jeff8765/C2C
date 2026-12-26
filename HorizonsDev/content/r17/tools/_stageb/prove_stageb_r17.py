# -*- coding: ascii -*-
"""Round 17 Stage B proof on the SANDBOX (r17-tools, 2026-12-19; round 16's prove_r16.py, plus the assembly itself).
The game, the live tools and the live staging are never touched; the sandbox is make_sbx_r17.py game + hz.

    python -B prove_stageb_r17.py [--only PABCDE] [--full-art]   (--full-art: B assembles without stand-ins)

SG = _stageb\\sbx\\game (a copy of the game of today: rounds 1-16 + 16.1, unit r15, DLL rebuilt21), S = SG\\HorizonsDev.
  P  patch_all_r17.py apply --root S (the patches of the shared tools, on the sandbox copies) -> the mirror is current
  A  assemble --no-r17 (the command of the 16.1 install, rebuilt21) -> check --deep: the sandbox assembly IS the game
     of today (every file "same")
  B  promote --r17 (the painted masters into the sandbox art\\prod - new files only) -> assemble (with round 17) ->
     final carries the 12 batches byte for byte, a movie define for every World AND National Wonder, the painted
     buttons / splashes; check --deep lists ONLY round-17 files (+ the shared movie define file) as new / changed
  C  install -> contents -> check --deep exit 0, no "!!!" -> install again = 0 files -> remove FP alone REFUSED ->
     remove SW (round 16) REFUSED -> remove the 12 -> fingerprint of SG = the start, byte for byte
  D  test_stage install --r17-unit -> contents -> status -> remove -> fingerprint = before the stage
  E  the live files the sandbox links to (sbx\\LINKED.txt) unchanged (size + time stamp); the live game's fingerprint =
     live\\fp_before_r17.json
Log: _stageb\\prove\\prove_stageb_r17.out.txt
"""
import glob, hashlib, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SBX = os.path.join(HERE, 'sbx')
SG = os.path.join(SBX, 'game')
S = os.path.join(SG, 'HorizonsDev')
TOOLS = os.path.join(S, 'tools')
WORK = os.path.join(HERE, 'prove')
INT = os.path.join(TOOLS, 'integrate.py')
TS = os.path.join(TOOLS, 'test_stage.py')
ASM = os.path.join(TOOLS, 'assemble.py')
ART = os.path.join(S, 'art', 'build_art.py')
DLL = 'rebuilt21'
ASM_ARGS = ['--no-pack-models', '--dll', DLL, '--r13-acts=I,II']
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else 'PABCDE'
SHIM = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'r15', 'tools', '_stageb', 'prove_shim'))
UNIT = ['FP', 'FQ', 'FH', 'FL', 'FM', 'FR', 'FI', 'FT', 'FU', 'FO', 'FS', 'FG']
os.makedirs(WORK, exist_ok=True)
LOG = open(os.path.join(WORK, 'prove_stageb_r17.out.txt'), 'a', encoding='utf-8')
fails, n = [], [0]


def say(s):
    print(s)
    sys.stdout.flush()
    LOG.write(s + '\n')
    LOG.flush()


def env(**extra):
    e = dict(os.environ, HZ_MOD_ROOT=SG, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=SHIM)
    for k in ('HZ_FINAL_ROOT', 'HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R13_ACTS', 'HZ_NO_R13', 'HZ_NO_R14',
              'HZ_NO_R15', 'HZ_NO_R16', 'HZ_NO_R17', 'HZ_R10_DLL', 'HZ_R15_DIR', 'HZ_R16_DIR', 'HZ_R17_DIR', 'HZ_STAGING',
              'HZ_ART_PROD', 'HZ_ART_STANDINS', 'HZ_R17_STAGING'):
        e.pop(k, None)
    e.update(extra)
    return e


def run(args, e, show=12, label=None):
    t0 = time.time()
    p = subprocess.run([sys.executable, '-B'] + args, cwd=S, env=e, capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    out = p.stdout + p.stderr
    lines = out.rstrip().splitlines()
    say('--- %s: exit %d (%d lines, %.0f s)' % (label or ' '.join(os.path.basename(a) for a in args[:2]), p.returncode,
                                                len(lines), time.time() - t0))
    for l in lines[-show:] if show else []:
        say('    | ' + l[:300])
    with open(os.path.join(WORK, 'out_%s.txt' % (label or 'run').split()[0]), 'w', encoding='utf-8') as f:
        f.write(out)
    return p.returncode, out


def check(name, ok):
    n[0] += 1
    say('%s  %s' % ('PASS' if ok else 'FAIL', name))
    if not ok:
        fails.append(name)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def fp(name):
    out = {}
    for dp, dns, fns in os.walk(SG):
        if os.path.normcase(dp) == os.path.normcase(SG):
            dns[:] = [d for d in dns if d != 'HorizonsDev']
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, SG).replace(os.sep, '/')] = sha(p)
    json.dump(out, open(os.path.join(WORK, 'fp_%s.json' % name), 'w'), indent=0, sort_keys=True)
    return out


def fpdiff(a, b, allowed=()):
    ad = sorted(k for k in b if k not in a)
    rm = sorted(k for k in a if k not in b)
    ch = sorted(k for k in a if k in b and a[k] != b[k])
    bad = [k for k in ad + rm + ch if not any(k.startswith(x) for x in allowed)]
    say('    fingerprint: added %d, removed %d, changed %d, unchanged %d; allowed records: %d' % (
        len(ad), len(rm), len(ch), len([k for k in a if k in b and a[k] == b[k]]), len(ad + rm + ch) - len(bad)))
    for k in bad[:20]:
        say('      %s %s' % ('added' if k in ad else 'removed' if k in rm else 'changed', k))
    return not bad


def tables():
    """{batch: {id: set(kinds)}} of the request tables (the sandbox staging)."""
    out = {}
    for b in UNIT:
        p = os.path.join(S, 'staging', b, '_work', 'art_%s.tsv' % b)
        rows = {}
        for line in open(p, encoding='utf-8-sig').read().splitlines()[1:]:
            c = line.split('\t')
            if len(c) > 1 and c[0].strip():
                rows.setdefault(c[0].strip().lower(), set()).add(c[1].strip().lower())
        out[b] = rows
    return out


def painted():
    """{(mode, id)} of the masters present in the sandbox art/out/r17_<b> (what promote can promote)."""
    have = set()
    for b, rows in tables().items():
        for i, ks in rows.items():
            for m in ks:
                if os.path.isfile(os.path.join(S, 'art', 'out', 'r17_' + b.lower(), m, i + '.png')):
                    have.add((m, i))
    return have


def wonders():
    out = []
    for b in UNIT:
        for p in glob.glob(os.path.join(S, 'staging', b, 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
            t = re.sub(r'<!--.*?-->', '', open(p, encoding='latin-1').read(), flags=re.S)
            for e in re.findall(r'<BuildingInfo>(.*?)</BuildingInfo>', t, re.S):
                if re.search(r'<iMax(Global|Player)Instances>1</iMax', e):
                    out.append((re.search(r'<Type>(\w+)</Type>', e).group(1), re.search(r'<MovieDefineTag>(\w+)<', e).group(1)))
    return out


def unit_files():
    out = []
    for b in UNIT:
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(S, 'staging', b, *sub)
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                if f.lower().endswith('.xml'):
                    out.append(('/'.join(sub), f, os.path.join(d, f)))
    return out


def contents(tag, root, movies='Horizons_CIV4ArtDefines_Movie.xml'):
    """root = the Assets folder to look at (final/Assets or the game's); movies = the file of the movie defines (a test
    stage writes its own, Horizons_ZZTEST_CIV4ArtDefines_Movie.xml, with a stand-in path for an unpainted splash)."""
    uf = unit_files()
    miss = [f for sub, f, p in uf if not os.path.isfile(os.path.join(root, *sub.split('/'), f))]
    diff = [f for sub, f, p in uf if f not in miss and sha(os.path.join(root, *sub.split('/'), f)) != sha(p)]
    check('%s: the %d module / text files of the 12 batches, byte for byte (missing %s; differ %s)' % (
        tag, len(uf), ' '.join(miss[:3]) or 'none', ' '.join(diff[:3]) or 'none'), len(uf) == 36 and not miss and not diff)
    mv = os.path.join(root, 'Modules', 'Horizons', movies)
    t = open(mv, encoding='latin-1').read() if os.path.isfile(mv) else ''
    ws = wonders()
    pt = painted()
    lack = [m for typ, m in ws if not re.search(r'<Type>%s</Type>\s*<Path>Art/Movies/Horizons/%s\.dds</Path>' % (
        m, typ[len('BUILDING_'):].lower() if ('splash', typ[len('BUILDING_'):].lower()) in pt or 'ZZTEST' not in movies
        else r'\w+'), t)]
    check('%s: a movie define for each of the %d World and National Wonders, path Art/Movies/Horizons/<id>.dds (lacking %s)'
          % (tag, len(ws), ' '.join(lack[:3]) or 'none'), len(ws) == 96 and not lack)
    pt = painted()
    pm = [i for m, i in pt if not os.path.isfile(os.path.join(root, 'art', {'icon': 'Interface/Buttons/Horizons',
                                                                          'splash': 'Movies/Horizons'}[m], i + '.dds'))]
    check('%s: the %d painted pictures at the paths the XML names (missing %s)' % (tag, len(pt), ' '.join(pm[:4]) or 'none'),
          not pm)
    return len(pt)


def plan_lines(out):
    """{status: n} and the non-same paths of an integrate check output."""
    m = re.search(r'^files: (\d+)\s+(\{.*?\})', out, re.M)
    return (int(m.group(1)), eval(m.group(2))) if m else (0, {})


def r17_path(rel):
    rel = rel.replace('\\', '/')
    ids = set(i for rows in tables().values() for i in rows)
    f = rel.split('/')[-1]
    if re.match(r'^(zDepend_)?Horizons_(%s)_' % '|'.join(UNIT), f):
        return True
    if f.lower().endswith('.dds') and f[:-4].lower() in ids:
        return True
    return f in ('Horizons_CIV4ArtDefines_Movie.xml',)


def final_vs_game():
    """([new], [changed]) - every file of S/final (Assets, PrivateMaps) against the sandbox game, byte for byte."""
    new, chg = [], []
    fin = os.path.join(S, 'final')
    for dp, dns, fns in [w for top in ('Assets', 'PrivateMaps') for w in os.walk(os.path.join(fin, top))]:
        for f in fns:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, fin).replace(os.sep, '/')
            g = os.path.join(SG, *rel.split('/'))
            if not os.path.isfile(g):
                new.append(rel)
            elif os.path.getsize(g) != os.path.getsize(p) or sha(g) != sha(p):
                chg.append(rel)
    return new, chg


def linked_state():
    out = {}
    for line in open(os.path.join(SBX, 'LINKED.txt'), encoding='utf-8'):
        live = line.split('\t')[0]
        if os.sep + os.path.join('art', 'out') + os.sep in live:
            continue        # the painters' own folders: they write there all the time (the sandbox only reads its links)
        st = os.stat(live)
        out[live] = (st.st_size, int(st.st_mtime))
    return out


def main():
    say('\n== prove_stageb_r17 %s  sandbox %s  only %s' % (time.strftime('%Y-%m-%d %H:%M'), SG, ONLY))
    links0 = linked_state()
    start = fp('start')
    say('    sandbox game: %d files (HorizonsDev aside); %d live files linked' % (len(start), len(links0)))
    if 'P' in ONLY:
        p = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'patches', 'patch_all_r17.py'), 'apply', '--root', S],
                           capture_output=True, text=True)
        say('--- P1 patch_all_r17 apply --root sandbox: exit %d | %s' % (p.returncode, (p.stdout + p.stderr).strip()[-600:]))
        check('the four patches apply on the sandbox tools, all compile', p.returncode == 0)
        rc, out = run([os.path.join(TOOLS, 'hz_r17.py')], env(), show=4, label='P2 hz_r17')
        check('tools/hz_r17.py: 12 unit batches, mirror current', rc == 0 and 'unit: 12 batches' in out and 'mirror: current' in out)
    if 'A' in ONLY:
        rc, out = run([ASM] + ASM_ARGS + ['--no-r17'], env(), show=8, label='A1 assemble --no-r17')
        check('assemble --no-r17 exit 0', rc == 0)
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=6, label='A2 check --deep (no round 17)')
        tot, st = plan_lines(out)
        check('the sandbox assembly without round 17 is the game of today: %d files %s, no "!!!"' % (tot, st),
              rc == 0 and tot > 7000 and set(st) == {'same'} and '!!!' not in out)
    if 'B' in ONLY:
        want = set()
        for b, rows in tables().items():
            for i, ks in rows.items():
                for m in ks:
                    want.add((m, i))
        clash = [('%s:%s' % mi) for mi in want if os.path.exists(os.path.join(S, 'art', 'prod', mi[0], mi[1] + '.png')) and
                 os.stat(os.path.join(S, 'art', 'prod', mi[0], mi[1] + '.png')).st_nlink > 1]
        check('no round-17 id in the sandbox art\\prod is a link to a live file (promote writes the sandbox\'s own files)',
              not clash)
        if clash:
            raise SystemExit('STOPPED: %s in art\\prod (a link to a live file?) - nothing promoted' % ' '.join(clash[:5]))
        rc, out = run([ART, 'promote', '--r17'], env(), show=6, label='B1 promote --r17')
        pt = painted()
        got = [mi for mi in pt if os.path.isfile(os.path.join(S, 'art', 'prod', mi[0], mi[1] + '.png'))]
        check('promote --r17: %d of %d painted masters in the sandbox art\\prod' % (len(got), len(pt)), len(got) == len(pt))
        # proof run 2 (2026-12-19 21:31): without --standins the assembly stops at its art check while masters are
        # missing ("MISSING art file ..." for every unpainted id, FAILED: art check) - the guard the live assembly needs;
        # the rehearsal assembles with stand-ins for the unpainted ones, as a test assembly may
        if '--full-art' in sys.argv:    # every master painted: the live command, no stand-ins
            rc, out = run([ASM] + ASM_ARGS, env(), show=10, label='B2 assemble (with round 17, every picture painted)')
            check('assemble with round 17 exit 0, no missing render', rc == 0 and 'MISSING renders' not in out)
        else:
            rc, out = run([ASM] + ASM_ARGS + ['--standins'], env(), show=10, label='B2 assemble --standins (with round 17)')
            check('assemble --standins with round 17 exit 0', rc == 0)
        m = re.search(r'MISSING renders \((\d+)\)', out)
        say('    pack: missing renders %s (round-17 masters not painted yet: %d)' % (m.group(1) if m else 0, len(want) - len(pt)))
        contents('final/', os.path.join(S, 'final', 'Assets'))
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=6, label='B3 check --deep (round 17 in final)')
        tot, st = plan_lines(out)
        say('    plan: %d files %s' % (tot, st))
        new, chg = final_vs_game()
        other = [r for r in new + chg if not r17_path(r)]
        say('    final/ against the game: %d new, %d changed; round-17 files: %d' % (len(new), len(chg),
                                                                                  len(new) + len(chg) - len(other)))
        for r in other[:12]:
            say('      not round 17: %s %s' % ('new' if r in new else 'changed', r))
        check('check --deep exit 0; every new / changed file of final/ is a round-17 file or the shared movie define file '
              '(%d other)' % len(other), rc == 0 and not other and '!!!' not in out)
    if 'C' in ONLY:
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=14, label='C1 install')
        check('install exit 0', rc == 0)
        contents('installed', os.path.join(SG, 'Assets'))
        rc, out = run([INT, 'check', '--deep', '--dll', DLL], env(), show=8, label='C2 check --deep')
        check('check --deep exit 0, no "!!!"', rc == 0 and '!!!' not in out)
        rc, out = run([INT, 'install', '--dll', DLL], env(), show=4, label='C3 install again')
        check('install again: 0 files', rc == 0 and 'installed 0 files' in out)
        rc, out = run([INT, 'remove', 'FP'], env(), show=3, label='C4 remove FP alone')
        check('remove one round-17 batch alone: REFUSED', rc != 0 and 'ONE unit' in out and 'REFUSED' in out)
        rc, out = run([INT, 'remove', 'SW'], env(), show=3, label='C5 remove SW (round 16) while round 17 stays')
        check('remove a round-16 batch while round 17 is installed: REFUSED', rc != 0 and 'round 17 is installed' in out)
        rc, out = run([INT, 'remove'] + UNIT, env(), show=14, label='C6 remove the 12')
        check('remove the 12: exit 0, the save note printed', rc == 0 and 'round 17 was installed' in out)
        check('fingerprint after install + remove = the start, byte for byte (records aside)',
              fpdiff(start, fp('after_C'), allowed=('backups_', 'remove_journal')))
    if 'D' in ONLY:
        base = fp('before_D')
        rc, out = run([TS, 'install', '--r17-unit'], env(), show=14, label='D1 test_stage install --r17-unit')
        check('test_stage install --r17-unit exit 0', rc == 0)
        contents('stage', os.path.join(SG, 'Assets'), movies='Horizons_ZZTEST_CIV4ArtDefines_Movie.xml')
        rc, out = run([TS, 'status'], env(), show=8, label='D2 test_stage status')
        check('test_stage status exit 0', rc == 0)
        rc, out = run([TS, 'remove'], env(), show=10, label='D3 test_stage remove')
        check('test_stage remove exit 0', rc == 0)
        check('fingerprint = before the stage', fpdiff(base, fp('after_D')))
    if 'E' in ONLY:
        links1 = linked_state()
        ch = [k for k in links0 if links0[k] != links1.get(k)]
        check('the %d live files the sandbox links to: unchanged (size + time stamp)%s' % (len(links0), (' - CHANGED: ' +
              ' '.join(ch[:3])) if ch else ''), not ch)
        p = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'fp17_live.py'), 'after_proof'],
                           capture_output=True, text=True)
        say('--- E2 fp17_live after_proof: exit %d | %s' % (p.returncode, (p.stdout + p.stderr).strip()[-300:]))
        check('the live game = its fingerprint before round 17 (Assets + PrivateMaps)', p.returncode == 0)
    say('\n%s (%d checks)%s' % ('ALL PASS' if not fails else 'FAILED %d' % len(fails), n[0],
                                 ''.join('\n  FAIL ' + f for f in fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
