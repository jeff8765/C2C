# -*- coding: ascii -*-
"""Generator for Horizons batch FC (round 8 "Crescendo", family "Faith and firms"): eight corporations.

    python gen_fc.py

ONE table (CORPS below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_FC_CIV4CorporationInfo.xml      8 corporations, iTGAIndex 23-30
  Modules\\Horizons\\Horizons_FC_CIV4BuildingInfos.xml        8 headquarters + 8 offices (franchise buildings)
  Modules\\Horizons\\Horizons_FC_CIV4UnitInfos.xml            8 executives
  Modules\\Horizons\\Horizons_FC_CIV4ArtDefines_Unit.xml      8 unit art defines (live models, new buttons)
  Modules\\Horizons\\zDepend_Horizons_FC_CIV4UnitInfos.xml    Great Person merge entries (the founding route)
  XML\\GameText\\Modules\\Horizons\\Horizons_FC_CIV4GameText.xml
  art_FC.tsv
Edit here and re-run; never hand-edit the generated files. notes_FC.md is written by hand.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(FC))
R8 = os.path.join(HZ, 'content', 'r8')

EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
         'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
SOL = EARTH + SPACE          # the space firms: founded on Earth by a Great Person, working everywhere in Sol

EXEC_COST_SHARE = 0.32       # live executive 275 against the ordinary building cost 870 at Mass Transit


def tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


TECHS = dict((r['type'], r) for r in tsv(os.path.join(R8, 'tech_tree_r8.tsv')))
LEVELS = dict((int(r['iGridX']), r) for r in tsv(os.path.join(R8, 'cost_levels_r8.tsv')))


def reg_cost(tech):
    """The mod's cost table, ordinary building, at the live technology's column (cost_levels_r8.tsv)."""
    return int(LEVELS[int(TECHS[tech]['iGridX'])]['rule_REG'])


def exec_cost(tech):
    return int(round(reg_cost(tech) * EXEC_COST_SHARE / 5.0)) * 5


# ====================================================================================== THE TABLE
# Per corporation:
#   key       Type suffix (CORPORATION_HZ_<key>), tga, name (display)
#   bonuses   prereq bonuses - disjoint from the 23 live corporations and from each other (verify_fc.py)
#   corp      dict: maint (iMaintenance, hundredths per prereq bonus), hqc (HeadquarterCommerces g,r,c),
#             com (CommercesProduced g,r,c per bonus, hundredths), yld (YieldsProduced f,p,c), hap, hea
#   tech      HQ PrereqTech (a LIVE enabled technology), cats (map categories of HQ, office, executive)
#   gp        Great Person units whose <Buildings> list gets the HQ (merge entries); gp[0] = GreatPeopleUnitType
#   hq        dict: type, name, pop, eff (list of (tag, value)), pedia, strategy, icon
#   office    dict: type, name, eff, pedia, strategy, icon
#   unit      dict: type, name, art (art define to clone), space (bool), pedia, help, icon
#   pedia     the corporation's own Civilopedia text; glyph = glyph brief

def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]))


def bym(bonuses, f=0, p=0, c=0):
    """BonusYieldModifiers: the same percent on each of the corporation's own bonuses."""
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(f, p, c))]) for b in bonuses])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


CORPS = []


def C(**k):
    CORPS.append(k)


# ------------------------------------------------------------------------------------------- 23 Hansa (Medieval)
HANSA_B = ['BONUS_FUR', 'BONUS_WAX', 'BONUS_AMBER']
C(key='HANSA', tga=23, name='Hanseatic League', bonuses=HANSA_B, tech='TECH_GUILDS', cats=EARTH,
  gp=['UNIT_MERCHANT'],
  corp=dict(maint=100, hqc=(4, 0, 0), com=(150, 0, 0), yld=(0, 0, 0), hap=0, hea=0),
  pedia="The Hanseatic League, or Hansa, was an association of merchants and market towns of northern Germany and "
        "the Baltic that ruled the trade of northern Europe from the thirteenth century to the sixteenth. Its towns, "
        "led by Luebeck, met in assemblies called Hanseatic Diets and kept four great trading posts abroad, the "
        "Kontore: the Steelyard in London, Bruges in Flanders, Bryggen at Bergen in Norway and the Peterhof at "
        "Novgorod. From the east came furs, beeswax, timber, resin, flax, honey, grain and the amber of the Baltic "
        "shores; from Bergen came dried stockfish, from Flanders and England cloth. The goods sailed in the "
        "broad-bellied cog, the ship on the towns' seals. When Denmark threatened the Baltic trade the towns went to "
        "war and won the Peace of Stralsund in 1370. The rise of strong territorial states and of the Atlantic trade "
        "wore the league down, and its last Diet met in 1669.",
  glyph='A small single-masted cog with a square sail, in dark red on a white round badge. Shape: the cog; colour: '
        'Hanseatic red.',
  hq=dict(type='BUILDING_HZ_HANSEATIC_DIET_HALL', name='Hanseatic Diet Hall', pop=6,
          eff=[('CommerceChanges', commerce(3))],
          pedia="The Hanseatic Diet was the assembly of the league's towns. It met irregularly, most often in "
                "Luebeck, where envoys of the member towns sat together to decide on embargoes, on privileges "
                "abroad, on war and on peace. The league had no standing government and no army of its own, and "
                "the Diet's decisions bound only the towns that accepted them; even so, for three centuries these "
                "meetings let scattered merchant towns from Flanders to Livonia speak with one voice. The last Diet "
                "met in 1669 with only a few towns present, but Luebeck, Hamburg and Bremen kept the name of "
                "Hanseatic towns long after.",
          strategy="Founds the Hanseatic League. A Great Merchant builds it in a city of size 6 or more once you know "
                   "Guilds. The league works in cities that have Fur, Wax or Amber and turns each of them into gold.",
          icon='A tall brick Gothic town hall facade with stepped gables and a row of pointed arched windows, a red and '
               'white banner over the door. Dark red brick, white trim.'),
  office=dict(type='BUILDING_HZ_HANSEATIC_KONTOR', name='Hanseatic Kontor',
              eff=[('CommerceChanges', commerce(2)), ('BonusYieldModifiers', bym(HANSA_B, c=5))],
              pedia="The Kontore were the Hansa's trading posts in foreign towns. At Bryggen in Bergen, the Steelyard "
                    "in London and the Peterhof in Novgorod the German merchants lived together under their own "
                    "rules and elders, with their own warehouses, scales and church, and dealt with the townspeople "
                    "under privileges granted by the local ruler. Young men served years there as apprentices before "
                    "they could trade on their own account. The wooden wharf houses of Bryggen still stand on the "
                    "Bergen waterfront and are a World Heritage Site.",
              strategy="An office of the Hanseatic League: more gold, and more commerce from the league's Fur, Wax "
                       "and Amber.",
              icon='A row of narrow wooden wharf houses with steep gables on a harbour quay, barrels and bales stacked '
                   'in front. Ochre, red and white timber against blue water.'),
  unit=dict(type='UNIT_HZ_HANSEATIC_MERCHANT', name='Hanseatic Merchant', art='ART_DEF_UNIT_MERCHANT', space=False,
            pedia="A merchant of the Hanseatic towns, travelling with his goods and his account books between "
                  "Luebeck and the Kontore abroad.",
            help='Spreads the Hanseatic League to a city that has Fur, Wax or Amber.',
            icon='A medieval merchant in a long belted wool coat and fur hat, a ledger under his arm and a sealed bale '
                 'at his feet. Brown, dark red and grey.'))

