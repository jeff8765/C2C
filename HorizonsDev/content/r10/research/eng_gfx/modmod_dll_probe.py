"""Read the third-party modmod DLL as DATA (never loaded): compare its export table with
our live DLL's and list strings that tell how it draws the additional improvement.

Usage: python -I modmod_dll_probe.py <modmod dll> <our dll>
Uses HZ/engine/pecompare.py's PE reader (read only).
"""
import sys, re
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine")
from pecompare import PE  # noqa: E402

KEYS = re.compile(rb'(?i)(proxy|additional|secondary|visual|plotbuilder|layer|reef|render|getVisibleImprovementState|ABOVE_REEF|complement)')


def strings(data, minlen=6):
    for m in re.finditer(rb'[\x20-\x7e]{%d,}' % minlen, data):
        yield m.start(), m.group()
    # UTF-16LE strings
    for m in re.finditer(rb'(?:[\x20-\x7e]\x00){%d,}' % minlen, data):
        yield m.start(), m.group().decode('utf-16le').encode('ascii', 'replace')


def main():
    mod, ours = PE(sys.argv[1]), PE(sys.argv[2])
    em, eo = mod.exports(), ours.exports()
    print('exports: modmod %d, ours %d' % (len(em), len(eo)))
    plot_m = sorted(n for n in em if 'CvPlot@@' in n)
    plot_o = sorted(n for n in eo if 'CvPlot@@' in n)
    print('CvPlot exports: modmod %d, ours %d' % (len(plot_m), len(plot_o)))
    print('only in modmod:', [n for n in plot_m if n not in eo])
    print('only in ours  :', [n for n in plot_o if n not in em])
    print('all exports only in modmod:', sorted(n for n in em if n not in eo)[:80])
    print('all exports only in ours  :', sorted(n for n in eo if n not in em)[:80])
    print('\nCvPlot exports (modmod):')
    for n in plot_m:
        print('  ', n)
    print('\nstrings of interest (modmod):')
    seen = set()
    for off, s in strings(mod.d):
        if KEYS.search(s) and s not in seen:
            seen.add(s)
            print('  0x%08x %s' % (off, s.decode('latin-1')[:200]))


if __name__ == '__main__':
    main()
