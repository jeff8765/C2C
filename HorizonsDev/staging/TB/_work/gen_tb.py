# -*- coding: utf-8 -*-
# Generator for Horizons batch TB (round 7 "Tapestry", thread "the Naturalist": natural history, Earth and life
# sciences). ONE table below holds every name, number and text; everything in staging\TB is written from it:
#   Modules\Horizons\Horizons_TB_CIV4BuildingInfos.xml, XML\GameText\Modules\Horizons\Horizons_TB_CIV4GameText.xml,
#   techs_TB.tsv, art_TB.tsv, rehome_TB.tsv, gp_names_TB.tsv, hints_TB.json
# Run:  python gen_tb.py      (then verify_tb.py and tools\hz_validate.py)
import os, re, json, csv

HERE = os.path.dirname(os.path.abspath(__file__))
TB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TB))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'WW': 6, 'NW': 2, 'REG': 1}
PLAN = dict((r['type'], r) for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'),
                                                         encoding='utf-8'), delimiter='\t') if r['thread'] == 'TB')


def cost(tech, cls):
    # the round-7 rule: the house cost table at the technology's cost_col (TECH_PLAN_R7.tsv), not its new grid column
    return COST_BASE[int(PLAN[tech]['cost_col'])] * MULT[cls]


# ------------------------------------------------------------------ block helpers (shapes copied from live entries)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                   # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def percents(g=0, r=0, c=0, e=0):            # hundredths of a point (100 = +1), same order
    return ('list', 'iCommercePercent', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def amounts(items):
    # items: Types (1 each) or (Type, count) pairs
    pairs = [(b, 1) if isinstance(b, str) else b for b in items]
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def pop_gate(n):
    # one-time "the city needs at least n citizens while it builds it" (CvCity::canConstruct / canContinueProduction);
    # never iPrereqPopulation, which switches a finished building off when the city shrinks (round-3 rule)
    return ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])])


def bonus_commerce(pairs):
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', c)]) for b, c in pairs])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', h)]) for b, h in pairs])