# ------------------------------------------------------------------------------------------- 24 VOC (Renaissance)
VOC_B = ['BONUS_HZ_SANDALWOOD', 'BONUS_HZ_CAMPHOR', 'BONUS_HZ_BETEL']
C(key='VOC', tga=24, name='Dutch East India Company', bonuses=VOC_B, tech='TECH_CORPORATION', cats=EARTH,
  gp=['UNIT_MERCHANT', 'UNIT_GREAT_ADMIRAL'],
  corp=dict(maint=100, hqc=(4, 0, 0), com=(200, 0, 0), yld=(0, 0, 0), hap=1, hea=0),
  pedia="The Dutch East India Company, the Vereenigde Oostindische Compagnie or VOC, was chartered by the States "
        "General of the Dutch Republic on 20 March 1602, merging the rival companies that had been sending fleets to "
        "Asia. It was one of the first joint-stock companies in the world: any citizen of the Republic could buy "
        "its shares, and the trade in them grew into the Amsterdam stock exchange. Its charter gave it the Dutch "
        "monopoly of the trade east of the Cape of Good Hope and the right to make treaties, build forts and wage "
        "war. From Batavia on Java, founded in 1619, it ran posts from the Cape, settled in 1652, to Ceylon, Timor "
        "and the island of Dejima at Nagasaki, for two centuries the only place where Europeans could trade with "
        "Japan. It bought cinnamon and areca nuts in Ceylon, sandalwood on Timor and camphor in Japan, and it made "
        "its profits by force as much as by trade. Debt and war ruined it, and the company was dissolved on 31 "
        "December 1799.",
  glyph='The interlaced letters V O C as one monogram in black on a white round badge (the company mark). Shape: the '
        'monogram; colour: black.',
  hq=dict(type='BUILDING_HZ_OOST_INDISCH_HUIS', name='Oost-Indisch Huis', pop=8,
          eff=[('CommerceChanges', commerce(4))],
          pedia="The East India House in Amsterdam, completed in 1606 and most likely designed by Hendrick de Keyser, "
                "was the first building made for the company. It held the offices of the Amsterdam chamber, "
                "warehouses, the auction room where the goods of Asia were sold, and the room where the company's "
                "directors, the Heeren XVII, often met; the company's maps and archives were kept there too. After "
                "the company's end it housed the colonial government of the Batavian Republic. Today it belongs to "
                "the University of Amsterdam, and the directors' meeting room was reconstructed in a restoration in "
                "1976.",
          strategy="Founds the Dutch East India Company. A Great Merchant or a Great Admiral builds it in a city of "
                   "size 8 or more once you know Corporation. The company works in cities that have Sandalwood, "
                   "Camphor or Betel and turns each of them into gold.",
          icon='A broad Dutch Renaissance brick building with a stone portal and the V O C monogram above the door, a '
               'canal in front. Red brick, sandstone, black monogram.'),
  office=dict(type='BUILDING_HZ_VOC_TRADING_LODGE', name='VOC Trading Lodge',
              eff=[('CommerceChanges', commerce(3)), ('BonusYieldModifiers', bym(VOC_B, c=5))],
              pedia="The company's posts in Asia were called factories, after the factors, the merchants who ran "
                    "them. Some were forts with garrisons, like Fort Concordia, built at Kupang on Timor in 1653 to "
                    "hold the sandalwood trade. Others were tolerated enclaves, like Dejima, a small artificial "
                    "island at Nagasaki where a handful of Dutchmen lived under close watch and bought copper, "
                    "porcelain and camphor from Japanese merchants. Each post kept warehouses, books and a chief, "
                    "who answered to Batavia.",
              strategy="An office of the Dutch East India Company: more gold, and more commerce from the company's "
                       "Sandalwood, Camphor and Betel.",
              icon='A whitewashed warehouse with a tiled roof behind a low wall, the Dutch tricolour on a flagpole, '
                   'crates and logs of sandalwood stacked by the gate. White, orange-red and blue.'),
  unit=dict(type='UNIT_HZ_VOC_FACTOR', name='VOC Factor', art='ART_DEF_UNIT_MERCHANT', space=False,
            pedia="A merchant of the Dutch East India Company sent out to run one of its trading posts in Asia, "
                  "buying, selling and keeping the books for the directors at home.",
            help='Spreads the Dutch East India Company to a city that has Sandalwood, Camphor or Betel.',
            icon='A 17th-century Dutch merchant in a black coat with a wide white collar and a broad-brimmed hat, '
                 'holding a quill and a ledger. Black, white and warm brown.'))

