"""Count the replay messages and the game's script data in a COPY of a save (read only).

python replay_in_save.py <save copy>
Writes replay_in_save.txt next to this script.
A replay message is the run of elements CvReplayMessage::m_iTurn ... m_eColor (CvReplayMessage::write).
"""
import collections, os, struct, sys
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave

path = sys.argv[1]
raw = c2csave.raw_body(path)
p = c2csave.Parser(raw, c2csave.shell_names(path))
TYPES = {0: 'MAJOR_EVENT', 1: 'CITY_FOUNDED', 2: 'PLOT_OWNER_CHANGE'}
msgs = []
cur = None
script = collections.defaultdict(list)
rm_bytes = 0
first_rm = last_rm = None
for ev in p.events():
    if ev[0] != 'elem':
        continue
    name, t, pos, size, off = ev[1], ev[2], ev[3], ev[4], ev[5]
    if name.startswith('CvReplayMessage'):
        rm_bytes += size
        if first_rm is None:
            first_rm = pos
        last_rm = pos + size
        field = name.split('::')[-1]
        if field == 'm_iTurn':
            cur = {}
            msgs.append(cur)
        if cur is None:
            continue
        if t in c2csave.FIXED and c2csave.FIXED[t] == 4:
            cur[field] = struct.unpack_from('<i', raw, off)[0]
        elif t in (c2csave.T_WSTRING, c2csave.T_STD_WSTRING):
            ln = struct.unpack_from('<i', raw, off)[0]
            cur[field] = raw[off + 4:off + 4 + 2 * ln].decode('utf-16-le', 'replace')
        elif t in (c2csave.T_STRING, c2csave.T_STD_STRING):
            ln = struct.unpack_from('<i', raw, off)[0]
            cur[field] = raw[off + 4:off + 4 + ln].decode('latin-1', 'replace')
        else:
            cur[field + '_t'] = t
    if name.endswith('ScriptData'):
        script[name].append(size)
out = []
out.append('save: %s  raw body %d bytes, unparsed %d' % (os.path.basename(path), len(raw), p.unparsed))
out.append('replay messages: %d  (%d bytes of tagged elements, stream span %s..%s)' % (len(msgs), rm_bytes, first_rm, last_rm))
bytype = collections.Counter(TYPES.get(m.get('m_eType'), m.get('m_eType')) for m in msgs)
out.append('by type: %s' % dict(bytype))
turns = [m.get('m_iTurn') for m in msgs if m.get('m_iTurn') is not None]
if turns:
    out.append('turn range: %s .. %s' % (min(turns), max(turns)))
out.append('text: %d characters in total' % sum(len(m.get('m_szText') or '') for m in msgs))
for k, v in sorted(script.items()):
    out.append('script data %s: %d objects, %d bytes total, largest %d, non-trivial (>8 bytes) %d'
               % (k, len(v), sum(v), max(v), len([x for x in v if x > 8])))
kinds = collections.Counter()
for m in msgs:
    if m.get('m_eType') == 0:
        kinds[' '.join((m.get('m_szText') or '').split()[:3])] += 1
out.append('')
out.append('MAJOR_EVENT by first 3 words (count), top 80:')
for k, n in kinds.most_common(80):
    out.append('  %5d  %s' % (n, k.encode('ascii', 'replace').decode()))
def line(m):
    return '  t%s p%s type%s (%s,%s) %s' % (m.get('m_iTurn'), m.get('m_ePlayer'), m.get('m_eType'), m.get('m_iPlotX'),
                                           m.get('m_iPlotY'), (m.get('m_szText') or '')[:170].encode('ascii', 'replace').decode())
major = [m for m in msgs if m.get('m_eType') in (0, 1)]
out.append('')
out.append('first 50 MAJOR_EVENT / CITY_FOUNDED messages:')
out += [line(m) for m in major[:50]]
out.append('')
out.append('last 60 MAJOR_EVENT / CITY_FOUNDED messages:')
out += [line(m) for m in major[-60:]]
pp = collections.Counter(m.get('m_ePlayer') for m in major)
out.append('')
out.append('major+founded per player: %s' % sorted(pp.items()))
po = collections.Counter(m.get('m_iTurn') // 100 for m in msgs if m.get('m_eType') == 2)
out.append('plot-owner changes per 100 turns: %s' % sorted(po.items()))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'replay_in_save.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[:10]))
