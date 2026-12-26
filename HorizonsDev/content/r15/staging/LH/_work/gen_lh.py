# -*- coding: ascii -*-
"""Generator for round-15 batch LH (The Long Voyages: the home side of the programme) - r15-xml, 2026-12-06.

    python gen_lh.py

ONE table (below) holds every name, number and text of the batch: 8 buildings and 2 National Wonders of
plan\\items_r15.tsv. emit_r15x.py (identical copy in LH and LW) writes the XML, the texts and _work\\art_LH.tsv and
runs the batch's own checks. Edit here and re-run; never hand-edit the generated files. Notes, numbers against the
live neighbours and the SOURCE of every fact: _work\\notes_LH.md (pages kept in _work\\src).

Python reads one Type of this batch: BUILDING_HZ_LV_LONG_WATCH_RECEIVER (PYTHON_SPEC_R15 5: CyPlayer.hasBuilding at
the moment of a burst, bursts x 1.5). Nothing else of LH is read by Python.
"""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emit_r15x as X  # noqa: E402
from emit_r15x import commerce, yields, blist, specialists, EARTH, SPACE, EVERYWHERE  # noqa: E402

BATCH = 'LH'
TITLE = 'the home side of the programme'
ABSENT = {}          # plan rows deliberately not written: none
PROJECTS = []
# living people the sources name: no text may name them (AUTHOR_BRIEF_R15 3)
LIVING = ['Kennedy', 'Cerf', 'Lauer', 'Cowan', 'Joshi', 'Haberle', 'Labeyrie', 'Stern']

MA, DTN, DUST, LISM, BIO, EXO, WAIT, PAR, RED = (
    'TECH_HZ_MISSION_AUTONOMY', 'TECH_HZ_DELAY_TOLERANT_NETWORKING', 'TECH_HZ_INTERSTELLAR_DUST_SHIELDING',
    'TECH_HZ_LOCAL_INTERSTELLAR_MEDIUM', 'TECH_HZ_ATMOSPHERIC_BIOSIGNATURES', 'TECH_HZ_EXOCARTOGRAPHY',
    'TECH_HZ_WAIT_CALCULATION', 'TECH_HZ_DEEP_SPACE_PARALLAX', 'TECH_HZ_RED_DWARF_HABITABILITY')
SCI, ENG = 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER'
RELAY = 'BUILDING_HZ_LV_CUSTODY_RELAY'

SPEC = []


def B(**k):
    k.setdefault('cats', EVERYWHERE)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('props', [])
    k.setdefault('gates', [])
    SPEC.append(k)


# ------------------------------------------------------------------ Mission Autonomy (171, Transhuman)
B(key='HZ_LV_AUTONOMY_TESTBED', kind='REG', name='Flight Autonomy Testbed', tech=MA, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 16)), ('CommerceModifiers', commerce(0, 5)), ('iEspionageDefense', 10)],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 4), ('ESPIONAGE', 1)],
  summary='+16 research, +5 percent research, espionage defence 10, education 6',
  pedia="A craft that is hours or years of light from home cannot wait for orders. In 1999 the probe Deep Space 1 "
        "carried a test of software called Remote Agent, built at NASA's Ames Research Center and the Jet Propulsion "
        "Laboratory: a planner that drew up the craft's activities on board, an executive that carried them out and "
        "a diagnostic system that compared what the sensors reported with a model of the spacecraft. It was the first "
        "system of artificial intelligence to control a spacecraft without human supervision. Engineers presented it "
        "with three simulated failures. It switched a failed electronics unit back on, ignored a sensor that was "
        "giving false readings and worked around a thruster stuck in the off position. A flight autonomy testbed is "
        "where such software earns trust: a copy of a ship's computers in a sealed room, fed with faults year after "
        "year until its decisions can be relied on far beyond any help.",
  strategy="A sealed room where flight software is fed with faults until it can be trusted adds research and a "
           "research bonus, and makes the city harder for spies. Project Lyra needs one in its city.",
  icon='A small gold-foiled probe on a test stand inside a glass-walled clean room, a cable bundle running from it to a '
       'bank of glowing screens. Gold, white and pale green screen light.')

