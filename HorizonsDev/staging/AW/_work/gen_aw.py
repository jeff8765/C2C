# -*- coding: utf-8 -*-
"""gen_aw.py - single source of truth for Horizons batch AW (round 6 "Atlas", Voices of the wild, Solar System).

One story (random event trigger, three choices) per space natural wonder of batch AS. Writes, relative to the batch
folder (the parent of this _work folder):
    Modules/Horizons/Horizons_AW_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_AW_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_AW_CIV4GameText.xml
    art_AW.tsv

Pattern (lead's decision after review A, 2026-11-13): the trigger picks THE CITY THAT KEEPS THIS WONDER'S WONDER OF
NATURE BUILDING (bPickCity 1, BuildingsRequired = BUILDING_HZ_WONDER_OF_NATURE_<NAME>, iNumBuildings 1) and then the
wonder's plot among that city's 37 plots (iNumPlotsRequired 1, FeaturesRequired = that one wonder, no bOwnPlot) - no
whole-map scan. The city receives the city effects of the choices (events carry bPickCity 1); PlotExtraYields land on
the wonder's own plot. Not recurring, iWeight -1 paced by the PythonCanDo hook
hzAtlasStoryTurn (batch AY), iPercentGamesActive 100. No iFeatureChange,
no iTechPercent (so no overflow guard needed), no gold-only rewards that matter nothing in the late game.
Run:  python gen_aw.py [--table]
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
# Review A (AV-1): a weighted story for the single owner of one plot would wait hundreds of turns (one event is drawn
# on 7-10 percent of turns from a pool weighing thousands). So every story is tested every turn (iWeight -1) and paced
# by batch AY's stateless hook: it may fire only when gameTurn % 12 == its rank among all EVENTTRIGGER_HZ_AV_*.
WEIGHT = -1
PYCANDO = 'hzAtlasStoryTurn'
GS, GE, GA = 'SPECIALIST_GREAT_SCIENTIST', 'SPECIALIST_GREAT_ENGINEER', 'SPECIALIST_GREAT_ARTIST'
COM, PROD = 'YIELD_COMMERCE', 'YIELD_PRODUCTION'

STORIES = []


def ch(kind, desc, **fx):
    """One choice. kind: keep (the free one) / study / use. Effects: happy, health, culture, happyturns, gold, rgold,
    anger, spec=[(specialist, n)], plot=[(yield, n)]."""
    d = dict(fx)
    d['kind'] = kind
    d['desc'] = desc
    return d


def story(name, display, body_name, tech, news, text, choices, sources, summary):
    STORIES.append(dict(name=name, display=display, body=body_name, tech=tech, news=news, text=text,
                        choices=choices, sources=sources, summary=summary))


# ====================================================================================== DATA
story('TYCHO', 'Tycho Crater', 'Moon', 'TECH_LUNAR_TRADE',
      news='The %s1_civ_adjective settlers of %s2_city have chosen what Tycho Crater, the bright-rayed crater of the '
           'Moon, will become.',
      text='Tycho is so young that its bright rays still streak across much of the near side of the Moon and can be '
           'seen from Earth without a telescope. Giovanni Riccioli named it for the astronomer Tycho Brahe on his map '
           'of 1651. On 10 January 1968 Surveyor 7 landed on its northern debris, and in 2011 a lunar orbiter '
           'photographed a boulder about 120 metres wide on the summit of its central peak. Apollo 17 rocks from a '
           'landslide thought to have been set off by its debris suggest the impact happened about 100 million years '
           'ago. Now the people of '
           '%s2_city live within sight of its rim.',
      choices=[
          ch('keep', 'Leave the Surveyor 7 site untouched, a monument for every visitor.', happy=5, plot=[(COM, 1)]),
          ch('study', 'Build an observatory on the central peak, beside the great boulder.', spec=[(GS, 2)], gold=-20000),
          ch('use', 'Run a railway along the bright rays for visitors from Earth.', gold=25000, rgold=12500),
      ],
      sources='Riccioli 1651 naming; Surveyor 7 landing 10 Jan 1968 (NASA NSSDC); LRO image of the central peak boulder, '
              'June 2011 (NASA/GSFC/ASU); age ~108 Myr from Apollo 17 light-mantle samples attributed to Tycho ejecta '
              '(inferred, written as "thought to", "suggest").',
      summary='Surveyor 7 site (+5 happy, +1 commerce on plot) / peak observatory (2 Great Scientists; gold) / ray railway (gold)')

story('SHACKLETON', 'Shackleton Crater', 'Moon', 'TECH_LUNAR_COLONIZATION',
      news='The %s1_civ_adjective colonists of %s2_city have settled on the rim of Shackleton Crater at the south pole '
           'of the Moon.',
      text='Shackleton Crater, named for the polar explorer Ernest Shackleton, lies almost on the south pole of the '
           'Moon. It is about 21 kilometres wide and several kilometres deep. Peaks on its rim stand in sunlight '
           'for most of the year, while its floor may not have seen the Sun for billions of years. In late 2007 the '
           'Japanese orbiter Kaguya photographed the floor by light scattered from the rim and saw no sheet of ice. '
           'In 2012 laser measurements from the Lunar Reconnaissance Orbiter found the floor unusually bright: perhaps '
           'a thin frost of ice, perhaps only rock less weathered by sunlight. The colonists of %s2_city want to know.',
      choices=[
          ch('keep', 'Declare the dark floor a reserve. Some questions can wait.', happy=5),
          ch('study', 'Send rovers down into the cold with drills and lamps.', spec=[(GS, 2)], gold=-20000),
          ch('use', 'Raise solar towers on the rim of eternal light.', spec=[(GE, 1)], plot=[(PROD, 1)]),
      ],
      sources='Size and setting: NASA LRO pages; Kaguya terrain camera images of Oct-Dec 2007, Haruyama et al., Science 2008 (no exposed ice '
              'seen); LOLA reflectance, Zuber et al., Nature 2012 (bright floor: less space weathering, or about 20 '
              'percent surface ice in a micron-thick layer - both offered by the authors, kept open in the text).',
      summary='dark floor reserve (+5 happy) / drill the cold trap (2 Great Scientists; gold) / rim solar towers (Great Engineer, +1 production on plot)')

story('CALORIS', 'Caloris Basin', 'Mercury', 'TECH_THERMAL_NEGATION',
      news='The %s1_civ_adjective settlers of %s2_city on Mercury have decided the future of the Caloris Basin.',
      text='Caloris is Latin for heat, and the basin is named for where it lies: near one of the two places on Mercury '
           'where the Sun stands overhead when the planet is closest to it. Mariner 10 saw half of it at the edge of '
           'night in 1974. MESSENGER showed all of it in 2008: a ring of mountains about 1,550 kilometres across, left '
           'by one of the greatest impacts in the Solar System. On the opposite side of Mercury lies a jumbled hilly '
           'land that many scientists think was shaken up by the impact, its shock waves meeting there. The settlers '
           'of %s2_city, sheltering from the noon heat, must decide what Caloris will be to them.',
      choices=[
          ch('keep', 'Keep the basin as it is, and name its peaks for its mappers.', happyturns=15, plot=[(COM, 1)]),
          ch('study', 'Drill the basin floor for the buried history of the planet.', spec=[(GS, 2)]),
          ch('use', 'Line the rim with solar furnaces and let the Sun do the work.', spec=[(GE, 2)], health=-3),
      ],
      sources='NASA MESSENGER mission pages (Caloris ~1,550 km, imaged whole on the first flyby, 14 Jan 2008); Mariner '
              '10 1974-75 saw the eastern half; hot-pole longitude explains the name; antipodal "weird terrain" from '
              'focused seismic waves is an inference (written "many scientists think").',
      summary='name the peaks (festival, +1 commerce on plot) / drill the floor (2 Great Scientists) / solar furnaces (2 Great Engineers; -3 health)')

story('MAXWELL_MONTES', 'Maxwell Montes', 'Venus', 'TECH_LEVITATION',
      news='The %s1_civ_adjective settlers of %s2_city have made their choice about Maxwell Montes, the highest '
           'mountains of Venus.',
      text='No eye has ever seen Maxwell Montes. In the 1960s radar from the Arecibo telescope in Puerto Rico, beamed '
           'through the clouds of Venus, found a bright highland, and it was named for James Clerk Maxwell, whose '
           'equations foretold radio waves. It is one of only three features on Venus not named for a woman. Radar '
           'from orbit later showed it rises about 11 kilometres above the average level of the planet. Its summit is '
           'the coolest place on the surface, still about 380 degrees Celsius, and strangely bright to radar, perhaps '
           'from a frost of metal compounds. The settlers of %s2_city ask what to do with it.',
      choices=[
          ch('keep', 'Leave the summit frost undisturbed and simply watch it.', happy=5),
          ch('study', 'Send hardened landers up the slopes to sample the metal frost.', spec=[(GS, 2)], gold=-25000),
          ch('use', 'Put the coolest workshops on Venus on the summit slopes.', spec=[(GE, 2)]),
      ],
      sources='Arecibo radar discovery 1967 and the naming (Wikipedia "Maxwell Montes", Britannica); one of three '
              'non-female names with Alpha and Beta Regio (IAU rule); height ~11 km above mean radius (Pioneer Venus, '
              'Magellan); summit ~380 C; radar-bright "metallic frost" candidates (tellurium, lead or bismuth '
              'sulfides) are inferences - written "perhaps".',
      summary='watch the frost (+5 happy) / sample the frost (2 Great Scientists; gold) / summit workshops (2 Great Engineers)')

story('OLYMPUS_MONS', 'Olympus Mons', 'Mars', 'TECH_PLANETARY_COLONIZATION',
      news='The %s1_civ_adjective settlers of %s2_city have decided what Olympus Mons, the greatest volcano of Mars, '
           'will be.',
      text='Through their telescopes, nineteenth-century astronomers saw a bright patch on Mars that Giovanni '
           'Schiaparelli called Nix Olympica, the Snow of Olympus. When Mariner 9 reached Mars in November 1971, a '
           'dust storm hid the whole planet, and the first things to appear were dark spots poking through the dust: '
           'the summits of giant volcanoes. The greatest was renamed Olympus Mons. It rises about 22 kilometres, '
           'two and a half times the height of Everest, spreads about 600 kilometres wide and is ringed by cliffs up '
           'to 8 kilometres tall, yet its slopes are so gentle that a climber would hardly notice them. Now %s2_city '
           'looks up at it.',
      choices=[
          ch('keep', 'Make the whole mountain a park, with one trail to the caldera.', happy=5, plot=[(COM, 1)]),
          ch('study', 'Put an observatory on the summit, above nearly all the air.', spec=[(GS, 2)]),
          ch('use', 'Build a launch track up the gentle western slope.', spec=[(GE, 2)], gold=-25000),
      ],
      sources='Schiaparelli named the albedo feature Nix Olympica (1879); Mariner 9 arrival 14 Nov 1971 during the '
              'global dust storm, Tharsis summits visible first (NASA); height ~21.9 km above datum (MOLA), ~600 km '
              'wide, basal scarp up to ~8 km, average slope ~5 degrees.',
      summary='mountain park (+5 happy, +1 commerce on plot) / summit observatory (2 Great Scientists) / launch track (2 Great Engineers; gold)')

story('VALLES_MARINERIS', 'Valles Marineris', 'Mars', 'TECH_PLANETARY_EXTRACTION',
      news='The %s1_civ_adjective settlers of %s2_city have made their home at the rim of Valles Marineris on Mars.',
      text='Mariner 9 photographed it in 1971 and 1972, and the canyon was named after the spacecraft. Valles '
           'Marineris runs about 4,000 kilometres along the Martian equator, nearly the width of North America, and '
           'in places it is 7 kilometres deep. It was not cut by a river: most scientists think the crust split apart '
           'as the great volcanic bulge of Tharsis rose beside it, and that landslides, wind and perhaps water widened '
           'it later. Its walls are stacked with layers of rock, a record of billions of years of Martian history. '
           'Below the rim, %s2_city waits for a decision.',
      choices=[
          ch('keep', 'Leave the walls unmarked, as the first explorers saw them.', happy=5),
          ch('study', 'Send geologists down the walls, layer by layer.', spec=[(GS, 2)]),
          ch('use', 'Roof over a side canyon and turn it into farmland.', health=5, gold=-25000),
      ],
      sources='NASA Mars pages (discovered by Mariner 9 1971-72, named after it; ~4,000 km long, up to 7 km deep); '
              'tectonic origin linked to Tharsis with later modification is the consensus inference (written "most '
              'scientists think", "perhaps water").',
      summary='leave the walls (+5 happy) / read the layers (2 Great Scientists) / roofed canyon farms (+5 health; gold)')

story('GREAT_RED_SPOT', 'Great Red Spot', 'Jupiter', 'TECH_DEEP_SPACE_COLONIES',
      news='The %s1_civ_adjective cloud colony of %s2_city has decided what to do about the Great Red Spot of Jupiter.',
      text='In 1665 Giovanni Domenico Cassini saw a dark spot on Jupiter and followed it for years; after 1713 nobody '
           'reported it again. The Great Red Spot we know has been watched without a break since 1831, and a 2024 '
           'study argued that it is probably a younger storm than the spot Cassini saw. Either way it is the '
           'longest-watched storm anywhere: a high-pressure whirl, turning about once in six days, that was some '
           'three Earths long in the 1870s and has shrunk to little more than one. Juno flew over it in 2017 and '
           'traced its roots hundreds of kilometres down. Above the clouds, %s2_city watches it turn.',
      choices=[
          ch('keep', 'Let it turn. Some things should simply be watched.', happy=5),
          ch('study', 'Drop a chain of probes into its heart.', spec=[(GS, 2)], gold=-20000),
          ch('use', 'Open a viewing gallery on its edge for painters and poets.', spec=[(GA, 1)], happyturns=10),
      ],
      sources='Cassini 1665-1713 "permanent spot"; continuous record since 1831; Sanchez-Lavega et al., Geophysical '
              'Research Letters, June 2024 (current spot probably not Cassini\'s - written "argued", "probably"); size '
              'in the 1870s-80s ~39,000 km, now ~14,000-16,000 km; Juno flyover July 2017, depth ~300-500 km (Bolton '
              'et al., Science 2021) - written "hundreds of kilometres".',
      summary='let it turn (+5 happy) / probe chain (2 Great Scientists; gold) / viewing gallery (Great Artist, festival)')

story('LOKI_PATERA', 'Loki Patera', 'Io', 'TECH_SHIELDING',
      news='The %s1_civ_adjective settlers of %s2_city have chosen how to live beside Loki Patera, the great lava lake '
           'of Io.',
      text='On 9 March 1979 Linda Morabito, a navigation engineer at the Jet Propulsion Laboratory, was processing a '
           'Voyager 1 picture of Io, taken the day before to fix the course of the spacecraft, when she saw a faint '
           'umbrella of gas off the edge of the moon. It was a volcanic plume, the first eruption ever seen beyond '
           'Earth, a week after three '
           'scientists had predicted that tides heat Io. Voyager found more plumes, one of them at Loki Patera, a dark '
           'basin about 200 kilometres across thought to hold a lake of lava. In 2024 Juno pictures showed its crust '
           'shining like glass in the sunlight. The people of %s2_city live in its glow.',
      choices=[
          ch('keep', 'Watch from a safe distance and let Loki keep its secrets.', happy=5),
          ch('study', 'Fly shielded drones over the lake to time its overturns.', spec=[(GS, 2)], gold=-30000),
          ch('use', 'Tap the heat of the lava shore for power.', spec=[(GE, 2)], health=-3),
      ],
      sources='Morabito, "Discovery of volcanic activity on Io: a historical review" (arXiv 1211.2554): found 9 Mar 1979 in '
              'an image taken 8 Mar (the Pele plume); Peale, Cassen and Reynolds, Science, 2 Mar 1979; Loki plume among the Voyager '
              'plumes; Loki Patera ~200 km (NASA, Juno release April 2024, "smooth as glass" specular reflection); '
              'lava-lake interpretation and periodic overturn are inferences (written "thought to", choice text).',
      summary='watch from afar (+5 happy) / drones over the lake (2 Great Scientists; gold) / tap the heat (2 Great Engineers; -3 health)')

story('CONAMARA_CHAOS', 'Conamara Chaos', 'Europa', 'TECH_SUBTERRANEAN_EXPLORATION',
      news='The %s1_civ_adjective settlers of %s2_city on Europa have made their choice about Conamara Chaos.',
      text='In 1997 the Galileo spacecraft sent back pictures of a patch of Europa that looked like a broken '
           'ice floe frozen in place: rafts of crust several kilometres across, shifted, tilted and set in a lumpy icy '
           'matrix. It was named Conamara Chaos, after Connemara in Ireland. Many scientists read it as crust that '
           'broke up over warmer ice or water and froze again. Galileo then found magnetic signs of a salty ocean '
           'beneath the ice of Europa, and in 2024 the Europa Clipper spacecraft was launched to study it. Whether '
           'anything lives in that ocean, no one knows. The people of %s2_city stand on the rafts.',
      choices=[
          ch('keep', 'Leave the ice sealed until we know what lies below it.', happy=5),
          ch('study', 'Melt a sterilised probe down through the rafts to the water.', spec=[(GS, 2)], gold=-30000),
          ch('use', 'Lay walkways among the rafts and let visitors see the chaos.', spec=[(GA, 1)], culture=10000),
      ],
      sources='NASA Galileo image releases 1996-97 (Conamara Chaos, named after Connemara); interpretation as disrupted '
              'crust over warm ice or water is inference ("many scientists read it"); induced magnetic field evidence '
              'for a salty ocean, Kivelson et al., Science 2000; Europa Clipper launched 14 Oct 2024 (NASA). No claim '
              'of life ("no one knows").',
      summary='keep it sealed (+5 happy) / melt probe (2 Great Scientists; gold) / walkways (Great Artist, culture)')

story('VALHALLA', 'Valhalla Basin', 'Callisto', 'TECH_PLANETARY_DEFENSES',
      news='The %s1_civ_adjective settlers of %s2_city have chosen what to make of Valhalla, the great ringed scar of '
           'Callisto.',
      text='When Voyager 1 passed Callisto in March 1979 it photographed a bright scar about 600 kilometres wide, '
           'surrounded by rings of ridges and troughs reaching out some 1,900 kilometres from its centre: the largest '
           'multi-ring impact structure known. It was named Valhalla, after the hall of the slain in Norse myth. The '
           'battered crust of Callisto is among the oldest surfaces in the Solar System, and the moon orbits outside '
           'the fiercest radiation of Jupiter, which is why a NASA study of 2003 chose it as the base for people '
           'exploring the Jovian system. The settlers of %s2_city now live inside the rings.',
      choices=[
          ch('keep', 'Let the rings stand as a reminder of what the sky can do.', happy=5),
          ch('study', 'Date every ring and crater, and learn how often the sky falls.', spec=[(GS, 2)]),
          ch('use', 'Build the first great port of the Jovian moons on the bright plain.', gold=30000, rgold=15000),
      ],
      sources='Voyager 1 Callisto encounter March 1979 (NASA); Valhalla bright centre ~600 km, rings to ~1,800-1,900 km '
              'radius, largest known multi-ring structure; Norse hall of the slain; HOPE study (Troutman et al., '
              '"Revolutionary Concepts for Human Outer Planet Exploration", STAIF 2003, NASA NTRS 20030063128) chose '
              'Callisto because it lies outside the main radiation belts.',
      summary='rings as a reminder (+5 happy) / date the impacts (2 Great Scientists) / Jovian port (gold)')

story('SATURN_HEXAGON', "Saturn's Hexagon", 'Saturn', 'TECH_WEATHER_CONTROL',
      news='The %s1_civ_adjective colony of %s2_city has made its choice about the great hexagon at the pole of Saturn.',
      text='Around the north pole of Saturn the clouds form a hexagon, each of its six sides roughly as long as the '
           'Earth is wide. It was caught in Voyager pictures of 1980 and 1981 but recognised only years later. Cassini '
           'watched it from 2006 to 2017, first in infrared through the long polar night and then in sunlight, and saw '
           'it turn from blue toward gold as northern summer came. A jet stream traces the shape; tanks of spinning '
           'fluid in laboratories make polygons of their own, but why Saturn draws exactly six sides is still argued. '
           'The colonists of %s2_city have it in their sky.',
      choices=[
          ch('keep', 'Leave it alone, and teach every child of the colony to draw it.', happy=5, plot=[(COM, 1)]),
          ch('study', 'Seed the jet stream with a thousand tracer balloons.', spec=[(GS, 2)], gold=-20000),
          ch('use', 'Make the hexagon the emblem of the colony and of its artists.', spec=[(GA, 1)]),
      ],
      sources='Godfrey (Icarus 1988) identified the hexagon in Voyager 1980-81 images; Cassini infrared images 2006, '
              'sunlit views from 2009; colour change blue to golden 2012-2016 (NASA/JPL); side length ~12,000-14,500 '
              'km in different sources (written "roughly as long as the Earth is wide"); rotating-tank polygons '
              '(Barbosa Aguiar et al. 2010) - mechanism still debated.',
      summary='teach it (+5 happy, +1 commerce on plot) / tracer balloons (2 Great Scientists; gold) / colony emblem (Great Artist)')

story('SHANGRI_LA', 'Shangri-La Dune Sea', 'Titan', 'TECH_ABYSS_COLONIZATION',
      news='The %s1_civ_adjective settlers of %s2_city on Titan have made their choice about the Shangri-La dune sea.',
      text='Hubble telescope pictures of the 1990s showed a dark region on the equator of Titan beneath the orange '
           'haze; it was named Shangri-La. After the Huygens probe landed on Titan in January 2005, Cassini radar '
           'revealed what fills such dark lands: long straight dunes, often about 100 metres high and hundreds of '
           'kilometres long, built of dark grains that are probably organic compounds rather than sand of rock. NASA '
           'plans to land Dragonfly, a nuclear-powered rotorcraft, in the Shangri-La dunes in the 2030s, because the '
           'thick air and low gravity of Titan make flying easy. The settlers of %s2_city have come to stay.',
      choices=[
          ch('keep', 'Let the dunes march on, untouched by any foot.', happy=5),
          ch('study', 'Fly a swarm of rotorcraft over the dune sea.', spec=[(GS, 2)]),
          ch('use', 'Strap on wings and fly over the dunes for sport.', culture=12000, happyturns=15),
      ],
      sources='Hubble near-infrared maps of Titan 1994 (Smith et al., Icarus 1996); Huygens landing 14 Jan 2005 (ESA); '
              'Cassini radar linear dunes ~100 m high, organic grains (inference, "probably"); Dragonfly landing in the '
              'Shangri-La dune field near Selk crater, arrival 2034 (NASA/APL, Cornell 2022).',
      summary='leave the dunes (+5 happy) / rotorcraft swarm (2 Great Scientists) / winged flight for sport (culture, festival)')

story('TIGER_STRIPES', 'Tiger Stripes of Enceladus', 'Enceladus', 'TECH_SUBTERRANEAN_EXPLORATION',
      news='The %s1_civ_adjective settlers of %s2_city have made their choice about the tiger stripes of Enceladus.',
      text='In 2005 Cassini found that little Enceladus has a warm south pole. Four long parallel fractures cross it, '
           'the tiger stripes, and from them jets of water vapour and ice grains spray into space, feeding one of the '
           'rings of Saturn. On 28 October 2015 Cassini dived through the spray only 49 kilometres above the surface. '
           'Its instruments found salts, tiny grains of silica and hydrogen gas, which suggest an ocean under the ice '
           'in contact with warm rock, and the slight wobble of the moon points to an ocean that wraps the whole globe. '
           'Whether anything lives there, no one knows. The colonists of %s2_city watch the jets rise.',
      choices=[
          ch('keep', 'Forbid any landing within a day of walking from the stripes.', happy=5),
          ch('study', 'Fly sample collectors through the jets, again and again.', spec=[(GS, 2)], gold=-25000),
          ch('use', 'Gather the fresh snow that falls back from the jets.', health=5),
      ],
      sources='Cassini 2005 discoveries (magnetometer, July 2005 flyby, plume images); E21 flyby 28 Oct 2015 at 49 km '
              '(NASA); silica nanograins (Hsu et al., Nature 2015), molecular hydrogen (Waite et al., Science 2017) - '
              'hydrothermal contact is inferred ("suggest"); global ocean from libration (Thomas et al., Icarus 2016); '
              'plume feeds the E ring. No claim of life.',
      summary='no-landing zone (+5 happy) / fly through the jets (2 Great Scientists; gold) / gather jet snow (+5 health)')

story('WUNDA', 'Wunda Crater', 'Umbriel', 'TECH_DEEP_SPACE_COLONIES',
      news='The %s1_civ_adjective settlers of %s2_city on Umbriel have made their choice about Wunda Crater.',
      text='Umbriel is the darkest of the large moons of Uranus, and only one spacecraft has ever seen it: Voyager 2, '
           'in January 1986, and then only the half that faced the Sun. Near its equator Voyager caught a crater about '
           '131 kilometres wide with a bright ring on its floor, the most striking mark on that dark world. It was '
           'named Wunda, after a dark spirit of Aboriginal Australian tradition. What the ring is remains unknown: '
           'perhaps frozen carbon dioxide trapped in the cold crater, perhaps material that welled up from inside after '
           'the impact. The colonists of %s2_city have landed beside it.',
      choices=[
          ch('keep', 'Leave the ring untouched. Some mysteries are worth keeping.', happy=5, plot=[(COM, 1)]),
          ch('study', 'Sample the bright ring and settle what it is.', spec=[(GS, 2)]),
          ch('use', 'Light the dark plains around Wunda for painters from every moon.', spec=[(GA, 1)], happyturns=10),
      ],
      sources='Voyager 2 Uranus encounter 24 Jan 1986, southern hemisphere only (NASA NSSDC); Wunda 131 km, bright '
              'annulus, name from a dark spirit of Aboriginal Australian mythology (IAU gazetteer); CO2 cold-trap '
              'hypothesis (Sori et al. 2017) and impact cryovolcanism (Denton et al. 2026) - both written "perhaps".',
      summary='leave the ring (+5 happy, +1 commerce on plot) / sample it (2 Great Scientists) / light the plains (Great Artist, festival)')

story('GREAT_DARK_SPOT', 'Great Dark Spot', 'Neptune', 'TECH_WEATHER_CONTROL',
      news='The %s1_civ_adjective weather watchers of %s2_city have chosen how to keep watch over the dark storms of '
           'Neptune.',
      text='Neptune was found in 1846 by Johann Galle and Heinrich d\'Arrest at Berlin, searching where Urbain Le Verrier had calculated it '
           'must be. When Voyager 2 flew past in August 1989 it saw a dark oval storm about as long as the Earth is '
           'wide, edged with bright white clouds, probably of methane ice, in winds faster than any measured on '
           'another planet. Five years later the Hubble telescope looked again, and the Great Dark Spot was gone. '
           'Other dark spots have come and gone since, the latest large one found in 2018. The weather watchers of %s2_city now '
           'wait for the next one.',
      choices=[
          ch('keep', 'Keep a quiet watch, and let a child name the next storm.', happy=5),
          ch('study', 'Seed the clouds with drifting probes to catch the next spot forming.', spec=[(GS, 2)], gold=-20000),
          ch('use', 'Sell storm-watching voyages along the dark ovals.', gold=50000, rgold=25000),
      ],
      sources='Galle and d\'Arrest, Berlin, 23 Sep 1846, on Le Verrier\'s prediction; Voyager 2 Neptune flyby 25 Aug '
              '1989, spot ~13,000 x 6,600 km, white companion clouds thought to be methane ice; Hubble 1994: gone '
              '(NASA); later dark spots incl. NDS-2018 (NASA/Hubble). Wind figures differ by source (written '
              'qualitatively).',
      summary='quiet watch (+5 happy) / drifting probes (2 Great Scientists; gold) / storm-watching voyages (gold)')

story('TRITON_GEYSERS', 'Geysers of Triton', 'Triton', 'TECH_KUIPER_BELT_EXPLORATION',
      news='The %s1_civ_adjective settlers of %s2_city have made their choice about the geysers of Triton.',
      text='William Lassell found Triton in October 1846, seventeen days after Neptune itself was found. It circles '
           'Neptune backwards, against the spin of the planet, which suggests it was once a wanderer from beyond, '
           'captured long ago. On 25 August 1989 Voyager 2 photographed its pinkish south polar cap and saw dark '
           'plumes rising about 8 kilometres before the thin wind bent them into long trails. The leading idea is '
           'that faint sunlight shining through clear nitrogen ice warms dark material beneath it until gas bursts '
           'out, but heat from inside has not been ruled out. The settlers of %s2_city live among the geysers.',
      choices=[
          ch('keep', 'Leave the geyser fields as Voyager saw them.', happy=5),
          ch('study', 'Plant instruments beside every vent and time each eruption.', spec=[(GS, 2)]),
          ch('use', 'Catch the nitrogen the geysers vent and breathe it.', health=5, gold=-20000),
      ],
      sources='Lassell, 10 Oct 1846 (Neptune found 23 Sep 1846); retrograde orbit implies capture (inference, '
              '"suggests"); Voyager 2 closest approach to Triton 25 Aug 1989; plumes ~8 km high, downwind trails up '
              'to ~100-150 km (Soderblom et al., Science 1990); solid-state greenhouse vs internal heat (Hofgartner et '
              'al. 2022) - kept open.',
      summary='leave the fields (+5 happy) / time the vents (2 Great Scientists) / catch the nitrogen (+5 health; gold)')

story('HALLEY', "Halley's Comet", 'beyond Neptune', 'TECH_FUSION_SPACECRAFT',
      news='The %s1_civ_adjective colonists of %s2_city have reached the comet of Halley far beyond Neptune.',
      text='Chinese astronomers recorded the comet of Halley in 240 BC, and the Bayeux Tapestry shows its visit of 1066. '
           'Edmond Halley worked out that the comets of 1531, 1607 and 1682 were one and the same and foretold its '
           'return. He died in 1742; on Christmas night 1758 the farmer and amateur astronomer Johann Palitzsch saw it '
           'come back. On 14 March 1986 the probe Giotto flew within 596 kilometres of its nucleus: a dark body shaped '
           'like a peanut, about 15 kilometres long, blacker than coal. Out here, beyond Neptune, it drifts slowly '
           'near the far end of its orbit, and %s2_city has caught up with it.',
      choices=[
          ch('keep', 'Let it go its way. It will come back, as it always has.', happy=5, plot=[(COM, 1)]),
          ch('study', 'Put a station on the nucleus and ride it on its long fall sunward.', spec=[(GS, 2)], gold=-30000),
          ch('use', 'Hold a festival for the comet that always comes back.', culture=15000, happyturns=15),
      ],
      sources='Chinese record of 240 BC; Bayeux Tapestry (1066 apparition); Halley, Synopsis of the Astronomy of Comets '
              '(1705); Palitzsch, 25 Dec 1758; Giotto 13/14 Mar 1986 (UTC date varies), 596 km, nucleus ~15 x 7-10 km, '
              'darker than coal (ESA); aphelion ~35 AU, beyond Neptune.',
      summary='let it go (+5 happy, +1 commerce on plot) / ride the nucleus (2 Great Scientists; gold) / comet festival (culture, festival)')

story('ARROKOTH', 'Arrokoth', 'Kuiper belt', 'TECH_COSMIC_PERSPECTIVE',
      news='The %s1_civ_adjective colonists of %s2_city have reached Arrokoth, the most distant world ever explored.',
      text='In 2014 the New Horizons team searched with the Hubble telescope for a small world the spacecraft could '
           'reach after Pluto, and found one more than six billion kilometres from the Sun. On 1 January 2019 New '
           'Horizons flew past it: two reddish lobes, about 36 kilometres end to end, joined at a narrow neck as if '
           'two snowballs had drifted together and touched. Scientists think they merged gently while the planets '
           'were still forming. Its name, Arrokoth, is a Powhatan word for the sky, given with the consent of Powhatan '
           'elders. No spacecraft has explored a more distant world. %s2_city now stands beside it.',
      choices=[
          ch('keep', 'Leave it exactly as it formed, the oldest untouched thing we know.', happy=5),
          ch('study', 'Study it grain by grain. It remembers how worlds are born.', spec=[(GS, 2)]),
          ch('use', 'Make it the waymark of every voyage outward, sung by our poets.', spec=[(GA, 1)], plot=[(COM, 1)]),
      ],
      sources='Hubble search 2014 (2014 MU69); New Horizons flyby 1 Jan 2019; contact binary ~36 km (NASA/JHUAPL); '
              'gentle merger (Stern et al., Science 2019; McKinnon et al. 2020) - inference ("scientists think"); name '
              'approved Nov 2019 with the consent of Powhatan elders (NASA). Lobe names and exact flyby distance '
              'left out.',
      summary='leave it as formed (+5 happy) / grain by grain (2 Great Scientists) / waymark (Great Artist, +1 commerce on plot)')


# ====================================================================================== EMITTERS
def ttype(s):
    return 'EVENTTRIGGER_HZ_AV_' + s['name']


def etype(s, i):
    return 'EVENT_HZ_AV_%s_%d' % (s['name'], i)


def feature(s):
    return 'FEATURE_PLATY_HZ_NW_' + s['name']


def landmark(s):
    """The wonder's own Wonder of Nature building (batch AB); its PrereqOrFeature puts the wonder in the city's radius."""
    return 'BUILDING_HZ_WONDER_OF_NATURE_' + s['name']


def art_id(s):
    return 'hz_av_' + s['name'].lower()


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_AV_' + s['name']


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_AV_%s_1' % s['name']


def k_desc(s, i):
    return 'TXT_KEY_EVENT_HZ_AV_%s_%d' % (s['name'], i)


def emit_trigger(s):
    L = ['\t\t<EventTriggerInfo>',
         '\t\t\t<Type>%s</Type>' % ttype(s),
         '\t\t\t<WorldNewsTexts>',
         '\t\t\t\t<Text>%s</Text>' % k_news(s),
         '\t\t\t</WorldNewsTexts>',
         '\t\t\t<TriggerTexts>',
         '\t\t\t\t<TriggerText>',
         '\t\t\t\t\t<Text>%s</Text>' % k_text(s),
         '\t\t\t\t\t<Era>NONE</Era>',
         '\t\t\t\t</TriggerText>',
         '\t\t\t</TriggerTexts>',
         '\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(s),
         '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>',
         '\t\t\t<iWeight>%d</iWeight>' % WEIGHT,
         '\t\t\t<BuildingsRequired>',
         '\t\t\t\t<Building>%s</Building>' % landmark(s),
         '\t\t\t</BuildingsRequired>',
         '\t\t\t<iNumBuildings>1</iNumBuildings>',
         '\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>',
         '\t\t\t<FeaturesRequired>',
         '\t\t\t\t<FeatureType>%s</FeatureType>' % feature(s),
         '\t\t\t</FeaturesRequired>',
         '\t\t\t<Events>']
    for i in range(1, len(s['choices']) + 1):
        L.append('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    L += ['\t\t\t</Events>',
          '\t\t\t<AndPreReqs>',
          '\t\t\t\t<PrereqTech>%s</PrereqTech>' % s['tech'],
          '\t\t\t</AndPreReqs>',
          '\t\t\t<bPickCity>1</bPickCity>',
          '\t\t\t<PythonCanDo>%s</PythonCanDo>' % PYCANDO,
          '\t\t</EventTriggerInfo>']
    return L


def emit_event(s, i, e):
    L = ['\t\t<EventInfo>', '\t\t\t<Type>%s</Type>' % etype(s, i), '\t\t\t<Description>%s</Description>' % k_desc(s, i),
         '\t\t\t<bPickCity>1</bPickCity>']
    a = L.append
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('anger'):
        a('\t\t\t<iHurryAnger>%d</iHurryAnger>' % e['anger'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('spec'):
        a('\t\t\t<FreeSpecialistCounts>')
        for sp, n in e['spec']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if e.get('plot'):
        a('\t\t\t<PlotExtraYields>')
        for y, n in e['plot']:
            a('\t\t\t\t<PlotExtraYield>')
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</PlotExtraYield>')
        a('\t\t\t</PlotExtraYields>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news'))
        out.append((k_text(s), s['text'], 'body'))
        for i, e in enumerate(s['choices'], 1):
            out.append((k_desc(s, i), e['desc'], 'button'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/AW/_work/gen_aw.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch AW (round 6 Atlas): Voices of the wild, Solar System - one story per space natural '
            'wonder, for the civilization that holds its plot (the nearest city receives the effects). Pure XML. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch AW (round 6 Atlas): the three choices of each space natural wonder story. Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        trig.append('\t\t<!-- %s (%s) -->' % (s['display'].replace("'", ''), s['body']))
        trig.extend(emit_trigger(s))
        evs.append('\t\t<!-- %s -->' % s['display'].replace("'", ''))
        for i, e in enumerate(s['choices'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t= hz_nw_%s\tSquare 256x256 crop of the discovery picture of %s (%s), centred on the '
                   'wonder itself. Used by %s; file Art/Event_Images/Horizons/%s.dds.' % (
                       art_id(s), s['name'].lower(), s['display'], s['body'], ttype(s), art_id(s)))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AW_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AW_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AW_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_AW.tsv'), art)


# ====================================================================================== SELF-CHECKS
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BANNED = ('alien', 'extraterrestrial', 'warp', 'faster than light', 'hyperspace', 'wormhole', 'interstellar', 'magic',
          'teleport', 'discovered by')


def check():
    p = []
    seen = set()
    for k, eng, kind in texts():
        if k in seen:
            p.append('duplicate key ' + k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            p.append(k + ': non-ASCII')
        for c in '<>&"[]':
            if c in eng:
                p.append('%s: character %r' % (k, c))
        if set(PH.findall(eng)) - ALLOWED[kind]:
            p.append('%s: placeholder not allowed' % k)
        if '%' in PH.sub('', eng):
            p.append(k + ': bare percent')
        if '  ' in eng or eng != eng.strip():
            p.append(k + ': whitespace')
        n = len(eng.split())
        if kind == 'body' and not (60 <= n <= 120):
            p.append('%s: body %d words (want 60-120)' % (k, n))
        if kind == 'body' and '%s2_city' not in eng:
            p.append(k + ': body does not name the city')
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            p.append('%s: button %d words or no full stop' % (k, n))
        for w in BANNED:
            if re.search(r'\b%s' % re.escape(w), eng.lower()):
                p.append('%s: banned phrase %r' % (k, w))
    if len(STORIES) != 18 or len(set(s['name'] for s in STORIES)) != 18:
        p.append('want 18 distinct stories')
    for s in STORIES:
        key = [w for w in s['display'].replace("'s", '').lower().split() if len(w) > 4 and w not in ('crater', 'basin')]
        if not all(w in s['text'].lower() for w in key):
            p.append(s['name'] + ': the wonder is not named in its texts')
        kinds = [c['kind'] for c in s['choices']]
        if sorted(kinds) != ['keep', 'study', 'use']:
            p.append('%s: choice kinds %s' % (s['name'], kinds))
        for i, c in enumerate(s['choices'], 1):
            cost = (c.get('gold') or 0) < 0 or c.get('anger') or (c.get('health') or 0) < 0 or (c.get('happy') or 0) < 0
            if c['kind'] == 'keep' and (cost or c.get('culture') or c.get('gold')):
                p.append('%s_%d: the keep choice must cost nothing and carry no culture or gold' % (s['name'], i))
            if c.get('rgold') and not c.get('gold'):
                p.append('%s_%d: iRandomGold without iGold' % (s['name'], i))
            for y, n in c.get('plot') or []:
                if n != 1:
                    p.append('%s_%d: plot yield must be +1' % (s['name'], i))
            for sp, n in c.get('spec') or []:
                if not (1 <= n <= 2):
                    p.append('%s_%d: specialist count %d' % (s['name'], i, n))
            if c.get('happy') and not (4 <= c['happy'] <= 6) or c.get('health') and not (3 <= abs(c['health']) <= 6):
                p.append('%s_%d: happy/health outside the late-game band' % (s['name'], i))
    return p


def table():
    rows = ['| Wonder | Body | Tech | Choices |', '|---|---|---|---|']
    for s in STORIES:
        rows.append('| %s | %s | %s | %s |' % (s['display'], s['body'], s['tech'][5:], s['summary']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    bw = [len(s['text'].split()) for s in STORIES]
    print('stories %d, events %d, text keys %d; body words min %d max %d mean %.0f' % (
        len(STORIES), sum(len(s['choices']) for s in STORIES), len(texts()), min(bw), max(bw), sum(bw) / float(len(bw))))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for x in probs:
            print('  - ' + x)
        sys.exit(1)
    print('self-check OK')
