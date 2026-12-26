# -*- coding: ascii -*-
"""Generator for round-15 batch LW (The Long Voyages: World Wonders and the team project) - r15-xml, 2026-12-06.

    python gen_lw.py

ONE table (below) holds every name, number and text of the batch: 5 World Wonders and 1 team project of
plan\\items_r15.tsv. emit_r15x.py (identical copy in LH and LW) writes the XML, the texts and _work\\art_LW.tsv and
runs the batch's own checks (World Wonder value 1.0-1.6 x the era median). Edit here and re-run; never hand-edit the
generated files. Notes and the SOURCE of every fact: _work\\notes_LW.md (pages kept in _work\\src).

Python reads one Type of this batch: PROJECT_HZ_LV_ATLAS - the Voyages tab (batch LO, HzVoyagesScreen.py PLANETS /
_atlas, decision 16 a) calls CyTeam.getProjectCount while it draws and then lists each star's planets as known on
Earth in 2026. Its own XML effects stand without the Python.
The wonders need an LH building in their city (LH and LW are installed together).
"""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emit_r15x as X  # noqa: E402
from emit_r15x import commerce, blist, specialists, EARTH, SPACE, EVERYWHERE  # noqa: E402

BATCH = 'LW'
TITLE = 'World Wonders and the team project'
ABSENT = {}
LIVING = ['Kennedy', 'Labeyrie', 'Hein', 'Weryk', 'Borisov', 'McComas', 'Sbrogio', 'Quanz']

MA, DUST, LISM, BIO, EXO = ('TECH_HZ_MISSION_AUTONOMY', 'TECH_HZ_INTERSTELLAR_DUST_SHIELDING',
                            'TECH_HZ_LOCAL_INTERSTELLAR_MEDIUM', 'TECH_HZ_ATMOSPHERIC_BIOSIGNATURES',
                            'TECH_HZ_EXOCARTOGRAPHY')
SCI, ENG = 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER'
SPEC = []


def W(**k):
    k.setdefault('cats', EVERYWHERE)
    k.setdefault('gp', None)
    k.setdefault('nuke', True)
    k.setdefault('props', [])
    k['kind'] = 'WW'
    SPEC.append(k)


