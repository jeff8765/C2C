# one-off: apply review F8/F9/F10 findings to gen_xx.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, 'gen_xx.py')
t = open(p, encoding='utf-8').read()


def rep(old, new, count=1):
    global t
    assert t.count(old) == count, (t.count(old), old[:90])
    t = t.replace(old, new)


# ---- live ObsoleteTech lookup (for set members that were in the game before the pack)
rep("""def by_tech(v):
    return (tech(v['tech'])['x'], v['name'])
""", """def by_tech(v):
    return (tech(v['tech'])['x'], v['name'])


LIVE_OBSOLETE = {}
with open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f, delimiter='\\t'):
        LIVE_OBSOLETE[r['Type']] = (r.get('ObsoleteTech') or '').strip()


def goes_obsolete(btype):
    \"\"\"True if the building has an ObsoleteTech (staged XML for this pack's buildings, the survey for live ones).\"\"\"
    if btype in ALL:
        return bool(kidtxt(ALL[btype]['el'], 'ObsoleteTech'))
    if btype not in LIVE_OBSOLETE:
        raise SystemExit('no obsolescence data for ' + btype)
    return LIVE_OBSOLETE[btype] not in ('', 'NONE')
""")

# ---- legacy rewards
rep("""    'BUILDING_HZ_LEGACY_MEGALITHS': ('+2 [ICON_CULTURE] from every Monument', [('BuildingType', 'BUILDING_MONUMENT')]),""",
    """    'BUILDING_HZ_LEGACY_MEGALITHS': ('+2 [ICON_CULTURE] from every Monument and from the buildings that later replace it',
                                     [('BuildingType', 'BUILDING_MONUMENT'), ('BuildingType', 'BUILDING_STELE'),
                                      ('BuildingType', 'BUILDING_FUNERARY_SERVICES'),
                                      ('BuildingType', 'BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT')]),""")
rep("""    'BUILDING_HZ_LEGACY_IRON': ('every city builds its Foundry and Factory 25 percent faster',
                                [('BuildingType', 'BUILDING_FOUNDRY'), ('BuildingType', 'BUILDING_FACTORY')]),""",
    """    'BUILDING_HZ_LEGACY_IRON': ('every city builds its Foundry and Factory 10 percent faster',
                                [('BuildingType', 'BUILDING_FOUNDRY'), ('BuildingType', 'BUILDING_FACTORY'),
                                 ('GlobalBuildingProductionModifiers', '=10,10')]),""")
rep("""def confirm(v, pairs):
    for tag, want in pairs:
        ok = False
""", """SET_NOTES = {
    'BUILDING_HZ_LEGACY_TABLETS': 'The Stele is a wonder of the Mesopotamism religion.',
}


def confirm(v, pairs):
    for tag, want in pairs:
        ok = False
        if want is not None and want.startswith('='):
            # every integer below <tag> must match the comma-separated list
            box = kid(v['el'], tag)
            nums = [(e.text or '').strip() for e in box.iter() if not len(e) and (e.text or '').strip().lstrip('-').isdigit()] if box is not None else []
            if ','.join(nums) != want[1:]:
                raise SystemExit('CHECK FAILED: %s <%s> holds %s, expected %s' % (v['type'], tag, nums, want[1:]))
            continue
""")

# ---- legacy page text
rep("""    s = ('A legacy set is a National Wonder that is unlocked by history instead of by size or wealth. To build one, your '
         'civilization must own every World Wonder of its set at that moment. A wonder that has gone obsolete no longer counts, so '
         'a set has to be finished while all its members are still in use. Each civilization can build each legacy wonder once, '
         'and none of them ever goes obsolete. The reward named below is the signature of the set; the wonder also gives its '
         'own city culture and, in most cases, great people points.')""",
    """    s = ('A legacy set is a National Wonder that is unlocked by history instead of by size or wealth. To build one, your '
         'civilization must own every World Wonder of its set that is still in use. A member that has gone obsolete for you - you '
         'know the technology that retires it - is no longer asked for, but every set has at least one member that never goes '
         'obsolete, so a legacy wonder can only ever be built by the owner of that wonder. Each civilization can build each '
         'legacy wonder once, and none of them ever goes obsolete. The reward named below is the signature of the set; the wonder '
         'also gives its own city culture and, in most cases, great people points.')""")
rep("""        mem = members(v)
        s += '[NEWLINE][ICON_BULLET]%s (%s) - %s. Reward: %s.' % (
            L(v['type'], v['name']), tech(v['tech'])['desc'],
            ', '.join(L(m, bname(m, staged)) for m in mem), phrase)""",
    """        mem = members(v)
        keep = [m for m in mem if not goes_obsolete(m)]
        if not keep:
            raise SystemExit('CHECK FAILED: every member of %s goes obsolete (the set would become free for all)' % v['type'])
        if len(keep) == len(mem):
            lasting = 'Never obsolete: all of them.'
        else:
            lasting = 'Never obsolete: %s.' % ', '.join(bname(m, staged) for m in keep)
        s += '[NEWLINE][ICON_BULLET]%s (%s) - %s. %s Reward: %s.' % (
            L(v['type'], v['name']), tech(v['tech'])['desc'],
            ', '.join(L(m, bname(m, staged)) for m in mem), lasting, phrase)
        if v['type'] in SET_NOTES:
            s += ' ' + SET_NOTES[v['type']]""")
