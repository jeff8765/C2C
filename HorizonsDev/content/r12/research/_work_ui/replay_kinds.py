"""Classify the replay messages of a save copy by kind (read only). python replay_kinds.py <save copy> [player]"""
import sys, re, struct, collections
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave
path = sys.argv[1]
me = int(sys.argv[2]) if len(sys.argv) > 2 else 0
raw = c2csave.raw_body(path)
p = c2csave.Parser(raw, c2csave.shell_names(path))
msgs = []; cur = None
for ev in p.events():
    if ev[0] != 'elem' or not ev[1].startswith('CvReplayMessage') or ev[3] > 5000000: continue
    f = ev[1].split('::')[-1]; off = ev[5]
    if f == 'm_iTurn': cur = {}; msgs.append(cur)
    if ev[2] in (c2csave.T_WSTRING, c2csave.T_STD_WSTRING):
        ln = struct.unpack_from('<i', raw, off)[0]; cur[f] = raw[off+4:off+4+2*ln].decode('utf-16-le','replace')
    else: cur[f] = struct.unpack_from('<i', raw, off)[0]
K = [('session', r'^Session \d+ starts'), ('civic', r' has adopted the '), ('peace', r'made peace with'),
     ('war', r'declare[sd]? war|declared war'), ('wonder', r' completes '), ('great person', r'\(Great [A-Za-z ]+\) has been born|has been born in'),
     ('golden age', r'Golden Age begins'), ('religion', r'has been founded in'), ('razed', r' is razed|razed'),
     ('revolt', r'revolts and joins'), ('new civ', r'has organized the|formed the'), ('captured', r'captured'),
     ('destroyed', r'destroyed|has been eliminated'), ('first tech', r'first to discover'), ('state religion', r'converted to'),
     ('vassal', r'vassal|capitulate'), ('age (pack)', r'Age of ')]
c = collections.Counter(); mine = collections.Counter(); other = []
for m in msgs:
    if m.get('m_eType') == 1: k = 'city founded'
    elif m.get('m_eType') == 2: k = 'plot owner'
    else:
        t = m.get('m_szText', ''); k = None
        for name, rx in K:
            if re.search(rx, t): k = name; break
        if k is None: k = 'other'; other.append(t[:120])
    c[k] += 1
    if m.get('m_ePlayer') == me: mine[k] += 1
print('all players:', c.most_common())
print('player %d:' % me, mine.most_common())
print('other samples:', [o.encode('ascii','replace').decode() for o in other[:15]])
