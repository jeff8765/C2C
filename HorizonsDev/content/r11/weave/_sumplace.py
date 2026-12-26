# compact view of _place_last.txt: era moves, bridge / sibling arrows, fallback dependents
import re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '_place_last.txt')
out = []
for ln in open(src, encoding='utf-8'):
    if not ln.startswith('TECH_'):
        continue
    t = ln.split()[0].replace('TECH_HZ_', '')
    m = re.match(r'(\S+)\s+(\S+)\s+(\S+)\s+(\d+),\s*(\d+) \[(\S+)\s*\] or (.*?)\s+and (.*?)\s+to (.*?)(  WHY: (.*))?$', ln.rstrip('\n'))
    if not m:
        out.append('?? ' + ln[:120])
        continue
    why = m.group(11) or ''
    flags = []
    if 'BRIDGE' in why:
        flags.append('B')
    if 'SIBLING' in why:
        flags.append('S')
    if 'required by' in why and 'instead' in why or 'which builds on' in why and 'required by' in why:
        flags.append('F')
    if 'ERA' in why or 'era' in why:
        pass
    out.append('%-34s %-3s %-5s %3s %-8s or=%-26s and=%-36s to=%s %s' % (t, m.group(2), m.group(3), m.group(4), m.group(6),
                                                              m.group(7)[:26], m.group(8)[:36], m.group(9)[:50], ''.join(flags)))
print('\n'.join(out))
