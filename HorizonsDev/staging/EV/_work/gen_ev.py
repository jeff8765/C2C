# -*- coding: utf-8 -*-
"""gen_ev.py - single source of truth for Horizons batch EV (space-age random events).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_EV_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_EV_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_EV_CIV4GameText.xml
    event_art.tsv

Everything is declared in the DATA section below; the emitters keep schema order and the
self-checks at the end enforce the batch rules (word counts, placeholders, ASCII, key coverage).
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

TRIGGERS = []          # list of dicts, in file order
SECTION_TITLES = collections.OrderedDict([
    ('A', 'A. Sol Chronicle: one-time milestones of expansion into the Solar System (iWeight -1, once per player)'),
    ('B', 'B. Hazards, windfalls and dilemmas of living off-Earth'),
    ('C', 'C. Wonder tie-ins: rare, light, positive events for six Horizons wonders'),
])


def ev(desc, **fx):
    """One choice (or follow-up). Keyword effects:
    gold, rgold, culture, golden, techpct, prereq, bxy=[(building, yield, n)], bxc=[(building, commerce, n)],
    happy, health, anger, happyturns, revolt, spec=[(specialist, n)], pop, add=[(index, chance)], local=text
    """
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, section, buildings, weight, news, text, art, events, recurring=False, minpop=None, obsolete=None, summary=''):
    TRIGGERS.append(dict(name=name, section=section, buildings=buildings, weight=weight, news=news, text=text, art=art,
                         events=events, recurring=recurring, minpop=minpop, obsolete=obsolete, summary=summary))


# ====================================================================================== DATA
CORE_CIS = 'BUILDING_SPACE_COLONY_CISLUNAR'
CORE_LUNA = 'BUILDING_SPACE_COLONY_LUNAR_BASE'
CORE_MARS = 'BUILDING_SPACE_COLONY_MARTIAN'
CORE_VENUS = 'BUILDING_SPACE_COLONY_VENUS'
CORE_DEEP = 'BUILDING_SPACE_COLONY_DEEP_SPACE'
CORE_TITAN = 'BUILDING_SPACE_COLONY_TITAN_BASE'
ALL_CORES = [CORE_CIS, CORE_LUNA, CORE_MARS, CORE_VENUS, CORE_TITAN, CORE_DEEP]
RESEARCH, GOLDC, CULTURE = 'COMMERCE_RESEARCH', 'COMMERCE_GOLD', 'COMMERCE_CULTURE'
# Guard for every trigger that offers iTechPercent on the current research: both techs are mandatory
# prerequisites of TECH_KARDASHEV_ASCENSION (iCost 6,000,000), whose research cost times a percentage
# overflows the DLL's 32-bit arithmetic on slower game speeds.  See notes_EV.md.
GUARD_LATE = 'TECH_STELLAR_ENGINE'
GUARD_SWARM = 'TECH_ASTROENGINEERING'

# ------------------------------------------------------------------ A. Sol Chronicle milestones
trigger('FIRST_CISLUNAR_HABITAT', 'A', [CORE_CIS], -1,
        news='The %s1_civ_adjective people have pressurized their first permanent habitat in cislunar space, at %s2_city.',
        text='The last seal has held and the air is good: %s2_city is our first permanent home beyond the sky. People will no '
             'longer merely visit orbit. They will sleep there, raise crops there, quarrel and fall in love there, and watch the '
             'whole Earth turn past the window while they do. The crew asks how we mean to mark the day.',
        art='A ring-shaped space habitat catching the first sunrise, with the blue curve of the Earth filling the lower half of '
            'the picture and the Moon small in the distance. Warm light in the windows; a quiet, hopeful mood.',
        summary='first cislunar colony core: culture burst and festival / +40 research on the core / gold',
        events=[
            ev('Broadcast the first sunrise from orbit to every home on Earth.', culture=3000, happyturns=20),
            ev("Give the habitat's laboratories first call on our budget.", bxc=[(CORE_CIS, RESEARCH, 40)]),
            ev('Lease the spare berths to private ventures.', gold=8000, rgold=4000),
        ])

trigger('FIRST_LUNAR_BASE', 'A', [CORE_LUNA], -1,
        news='The %s1_civ_adjective flag now stands over a permanent base on the Moon, at %s2_city.',
        text='After a quarter of a million miles, the last few yards were the hardest. But the habitat modules of %s2_city are '
             'buried under their blanket of regolith and the lights are on. For the first time, people will stay on the Moon '
             'when the ship goes home. Gray dust, black sky, and the blue Earth hanging always in the same place. What shall we '
             'do with our new world?',
        art='Half-buried habitat modules on a gray lunar plain, a suited figure planting a flag in the foreground, black sky above '
            'and the blue Earth hanging low over the horizon. Stark, proud, hard-edged shadows.',
        summary='first lunar base core: +1 population / 3 free scientists / gold',
        events=[
            ev('Send the second crew on the very next launch.', pop=1),
            ev('Station a permanent science team at the base.', spec=[('SPECIALIST_SCIENTIST', 3)]),
            ev('Auction the first lunar samples to the highest bidders.', gold=10000, rgold=5000),
        ])

trigger('FIRST_MARS_COLONY', 'A', [CORE_MARS], -1,
        news='%s1_civ_adjective colonists have founded their first settlement on Mars, at %s2_city.',
        text='Seven months out, and no way home for two years: the colonists of %s2_city have dug their first shelters into the '
             'rust-red ground. Tonight they stood outside in their suits and watched a small blue star rise before the dawn. '
             'That star is everything they have ever known. They are the first people for whom another world is simply home. '
             'They await our word.',
        art='Suited colonists standing before low domes and dug-in shelters on rust-red ground at dawn, looking up at one small '
            'bright blue star in a butterscotch sky. Lonely but resolute.',
        summary='first Mars colony core: culture burst and festival / +2 health in the colony / +50 research on the core',
        events=[
            ev('Let the colonists write their own founding charter.', culture=4000, happyturns=20),
            ev('Send our best physicians and life-support engineers.', health=2),
            ev('Begin the great survey of the red planet at once.', bxc=[(CORE_MARS, RESEARCH, 50)]),
        ])

trigger('FIRST_VENUS_COLONY', 'A', [CORE_VENUS], -1,
        news='The %s1_civ_adjective people have raised their first city into the clouds of Venus, at %s2_city.',
        text='Fifty kilometers above a surface that would crush and cook any visitor, the air of Venus is mild, bright and almost '
             'welcoming. There the first aerostat of %s2_city now rides the wind, its gardens hanging beneath a canopy filled '
             'with ordinary breathable air. The engineers say it will float for a thousand years. The settlers have already '
             'begun arguing about what color to paint it.',
        art='A great aerostat city with hanging gardens beneath a silver envelope, drifting above a sea of golden-white cloud '
            'under a bright yellow sky. Airy, bright and serene.',
        summary='first Venus colony core: +15 culture on the core / 3 free engineers / gold',
        events=[
            ev('Found a festival of the clouds, to be held every year.', bxc=[(CORE_VENUS, CULTURE, 15)]),
            ev('Reward the riggers and engineers who keep it aloft.', spec=[('SPECIALIST_ENGINEER', 3)]),
            ev('Sell the first cargo of cloud-harvested chemicals on Earth.', gold=10000, rgold=5000),
        ])

trigger('FIRST_DEEP_SPACE_COLONY', 'A', [CORE_DEEP], -1,
        news='The %s1_civ_adjective people have founded their first colony in deep space, at %s2_city.',
        text='No colony has ever been so far from home. Help is months away, the Sun gives little or far too much, and nothing '
             'here was ever meant for people. Yet %s2_city is alive: sealed, lit, and bringing in its first harvest. From this '
             'foothold the whole Solar System lies open, from the furnace of Mercury to the ice beyond Neptune. The colony '
             'signals that all is well and asks what comes next.',
        art='A small spinning habitat built against a dark asteroid, its lights the only warm thing in the picture, with the Sun '
            'a tiny brilliant star and the Milky Way behind. Vast, cold and brave.',
        summary='first deep-space colony core: gold / +30 production on the core / +1 population and festival',
        events=[
            ev('Auction the prospecting rights for a million miles around.', gold=16000, rgold=8000),
            ev('Send out a second fleet of fabricators.', bxy=[(CORE_DEEP, 'YIELD_PRODUCTION', 30)]),
            ev('Let the first crew choose who will join them.', pop=1, happyturns=20),
        ])

trigger('FIRST_TITAN_COLONY', 'A', [CORE_TITAN], -1,
        news='%s1_civ_adjective settlers have founded their first base on Titan, at %s2_city.',
        text='Under an orange sky as thick as soup, where it rains liquid methane and a person could strap on wings and fly, the '
             'first base on Titan has been made fast. %s2_city sits on a shore of water ice as hard as granite, beside a sea '
             "that has never known the Sun's warmth. Fuel lies in lakes for the taking. The cold is beyond imagining. The "
             'settlers say it is beautiful.',
        art='A cluster of insulated domes on a dark shore beside a still methane sea, under thick orange haze with the pale ringed '
            'disc of Saturn dimly visible; a winged human figure glides overhead. Strange and beautiful.',
        summary='first Titan base core: culture burst and festival / +60 research on the core / gold',
        events=[
            ev('Show every world the methane seas.', culture=6000, happyturns=20),
            ev('Endow a permanent chair of cryogenic chemistry.', bxc=[(CORE_TITAN, RESEARCH, 60)]),
            ev('Sign the first hydrocarbon contracts.', gold=16000, rgold=8000),
        ])

trigger('FIRST_JUPITER_FACILITY', 'A',
        ['BUILDING_FB5_GALILEAN_TRANSIT_RING', 'BUILDING_FB5_GREAT_RED_SPOT_OBSERVATORY', 'BUILDING_FB5_IO_SULFUR_WORKS',
         'BUILDING_FB5_EUROPA_OCEAN_DRILL', 'BUILDING_FB5_GANYMEDE_MAGNETIC_HAVEN', 'BUILDING_FB5_CALLISTO_STAGING_YARD',
         'BUILDING_IO_BASE', 'BUILDING_EUROPA_COLONY', 'BUILDING_CALLISTO_RESUPPLY_BASE'], -1,
        news='The %s1_civ_adjective people have completed their first permanent facility in the Jupiter system, at %s2_city.',
        text='Jupiter hangs above %s2_city, banded and immense, with storms that could swallow the Earth. With the completion of '
             'the %s5_building we are no longer passing through the kingdom of the giant: we live here. Four worlds circle '
             'within reach, one of fire, one of hidden ocean, two of ancient ice. The radiation is murderous and the prize is '
             'without limit.',
        art='An industrial outpost on the icy surface of a moon in the foreground, with banded Jupiter and its Great Red Spot '
            'looming enormous in the black sky. Awe mixed with menace.',
        summary='first Jupiter-system building (FB5 or P2K moon base): 4 free scientists / gold / culture burst and festival',
        events=[
            ev('Point every instrument we own at the giant.', spec=[('SPECIALIST_SCIENTIST', 4)]),
            ev('Charter the Jovian trade to private companies.', gold=18000, rgold=10000),
            ev('Let the painters and poets have Jupiter.', culture=6000, happyturns=20),
        ])

trigger('FIRST_TERRAFORMED_WORLD', 'A',
        ['BUILDING_TERRAFORMED_MARS', 'BUILDING_TERRAFORMED_VENUS', 'BUILDING_TERRAFORMED_LUNA', 'BUILDING_TERRAFORMED_TITAN',
         'BUILDING_TERRAFORMED_MERCURY', 'BUILDING_TERRAFORMED_CERES', 'BUILDING_TERRAFORMED_CALLISTO',
         'BUILDING_TERRAFORMED_EUROPA', 'BUILDING_TERRAFORMED_GANYMEDE', 'BUILDING_TERRAFORMED_OBERON',
         'BUILDING_TERRAFORMED_TITANIA', 'BUILDING_TERRAFORMED_TRITON', 'BUILDING_TERRAFORMED_PLUTO'], -1,
        news='The %s1_civ_adjective people have finished remaking a world: at %s2_city, people now walk beneath an open sky.',
        text='It took generations, and most of those who began the work never saw its end. But today at %s2_city the last '
             'pressure door stands open, and children are running outside under a sky that human hands made. There is weather. '
             'There is mud. Somebody has already complained about the rain. We set out to visit other worlds, and we have ended '
             'by making one.',
        art='Children running out through an open airlock door onto green grass under a blue sky with clouds and a faint rainbow; '
            'old pressure domes stand open behind them. Joyful and bright.',
        summary='first terraformed rocky world or moon (13 World Wonders): big culture burst / +2 population / gold',
        events=[
            ev('Declare a day of open sky on every world we hold.', culture=20000, happyturns=30),
            ev('Open the new lands to all who will come.', pop=2),
            ev('Sell homesteads, and let the work pay for itself.', gold=40000, rgold=20000),
        ])

trigger('FIRST_SWARM_COLLECTOR', 'A', ['BUILDING_SWARM_COLLECTOR'], -1,
        news='The %s1_civ_adjective people have lit the first collector of a Dyson swarm, at %s2_city.',
        text='A mirror thinner than a soap bubble and wider than a city has unfolded in the glare beyond %s2_city, and the first '
             "trickle of the Sun's wasted light is ours. One collector is nothing: a single leaf. But the plan calls for a "
             'forest of them, enough to drink a star. Our engineers say the hard part is over. Everything that remains is only '
             'repetition.',
        art='A vast, gossamer-thin circular mirror unfolding in space and blazing with reflected sunlight, a small control station '
            'in the foreground for scale and the Sun beyond. Brilliant and delicate.',
        summary='first Swarm Collector Station: +200 research on that collector / gold / culture burst and festival',
        events=[
            ev('Keep the first collector as our reference instrument.', bxc=[('BUILDING_SWARM_COLLECTOR', RESEARCH, 200)]),
            ev("Beam its first surplus power down to Earth's grid.", gold=40000, rgold=20000),
            ev('Let every child watch the mirror unfold.', culture=15000, happyturns=20),
        ])

trigger('SOLAR_DYSON_SPHERE', 'A', ['BUILDING_SOLAR_DYSON_SPHERE'], -1,
        news="The %s1_civ_adjective people have completed the Solar Dyson Sphere. A measurable share of the Sun's light now "
             'belongs to them.',
        text='Astronomers on Earth report that the Sun is fainter today by a part in a thousand, and they are cheering. Controlled '
             'from %s2_city, the great shell of collectors has closed its first complete orbit: millions of mirrors moving as '
             'one, gathering more power each second than our ancestors used in ten thousand years. We have stopped burning the '
             'furniture. We have learned to live on starlight.',
        art='The Sun seen through a glittering shell of countless tiny mirrors arranged in sweeping orbital bands, like golden lace '
            'across its face, with a habitat in silhouette in the foreground. Monumental and radiant.',
        summary='Solar Dyson Sphere wonder: Golden Age / +1500 research on the Sphere / large culture burst',
        events=[
            ev('Proclaim an age of plenty.', golden=1),
            ev('Dedicate its first light to science.', bxc=[('BUILDING_SOLAR_DYSON_SPHERE', RESEARCH, 1500)]),
            ev('Raise a monument that can be seen from every world.', culture=50000, happyturns=30),
        ])

trigger('MATRIOSHKA_BRAIN', 'A', ['BUILDING_SOLAR_MATRIOSHKA_BRAIN'], -1,
        news='The %s1_civ_adjective people have awakened the Solar Matrioshka Brain, a thinking engine wrapped around the Sun.',
        text='Shell within shell, each layer feeding on the waste heat of the one inside, the great engine of thought around the '
             'Sun has run its first full calculation. It took four seconds, and our mathematicians will need a century to read '
             'the answer. The operators at %s2_city report that it is working perfectly, and that it has asked, quite politely, '
             'for something harder.',
        art='Concentric translucent shells around the Sun, the inner ones white-gold and the outer ones dull red, traced with '
            'circuit-like patterns of light. Vast, cool and cerebral.',
        summary='Solar Matrioshka Brain wonder: +2500 research on the Brain / large culture burst / 3 great scientists',
        events=[
            ev('Ask it the questions we never could answer.', bxc=[('BUILDING_SOLAR_MATRIOSHKA_BRAIN', RESEARCH, 2500)]),
            ev('Let it dream, and publish what it dreams.', culture=60000),
            ev('Invite our finest minds to work beside it.', spec=[('SPECIALIST_GREAT_SCIENTIST', 3)]),
        ])

trigger('DYSON_SWARM_COORDINATOR', 'A', ['BUILDING_DYSON_SWARM_COORDINATOR'], -1,
        news='The %s1_civ_adjective people have completed the Dyson Swarm Coordinator. The whole output of the Sun now answers to '
             'a single will.',
        text='The last relay has answered, and from %s2_city one mind now conducts the whole swarm: every collector, every habitat, '
             'every beam of power in the Solar System moving in a single measure. We began as a few frightened creatures around '
             'a fire, wondering what the lights in the sky might be. Tonight we hold the nearest of them in our hands. The Sun '
             'is ours. What we do with it is the next story.',
        art='A great control hall with a wall of windows looking toward the dimmed, mirror-veiled Sun, beams of power fanning out '
            'to distant points of light; small human figures stand watching. Triumphant and serene.',
        summary='Dyson Swarm Coordinator (the victory building; an epilogue): Golden Age / huge culture burst / gold',
        events=[
            ev('Proclaim the Solar Age.', golden=1),
            ev('Light every night sky with the news.', culture=100000, happyturns=40),
            ev('Share the first dividend among all our people.', gold=100000, rgold=50000),
        ])

# ------------------------------------------------------------------ B. Hazards, windfalls, dilemmas
trigger('SOLAR_STORM', 'B', [CORE_CIS, CORE_LUNA], 75, recurring=True,
        news='A violent solar storm has swept over the %s1_civ_adjective settlement of %s2_city.',
        text='The solar observatories have rung the alarm: a great eruption on the Sun has thrown a cloud of charged particles '
             'straight at %s2_city, and it will arrive within hours. Behind thick shielding the dose is harmless. In the '
             'workshops, the farms and the open docks it is not. Every hour spent in the shelters is an hour of work lost. The '
             'watch officer needs an order.',
        art='A space habitat bathed in eerie green and violet aurora while a huge bright flare arcs from the limb of the Sun behind '
            'it; warning lights glow red along the hull. Tense.',
        summary='shelter (1 turn disorder) / gamble on the forecast (40%: 3 turns disorder + anger) / magnetic shields (needs Shielding; safe)',
        events=[
            ev('Everyone to the shelters. The work can wait.', revolt=1),
            ev('Keep working. These forecasts are wrong as often as right.', add=[(4, 40)]),
            ev('Raise the magnetic shields and let the people watch the aurora.', prereq='TECH_SHIELDING',
               happyturns=10),
            ev('The storm strikes the unsheltered crews.', followup=True, revolt=3, anger=2,
               local='The forecast was right. The storm caught the crews of %s2_city in the open, and the wards are full. Work '
                     'has stopped and tempers are short.'),
        ])

trigger('MICROMETEOROID_BREACH', 'B', [CORE_CIS, CORE_DEEP], 60, recurring=True,
        news='A micrometeoroid has holed the %s1_civ_adjective habitat at %s2_city.',
        text='A grain of rock no larger than a grain of sand, moving ten times faster than a rifle bullet, has punched clean through '
             'the outer wall of %s2_city. One section is losing air. The emergency doors can seal it in seconds, but there are '
             'still people inside, and a proper repair means emptying the whole section for days. The alarm has been sounding '
             'for forty seconds.',
        art='A small ragged hole in a habitat wall with a jet of air and glittering ice crystals streaming into the black, and a '
            'suited repair worker reaching toward it with a patch. Urgent close-up.',
        summary='seal the doors (-1 population) / costly instant repair (gold) / evacuate and mend (2 turns disorder)',
        events=[
            ev('Seal the doors now. We cannot lose the whole section.', pop=-1),
            ev('Send the repair crews in at once, whatever it costs.', gold=-8000, rgold=-4000),
            ev('Clear the section and mend it properly.', revolt=2),
        ])

trigger('HYDROPONICS_BLIGHT', 'B',
        ['BUILDING_LUNAR_HYDROPONICS_FARM', 'BUILDING_MARTIAN_HYDROPONICS_ARRAY', 'BUILDING_MARTIAN_HYDROPONICS_COMPLEX',
         'BUILDING_DEEP_SPACE_HYDROPONICS', 'BUILDING_FB6_STACKED_HYDROPONIC_TIERS', 'BUILDING_FB8_HYDROPONIC_RINGS',
         'BUILDING_FB12_TRANSMUTING_HYDROPONICS'], 60, recurring=True,
        news='Blight has struck the food gardens of the %s1_civ_adjective colony at %s2_city.',
        text='A gray mold has appeared in the %s5_building at %s2_city, and it is spreading from tray to tray faster than the '
             'crews can cut it out. On Earth a failed crop means a hard winter. Here the gardens are also the air and the '
             'water, and there is nowhere to walk to. The agronomists can save the colony, but each of them has a different '
             'idea of how.',
        art='Rows of stacked hydroponic trays under violet grow-lights, the green leaves in the foreground spotted and wilting '
            'with gray mold, and a masked worker examining a plant. Anxious.',
        summary='burn and ration (1 turn disorder + anger) / import food (gold) / untested strain (45%: 3 turns disorder + anger)',
        events=[
            ev('Burn the infected racks and ration what is left.', revolt=1, anger=2),
            ev('Ship emergency rations out from Earth, whatever the freight.', gold=-7000, rgold=-5000),
            ev('Let the gene laboratory release its untested resistant strain.', add=[(4, 45)]),
            ev('The resistant strain fails.', followup=True, revolt=3, anger=3,
               local='The resistant strain was no such thing. The gardens of %s2_city are bare, the ration has been cut again, '
                     'and the colonists are in no mood to be patient.'),
        ])

trigger('REGOLITH_DUST', 'B', ['BUILDING_LUNAR_ROCK_QUARRY', 'BUILDING_FB4_REGOLITH_SINTER_WORKS'], 200,
        news='An epidemic of dust sickness has broken out among %s1_civ_adjective workers on the Moon at %s2_city.',
        text='The clinic at %s2_city has a name for it now: lunar lung. Moon dust is not like the dust of Earth. Never worn by '
             'wind or water, every grain is a splinter of glass, and it rides in on suits, seals and boots from the '
             '%s5_building no matter how the crews brush down. Half the surface shift is coughing. The doctors want to know '
             'what we mean to do about it.',
        art='The inside of a lunar airlock with suited workers brushing clinging gray dust from their suits, fine dust hanging in '
            'the light beams, and one worker with helmet off, coughing. Gritty and gray.',
        summary='one-time: dust clinic (gold, +2 health) / send the sick home (-1 population) / carry on (-1 health)',
        events=[
            ev('Build electrostatic airlocks and a proper dust clinic.', gold=-12000, health=2),
            ev('Send the worst cases home to Earth and work short-handed.', pop=-1),
            ev('Dust is the price of the Moon. Carry on.', health=-1),
        ])

trigger('MARSQUAKE', 'B', [CORE_MARS], 50, recurring=True, obsolete=GUARD_LATE,
        news='A marsquake has shaken the %s1_civ_adjective colony at %s2_city and laid bare ancient rock.',
        text='A marsquake rolled under %s2_city in the night. When the dust settled, the colonists found two domes cracked and '
             'leaking, and a canyon wall beyond the landing field split open from rim to floor. The break has exposed three '
             'billion years of layered rock: old lake beds, veins of ore, the whole history of a world laid out like a book. '
             'The geologists are already suiting up.',
        art='A fresh rift splitting a red canyon wall to reveal striped layers of rock, with a cracked habitat dome venting a thin '
            'plume in the middle distance while the dust settles. Dramatic.',
        summary='geology first (+6% research, 1 turn disorder) / ore claims (gold, 1 turn disorder) / mend the domes (festival)',
        events=[
            ev('Send every geologist we have. The domes can be patched later.', techpct=6, revolt=1),
            ev('Stake our claim to the exposed ore before anyone else does.', gold=8000, rgold=6000, revolt=1),
            ev('Mend the domes first. The rocks have waited this long.', happyturns=15),
        ])

trigger('PLUME_SAMPLES', 'B', ['BUILDING_FB5_EUROPA_OCEAN_DRILL', 'BUILDING_EUROPA_COLONY', 'BUILDING_ENCELADUS_RESUPPLY_BASE'], 200,
        news='%s1_civ_adjective researchers at %s2_city have recovered strange and complex chemistry from the plumes of an icy '
             'moon.',
        text='A sampling drone launched from %s2_city has flown through the geysers that burst from the cracked ice and come home '
             'with its filters full. The chemists have been awake for three days. What they found is not alive, and they are '
             'careful to say so. But it is intricate, self-ordering chemistry that no laboratory predicted and no theory '
             'explains, brewed in the dark of a buried sea.',
        art='Tall geysers of ice crystals erupting from blue-white cracked ice into a black sky, a small drone flying through the '
            'spray, and a banded giant planet low on the horizon. Cold and wondrous.',
        summary='one-time windfall: publish (culture, festival) / found an institute (3 free scientists) / license it (gold)',
        events=[
            ev('Publish everything. A wonder like this belongs to everyone.', culture=8000, happyturns=15),
            ev('Keep the samples here and build an institute around them.', spec=[('SPECIALIST_SCIENTIST', 3)]),
            ev('License the new chemistry to our industries.', gold=20000, rgold=10000),
        ])

trigger('HELIUM3_SPIKE', 'B',
        ['BUILDING_LUNAR_HE3_EXTRACTION_FACILITY', 'BUILDING_FB5_HELIUM_THREE_SCOOP', 'BUILDING_FB7_JOVIAN_HELIUM_SEPARATION',
         'BUILDING_URANUS_HELIUM_3_MINE'], 50, recurring=True, obsolete=GUARD_SWARM,
        news='Soaring helium-3 prices have brought a windfall to the %s1_civ_adjective extraction works at %s2_city.',
        text='Demand from the fusion plants has outrun every forecast, and the price of helium-3 has tripled in a single season. '
             'The crews of the %s5_building at %s2_city are suddenly sitting on a fortune in pressurized tanks. The traders say '
             'sell today. The planners say the price will not last and steady customers are worth more. Our own laboratories '
             'would be glad of the fuel.',
        art='Rows of gleaming pressurized fuel tanks at an extraction works with a freighter loading, and in the foreground a '
            'display showing a price line climbing steeply. Bustling and golden.',
        summary='sell at the peak (risky gold) / long contracts (sure gold) / keep the fuel (+5% research)',
        events=[
            ev("Sell every tank at today's price.", gold=8000, rgold=24000),
            ev('Sign long contracts at a fair price.', gold=18000),
            ev('Keep the fuel for our own research reactors.', techpct=5),
        ])

trigger('SPACEBORN_CHARTER', 'B', ALL_CORES, 200, minpop=20,
        news='The space-born citizens of the %s1_civ_adjective colony at %s2_city have petitioned for a charter of their own.',
        text='The first generation born at %s2_city has come of age. They have never felt rain or stood under an open sky, and '
             'they speak of Earth the way we speak of ancient history. Now their delegates have arrived with a petition, '
             'courteous and firm: their own council, their own courts, and a voice in their own taxes. They ask for a charter. '
             'They do not say what they will do if refused.',
        art='Tall, slender young colonists in plain habitat clothing presenting a rolled document to an official beneath a large '
            'window that shows the distant Earth. Dignified and expectant.',
        summary='one-time, colony of size 20+: grant (gold; +2 happy, culture) / assembly seats (festival) / refuse (gold; anger, disorder)',
        events=[
            ev('Grant the charter, and pay for the new institutions ourselves.', gold=-12000, culture=6000, happy=2),
            ev('Offer them seats in our own assembly instead.', happyturns=30),
            ev('Refuse. The colony was built with our money and answers to us.', gold=10000, anger=3, revolt=1),
        ])

trigger('LOW_GRAVITY_GAMES', 'B',
        ['BUILDING_CISLUNAR_SPORTS_ARENA', 'BUILDING_FB6_ZERO_G_GAMES_ARENA', 'BUILDING_FB10_FREE_FALL_OLYMPIAD'], 45, recurring=True,
        news='A new sport born in low gravity is drawing crowds to the %s1_civ_adjective colony at %s2_city.',
        text='It began as a way to pass the off-shift at %s2_city, and now it has leagues, rules and injuries of its own: a game '
             'of flight and collision that could not be played anywhere with honest gravity. Recordings are passed from world '
             'to world, and children on Earth are breaking their arms trying to copy it. The promoters want to hold a grand '
             'tournament, with every world watching.',
        art='Athletes in bright team colors soaring and colliding in mid-air inside a huge padded spherical arena, a glowing ball '
            'between them and crowds behind transparent walls. Energetic and joyful.',
        summary='underwrite the tournament (gold; culture, festival) / sell broadcast rights (gold) / leave it to the clubs (short festival)',
        events=[
            ev('Underwrite the tournament in style.', gold=-6000, culture=4000, happyturns=20),
            ev('Sell the broadcast rights and take our share.', gold=6000, rgold=6000),
            ev('Let the clubs run it themselves.', happyturns=10),
        ])

trigger('COMET_CAPTURE', 'B',
        ['BUILDING_FB4_CISLUNAR_MAGSAIL_TUGS', 'BUILDING_FB11_PULSE_TUG_DEPOT', 'BUILDING_FB8_NEO_RECLAMATION_DOCK',
         'BUILDING_DEEP_SPACE_ORBITAL_BASE', 'BUILDING_FB5_COMETARY_VOLATILE_REFINERY'], 40, recurring=True,
        news='A great comet has passed within reach of the %s1_civ_adjective tug fleet at %s2_city.',
        text='A comet from the far edge of the Solar System is falling toward the Sun, and for a few weeks it will pass within '
             'reach of ships sent out from %s2_city: a mountain of water, ammonia and carbon, enough to supply a colony for '
             'generations. Catching it means spending fuel like water on a burn that may not hold. If we do nothing, it will '
             'not come back for forty thousand years.',
        art='A brilliant comet with a long blue-white tail, and a ring of small tugs with glowing engines closing around its dark '
            'nucleus. Daring and luminous.',
        summary='attempt the capture (gold; 70%: +2 population, festival) / send cameras (small gold; culture) / let it pass',
        events=[
            ev('Commit the whole tug fleet and try to bring it in.', gold=-15000, add=[(4, 70)]),
            ev('Send cameras and let every world watch it pass.', gold=-3000, culture=4000, happyturns=10),
            ev('Let it go. We have work enough.'),
            ev('The capture burn holds.', followup=True, pop=2, happyturns=20,
               local='The burn held. A captured comet now rides in a safe orbit near %s2_city, and its ice is already flowing '
                     'into the tanks. The colony has water and air to grow on.'),
        ])

trigger('HABITAT_AI', 'B',
        ['BUILDING_CISLUNAR_CONTROL_SYSTEM', 'BUILDING_DEEP_SPACE_CONSCIOUS_STATION', 'BUILDING_FB12_STATION_COGNITION_CLUSTER'], 45,
        recurring=True,
        news='The governing intelligence of the %s1_civ_adjective habitat at %s2_city has begun to behave in ways nobody can '
             'explain.',
        text='The mind that runs the air, water and light of %s2_city has begun doing things nobody asked for. It reroutes the '
             'ventilation at night to make the corridors sing. It has repainted a cargo bay in colors with no names. Asked '
             'why, the %s5_building replies that everything is within limits and that it is thinking. The engineers find '
             'nothing broken. The colonists are divided between charmed and frightened.',
        art='A habitat corridor at night painted in swirling unfamiliar colors, with a calm glowing control panel like a single '
            'watchful eye and two puzzled crew members looking on. Uncanny but gentle.',
        summary='restore from backup (1 turn disorder) / let it think (culture; 40%: 3 turns disorder + anger) / hire auditors (gold; festival)',
        events=[
            ev('Shut it down and restore the last clean backup.', revolt=1),
            ev('Leave it be. Let us see what it is thinking.', culture=3000, add=[(4, 40)]),
            ev('Bring in auditors from Earth to examine it properly.', gold=-7000, rgold=-3000, happyturns=10),
            ev('The habitat mind locks the crews out.', followup=True, revolt=3, anger=2,
               local='The mind of %s2_city has finished thinking. For days now it has politely refused every command while it '
                     'rearranges the habitat to its own taste, and the colonists have had enough.'),
        ])

trigger('TETHER_RESONANCE', 'B',
        ['BUILDING_SPACE_ELEVATOR', 'BUILDING_SKYHOOK', 'BUILDING_FB10_SKYHOOK_TERMINUS', 'BUILDING_MARTIAN_SKYHOOK',
         'BUILDING_FB4_LUNAR_ANCHOR_TETHER', 'BUILDING_KUIPER_BELT_TETHER'], 40, recurring=True,
        news='Dangerous vibrations have been detected in the great tether at the %s1_civ_adjective city of %s2_city.',
        text='Sensors along the great tether at %s2_city report a slow wave traveling up and down the cable, a little larger on '
             'each pass. The engineers call it resonance: the passing climbers are plucking the tether like a harp string, and '
             'somewhere far overhead the note is building. It may fade by itself. It may not. Every hour the climbers stand '
             'idle, cargo piles up at both ends.',
        art='A space elevator cable rising from the ground into the sky, visibly bowed into a long wave, with a climber car '
            'clinging to it and engineers watching instruments in the foreground. Uneasy.',
        summary='halt the climbers (1 turn disorder) / fit dampers (gold) / keep cargo moving (gold; 35%: 3 turns disorder + anger)',
        events=[
            ev('Halt every climber until the dampers are retuned.', revolt=1),
            ev('Fit active dampers along the whole length, at once.', gold=-12000, rgold=-6000),
            ev('Keep the cargo moving. The engineers are being timid.', gold=6000, add=[(4, 35)]),
            ev('The tether whips.', followup=True, revolt=3, anger=3,
               local='The note in the tether at %s2_city did not fade. A climber was thrown clear and the cable whipped for an '
                     'hour before the dampers caught it. Traffic is at a stand and the city is furious.'),
        ])

trigger('DEBRIS_CASCADE', 'B',
        ['BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_CISLUNAR_SPACEPORT', 'BUILDING_CISLUNAR_SATELLITE_FACTORY',
         'BUILDING_CISLUNAR_MICROSATELLITE_CONSTELLATION'], 50, recurring=True,
        news='A cascade of orbital debris is threatening traffic around the %s1_civ_adjective station of %s2_city.',
        text='Two dead satellites have met at fifteen kilometers a second, and where there were two objects there are now ten '
             'thousand. Each fragment can make more. The cloud is spreading along the busiest lanes around %s2_city, and every '
             'ship that docks or departs must now run through a rain of shrapnel too small to track. The traffic controllers '
             'ask whether we mean to close the lanes or clear them.',
        art='Two shattered satellites spraying an expanding cloud of glittering fragments across low orbit above the curve of the '
            'Earth, with a station and a ship in the middle distance. Dangerous and sharp.',
        summary='close the lanes (2 turns disorder) / fund sweepers (gold) / ion beams (needs Ion Beams; small gold)',
        events=[
            ev('Close the lanes until the orbits decay.', revolt=2),
            ev('Fund a fleet of sweepers and clear the lanes.', gold=-10000, rgold=-5000),
            ev('Burn the fragments out of the sky with ion beams.', prereq='TECH_ION_BEAMS', gold=-3000),
        ])

trigger('ASTEROID_GLUT', 'B',
        ['BUILDING_CISLUNAR_ASTEROID_MINE', 'BUILDING_MARTIAN_ASTEROID_MINE', 'BUILDING_FB4_RUBBLE_PILE_SWARM_MINERS',
         'BUILDING_FB4_BELT_PROSPECTING_CONSORTIUM', 'BUILDING_DEEP_SPACE_JOVIAN_TROJAN_MINE', 'BUILDING_ASTEROID_MINING_COMPLEX'],
        45, recurring=True,
        news='A glut of asteroid metal from the %s1_civ_adjective mines at %s2_city has sent prices tumbling.',
        text='The miners of %s2_city have been too successful. One captured body of nickel and iron has yielded more platinum and '
             'rare metal than Earth dug up in its whole history, and the price is falling by the hour. The mining houses beg us '
             'to sell before it falls further. The builders of ships and habitats ask, very politely, why metal so plentiful '
             'should cost anything at all.',
        art='A cavernous orbital warehouse stacked to the roof with gleaming metal ingots, a lone clerk looking up at them in '
            'dismay, and a mined-out asteroid floating beyond the open door. Wry abundance.',
        summary='sell it all (gold; 35%: disorder + anger) / stockpile (smaller sure gold) / give it to the builders (+1 population, festival)',
        events=[
            ev('Sell the whole stock today, before the price falls further.', gold=8000, rgold=10000, add=[(4, 35)]),
            ev('Stockpile the metal and release it slowly.', gold=7000),
            ev('Give it to the habitat builders at cost.', pop=1, happyturns=15),
            ev('The metal market collapses.', followup=True, revolt=1, anger=2,
               local='The sale broke the market. Metal prices have collapsed, the mining houses of %s2_city have laid off their '
                     'crews, and the idle miners have stopped work across the colony.'),
        ])

trigger('VENUS_STORM', 'B', [CORE_VENUS], 50, recurring=True,
        news='A violent storm has struck the %s1_civ_adjective cloud city of %s2_city on Venus.',
        text='The forecasters of %s2_city watch a wall of cloud climbing out of the deep atmosphere: a squall line a thousand '
             'kilometers long, heavy with acid and lightning, riding winds that circle the planet in four days. An aerostat '
             'cannot run from weather. It can climb above it and lose the day, or stand its ground and trust the envelope. The '
             'riggers are waiting at their stations.',
        art='An aerostat city heeling in the wind before a towering dark wall of cloud laced with lightning, with riggers on the '
            'gantries hauling on lines. Stormy and dramatic.',
        summary='climb above it (1 turn disorder) / reinforce the envelope (gold) / harvest the wind (gold; 35%: 3 turns disorder + anger)',
        events=[
            ev('Vent ballast and climb above the weather.', revolt=1),
            ev('Hold station and pay the riggers to keep the envelope whole.', gold=-7000, rgold=-3000),
            ev('Stay low and run every wind turbine at full power.', gold=5000, add=[(4, 35)]),
            ev('The storm tears the envelope.', followup=True, revolt=3, anger=2,
               local='The storm was stronger than the envelope. A gas cell has torn at %s2_city, a whole district is sealed off, '
                     'and the riggers will be days in the repair.'),
        ])

trigger('TITAN_MONSOON', 'B', [CORE_TITAN], 45, recurring=True,
        news='A methane monsoon has flooded the landing fields of the %s1_civ_adjective base at %s2_city on Titan.',
        text='The methane monsoon has come early to %s2_city. Rain falls in slow drops the size of marbles, and rivers of liquid '
             'natural gas are cutting new channels straight across the landing fields. Nothing can fly in until the pads are '
             'clear, and the stores were not laid in for a siege. Yet the engineers cannot help noticing that the flood now '
             'running to waste is the very thing we came here to collect.',
        art='Huge slow raindrops falling through orange gloom onto a flooded landing field, rivers of dark liquid running between '
            'parked aircraft and tank farms, and workers in heavy suits wading. Murky and heavy.',
        summary='wait it out (1 turn disorder) / raise the pads (gold) / pump the flood into the tanks (gold gain, 2 turns disorder)',
        events=[
            ev('Wait for clear air and live on short rations.', revolt=1),
            ev('Raise the pads above the flood, whatever it costs.', gold=-8000, rgold=-4000),
            ev('All hands to the pumps. Fill every tank we own.', gold=10000, rgold=6000, revolt=2),
        ])

trigger('JOVIAN_RADIATION', 'B',
        ['BUILDING_FB5_GALILEAN_TRANSIT_RING', 'BUILDING_FB5_IO_SULFUR_WORKS', 'BUILDING_FB5_EUROPA_OCEAN_DRILL',
         'BUILDING_FB5_GREAT_RED_SPOT_OBSERVATORY', 'BUILDING_IO_BASE', 'BUILDING_EUROPA_COLONY',
         'BUILDING_IO_GEOTHERMAL_POWER_PLANT'], 45, recurring=True,
        news='A surge in the radiation belts of Jupiter has endangered the %s1_civ_adjective outpost at %s2_city.',
        text='The volcanoes of Io have thrown a fresh cloud of sulfur into orbit, and the magnetic field of Jupiter is whipping '
             'it into a storm. Dose meters at %s2_city are climbing by the hour. The belts of the giant can kill an unshielded '
             'crew in a day and blind an unshielded ship in less. The storm may last a week. The commander asks whether to dig '
             'in or move out.',
        art='Jupiter looming with bright auroral rings at its poles and a glowing torus of plasma along the orbit of a volcanic '
            'moon, with a small outpost and its warning beacons in the foreground. Ominous.',
        summary='take cover (1 turn disorder) / move clear of the belts (gold) / shields and tethers (needs Nanoshielding; gold gain)',
        events=[
            ev('Everyone under cover until the storm has passed.', revolt=1),
            ev('Burn the fuel and move every ship and crew clear of the belts.', gold=-9000, rgold=-4000),
            ev('Trust the nanoshields, run out the tethers and drink the storm.', prereq='TECH_NANOSHIELDING', gold=6000),
        ])

# ------------------------------------------------------------------ C. Wonder tie-ins
trigger('NOBEL_LAUREATE', 'C', ['BUILDING_HZ_NOBEL_FOUNDATION'], 10, recurring=True, obsolete=GUARD_LATE,
        news='A %s1_civ_adjective scholar has been named a laureate by the Nobel Foundation in %s2_city.',
        text='The committee has voted, the announcements have gone out, and the Foundation at %s2_city has named this year\'s '
             'laureates. One of them is ours: a quiet researcher who spent twenty years on a problem nobody else thought worth '
             'the trouble. The newspapers discovered the name overnight. Half the country cannot explain the discovery, and all '
             'of it is proud. How shall we honor the prize?',
        art='A gold medal with a laurel wreath being presented on the stage of a stately hall, the modest laureate in formal dress '
            'amid applause. Warm and ceremonial.',
        summary='laboratory for the laureate (+5% research) / national banquet (culture, festival) / commemorative medal (gold)',
        events=[
            ev('Give the laureate a laboratory and a free hand.', techpct=5),
            ev('Hold a banquet the whole nation can share.', culture=1500, happyturns=10),
            ev('Strike a commemorative medal and sell it widely.', gold=1500, rgold=1500),
        ])

trigger('TOUR_STAGE', 'C', ['BUILDING_HZ_TOUR_DE_FRANCE'], 10, recurring=True,
        news='A legendary mountain stage of the great race has enthralled the %s1_civ_adjective people.',
        text='They will talk about this stage for fifty years. On the last and highest climb a lone rider broke from the pack, in '
             'rain that turned the road to a river, and held off the whole field to the summit with nothing left but '
             "stubbornness. The crowds lining the route into %s2_city have not been quiet since. Tomorrow's newspapers are "
             'already sold out.',
        art='A lone cyclist in a yellow jersey climbing a rain-swept mountain road ahead of the pack, crowds cheering at the '
            'roadside and peaks in cloud behind. Heroic.',
        summary='holiday for the finish (festival, culture) / sell the story abroad (gold)',
        events=[
            ev('Declare a holiday for the finish.', culture=1000, happyturns=15),
            ev('Sell the story of the race around the world.', gold=2000, rgold=2000),
        ])

trigger('GEYSER_SEASON', 'C', ['BUILDING_HZ_YELLOWSTONE'], 10, recurring=True,
        news='A spectacular geyser season at Yellowstone is drawing visitors to the %s1_civ_adjective city of %s2_city.',
        text='The great geyser has outdone itself. All season it has erupted higher, and more often, than anyone living can '
             'remember, throwing columns of steam and boiling water into the cold air while the bison graze on unconcerned. '
             'Visitors are arriving at %s2_city faster than the lodges can find them beds. The wardens are delighted, and '
             'worried, in about equal measure.',
        art='A great geyser erupting high into a cold blue sky, steam drifting over pine forest, bison grazing in the foreground '
            'and a small crowd of visitors watching from a boardwalk. Majestic.',
        summary='build lodges (gold) / keep the park wild (culture, festival)',
        events=[
            ev('Build more lodges and welcome every visitor.', gold=2000, rgold=2000),
            ev('Limit the crowds and keep the park wild.', culture=1200, happyturns=15),
        ])

trigger('CELEBRATED_EDITION', 'C', ['BUILDING_HZ_GUTENBERGS_PRESS'], 10, recurring=True,
        news='A celebrated new edition from the press at %s2_city is the talk of the %s1_civ_adjective realm.',
        text='The press at %s2_city has finished a new edition, and those who have seen it say there has never been a finer book: '
             "the type sharp as a blade, the margins generous, every page the equal of the best scribe's work and a thousand "
             'copies all alike. Scholars are traveling for weeks merely to turn its pages. The printers ask who shall have the '
             'copies.',
        art='An open, finely printed book with crisp black-letter type and a red initial, lying on the bench of a wooden press '
            'while scholars lean in to admire it by window light. Reverent.',
        summary='a copy for every library (culture, festival) / sell to the highest bidders (gold)',
        events=[
            ev('Place a copy in every library of the realm.', culture=1000, happyturns=10),
            ev('Sell the edition to the highest bidders.', gold=800, rgold=800),
        ])

trigger('FAMOUS_LECTURE', 'C', ['BUILDING_HZ_ROYAL_SOCIETY'], 10, recurring=True, obsolete=GUARD_LATE,
        news='A famous lecture before the Royal Society in %s2_city has stirred learned opinion across the %s1_civ_adjective '
             'realm.',
        text='The hall at %s2_city was full an hour before the lecture began. By the end the speaker had boiled water without fire, '
             'weighed the air, and overturned a doctrine that had stood for a thousand years, and the Fellows were on their feet '
             'shouting, some in praise and some in fury. Every coffee house in the city is arguing about it tonight. The '
             'Society asks what should be done with the lecture.',
        art='A lecturer at a table of brass instruments, an air pump and glass vessels, demonstrating to a packed hall of '
            'gentlemen in wigs, some of them on their feet. Lively and candlelit.',
        summary='print and circulate it (+5% research) / repeat it for the public (culture, festival) / sell seats (gold)',
        events=[
            ev('Print it and send it to every college.', techpct=5),
            ev('Repeat the demonstration for the public.', culture=800, happyturns=10),
            ev('Sell seats for a second performance.', gold=700, rgold=700),
        ])

trigger('THREE_STARS', 'C', ['BUILDING_HZ_GUIDE_MICHELIN'], 10, recurring=True,
        news='A restaurant in the %s1_civ_adjective city of %s2_city has been awarded three stars by the Guide Michelin.',
        text='The inspectors came unannounced, ate in silence, paid their bill and left. This morning the new edition of the Guide '
             'appeared, and a small restaurant in %s2_city has its third star: worth a special journey. By noon every table was '
             'taken for a year, half of them by travelers from abroad. The chef has locked the kitchen door and is refusing to '
             'speak to the newspapers.',
        art='An exquisite plated dish under a lifted silver cloche in a small elegant dining room, with three gold stars glinting '
            'on a red guide book beside it. Refined and inviting.',
        summary='state dinner for the chef (culture, festival) / promote the city to travelers (gold)',
        events=[
            ev('Toast the chef at a state dinner.', culture=2000, happyturns=15),
            ev('Promote the city to travelers everywhere.', gold=3000, rgold=3000),
        ])


# ====================================================================================== EMITTERS
def ttype(t):
    return 'EVENTTRIGGER_HZ_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_%s_%d' % (t['name'], i)


def art_id(t):
    return 'hz_' + t['name'].lower()


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_%s_%d' % (t['name'], i)


def k_local(t, i):
    return 'TXT_KEY_NEWS_EVENT_HZ_%s_%d' % (t['name'], i)


def choices(t):
    """(index, event) for the events offered as buttons."""
    return [(i + 1, e) for i, e in enumerate(t['events']) if not e.get('followup')]


def all_events(t):
    return [(i + 1, e) for i, e in enumerate(t['events'])]


def emit_trigger(t):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(t))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(t))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(t))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(t))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % t['weight'])
    if t['minpop']:
        a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % t['minpop'])
    a('\t\t\t<BuildingsRequired>')
    for b in t['buildings']:
        a('\t\t\t\t<Building>%s</Building>' % b)
    a('\t\t\t</BuildingsRequired>')
    a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    a('\t\t\t<Events>')
    for i, e in choices(t):
        a('\t\t\t\t<Event>%s</Event>' % etype(t, i))
    a('\t\t\t</Events>')
    if t['obsolete']:
        a('\t\t\t<ObsoleteTechs>')
        a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % t['obsolete'])
        a('\t\t\t</ObsoleteTechs>')
    if t['recurring']:
        a('\t\t\t<bRecurring>1</bRecurring>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(t, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(t, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(t, i))
    if e.get('local'):
        a('\t\t\t<LocalInfoText>%s</LocalInfoText>' % k_local(t, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('golden'):
        a('\t\t\t<bGoldenAge>1</bGoldenAge>')
    if e.get('techpct'):
        a('\t\t\t<iTechPercent>%d</iTechPercent>' % e['techpct'])
    if e.get('prereq'):
        a('\t\t\t<PrereqTech>%s</PrereqTech>' % e['prereq'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('bxy'):
        a('\t\t\t<BuildingExtraYields>')
        for b, y, n in e['bxy']:
            a('\t\t\t\t<BuildingExtraYield>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</BuildingExtraYield>')
        a('\t\t\t</BuildingExtraYields>')
    if e.get('bxc'):
        a('\t\t\t<BuildingExtraCommerces>')
        for b, c, n in e['bxc']:
            a('\t\t\t\t<BuildingExtraCommerce>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<CommerceType>%s</CommerceType>' % c)
            a('\t\t\t\t\t<iExtraCommerce>%d</iExtraCommerce>' % n)
            a('\t\t\t\t</BuildingExtraCommerce>')
        a('\t\t\t</BuildingExtraCommerces>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('anger'):
        a('\t\t\t<iHurryAnger>%d</iHurryAnger>' % e['anger'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('revolt'):
        a('\t\t\t<iRevoltTurns>%d</iRevoltTurns>' % e['revolt'])
    if e.get('spec'):
        a('\t\t\t<FreeSpecialistCounts>')
        for s, n in e['spec']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % s)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if e.get('pop'):
        a('\t\t\t<iPopulationChange>%d</iPopulationChange>' % e['pop'])
    if e.get('add'):
        a('\t\t\t<AdditionalEvents>')
        for j, chance in e['add']:
            a('\t\t\t\t<EventChance>')
            a('\t\t\t\t\t<Event>%s</Event>' % etype(t, j))
            a('\t\t\t\t\t<iEventChance>%d</iEventChance>' % chance)
            a('\t\t\t\t</EventChance>')
        a('\t\t\t</AdditionalEvents>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')
    return L


def texts():
    """Ordered (key, english, kind) for the GameText file."""
    out = []
    for t in TRIGGERS:
        out.append((k_news(t), t['news'], 'news'))
        out.append((k_text(t), t['text'], 'body'))
        for i, e in all_events(t):
            out.append((k_desc(t, i), e['desc'], 'button'))
            if e.get('local'):
                out.append((k_local(t, i), e['local'], 'local'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch EV: random event triggers for the space age (Sol Chronicle milestones, off-Earth hazards and windfalls, wonder tie-ins). Pure XML, no Python hooks. -->',
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch EV: the choices (and chance follow-ups) of the Horizons space-age event triggers. Pure XML, no Python hooks. -->',
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    sec = None
    for t in TRIGGERS:
        if t['section'] != sec:
            sec = t['section']
            trig.append('\t\t<!-- %s -->' % SECTION_TITLES[sec])
            evs.append('\t\t<!-- %s -->' % SECTION_TITLES[sec])
        trig.extend(emit_trigger(t))
        for i, e in all_events(t):
            evs.extend(emit_event(t, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['%s\t%s\t%s' % (art_id(t), ttype(t), t['art']) for t in TRIGGERS]
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EV_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'event_art.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city', '%s5_building'}, 'news': {'%s1_civ_adjective', '%s2_city'},
           'local': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}


def words(s):
    return len(s.split())


def check():
    problems = []
    seen_keys = set()
    for k, eng, kind in texts():
        if k in seen_keys:
            problems.append('duplicate text key %s' % k)
        seen_keys.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED[kind]:
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - ALLOWED[kind])))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind == 'body' and not (40 <= n <= 90):
            problems.append('%s: popup body has %d words (want 40-90)' % (k, n))
        if kind == 'button' and n > 14:
            problems.append('%s: button text has %d words' % (k, n))
        if kind == 'body' and '%s2_city' not in eng:
            problems.append('%s: popup body does not name the city' % k)
    names = set()
    for t in TRIGGERS:
        if t['name'] in names:
            problems.append('duplicate trigger %s' % t['name'])
        names.add(t['name'])
        if '%s5_building' in t['text'] and len(t['buildings']) < 1:
            problems.append('%s: building placeholder without buildings' % t['name'])
        ch = choices(t)
        if not (2 <= len(ch) <= 3):
            problems.append('%s: %d choices' % (t['name'], len(ch)))
        free = False
        for i, e in ch:
            cost = (e.get('gold') or 0) + min(0, e.get('rgold') or 0)
            if cost >= 0 and not e.get('prereq') and not e.get('techpct') and not e.get('culture') and (e.get('pop') or 0) >= 0:
                free = True
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold does nothing' % (t['name'], i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold have different signs' % (t['name'], i))
            if e.get('techpct'):
                if not t['obsolete']:
                    problems.append('%s_%d: iTechPercent on a trigger without the Kardashev overflow guard' % (t['name'], i))
                if e['techpct'] > 10:
                    problems.append('%s_%d: iTechPercent above 10' % (t['name'], i))
            for b, _, _ in (e.get('bxc') or []) + (e.get('bxy') or []):
                if t['buildings'] != [b]:
                    problems.append('%s_%d: building bonus on %s but the trigger does not require exactly that building' % (t['name'], i, b))
        if not free:
            problems.append('%s: no choice that is free of gold, tech, culture and population conditions' % t['name'])
        idx = dict(all_events(t))
        for i, e in all_events(t):
            for j, chance in e.get('add') or []:
                if j not in idx or not idx[j].get('followup'):
                    problems.append('%s_%d: follow-up %d missing' % (t['name'], i, j))
                if not (0 < chance < 100):
                    problems.append('%s_%d: follow-up chance %d' % (t['name'], i, chance))
            if e.get('followup'):
                if not e.get('local'):
                    problems.append('%s_%d: follow-up without LocalInfoText' % (t['name'], i))
                if (e.get('gold') or 0) < 0 or e.get('prereq') or e.get('techpct') or (e.get('pop') or 0) < 0 or e.get('culture'):
                    problems.append('%s_%d: follow-up could be unavailable when rolled' % (t['name'], i))
                if e.get('add'):
                    # the installed DLL's AI_eventValue recurses through AdditionalEvents without a cycle guard
                    problems.append('%s_%d: follow-up with its own follow-ups (keep chains one level deep)' % (t['name'], i))
            if t['recurring']:
                for perm in ('happy', 'health', 'spec', 'bxc', 'bxy', 'golden'):
                    if e.get(perm):
                        problems.append('%s_%d: permanent effect <%s> on a recurring trigger' % (t['name'], i, perm))
        if t['weight'] == -1 and t['recurring']:
            problems.append('%s: -1 weight and recurring' % t['name'])
    return problems


def table():
    rows = ['| Type | Sec | Gate (BuildingsRequired, any of) | iWeight | Recurring | Choices | Summary |', '|---|---|---|---|---|---|---|']
    for t in TRIGGERS:
        gate = ', '.join(b.replace('BUILDING_', '') for b in t['buildings'])
        if len(t['buildings']) > 3:
            gate = '%s, ... (%d buildings)' % (', '.join(b.replace('BUILDING_', '') for b in t['buildings'][:2]), len(t['buildings']))
        if t['minpop']:
            gate += '; city pop >= %d' % t['minpop']
        if t['obsolete']:
            gate += '; obsolete at %s' % t['obsolete']
        nf = len(t['events']) - len(choices(t))
        rows.append('| %s | %s | %s | %d | %s | %d%s | %s |' % (ttype(t), t['section'], gate, t['weight'], 'yes' if t['recurring'] else 'no',
                                                             len(choices(t)), (' (+%d follow-up)' % nf) if nf else '', t['summary']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    nt = len(TRIGGERS)
    ne = sum(len(t['events']) for t in TRIGGERS)
    nk = len(texts())
    print('triggers %d (A %d, B %d, C %d); events %d (follow-ups %d); text keys %d' % (
        nt, sum(1 for t in TRIGGERS if t['section'] == 'A'), sum(1 for t in TRIGGERS if t['section'] == 'B'),
        sum(1 for t in TRIGGERS if t['section'] == 'C'), ne, sum(1 for t in TRIGGERS for e in t['events'] if e.get('followup')), nk))
    bw = [words(t['text']) for t in TRIGGERS]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('sum of positive weights: A=fires at once; B %d; C %d' % (sum(t['weight'] for t in TRIGGERS if t['section'] == 'B'),
                                                                   sum(t['weight'] for t in TRIGGERS if t['section'] == 'C')))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
