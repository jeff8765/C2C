"""Count the events each player has in CvPlayer::m_mapEventsOccured in a save copy (read only)."""
import sys, struct, collections
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave
path = sys.argv[1]
raw = c2csave.raw_body(path)
p = c2csave.Parser(raw, c2csave.shell_names(path))
player = -1; counts = []; names = collections.Counter(); inmap = False; turns = []
for ev in p.events():
    if ev[0] != 'elem': continue
    n = ev[1]
    if n == 'CvPlayer::numEventsOcurred':
        player += 1; counts.append(struct.unpack_from('<i', raw, ev[5])[0]); inmap = True; turns.append([])
    elif n == 'CvPlayer::numCountdownEvents':
        inmap = False
    elif inmap:
        names[n] += 1
        if n.endswith('m_iTurn'):
            turns[-1].append(struct.unpack_from('<i', raw, ev[5])[0])
print('events occurred per player (save order):', counts)
print('element names inside:', names.most_common(14))
if turns and turns[0]:
    t = sorted(turns[0]); print('player 0 event turns: n=%d min=%d max=%d; per 250 turns: %s' % (len(t), t[0], t[-1], sorted(collections.Counter(x // 250 * 250 for x in t).items())))
