# -*- coding: ascii -*-
"""Generator for round-14 batch NH, the thread "the Air Harvest" (food from air, gas and current) - r14-th8, 2026-12-05.

    python gen_nh.py

ONE table (below) holds every name, number and text of the batch; emit_r14t.py (identical copy in NF NH NK) writes
the XML, the texts, techs_NH.tsv and _work\\art_NH.tsv and runs the batch's own checks. Prices come from
content\\r14\\tools\\cost_r14.py at every run. Edit here and re-run; never hand-edit the generated files. Notes and
sources: _work\\notes_NH.md.
"""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emit_r14t as X  # noqa: E402
from emit_r14t import commerce, yields, blist, gbec, amount, specialists, bonuses, EARTH  # noqa: E402

BATCH = 'NH'
TITLE = 'the Air Harvest'
SCP, GFE, MES, ELA = ('TECH_HZ_SINGLE_CELL_PROTEIN', 'TECH_HZ_GAS_FERMENTATION', 'TECH_HZ_MICROBIAL_ELECTROSYNTHESIS',
                      'TECH_HZ_ELECTRO_AGRICULTURE')
ORDER = [SCP, GFE, MES, ELA]
ABSENT = {}
# the plan's "Pruteen Plant" is a brand name (ICI's product): renamed for the rule "no brands as item names"
RENAMED = {'BUILDING_HZ_PRUTEEN_PLANT': 'BUILDING_HZ_BILLINGHAM_PROTEIN_PLANT'}
SCI, ENGR, SCIS = 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'SPECIALIST_SCIENTIST'
ECO = 'TECH_ECOLOGICAL_ENGINEERING'     # live Information-era home of the MELiSSA Pilot Plant (DECISIONS_R14 12)

# ====================================================================================== technologies
TECHS = {}
TECHS[SCP] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_PRODUCTION:2;FLAVOR_SCIENCE:2', eff='',
    qsrc='Thomas Robert Malthus, An Essay on the Principle of Population (London, 1798), chapter 1; verbatim from '
         'the 1798 text, Project Gutenberg eBook 4239 (checked by the reviewer 2026-12-06)',
    pedia="Yeast has fed people and animals for as long as bread and beer have been made, but growing microbes for "
          "their protein alone is a twentieth-century idea. By the middle of the 1960s about a quarter of a million "
          "tonnes of food yeast were produced each year around the world, and in 1966 Carroll Wilson of the "
          "Massachusetts Institute of Technology coined the name single-cell protein. Oil companies saw a use for "
          "their waxes: in March 1963 a pilot plant at the Lavera refinery in France began growing yeast on "
          "paraffin, and the Soviet Union later built large plants of the same kind before closing them over fears "
          "for health. In Britain the chemical company ICI grew a bacterium on methanol for animal feed, and "
          "scientists paid by the flour miller J. Arthur Rank found in 1968 a mould that became a meat substitute, "
          "on sale from 1985. Microbes multiply in hours, need no farmland and can be fed on almost any simple "
          "source of carbon.",
    quote='"Population, when unchecked, increases in a geometrical ratio. Subsistence increases only in an '
          'arithmetical ratio." - Thomas Robert Malthus, 1798',
    strat="Single-Cell Protein brings the Single-Cell Protein Plant, the Mycoprotein Works, the Yeast Feed Factory, "
          "the Culture Collection and the Billingham Protein Plant.",
    icon='A round microscope view of rod-shaped bacteria, a small spoon of pale protein powder beside the lens. '
         'Cream, violet and steel.')
