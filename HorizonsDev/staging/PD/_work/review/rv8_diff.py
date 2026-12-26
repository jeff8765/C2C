# -*- coding: utf-8 -*-
"""Read-only: show how the guide XML now differs from the text the reviewer read at 21:0x (key sentences),
and print the current Sol 02 paragraph on cylinder counts plus hints 6 and 8."""
import io, os, re
from rv_lib import *

out = io.open(os.path.join(HERE, 'o8_diff.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(u' '.join(str(x) for x in a) + u'\n')


texts = guide_texts()
P('file size now: %d bytes; mtime: %s' % (os.path.getsize(GUIDE), os.path.getmtime(GUIDE)))
# sentences as read by the reviewer at the start of the run (copied from the first Read of the file)
ORIG = [
    ('SOL_VICTORY', "The cylinder counts are for a Standard map and scale with world size: the Coordinator needs 2 on Duel and Tiny, 3 on Small, 7 on Large, 9 on Huge, 11 on Giant and 13 on Gigantic. A city holds one cylinder, so that is also the number of developed deep-space cities you need."),
    ('SOL_VICTORY', "Empire: the Solar Matrioshka Brain and five McKendree Cylinders."),
    ('SOL_VICTORY', "Needs a Bishop Ring in its city and three McKendree Cylinders in your empire."),
    ('SOL_BELT_JUPITER', "Plan for at least five such cities on a Standard map."),
    ('HINT_6', "The Dyson Swarm Coordinator also needs a Solar Matrioshka Brain and five Deep Space McKendree Cylinders in your empire - more cylinders on maps larger than Standard."),
    ('SOL_OVERVIEW', "In this version of Caveman2Cosmos the game ends inside the Solar System."),
    ('SOL_MAP', "Keep the Dyson Swarm victory enabled, and leave Mastery off if you want the swarm to end the game."),
    ('SOL_MAP', "With Standard Earth the planet and its ocean rim take about a seventh of the map."),
    ('SOL_MAP', "The script places space terrain but no space features."),
    ('SOL_MAP', "Moons are dice rolls."),
    ('SOL_CITIES', "Cores also carry gold upkeep - the Lunar Base far more than the others"),
    ('SOL_CITIES', "The first four found their city with a special action button, 'Build a city on this plot', which appears on a valid plot."),
    ('SOL_VICTORY', "It needs several cislunar and lunar colonies"),
    ('SOL_BELT_JUPITER', "a city in open space beside it can still use the terrain"),
    ('SOL_FOOD', "between 2,200 and 2,800 from four or five techs"),
    ('SOL_FOOD', "Twice the population needs nearly four times the food."),
    ('SOL_INDUSTRY', "carries a hurry price fifty to a hundred times the normal one"),
    ('SOL_RESEARCH', "Build the Matrioshka Brain in the Dyson Sphere city"),
    ('SOL_TITAN_OUTER', "so they matter only on maps that contain them."),
]
allt = u'\n'.join((k + u' :: ' + (v or u'')) for k, v in texts.items())
for page, s in ORIG:
    P('%-7s %-18s %s' % ('PRESENT' if s in allt else 'CHANGED', page, s[:110]))
P('\nnumber of TEXT entries: %d' % len(texts))
for k, v in texts.items():
    if k.endswith('SOL_VICTORY_PEDIA'):
        i = v.find('Base cost')
        P('\nSol 02 tail now:\n' + v[i:])
    if k in ('TXT_KEY_HZ_HINT_6', 'TXT_KEY_HZ_HINT_8', 'TXT_KEY_HZ_HINT_29'):
        P('\n%s now: %s' % (k, v))
    if k.endswith('SOL_BELT_JUPITER_PEDIA'):
        i = v.find('[BOLD]Megastructures')
        P('\nSol 08 tail now:\n' + v[i:])
out.close()
print('ok')
