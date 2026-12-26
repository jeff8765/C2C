# -*- coding: utf-8 -*-
"""logs_r11.py <run name> [<baseline run name>]      (r11-bench, 2026-11-28)

The game's own logs of one bench run (bench\\out\\<run>\\logs, copied by bench.py), read for BENCH_BRIEF_R11 B1:
  PythonErr.log     must be empty (lines are printed)
  Xml_MissingTypes  written at THIS start? (its time against audio.log's - the file goes stale, tapestry-bench-findings)
  xml.log           lines with "fail" / "error" / "not found" - those naming a round-11 file or Type are counted apart
  resmgr.log        lines naming an hz_ / Horizons file (a missing model or picture of the pack); with a baseline run:
                    only the lines the baseline does not have
  init.log          the last line
Exit 1 when PythonErr.log is not empty, Xml_MissingTypes.log is fresh, or a round-11 resmgr / xml line is found.
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'out')
CODES = ('RW RP RH RC RF RM RG RB RU RJ RK RO RD RA RT RE RL RY RN RZ RX RR RV RQ LB LF LQ LE LM LA UB UC UD UE UM UR NA NB '
         'PA PB PC PF PG PH IA IB IC ID IE JB JC EA EB EC WM WN LG KZ').split()
R11F = re.compile(r'Horizons_(%s)_|hz_(%s)_' % ('|'.join(CODES), '|'.join(c.lower() for c in CODES)))


def read(run, name):
    p = os.path.join(OUT, run, 'logs', name)
    if not os.path.isfile(p):
        return None, None
    return io.open(p, encoding='latin-1', errors='replace').read().replace('\r', '').split('\n'), os.path.getmtime(p)


def main():
    run = sys.argv[1]
    base = sys.argv[2] if len(sys.argv) > 2 else None
    bad = 0
    pe, _ = read(run, 'PythonErr.log')
    pe = [l for l in (pe or []) if l.strip()]
    print('PythonErr.log: %d lines%s' % (len(pe), (' - first: ' + ' | '.join(pe[:6])) if pe else ''))
    bad += len(pe) > 0
    mt, mtt = read(run, 'Xml_MissingTypes.log')
    au, aut = read(run, 'audio.log')
    if mt is None:
        print('Xml_MissingTypes.log: none')
    else:
        fresh = aut is not None and mtt >= aut - 5
        print('Xml_MissingTypes.log: %d lines, written %s audio.log (%s)%s' % (len([l for l in mt if l.strip()]), 'AFTER' if fresh else 'before',
              'fresh - written at this start' if fresh else 'stale, a left-over', (': ' + ' | '.join(mt[:6])) if fresh else ''))
        bad += fresh
    xl, _ = read(run, 'xml.log')
    xb = [l for l in (xl or []) if re.search(r'(?i)fail|error|not found|missing', l)]
    x11 = [l for l in xb if R11F.search(l) or re.search(r'_HZ_', l)]
    print('xml.log: %d lines, %d with fail / error / not found / missing, %d of them name a round-11 file or an _HZ_ Type' % (
        len(xl or []), len(xb), len(x11)))
    for l in x11[:10]:
        print('   ' + l[:220])
    rl, _ = read(run, 'resmgr.log')
    rl = [l for l in (rl or []) if l.strip()]
    if base:
        bl, _ = read(base, 'resmgr.log')
        bs = set(bl or [])
        rl = [l for l in rl if l not in bs]
    r11 = [l for l in rl if R11F.search(l)]
    hz = [l for l in rl if re.search(r'(?i)horizons|hz_', l)]
    print('resmgr.log: %d lines%s; naming a Horizons file %d, a round-11 file %d' % (len(rl), (' not in %s' % base) if base else '', len(hz), len(r11)))
    for l in (r11 or hz)[:12]:
        print('   ' + l[:220])
    bad += len(r11) > 0
    il, _ = read(run, 'init.log')
    il = [l for l in (il or []) if l.strip()]
    print('init.log last line: %s' % (il[-1][:200] if il else '-'))
    print('RESULT: %s' % ('CLEAN' if not bad else '%d problem kind(s)' % bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