# ------------------------------------------------------------------------------- 25 Clean Room Foundries (Information)
FOUNDRY_B = ['BONUS_MICROCHIPS', 'BONUS_HZ_ZBLAN_FIBER', 'BONUS_HZ_QUBIT_ARRAYS']
C(key='CLEAN_ROOM_FOUNDRIES', tga=25, name='Clean Room Foundries', bonuses=FOUNDRY_B, tech='TECH_FLASH_MEMORY',
  cats=EARTH, gp=['UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER'],
  corp=dict(maint=75, hqc=(4, 0, 0), com=(0, 200, 0), yld=(0, 50, 0), hap=0, hea=0),
  pedia="Chips are made in clean rooms. In 1960 the physicist Willis Whitfield, at Sandia National Laboratories, "
        "worked out a room in which a constant stream of highly filtered air flushed dust away, and the clean room "
        "made the microchip industry possible, for a single speck on a wafer ruins the circuit beneath it. A chip "
        "plant, a fab, is a building of filtered air, ultra-pure water and machines that print patterns far smaller "
        "than a bacterium, and a new one costs more than a billion dollars. In 1987 a firm in Taiwan opened the "
        "first dedicated foundry, which made chips designed by other companies and sold none of its own, and the "
        "industry divided into fabless designers and foundries. Clean Room Foundries is a firm of that kind: it owns "
        "the fabs, and it makes the chips, the optical fibre and the quantum devices that other people design.",
  glyph='A square silicon chip with short pins on all four sides, in steel blue on a white round badge. Shape: the '
        'chip; colour: steel blue.',
  hq=dict(type='BUILDING_HZ_HQ_CLEAN_ROOM_FOUNDRIES', name='Clean Room Foundries Headquarters', pop=10,
          eff=[('CommerceChanges', commerce(2, 4))],
          pedia="The headquarters of a foundry is a campus of fabs: long, windowless buildings whose upper floors are "
                "filled with fans and filters and whose lower floors hold pumps, chemical stores and the plant that "
                "makes ultra-pure water. In the clean room itself people work in hooded suits under yellow light, "
                "which does not expose the light-sensitive coatings on the wafers, while sealed pods carry the "
                "wafers from machine to machine along tracks in the ceiling.",
          strategy="Founds Clean Room Foundries. A Great Scientist or a Great Engineer builds it in a city of size 10 "
                   "or more once you know Flash Memory. The firm works in cities that have Microchips, ZBLAN Optical "
                   "Fiber or Qubit Arrays and turns each of them into research and a little production.",
          icon='A long white windowless factory hall with rows of air-handling units on its roof under a clear sky. '
               'White, steel blue and silver.'),
  office=dict(type='BUILDING_HZ_WAFER_FAB', name='Wafer Fab',
              eff=[('CommerceChanges', commerce(0, 3)), ('BonusYieldModifiers', bym(FOUNDRY_B, p=5))],
              pedia="A wafer fab turns discs of pure silicon into chips. Each wafer is coated with a light-sensitive "
                    "film, exposed through a mask in a lithography machine, etched, implanted and coated again, layer "
                    "after layer, through hundreds of steps over several weeks, until it carries hundreds of chips "
                    "side by side. The share of good chips on a wafer, the yield, decides whether a fab makes money.",
              strategy="An office of Clean Room Foundries: more research, and more production from the firm's "
                       "Microchips, ZBLAN Optical Fiber and Qubit Arrays.",
              icon='A gloved hand in a clean-room suit holding up a round silicon wafer that shimmers with a rainbow '
                   'grid of chips. Silver, violet and green iridescence.'),
  unit=dict(type='UNIT_HZ_FOUNDRY_EXECUTIVE', name='Foundry Executive', art='ART_DEF_UNIT_CEO_MOONBEAN_EXECUTIVE',
            space=False,
            pedia="A manager of Clean Room Foundries, sent out to choose the site of a new fab and to sign up the "
                  "chip designers who will fill it.",
            help='Spreads Clean Room Foundries to a city that has Microchips, ZBLAN Optical Fiber or Qubit Arrays.',
            icon='A businesswoman in a dark suit holding a silicon wafer in a clear case. Charcoal, white and '
                 'iridescent violet.'))

# ------------------------------------------------------------------------------ 26 Shackleton Ice Company (Nanotech)
ICE_B = ['BONUS_HZ_WATER_ICE', 'BONUS_HZ_SINTERED_REGOLITH', 'BONUS_MOON_ROCKS']
C(key='SHACKLETON_ICE', tga=26, name='Shackleton Ice Company', bonuses=ICE_B, tech='TECH_HZ_IN_SITU_RESOURCES',
  cats=SOL, gp=['UNIT_GREAT_ENGINEER', 'UNIT_MERCHANT'],
  corp=dict(maint=25, hqc=(2, 0, 0), com=(0, 0, 0), yld=(100, 100, 0), hap=0, hea=1),
  pedia="Water is the most valuable thing on the Moon: drinking water, air to breathe and, split into hydrogen and "
        "oxygen, rocket fuel. At the lunar poles the Sun never climbs far above the horizon, and the floors of deep "
        "craters have lain in shadow for ages, cold enough to trap water. Lunar Prospector found extra hydrogen near "
        "the poles in the late 1990s, and in 2018 a study of data from the Indian probe Chandrayaan-1 found the "
        "signature of water ice on the surface in permanently shadowed places near both poles. Shackleton crater, "
        "about 21 kilometres across, lies on the south pole itself: its rim is in sunlight most of the time, its "
        "floor always dark. The Shackleton Ice Company is named for it. It mines polar ice, bakes regolith into "
        "building blocks and trades the rocks of the Moon.",
  glyph='A white crescent Moon cradling a pale blue ice crystal, on a dark grey round badge. Shape: crescent and '
        'crystal; colour: ice blue.',
  hq=dict(type='BUILDING_HZ_HQ_SHACKLETON_ICE', name='Shackleton Ice Company Headquarters', pop=12,
          eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(6))],
          pedia="In 2006 NASA named the rim of Shackleton crater a candidate site for a lunar outpost: its peaks are "
                "in sunlight most of the time, which suits solar power, and the dark, cold floor beside it may hold "
                "ice. A company that works the polar ice would keep its offices where its people are, in a city on "
                "Earth or on the Moon, and its ledgers count tonnes of ice, of oxygen and of fired regolith.",
          strategy="Founds the Shackleton Ice Company. A Great Engineer or a Great Merchant builds it in a city of "
                   "size 12 or more, on Earth or in space, once you know In-Situ Resources. The company works in "
                   "cities that have Water Ice, Sintered Regolith or Moon Rocks and turns each of them into food and "
                   "production. Its executives can travel into space, and its upkeep "
                   "stays low even in the largest cities.",
          icon='A low domed lunar base on a sunlit crater rim, solar panels standing upright beside it and a black '
               'shadowed crater beyond. Grey, white, gold panels.'),
  office=dict(type='BUILDING_HZ_POLAR_ICE_CLAIM_OFFICE', name='Polar Ice Claim Office',
              eff=[('YieldChanges', yields(2, 2)), ('BonusYieldModifiers', bym(ICE_B, f=5))],
              pedia="Who may mine the Moon is still argued over. The Outer Space Treaty of 1967 forbids any nation to "
                    "claim the Moon or any other body, but it says little about the ice and rock taken from them, "
                    "and several countries have since passed laws that let their companies own what they extract. "
                    "A claim office keeps the register of extraction sites, the survey maps of the shadowed craters "
                    "and the contracts of the crews who work them.",
              strategy="An office of the Shackleton Ice Company: more food and production, and more food from the "
                       "company's Water Ice, Sintered Regolith and Moon Rocks.",
              icon='A survey map of a crater floor pinned under a glowing tablet showing an ice-blue overlay. Grey, '
                   'ice blue and white.'),
  unit=dict(type='UNIT_HZ_ICE_PROSPECTOR', name='Ice Company Prospector', art='ART_DEF_UNIT_HZ_EMIGRANT_LINER',
            space=True,
            pedia="A prospector of the Shackleton Ice Company: half surveyor, half salesman, travelling by shuttle "
                  "between Earth and the colonies to open new claims and new depots.",
            help='Spreads the Shackleton Ice Company to a city that has Water Ice, Sintered Regolith or Moon Rocks. '
                 'Can travel between Earth and space.',
            icon='A small white shuttle with a blue ice-crystal emblem on its tail, against a grey lunar horizon. '
                 'White, ice blue, grey.'))