# ------------------------------------------------------------------ Delay-Tolerant Networking (172, Transhuman)
B(key='HZ_LV_CUSTODY_RELAY', kind='REG', name='Custody Relay Node', tech=DTN, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(0, 10, 25)), ('CommerceModifiers', commerce(0, 0, 5))],
  props=[('EDUCATION', 4)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+10 research, +25 culture, +5 percent culture, education 4',
  pedia="The Internet assumes that a path from sender to receiver exists while they talk. Between the planets it "
        "rarely does. In April 2007 a research group of the Internet's engineers published RFC 4838, an architecture "
        "for delay-tolerant networking that grew out of the plans for an Interplanetary Internet, and in November RFC "
        "5050 set out its Bundle Protocol. Messages travel as bundles, kept at each node until the next link opens. A "
        "sender may ask for custody transfer: a node that accepts a bundle takes over the duty to deliver it, and the "
        "sender may forget it. The protocol was first tried in space in 2008, aboard a small British satellite and "
        "aboard the comet probe Deep Impact. A custody relay node is a vault of such bundles, a station that promises "
        "to keep every letter, picture and record for as long as it must wait.",
  strategy="A station that keeps messages for as long as they must wait adds culture, a culture bonus and a little "
           "research. The Long Watch Receiver needs one in its city.",
  icon='A squat round vault door set in a concrete wall, a small dish antenna on its roof and a stack of sealed '
       'message canisters beside it. Concrete grey, brass and deep blue.')

# ------------------------------------------------------------------ Interstellar Dust Shielding (173, Transhuman)
B(key='HZ_LV_DUST_RANGE', kind='REG', name='Hypervelocity Dust Range', tech=DUST, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('YieldChanges', yields(0, 8)), ('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(0, 15))],
  props=[('EDUCATION', 4)], flav=[('PRODUCTION', 4), ('SCIENCE', 3)],
  summary='+8 production, +5 percent production, +15 research, education 4',
  pedia="A ship crossing the gap between the stars at a few percent of the speed of light meets every grain of dust "
        "as a shell. To learn what fast grains do, laboratories fire them one by one at targets. At the Max Planck "
        "Institute for Nuclear Physics in Heidelberg a Van de Graaff accelerator of two million volts charges grains "
        "between a twentieth of a micrometre and five micrometres across and drives them at up to eighty kilometres "
        "a second, to calibrate the dust detectors of spacecraft. In 2012 the Colorado Center for Lunar Dust and "
        "Atmospheric Studies in Boulder described a machine of three million volts that sends grains of iron to "
        "more than fifty kilometres a second. A dust range carries that work on: long evacuated tubes, grains made "
        "to stand for the dust between the stars, and plates of shielding that come out pitted and are weighed, "
        "measured and made again.",
  strategy="A range that fires grains of dust at shielding plates adds production, a production bonus and research. "
           "Project Hyperion needs one in its city.",
  icon='A long horizontal steel accelerator tube on stands ending at a thick target plate peppered with tiny bright '
       'craters. Steel grey, copper and white sparks.')

B(key='HZ_LV_HELIOPAUSE_OBSERVATORY', kind='REG', name='Heliopause Observatory', tech=LISM, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  space='R9 Transhuman ordinary: commerce 30 of 60, production 0 of 15, happiness + health 0 of 5, 1 specialist, '
        'one percent modifier of 3',
  eff=[('CommerceChanges', commerce(0, 30)), ('CommerceModifiers', commerce(0, 3)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  flav=[('SCIENCE', 5)],
  summary='space: +30 research, +3 percent research, 1 Scientist slot',
  pedia="The Sun blows a wind of charged gas that carves a bubble in the gas between the stars; its edge is the "
        "heliopause. Voyager 1 crossed it on 25 August 2012, about 121 times the Earth's distance from the Sun, and "
        "Voyager 2 on 5 November 2018. The proof came from the plasma wave instrument of Voyager 1, which in April "
        "2013 heard the gas outside ringing at a pitch that meant eighty times more electrons. Since 2008 the satellite IBEX "
        "has mapped the boundary from Earth orbit by the atoms it sends back, and found a bright ribbon no model "
        "had predicted. A heliopause observatory keeps that watch.",
  strategy="An observatory of the edge of the Sun's wind adds research and a place for a scientist to a space city. "
           "The Interstellar Mapping and Acceleration Probe needs one in its city.",
  icon='A drum-shaped space observatory with long thin wire antennas and a single dish, facing a faint glowing curved '
       'boundary of gas. Silver, white and violet glow on black.')

# ------------------------------------------------------------------ Atmospheric Biosignatures (182, Galactic)
B(key='HZ_LV_EARTHSHINE_OBSERVATORY', kind='REG', name='Earthshine Observatory', tech=BIO, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 35)), ('CommerceModifiers', commerce(0, 5))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 5)],
  summary='+35 research, +5 percent research, education 8',
  pedia="The dark part of a young Moon is not quite dark: it is lit by sunlight reflected from the Earth. That "
        "earthshine carries the spectrum of the whole Earth seen as one point of light, as a distant observer would "
        "see our planet. In 2002 two teams published such spectra measured from the ground. Both found ozone, oxygen "
        "and water vapour. Both looked for the red edge, the sharp rise in reflected light near 700 nanometres that "
        "green leaves cause: one called its signal not conclusive, the other measured a weak, changing signal and "
        "took it for vegetation. An earthshine observatory goes on measuring the one living world we know as if it "
        "were a stranger, so that the instruments built for other worlds learn what life looks like from far away.",
  strategy="An observatory that studies the Earth as a single point of light adds research and a research bonus. "
           "The Large Interferometer for Exoplanets needs one in its city.",
  icon='A telescope dome at night aimed at a thin crescent Moon whose dark part glows faintly blue, a rainbow '
       'spectrum strip floating beside it. Night blue, silver and rainbow colours.')