TECHS[GFE] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:3', eff='',
    qsrc='European Space Agency, news release on the inauguration of the MELiSSA pilot plant in Barcelona (June 2009), '
         'esa.int "Life support pilot plant paves the way to Moon and beyond" (fetched 2026-12-05) - an honest '
         'epigraph from a primary document',
    pedia="Some bacteria need neither sugar nor light. Since the first half of the twentieth century microbiologists "
          "have known species that live on hydrogen, oxygen and carbon dioxide alone, drawing their energy from the "
          "hydrogen and building their bodies from the carbon of the gas. One of them, now called Cupriavidus "
          "necator, was long named Hydrogenomonas eutrophus, the well-nourished hydrogen bacterium. Grown in a closed "
          "tank on hydrogen made by splitting water with electricity, such bacteria give a dry flour rich in "
          "protein, and in the 2020s protein flours of this kind were being tested for safety as human food. The "
          "same idea serves life in space: the European Space Agency's MELiSSA programme, begun in 1989, designs "
          "loops of microbes, algae and plants that turn the waste and breath of a crew back into food, water and "
          "oxygen. Gas Fermentation here makes such processes an industry: protein brewed from air, water and "
          "power, on land that no farmer needs.",
    quote='"MELiSSA ... is an artificial ecosystem to recover food, water and oxygen from waste (faeces and urine), '
          'carbon dioxide and minerals." - European Space Agency, 2009',
    strat="Gas Fermentation brings the Gas-Fermentation Plant, the Hydrogen Bacteria Farm, the Flue Gas Feed Plant and "
          "the Institute of Microbial Food, the thread's crowning institution.",
    icon='A water droplet splitting into two hydrogen bubbles and one oxygen bubble above a small heap of protein '
         'flour. Sky blue, white and cream.')
TECHS[MES] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:3;FLAVOR_SCIENCE:2', eff='',
    qsrc='K. P. Nevin, T. L. Woodard, A. E. Franks, Z. M. Summers, D. R. Lovley, "Microbial electrosynthesis: feeding '
         'microbes electricity to convert carbon dioxide and water to multicarbon extracellular organic compounds", '
         'mBio 1 (2010), e00103-10 - last sentence of the abstract (Europe PMC, PMID 20714445, fetched 2026-12-05)',
    pedia="In 2010 a paper in the journal mBio reported that the bacterium Sporomusa ovata, growing as a "
          "film on a graphite electrode, could take electrons straight from the electrode and use them to turn "
          "carbon dioxide and water into acetate and small amounts of other compounds. More than eighty-five "
          "percent of the electrons consumed ended up in the products. The authors called the process microbial "
          "electrosynthesis: feeding microbes electricity. Acetate is a simple food for many other organisms, and "
          "the current can come from the Sun or the wind, so the method joins power stations to the making of feed "
          "and chemicals with no green plant in between. Researchers have since grown other microbes on cathodes, "
          "sought longer and more valuable molecules, and suggested using the products to feed plants. Microbial "
          "Electrosynthesis here becomes a working industry: halls of living electrodes that turn current, water "
          "and carbon dioxide into the raw stuff of food, wherever power can be made.",
    quote='"...microbial production of multicarbon organic compounds from carbon dioxide and water with electricity '
          'as the energy source is feasible." - mBio, 2010',
    strat="Microbial Electrosynthesis brings the Electrosynthesis Cell Hall, which makes food and production from "
          "electricity.",
    icon='A dark graphite plate glowing with a thin green film of microbes, a lightning spark touching its edge. '
         'Charcoal, bright green and electric blue.')
TECHS[ELA] = dict(
    adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:3', eff='',
    qsrc='E. C. Hann, S. Overa, M. Harland-Dunaway, A. F. Narvaez, D. N. Le, M. L. Orozco-Cardenas, F. Jiao, R. E. '
         'Jinkerson, "A hybrid inorganic-biological artificial photosynthesis system for energy-efficient food '
         'production", Nature Food 3 (2022) - last sentence of the abstract (Europe PMC, PMID 37118051, doi '
         '10.1038/s43016-022-00530-x, fetched 2026-12-05)',
    pedia="Plants turn only a small part of the sunlight that falls on a field into food. In 2022 a research team "
          "reported a pair of electrolysers that turned carbon dioxide into a concentrated stream of acetate, the "
          "salt of vinegar, and grew yeast, a mushroom-forming fungus and a green alga on it in complete darkness; "
          "nine crop plants they tested took carbon from acetate into their tissues. Coupled to solar panels, they "
          "estimated, such a system could turn sunlight into food about four times more efficiently than "
          "photosynthesis. In 2024 several of the same researchers named the idea electro-agriculture in the journal "
          "Joule: crops engineered to feed on acetate as well as light, grown indoors in stacked rooms, beginning "
          "with lettuce and tomatoes, with the aim of plants that live on acetate alone and of farmland given back "
          "to nature. No crop yet does so. Electro-Agriculture here carries the proposal through, to fields without "
          "sunlight in halls beneath cities and under ice.",
    quote='"This technology allows for a reimagination of how food can be produced in controlled environments." - '
          'Nature Food, 2022',
    strat="Electro-Agriculture brings the Acetate Plant and the Dark Farm, which grows food without sunlight.",
    icon='A single tomato plant in total darkness beside a solar panel and a flask of clear liquid joined by a '
         'glowing wire. Red, green, black and electric blue.')

