# -*- coding: ascii -*-
"""Round 10 RC3 load fault: writes the four plot-art variants V1-V4 (README.md) with make_layer_lsystem.py, and checks
that the generator with its defaults still writes the file that failed (engine\\rc3run\\CIV4PlotLSystem.staged.xml).
Run:  python -I make_variants.py"""
import hashlib, io, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GFX = os.path.dirname(HERE)
ENGINE = os.path.dirname(GFX)
GEN = os.path.join(GFX, 'make_layer_lsystem.py')
STAGED = os.path.join(ENGINE, 'rc3run', 'CIV4PlotLSystem.staged.xml')
LIVE = os.path.join(ENGINE, 'probe', 'run', 'backup', 'CIV4PlotLSystem.xml.live')	# the live file, sha1 17fde5f0...
SAFE_NIF = 'Art/Structures/Improvements/WindMill/WindMill.nif'	# a model the live file itself names

RC3 = ['--generic-budget=all', '--band-prods=same-name', '--allow-long-attributes']
VARIANTS = [
    ('V1_generic_live', ['--generic-budget=0', '--band-prods=same-name'], 'generic production as live; three productions per band Type'),
    ('V2_band_one_prod', ['--generic-budget=all', '--band-prods=one', '--allow-long-attributes'], 'generic production with all 43 exclusions; ONE production per band Type'),
    ('V3_both', ['--generic-budget=0', '--band-prods=one'], 'V1 + V2 changes together'),
    ('V4_both_live_art', ['--generic-budget=0', '--band-prods=one'], 'V3 with every model path the live file does not name replaced'),
]


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def gen(out, extra):
    cmd = [sys.executable, '-I', '-B', GEN, '--live=' + LIVE, '--out=' + out,
           '--report=' + os.path.join(os.path.dirname(out), 'make_layer_lsystem.report.txt')] + extra
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('generator failed: %s\n%s' % (' '.join(extra), r.stderr))
    return [l for l in r.stdout.splitlines() if l.startswith('generic production')]


def live_art(path):
    raw = io.open(LIVE, encoding='latin-1').read()
    nifs = set(re.findall(r'NIF:([^<]*)</Attribute>', raw))
    kfms = set(re.findall(r'KFM:([^<]*)</Attribute>', raw))
    t = io.open(path, encoding='latin-1', newline='').read()
    n = [0, 0]

    def nif(m):
        if m.group(1) in nifs:
            return m.group(0)
        n[0] += 1
        return 'NIF:%s</Attribute>' % SAFE_NIF
    t = re.sub(r'NIF:([^<]*)</Attribute>', nif, t)

    def kfm(m):
        if m.group(2) in kfms:
            return m.group(0)
        n[1] += 1
        return ''
    t = re.sub(r'(\r?\n[ \t]*<Attribute Class="Scalar">KFM:([^<]*)</Attribute>)', kfm, t)
    io.open(path, 'w', encoding='latin-1', newline='').write(t)
    return n


def main():
    base = os.path.join(HERE, '_base', 'CIV4PlotLSystem.xml')
    gen(base, RC3)   # the generator's defaults changed after the bench named the cause (decision 36): RC3 = the old form
    print('generator defaults reproduce the failing file: %s (%s)' % (sha1(base) == sha1(STAGED), sha1(STAGED)[:12]))
    for name, extra, what in VARIANTS:
        out = os.path.join(HERE, name, 'CIV4PlotLSystem.xml')
        lines = gen(out, extra)
        note = ''
        if name.startswith('V4'):
            n = live_art(out)
            note = '; %d NIF paths replaced by %s, %d KFM lines dropped' % (n[0], SAFE_NIF, n[1])
        raw = io.open(out, encoding='latin-1').read()
        import xml.etree.ElementTree as ET
        ET.fromstring(raw.encode('latin-1'))
        print('%-18s %8d bytes sha1 %s  PLOT_ROOT productions %d; %s%s' % (name, len(raw), sha1(out)[:12],
              len(re.findall(r'<LProduction From="PLOT_ROOT"', raw)), '; '.join(lines), note))


if __name__ == '__main__':
    main()
