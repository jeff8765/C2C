# -*- coding: utf-8 -*-
"""Writes staging/OT/art_requests_OT.tsv (id, kind, title, subject, notes, item) - kept as a script so the tabs are certain."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'art_requests_OT.tsv')
ROWS = [
    ('hz_habitat_outpost', 'icon', 'Habitat Outpost',
     'One small space habitat alone in black space: a stubby white cylinder with a single band of lit windows, a round '
     'glass greenhouse dome glowing green at one end and a docking collar with a tiny tug at the other; two small flat '
     'mirror panels on thin booms. Far in the background, small, the wheel of the parent city station.',
     'steel frame; black space, white hull, green glow, one warm sun glint; doubles as the worker action button, so keep the main shape bold', 'button'),
    ('hz_habitat_cluster', 'icon', 'Habitat Cluster',
     'Four or five small habitats flying in loose formation: two short cylinders, a sphere and a small wheel, each with '
     'its own tilted mirror panel. One long hull is clearly a farm, glowing green through strip windows. Thin lines of '
     'ferry lights run between them. Clearly more and bigger than a single outpost.',
     'steel frame; indigo space, white and silver hulls, green farm glow; doubles as the worker action button, so keep the main shape bold', 'button'),
    # display name "Habitat Flotilla" since the review of 2026-11-12; the scene id (and the Type) keep "archipelago"
    ('hz_habitat_archipelago', 'icon', 'Habitat Flotilla',
     'A long chain of a dozen or more habitats of different shapes - spheres, wheels, cylinders with mirror petals - '
     'receding in a gentle curve into the distance like a string of islands. The nearest three show green and blue '
     'interiors through their windows; countless tiny lights of ferries between them.',
     'steel frame; deep blue-black space, the chain in warm white and green, a low sun at one edge; doubles as the worker action button, so keep the main shape bold', 'button'),
    ('hz_mirror_swarm', 'icon', 'Statite Mirror Swarm',
     'Hundreds of tiny square silver sails hanging motionless in ranks in front of a large, close Sun at the left, all '
     'tilted the same way so that together they throw one pale converging beam toward a small station at the lower '
     'right. No engines and no orbit trails: the sails simply hang on the light.',
     'steel frame; orange-white sun, silver sails, pale gold beam, black space; doubles as the worker action button, so keep the main shape bold', 'button'),
    ('hz_tether_commons', 'icon', 'Tether Commons',
     'A drum-shaped hub station seen from slightly above, with six taut cables radiating from it to six small habitats '
     'of different shapes near the edges of the picture. Small cable cars ride two of the cables. The hub has a '
     'glass-roofed hall glowing with warm light, like a lit market seen from outside.',
     'steel frame; indigo space, amber hall light, silver cables', 'building'),
    ('hz_mirror_furnace_works', 'icon', 'Mirror Furnace Works',
     'A converging cone of pale sunlight from mirrors out of view meets at one white-hot point inside an open lattice '
     'frame. A chunk of dark asteroid rock on a boom is being fed into the focus and glows orange where it melts; a '
     'rack of bright metal ingots beside it. In the background the small dots of a mirror swarm.',
     'steel frame; black space, white-hot focus, orange melt, silver frame', 'building'),
]
with io.open(OUT, 'w', encoding='ascii', newline='\n') as f:
    f.write(u'id\tkind\ttitle\tsubject\tnotes\titem\n')      # header line (build_art.py skips a line that starts with "id<TAB>")
    for r in ROWS:
        assert len(r) == 6 and all('\t' not in c and '\n' not in c for c in r)
        f.write(u'\t'.join(r) + u'\n')
print('wrote', OUT, len(ROWS), 'rows')