def tech_commerce(pairs):
    return ('raw', [('TechCommerceChange', [('TechType', t), ('CommercePercents', c)]) for t, c in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', c)]) for b, c in pairs])


def spec_slots(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_spec(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', f), ('iFlavor', n)]) for f, n in pairs])


CULTURE_DOUBLES = commerce(0, 0, 1000)       # culture doubles after 1000 game years, as on the live culture wonders

NH, PG, SE = 'TECH_HZ_NATURAL_HISTORY', 'TECH_HZ_PHYSIC_GARDENS', 'TECH_HZ_SCIENTIFIC_EXPEDITIONS'
RD, PT, CB = 'TECH_HZ_RADIOMETRIC_DATING', 'TECH_HZ_PLATE_TECTONICS', 'TECH_HZ_CONSERVATION_BIOLOGY'
CC, DE = 'TECH_HZ_CARBON_CAPTURE', 'TECH_HZ_DE_EXTINCTION'

# ================================================================== THE TABLE
# ---- technologies: Type -> advisor, flavours, effect (or ''), quote source, texts (pedia, quote, strategy), icon brief
TECHS = [
    dict(type=NH, adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:2', eff='',
         qsrc='Aristotle, Parts of Animals I.5 (645a), c. 350 BC, tr. William Ogle (Oxford, 1882/1912)',
         pedia=(
             "Natural history began as a Greek habit of looking closely at living things and writing down what was "
             "seen. In the 340s BC Aristotle spent about two years on Lesbos, where the lagoon of Pyrrha gave him "
             "octopus, fish and shellfish to watch and dissect; his History of Animals and Parts of Animals name some "
             "five hundred kinds of creature and ask what each part is for. His pupil and successor Theophrastus did "
             "the same for plants in the Enquiry into Plants, describing roots, seeds, saps and the herbs that the "
             "root-cutters gathered for medicine, which is why he is often called the father of botany. Philosophy had "
             "asked what the world was made of; natural history asked what was actually in it. In AD 77 the Roman "
             "admiral Pliny the Elder dedicated the thirty-seven books of his Natural History, everything he could "
             "read about nature, and two years later he died sailing across the bay to see Vesuvius erupt. Out of this "
             "careful looking came the lore of weather and of flowers, and in the end every science of life."),
         quote='"We therefore must not recoil with childish aversion from the examination of the humbler animals. '
               'Every realm of nature is marvellous." - Aristotle',
         strat="Opens the first gardens of medicinal roots and Aristotle's Lagoon for a coastal city, and leads on to "
               "weather lore and floristry.",
         icon="An open papyrus scroll with a drawn octopus and a sprig of leaves on it. Papyrus beige, ink brown, "
              "sea green."),
    dict(type=PG, adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:4;FLAVOR_SCIENCE:4', eff='iHealth:1',
         qsrc='Ecclesiasticus (Sirach) 38:4, King James Version, 1611 (spelling modernised)',
         pedia=(
             "A physic garden grows medicinal plants so that physicians and apothecaries can learn to know them. "
             "Medieval monasteries kept beds of herbs, but the first gardens made for teaching belonged to the "
             "universities of Renaissance Italy: Pisa planted one in 1544, and in 1545 the Senate of Venice founded the "
             "garden of Padua so that students could tell the true medicinal simples from the look-alikes that harmed "
             "patients. Leiden followed in 1590, and in 1673 the Society of Apothecaries laid out the Chelsea Physic "
             "Garden beside the Thames. The new art of the herbarium, plants pressed and dried on paper, let a teacher "
             "keep a winter collection and send specimens by post. At the same time the colonies and voyages of the "
             "age were moving plants between continents: maize, tomatoes, potatoes and tobacco reached Europe, and "
             "the gardens grew them, named them and sent their seed on to others. Out of the physic garden grew the "
             "science of botany, and out of its seed lists the habit of exchanging plants across the world."),
         quote='"The Lord hath created medicines out of the earth; and he that is wise will not abhor them." '
               '- Ecclesiasticus 38:4',
         strat="Every city is a little healthier. Opens the herbarium and the Botanical Garden of Padua, and leads on "
               "to botany.",
         icon="A glazed apothecary jar with a green herb sprig growing from it, a small trowel leaning on it. White "
              "and blue glaze, leaf green."),
    dict(type=SE, adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:2;FLAVOR_GOLD:2', eff='',
         qsrc='Charles Darwin, Autobiography (written 1876, published 1887)',
         pedia=(
             "From the 1760s governments and learned societies sent naturalists to sea with their navies. James "
             "Cook's Endeavour sailed in 1768 with Joseph Banks and Daniel Solander aboard and brought home thousands "
             "of plant specimens; France answered with the voyage of La Perouse in 1785, which vanished in the "
             "Pacific. Alexander von Humboldt and Aime Bonpland spent five years in Spanish America from 1799, climbed "
             "high on Chimborazo in 1802 and drew the first picture of plant life arranged by altitude. HMS Beagle, "
             "sent in 1831 to survey the coasts of South America and to carry a chain of chronometer readings round "
             "the world, took the young Charles Darwin. These voyages needed the sextant and the chronometer for their "
             "charts and the botanists at home for their names, and they filled museums with more kinds of life than "
             "anyone had imagined. Their collections led to marine biology and to the study of where living things "
             "are found, and in Darwin's and Wallace's hands to the theory of evolution by natural selection."),
         quote='"The voyage of the Beagle has been by far the most important event in my life, and has determined my '
               'whole career." - Charles Darwin',
         strat="Opens acclimatization gardens, the Voyage of the Beagle for a city with a shipyard, and the Linnean "
               "Society, which strengthens every herbarium and root-cutter's garden in your empire.",
         icon="A brass sextant lying on a pressed fern specimen. Brass gold, fern green, paper cream."),
    dict(type=RD, adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_CULTURE:2', eff='',
         qsrc='James Hutton, Theory of the Earth, Transactions of the Royal Society of Edinburgh vol. 1, 1788, p. 304',
         pedia=(
             "Radioactive atoms decay at fixed rates, so a rock or a bone carries its own clock. In 1907 Bertram "
             "Boltwood used the lead that builds up in uranium minerals to date rocks hundreds of millions of years "
             "old, and in 1913 Arthur Holmes set out a geological time scale built on such dates. After the Second "
             "World War the mass spectrometer and the reactor made the methods precise. At the University of Chicago "
             "Willard Libby showed in 1949 that the carbon-14 in wood, charcoal and bone could date things up to about "
             "fifty thousand years old; his test samples came from the tombs of the Egyptian kings Djoser and "
             "Sneferu, and he received the Nobel Prize in 1960. In 1956 Clair Patterson measured the lead in the Canyon "
             "Diablo meteorite and gave the Earth an age of 4.55 billion years, a figure that still stands. Lava flows "
             "dated in the same way gave a timetable for the reversals of the Earth's magnetic field, and deep-sea "
             "surveys found that timetable written into the ocean floor: the key that soon proved plate tectonics."),
         quote='"We find no vestige of a beginning, no prospect of an end." - James Hutton',
         strat="Opens the radiocarbon laboratory, which turns fossils into research, and is the first step towards "
               "plate tectonics.",
         icon="An hourglass whose upper bulb holds glowing green atoms and whose lower bulb holds grey stone. Glass, "
              "radiant green, slate grey."),
    dict(type=PT, adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:2', eff='',
         qsrc='Abraham Ortelius, Thesaurus Geographicus, 1596; English as quoted by W. J. Kious and R. I. Tilling, '
              'This Dynamic Earth (USGS, 1996)',
         pedia=(
             "In 1912 Alfred Wegener argued that the continents had drifted apart, but he could not say what moved "
             "them and most geologists rejected the idea. The proof came from the sea floor. Sounding ships found a "
             "ridge running through every ocean with a rift along its crest, and in 1960 Harry Hess proposed that new "
             "crust rises at the ridges and spreads away from them. In 1963 Fred Vine and Drummond Matthews saw that "
             "the sea floor should then record the reversals of the Earth's magnetic field in stripes, like a tape, "
             "and the dated reversal timetable matched them. The World-Wide Standardized Seismograph Network, built "
             "from 1961 to watch for nuclear tests, located earthquakes precisely enough to outline the moving plates "
             "and show where one dives beneath another. By the end of the 1960s the main plates had been mapped. Plate "
             "tectonics explains mountains, volcanoes, earthquakes, ocean basins and the ores that gather along old "
             "plate edges, and it gave volcanology and earthquake engineering a common explanation of why the ground "
             "moves where it does."),
         quote='"The vestiges of the rupture reveal themselves if someone brings forward a map of the world and '
               'considers carefully the coasts of the three." - Abraham Ortelius',
         strat="Opens the seismograph station and the Lamont Geological Observatory, a wonder that pays every "
               "seismograph station and radiocarbon laboratory you own.",
         icon="A globe split along a glowing red seam, two plates pulling apart with small arrows. Ocean blue, "
              "rock brown, magma red."),
    dict(type=CB, adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_SCIENCE:4;FLAVOR_CULTURE:2', eff='',
         qsrc='Aldo Leopold, "Conservation" (essay, c. 1938), in Round River, ed. Luna B. Leopold, 1953',
         pedia=(
             "Conservation biology is the science of keeping species and ecosystems alive. Parks and hunting laws are "
             "old, but in the 1960s and 1970s ecologists began to measure how fast species were being lost and why: "
             "the theory of island biogeography showed that small, isolated reserves lose species, and population "
             "genetics showed how inbreeding dooms small herds. In 1985 Michael Soule described the new field as a "
             "crisis discipline, a science that must act before all the facts are in. Its tools are now familiar. The "
             "International Union for Conservation of Nature keeps a Red List of threatened species and by 2023 had "
             "assessed more than 150,000 of them. Seed banks and frozen cell collections store what may be lost in "
             "the wild; corridors join reserves so that animals can move and mix; captive breeding has returned the "
             "California condor and Przewalski's horse to the wild. Collapsing fisheries were among the first alarms, "
             "and the gene sciences supply many of the tools. Out of conservation biology came ecological "
             "engineering: rebuilding living systems themselves."),
         quote='"To keep every cog and wheel is the first precaution of intelligent tinkering." - Aldo Leopold',
         strat="Opens seed banks, wildlife corridors and the Red List of Threatened Species; acclimatization gardens "
               "go out of use, and herbaria do more research.",
         icon="A cupped green hand holding a seed and a tiny sprout, a small red tag hanging from it. Leaf green, "
              "seed brown, warning red."),
    dict(type=CC, adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:3', eff='',
         qsrc='Roger Revelle and Hans E. Suess, "Carbon Dioxide Exchange Between Atmosphere and Ocean...", Tellus 9 '
              '(1957), pp. 18-27',
         pedia=(
             "Carbon capture takes carbon dioxide out of a smokestack, or out of the open air, and locks it away. In "
             "1957 Roger Revelle and Hans Suess warned that the burning of fossil fuels was a vast experiment that could "
             "never be repeated. Since 1996 Norway has pumped carbon dioxide stripped from natural gas into a "
             "sandstone layer beneath the North Sea. Direct air capture is harder, because the gas makes up only about "
             "four hundredths of one percent of the air: fans push air across solvents or sorbents that bind it, and "
             "heat releases it again for storage. The first commercial plant opened in Switzerland in 2017. In Iceland "
             "the Carbfix project dissolves the gas in water and injects it into basalt, where about ninety-five "
             "percent of it turned to stone within two years. With cheap clean energy, and with fast-growing crops "
             "that draw carbon down as they grow, removal on the scale of billions of tonnes a year becomes possible, "
             "and the carbon removed becomes something that can be counted, bought and sold: the root of "
             "environmental economics."),
         quote='"Human beings are now carrying out a large scale geophysical experiment of a kind that could not have '
               'happened in the past nor be reproduced in the future." - Roger Revelle and Hans Suess',
         strat="Opens direct air capture plants and mineral carbonation works, which clear a city's air of "
               "pollution; the carbonation works also add production.",
         icon="A grey cloud being drawn into a fan and coming out as a white stone cube. Smoke grey, steel, "
              "chalk white."),
    dict(type=DE, adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3;FLAVOR_CULTURE:2', eff='',
         qsrc='C. William Beebe, The Bird: Its Form and Function, 1906',
         pedia=(
             "De-extinction means bringing back a lost species, or a working copy of one, from what survives of it. "
             "The first step was reading old DNA: in 1984 a team at Berkeley sequenced a fragment from the skin of a "
             "quagga that had been in a museum for well over a century, and in 2022 Svante Paabo received the Nobel "
             "Prize for the genomes of extinct humans. In 2003 Spanish scientists cloned a Pyrenean ibex from cells "
             "taken before the last one, Celia, died in 2000; the kid died shortly after birth of a lung defect. The "
             "methods are cloning from stored cells, back-breeding from living relatives, and editing the genome of a "
             "close relative, an elephant for the mammoth, until it carries the lost traits. With cloning made "
             "routine and with lessons learned from living tissue, the proxies can become healthy, breeding animals, "
             "and the grazing herds of the ice age can return to the northern steppe to do the work they once did. "
             "The same knowledge, turned on the fossil record, opens the way to novo paleontology."),
         quote='"When the last individual of a race of living beings breathes no more, another heaven and another '
               'earth must pass before such a one can be again." - William Beebe',
         strat="Opens the ancient DNA laboratory, a strong research building that also profits from fossils.",
         icon="A DNA double helix rising from a fossil mammoth tusk. Ivory, bone brown, bright blue strands."),
]

# ---- buildings: key = Type without BUILDING_ ; cls WW / NW / REG ; sizes = iCostSize/Count/Materials/Complexity
# gates (tag, value) come before ObsoleteTech ; eff (tag, value) in output order ; gp (unit, points)
# text: pedia (90-160 words), strategy (words only) ; art: icon brief, splash brief (wonders), notes
B = [
    # ------------------------------------------------ Natural History (Classical, cost column 38)
    dict(key='HZ_ROOT_CUTTERS_GARDEN', cls='REG', name="Root-Cutter's Garden", tech=NH, obs=None,
         adv='ADVISOR_GROWTH', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[],
         eff=[('CommerceChanges', commerce(0, 1)), ('iHealth', 1),
              ('PropertyManipulators', props([('PROPERTY_DISEASE', -5), ('PROPERTY_EDUCATION', 2)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 3), ('FLAVOR_SCIENCE', 2)],
         pedia=(
             "In ancient Greece the rhizotomoi, the root-cutters, gathered and sold the herbs from which physicians "
             "made their drugs. Theophrastus, Aristotle's successor at the Lyceum, gave part of his Enquiry into Plants "
             "to their knowledge and their rituals: some would cut certain roots only at night, and the mandrake was to "
             "be circled three times with a sword before it was dug. He kept the useful facts and doubted the magic. "
             "Later root-cutters wrote illustrated herbals, and their pictures and names passed through Dioscorides "
             "into the herbals of the Middle Ages. A root-cutter's garden kept the plants close at hand: poppy, "
             "hellebore, squill, mandrake, fennel and many more, each with its season for cutting and its dose. It was "
             "where the study of plants and the practice of medicine first met."),
         strat="A cheap early building that makes a city a little healthier, holds back disease and adds a little "
               "research. It never goes out of date, and the Linnean Society later makes it more learned.",
         icon="A small walled herb bed with a poppy, a fennel plant and a forked mandrake root lying beside a bronze "
              "knife.", splash=None,
         notes="Warm Mediterranean light; terracotta, olive green, poppy red."),
    dict(key='HZ_ARISTOTLES_LAGOON', cls='WW', name="Aristotle's Lagoon", tech=NH, obs=None,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(0, 0, 1, 2), asset=6,
         gates=[('ConstructCondition', pop_gate(4)), ('bWater', 1)],
         eff=[('CommerceChanges', commerce(0, 3, 2)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('BonusCommercePercentChanges', bonus_commerce([('BONUS_FISH', percents(0, 100)),
                                                              ('BONUS_CLAM', percents(0, 100)),
                                                              ('BONUS_CRAB', percents(0, 100))])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 8), ('PROPERTY_TOURISM', 2)]))],
         gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_SCIENCE', 6), ('FLAVOR_CULTURE', 3)],
         pedia=(
             "The Gulf of Kalloni, called in antiquity the lagoon of Pyrrha, is an almost enclosed arm of the sea in the "
             "middle of the island of Lesbos. Aristotle spent about two years on the island in the 340s BC, and the "
             "shallow, rich lagoon gave him the sea creatures that fill his books: cuttlefish and octopus, scallops, "
             "sea urchins, and sharks that bear live young. He dissected, questioned the fishermen and wrote it all "
             "down, and some of his reports that later scholars laughed at, such as the mating arm of the octopus, were "
             "confirmed in the nineteenth century. His biological works name about five hundred kinds of animal. More "
             "than two thousand years later Charles Darwin wrote that Linnaeus and Cuvier had been his two gods, but "
             "that they were mere schoolboys to old Aristotle."),
         strat="A small early wonder for a coastal city: research and culture, more research from every fish, clam "
               "and crab the city has, and great scientists.",
         icon="A bearded figure in a white chiton kneeling at the edge of shallow blue water, holding up an octopus.",
         splash="Lesbos in the 340s BC: a calm, almost enclosed lagoon ringed by low olive-covered hills under a "
                "clear sky. On the shore a bearded philosopher in a white chiton crouches over a flat stone where an "
                "octopus, a cuttlefish and a scallop lie, writing on a wax tablet, while a fisherman in a short tunic "
                "holds up a dripping net and explains; a young pupil sketches beside them.",
         notes="Aegean blue, olive green, white marble and sand; clear morning light. No text."),
    # ------------------------------------------------ Physic Gardens (Renaissance, cost column 53)
    dict(key='HZ_HERBARIUM', cls='REG', name='Herbarium', tech=PG, obs=None,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(1, 1, 1, 1), asset=2,
         gates=[('Bonus', 'BONUS_PAPER'),
                ('PrereqOrBuildings', blist(['BUILDING_HZ_ROOT_CUTTERS_GARDEN', 'BUILDING_UNIVERSITY']))],
         eff=[('CommerceChanges', commerce(-1, 3)),
              ('TechCommerceChanges', tech_commerce([(SE, percents(0, 200)), (CB, percents(0, 300))])),
              ('SpecialistCounts', spec_slots([('SPECIALIST_SCIENTIST', 1)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 5)]))],
         gp=None, flav=[('FLAVOR_SCIENCE', 4)],
         pedia=(
             "A herbarium is a library of dried plants. Each specimen is pressed flat between sheets of paper, dried, "
             "and mounted on a sheet with a label that says what it is, where and when it was gathered, and by whom. "
             "The method is credited to Luca Ghini, who taught medicinal plants at Bologna and Pisa in the 1530s and "
             "1540s; the oldest herbarium that survives was made by his pupil Gherardo Cibo. Ghini's students carried "
             "the practice across Europe, and a winter collection let a teacher show plants long after the garden had "
             "died back. Specimens could be sent by post and compared across a continent, so that the same plant got "
             "the same name everywhere. The great herbaria now hold millions of sheets, among them the type specimens "
             "on which each species was first described."),
         strat="A research building with a place for a scientist; it needs paper and a root-cutter's garden or a "
               "university. Its research grows when your scientific expeditions and your conservation biologists "
               "send it new specimens.",
         icon="A sheet of paper with a pressed flowering plant taped to it and a handwritten label, in front of a "
              "stack of heavy press boards tied with straps.", splash=None,
         notes="Cream paper, faded green and violet, dark wood. Label marks only, no readable words."),
    dict(key='HZ_BOTANICAL_GARDEN_OF_PADUA', cls='WW', name='Botanical Garden of Padua', tech=PG, obs=None,
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_MUSEUM', sizes=(3, 0, 1, 2), asset=8,
         gates=[('ConstructCondition', pop_gate(5)), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
         eff=[('CommerceChanges', commerce(0, 3, 3)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES), ('iHealth', 3),
              ('PropertyManipulators', props([('PROPERTY_DISEASE', -15), ('PROPERTY_TOURISM', 3)]))],
         gp=('UNIT_DOCTOR', 2), flav=[('FLAVOR_GROWTH', 6), ('FLAVOR_SCIENCE', 4), ('FLAVOR_CULTURE', 2)],
         pedia=(
             "The Senate of the Venetian Republic founded the botanical garden of the University of Padua in June 1545, "
             "so that medical students could learn the medicinal simples at first hand and tell genuine plants from "
             "the look-alikes that could harm a patient. The garden is laid out as a square inside a circle about 84 "
             "metres across, divided into quarters by paths that point to the four quarters of the compass; the round "
             "wall was added a few years later because thieves kept stealing the valuable plants at night. Pisa's "
             "garden is a year older but has moved twice, so Padua's is the oldest university botanical garden still "
             "in its first place. A dwarf palm planted there in 1585 still grows under glass; Goethe studied it on his "
             "Italian journey. The garden became a World Heritage Site in 1997."),
         strat="A wonder for a university city that makes it much healthier, fights disease and produces great "
               "doctors, with some research and culture besides.",
         icon="A round walled garden seen from above, a square of four flower beds inside the circle, a small palm at "
              "one edge.",
         splash="Padua, late sixteenth century: the circular walled garden seen from a low height, its square of four "
                "quartered beds of medicinal plants divided by gravel paths, stone balustrades and small fountains, "
                "a dwarf palm in one corner. Robed professors and students in caps stand at the beds comparing living "
                "plants with sheets in their hands; the domes of the basilica of Saint Anthony rise beyond the wall.",
         notes="Warm Italian afternoon light; terracotta, box green, ochre stone, sky blue. No text."),
    # ------------------------------------------------ Scientific Expeditions (Renaissance, cost column 59)
    dict(key='HZ_ACCLIMATIZATION_GARDEN', cls='REG', name='Acclimatization Garden', tech=SE, obs=CB,
         adv='ADVISOR_GROWTH', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_HERBARIUM', 'BUILDING_ARBORETUM', 'BUILDING_AGROFOREST']))],
         eff=[('YieldChanges', yields(1)),
              ('BonusHealthChanges', bonus_health([('BONUS_TEA', 1), ('BONUS_SPICES', 1), ('BONUS_SUGAR', 1)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 4)],
         pedia=(
             "Acclimatization was the nineteenth-century hope that useful plants and animals could be moved anywhere in "
             "the world and taught to thrive there. Isidore Geoffroy Saint-Hilaire founded the Societe zoologique "
             "d'acclimatation in Paris in 1854, and at the start of the 1860s it opened its Jardin d'Acclimatation in "
             "the Bois de Boulogne; a British society followed in 1860 and one in Victoria, Australia, in 1861. Their "
             "gardens tried out new crops, fibres, trees and livestock brought home by expeditions, and many "
             "introductions fed and clothed settlers. Others became disasters: rabbits stripped Australian pastures, "
             "and imported sparrows and starlings spread across North America at the expense of native birds. Once "
             "biologists understood how much harm a careless introduction can do, the acclimatization societies faded "
             "away."),
         strat="A little more food, and more health from tea, spices and sugar; it needs a herbarium or an "
               "arboretum. It goes out of use with conservation biology.",
         icon="A glass-sided plant case on a wooden crate, a young tea bush inside, a llama's head peering over it.",
         splash=None, notes="Fresh greens, glass highlights, crate brown; nineteenth-century feel. No text."),
    dict(key='HZ_VOYAGE_OF_THE_BEAGLE', cls='WW', name='Voyage of the Beagle', tech=SE, obs=None,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(3, 0, 1, 2), asset=10,
         gates=[('ConstructCondition', pop_gate(6)), ('bWater', 1), ('iMinAreaSize', 10),
                ('PrereqOrBuildings', blist(['BUILDING_SHIPYARD', 'BUILDING_DRYDOCK', 'BUILDING_NAVAL_YARD']))],
         eff=[('CommerceChanges', commerce(0, 6, 3)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('FreeSpecialistCounts', free_spec([('SPECIALIST_SCIENTIST', 1)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 3)]))],
         gp=('UNIT_SCIENTIST', 3), flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 3)],
         pedia=(
             "HMS Beagle left Plymouth Sound on 27 December 1831 under Captain Robert FitzRoy, to finish surveying the "
             "coasts of southern South America and to carry a chain of chronometer measurements round the world; she "
             "carried 22 marine chronometers. Her unpaid naturalist was Charles Darwin, aged 22. During five years, "
             "much of them spent ashore while the ship charted the coast, Darwin collected rocks, plants, insects and "
             "animals, dug the bones of giant extinct mammals out of the cliffs near Punta Alta in 1832, felt the "
             "Chilean earthquake of 1835 lift the shore, and saw how the birds and tortoises of the Galapagos differed "
             "from island to island. The Beagle came home on 2 October 1836. His journal of the voyage made him famous, "
             "and the questions it raised led, twenty-three years later, to On the Origin of Species."),
         strat="A wonder for a coastal city with a shipyard: research, culture, a free scientist and a strong flow "
               "of great scientists.",
         icon="A small three-masted survey ship under sail, seen side on, with a giant tortoise in the foreground.",
         splash="A rocky shore of the Galapagos in 1835: black lava, cactus trees and a giant tortoise in the "
                "foreground; a young man in a dark coat and wide hat kneels with a notebook beside a row of finches, "
                "while in the bay behind him the small brig-sloop HMS Beagle lies at anchor and a boat with sailors "
                "rows towards the shore.",
         notes="Volcanic black, sea turquoise, cactus green, weathered wood; bright equatorial light. No text."),
    dict(key='HZ_LINNEAN_SOCIETY', cls='NW', name='Linnean Society', tech=SE, obs=None,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(2, 0, 1, 2), asset=6,
         # the capstone: needs 3 root-cutter's gardens and 2 herbaria in the empire (review R7: was 1 + 1) - neither
         # ever goes obsolete, so the requirement can never be waived (an obsolete prerequisite is waived by the engine)
         gates=[('ConstructCondition', pop_gate(6)),
                ('PrereqAmountBuildings', amounts([('BUILDING_HZ_ROOT_CUTTERS_GARDEN', 3), ('BUILDING_HZ_HERBARIUM', 2)]))],
         eff=[('CommerceChanges', commerce(0, 4, 2)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ROOT_CUTTERS_GARDEN', commerce(0, 1)),
                                                     ('BUILDING_HZ_HERBARIUM', commerce(0, 2, 1))])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 10)]))],
         gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_GROWTH', 2)],
         pedia=(
             "When the son of the Swedish botanist Carl Linnaeus died in 1783, the young English naturalist James "
             "Edward Smith, urged on by Joseph Banks, bought Linnaeus's library, herbarium and collections and shipped "
             "them to London. In 1788 Smith founded the Linnean Society to study natural history around them. It "
             "received its royal charter in 1802 and has met at Burlington House since 1857. On 1 July 1858, with "
             "neither author present, the society heard papers by Charles Darwin and Alfred Russel Wallace setting out "
             "the theory of evolution by natural selection, brought forward by Charles Lyell and Joseph Hooker. Its "
             "motto is Naturae Discere Mores, to learn the ways of nature; it is the oldest biological society still "
             "in existence, and its Linnean Medal has been awarded since 1888."),
         strat="The crown of the Naturalist's thread: it needs several root-cutter's gardens and herbaria in your empire, "
               "and makes every one of them produce more research, the herbaria culture as well.",
         icon="A wooden specimen cabinet with an open drawer of pinned beetles, a small twinflower sprig laid on top.",
         splash="London, 1 July 1858: a panelled meeting room lit by tall windows and gas lamps, rows of gentlemen "
                "fellows in dark frock coats listening in silence as a secretary reads from a manuscript at a table; "
                "behind him glass-fronted cabinets of dried plants and a portrait of a botanist holding a small pink "
                "twinflower.",
         notes="Mahogany, dark green baize, gaslight gold, black coats. No readable text."),
    # ------------------------------------------------ Radiometric Dating (Atomic, cost column 81)
    dict(key='HZ_RADIOCARBON_LABORATORY', cls='REG', name='Radiocarbon Laboratory', tech=RD, obs=None,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(1, 1, 1, 1), asset=2,
         gates=[('PrereqInCityBuildings', blist(['BUILDING_LABORATORY']))],
         eff=[('CommerceChanges', commerce(-10, 6)),
              ('BonusCommercePercentChanges', bonus_commerce([('BONUS_FOSSILS', percents(0, 200))])),
              ('SpecialistCounts', spec_slots([('SPECIALIST_SCIENTIST', 1)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 6)]))],
         gp=None, flav=[('FLAVOR_SCIENCE', 5), ('FLAVOR_CULTURE', 1)],
         pedia=(
             "A radiocarbon laboratory measures how much carbon-14 is left in a sample of wood, charcoal, bone, shell or "
             "cloth. Living things take up carbon-14 from the air; when they die it decays with a half-life of about "
             "5,700 years, so the fraction that remains gives the time since death. Willard Libby's group at the "
             "University of Chicago published the first dates in 1949, checking them against wood from Egyptian tombs "
             "whose age was known from history. Within a decade laboratories around the world were dating "
             "archaeological sites, and the results overturned old chronologies so thoroughly that archaeologists "
             "speak of the radiocarbon revolution. Since the late 1970s accelerator mass spectrometers have counted the "
             "atoms directly in samples of a few milligrams. The method reaches back about fifty thousand years."),
         strat="A research laboratory with a place for a scientist, for a city with a laboratory; fossils make it "
               "more productive.",
         icon="A glass vacuum line and a small counter with a glowing dial beside a lump of charcoal.",
         splash=None, notes="Laboratory white, glass blue, charcoal black, dial amber. No text."),
    # ------------------------------------------------ Plate Tectonics (Atomic, cost column 81)
    dict(key='HZ_SEISMOGRAPH_STATION', cls='REG', name='Seismograph Station', tech=PT, obs=None,
         adv='ADVISOR_SCIENCE', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[('PrereqInCityBuildings', blist(['BUILDING_GEOLOGY_LAB']))],
         eff=[('CommerceChanges', commerce(-5, 5)), ('iHappiness', 1),
              ('TechCommerceChanges', tech_commerce([('TECH_VOLCANOLOGY', percents(0, 300))])),
              ('SpecialistCounts', spec_slots([('SPECIALIST_SCIENTIST', 1)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 5)]))],
         gp=None, flav=[('FLAVOR_SCIENCE', 4), ('FLAVOR_GROWTH', 1)],
         pedia=(
             "A seismograph station records the shaking of the ground. Its instruments hang a heavy mass on springs or "
             "pendulums so that it stays nearly still while the Earth moves under it, and a clock marks the arrival of "
             "every wave. From October 1961 the United States built the World-Wide Standardized Seismograph Network to "
             "detect underground nuclear tests: about 120 stations, each with the same calibrated short- and "
             "long-period seismographs and a radio-synchronised clock. Because their records could be compared "
             "directly, seismologists could fix the place and depth of earthquakes with new precision and read the "
             "direction of slip in each one. Their maps showed earthquakes crowded into narrow belts along the ocean "
             "ridges and the deep trenches, outlining the plates. Today such stations also warn of tsunamis and "
             "watch volcanoes."),
         strat="Research and a place for a scientist in a city with a geology lab, and a little calm from knowing "
               "when the ground will shake; it does more research once you know volcanology.",
         icon="A drum recorder drawing a jagged black trace on white paper, a small pendulum mass above it.",
         splash=None, notes="Paper white, ink black, instrument brass and grey. No text."),
    dict(key='HZ_LAMONT_GEOLOGICAL_OBSERVATORY', cls='WW', name='Lamont Geological Observatory', tech=PT, obs=None,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(3, 0, 1, 2), asset=10,
         gates=[('ConstructCondition', pop_gate(10)),
                ('PrereqInCityBuildings', blist(['BUILDING_HZ_SEISMOGRAPH_STATION']))],
         eff=[('CommerceChanges', commerce(0, 10, 3)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SEISMOGRAPH_STATION', commerce(0, 3)),
                                                     ('BUILDING_HZ_RADIOCARBON_LABORATORY', commerce(0, 3))])),
              ('SpecialistCounts', spec_slots([('SPECIALIST_SCIENTIST', 2)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 12)]))],
         gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_SCIENCE', 9)],
         pedia=(
             "In 1948 Florence Lamont gave Columbia University her late husband's weekend estate on the Palisades above "
             "the Hudson, and Maurice Ewing made it the Lamont Geological Observatory, which he directed from 1949 to "
             "1972. Its research ships, above all the schooner Vema, ran echo sounders and magnetometers across every "
             "ocean and brought back thousands of cores of sea-floor mud. From those soundings Marie Tharp, who as a "
             "woman was not then allowed to sail, drew with Bruce Heezen the first physiographic map of the North "
             "Atlantic floor in 1957 and traced the rift valley along the crest of the Mid-Atlantic Ridge. Lamont's "
             "magnetic profiles and earthquake studies were among the strongest evidence for sea-floor spreading in "
             "the 1960s. Renamed Lamont-Doherty in 1969, it still keeps one of the world's great collections of "
             "deep-sea cores."),
         strat="A research wonder for a city with a seismograph station: it adds research to every seismograph "
               "station and radiocarbon laboratory in your empire.",
         icon="A rolled-out map of the ocean floor showing a long ridge with a rift down its middle, a sediment core "
              "tube lying across it.",
         splash="A wooded estate high on cliffs above a wide river, a stone mansion turned laboratory; on its terrace "
                "a woman at a drafting table inks a map of the Atlantic floor with a long mountain ridge split by a "
                "rift, while men in shirtsleeves carry long metal core tubes past racks of mud cores. Far below on "
                "the river a white three-masted research schooner steams towards the sea.",
         notes="Ocean blues and browns of the relief map, autumn trees, 1950s laboratory greys. No readable text."),
    # ------------------------------------------------ Conservation Biology (Information, cost column 87)
    dict(key='HZ_SEED_BANK', cls='REG', name='Seed Bank', tech=CB, obs=None,
         adv='ADVISOR_GROWTH', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[('Bonus', 'BONUS_REFRIGERATORS')],
         eff=[('CommerceChanges', commerce(-2)), ('YieldChanges', yields(1)), ('iHealth', 2)],
         gp=None, flav=[('FLAVOR_GROWTH', 5)],
         pedia=(
             "A seed bank keeps seeds alive for decades by drying them and storing them cold, often at about minus "
             "twenty degrees Celsius. The idea goes back to the Russian botanist Nikolai Vavilov, whose expeditions in "
             "the 1920s and 1930s gathered crop seeds from five continents into a collection in Leningrad. During the "
             "28-month siege of the city in the Second World War, several of its botanists starved to death rather "
             "than eat the seeds and potatoes in their care. By 2006 about 1,300 gene banks held some six million "
             "samples of crops and their wild relatives, and since 2008 duplicates have gone to a vault cut into the "
             "permafrost of Svalbard. When a variety fails in the field, or a war destroys a collection, the breeders "
             "can still go to the bank."),
         strat="Health and a little food for any city with refrigerators, at a small cost in gold.",
         icon="A row of sealed foil packets and small glass jars of seeds on a frosted steel shelf.",
         splash=None, notes="Frost white, steel grey, seed browns and golds. No text."),
    dict(key='HZ_WILDLIFE_CORRIDOR', cls='REG', name='Wildlife Corridor', tech=CB, obs=None,
         adv='ADVISOR_CULTURE', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[('PrereqOrBuildings', blist(['BUILDING_RANGER_STATION', 'BUILDING_STATE_PARK']))],
         eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1),
              ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', -5), ('PROPERTY_TOURISM', 3)]))],
         gp=None, flav=[('FLAVOR_CULTURE', 3), ('FLAVOR_GROWTH', 3)],
         pedia=(
             "A wildlife corridor joins two pieces of habitat that farms, towns or roads have cut apart, so that animals "
             "can move between them, find mates and shift their ranges as the climate changes. Conservation biologists "
             "learned that small isolated reserves slowly lose their species, while connected ones keep them. "
             "Corridors can be strips of forest along rivers, hedgerows, or bridges and tunnels built for animals. In "
             "Banff National Park in Canada, crossings over and under the Trans-Canada Highway, begun in the 1980s, "
             "have been used more than 200,000 times and have cut collisions with wildlife by about 80 percent. Larger "
             "schemes link whole mountain ranges, from Yellowstone to the Yukon, or join reserves across national "
             "borders."),
         strat="Happiness, culture and visitors, and a little cleaner air, for a city with a ranger station or a "
               "state park.",
         icon="A green bridge covered in grass and young trees arching over a highway, a deer crossing it.",
         splash=None, notes="Forest green, asphalt grey, mountain blue. No text."),
    dict(key='HZ_RED_LIST', cls='WW', name='Red List of Threatened Species', tech=CB, obs=None,
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_LIBRARY', sizes=(3, 0, 1, 2), asset=10,
         gates=[('ConstructCondition', pop_gate(12)),
                ('PrereqInCityBuildings', blist(['BUILDING_HZ_WILDLIFE_CORRIDOR']))],
         eff=[('CommerceChanges', commerce(0, 0, 5)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('iHappiness', 1),
              ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SEED_BANK', commerce(0, 3)),
                                                     ('BUILDING_HZ_WILDLIFE_CORRIDOR', commerce(0, 0, 3))])),
              ('SpecialistCounts', spec_slots([('SPECIALIST_SCIENTIST', 1)]))],
         gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_GROWTH', 5), ('FLAVOR_SCIENCE', 3)],
         pedia=(
             "The International Union for Conservation of Nature, founded at Fontainebleau in 1948, began in 1964 to "
             "keep lists of animals and plants in danger of extinction; the first Red Data Lists, of mammals and "
             "birds, appeared in 1966. Since the 1990s every species is assessed against the same numerical criteria "
             "of population size, decline and range, and placed in a category from Least Concern through Vulnerable, "
             "Endangered and Critically Endangered to Extinct in the Wild and Extinct. By 2023 more than 150,000 "
             "species had been assessed, and some 42,000 of them were found to be at risk. The Red List tells "
             "governments, scientists and donors where effort is most needed, and its categories have become the "
             "common language of conservation."),
         strat="A culture wonder for a city with a wildlife corridor: it adds research to every seed bank and culture "
               "to every wildlife corridor you own.",
         icon="A thick red book standing open, a small panda and a sprouting seedling drawn on its pages.",
         splash="A bright modern conference hall: on a huge wall screen glows a grid of animal and plant portraits - "
                "tiger, frog, orchid, albatross, coral - each framed in a band of colour from green to deep red, while "
                "scientists from many nations sit at long tables with papers and laptops; in the foreground a field "
                "biologist in muddy boots sets a thick red binder down on the table.",
         notes="Clean whites and greys, the colour band green-yellow-orange-red. No readable text."),
    # ------------------------------------------------ Carbon Capture (Nanotech, cost column 106)
    dict(key='HZ_DIRECT_AIR_CAPTURE_PLANT', cls='REG', name='Direct Air Capture Plant', tech=CC, obs=None,
         adv='ADVISOR_GROWTH', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_CHEMICALS')],
         eff=[('CommerceChanges', commerce(-4)), ('iHealth', 1),
              ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', -40)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 4)],
         pedia=(
             "A direct air capture plant pulls carbon dioxide out of ordinary air. Banks of large fans draw air across a "
             "liquid solvent or a solid sorbent that binds the gas; heat or a vacuum then releases it as a pure stream, "
             "and the sorbent is used again. Because carbon dioxide is only about four hundredths of one percent of the "
             "air, the plants need a great deal of energy, between one and two and a half megawatt-hours of "
             "electricity for each tonne removed by current estimates. The first commercial plant opened at Hinwil in "
             "Switzerland in 2017, capturing about 900 tonnes a year and selling it to a greenhouse next door. The "
             "captured gas can be stored underground, turned into stone, or used to make fuels and chemicals."),
         strat="A powered plant that clears a great deal of air pollution and makes the city a little healthier, "
               "at a cost in gold; it needs chemicals.",
         icon="A tall wall of large round fans in a steel frame, faint blue arrows of air flowing in.",
         splash=None, notes="Steel grey, clean white, sky blue. No text."),
    dict(key='HZ_MINERAL_CARBONATION_WORKS', cls='REG', name='Mineral Carbonation Works', tech=CC, obs=None,
         adv='ADVISOR_ECONOMY', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DIRECT_AIR_CAPTURE_PLANT']))],
         eff=[('YieldChanges', yields(0, 3)),
              ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', -20)]))],
         gp=None, flav=[('FLAVOR_PRODUCTION', 3), ('FLAVOR_GROWTH', 2)],
         pedia=(
             "Mineral carbonation turns carbon dioxide into stone. When the gas is dissolved in water and pumped into "
             "basalt, it reacts with the calcium, magnesium and iron in the rock and settles out as carbonate minerals "
             "such as calcite, which stay put for geological time. Nature does the same, slowly, wherever rain "
             "weathers basalt. At the Hellisheidi geothermal power plant in Iceland the Carbfix project began injecting "
             "in 2012; a study published in 2016 found that about 95 percent of the injected carbon had turned into "
             "minerals within two years, using some 25 tonnes of water for every tonne of gas. Other works react "
             "crushed olivine or mine waste with carbon dioxide above ground, making carbonate rock that can be used "
             "as aggregate in building."),
         strat="Turns the carbon from a direct air capture plant into building stone: production and cleaner air.",
         icon="A wellhead with pipes going down into dark basalt, white calcite crystals filling the rock's holes.",
         splash=None, notes="Basalt black, calcite white, pipe orange, moss green. No text."),
    # ------------------------------------------------ De-Extinction (Nanotech, cost column 105)
    dict(key='HZ_ANCIENT_DNA_LABORATORY', cls='REG', name='Ancient DNA Laboratory', tech=DE, obs=None,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(1, 1, 1, 1), asset=2,
         gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_CLONING_LABORATORY']))],
         eff=[('CommerceChanges', commerce(-10, 12)),
              ('BonusCommercePercentChanges', bonus_commerce([('BONUS_FOSSILS', percents(0, 300))])),
              ('SpecialistCounts', spec_slots([('SPECIALIST_SCIENTIST', 1)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 6)]))],
         gp=None, flav=[('FLAVOR_SCIENCE', 6)],
         pedia=(
             "An ancient DNA laboratory recovers genetic material from bones, teeth, hair, seeds and sediments that may "
             "be many thousands of years old. The molecules are short, damaged and scarce, and the slightest trace of "
             "a living person's DNA can swamp them, so the work is done under extremely sterile conditions, with "
             "tags that mark the sample's own molecules and statistics that estimate the contamination. The field "
             "began in 1984 with a fragment from a museum quagga and grew quickly once the polymerase chain reaction "
             "could copy tiny amounts. Mammoth teeth from Siberia have given DNA more than a million years old, and in "
             "2022 sediments in Greenland gave genetic material two million years old. These archives are the "
             "blueprints from which lost species may one day be rebuilt."),
         strat="A strong research laboratory with a place for a scientist, for a city with a cloning laboratory; "
               "fossils make it more productive.",
         icon="A sealed glass vial holding a fragment of old bone, a blue double helix glowing behind it.",
         splash=None, notes="Sterile white, bone ivory, glowing blue. No text."),
]