# ------------------------------------------------------------------------- 27 Lagrange Habitat Company (Transhuman)
HAB_B = ['BONUS_HZ_HABITAT_MODULES', 'BONUS_HZ_ORBITAL_HARVEST', 'BONUS_HZ_ORBITAL_BIOLOGICS', 'BONUS_HZ_CULTURED_MEAT']
C(key='LAGRANGE_HABITAT', tga=27, name='Lagrange Habitat Company', bonuses=HAB_B,
  tech='TECH_MEGASTRUCTURE_ENGINEERING', cats=SOL, gp=['UNIT_GREAT_ENGINEER', 'UNIT_MERCHANT'],
  corp=dict(maint=25, hqc=(2, 0, 0), com=(0, 0, 0), yld=(150, 0, 0), hap=1, hea=1),
  pedia="In 1772 Joseph-Louis Lagrange showed that in a system of two large bodies there are points where a third, "
        "small body can keep its place; two of them, L4 and L5, are stable. In September 1974 the Princeton physicist "
        "Gerard K. O'Neill published 'The Colonization of Space' in Physics Today, proposing great rotating "
        "habitats built from lunar material at the L4 and L5 points of the Earth and Moon, where they could stay "
        "without spending fuel. In 1975 he led a ten-week study of space habitats at NASA's Ames Research Center, "
        "and in 1977 he founded the Space Studies Institute to carry the work on. The Lagrange Habitat Company "
        "builds what he imagined: habitat modules, the farms and bioreactors that feed the people inside them, "
        "and the cultured meat on their tables.",
  glyph='A wheel-shaped space habitat seen at an angle, a green ring with spokes, on a white round badge. Shape: the '
        'wheel; colour: green.',
  hq=dict(type='BUILDING_HZ_HQ_LAGRANGE_HABITAT', name='Lagrange Habitat Company Headquarters', pop=12,
          eff=[('YieldChanges', yields(4)), ('CommerceChanges', commerce(8))],
          pedia="The 1975 summer study drew a wheel almost two kilometres across, the Stanford torus, with ten "
                "thousand people living in its rim under the light of great mirrors. A habitat company keeps its "
                "headquarters where its customers are: among the designers, the farmers who learn to grow crops "
                "under spin gravity and the engineers who test each module before it is joined to a ring.",
          strategy="Founds the Lagrange Habitat Company. A Great Engineer or a Great Merchant builds it in a city of "
                   "size 12 or more, on Earth or in space, once you know Megastructure Engineering. The company "
                   "works in cities that have Habitat Modules, Orbital Harvest, Orbital Biologics or Cultured Meat "
                   "and turns each of them into food. Its executives can travel into space, and its upkeep "
                   "stays low even in the largest cities.",
          icon='A great green-lined rotating ring habitat in space with sunlit farmland visible along the inside of '
               'its rim. Green, white and black space.'),
  office=dict(type='BUILDING_HZ_HABITAT_OUTFITTING_YARD', name='Habitat Outfitting Yard',
              eff=[('YieldChanges', yields(3)), ('BonusYieldModifiers', bym(HAB_B, f=5))],
              pedia="An outfitting yard fits out habitat modules before they are joined to a ring: it installs the "
                    "air and water loops, the farm racks and the bioreactors, then seals each module and tests it "
                    "under pressure. Every module that leaves the yard carries its own small ecology, which must "
                    "work from the first day.",
              strategy="An office of the Lagrange Habitat Company: more food, and more food from the company's Habitat "
                       "Modules, Orbital Harvest, Orbital Biologics and Cultured Meat.",
              icon='A cylindrical habitat module in a framework of scaffolding, its open end showing green farm racks. '
                   'Silver, green and warm light.'),
  unit=dict(type='UNIT_HZ_HABITAT_AGENT', name='Habitat Company Agent', art='ART_DEF_UNIT_HZ_EMIGRANT_LINER',
            space=True,
            pedia="An agent of the Lagrange Habitat Company, travelling between Earth and the colonies to sell "
                  "modules, sign farm contracts and set up new outfitting yards.",
            help='Spreads the Lagrange Habitat Company to a city that has Habitat Modules, Orbital Harvest, Orbital '
                 'Biologics or Cultured Meat. Can travel between Earth and space.',
            icon='A small white shuttle with a green ring emblem on its tail, a ring habitat far behind it. White, '
                 'green, black.'))