# ====================================================================================== buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('props', [])
    SPEC.append(k)


SCPP, MYC, YEA, CUL, GFP, HBF, FGF, ECH, ACE, DRK = (
    'BUILDING_HZ_SINGLE_CELL_PROTEIN_PLANT', 'BUILDING_HZ_MYCOPROTEIN_WORKS', 'BUILDING_HZ_YEAST_FEED_FACTORY',
    'BUILDING_HZ_CULTURE_COLLECTION', 'BUILDING_HZ_GAS_FERMENTATION_PLANT', 'BUILDING_HZ_HYDROGEN_BACTERIA_FARM',
    'BUILDING_HZ_FLUE_GAS_FEED_PLANT', 'BUILDING_HZ_ELECTROSYNTHESIS_CELL_HALL', 'BUILDING_HZ_ACETATE_PLANT',
    'BUILDING_HZ_DARK_FARM')
PROTEIN_LINE = [SCPP, GFP]          # the Single-Cell Protein Plant is replaced by the Gas-Fermentation Plant

# ------------------------------------------------------------------ Single-Cell Protein (Atomic)
B(key='HZ_SINGLE_CELL_PROTEIN_PLANT', kind='REG', name='Single-Cell Protein Plant', tech=SCP, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), replaced_by=GFP,
  gates=[('PrereqBonuses', bonuses(['BONUS_OIL', 'BONUS_NATURAL_GAS'])), ('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(3, 1))],
  props=[('AIR_POLLUTION', 2)], flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='+3 food, +1 production, air pollution 2; needs power and Oil or Natural Gas; replaced by the '
          'Gas-Fermentation Plant',
  pedia="A single-cell protein plant grows bacteria for their protein. A tall fermenter is filled with water and "
        "mineral salts and fed without pause with methanol or another simple source of carbon, with ammonia for "
        "nitrogen and a great deal of air. The bacteria multiply quickly and are drawn off as a thin broth, "
        "separated, dried and milled into a pale powder rich in protein. The plant must be kept sterile, because "
        "any stray microbe could take over the culture, and the heat of growth must be carried away by cooling "
        "water. The powder went into animal feed, tested first on growing pigs. Plants of this kind were built "
        "while oil and gas were cheap, and their fortunes rose and fell with the prices of methanol and of "
        "competing feeds.",
  strategy="Bacteria grown on methanol add food and a little production to a powered city with oil or natural gas. "
           "The Gas-Fermentation Plant replaces it later.",
  icon='A squat steel tank lying on its side with a round sight glass of bubbling cream broth, a sack of feed '
       'beside it. Silver, cream and blue.',
  splash=None)

B(key='HZ_MYCOPROTEIN_WORKS', kind='REG', name='Mycoprotein Works', tech=SCP, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(2)), ('iHealth', 1)],
  props=[], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+2 food, +2 gold, +1 health; needs power',
  pedia="Mycoprotein is the dense, fibrous mass of a mould grown in a vat. In the middle of the 1960s the British "
        "businessman J. Arthur Rank paid for research into turning his surplus wheat into protein, and his "
        "scientists, after testing some three thousand fungi, chose in 1968 a strain of Fusarium venenatum found "
        "near the Thames at Marlow. Grown in fermenters on sugar, air and mineral salts, the threads of "
        "the fungus are harvested and heated to break down most of their nucleic acid, as safety rules require, "
        "then pressed and flavoured into foods with the bite of meat. A meat substitute made in this way went on "
        "sale in Britain in 1985 and is now sold across Europe and North America.",
  strategy="A works that grows a fungus into meat-like food adds food, gold and health to a powered city. Two of them "
           "are needed for the Institute of Microbial Food.",
  icon='A cut block of pale fibrous fungus protein on a board, fine mould threads curling from one edge. Cream, '
       'beige and green.',
  splash=None)