# ------------------------------------------------------------------ Exocartography (183, Galactic)
B(key='HZ_LV_LIGHT_CURVE_WORKS', kind='REG', name='Light Curve Works', tech=EXO, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 30, 15)), ('CommerceModifiers', commerce(0, 5))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 5), ('CULTURE', 2)],
  summary='+30 research, +15 culture, +5 percent research, education 8',
  pedia="A planet of another star is, for any telescope yet planned, a single point of light. Yet the point changes "
        "as the world turns: brighter when a cloudy face swings into view, darker over the sea. In 2008 the Deep "
        "Impact spacecraft, on its extended EPOXI mission, watched the Earth from far out in space as if it were "
        "such a planet, recording its light in seven colours through two whole days. Astronomers who analysed the "
        "curves found that almost all the changes of colour came from just two patterns, and from them drew maps of "
        "the Earth around its axis on which continents and oceans could be told apart, published in 2009 as Alien "
        "Maps of an Ocean-Bearing World. A light curve works makes that method a trade: years of brightness "
        "readings from one point, unfolded into charts of lands nobody has seen.",
  strategy="A workshop that turns the flicker of a single point of light into maps adds research, culture and a "
           "research bonus. The Exo-Earth Imager needs one in its city.",
  icon='A wavy line graph of brightness drawn on a dark screen, unrolling into a small globe with blue oceans and '
       'brown continents. Dark blue, white line, ocean blue and earth brown.')

# ------------------------------------------------------------------ Deep-Space Parallax (184, Galactic)
B(key='HZ_LV_PARALLAX_BASELINE', kind='REG', name='Parallax Baseline Station', tech=PAR, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  space='R9 Stellar ordinary: commerce 60 of 90, production 0 of 25, happiness + health 0 of 5, 1 specialist',
  eff=[('CommerceChanges', commerce(0, 60)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  flav=[('SCIENCE', 5)],
  summary='space: +60 research, 1 Scientist slot',
  pedia="Seen from two places, a near star shifts against the far ones, and the shift gives its distance. Since "
        "1838 astronomers have measured it from opposite sides of the Earth's orbit, half a year apart. On 23 April "
        "2020 the New Horizons spacecraft, 47 times the Earth's distance from the Sun, photographed Proxima Centauri "
        "and Wolf 359 on the same day as telescopes on Earth. Laid side by side, the pictures showed both stars "
        "plainly moved: a parallax seen between two observers at once. A parallax baseline station keeps a partner "
        "telescope far out in the Solar System and reads the near stars from both ends.",
  strategy="A partner telescope far out in the Solar System adds research and a place for a scientist to a space "
           "city.",
  icon='Two small telescopes at the two ends of a long dotted line, one beside a blue planet and one far away, both '
       'aimed at a single red star. Black, white, blue and red.')

# ------------------------------------------------------------------ Red Dwarf Habitability (184, Galactic)
B(key='HZ_LV_TERMINATOR_LAB', kind='REG', name='Terminator Climate Laboratory', tech=RED, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 40)), ('iHealth', 2)],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 5), ('GROWTH', 2)],
  summary='+40 research, +2 health, education 8',
  pedia="Most of the near stars are red dwarfs, and a planet close enough to one to be warm is probably locked with "
        "one face always towards it. Would its air freeze out on the night side? In 1997 a study at NASA's Ames "
        "Research Center found that an atmosphere a tenth as thick as the Earth's could carry enough heat around "
        "such a world to keep it from collapsing. From 2020 the THAI project gave four climate models the same "
        "planet, TRAPPIST-1 e, and published how far their answers differed. The stars themselves are another "
        "danger: in March 2016 Proxima Centauri brightened about sixty-eight times in a superflare. A terminator "
        "climate laboratory runs such models for real worlds along the line between day and night, and its models "
        "of air and water serve the cities at home as well.",
  strategy="A laboratory of the climates of worlds locked to red dwarfs adds research and a little health.",
  icon='A half-lit planet seen edge-on, a glowing red dwarf star at one side and swirling wind arrows crossing from '
       'its bright face to its dark face. Red, amber, white and deep blue.')