# ---- re-home proposals (rehome_check.py verdicts recorded 2026-11-14)
REHOME = [
    ('BUILDING_HZ_GIGATON_AIR_CAPTURE', 'building', 'TECH_NOVUS_CHEMISTRY', CC,
     'it IS the subject (a gigaton direct-air-capture works); rehome_check: column 104 -> 106.5, LATER by 2.5, '
     'stranded nothing -> VERDICT SAFE-LATER. TB adds only ordinary capture buildings next to it.'),
    ('BUILDING_PLEISTOCENE_PARK', 'building', 'TECH_MAINSTREAM_CLONING', DE,
     'the live wonder (cloned ice-age grazers on a taiga reserve, needs a Cloning Factory) is the subject of '
     'De-Extinction, which still requires Mainstream Cloning; rehome_check: column 102 -> 105, LATER by 3, stranded '
     'nothing -> VERDICT SAFE-LATER.'),
    ('BUILDING_SVALBARD_GLOBAL_SEED_VAULT', 'building', 'TECH_GENETICS', CB,
     'a seed bank is the plan\'s own example for Conservation Biology; rehome_check: column 84 -> 87.5, LATER by 3.5 '
     '-> VERDICT RISKY, 1 stranded: BUILDING_HZ_LEGACY_CONSERVATION (needs it, PrereqAmountBuildings). Propose ONLY '
     'together with the next row; otherwise drop both.'),
    ('BUILDING_HZ_LEGACY_CONSERVATION', 'building', 'TECH_GENETICS', CB,
     'World Conservation Trust (needs Yellowstone, Kew Gardens and the Svalbard vault): conservation is its subject, '
     'and it must move with the vault; rehome_check: column 84 -> 87.5, LATER by 3.5, stranded nothing -> VERDICT '
     'SAFE-LATER.'),
]

