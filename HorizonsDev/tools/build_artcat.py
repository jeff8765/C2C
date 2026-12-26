"""Catalog of every art file path the game can resolve: mod FPKs, mod loose art, base-game loose art and FPKs."""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'art'))
import fpk

GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword"
MODA = os.path.join(GAME, "Beyond the Sword", "Mods", "Caveman2Cosmos", "Assets")
cat = {}


def add_fpks(assets, label):
    n = 0
    for fn in sorted(os.listdir(assets)):
        if fn.lower().endswith('.fpk'):
            idx = fpk.read_index(os.path.join(assets, fn))
            for k in idx:
                cat.setdefault(k, label)
                n += 1
    print(label, 'fpk entries', n)


def add_loose(assets, label):
    n = 0
    root = None
    for cand in ('Art', 'art'):
        if os.path.isdir(os.path.join(assets, cand)):
            root = os.path.join(assets, cand)
            break
    if root is None:
        return
    for base, dirs, files in os.walk(root):
        for f in files:
            rel = os.path.relpath(os.path.join(base, f), assets).replace(os.sep, '/').lower()
            cat.setdefault(rel, label)
            n += 1
    print(label, 'loose files', n)


add_fpks(MODA, 'mod-fpk')
add_loose(MODA, 'mod-loose')
for parts, label in ((("Beyond the Sword", "Assets"), 'bts'), (("Warlords", "Assets"), 'warlords'), (("Assets",), 'vanilla')):
    a = os.path.join(GAME, *parts)
    add_loose(a, label + '-loose')
    try:
        add_fpks(a, label + '-fpk')
    except Exception as e:
        print('fpk fail', a, e)
json.dump(cat, open(os.path.join(HERE, 'art_catalog.json'), 'w', encoding='utf-8'))
print('total', len(cat))
for probe in ('art/units/finalfrontier_fighter', 'art/units/finalfrontier_scout', 'art/units/finalfrontier_colonyship',
              'art/empty.nif', 'art/interface/buttons/process/blank.dds', 'art/units/finalfrontier_constructionship'):
    print(probe, [k for k in cat if k.startswith(probe)][:4])
