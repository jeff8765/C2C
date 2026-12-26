# -*- coding: utf-8 -*-
"""Revision 3 of the PD guide texts (run once from _work): python review/apply_rev3.py
   - page 02: ladder sentence (the O'Neill Cylinder needs no resources; Nanotubes also come from Earth and Venus) + trims
   - page 06: how spacecraft leave Earth (orbit ring)
   - page 09: Titan's methane seas and its two shore buildings
   - page 12: setup advice (Time, Scientific), orbit ring, map size; wording that the coordinator's Sol-12 staleness test accepts
   - hint 16: replaced by the travel hint
"""
import io
p = 'pd_build.py'
s = io.open(p, encoding='utf-8').read()
n = [0]


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
    n[0] += 1


# ---- page 02
rep('''") - built in deep-space cities. Each needs the one before it in the same city, plus manufactured resources from other "
     "deep-space buildings.",''',
    '''") - built in deep-space cities. The Ring and the McKendree each need the one before in the same city and manufactured "
     "resources, mostly from other deep-space buildings.",''')
rep('''five McKendree Cylinders, whatever the size of the map. A city holds one cylinder, "
     "so that means five developed deep-space cities.",''',
    '''five McKendree Cylinders, whatever the size of the map. One cylinder per city, "
     "so that means five developed deep-space cities.",''')
rep('''a city can hold only as many World Wonders as its culture "
     "level allows:''',
    '''a city can hold only as many as its culture "
     "level allows:''')
# ---- page 06
rep('''U('ONEILLSETTLER', 'Deep Space Settlers'), " are trained here.",
     BU, "Science: ", Bd('CISLUNAR_LABS', 'Cislunar Labs'),''',
    '''U('ONEILLSETTLER', 'Deep Space Settlers'), " are trained here. Settlers and worker ships fly out from Earth by themselves: "
     "they cross the sea and the thin ring of orbit, which stops ordinary units.",
     BU, "Science: ", Bd('CISLUNAR_LABS', 'Cislunar Labs'),''')
# ---- page 09
rep('''Bd('FB7_TITAN_POLYMER_COMBINE', 'Programmable Polymer Combine'), ", ", Bd('FB7_TITAN_CARBON_MEGAWORKS', 'Closed-Carbon Megaworks'), ".",
     BU, "Wonders: ", Bd('TERRAFORMED_TITAN', 'Terraformed Titan'),''',
    '''Bd('FB7_TITAN_POLYMER_COMBINE', 'Programmable Polymer Combine'), ", ", Bd('FB7_TITAN_CARBON_MEGAWORKS', 'Closed-Carbon Megaworks'), ".",
     BU, "Shore: ", Bd('FB5_KRAKEN_MARE_PORT', 'Kraken Mare Port'), " (two trade routes) and, after it, ",
     Bd('FB5_TITAN_SHORELINE_PROMENADE', 'Shoreline Promenade'), " need one of Titan's small methane seas within the city's work area.",
     BU, "Wonders: ", Bd('TERRAFORMED_TITAN', 'Terraformed Titan'),''')
# ---- page 12
a = s.index("page('SOL_MAP', 'Sol 12 - The Sol Map',")
b = s.index("# ================================================================================================ hints")
new12 = '''page('SOL_MAP', 'Sol 12 - The Sol Map',
     B('Starting a game'), NL,
     "Choose Single Player, then Custom Game, and pick the Sol script (file C2C_Sol) in the map list. No other map script generates "
     "space. In the victory list keep Dyson Swarm enabled. Switch off Mastery, which overrides every other victory, and Space Race, "
     "which can end the game an era early. Time, if left on, ends the game on a fixed last turn. Scientific cannot be won in this "
     "version: its ", Bd('ASCENSION_GATE', 'Ascension Gate'), " needs buildings that can no longer be built.",
     P2, B('What it generates'), NL,
     "A square map without wrap.",
     BU, "Earth: a round world of fractal continents in the centre, closed by an ocean rim. Every civilization starts here. Climate "
     "and sea level are Earth's alone.",
     BU, "Around Earth: a thin ring of orbit, which stops ordinary units, then cislunar space, with the cratered Moon to the "
     "north-east.",
     BU, "The inner system: the Sun and Mercury to the west, Venus to the south, Mars to the east; near-Earth asteroids just outside "
     "cislunar space; and the asteroid belt at the outer edge, with a few rocks large enough to found a city on.",
     BU, "The outer system, one giant planet in each corner: Jupiter to the north-west with Io, Europa, Ganymede and Callisto; "
     "Saturn to the south-east with its ring, Titan and Enceladus; Uranus to the south-west with its ring and Umbriel; Neptune to "
     "the north-east with Triton. Beyond them lie Kuiper belt objects, sednoids and the Oort cloud.",
     P2, B('Options'), NL,
     "One custom option, 'Earth size (space gets the rest)': Standard Earth, Large Earth or Small Earth. A Standard Earth is about "
     "as big as an ordinary map of the same world size, and space comes on top: a Standard Sol map has nearly four times the plots "
     "of an ordinary one.",
     P2, B('Good to know'),
     BU, "Every world is on every map, in the same place. Only Earth's continents, the terrain pattern of the Moon, Venus and Mars, "
     "and the scatter of asteroids, craters and Kuiper belt objects vary.",
     BU, "The space features that buildings and improvements need - asteroids, craters, planetary rings, small moons, sednoids, the "
     "Oort cloud - are all placed.")

'''
s = s[:a] + new12 + s[b:]
n[0] += 1
# ---- hint 16
rep('''    "On Luna only the city that holds the Lunar Solar Array wonder can host a Swarm Collector Station.",''',
    '''    "Space settlers and worker ships fly out from Earth by themselves: they can cross the sea and the ring of orbit, which is impassable to ordinary units.",''')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('replacements applied:', n[0])