# ---- great people of the thread (none living; none in names_existing_r7.tsv)
GP_NAMES = [
    ('UNIT_SCIENTIST', 'Luca Ghini', '1490-1556; taught medicinal plants at Bologna and Pisa, credited with the herbarium'),
    ('UNIT_SCIENTIST', 'Joseph Banks', '1743-1820; naturalist on Cook\'s Endeavour, long president of the Royal Society'),
    ('UNIT_SCIENTIST', 'Alexander von Humboldt', '1769-1859; explored Spanish America 1799-1804, founder of plant geography'),
    ('UNIT_SCIENTIST', 'Aime Bonpland', '1773-1858; botanist of Humboldt\'s American journey'),
    ('UNIT_SCIENTIST', 'Alfred Russel Wallace', '1823-1913; co-discoverer of natural selection (Linnean Society, 1858)'),
    ('UNIT_GREAT_ADMIRAL', 'Robert FitzRoy', '1805-1865; captain of HMS Beagle 1831-1836, later founder of weather forecasts'),
    ('UNIT_SCIENTIST', 'Alfred Wegener', '1880-1930; proposed continental drift in 1912, died on the Greenland ice'),
    ('UNIT_SCIENTIST', 'Harry Hess', '1906-1969; proposed sea-floor spreading in 1960'),
    ('UNIT_SCIENTIST', 'Willard Libby', '1908-1980; invented radiocarbon dating, Nobel Prize in Chemistry 1960'),
    ('UNIT_SCIENTIST', 'Nikolai Vavilov', '1887-1943; gathered the world\'s first great crop seed collection'),
    ('UNIT_SCIENTIST', 'Rachel Carson', '1907-1964; marine biologist, author of Silent Spring (1962)'),
]

