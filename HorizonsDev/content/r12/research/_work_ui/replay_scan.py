"""List every addReplayMessage call in the engine source with the text keys used nearby (read only)."""
import os, re, sys
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\c2c\Sources"
out = []
for fn in sorted(os.listdir(SRC)):
    if not fn.endswith('.cpp') or fn.startswith('Cy'):
        continue
    lines = open(os.path.join(SRC, fn), encoding='latin-1').read().split('\n')
    func = '?'
    for i, l in enumerate(lines):
        m = re.match(r'^[A-Za-z].*\b(Cv\w+::\w+)\s*\(', l)
        if m:
            func = m.group(1)
        if 'addReplayMessage' in l and 'void CvGame::addReplayMessage' not in l:
            ctx = ' '.join(x.strip() for x in lines[max(0, i - 25):i + 8])
            keys = sorted(set(re.findall(r'TXT_KEY_[A-Z0-9_]+', ' '.join(x for x in lines[max(0, i - 25):i + 8]))))
            typ = re.findall(r'REPLAY_MESSAGE_[A-Z_]+', ' '.join(lines[i:i + 3]))
            out.append('%s:%d %s %s %s' % (fn, i + 1, func, typ[:1], ' '.join(keys)))
open(os.path.join(os.path.dirname(__file__), 'replay_calls_keys.txt'), 'w').write('\n'.join(out) + '\n')
print(len(out))