B(key='HZ_YEAST_FEED_FACTORY', kind='REG', name='Yeast Feed Factory', tech=SCP, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(2, 1)), ('CommerceChanges', commerce(1))],
  props=[('WATER_POLLUTION', 1)], flav=[('GROWTH', 3), ('PRODUCTION', 1)],
  summary='+2 food, +1 production, +1 gold, water pollution 1',
  pedia="Fodder yeast is grown on cheap sugars that people cannot eat. Torula yeast, Cyberlindnera jadinii, grows "
        "well on the wood liquor left over from making paper, which is rich in wood sugars, and molasses and other "
        "wastes serve as well. In the 1960s oil companies grew yeasts on the waxy paraffins of crude oil: a pilot "
        "plant at the Lavera refinery in France began work in March 1963, and a second was approved for Grangemouth "
        "in Scotland. By 1970 the Soviet Union alone made some 900,000 tonnes of food and fodder yeast a year, and "
        "it later built large plants feeding yeast on paraffin, closed in the end over fears about traces of oil "
        "in the feed. A yeast feed factory dries its yeast into a protein supplement for herds and flocks.",
  strategy="A factory of fodder yeast adds food and a little production and gold. Every one you own earns more gold "
           "once the Billingham Protein Plant is built.",
  icon='A wooden trough of brown feed pellets with a glass flask of foaming yeast beside it. Brown, amber and '
       'cream.',
  splash=None)

B(key='HZ_CULTURE_COLLECTION', kind='REG', name='Culture Collection', tech=SCP, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(0, 3)), ('SpecialistCounts', specialists([(SCIS, 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='+3 research, 1 Scientist slot, education 3',
  pedia="A culture collection keeps living microbes on file. Each strain is grown, checked for purity, given a "
        "number and stored, dried in sealed glass ampoules or frozen in liquid nitrogen, so that it can be woken "
        "years later and sent to any laboratory that asks for it. The American Type Culture Collection was "
        "founded in 1925 as a national centre for depositing and distributing microbial specimens and now sends "
        "them to more than 150 countries, and many nations keep collections of their own. Industrial "
        "microbiology depends on them: a strain that makes protein, an antibiotic or an enzyme is kept safe there, "
        "and its keepers can prove years later that it is still the same strain.",
  strategy="A bank of living microbes adds research and a place for a scientist. Two of them are needed for the "
           "Institute of Microbial Food, and the MELiSSA Pilot Plant needs one in its city.",
  icon='A rack of small sealed glass ampoules in a frosty steel drawer, wisps of cold vapour rising. Steel, ice blue '
       'and white.',
  splash=None)

B(key='HZ_BILLINGHAM_PROTEIN_PLANT', kind='WW', name='Billingham Protein Plant', tech=SCP, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 3),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 10), ('PrereqOrBuildings', blist(PROTEIN_LINE))],
  eff=[('YieldChanges', yields(4, 10)), ('CommerceChanges', commerce(8, 6, 3)),
       ('GlobalBuildingExtraCommerces', gbec([(SCPP, (2,)), (YEA, (1,))])), ('iHealth', 1)],
  gp=(ENGR, 2), props=[('AIR_POLLUTION', 3)], flav=[('GROWTH', 5), ('PRODUCTION', 4), ('GOLD', 2)], nuke=False,
  summary='+4 food, +10 production, +8 gold, +6 research, +3 culture, +1 health, every Single-Cell Protein Plant +2 '
          'gold, every Yeast Feed Factory +1 gold, Great Engineer points, air pollution 3; needs power, pop 10 and a '
          'Single-Cell Protein or Gas-Fermentation Plant',
  pedia="At Billingham on the Tees, where the chemical company ICI had opened the world's first low-pressure "
        "methanol plant in 1966, the company's scientists set out to turn methanol into food. They grew the "
        "bacterium Methylophilus methylotrophus on methanol, ammonia and air and dried the cells into a protein "
        "feed sold as Pruteen, the first single-cell protein made as animal feed. In the late 1970s a commercial "
        "production unit was built on Belasis Avenue, a short way from the main works. Its start coincided with "
        "rising prices of gas and methanol and falling prices of competing feeds, and the product was given up in "
        "the late 1980s. The know-how of the plant was not lost: the company went on to develop a food protein "
        "from a fungus together with the millers Rank Hovis McDougall.",
  strategy="The great protein works on the Tees adds food, production, gold and Great Engineers, and every "
           "Single-Cell Protein Plant and Yeast Feed Factory you own earns more. It needs power and a Single-Cell "
           "Protein Plant or its successor in the city.",
  icon='A huge cylindrical fermenter tower beside a riverside chemical works, steam rising. Steel grey, white steam '
       'and river blue.',
  splash='The chemical works at Billingham on the River Tees around 1980: a giant pale fermenter tower, tall as a '
         'church spire, rises among pipe racks, gasholders and steaming cooling towers, while workers in hard hats '
         'cross a gantry and sacks of pale protein feed are loaded onto a lorry. Steel grey, white steam, rust red '
         'and overcast sky.')