# --------------------------------------------------------------------- 28 Outer System Volatiles Company (Stellar)
VOL_B = ['BONUS_HZ_DEUTERIUM', 'BONUS_HZ_THOLIN_POLYMERS', 'BONUS_HZ_CRYOGENIC_NITROGEN']
C(key='OUTER_VOLATILES', tga=28, name='Outer System Volatiles Company', bonuses=VOL_B, tech='TECH_FUSION_SPACECRAFT',
  cats=SOL, gp=['UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER'],
  corp=dict(maint=20, hqc=(2, 0, 0), com=(100, 0, 0), yld=(0, 200, 0), hap=0, hea=0),
  pedia="Volatiles are the substances that boil or freeze at low temperatures: water, nitrogen, methane, ammonia and "
        "the light compounds of carbon. Near the Sun they are scarce; beyond the asteroid belt they are everywhere. "
        "Saturn's moon Titan has an atmosphere about 95 percent nitrogen, its surface pressure half as high "
        "again as Earth's, coloured orange by a haze of tholins, the reddish organic compounds named by Carl Sagan and Bishun Khare in "
        "1979. When New Horizons passed Pluto in July 2015 it found a basin of frozen nitrogen about 1,400 by 1,200 "
        "kilometres, and the hydrogen of the giant planets holds deuterium, the fuel of fusion. The Outer System "
        "Volatiles Company gathers them and sells them to every ship and city that burns or breathes them.",
  glyph='A rounded fuel tank with a single drop above it, in orange on a dark blue round badge. Shape: tank and drop; '
        'colour: Titan orange.',
  hq=dict(type='BUILDING_HZ_HQ_OUTER_VOLATILES', name='Outer System Volatiles Headquarters', pop=14,
          eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(10))],
          pedia="A volatiles company is a fuel company on the scale of the Solar System. Its headquarters plans "
                "the slow flights of tankers from the outer moons, buys and sells cargoes years before they arrive, "
                "and keeps the price of deuterium, nitrogen and carbon steady for the yards and cities that depend "
                "on them.",
          strategy="Founds the Outer System Volatiles Company. A Great Merchant or a Great Engineer builds it in a city "
                   "of size 14 or more, on Earth or in space, once you know Fusion Spacecraft. The company works in "
                   "cities that have Deuterium, Tholin Polymers or Cryogenic Nitrogen and turns each of them into "
                   "production and gold. Its executives can travel into space, and its upkeep "
                   "stays low even in the largest cities.",
          icon='A long tanker spacecraft with a row of spherical tanks passing in front of an orange hazy moon. '
               'Orange, steel and deep blue.'),
  office=dict(type='BUILDING_HZ_VOLATILES_BUNKERING_DEPOT', name='Volatiles Bunkering Depot',
              eff=[('YieldChanges', yields(0, 3)), ('BonusYieldModifiers', bym(VOL_B, p=5))],
              pedia="Bunkering is the old sailors' word for fuelling a ship. A bunkering depot stores volatiles in "
                    "shaded, insulated tanks, cools them so that they do not boil away, and pumps them into the "
                    "ships and the city's own plants by the tonne.",
              strategy="An office of the Outer System Volatiles Company: more production, and more production from "
                       "the company's Deuterium, Tholin Polymers and Cryogenic Nitrogen.",
              icon='A cluster of large white spherical tanks behind a sunshade, a ship docked at a fuelling arm. White, '
                   'orange and grey.'),
  unit=dict(type='UNIT_HZ_VOLATILES_BROKER', name='Volatiles Broker', art='ART_DEF_UNIT_HZ_EMIGRANT_LINER',
            space=True,
            pedia="A broker of the Outer System Volatiles Company, travelling between the cities of Sol to sign "
                  "supply contracts and open new bunkering depots.",
            help='Spreads the Outer System Volatiles Company to a city that has Deuterium, Tholin Polymers or '
                 'Cryogenic Nitrogen. Can travel between Earth and space.',
            icon='A small white shuttle with an orange drop emblem on its tail, an orange moon behind it. White, '
                 'orange, deep blue.'))

# --------------------------------------------------------------------------- 29 Sunward Power Company (Stellar)
POW_B = ['BONUS_HZ_SOLAR_PLASMA', 'BONUS_HZ_BEAMED_POWER', 'BONUS_HZ_RT_SUPERCONDUCTORS']
C(key='SUNWARD_POWER', tga=29, name='Sunward Power Company', bonuses=POW_B, tech='TECH_HZ_STATITES', cats=SOL,
  gp=['UNIT_GREAT_ENGINEER', 'UNIT_SCIENTIST'],
  corp=dict(maint=20, hqc=(2, 0, 0), com=(0, 100, 0), yld=(0, 300, 0), hap=0, hea=0),
  pedia="In November 1968 the engineer Peter Glaser proposed collecting sunlight in space, where it never sets, and "
        "beaming the energy to Earth as microwaves; in 1973 he patented the transmitting antenna and the receiving "
        "field, the rectenna. In 1975 a test at Goldstone in California sent tens of kilowatts across about a mile "
        "of desert, and in 2023 a small experiment from the California Institute of Technology beamed power between "
        "receivers in orbit and down to the ground. Later proposals went further: Robert L. Forward's statites, "
        "patented in 1993, hover on the pressure of sunlight where no orbit would hold them, and David Criswell gave "
        "the name star lifting to drawing matter from the Sun itself. The Sunward Power Company sells all of it: "
        "beamed power, superconducting lines and the plasma lifted from the Sun.",
  glyph='A rayed sun with a thin lightning stroke across it, in yellow on a dark blue round badge. Shape: the sun; '
        'colour: solar yellow.',
  hq=dict(type='BUILDING_HZ_HQ_SUNWARD_POWER', name='Sunward Power Company Headquarters', pop=14,
          eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10))],
          pedia="A power company of the Solar System sells energy that is made millions of kilometres from where it "
                "is used. Its headquarters schedules the beams, balances the load between collectors, cities and "
                "shipyards, and watches the Sun's weather, for a storm on the Sun can cut its output in an hour.",
          strategy="Founds the Sunward Power Company. A Great Engineer or a Great Scientist builds it in a city of size "
                   "14 or more, on Earth or in space, once you know Statites. The company works in cities that have "
                   "Lifted Solar Plasma, Beamed Power or Room-Temperature Superconductors and turns each of them into "
                   "production and research. Its executives can travel into space, and its upkeep "
                   "stays low even in the largest cities.",
          icon='A vast thin solar collector of hexagonal panels in space with a pale beam reaching down toward a '
               'planet. Gold, white and deep blue.'),
  office=dict(type='BUILDING_HZ_POWER_BEAMING_EXCHANGE', name='Power Beaming Exchange',
              eff=[('YieldChanges', yields(0, 4)), ('BonusYieldModifiers', bym(POW_B, p=5))],
              pedia="A power exchange buys energy from the collectors and sells it to the city. Its rectennas, fields "
                    "of low wire antennas, turn the incoming beam back into electricity; its control room matches "
                    "what the beams deliver to what the city draws, minute by minute.",
              strategy="An office of the Sunward Power Company: more production, and more production from the "
                       "company's Lifted Solar Plasma, Beamed Power and Room-Temperature Superconductors.",
              icon='A wide field of low mesh antennas under a pale beam from the sky, a control building at its edge. '
                   'Silver, yellow and green.'),
  unit=dict(type='UNIT_HZ_POWER_AGENT', name='Power Company Agent', art='ART_DEF_UNIT_HZ_EMIGRANT_LINER',
            space=True,
            pedia="An agent of the Sunward Power Company, travelling between the cities of Sol to sell power "
                  "contracts and to build new exchanges.",
            help='Spreads the Sunward Power Company to a city that has Lifted Solar Plasma, Beamed Power or '
                 'Room-Temperature Superconductors. Can travel between Earth and space.',
            icon='A small white shuttle with a yellow sun emblem on its tail, the Sun glaring behind it. White, '
                 'yellow, deep blue.'))

