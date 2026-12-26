# -*- coding: ascii -*-
"""Generator for Horizons batch JI (round 14 "Cavalcade"): the thread "the Instrument" - scientific instrument makers.

    python gen_ji.py

ONE table (below) holds every name, number and text of the batch. It writes (through emit_r14t.py, which holds no
names, numbers or texts): Modules/Horizons/Horizons_JI_CIV4BuildingInfos.xml (10 ordinary, 2 World Wonders, capstone),
XML/GameText/Modules/Horizons/Horizons_JI_CIV4GameText.xml (buildings + the four texts of the 5 technologies),
techs_JI.tsv, art_JI.tsv. Prices: content/r14/tools/cost_r14.py at every run (plan cost_col). Never hand-edit the XML.
Pattern: HZ/staging/RK/_work/gen_rk.py (round 11, the Kiln). Sources: notes_JI.md section 4.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emit_r14t as X  # noqa: E402
from emit_r14t import (EARTH, commerce, yields, blist, gbec, amount, specialists, bonuses, props,  # noqa: E402,F401
                       domain_xp, bprod, tech_commerce)

CODE, TITLE = 'JI', 'the Instrument'
PLAN = X.plan_techs(CODE)
IW, DE, MS, CH, SPM = ('TECH_HZ_INSTRUMENT_WORKSHOPS', 'TECH_HZ_DIVIDING_ENGINE', 'TECH_HZ_MASS_SPECTROMETRY',
                       'TECH_HZ_CHROMATOGRAPHY', 'TECH_HZ_SCANNING_PROBE_MICROSCOPY')
SCI, ENG = 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER'
METAL_WARES = ['BONUS_BRASS_WARES', 'BONUS_BRONZE_WARES']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[IW] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GOLD:2', '',
    'Geoffrey Chaucer, A Treatise on the Astrolabe (1391), prologue; wording of W. W. Skeat\'s edition, The Complete '
    'Works of Geoffrey Chaucer vol. III (1894), Project Gutenberg ebook 45027 (fetched 2026-12-05 by the reviewer)',
    "An astronomical instrument is only as good as the hands that make it. The astrolabe, a flat model of the sky "
    "engraved in metal, came to the medieval Islamic world from late antiquity, and Muslim astronomers added scales for "
    "azimuth and wrote long treatises on its uses, from finding the hour and the direction of prayer to surveying. "
    "Latin translations carried the instrument and its manuals to Europe, and in 1391 Geoffrey Chaucer wrote a "
    "treatise on it in English for his ten-year-old son. Making such things became a trade of its own: engravers "
    "and brass-workers cut the plates, rules and sights of astrolabes, quadrants and dials, and the magnetic compass, "
    "known on European ships from about 1190, gained a dry pivoted needle and a card around 1300. In the fifteenth "
    "century astronomers such as Regiomontanus built instruments for princes and prelates, and the instrument "
    "workshop took its place beside the printer and the clockmaker in the cities of learning.",
    '"...and yit by diverse rewles, right as diverse pathes leden diverse folk the righte wey to Rome." - Geoffrey '
    'Chaucer, A Treatise on the Astrolabe, 1391',
    "Instrument Workshops bring the Astrolabist's Workshop, the Sundial Maker, the Compass Maker's Shop and "
    "Regiomontanus's Workshop.",
    'A brass astrolabe with a pierced star map on its face, hanging from its ring. Warm brass, dark blue and gold.')
TECHS[DE] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:3', '',
    'William Thomson (Lord Kelvin), lecture "Electrical Units of Measurement", 3 May 1883, Popular Lectures and '
    'Addresses vol. I, p. 73 - wording as en.wikiquote.org prints it (fetched 2026-12-05)',
    "Every measuring instrument depends on its scale, and for centuries the lines on scales and circles were laid out "
    "by hand with compasses and a steady eye. Transversals, the nonius of Pedro Nunes and the vernier of 1631 helped "
    "to read a scale more finely, but not to cut it more truly. The clockmaker Henry Hindley built a circular "
    "dividing engine from a wheel-cutting machine around 1739, the Duc de Chaulnes built two between 1765 and 1768, "
    "and a few years later the London maker Jesse Ramsden built a dividing engine driven by a tangent screw cut on "
    "his own screw-cutting lathe. The Board of Longitude paid for it on condition that it be described in full and "
    "not patented, and Ramsden published its description in 1777, so others could copy and improve it. Graduation by "
    "machine let instruments become smaller without losing accuracy and made precision something that could be "
    "repeated in a workshop rather than achieved once by a master.",
    '"...when you can measure what you are speaking about, and express it in numbers, you know something about '
    'it..." - Lord Kelvin, 1883',
    "Dividing Engine brings the Optician's Shop, the Dividing Room, the Balance Maker, the Precision Instrument Works, "
    "the Dollond Optical Shop and the Instrument Makers' Quarter.",
    'A large brass wheel with fine teeth on its rim, turned by a long screw, a graduated circle beside it. Brass, '
    'steel grey and walnut brown.')
TECHS[MS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_MILITARY:2', '',
    'The Nobel Prize in Chemistry 1922, prize citation for Francis William Aston, nobelprize.org summary page '
    '(fetched 2026-12-05) - an honest epigraph from a primary document',
    "In 1886 Eugen Goldstein saw rays in a discharge tube that ran the other way from cathode rays, through channels "
    "in the cathode; they were beams of positive ions. J. J. Thomson bent such rays with electric and magnetic fields "
    "and, in his book of 1913 on rays of positive electricity, showed how they could serve chemical analysis: ions of "
    "different mass fell on different curves of a photographic plate, and neon made two of them. After the First "
    "World War Francis William Aston, back at the Cavendish Laboratory in Cambridge, built a mass spectrograph that "
    "focused the ions, reported it in 1919 and went on to identify 212 naturally occurring isotopes; Arthur Jeffrey "
    "Dempster devised another form in 1918. Aston found that the masses of isotopes were very nearly whole numbers, "
    "and he received the Nobel Prize in Chemistry in 1922. Weighing single atoms became the basis of isotope "
    "separation, of dating rocks and remains, and of tracing tiny amounts of a substance in a sample.",
    '"For his discovery, by means of his mass spectrograph, of isotopes, in a large number of non-radioactive '
    'elements, and for his enunciation of the whole-number rule." - Nobel citation, 1922',
    "Mass Spectrometry brings the Mass Spectrometry Laboratory, which weighs atoms for research, dating and "
    "the detection of crime.",
    'A curved glass tube between the poles of a horseshoe magnet, thin coloured beams fanning out into separate '
    'arcs. Glass blue, magnet red and violet.')
TECHS[CH] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3', '',
    'The Nobel Prize in Chemistry 1952, prize citation for Archer John Porter Martin and Richard Laurence Millington '
    'Synge, nobelprize.org summary page (fetched 2026-12-05) - an honest epigraph from a primary document',
    "The botanist Mikhail Tsvet, working in Russia and Poland, separated the pigments of leaves in 1900 by washing a "
    "plant extract through a column of powdered calcium carbonate. The chlorophylls and carotenoids travelled at "
    "different speeds and settled in coloured bands, green, orange and yellow, and he named the method chromatography, "
    "colour writing. He described it in 1901 and in print from 1905, but his papers were in Russian and others failed "
    "to repeat his work, and the method was little used for decades. In the early 1940s Archer Martin and Richard Synge, who were "
    "trying to separate the amino acids of wool, invented partition chromatography, in which a substance divides "
    "itself between two liquids, and in 1943 they turned it into paper chromatography, quick and needing only a "
    "trace of material. Biochemists used it to take proteins and plant extracts apart, and Martin later developed gas "
    "chromatography with Anthony James. Martin and Synge shared the Nobel Prize in Chemistry in 1952.",
    '"For their invention of partition chromatography." - Nobel Prize in Chemistry citation for Martin and Synge, 1952',
    "Chromatography brings the Chromatography Laboratory, which adds research and health to a city with a "
    "Laboratory.",
    'A tall glass column filled with white powder, banded green, orange and yellow, dripping into a flask. Green, '
    'orange, yellow and glass white.')
TECHS[SPM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:2', '',
    'Richard P. Feynman, "There\'s Plenty of Room at the Bottom", talk of 29 December 1959, Engineering and Science '
    '23:5 (February 1960) - transcript at zyvex.com/nanotech/feynman.html (fetched 2026-12-05)',
    "In a talk of 1959 Richard Feynman asked why no one could yet see and arrange single atoms, and answered that "
    "nothing in physics forbade it. The tool came from surface physics. In 1981 Heinrich Rohrer and a younger "
    "colleague at a research laboratory near Zurich made a working scanning tunnelling microscope: a metal tip so sharp that it "
    "ends in a single atom is held a fraction of a nanometre above a conducting surface, a tiny current tunnels "
    "across the gap, and a feedback loop keeps the current steady while piezoelectric crystals move the tip row by "
    "row, so that the tip traces the surface atom by atom. The two inventors shared the Nobel Prize in Physics in 1986. In "
    "the same year a team that included Calvin Quate published the atomic force microscope, which feels the force "
    "between tip and sample and so works on surfaces that do not conduct, and the first commercial instruments "
    "followed in 1989. The same tip that images a surface can also push atoms into place.",
    '"The principles of physics, as far as I can see, do not speak against the possibility of maneuvering things '
    'atom by atom." - Richard Feynman, 1959',
    "Scanning Probe Microscopy brings the Probe Microscopy Suite, which adds research and pays more once "
    "Nanotechnology is known.",
    'A needle-sharp metal tip hovering over a rippled surface of round atoms shown as glowing bumps. Gold, steel '
    'and deep violet.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('props', [])
    SPEC.append(k)


ASTRO, SUNDIAL, COMPASS, OPTICIAN, DIVROOM, BALANCE, PIW, MSLAB, CHLAB, SPMS = (
    'BUILDING_HZ_ASTROLABISTS_WORKSHOP', 'BUILDING_HZ_SUNDIAL_MAKER', 'BUILDING_HZ_COMPASS_MAKERS_SHOP',
    'BUILDING_HZ_OPTICIANS_SHOP', 'BUILDING_HZ_DIVIDING_ROOM', 'BUILDING_HZ_BALANCE_MAKER',
    'BUILDING_HZ_PRECISION_INSTRUMENT_WORKS', 'BUILDING_HZ_MASS_SPECTROMETRY_LABORATORY',
    'BUILDING_HZ_CHROMATOGRAPHY_LABORATORY', 'BUILDING_HZ_PROBE_MICROSCOPY_SUITE')

# ------------------------------------------------------------------ Instrument Workshops (Medieval)
B(key='HZ_ASTROLABISTS_WORKSHOP', kind='REG', name="Astrolabist's Workshop", tech=IW, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(METAL_WARES))],
  eff=[('CommerceChanges', commerce(0, 2)), ('DomainFreeExperiences', domain_xp([('SEA', 1)]))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 4), ('GOLD', 1)], into=(PIW, DE),
  summary='+2 research, sea units +1 experience, education 2; needs Brass or Bronze Wares; becomes the Precision '
          'Instrument Works at Dividing Engine',
  pedia="An astrolabist's workshop made astrolabes, quadrants and the small brass instruments that went with them. "
        "The maker cut the round body, the mater, from cast or hammered brass, and engraved on it the scales of degrees "
        "and hours; into it fitted the plates for different latitudes, and over them the rete, a pierced star map with "
        "pointers for the brightest stars. A sighting rule on the back turned the whole into an instrument for "
        "measuring the height of the Sun or a star. Good makers signed and dated their work, and an astrolabe could be "
        "made for one patron and his city alone. Mariners took simpler versions to sea to find their latitude.",
  strategy="A workshop of brass astrolabes and quadrants adds research and gives ships trained here a little "
           "experience; it later becomes a Precision Instrument Works.",
  icon='A workbench with a half-engraved brass disc, a graver and a pierced star map lying beside it. Brass, wood '
       'brown and dark blue.')

B(key='HZ_SUNDIAL_MAKER', kind='REG', name='Sundial Maker', tech=IW, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[], eff=[('CommerceChanges', commerce(2, 0, 1))], props=[('TOURISM', 1)],
  flav=[('GOLD', 3), ('CULTURE', 2)],
  summary='+2 gold, +1 culture, tourism 1',
  pedia="Before clocks were common, the time of day came from the shadow of the Sun, and a sundial maker supplied "
        "dials for every purpose. Vertical dials were cut or painted on the walls of churches and town halls, where "
        "the whole town could see them, and on towers with a dial on every side. Smaller dials of stone or brass stood "
        "in gardens and courtyards. Portable dials, folding pocket dials, ring dials and altitude dials, let a traveller "
        "tell the time anywhere, though many were laid out for a single latitude only. Each dial needed its gnomon set "
        "true to the north and its hour lines calculated for the place where it would stand.",
  strategy="Dials for church walls, gardens and pockets bring the city gold and a little culture. Two of them are "
           "needed for the Instrument Makers' Quarter.",
  icon='A folding pocket sundial of ivory and brass, open, with a taut string casting a thin shadow. Ivory, brass '
       'and sky blue.')

B(key='HZ_COMPASS_MAKERS_SHOP', kind='REG', name="Compass Maker's Shop", tech=IW, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10)], props=[],
  flav=[('GOLD', 3), ('GROWTH', 1)], into=(PIW, DE),
  summary='+1 gold, +10 percent trade route yield; coastal; becomes the Precision Instrument Works at Dividing Engine',
  pedia="The magnetic compass came to Europe and the Islamic world from the sea. Chinese sailors used magnetised iron "
        "needles to steer by the eleventh century, and the first European record of a compass on a ship dates from "
        "about 1190. The early needle floated on a straw or a cork in a bowl of water; around 1300 makers began to "
        "fix it on a pivot under glass, the dry compass, and to glue it beneath a card painted with the thirty-two "
        "points of the winds. A compass maker's shop in a port town magnetised needles with a lodestone, painted the "
        "cards, turned the bowls and hung them in gimbals so that they stayed level as the ship rolled.",
  strategy="Needles and cards for the pilots of a port add gold and trade route income to a coastal city; the shop "
           "later becomes a Precision Instrument Works.",
  icon='A round wooden compass bowl with a painted wind rose card and a dark needle, a grey lodestone beside it. '
       'Wood brown, red and cream.')

B(key='HZ_REGIOMONTANUSS_WORKSHOP', kind='WW', name="Regiomontanus's Workshop", tech=IW, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3), gates=[('iPrereqPopulation', 6), ('PrereqOrBuildings', blist([ASTRO, PIW]))],
  eff=[('CommerceChanges', commerce(0, 5, 2)), ('CommerceModifiers', commerce(0, 5)),
       # reviewer: the bonus also names the successor, else it dies when the workshops become Precision Instrument
       # Works at Dividing Engine (one column of value, never both: a city holds one or the other)
       ('GlobalBuildingExtraCommerces', gbec([(ASTRO, (0, 1)), (PIW, (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8), ('TOURISM', 2)],
  flav=[('SCIENCE', 6), ('CULTURE', 2)], nuke=True,
  summary='+5 research, +2 culture, +5 percent research, every Astrolabist\'s Workshop and Precision Instrument Works '
          '+1 research, Great Scientist points, education 8, tourism 2; needs pop 6 and an Astrolabist\'s Workshop (or '
          'the Precision Instrument Works)',
  pedia="Johannes Mueller von Koenigsberg, called Regiomontanus, was the leading astronomer of his "
        "generation. In Hungary he calculated tables and built instruments, among them an astrolabe for King Matthias "
        "Corvinus. In 1471 he moved to the Free City of Nuremberg, a centre of trade, learning and metalwork, where he "
        "worked with the merchant and astronomer Bernhard Walther. There he set up the first printing press for "
        "scientific works and in 1472 printed the New Theories of the Planets of his teacher Georg von Peuerbach. With "
        "Walther he observed the great comet of 1472 and tried to measure its distance. Called to Rome by Pope Sixtus "
        "IV to work on the reform of the calendar, he died there in 1476.",
  strategy="The Nuremberg workshop that made instruments and printed the tables to use them brings research, Great "
           "Scientists and visitors, and every Astrolabist's Workshop or Precision Instrument Works you own grows more "
           "learned. It needs an Astrolabist's Workshop in the city.",
  icon='A timber-framed Nuremberg house with a printing press in its open ground floor and a brass armillary on '
       'the sill. Oak brown, cream and brass.',
  splash='Nuremberg in 1472: in a timber-framed workshop under steep red roofs, a scholar in a dark gown holds a brass '
         'astrolabe up to the window while an assistant pulls a sheet of printed tables from a wooden press; '
         'quadrants and an armillary sphere stand on a bench, and a comet with a pale tail hangs in the evening sky '
         'outside. Oak brown, brass gold, cream paper and dusk blue.')

# ------------------------------------------------------------------ Dividing Engine (Renaissance)
B(key='HZ_OPTICIANS_SHOP', kind='REG', name="Optician's Shop", tech=DE, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_GLASSWARE')],
  eff=[('CommerceChanges', commerce(1, 2)), ('iHealth', 1)], props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 3), ('GROWTH', 2), ('GOLD', 1)],
  summary='+1 gold, +2 research, +1 health, education 2; needs Glassware',
  pedia="Spectacles were first made in central Italy, probably at Pisa or Florence, by about 1290; in a sermon of "
        "1306 the friar Giordano da Pisa said the art was not yet twenty years old, and Venice soon became a centre of "
        "the trade. By the eighteenth century the optician of a large town ground lenses for spectacles and reading "
        "glasses, mounted them in horn, steel or silver, and sold telescopes, microscopes and magnifiers from the same "
        "counter. After the achromatic lens of the 1750s the better shops also made doublets that showed no coloured "
        "fringes. A pair of spectacles could add years of close work to the life of a scholar, a clerk or an engraver.",
  strategy="Spectacles and small telescopes add research, a little gold and better health to a city with glassware. "
           "The Dollond Optical Shop makes every one of them stronger.",
  icon='A pair of round wire-rimmed spectacles lying on an open book beside a small brass telescope. Steel grey, '
       'parchment and brass.')

B(key='HZ_DIVIDING_ROOM', kind='REG', name='Dividing Room', tech=DE, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(METAL_WARES))],
  eff=[('CommerceChanges', commerce(0, 2)), ('CommerceModifiers', commerce(0, 5)),
       ('SpecialistCounts', specialists([(ENG, 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 5), ('PRODUCTION', 1)],
  summary='+2 research, +5 percent research, 1 Engineer slot, education 3; needs Brass or Bronze Wares',
  pedia="The dividing room was the quiet heart of an instrument maker's business, where the scales of circles, arcs "
        "and rules were cut. Ramsden's engine of the 1770s turned a large toothed wheel by a tangent screw, step by "
        "step, and at each step a cutter scored a line on the brass circle clamped to the wheel. A good engine "
        "divided a circle to within seconds of arc, and a skilled divider could finish in hours what had once taken "
        "weeks. Temperature mattered, because brass grows with heat, so dividing was often done at night or in rooms "
        "kept at an even warmth. Sextants, theodolites and astronomical circles all passed through the room.",
  strategy="An engine room for graduating circles adds and raises research and gives a place to an engineer.",
  icon='A long brass quadrant arc lying on a dark bench, a steel scriber cutting the last of its fine lines by '
       'lamplight. Brass, black and lamp yellow.')

B(key='HZ_BALANCE_MAKER', kind='REG', name='Balance Maker', tech=DE, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(METAL_WARES))],
  eff=[('CommerceChanges', commerce(2, 2))], props=[('EDUCATION', 2)],
  flav=[('GOLD', 3), ('SCIENCE', 3)],
  summary='+2 gold, +2 research, education 2; needs Brass or Bronze Wares',
  pedia="Assayers and apothecaries had long used small beam balances, and in the middle of the "
        "eighteenth century the Scottish chemist Joseph Black developed the analytical balance for the laboratory. "
        "A balance maker built such instruments with a light, stiff beam, knife edges of hardened steel or agate "
        "resting on flat bearings, and a pointer moving over a scale, and closed the whole in a glazed case with "
        "doors so that dust and draughts could not disturb the pans. Sets of small weights were made and checked "
        "against standards. Chemistry became a science of exact quantities on such balances, and mints, assay "
        "offices and apothecaries bought them too.",
  strategy="Fine balances for the assay office and the chemist bring gold and research.",
  icon='A brass analytical balance with a long beam and two pans inside a glass case with wooden frame. Brass, '
       'glass and mahogany.')

B(key='HZ_PRECISION_INSTRUMENT_WORKS', kind='REG', name='Precision Instrument Works', tech=DE, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 3)),
       ('SpecialistCounts', specialists([(ENG, 1)])), ('DomainFreeExperiences', domain_xp([('SEA', 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+2 production, +3 research, 1 Engineer slot, sea units +1 experience, education 3; successor of the '
          'Astrolabist\'s Workshop and the Compass Maker\'s Shop',
  pedia="By the late eighteenth century the leading London makers ran workshops rather than benches, with the work "
        "split into casting, turning, filing, lacquering, dividing and fitting optics. Jesse "
        "Ramsden's business on Piccadilly made sextants, theodolites and astronomical instruments in numbers no single "
        "craftsman could match, and after his death in 1800 his foreman Matthew Berge carried it on. The Board of "
        "Longitude bought the rights to a portable sextant of Ramsden's in 1777 so that other makers could build it. "
        "Instruments of standard patterns, with scales cut by engine, could now be ordered by navies, survey offices "
        "and observatories and replaced when lost.",
  strategy="A works that makes sextants and theodolites in series adds production, research and an engineer, and "
           "takes over from the astrolabe and compass makers. Two of them are needed for the Instrument Makers' "
           "Quarter.",
  icon='A brass sextant with its arc and mirrors standing beside a tripod theodolite on a workshop floor. Brass, '
       'black lacquer and grey.')

B(key='HZ_DOLLOND_OPTICAL_SHOP', kind='WW', name='Dollond Optical Shop', tech=DE, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3), gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([OPTICIAN]))],
  eff=[('CommerceChanges', commerce(2, 4, 2)), ('GlobalBuildingExtraCommerces', gbec([(OPTICIAN, (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 6)], flav=[('SCIENCE', 6), ('GOLD', 2)], nuke=True,
  summary='+2 gold, +4 research, +2 culture, every Optician\'s Shop +1 research, Great Scientist points, education 6; '
          'needs pop 8 and an Optician\'s Shop',
  pedia="Peter Dollond, whose father John was a silk-weaver of a Huguenot family, opened a shop for optical instruments in London in 1750, "
        "and two years later his father John left weaving to join him. In 1757 John Dollond found how to combine a "
        "lens of crown glass with one of flint glass so that the colours no longer separated, and his account of it "
        "won the Copley Medal of the Royal Society in 1758. The Dollonds patented the achromatic lens and defended the "
        "patent in court; in 1761 John became optician to King George III, and Peter later made a triple lens. Dollond "
        "telescopes went to sea with Captain Cook and Lord Nelson and were sold across Europe for well over a century.",
  strategy="The London shop of the achromatic lens brings research, gold and Great Scientists, and every Optician's "
           "Shop you own grows sharper. It needs an Optician's Shop in the city.",
  icon='A Georgian shop front with a large hanging spyglass sign over bow windows full of telescopes. Dark green, '
       'brass and cream.',
  splash='A London street in the 1760s: a Georgian shop front with bow windows full of brass telescopes and '
         'spectacles, a gilded spyglass hanging as a sign above the door; inside, by candlelight, an optician in a '
         'wig holds a lens up to the light while a naval officer in a blue coat waits at the counter. Dark green, '
         'brass gold, cream and candle orange.')

B(key='HZ_CAPSTONE_INSTRUMENT', kind='NW', name="Instrument Makers' Quarter", tech=DE, adv='ADVISOR_SCIENCE',
  capstone='INSTRUMENT', sizes=(1, 0, 0, 2),
  # capstone rule (PRIMER 4.2, tools/capstone_plan.py): value >= 1.5 x Renaissance 4.07 x investment / 1000; its
  # prerequisites are ordinary buildings that never obsolete, so the investment is its own iCost
  gates=[('PrereqAmountBuildings', amount([(SUNDIAL, 2), (PIW, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(PIW, (0, 2)), (SUNDIAL, (0, 1))]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='capstone: every Precision Instrument Works +2 research, every Sundial Maker +1 research; +2 research, '
          'education 3; needs 2 Sundial Makers '
          'and 2 Precision Instrument Works (not scaled by map size)',
  pedia="The precision trades of a city lived close together and married into one another. In London the "
        "instrument makers, opticians and globe makers kept their shops a short walk apart, shared their suppliers of "
        "brass, glass and tools, and sold to the same navies, surveyors and observatories. In 1765 Jesse Ramsden "
        "married Sarah, the daughter of the optician John Dollond, and received a share in Dollond's patent for the "
        "achromatic lens as her dowry; in 1773 he moved his workshop to Piccadilly. Edward Troughton built the first "
        "copy of Ramsden's dividing engine and improved it, and after Ramsden's death in 1800 his foreman Matthew "
        "Berge carried on the business. Such a quarter trained the next generation of makers in its own shops and "
        "kept its skills, its tools and its customers in the city.",
  strategy="A street of precision workshops makes every Precision Instrument Works you own more learned. It needs two "
           "Sundial Makers and two Precision Instrument Works in your empire.",
  icon='A narrow street of tall houses with hanging trade signs shaped like a telescope, a compass and a dial. '
       'Brick red, brass and slate.',
  splash='A narrow London street of tall brick houses around 1770: over every door hangs a trade sign shaped like a '
         'telescope, a quadrant, a globe or a sundial, apprentices carry a long brass tube between two shops, and '
         'through a lit window craftsmen bend over a dividing engine. Brick red, brass gold, slate and lamp yellow.')

# ------------------------------------------------------------------ Mass Spectrometry (Atomic)
B(key='HZ_MASS_SPECTROMETRY_LABORATORY', kind='REG', name='Mass Spectrometry Laboratory', tech=MS,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_LABORATORY']))],
  eff=[('CommerceChanges', commerce(-6, 6)), ('SpecialistCounts', specialists([(SCI, 1)])),
       ('TechCommerceChanges', tech_commerce([('TECH_HZ_RADIOMETRIC_DATING', (0, 200))]))],
  props=[('EDUCATION', 5), ('CRIME', -5)], flav=[('SCIENCE', 5)],
  summary='-6 gold, +6 research (+2 more with Radiometric Dating), 1 Scientist slot, education 5, crime -5; needs '
          'power and a Laboratory',
  pedia="A mass spectrometry laboratory turns a sample into ions, drives them through electric and magnetic fields "
        "and sorts them by the ratio of mass to charge, so that each kind of atom or molecule arrives at the detector "
        "at its own place or time. Early instruments recorded the result on photographic plates; later ones counted "
        "the ions electrically. The method weighs isotopes for geologists dating rocks, identifies a drug or a poison "
        "from a trace too small to see, checks the purity of fuels and metals, and follows tagged atoms through living "
        "things. A busy laboratory keeps its instruments under vacuum day and night and runs sample after sample "
        "through them.",
  strategy="Weighing atoms adds research and a scientist, helps the police against crime, and pays more once "
           "Radiometric Dating is known. It needs power and a Laboratory.",
  icon='A tall grey instrument cabinet on a laboratory bench with a vacuum pump beneath it and a long paper strip '
       'chart of sharp spiky peaks curling out of a recorder. Steel grey, white paper and green.')

# ------------------------------------------------------------------ Chromatography (Atomic)
B(key='HZ_CHROMATOGRAPHY_LABORATORY', kind='REG', name='Chromatography Laboratory', tech=CH, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_LABORATORY']))],
  eff=[('CommerceChanges', commerce(-6, 5)), ('iHealth', 1),
       ('TechCommerceChanges', tech_commerce([('TECH_HZ_DNA_SEQUENCING', (0, 200))]))],
  props=[('EDUCATION', 5), ('DISEASE', -6)], flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='-6 gold, +5 research (+2 more with DNA Sequencing), +1 health, education 5, disease -6; needs power and a '
          'Laboratory',
  pedia="A chromatography laboratory separates mixtures by letting them run through or across a medium that holds "
        "back some of their parts more than others. Paper strips hang in glass tanks of solvent, columns of packed "
        "powder drip into rows of tubes, and in gas chromatographs a stream of gas carries a vaporised sample through "
        "a long coiled column to a detector that draws a peak for every substance. The method finds the amino acids "
        "of a protein, the purity of a medicine, the pesticide on a crop and the alcohol in a blood sample. It is "
        "one of the most used tools in chemistry, biology and medicine.",
  strategy="Taking mixtures apart adds research and better health, and pays more once DNA Sequencing is known. It "
           "needs power and a Laboratory.",
  icon='A row of glass tanks with paper strips inside, coloured spots climbing up each strip. Glass, cream paper, '
       'purple and green spots.')

# ------------------------------------------------------------------ Scanning Probe Microscopy (Information)
B(key='HZ_PROBE_MICROSCOPY_SUITE', kind='REG', name='Probe Microscopy Suite', tech=SPM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_LABORATORY']))],
  eff=[('CommerceChanges', commerce(-8, 6)), ('CommerceModifiers', commerce(0, 5)),
       ('SpecialistCounts', specialists([(SCI, 1)])),
       ('TechCommerceChanges', tech_commerce([('TECH_NANOTECHNOLOGY', (0, 400))]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 6), ('PRODUCTION', 1)],
  summary='-8 gold, +6 research (+4 more with Nanotechnology), +5 percent research, 1 Scientist slot, education 6; '
          'needs power and a Laboratory',
  pedia="A probe microscopy suite keeps its instruments in quiet rooms on heavy foundations, often on tables floating "
        "on air or springs, because a footstep in the corridor can shake a tip that hovers a nanometre above its "
        "sample. Some instruments work in ultra-high vacuum and at the temperature of liquid helium, others in air or "
        "under liquid so that living cells and proteins can be imaged. Tunnelling microscopes map conducting surfaces "
        "atom by atom; atomic force microscopes feel their way over almost anything, from computer chips to bacteria. "
        "With the same tips researchers can push single atoms and molecules into place and write patterns only a few "
        "atoms wide.",
  strategy="Microscopes that feel single atoms add research and a scientist, raise research and pay far more once "
           "Nanotechnology is known. It needs power and a Laboratory.",
  icon='A compact steel microscope head on a heavy grey isolation table, a monitor beside it showing rows of round '
       'atoms. Steel, grey and glowing violet.')

UNITS = []


# ====================================================================================== WRITE
def main():
    want = set(r['type'] for r in PLAN)
    missing = sorted(want ^ set(TECHS))
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_ji', sys.modules[__name__])
    main()