# ------------------------------------------------------------------ Gas Fermentation (Transhuman)
B(key='HZ_GAS_FERMENTATION_PLANT', kind='REG', name='Gas-Fermentation Plant', tech=GFE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(8, 2))],
  props=[], flav=[('GROWTH', 5), ('PRODUCTION', 2)],
  summary='+8 food, +2 production; needs power; replaces the Single-Cell Protein Plant',
  pedia="A gas-fermentation plant grows protein from gases. Water is split by electricity into hydrogen and "
        "oxygen, carbon dioxide is taken from the air or from a chimney, and the gases are bubbled through tanks "
        "of hydrogen-oxidising bacteria, which take their energy from the hydrogen and their carbon from the "
        "carbon dioxide. The broth is drawn off, the cells are dried into a flour rich in protein, and the water "
        "goes round again. The plant needs no fields, no sunlight and little water, only power and a source of "
        "nitrogen, and it can stand anywhere: in a desert, on a coast or in the middle of a city. Protein flours "
        "of this kind were being tested for safety as food in the 2020s; here they are an ordinary industry.",
  strategy="Bacteria fed on hydrogen and carbon dioxide add much food and some production to a powered city. It "
           "replaces the Single-Cell Protein Plant.",
  icon='A row of rounded glass tanks of pale green broth linked by pipes to a white electrolyser box. Pale green, '
       'white and steel.',
  splash=None)

B(key='HZ_HYDROGEN_BACTERIA_FARM', kind='REG', name='Hydrogen Bacteria Farm', tech=GFE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)], replaced_by=DRK,
  eff=[('YieldChanges', yields(6)), ('iHealth', 1)],
  props=[], flav=[('GROWTH', 5)],
  summary='+6 food, +1 health; needs power; replaced by the Dark Farm',
  pedia="Beside every large electrolyser that splits water for hydrogen, a hydrogen bacteria farm can make food "
        "from the same gas. Its tanks hold bacteria of the kind once grouped as Hydrogenomonas, the hydrogen "
        "monads, which microbiologists isolated in the first half of the twentieth century for their ability to "
        "live on hydrogen. A small stream of hydrogen, oxygen and carbon dioxide keeps them growing, and the farm "
        "skims off cells day and night, presses and dries them, and sends the protein flour to bakeries and feed "
        "mills nearby. The farm is small, quiet and clean, and a town can run several of them at the edges of its "
        "power stations and hydrogen works.",
  strategy="A small farm of hydrogen bacteria adds food and a little health to a powered city. The Dark Farm "
           "replaces it.",
  icon='A single squat white tank with a hydrogen gas bottle beside it and a sack of pale flour. White, pale '
       'yellow and blue.',
  splash=None)

B(key='HZ_FLUE_GAS_FEED_PLANT', kind='REG', name='Flue Gas Feed Plant', tech=GFE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(5)), ('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', -10)], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+5 food, +2 gold, air pollution -10; needs power',
  pedia="A flue gas feed plant takes the carbon dioxide from the chimney of a power station or a cement kiln "
        "before it reaches the sky. The gas is washed of dust, sulphur and other poisons, then fed with hydrogen "
        "to bacteria that build it into their own bodies, and the bacteria are dried into a protein meal for fish "
        "farms and livestock. The plant earns twice: it keeps carbon dioxide and some of the smoke out of the air, "
        "and it sells feed that would otherwise have needed fields of soya. Engineers began to design such plants "
        "once captured carbon had to be put to some use, and here they stand beside every large chimney.",
  strategy="Turning the carbon of chimneys into feed adds food and gold and cleans the air of a powered city.",
  icon='A factory chimney whose smoke curls down into a green fermenting tank, a pile of feed pellets below. Grey, '
       'green and brown.',
  splash=None)