# ------------------------------------------------------------------------- 30 Deep Space Shipwrights (Stellar)
SHIP_B = ['BONUS_HZ_LIGHTSAIL_FILM', 'BONUS_HZ_DEEP_DIAMOND', 'BONUS_HZ_MICROGRAVITY_ALLOYS']
C(key='DEEP_SPACE_SHIPWRIGHTS', tga=30, name='Deep Space Shipwrights', bonuses=SHIP_B,
  tech='TECH_HZ_GENERATION_SHIPS', cats=SOL, gp=['UNIT_GREAT_ENGINEER', 'UNIT_GREAT_ADMIRAL'],
  corp=dict(maint=20, hqc=(2, 0, 0), com=(100, 0, 0), yld=(0, 200, 0), hap=0, hea=0),
  pedia="A ship too large or too fragile to be launched from a planet has to be built in space. The materials are "
        "already known. In 2010 the Japanese probe IKAROS unfurled a sail of polyimide 7.5 micrometres thick and "
        "became the first spacecraft to sail on sunlight between the planets. In 1984 Robert L. Forward worked out "
        "how lasers could push light sails to other stars and back. In 2017 a team at the SLAC laboratory turned "
        "plastic into tiny diamonds with laser shocks at pressures like those deep inside Uranus and Neptune, where "
        "carbon may fall as diamond rain. Alloys cast without gravity, sails thinner than a hair and diamond from "
        "the ice giants are the stock of the Deep Space Shipwrights, who build the long ships of the last age.",
  glyph='A wide square sail with a small hull at its centre, in white on a deep violet round badge. Shape: the '
        'sail; colour: white on violet.',
  hq=dict(type='BUILDING_HZ_HQ_DEEP_SPACE_SHIPWRIGHTS', name='Deep Space Shipwrights Headquarters', pop=14,
          eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(10))],
          pedia="The shipwrights' headquarters is a drawing office and a ledger as much as a yard: it keeps the "
                "designs of hulls that take decades to build, the contracts of the families who will crew them, and "
                "the accounts of materials gathered from the whole Solar System.",
          strategy="Founds the Deep Space Shipwrights. A Great Engineer or a Great Admiral builds it in a city of size "
                   "14 or more, on Earth or in space, once you know Generation Ships. The company works in cities "
                   "that have Lightsail Film, Deep Diamond or Microgravity Alloys and turns each of them into "
                   "production and gold. Its executives can travel into space, and its upkeep "
                   "stays low even in the largest cities.",
          icon='The skeleton of an enormous ship hull inside an orbital construction frame, small craft and lights '
               'around it. Silver, violet and black.'),
  office=dict(type='BUILDING_HZ_ORBITAL_SLIPWAY', name='Orbital Slipway',
              eff=[('YieldChanges', yields(0, 3)), ('BonusYieldModifiers', bym(SHIP_B, p=5))],
              pedia="On Earth a ship is built on a slipway and slides into the water. In space the slipway is an open "
                    "frame in orbit, where robots and crews join hull sections cast and grown elsewhere, stretch "
                    "sails between booms and test each system before the ship leaves the frame under its own power.",
              strategy="An office of the Deep Space Shipwrights: more production, and more production from the "
                       "company's Lightsail Film, Deep Diamond and Microgravity Alloys.",
              icon='An open lattice frame in orbit holding a half-built ship hull, a sheet of shining sail film being '
                   'unrolled beside it. Silver, white and violet.'),
  unit=dict(type='UNIT_HZ_SHIPWRIGHTS_AGENT', name="Shipwrights' Agent", art='ART_DEF_UNIT_HZ_EMIGRANT_LINER',
            space=True,
            pedia="An agent of the Deep Space Shipwrights, travelling between the cities of Sol to take orders for "
                  "ships and to set up new slipways.",
            help='Spreads the Deep Space Shipwrights to a city that has Lightsail Film, Deep Diamond or Microgravity '
                 'Alloys. Can travel between Earth and space.',
            icon='A small white shuttle with a violet sail emblem on its tail, a ship frame in orbit behind it. White, '
                 'violet, black.'))


# ====================================================================================== EMIT
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def entry(elem, L, ind=2):
    out = ['\t' * ind + '<%s>' % elem]
    for tag, v in L:
        emit_value(out, ind + 1, tag, v)
    out.append('\t' * ind + '</%s>' % elem)
    return out


def cats(c):
    return [('MapCategoryType', x) for x in c]


def corp_type(c):
    return 'CORPORATION_HZ_' + c['key']


def plain_list(child, vals):
    return ('list', child, list(vals))


def corporation_xml(c):
    k = c['corp']
    t = corp_type(c)
    L = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('TechPrereq', 'NONE'), ('iHealth', k['hea']), ('iHappiness', k['hap']), ('iSpread', 50),
         ('iSpreadFactor', 200), ('iSpreadCost', 50), ('iMaintenance', k['maint']),
         ('iTGAIndex', c['tga']), ('PrereqBonuses', [('BonusType', b) for b in c['bonuses']]),
         ('HeadquarterCommerces', plain_list('iHeadquarterCommerce', k['hqc'])), ('BonusProduced', 'NONE'),
         ('CommercesProduced', plain_list('iCommerceProduced', k['com'])),
         ('YieldsProduced', plain_list('iYieldProduced', k['yld'])),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_corp_%s.dds' % c['key'].lower()),
         ('MovieFile', 'NONE'), ('MovieSound', 'NONE'), ('Sound', 'AS2D_BUILD_BANK')]   # order = the schema's
    return entry('CorporationInfo', L)


def hq_xml(c):
    h = c['hq']
    t = h['type']
    L = [('Type', t), ('iMaxGlobalInstances', 1), ('MapCategoryTypes', cats(c['cats'])),
         ('SpecialBuildingType', 'SPECIALBUILDING_CORPORATION_HQ'),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', 'ADVISOR_ECONOMY'), ('ArtDefineTag', 'ART_DEF_' + t),
         ('ConstructSound', 'AS2D_BUILD_BANK'), ('fVisibilityPriority', 1), ('PrereqTech', c['tech']),
         ('iPrereqPopulation', h['pop'])]
    L += h['eff']
    L += [('GreatPeopleUnitType', c['gp'][0]), ('iGreatPeopleRateChange', 1),
          ('FoundsCorporation', corp_type(c)), ('GlobalCorporationCommerce', corp_type(c)), ('iAsset', 8),
          ('Flavors', flavors([('GOLD', 10)])), ('iConquestProb', 100), ('bNukeImmune', 1)]
    return entry('BuildingInfo', L)


