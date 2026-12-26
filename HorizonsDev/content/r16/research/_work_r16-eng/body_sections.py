"""Read only: walk the player's save copy body (unpacked) and list, in stream order, the top-level tagged objects and
every stretch of bytes the tagged parser could not read (raw DLL reads or exe-written data), with the object before
it. Output to stdout."""
import sys
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa

path = sys.argv[1]
raw = c2csave.raw_body(path)
names = c2csave.shell_names(path)
P = c2csave.Parser(raw, names)
depth = 0
seq = []          # (kind, name, pos)
last_end = 0
last_name = '(start)'
gaps = []
stack = []
for ev in P.events():
    pos = ev[2] if ev[0] in ('start', 'end') else ev[3]
    if pos > last_end + 0:
        gaps.append((last_end, pos - last_end, last_name, stack[-1] if stack else '-'))
    if ev[0] == 'start':
        if not stack:
            seq.append(ev[1])
        stack.append(ev[1])
        last_end = pos + 6 + len(ev[1])
        last_name = 'start ' + ev[1]
    elif ev[0] == 'end':
        if stack:
            stack.pop()
        last_end = pos + 6 + len(ev[1])
        last_name = 'end ' + ev[1]
    else:
        last_end = ev[3] + ev[4] if len(ev) > 4 else pos
        last_name = ev[1]
        # elem: ('elem', name, type, pos, size, payload_offset); size = whole element
        last_end = ev[3] + ev[4]
print('body bytes', len(raw), 'unparsed', P.unparsed)
# compress the top-level sequence
out = []
for n in seq:
    if out and out[-1][0] == n:
        out[-1][1] += 1
    else:
        out.append([n, 1])
print('top-level objects in order:', ', '.join('%s x%d' % (n, c) if c > 1 else n for n, c in out))
big = {}
for (p, ln, after, inside) in gaps:
    key = (after if not after.startswith('elem') else after, inside)
    big.setdefault((inside, after.split(' ')[-1] if after.startswith(('start', 'end')) else after), [0, 0])
    big[(inside, after.split(' ')[-1] if after.startswith(('start', 'end')) else after)][0] += 1
    big[(inside, after.split(' ')[-1] if after.startswith(('start', 'end')) else after)][1] += ln
for k, v in sorted(big.items(), key=lambda kv: -kv[1][1])[:25]:
    print('untagged bytes inside %-22s after %-40s: %d runs, %d bytes' % (k[0], k[1], v[0], v[1]))
tail = gaps[-1] if gaps else None
print('last gap', tail, 'end of last event', last_end)
