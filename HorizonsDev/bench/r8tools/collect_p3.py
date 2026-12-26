# Round 8 bench owner: the follow-up update's pictures into one folder, in the engineers' order, then contact sheets.
import os, shutil, subprocess, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(B, 'out', 'r8p3_pictures')
AN = ['leopard', 'puma', 'coyote', 'wild_yak', 'irish_elk', 'woolly_rhinoceros', 'diprotodon', 'elephant_seal', 'sperm_whale',
      'common_octopus', 'andean_condor', 'green_anaconda', 'resplendent_quetzal', 'dodo', 'white_stork', 'pangolin']
IM = ['pioneer_crust_3x3', 'tundra_meadow_3x3', 'boreal_woodland_3x3', 'open_sky_fields_3x3', 'steppe_farmstead_3x3', 'open_air_township_3x3',
      'crater_lake_alone', 'frost_hardy_orchard_alone', 'fields_beside_farmstead', 'regolith_gardens_alone', 'regolith_gardens_3x3',
      'salt_pans_alone', 'salt_pans_3x3', 'mussel_bouchots_alone', 'mussel_bouchots_3x3', 'shellfish_parks_alone', 'shellfish_parks_3x3',
      'aerostat_habitat_alone', 'aerostat_habitat_3x3']
FR = ['default_a', 'default_b', 'close_a', 'close_b']
os.makedirs(os.path.join(OUT, 'animals'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'improvements'), exist_ok=True)
missing = []
for kind, names, runs in (('animals', AN, ['r8p3_animals', 'r8p3_leopard']), ('improvements', IM, ['r8p3_impr'])):
    for i, n in enumerate(names):
        for f in FR:
            src = None
            for r in (n == 'leopard' and ['r8p3_animals', 'r8p3_leopard'] or runs[:1]):
                p = os.path.join(B, 'out', r, 'shots', '%s_%s.png' % (n, f))
                if os.path.isfile(p):
                    src = p
            if src is None:
                missing.append('%s %s' % (n, f))
                continue
            shutil.copy2(src, os.path.join(OUT, kind, '%02d_%s_%s.png' % (i + 1, n, f)))
print('missing:', missing)
for kind in ('animals', 'improvements'):
    subprocess.run([sys.executable, os.path.join(B, 'r8tools', 'sheets.py'), os.path.join(OUT, kind), os.path.join(OUT, 'sheets'), kind, '--cols', '4', '--per', '16'])
