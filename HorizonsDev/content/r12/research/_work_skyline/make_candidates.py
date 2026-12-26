# -*- coding: utf-8 -*-
# Writes ..\skyline_candidates.tsv from my hand selection (below) joined with ww_list.tsv (type, era, tech, column,
# splash). usage: python -I make_candidates.py
import os, re, glob, csv
from xml.etree import ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"

# name: (why recognisable - the shape people know, shape class, difficulty 1-3, lot, wave)
# wave P = the 3-model probe, 1/2/3 = production waves (early eras first), R = reserve if a model fails review
SEL = [
 ('Tower of Jericho', 'the Neolithic round stone tower of Jericho, a stout tapering drum with an inner stair', 'tower', 1, 'LSYSTEM_2x2', '1'),
 ('Catalhoyuk', 'a honeycomb of flat-roofed mud-brick houses entered from the roofs, no streets', 'block cluster', 2, 'LSYSTEM_3x3', '1'),
 ('Nabta Playa', 'a ring of upright stone slabs in the Sahara, one of the oldest known stone circles', 'stone ring', 1, 'LSYSTEM_2x2', '2'),
 ('Step Pyramid of Djoser', 'the six-step limestone pyramid of Saqqara, the first Egyptian pyramid', 'stepped pyramid', 1, 'LSYSTEM_4x4', 'P'),
 ('Newgrange', 'the great round passage mound with its white quartz front wall and kerbstones', 'mound / drum', 1, 'LSYSTEM_3x3', '1'),
 ('Great Ball Court', 'the I-shaped Maya-Toltec ball court of Chichen Itza: two long walls with stone rings, temples at the ends', 'court', 2, 'LSYSTEM_4x2', '1'),
 ('Avenue of Sphinxes', 'the double row of sphinxes between Karnak and Luxor', 'rows of statues', 2, 'LSYSTEM_4x2', '2'),
 ('Valley of the Temples', 'the Doric peristyle Temple of Concordia at Agrigento', 'columned temple', 2, 'LSYSTEM_3x2', '1'),
 ('Great Colonnade of Palmyra', 'a long colonnaded street ending in a monumental arch', 'colonnade', 2, 'LSYSTEM_4x2', '2'),
 ('Ifugao Rice Terraces', 'green rice terraces stepping up a mountainside', 'terraces', 2, 'LSYSTEM_3x3', '1'),
 ('Aquae Sulis', 'the Great Bath of Roman Bath: a green rectangular pool inside a columned terrace', 'pool + colonnade', 2, 'LSYSTEM_3x2', '2'),
 ('Iron Pillar of Delhi', 'the lone rust-free iron pillar with a bell capital', 'column', 1, 'LSYSTEM_1x1', '2'),
 ('Stelae of Aksum', 'tall granite stelae carved as many-storeyed towers with false doors and windows', 'obelisk group', 1, 'LSYSTEM_2x2', 'P'),
 ('Thirteen Towers of Chankillo', 'a row of thirteen small towers along a ridge, a solar calendar', 'row of towers', 1, 'LSYSTEM_4x2', '1'),
 ('Monte Alban', 'the Zapotec plaza on a levelled hilltop, ringed by platform pyramids', 'platform pyramids', 2, 'LSYSTEM_4x4', '2'),
 ("Trajan's Bridge", 'a long bridge of stone piers carrying timber arches over the Danube', 'bridge', 2, 'LSYSTEM_4x2', '3'),
 ('Pantheon of Rome', 'the great concrete dome on its drum behind a columned portico', 'dome + portico', 2, 'LSYSTEM_3x3', 'P'),
 ('Tower of Hercules', 'the square Roman lighthouse of A Coruna, still in use', 'lighthouse tower', 1, 'LSYSTEM_2x2', '1'),
 ('Tower of the Winds', 'the octagonal marble clock tower of Athens with a wind relief on each side', 'octagonal tower', 1, 'LSYSTEM_2x2', '1'),
 ('Curia Julia', 'the tall brick box of the Roman senate house with its gable front', 'block', 1, 'LSYSTEM_2x2', 'R'),
 ('Mausoleum of Augustus', 'the huge circular drum tomb of the first emperor, planted with cypresses', 'drum', 1, 'LSYSTEM_3x3', '2'),
 ('Pyramids of Meroe', 'a cluster of steep, narrow Nubian pyramids with chapels in front', 'pyramid group', 1, 'LSYSTEM_3x3', '1'),
 ('Sigiriya', 'the Lion Rock: a sheer rock column with a palace on top and giant lion paws at the stair', 'rock column', 2, 'LSYSTEM_3x3', '1'),
 ('Pillars of Ashoka', 'a polished stone column crowned by the four-lion capital', 'column', 1, 'LSYSTEM_1x1', '1'),
 ("Trajan's Market", 'the semicircular many-storeyed brick hemicycle above the forum', 'hemicycle', 2, 'LSYSTEM_3x2', '3'),
 ('Baths of Caracalla', 'vast vaulted brick bath halls', 'vaulted block', 2, 'LSYSTEM_4x4', '3'),
 ('Mogao Caves', 'a cliff honeycombed with caves and the nine-storey wooden facade', 'cliff + pagoda facade', 2, 'LSYSTEM_4x2', '2'),
 ('Cothon of Carthage', 'the circular war harbour with an island in the middle and ship sheds round it', 'ring basin', 3, 'LSYSTEM_3x3', 'R'),
 ('Umayyad Mosque', 'the courtyard mosque of Damascus with its central dome and minarets', 'courtyard mosque', 2, 'LSYSTEM_3x3', '2'),
 ('Ananda Temple', 'the white cross-plan temple of Bagan with stepped terraces and a golden spire', 'stepped temple', 2, 'LSYSTEM_3x3', '1'),
 ('Nan Madol', 'islet walls of stacked basalt columns laid like logs', 'log walls', 2, 'LSYSTEM_3x3', '2'),
 ('Zhaozhou Bridge', 'the oldest open-spandrel segmental stone arch bridge', 'bridge', 2, 'LSYSTEM_4x2', '2'),
 ('Iron Lion of Cangzhou', 'a giant cast-iron lion carrying a lotus throne on its back', 'statue', 3, 'LSYSTEM_2x2', 'R'),
 ('The Crooked Spire', 'a church whose lead-covered spire is twisted and leaning', 'church + spire', 2, 'LSYSTEM_2x3', '2'),
 ('Rock-Hewn Churches of Lalibela', 'the cross-shaped Church of St George cut down into the rock', 'cross in a pit', 2, 'LSYSTEM_3x3', '1'),
 ('Mont-Saint-Michel', 'a tidal rock island climbing to an abbey with a tall spire', 'rock cone + abbey', 3, 'LSYSTEM_4x4', '2'),
 ('Great House of Pueblo Bonito', 'the D-shaped many-storeyed stone great house with round kivas', 'D-shaped block', 2, 'LSYSTEM_4x4', '2'),
 ('Saint Sophia Cathedral of Kyiv', 'a white cathedral with thirteen domes', 'domed church', 2, 'LSYSTEM_3x3', '3'),
 ('Westminster Hall', 'the long medieval hall with its steep roof beside Parliament', 'hall', 1, 'LSYSTEM_4x2', 'R'),
 ('Windmills of Nashtifan', 'a row of vertical-axis windmills between tall clay walls', 'row of mills', 2, 'LSYSTEM_4x2', '2'),
 ('Mausoleum of Khoja Ahmed Yasawi', 'a giant portal and blue ribbed domes', 'portal + dome', 2, 'LSYSTEM_3x3', '3'),
 ('Yingxian Wooden Pagoda', 'the octagonal many-roofed timber pagoda, the tallest all-wood pagoda standing', 'pagoda', 2, 'LSYSTEM_2x2', '1'),
 ('Ypres Cloth Hall', 'a long Gothic hall with a square central belfry', 'hall + belfry', 2, 'LSYSTEM_4x2', '3'),
 ('Malbork Castle', 'the great red-brick castle of the Teutonic Order', 'castle', 2, 'LSYSTEM_4x4', '2'),
 ('Reims Cathedral', 'a Gothic twin-towered west front', 'cathedral', 3, 'LSYSTEM_2x4', '3'),
 ('Tower of London', 'the White Tower: a square keep with four corner turrets', 'keep', 1, 'LSYSTEM_2x2', '1'),
 ('Biertan Fortified Church', 'a hilltop church inside rings of walls and towers', 'walled church', 2, 'LSYSTEM_3x3', 'R'),
 ('Kailasa Temple', 'a whole temple carved out of one rock from the top down', 'rock-cut temple', 3, 'LSYSTEM_4x4', 'R'),
 ('Selimiye Mosque', 'one great dome held by four very slender minarets', 'dome + minarets', 2, 'LSYSTEM_3x3', '2'),
 ('Registan of Samarkand', 'three madrasas facing a square with huge tiled portals', 'portals', 3, 'LSYSTEM_4x4', '3'),
 ("Saint Basil's Cathedral", 'a cluster of coloured onion domes', 'onion domes', 3, 'LSYSTEM_3x3', '2'),
 ('Punakha Dzong', 'a whitewashed fortress-monastery with red-trimmed towers', 'dzong', 2, 'LSYSTEM_4x2', '3'),
 ('Citadelle Laferriere', 'a massive mountaintop fortress with a ship-prow corner', 'fortress', 2, 'LSYSTEM_3x3', '3'),
 ('The Iron Bridge', 'the first cast-iron arch bridge, one semicircular span', 'arch bridge', 1, 'LSYSTEM_4x2', '2'),
 ('Cordouan Lighthouse', 'an ornate stone lighthouse standing in the sea', 'lighthouse tower', 1, 'LSYSTEM_2x2', '2'),
 ('Tsar Cannon', 'an enormous bronze cannon on a decorated carriage with giant balls', 'cannon', 1, 'LSYSTEM_2x1', '3'),
 ('Kew Gardens', 'the Great Pagoda or the Palm House glasshouse (pick from the pedia text)', 'pagoda / glasshouse', 2, 'LSYSTEM_3x2', '3'),
 ('Chappe Telegraph Line', 'a semaphore tower with its jointed signal arms', 'signal tower', 1, 'LSYSTEM_1x1', '3'),
 ('Royal Enclosure of Gondar', "Fasilides' castle with round corner towers", 'castle', 2, 'LSYSTEM_3x3', '3'),
 ('Sagrada Familia', 'a cluster of tall perforated spires', 'spires', 3, 'LSYSTEM_3x3', '3'),
 ('Brooklyn Bridge', 'two stone towers with pointed arches and fans of cables', 'suspension bridge', 2, 'LSYSTEM_4x2', '3'),
 ('Monument to the Great Fire of London', 'a tall Doric column topped by a gilded flaming urn', 'column', 1, 'LSYSTEM_1x1', '3'),
 ('Blackpool Tower', 'a red lattice tower rising from a brick building', 'lattice tower', 2, 'LSYSTEM_2x2', '3'),
 ('Meiji Jingu', 'the giant wooden torii gate', 'torii gate', 1, 'LSYSTEM_2x1', '3'),
 ('Panathenaic Stadium', 'the white marble horseshoe stadium of Athens', 'stadium', 2, 'LSYSTEM_4x2', '3'),
 ('Kuthodaw Pagoda', 'a golden pagoda among hundreds of small white stupa shrines in rows', 'stupa field', 1, 'LSYSTEM_3x3', '3'),
 ('Drake Well', 'the wooden derrick and engine house of the first oil well', 'derrick', 1, 'LSYSTEM_1x1', '3'),
 ('Moonlight Towers', 'tall iron lattice towers carrying arc lamps', 'lattice mast', 1, 'LSYSTEM_1x1', 'R'),
 ('Mosque of Muhammad Ali', 'a domed mosque with two pencil minarets on the Cairo citadel', 'dome + minarets', 2, 'LSYSTEM_3x3', '3'),
 ('Cathedral of Brasilia', 'a crown of sixteen curved concrete columns (a hyperboloid)', 'hyperboloid', 2, 'LSYSTEM_2x2', '3'),
 ('Arecibo Observatory', 'a great dish set in a sinkhole with a platform hung above it', 'dish', 2, 'LSYSTEM_4x4', '3'),
 ('Vehicle Assembly Building', 'a vast box with a flag painted on its side', 'box', 1, 'LSYSTEM_3x3', '3'),
 ('Tower of the Sun', 'the white tower with a golden face at the top and a face on its belly', 'figure tower', 2, 'LSYSTEM_2x2', '3'),
 ('Hassan II Mosque', 'a mosque by the sea with a very tall square minaret', 'minaret', 2, 'LSYSTEM_3x3', '3'),
 ('Bibliotheca Alexandrina', 'a huge tilted disc roof rising out of the ground', 'tilted disc', 1, 'LSYSTEM_3x3', '3'),
 ('Dresden Frauenkirche', 'the bell-shaped stone dome', 'dome', 2, 'LSYSTEM_2x2', '3'),
 ('Shanghai Tower', 'a twisting glass tower', 'twisted tower', 2, 'LSYSTEM_2x2', '3'),
 ('FAST Radio Telescope', 'a 500-metre dish filling a karst hollow', 'dish', 1, 'LSYSTEM_4x4', '3'),
 ('Global Vipassana Pagoda', 'a golden stupa dome on a square base', 'stupa dome', 1, 'LSYSTEM_2x2', '3'),
 ("Von Braun's Wheel", 'the spoked wheel space station of the 1950s, a true icon of the space age', 'torus', 1, 'LSYSTEM_3x3', '3'),
]
def parse(p):
    t = open(p, encoding='utf-8', errors='replace').read()
    t = re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', t); t = re.sub(r'\sxsi:\w+="[^"]*"', '', t)
    return ET.fromstring(t.encode('utf-8'))
