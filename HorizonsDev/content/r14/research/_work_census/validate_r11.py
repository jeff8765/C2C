"""Check: offline read of the turn-1500 copy == round 11's in-game dump (frontier_dump.txt rows 'tech', has flag)."""
import json
import struct
import sys

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402

W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r12\research"
data = open(W + r"\save_copy\r11_turn1500.CivBeyondSwordSave", 'rb').read()
head = data[:c2csave._body_start(data)]
pos = 0
cm = None
while cm is None:
    at = head.find(b'\xfd\xff\xff\xff', pos)
    ct, cnt = struct.unpack_from('<ii', head, at + 4)
    if ct == 10:
        cm = []
        p = at + 12
        for _ in range(cnt):
            n = struct.unpack_from('<i', head, p)[0]
            cm.append(head[p + 4:p + 4 + n].decode('latin-1'))
            p += 4 + n
    pos = at + 4
R = json.load(open(W + r"\_work_census\save_r11.json"))
mine = set(cm[i] for i, v in enumerate(R['teams'][0]['m_pabHasTech']['v']) if v)
theirs = set()
for line in open(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r11\research\save_techs.tsv"):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'Type':
        hdr = f
        continue
    row = dict(zip(hdr, f))
    if row.get('human_has') == '1':
        theirs.add(row['Type'])
print('header', hdr[:12])
print('mine', len(mine), 'theirs', len(theirs), 'only mine', sorted(mine - theirs)[:5], 'only theirs', sorted(theirs - mine)[:5])