# ------------------------------------------------------------------ Mission Autonomy (171, Transhuman)
W(key='HZ_LV_PROJECT_LYRA', name='Project Lyra', tech=MA, adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LV_AUTONOMY_TESTBED']))],
  eff=[('CommerceChanges', commerce(0, 170, 15)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalCommerceModifiers', commerce(0, 3))],
  gp=(SCI, 3), props=[('EDUCATION', 10)], flav=[('SCIENCE', 6)],
  summary='+170 research, +15 culture, +10 percent research, +3 percent research in every city, Great Scientist '
          'points, education 10; needs a Flight Autonomy Testbed in the city',
  pedia="On 19 October 2017 a survey telescope on Haleakala in Hawaii found an object moving too fast to be bound "
        "to the Sun: 1I/'Oumuamua, the first known visitor from another star, already outbound some forty days after "
        "its closest pass by the Sun. Within weeks the Initiative for Interstellar Studies, a small institute in "
        "Britain, began Project Lyra to ask whether a spacecraft could still catch it. The answer was yes, though "
        "hard: a powered swing past Jupiter, perhaps a dive close by the Sun, and more than twenty years of flight. "
        "In 2019 a second visitor, the comet 2I, was found, and the study turned to it and to visitors not yet "
        "seen. No such mission has flown. Here it flies at last: a fast probe kept ready for launch the moment a "
        "visitor is found, which must decide for itself how to meet a body no one has seen up close.",
  strategy="A probe kept ready to chase visitors from other stars brings much research, a research bonus in its city "
           "and a small one in every city, and Great Scientists. It needs a Flight Autonomy Testbed in the city.",
  icon='A small fast probe with a heat shield at its nose racing after a dark elongated tumbling rock against the '
       'stars. Black, gold foil and rust red.',
  splash='Deep black space beside a huge banded Jupiter: a small gold-foiled probe behind a white dish-shaped heat '
         'shield fires its engine as it swings past the planet, while far ahead a faint reddish elongated rock '
         'tumbles away among the stars. Black, gold, cream bands and rust red.')

# ------------------------------------------------------------------ Interstellar Dust Shielding (173, Transhuman)
W(key='HZ_LV_PROJECT_HYPERION', name='Project Hyperion', tech=DUST, adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 3),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LV_DUST_RANGE']))],
  eff=[('CommerceChanges', commerce(0, 0, 175)), ('iHappiness', 3), ('iGlobalHappiness', 1)],
  gp=(ENG, 4), props=[('TOURISM', 10)], flav=[('CULTURE', 5), ('GROWTH', 3)],
  summary='+175 culture, +3 happiness, +1 happiness in every city, Great Engineer points, tourism 10; needs a '
          'Hypervelocity Dust Range in the city',
  pedia="How would a thousand people live, raise children and keep their skills for centuries in a ship between "
        "the stars? Project Hyperion began in 2011 as a study of crewed interstellar ships and their populations, "
        "and its team later joined the Initiative for Interstellar Studies. In 2024 that institute opened a design "
        "competition for architects, engineers and social scientists working together: a generation ship for a "
        "journey of 250 years to a habitable planet, home to a thousand people, give or take five hundred, with "
        "gravity made by rotation, closed cycles of food, water and air, and ways to hand down knowledge and "
        "culture. In July 2025 first place went to an Italian team for Chrysalis, a ship of modular shells under a "
        "great dome, whose crew would first train together in Antarctica. Project Hyperion here is such a design "
        "carried through: a town built to be lived in for centuries.",
  strategy="The design of a town meant to be lived in for centuries brings culture and Great Engineers and makes "
           "every city a little happier. It needs a Hypervelocity Dust Range in the city.",
  icon='A long cylindrical ship of stacked ring-shaped modules with a glass dome at its bow, green gardens glowing '
       'inside the dome. Silver, glass blue and garden green.',
  splash='A cutaway of a vast slowly turning generation ship among the stars: under a great glass dome terraced '
         'gardens, small houses and a school on a curved ground, children and old people walking together, while the '
         'ring modules behind stretch into the dark. Garden green, warm white light, silver hull and black space.')

# ------------------------------------------------------------------ Local Interstellar Medium (173, Transhuman) - space
W(key='HZ_LV_IMAP', name='Interstellar Mapping and Acceleration Probe', tech=LISM, adv='ADVISOR_SCIENCE', cats=SPACE,
  sizes=(1, 0, 0, 2),
  space='R9 Transhuman World Wonder: flat commerce 190 of 240, percent 10 local / 3 global, 2 specialists',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LV_HELIOPAUSE_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 160, 30)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalCommerceModifiers', commerce(0, 3)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=(SCI, 3), flav=[('SCIENCE', 6)],
  summary='space: +160 research, +30 culture, +10 percent research, +3 percent research in every city, 2 Scientist '
          'slots, Great Scientist points; needs a Heliopause Observatory in the city',
  pedia="The Interstellar Mapping and Acceleration Probe is a NASA mission, selected in 2018, that was launched on "
        "24 September 2025 towards the first Lagrange point, about one and a half million kilometres from the Earth "
        "towards the Sun. It spins slowly and carries ten instruments. Three of them catch the neutral atoms that "
        "fly in from the boundary of the heliosphere and turn them into maps of that distant edge, with far more "
        "collecting power than IBEX had; the mission is also to find what makes the bright ribbon IBEX discovered. "
        "Others measure the solar wind and the particles it accelerates, and a dust instrument built in Boulder "
        "counts the grains that drift in from between the stars. Here the probe and its successors are run from a "
        "space city, and every chart of the medium a ship must cross is drawn from their data.",
  strategy="The observatory that maps the boundary of the Sun's wind brings much research to its space city, a "
           "small research bonus to every city and Great Scientists. It needs a Heliopause Observatory in the city.",
  icon='A flat spinning disk-shaped spacecraft bristling with small sensor heads, seen against a glowing ring-shaped '
       'band of light. White, silver and violet.',
  splash='A flat drum-shaped spacecraft spinning in sunlight between a bright Sun and a small blue Earth, its many '
         'sensor heads pointing outward, while across the black sky behind it a faint glowing ribbon of violet light '
         'arcs through the stars. White, silver, violet and black.')

# ------------------------------------------------------------------ Atmospheric Biosignatures (182, Galactic) - space
W(key='HZ_LV_LIFE_INTERFEROMETER', name='Large Interferometer for Exoplanets', tech=BIO, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 0, 0, 3),
  space='R9 Stellar World Wonder: flat commerce 290 of 360, percent 15 local / 3 global',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LV_EARTHSHINE_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 250, 40)), ('CommerceModifiers', commerce(0, 15)),
       ('GlobalCommerceModifiers', commerce(0, 3))],
  gp=(SCI, 4), flav=[('SCIENCE', 6)],
  summary='space: +250 research, +40 culture, +15 percent research, +3 percent research in every city, Great '
          'Scientist points; needs an Earthshine Observatory in the city',
  pedia="No telescope yet can read the air of a rocky planet like the Earth around another star. In 2017 an "
        "international collaboration led from ETH Zurich began work on the Large Interferometer for Exoplanets, a "
        "proposed mission of five spacecraft flying in formation: four collectors in one plane send their light to "
        "a fifth that combines it so that the light of the star cancels out and the faint warmth of its planets "
        "remains. Working in the mid-infrared, where rocky planets glow and gases such as carbon dioxide, water, "
        "ozone and methane leave their marks, it is meant to find rocky planets in the habitable zones of nearby "
        "stars and take the spectra of dozens of them. It builds on earlier designs, ESA's Darwin and NASA's "
        "Terrestrial Planet Finder, that were never built, and it is still a proposal, not an approved mission. "
        "Here it flies, and reads the air of the worlds the ships may one day reach.",
  strategy="A flotilla that reads the air of rocky planets brings much research to its space city, a small research "
           "bonus to every city and Great Scientists. It needs an Earthshine Observatory in the city.",
  icon='Four small telescope spacecraft in a square formation sending thin beams to a fifth spacecraft at the '
       'centre. Gold, white and infrared red on black.',
  splash='Five spacecraft flying in a wide formation far from the Sun: four gold-foiled telescopes in one plane send '
         'thin glowing beams to a fifth at their centre, and in a corner of the sky a small pale planet beside a '
         'bright star. Gold, white, deep red glow and black.')