water = {}
for p in glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Horizons', '*BuildingInfos.xml')):
    for e in parse(p).iter('BuildingInfo'):
        flags = []
        if (e.findtext('bWater') or '0').strip() == '1': flags.append('bWater')
        if (e.findtext('bRiver') or '0').strip() == '1': flags.append('bRiver')
        water[e.findtext('Type')] = ','.join(flags)
ww = {r['name']: r for r in csv.DictReader(open(os.path.join(HERE, 'ww_list.tsv'), encoding='utf-8'), delimiter='\t')}
out = [['type', 'name', 'era', 'column', 'technology', 'why_recognisable', 'shape_class', 'difficulty', 'lot', 'wave', 'placement', 'splash']]
miss = []
for name, why, shape, diff, lot, wave in SEL:
    r = ww.get(name)
    if not r:
        miss.append(name); continue
    out.append([r['type'], name, r['era'], r['col'], r['tech'], why, shape, str(diff), lot, wave, water.get(r['type'], '') or '-', r['splash']])
dst = os.path.join(os.path.dirname(HERE), 'skyline_candidates.tsv')
with open(dst, 'w', encoding='utf-8', newline='\n') as f:
    for row in out: f.write('\t'.join(row) + '\n')
import collections
print('rows', len(out) - 1, 'missing', miss)
print('era', collections.Counter(r[2] for r in out[1:]))
print('wave', collections.Counter(r[9] for r in out[1:]))
print('diff', collections.Counter(r[7] for r in out[1:]))
print('lot', collections.Counter(r[8] for r in out[1:]))
print('water', [(r[1], r[10]) for r in out[1:] if r[10] != '-'])
print('nosplash', [r[1] for r in out[1:] if r[11].startswith('(none)')])