B(key='HZ_CAPSTONE_AIR_HARVEST', kind='NW', name='Institute of Microbial Food', tech=GFE, adv='ADVISOR_GROWTH',
  capstone='AIR_HARVEST', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(MYC, 2), (CUL, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(20, 30)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(MYC, (3,)), (CUL, (0, 5)), (GFP, (3,)), (HBF, (3,)), (FGF, (3,))]))],
  gp=(SCI, 4), props=[('EDUCATION', 10)], flav=[('GROWTH', 5), ('SCIENCE', 4)],
  summary='capstone: every Mycoprotein Works, Gas-Fermentation Plant, Hydrogen Bacteria Farm and Flue Gas Feed Plant '
          '+3 gold, every Culture Collection +5 research; +20 gold, +30 research, +10 percent research, Great Scientist '
          'points, education '
          '10; needs 2 Mycoprotein Works and 2 Culture Collections (not scaled by map size)',
  pedia="In the 1960s and 1970s governments and companies treated microbial protein as a strategic industry. The "
        "Soviet Union gave it a ministry of its own, the Ministry of the Microbiological Industry, which by 1989 "
        "ran eight large plants growing fodder yeast; in France and Britain oil and chemical companies ran pilot "
        "plants, and Alfred Champagnat, whose research at the Lavera refinery had begun the work on yeast grown on "
        "oil, received the UNESCO Science Prize in 1976. Every such programme needed the same core: a collection of "
        "selected strains kept alive and pure, pilot fermenters where a process could run for months before a full "
        "plant was risked, and laboratories that proved the product safe to eat. An institute of microbial food "
        "gathers these under one roof and trains the engineers and microbiologists of a nation's protein industry.",
  strategy="The national pilot plant and strain bank of microbial food strengthens every protein works you own. It "
           "needs two Mycoprotein Works and two Culture Collections in your empire.",
  icon='A round seal with a fermenter flask, a wheat ear and a coiled microbe on a deep green field. Green, gold and '
       'white.',
  splash='A long modern laboratory hall: rows of glass pilot fermenters bubbling in pale greens and yellows stand '
         'beside walls of frosty sample freezers, while researchers in white coats take samples and a large window '
         'shows a city skyline beyond. Glass green, white, steel and soft daylight.')

# The MELiSSA Pilot Plant (2009) is Information-era; its thread technology Gas Fermentation is Transhuman, two eras
# later - DECISIONS_R14 12: homed on a live Information technology (Ecological Engineering: closed artificial
# ecosystems) and priced there.
B(key='HZ_MELISSA_PILOT_PLANT', kind='WW', name='MELiSSA Pilot Plant', tech=ECO, adv='ADVISOR_SCIENCE',
  rehome='DECISIONS_R14 12: 2009 (Information) - thread tech Gas Fermentation is Transhuman',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist([CUL]))],
  eff=[('CommerceChanges', commerce(0, 12)), ('CommerceModifiers', commerce(0, 5)), ('iHealth', 3),
       ('GlobalBuildingExtraCommerces', gbec([(CUL, (0, 1))]))],
  gp=(SCI, 2), props=[('EDUCATION', 6)], flav=[('SCIENCE', 6), ('GROWTH', 4)], nuke=True,
  summary='+12 research, +5 percent research, +3 health, every Culture Collection +1 research, Great Scientist '
          'points, education 6; needs pop 12 and a Culture Collection',
  pedia="MELiSSA, the Micro-Ecological Life Support System Alternative, is a European Space Agency programme begun "
        "in 1989 to build an artificial ecosystem that turns the waste and breath of a crew back into food, water "
        "and oxygen. Its loop has five linked compartments: two in which microbes break down the waste, one in "
        "which bacteria turn ammonium into nitrate, one in which cyanobacteria and higher plants make oxygen and "
        "food, and the crew itself. Its pilot plant, in the School of Engineering of the Autonomous "
        "University of Barcelona, was inaugurated in June 2009. Its crew is forty rats, which together breathe as "
        "much oxygen as one person, kept under close veterinary care while the loop is closed step by step. By "
        "2023 the programme had grown into a consortium of about thirty organisations across Europe.",
  strategy="The pilot plant of a closed life-support loop brings research, a research bonus, health and Great "
           "Scientists, and every Culture Collection you own learns more. It needs a Culture Collection in the city.",
  icon='A ring of five linked glass chambers, one green with plants, around a small sealed habitat. Green, glass '
       'blue and white.',
  splash='Inside a bright university laboratory in Barcelona in 2009: a ring of tall glass bioreactors glowing '
         'green, orange and clear, linked by steel pipes to a chamber of lettuce under lamps and a small sealed '
         'animal habitat, while engineers in lab coats check a control screen. Glass green, orange, white and '
         'Mediterranean light.')