# ------------------------------------------------------------------ Exocartography (183, Galactic) - space
W(key='HZ_LV_EXO_EARTH_IMAGER', name='Exo-Earth Imager', tech=EXO, adv='ADVISOR_SCIENCE', cats=SPACE,
  sizes=(1, 0, 0, 3),
  space='R9 Stellar World Wonder: flat commerce 310 of 360, percent 10 local / 3 global, 2 specialists',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LV_LIGHT_CURVE_WORKS']))],
  eff=[('CommerceChanges', commerce(0, 210, 100)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalCommerceModifiers', commerce(0, 3, 3)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=(SCI, 2), flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='space: +210 research, +100 culture, +10 percent research, +3 percent research and culture in every city, '
          '2 Scientist slots, Great Scientist points; needs a Light Curve Works in the city',
  pedia="In 1999 a French astronomer proposed an Exo-Earth Imager, at a conference on interferometry at Dana Point "
        "in California and in the journal Science: a hypertelescope of 150 mirrors, each three metres across, flying in space with "
        "separations of up to 150 kilometres. Its light, combined by the densified-pupil method he had published "
        "three years before, would form a true image of a planet beside another star; half an hour of exposure, he "
        "argued, would show green patches like the Amazon basin on a planet ten light years away. Nothing so large "
        "has flown, though smaller instruments of the kind have been tried on the ground and proposed for space. "
        "The Exo-Earth Imager here is that flotilla built at last and turned on the stars of the Voyage. Where a "
        "single point of light gave rough maps, it watches a world turn for years and draws the first charts of "
        "its face.",
  strategy="A flotilla of mirrors that draws the faces of other worlds brings research and culture to its space city "
           "and a small bonus of both to every city. It needs a Light Curve Works in the city.",
  icon='A wide ring of many small round mirrors floating in space around a single bright point, a tiny pale grey '
       'planet image at the focus. Silver, black and pale grey.',
  splash='Seen from a control habitat window: a vast loose ring of tiny glinting mirrors spread across black space, '
         'and on a large screen in the foreground the first blurred image of a distant planet as a pale disc with a '
         'few lighter and darker smudges. Black, silver glints, grey screen glow and warm cabin light.')

# ------------------------------------------------------------------ the team project (183, Galactic)
PROJECTS = [dict(
    key='HZ_LV_ATLAS', project=True, name='Atlas of the Daughter Worlds', tech=EXO, cats=EVERYWHERE,
    eff=[('CommerceModifiers', commerce(0, 0, 8)), ('iGlobalHappiness', 1)],
    summary='team project: +8 percent culture in every city, +1 happiness in every city; Python (LO, decision 16 a): '
            'once your team has it, each star\'s card in the Voyages tab lists its planets as known on Earth in 2026, '
            'confirmed or candidate',
    pedia="Every star a ship is bound for deserves a chart. The Atlas of the Daughter Worlds gathers what is known of "
          "each target: the distance of the star, measured again from both ends of a long baseline; its planets, "
          "confirmed or still candidates, with their years, their masses and what can be told of their air; the "
          "maps drawn from light curves where a planet's face can be read; and, once they come, the colonies' own "
          "first reports, kept beside the predictions they confirmed or overturned. Nothing in it is decorated: a "
          "candidate stays a candidate until a measurement says otherwise. Copies go to every school and every "
          "city, so that the children who will one day read the messages from the daughter worlds already know the "
          "skies those messages describe. No project of this name exists; it is the sober sum of the sciences of "
          "the Voyage.",
    strategy="A team project that charts the planets of the near stars adds culture and a little happiness in every "
             "city. Once your team has it, each star's card in the Voyages tab lists its planets as the "
             "astronomers of our own time know them, each marked confirmed or candidate.",
    icon='A thick open atlas whose pages show a small red star circled by planet orbits, one orbit dotted as a '
         'candidate. Parchment, deep blue and red.')]


if __name__ == '__main__':
    sys.exit(X.run(sys.modules[__name__]))
