# -*- coding: ascii -*-
"""Sorts the 80 rows of research\\skyline_candidates.tsv into the shape families of the probe's kit code
(art3d\\scenes\\_r12_skyline_common.py + the three hz_wm_* scenes) -> candidate_classes_VK.tsv + a summary.

Families (what already exists after the probe):
  STEP    frustum() stacks and wall_run()/bastion(): stepped / battered masses, platforms, blocks, enclosures
  ROUND   ring_band() / annulus() / cap_dome() / disc_poly(): drums, rings, saucer and half domes, mounds, basins
  SHAFT   stela() / prism(): slabs and shafts with storeys, obelisks, square / octagonal / round towers, columns
  TEMPLE  gable() + prism() rows: pediments, colonnades, porticoes, halls with gabled roofs
  NEW:x   needs one new helper x (lathe profile, pagoda eaves, arch / span, lattice, figure, cliff / rock face)
    python -I classify_candidates.py
"""
import csv
import os

WORK = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(WORK)))
SRC = os.path.join(HZ, 'content', 'r12', 'research', 'skyline_candidates.tsv')

FAM = {
    'stepped pyramid': 'STEP', 'platform pyramids': 'STEP', 'pyramid group': 'STEP', 'terraces': 'STEP',
    'stepped temple': 'STEP + SHAFT', 'block': 'STEP + TEMPLE', 'block cluster': 'STEP', 'D-shaped block': 'STEP + ROUND',
    'vaulted block': 'STEP + ROUND', 'box': 'STEP', 'court': 'STEP', 'hall': 'TEMPLE', 'keep': 'STEP + SHAFT',
    'castle': 'STEP + SHAFT', 'fortress': 'STEP', 'walled church': 'STEP + TEMPLE', 'dzong': 'STEP + NEW:eaves',
    'rock-cut temple': 'STEP + NEW:rock', 'cross in a pit': 'STEP', 'log walls': 'STEP', 'stadium': 'STEP + ROUND',
    'hemicycle': 'ROUND + STEP', 'portals': 'STEP + NEW:arch', 'courtyard mosque': 'STEP + SHAFT + ROUND',
    'drum': 'ROUND', 'mound / drum': 'ROUND', 'dome': 'ROUND + STEP', 'stupa dome': 'ROUND + NEW:lathe',
    'stupa field': 'ROUND + NEW:lathe', 'ring basin': 'ROUND', 'stone ring': 'ROUND + SHAFT', 'torus': 'ROUND',
    'dish': 'ROUND + NEW:lattice', 'tilted disc': 'ROUND', 'hyperboloid': 'NEW:lathe', 'domed church': 'ROUND + STEP',
    'dome + portico': 'ROUND + TEMPLE', 'dome + minarets': 'ROUND + SHAFT', 'portal + dome': 'ROUND + NEW:arch',
    'onion domes': 'NEW:lathe + SHAFT',
    'obelisk group': 'SHAFT + STEP', 'column': 'SHAFT', 'tower': 'SHAFT + ROUND', 'octagonal tower': 'SHAFT',
    'lighthouse tower': 'SHAFT + ROUND', 'minaret': 'SHAFT', 'row of towers': 'SHAFT', 'signal tower': 'SHAFT',
    'row of mills': 'SHAFT', 'church + spire': 'TEMPLE + SHAFT', 'hall + belfry': 'TEMPLE + SHAFT',
    'cathedral': 'TEMPLE + SHAFT', 'spires': 'SHAFT + NEW:lathe', 'twisted tower': 'NEW:lathe',
    'derrick': 'NEW:lattice', 'cannon': 'ROUND', 'rock column': 'NEW:rock + STEP',
    'columned temple': 'TEMPLE', 'colonnade': 'TEMPLE', 'pool + colonnade': 'TEMPLE + STEP',
    'pagoda': 'NEW:eaves', 'pagoda / glasshouse': 'NEW:eaves + ROUND', 'torii gate': 'NEW:eaves',
    'bridge': 'NEW:arch', 'arch bridge': 'NEW:arch', 'suspension bridge': 'NEW:arch + SHAFT',
    'lattice tower': 'NEW:lattice', 'lattice mast': 'NEW:lattice', 'figure tower': 'NEW:figure',
    'statue': 'NEW:figure', 'rows of statues': 'NEW:figure + STEP', 'cliff + pagoda facade': 'NEW:rock',
    'rock cone + abbey': 'NEW:rock + TEMPLE',
}

rows = list(csv.DictReader(open(SRC, encoding='ascii', newline=''), delimiter='\t'))
out = []
count = {}
for r in rows:
    fam = FAM.get(r['shape_class'], 'UNSORTED')
    first = fam.split(' + ')[0]
    count[first] = count.get(first, 0) + 1
    new = any(p.startswith('NEW') for p in fam.split(' + '))
    out.append([r['type'], r['name'], r['era'], r['column'], r['lot'], r['wave'], r['difficulty'], r['shape_class'], fam,
                'yes' if new else 'no'])
with open(os.path.join(WORK, 'candidate_classes_VK.tsv'), 'w', newline='\n') as f:
    f.write('type\tname\tera\tcolumn\tlot\twave\tdifficulty\tshape_class\tkit_family\tneeds_new_helper\n')
    for o in out:
        f.write('\t'.join(o) + '\n')
print('rows %d; by first family: %s' % (len(out), ', '.join('%s %d' % kv for kv in sorted(count.items()))))
print('need a new helper: %d (%s)' % (sum(1 for o in out if o[9] == 'yes'),
      ', '.join('%s %d' % (k, sum(1 for o in out if k in o[8])) for k in ('NEW:lathe', 'NEW:eaves', 'NEW:arch', 'NEW:lattice', 'NEW:figure', 'NEW:rock'))))
print('waves P/1/2 without a new helper: %d of %d' % (sum(1 for o in out if o[5] in ('P', '1', '2') and o[9] == 'no'),
                                                    sum(1 for o in out if o[5] in ('P', '1', '2'))))
print('unsorted: %s' % [o[1] for o in out if o[8] == 'UNSORTED'])
