import sys, collections
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave
path = 'save_copy.CivBeyondSwordSave'
raw = c2csave.raw_body(path)
p = c2csave.Parser(raw, c2csave.shell_names(path))
pos = collections.Counter()
prev = None
seq = collections.Counter()
for ev in p.events():
    if ev[0] == 'elem':
        if ev[1].startswith('CvReplayMessage'):
            pos[ev[3] // 1000000] += 1
            if prev and not prev.startswith('CvReplayMessage'):
                seq[prev] += 1
        prev = ev[1]
print(sorted(pos.items()))
print(seq.most_common(5))
print('first bad', p.first_bad[:6])