# ------------------------------------------------------------------ National Wonders
B(key='HZ_LV_LONG_WATCH_RECEIVER', kind='NW', name='Long Watch Receiver', tech=DTN, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 2), gates=[('PrereqInCityBuildings', blist([RELAY]))],
  eff=[('CommerceChanges', commerce(0, 30, 20)), ('CommerceModifiers', commerce(0, 10))],
  gp=(SCI, 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='+30 research, +20 culture, +10 percent research, Great Scientist points, education 10; needs a Custody '
          'Relay Node in the city. Python: every message from a daughter world brings x 1.5 research while you hold it',
  pedia="When Voyager 2 passed Neptune on 25 August 1989, its radio voice took more than four hours to reach the "
        "Earth and arrived fainter than ever before. To catch its pictures the Deep Space Network did something new "
        "on that scale: it joined several antennas into one, adding their signals together, and borrowed the "
        "twenty-seven dishes of the Very Large Array in New Mexico for the purpose. Arraying became a habit of the "
        "network, and a few years later it rescued much of the Galileo mission to Jupiter, whose main antenna "
        "failed to open. The Long Watch Receiver is that idea grown into an institution: a field of dishes and "
        "laser telescopes linked as one, whose staff wait for years for messages they know are coming and must "
        "not miss.",
  strategy="A national array that listens for the daughter worlds adds research, culture and Great Scientists. While "
           "you hold it, every message from one of your colonies brings half as much research again.",
  icon='A field of many white radio dishes all tilted to the same point of the sky, one thin green laser beam rising '
       'among them. White, green and night blue.')

B(key='HZ_LV_WAIT_BUREAU', kind='NW', name='Wait Calculation Bureau', tech=WAIT, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 2),
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(0, 60)), ('CommerceModifiers', commerce(0, 5))],
  gp=(ENG, 3), props=[('EDUCATION', 10)], flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+60 research, +5 percent research, +5 percent production, Great Engineer points, education 10',
  pedia="If ships keep getting faster, a ship sent too early may be overtaken on the way by one sent later. In 2006 "
        "a paper in the Journal of the British Interplanetary Society turned that worry into arithmetic. If the "
        "speed of travel grows by a steady share each year, there is one moment of departure that overtakes every "
        "earlier launch and is never overtaken by a later one; for a journey of six light years, growing at about "
        "1.4 percent a year, the paper put it about 635 years ahead. It called the temptation to wait for ever the "
        "incentive trap of progress. A Wait Calculation Bureau keeps that arithmetic for a whole programme: it "
        "follows the progress of engines, the cost of every year of delay and the patience of the people who must "
        "pay for the ships, and it says, once a generation, whether this is the year to go.",
  strategy="The office that decides when a ship should leave adds research, a production and research bonus and "
           "Great Engineers.",
  icon='An hourglass standing on a chart of rising curves, a tiny starship silhouette drawn where the curves cross. '
       'Brass, parchment and dark blue.')


if __name__ == '__main__':
    sys.exit(X.run(sys.modules[__name__]))