HINTS = [
    "The Linnean Society needs several Root-Cutter's Gardens and Herbaria in your empire, and once built it "
    "makes every one of them more learned.",
    "Acclimatization Gardens go out of use when you learn Conservation Biology - but by then your Herbaria do more "
    "research than ever.",
]


# ================================================================== writers
def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        out.append('%s<%s>' % (t, tag))
        for x in v[2]:
            out.append('%s\t<%s>%s</%s>' % (t, v[1], x, v[1]))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def building_xml(b):
    t = 'BUILDING_' + b['key']
    cls = b['cls']
    L = [('Type', t)]
    if cls == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif cls == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', b['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if cls in ('WW', 'NW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']))
    if b['sound']:
        L.append(('ConstructSound', b['sound']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', b['tech'])]
    L += b['gates']
    if b['obs']:
        L.append(('ObsoleteTech', b['obs']))
    s = b['sizes']
    L += [('iCost', cost(b['tech'], cls)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    pm = None
    for tag, v in b['eff']:
        if tag == 'PropertyManipulators':
            pm = v
            continue
        L.append((tag, v))
    if b['gp']:
        L += [('GreatPeopleUnitType', b['gp'][0]), ('iGreatPeopleRateChange', b['gp'][1])]
    L.append(('iAsset', b['asset']))
    L.append(('Flavors', flavors(b['flav'])))
    if cls == 'WW':
        L += [('iConquestProb', 100), ('bNukeImmune', 1)]
    elif cls == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66))
    if pm:
        L.append(('PropertyManipulators', pm))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def bad_chars(s):
    return any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&\t[]')


def check():
    problems = []
    keys = [b['key'] for b in B]
    if len(set(keys)) != len(keys):
        problems.append('duplicate building key')
    if sorted(t['type'] for t in TECHS) != sorted(PLAN):
        problems.append('TECHS do not match the plan rows of thread TB')
    for t in TECHS:
        tt = t['type']
        if not any(b['tech'] == tt for b in B if b['cls'] == 'REG'):
            problems.append('%s unlocks no ordinary building' % tt)
        n = words(t['pedia'])
        if not 120 <= n <= 200:
            problems.append('%s pedia %d words (120-200)' % (tt, n))
        q = t['quote']
        if len(q) > 220 or not re.match(r'^"[^"]+" - \S', q):
            problems.append('%s quote form/length (%d)' % (tt, len(q)))
        for f in ('pedia', 'quote', 'strat', 'icon', 'qsrc'):
            if bad_chars(t[f].replace('"', '')) if f == 'quote' else bad_chars(t[f]):
                problems.append('%s %s: forbidden character' % (tt, f))
    for b in B:
        k = b['key']
        if (b['cls'] in ('WW', 'NW')) != (b['splash'] is not None):
            problems.append('%s: splash brief must exist exactly for wonders' % k)
        for f in ('name', 'pedia', 'strat', 'icon', 'notes'):
            if bad_chars(b[f]):
                problems.append('%s %s: forbidden character' % (k, f))
        if b['splash'] and bad_chars(b['splash']):
            problems.append('%s splash: forbidden character' % k)
        n = words(b['pedia'])
        if not 90 <= n <= 160:
            problems.append('%s: pedia %d words (90-160)' % (k, n))
        if re.search(r'\d', b['strat']):
            problems.append('%s: strategy holds a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', b['strat'])) > 2:
            problems.append('%s: strategy has more than two sentences' % k)
    return problems


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')


def main():
    problems = check()
    # building XML
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TB (round 7 "Tapestry", thread "the Naturalist"): %d ordinary buildings, '
           '%d World Wonders, the capstone National Wonder -->' % (
               sum(1 for b in B if b['cls'] == 'REG'), sum(1 for b in B if b['cls'] == 'WW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for b in B:
        xml += building_xml(b)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join(TB, 'Modules', 'Horizons', 'Horizons_TB_CIV4BuildingInfos.xml'), xml)

    # game text: technologies first, then buildings
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        tx.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        text(k, PLAN[t['type']]['name'])
        text(k + '_PEDIA', t['pedia'])
        text(k + '_QUOTE', t['quote'])
        text(k + '_STRATEGY', t['strat'])
    for b in B:
        k = 'TXT_KEY_BUILDING_' + b['key']
        text(k, b['name'])
        text(k + '_PEDIA', b['pedia'])
        text(k + '_STRATEGY', b['strat'])
    tx.append('</Civ4GameText>')
    write(os.path.join(TB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TB_CIV4GameText.xml'), tx)

    # techs_TB.tsv
    rows = ['\t'.join(('type', 'advisor', 'flavors', 'effects', 'quote_source'))]
    for t in TECHS:
        rows.append('\t'.join((t['type'], t['adv'], t['flav'], t['eff'], t['qsrc'])))
    write(os.path.join(TB, 'techs_TB.tsv'), rows)

    # art_TB.tsv
    rows = ['\t'.join(('id', 'kind', 'subject', 'brief'))]
    for t in TECHS:
        rows.append('\t'.join(('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon',
                               'Technology: ' + PLAN[t['type']]['name'],
                               t['icon'] + ' One bold emblem that reads at 48 px; no text.')))
    for b in B:
        i = b['key'].lower()
        kind = {'WW': 'World Wonder', 'NW': 'National Wonder', 'REG': 'building'}[b['cls']]
        rows.append('\t'.join((i, 'icon', '%s: %s' % (kind, b['name']),
                               b['icon'] + ' ' + b['notes'] + ' Button: one bold silhouette, readable at 64 px.')))
        if b['splash']:
            rows.append('\t'.join((i, 'splash', '%s: %s' % (kind, b['name']), b['splash'] + ' ' + b['notes'])))
    write(os.path.join(TB, 'art_TB.tsv'), rows)

    # rehome_TB.tsv, gp_names_TB.tsv, hints_TB.json
    rows = ['\t'.join(('type', 'kind', 'old_tech', 'new_tech', 'why'))] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TB, 'rehome_TB.tsv'), rows)
    rows = ['\t'.join(('unit', 'name', 'note'))] + ['\t'.join(r) for r in GP_NAMES]
    write(os.path.join(TB, 'gp_names_TB.tsv'), rows)
    write(os.path.join(TB, 'hints_TB.json'), [json.dumps(HINTS, indent=2)])

    n = dict((c, sum(1 for b in B if b['cls'] == c)) for c in ('WW', 'NW', 'REG'))
    print('technologies %d; buildings %d (WW %d, NW %d, ordinary %d)' % (len(TECHS), len(B), n['WW'], n['NW'], n['REG']))
    for t in TECHS:
        print('  tech %-34s col %-3s pedia %3d w  quote %3d ch' % (t['type'], PLAN[t['type']]['cost_col'],
                                                                  words(t['pedia']), len(t['quote'])))
    for b in B:
        print('  %-3s %-36s %-32s %6d  pedia %3d w' % (b['cls'], b['key'], b['tech'], cost(b['tech'], b['cls']),
                                                      words(b['pedia'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
    else:
        print('no problems')


if __name__ == '__main__':
    main()