rep("""    s += ('[PARAGRAPH:2]' + B('Planning for a set') + '[NEWLINE]World Wonders can be built by only one civilization, so a set is '
          'a race run several times. The members of a set come from neighbouring eras, and several sets include wonders that were in '
          'the game before this pack. If a rival finishes one member first, the set stays open to you only by taking that city.')""",
    """    s += ('[PARAGRAPH:2]' + B('Planning for a set') + '[NEWLINE]World Wonders can be built by only one civilization, so a set is '
          'a race run several times. The members of a set come from neighbouring eras, and several sets include wonders that were in '
          'the game before this pack. If a rival finishes a member first, you can still complete the set by taking that city - or, '
          'for a member that goes obsolete, by outliving it. The member that never goes obsolete is the one you cannot do without.')""")

# ---- ice giants
rep("""         'in deep-space cities: the city needs its %s, and the named world must lie inside your borders within the city radius. '
         'Found the city with a %s beside the planet or on one of its moons.'""",
    """         'in deep-space cities: the city needs its %s, and the world named in the heading must lie within the city work radius, on '
         'a plot you own. Found the city with a %s beside the planet or on its moon.'""")
rep("""IG_GROUPS = [('TERRAIN_URANUS', 'Uranus'), ('TERRAIN_UMBRIEL', 'The moons of Uranus'), ('TERRAIN_NEPTUNE', 'Neptune'), ('TERRAIN_TRITON', 'Triton')]""",
    """IG_GROUPS = [('TERRAIN_URANUS', 'Uranus'), ('TERRAIN_UMBRIEL', 'The moons of Uranus (on the map: Umbriel)'),
             ('TERRAIN_NEPTUNE', 'Neptune'), ('TERRAIN_TRITON', 'Triton')]""")
rep("""'offer production, defence and the comforts that let a far colony grow. A city that reaches both a planet and one of its '
          'moons can build from both lists. Several of the trade goods in %s are made here too.'""",
    """'offer production, defence and the comforts that let a far colony grow. The map shows one moon for each planet: Umbriel '
          'stands for all the moons of Uranus, and Triton for those of Neptune. A city that reaches both a planet and its moon can '
          'build from both lists. Several of the trade goods in %s are made here too.'""")

# ---- trade goods
rep("""    s += ('[PARAGRAPH:2]' + B('Good to know') + '[NEWLINE][ICON_BULLET]A building that requires a good stops working if the supply '
          'is lost, so protect the city that makes it.[NEWLINE][ICON_BULLET]Each further copy of a terminal needs one more producer '
          'in your empire.[NEWLINE][ICON_BULLET]Like every space building, the producers cannot realistically be hurried with gold.')""",
    """    s += ('[PARAGRAPH:2]' + B('Good to know') + '[NEWLINE][ICON_BULLET]A building that requires a good stops working if the supply '
          'is lost, so protect the city that makes it.[NEWLINE][ICON_BULLET]A terminal needs power, and each further copy of a '
          'terminal needs one more producer in your empire (the largest maps ask for more).[NEWLINE][ICON_BULLET]The producers in '
          'space, like every space building, cannot realistically be hurried with gold.')""")

# ---- events
rep("""'the other. Each strikes a city that owns a particular kind of building, and each offers at least one answer that '
          'costs nothing.' % len(hazards))""",
    """'the other. Each strikes a city that owns a particular kind of building, and each offers at least one answer that '
          'needs no gold.' % len(hazards))""")

# ---- overview
rep("""'era to the Information era, each on a technology that had no wonder - or no building - of its own. Every wonder has a '""",
    """'era to the Information era, most of them on a technology that had no wonder of its own. Every wonder has a '""")
rep("""    s += ('[PARAGRAPH:2]' + B('Also in the pack') + '[NEWLINE][ICON_BULLET]Completion pictures for %d space wonders that had none.'""",
    """    s += ('[PARAGRAPH:2]' + B('Also in the pack') + '[NEWLINE][ICON_BULLET]Completion pictures for %d late-era wonders, most of '
          'them in space, that had none.'""")

# ---- hints
rep("""    'A World Wonder that has gone obsolete no longer counts toward a legacy set, so finish a set while its members are still in use.',""",
    """    'A legacy set asks only for members that are still in use: once a member goes obsolete for you, the set no longer requires it. Every set has one member that never goes obsolete.',""")
rep("""    'The pages Horizons 1 to Horizons 7 in the Civilopedia list every wonder, building, resource, event and ship of the Horizons pack.',""",
    """    'The pages Horizons 1 to Horizons 7 in the Civilopedia list every wonder, building, resource and ship of the Horizons pack, and describe its events.',""")
rep("""    'Uranus and Neptune have buildings of their own. A deep-space city can build them when the planet, or one of its moons, lies inside its borders.',""",
    """    'Uranus and Neptune have buildings of their own, and so do their moons. A deep-space city can build them when that planet or moon lies within its work radius.',""")
rep("""    'Space-age trade goods such as Water Ice and Deuterium are made by buildings, not found on the map. A terminal building on Earth can bring them down.',""",
    """    'Space-age trade goods such as Deuterium and Orbital Biologics are made by buildings, not found on the map. A terminal building on Earth can bring them down.',""")

open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('gen_xx.py patched')