def office_xml(c):
    o = c['office']
    t = o['type']
    L = [('Type', t), ('MapCategoryTypes', cats(c['cats'])), ('SpecialBuildingType', 'SPECIALBUILDING_CORPORATION'),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', 'ADVISOR_ECONOMY'), ('ArtDefineTag', 'ART_DEF_' + t),
         ('ConstructSound', 'AS2D_BUILD_BANK'), ('fVisibilityPriority', 1), ('PrereqTech', c['tech']),
         ('PrereqCorporation', corp_type(c)),
         ('iCost', reg_cost(c['tech'])), ('iCostSizeModifier', 1), ('iCostCountModifier', 1),
         ('iCostMaterialsModifier', 1), ('iCostComplexityModifier', 1), ('iHurryCostModifier', 100)]
    L += o['eff']
    L += [('iAsset', 8), ('Flavors', flavors([('GOLD', 10)])), ('iConquestProb', 100), ('bNukeImmune', 1)]
    return entry('BuildingInfo', L)


EXEC_SUB = ['UNITCOMBAT_PACIFIST', 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_SPECIES_HUMAN', 'UNITCOMBAT_MOTILITY_FOOT',
            'UNITCOMBAT_QUALITY_PATHETIC', 'UNITCOMBAT_GROUP_PARTY', 'UNITCOMBAT_SIZE_MEDIUM',
            'UNITCOMBAT_HEALS_AS_PEOPLE']


def unit_xml(c):
    u = c['unit']
    t = u['type']
    L = [('Type', t), ('iInstanceCostModifier', 10), ('Special', 'SPECIALUNIT_PEOPLE'),
         ('Combat', 'UNITCOMBAT_EXECUTIVE'), ('SubCombatTypes', [('SubCombatType', s) for s in EXEC_SUB]),
         ('Domain', 'DOMAIN_LAND'), ('MapCategoryTypes', cats(c['cats']))]
    if u['space']:
        L.append(('TerrainImpassableTypes', [('TerrainType', 'TERRAIN_SUN')]))
    L += [('DefaultUnitAI', 'UNITAI_MISSIONARY'), ('Description', 'TXT_KEY_' + t),
          ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Help', 'TXT_KEY_' + t + '_HELP'),
          ('Advisor', 'ADVISOR_ECONOMY')]
    if u['space']:
        L += [('bCanMoveAllTerrain', 1), ('bCanMoveImpassable', 1), ('bIgnoreTerrainCost', 1)]
    L += [('UnitAIs', [('UnitAI', [('UnitAIType', 'UNITAI_MISSIONARY'), ('bUnitAI', 1)])]),
          ('CorporationSpreads', [('CorporationSpread', [('CorporationType', corp_type(c)),
                                                         ('iCorporationSpread', 40)])]),
          ('PrereqCorporation', corp_type(c)),
          ('PrereqAndBuildings', [('BuildingType', c['hq']['type'])]),
          ('iCost', exec_cost(c['tech'])), ('iAdvancedStartCost', -1), ('iBaseUpkeep', 1),
          ('iMoves', 4 if u['space'] else 2), ('iAsset', 1),
          ('UnitMeshGroups', [('iGroupSize', 1), ('fMaxSpeed', 1.75), ('fPadTime', 1), ('iMeleeWaveSize', 1),
                              ('iRangedWaveSize', 1),
                              ('UnitMeshGroup', [('iRequired', 1), ('EarlyArtDefineTag', 'ART_DEF_' + t),
                                                 ('LateArtDefineTag', 'ART_DEF_' + t)])]),
          ('FormationType', 'FORMATION_TYPE_DEFAULT')]
    return entry('UnitInfo', L)


# Unit art: every model, animation and shadow is a live one; Type and Button are new.
ART_CLONES = {
    'ART_DEF_UNIT_MERCHANT': [
        ('fScale', 0.44), ('fInterfaceScale', 0.8), ('NIF', 'Art/Units/GreatPeople/Merchant/GreatMerchantAncient.nif'),
        ('KFM', 'Art/Units/GreatPeople/Merchant/GreatMerchantAncient.kfm'),
        ('SHADERNIF', 'Art/Units/GreatPeople/Merchant/GreatMerchantAncient_FX.nif'),
        ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/GreatMerchantShadow.nif'),
                       ('ShadowAttachNode', 'BIP Pelvis'), ('fShadowScale', 1.0)]),
        ('fBattleDistance', 0.35), ('fRangedDeathTime', 0.31), ('TrainSound', 'AS2D_UNIT_BUILD_UNIT')],
    'ART_DEF_UNIT_CEO_MOONBEAN_EXECUTIVE': [
        ('fScale', 0.44), ('fInterfaceScale', 1.0), ('NIF', 'Art/units/Vincentz_Corporations/Executive/CEO.nif'),
        ('KFM', 'Art/Units/CEO/CEO.kfm'), ('SHADERNIF', 'Art/units/Vincentz_Corporations/Executive/CEO.nif'),
        ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/UnitShadow.nif'),
                       ('ShadowAttachNode', 'BIP Pelvis'), ('fShadowScale', 1.0)]),
        ('fBattleDistance', 0.35), ('fRangedDeathTime', 0.31), ('TrainSound', 'AS2D_UNIT_BUILD_UNIT')],
    'ART_DEF_UNIT_HZ_EMIGRANT_LINER': [
        ('fScale', 0.35), ('fInterfaceScale', 1.0), ('bActAsAir', 1), ('NIF', 'Art/Units/spacecraft_settler/shuttle.nif'),
        ('KFM', 'Art/Units/Gunship/GunShip.kfm'), ('SHADERNIF', 'Art/Units/spacecraft_settler/shuttle.nif'),
        ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/StealthBomberShadow.nif'),
                       ('ShadowAttachNode', 'BIP Pelvis'), ('fShadowScale', 0.5)]),
        ('iDamageStates', 4), ('fBattleDistance', 0.35), ('fRangedDeathTime', 0.31), ('bSmoothMove', 1),
        ('fBankRate', 0.35), ('TrainSound', 'AS2D_UNIT_BUILD_UNIT'), ('PatrolSound', 'AS3D_UN_JET_PATROL'),
        ('SelectionSound', 'AS3D_UN_JET_COMMAND_PATROL'), ('ActionSound', 'AS3D_UN_JET_COMMAND_PATROL')],
}