# ------------------------------------------------------------------ Microbial Electrosynthesis (Transhuman)
B(key='HZ_ELECTROSYNTHESIS_CELL_HALL', kind='REG', name='Electrosynthesis Cell Hall', tech=MES, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 3), gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(6, 4))],
  props=[], flav=[('GROWTH', 4), ('PRODUCTION', 4)],
  summary='+6 food, +4 production; needs power',
  pedia="An electrosynthesis cell hall is a factory of electrodes. Rows of tanks hold plates or felts of graphite "
        "on which films of bacteria grow, fed with water, carbon dioxide and a steady electric current. At the "
        "cathodes the bacteria take up electrons and build acetate and other simple compounds, which are pumped "
        "away to feed yeasts, fungi and algae, or refined into chemicals. The hall uses no sunlight and no "
        "farmland; its output depends on the power it receives and on the health of its living films, which "
        "engineers watch for clogging and for stray microbes. It is the factory form of the experiment of 2010 in "
        "which more than eighty-five percent of the electrons consumed ended up in the products.",
  strategy="Halls of electrodes coated with living bacteria turn power into food and production in a powered city.",
  icon='Long rows of black electrode plates standing in shallow green-lit tanks inside a hall. Black, green and '
       'electric blue.',
  splash=None)

# ------------------------------------------------------------------ Electro-Agriculture (Stellar)
B(key='HZ_ACETATE_PLANT', kind='REG', name='Acetate Plant', tech=ELA, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(4, 3)), ('CommerceChanges', commerce(4))],
  props=[], flav=[('GROWTH', 4), ('PRODUCTION', 3), ('GOLD', 2)],
  summary='+4 food, +3 production, +4 gold; needs power',
  pedia="An acetate plant turns carbon dioxide and electricity into acetate, the salt of vinegar, which becomes the "
        "food of yeasts, fungi, algae and crops grown in the dark. In the method published in 2022, carbon dioxide "
        "passes through two electrolysers, one after the other, and leaves as a concentrated stream of acetate that "
        "microbes and plants can use directly. The plant needs a great deal of power, cooling water and carbon "
        "dioxide, and sends its acetate by pipe to the dark farms and fermenters around it. Here it is the heart of "
        "every district of electro-agriculture, and its output rises and falls with the power that reaches it.",
  strategy="Electrolysers that make acetate for dark crops add food, production and gold to a powered city.",
  icon='Two boxy electrolysers joined by a pipe, a clear stream of liquid pouring into a vat. White, steel and '
       'pale amber.',
  splash=None)

B(key='HZ_DARK_FARM', kind='REG', name='Dark Farm', tech=ELA, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(10)), ('iHealth', 2)],
  props=[], flav=[('GROWTH', 6)],
  summary='+10 food, +2 health; needs power; replaces the Hydrogen Bacteria Farm',
  pedia="A dark farm grows crops without sunlight. Its plants stand in stacked racks in closed halls, under city "
        "streets and in old mines, fed through their roots with acetate made from carbon dioxide and electricity, "
        "so that they need little or no light to build their bodies. The idea follows experiments of the 2020s in "
        "which yeast, fungi and algae grew on acetate in complete darkness and engineered crops learned to use "
        "acetate as well as light. A dark farm wastes no land, fears no frost or drought and can stand wherever "
        "power reaches: beneath a city, under ice, or in a valley shaded half the year. Here it is a mature "
        "industry, and the fields it frees return to forest.",
  strategy="Crops fed on acetate in the dark add much food and some health to a powered city. It replaces the "
           "Hydrogen Bacteria Farm.",
  icon='Stacked racks of green lettuces in a pitch-dark hall, lit only by thin glowing feed tubes. Green, black and '
       'amber.',
  splash=None)


if __name__ == '__main__':
    sys.exit(X.run(sys.modules[__name__]))