def unit_art_xml(c):
    u = c['unit']
    i = u['type'][len('UNIT_HZ_'):].lower()
    L = [('Type', 'ART_DEF_' + u['type']), ('Button', 'Art/Interface/Buttons/Horizons/hz_%s.dds' % i)]
    L += ART_CLONES[u['art']]
    out = ['\t\t<!-- %s: clone of %s (live model), new Type and Button only -->' % (u['name'], u['art'])]
    return out + entry('UnitArtInfo', L)


def gp_merges():
    lists = {}
    for c in CORPS:
        for g in c['gp']:
            lists.setdefault(g, []).append(c['hq']['type'])
    out = []
    for g in ['UNIT_MERCHANT', 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_GREAT_ADMIRAL']:
        if g in lists:
            out += entry('UnitInfo', [('Type', g), ('Buildings', [('BuildingType', b) for b in lists[g]]),
                                      ('FormationType', 'FORMATION_TYPE_DEFAULT')])
    return out, lists


def text_entries():
    out = []
    for c in CORPS:
        t = 'TXT_KEY_' + corp_type(c)
        out += [(t, c['name']), (t + '_PEDIA', c['pedia'])]
        for part in (c['hq'], c['office']):
            k = 'TXT_KEY_' + part['type']
            out += [(k, part['name']), (k + '_PEDIA', part['pedia']), (k + '_STRATEGY', part['strategy'])]
        u = c['unit']
        k = 'TXT_KEY_' + u['type']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def doc(comment, root, schema, inner, body):
    return '\n'.join(["<?xml version='1.0' encoding='UTF-8'?>", '<!-- %s -->' % comment,
                      '<%s xmlns="x-schema:../../XML/Schema/%s">' % (root, schema), '\t<%s>' % inner]
                     + body + ['\t</%s>' % inner, '</%s>' % root, ''])


def main():
    mod = os.path.join(FC, 'Modules', 'Horizons')
    body = []
    for c in CORPS:
        body += corporation_xml(c)
    write(os.path.join(mod, 'Horizons_FC_CIV4CorporationInfo.xml'),
          doc('Horizons module, batch FC (round 8 "Crescendo"): eight corporations, iTGAIndex 23-30, prereq bonuses '
              'disjoint from every live corporation. Generated by _work/gen_fc.py',
              'Civ4CorporationInfo', 'C2C_CIV4GameInfoSchema.xml', 'CorporationInfos', body))
    body = []
    for c in CORPS:
        body += hq_xml(c) + office_xml(c)
    write(os.path.join(mod, 'Horizons_FC_CIV4BuildingInfos.xml'),
          doc('Horizons module, batch FC: the headquarters (built by a Great Person, no iCost) and the office of each '
              'corporation. Generated by _work/gen_fc.py',
              'Civ4BuildingInfos', 'C2C_CIV4BuildingsSchema.xml', 'BuildingInfos', body))
    body = []
    for c in CORPS:
        body += unit_xml(c)
    write(os.path.join(mod, 'Horizons_FC_CIV4UnitInfos.xml'),
          doc('Horizons module, batch FC: one executive per corporation (clone of UNIT_MOONBEAN_EXECUTIVE; the five '
              'space firms\' executives move like the Emigrant Liner). Generated by _work/gen_fc.py',
              'Civ4UnitInfos', 'C2C_CIV4UnitSchema.xml', 'UnitInfos', body))
    merges, gpl = gp_merges()
    write(os.path.join(mod, 'zDepend_Horizons_FC_CIV4UnitInfos.xml'),
          doc('Horizons module, batch FC: Great Person merge entries - Type + Buildings (lists are united with the '
              'live ones, CvUnitInfo.cpp 5116) + restated FormationType. They let these Great People build the FC '
              'headquarters, which founds the corporations. Generated by _work/gen_fc.py',
              'Civ4UnitInfos', 'C2C_CIV4UnitSchema.xml', 'UnitInfos', merges))
    art = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch FC: executive art defines. Every model, animation and shadow is a live one; '
           'only the buttons are new. Generated by _work/gen_fc.py -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for c in CORPS:
        art += unit_art_xml(c)
    art += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(mod, 'Horizons_FC_CIV4ArtDefines_Unit.xml'), '\n'.join(art))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(FC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FC_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['id\tkind\tsubject\tbrief']
    for c in CORPS:
        cid = 'hz_corp_' + c['key'].lower()
        rows.append('\t'.join((cid, 'icon', c['name'] + ' (corporation button)',
                               'The company emblem, as in its glyph: ' + c['glyph'] + ' Corporation button: one bold image, readable at 64 px; no text.')))
        rows.append('\t'.join((cid, 'glyph', c['name'] + ' (font glyph, corporation TGA %d: cells %d and %d)'
                               % (c['tga'], 8650 + 2 * c['tga'], 8651 + 2 * c['tga']),
                               c['glyph'] + ' Two pictures at 20 px and 16 px: the badge, and the same badge with a '
                               'small gold star top right (headquarters), like the live corporation cells.')))
        for part, what in ((c['hq'], 'headquarters'), (c['office'], 'office')):
            rows.append('\t'.join(('hz_' + part['type'][len('BUILDING_HZ_'):].lower(), 'icon', part['name'],
                                   part['icon'] + ' Button icon (%s): one bold silhouette, readable at 64 px; no text.'
                                   % what)))
        u = c['unit']
        rows.append('\t'.join(('hz_' + u['type'][len('UNIT_HZ_'):].lower(), 'icon', u['name'],
                               u['icon'] + ' Unit button: one figure or craft, readable at 64 px; no text.')))
    write(os.path.join(FC, 'art_FC.tsv'), '\n'.join(rows) + '\n')

    print('written: %d corporations, %d buildings, %d units, %d merge entries, %d text entries, %d art rows'
          % (len(CORPS), 2 * len(CORPS), len(CORPS), len(gpl), len(text_entries()), len(rows) - 1))
    for c in CORPS:
        print('  TGA %d %-31s %-31s office %5d  exec %4d  %s  GP %s' % (
            c['tga'], c['name'], c['tech'], reg_cost(c['tech']), exec_cost(c['tech']),
            ' '.join(b[6:].lower() for b in c['bonuses']), '/'.join(g[5:].lower() for g in c['gp'])))


if __name__ == '__main__':
    main()
