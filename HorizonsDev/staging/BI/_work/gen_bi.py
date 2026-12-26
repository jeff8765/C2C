# -*- coding: ascii -*-
"""Generator for Horizons batch BI "Foundries" (round 9 "Firmament"): orbital industry, energy and the trade goods
made in orbit - 33 slot buildings (28 ordinary, 5 National Wonders) and 4 new manufactured resources.

    python gen_bi.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BI_CIV4BuildingInfos.xml         the 33 buildings
  Modules\\Horizons\\Horizons_BI_CIV4BonusInfos.xml            the 4 new trade goods (never placed on the map)
  XML\\GameText\\Modules\\Horizons\\Horizons_BI_CIV4GameText.xml every text
  art_BI.tsv, _work\\table_bi.md
Edit here and re-run; never hand-edit the generated files. notes_BI.md is written by hand.
Reads (never writes): content\\r9\\SLOTS_R9.tsv and content\\r8\\cost_levels_r8.tsv through content\\r9\\tools_wip\\hz_r9.py.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BI = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BI))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402  (read-only tables)

SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (guide 5) - exactly."""
    return COSTS[SLOTS[tech]['cost_col']][kind]


# ------------------------------------------------------------------ XML value helpers (DS pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def freebonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def bonusyieldmod(pairs):
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def bonusprodmod(pairs):                       # the building itself is built faster (schema spelling iProductonModifier)
    return ('raw', [('BonusProductionModifier', [('BonusType', b), ('iProductonModifier', n)]) for b, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', n)]) for p, n in pairs])


def static_props(pairs):
    """Static city property while the building stands (the live form for PROPERTY_FLAMMABILITY, 433 live uses).
    Review 2026-11-15: flammability is not a source-drain property and has no decay, so a PROPERTYSOURCE_CONSTANT
    on it adds its amount EVERY turn without limit (CvPropertySource.cpp CvPropertySourceConstant::getSourcePredict;
    CvProperties.cpp clearForRecalculate) - never use props() for it."""
    return ('raw', [('Property', [('PropertyType', p), ('iPropertyValue', n)]) for p, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- the four new trade goods (batch OP shape)
CARBONYL, BEARINGS, WAFERS, FABBER = ('BONUS_HZ_CARBONYL_IRON', 'BONUS_HZ_FREEFALL_BEARINGS', 'BONUS_HZ_EPITAXY_WAFERS',
                                      'BONUS_HZ_FABBER_KITS')
GOODS = [
    dict(type=CARBONYL, name='Carbonyl Iron', tech='TECH_HZ_IN_SITU_RESOURCES',
         pedia="[COLOR_HIGHLIGHT_TEXT]Carbonyl Iron[COLOR_REVERT] is iron of very high purity made by breaking down iron "
               "pentacarbonyl, a volatile compound of iron and carbon monoxide. On Earth carbonyl iron powder, in fine "
               "spheres a few micrometres across, goes into magnetic cores, into powder metallurgy and even into iron "
               "supplements. In space the same chemistry refines the natural iron-nickel of the metal asteroids without "
               "a furnace: the metal is carried off as a gas and laid down again as powder, sheet or finished shape.",
         icon='A small heap of dark grey metal powder beside a bright, smooth curved sheet of pure iron, a faint wisp of '
              'pale gas rising between them. Steel grey, silver and a touch of pale blue on black. Resource icon: one '
              'heap, one sheet, nothing else.'),
    dict(type=BEARINGS, name='Free-Fall Bearings', tech='TECH_AUTOMATED_ROBOTICS',
         pedia="[COLOR_HIGHLIGHT_TEXT]Free-Fall Bearings[COLOR_REVERT] are balls, rollers and races made in free fall, "
               "where a cooling drop of metal or a growing particle takes the shape of a perfect sphere with nothing to "
               "rest on. On Earth lead shot was once made the same way, by letting molten drops fall down a shot tower. "
               "The first product made in space and sold, in 1985, was a set of such spheres: latex beads ten "
               "micrometres across from the Space Shuttle's Monodisperse Latex Reactor, sold as a measuring standard. "
               "Bearings of the same perfection let machines run for decades without wear.",
         icon='Three perfect mirror-bright steel balls of different sizes floating in a loose triangle, one reflecting a '
              'tiny window of a space habitat. Silver and deep blue on black. Resource icon: the spheres fill the frame.'),
    dict(type=WAFERS, name='Vacuum-Epitaxy Wafers', tech='TECH_NANOELECTRONICS',
         pedia="[COLOR_HIGHLIGHT_TEXT]Vacuum-Epitaxy Wafers[COLOR_REVERT] are thin discs of semiconductor crystal on which "
               "films have been grown one layer of atoms at a time in the near-perfect vacuum behind a shield in orbit. "
               "Between 1994 and 1996 the Wake Shield Facility, flown from the Space Shuttle, grew the first crystalline "
               "films of gallium arsenide in space this way. Cleaner films make faster chips and better solar cells, "
               "and habitats use them for both.",
         icon='A single round wafer with a rainbow sheen, tilted toward the viewer, with a faint grid of tiny chips on its '
              'face. Iridescent violet and gold on black. Resource icon: the wafer fills the frame.'),
    dict(type=FABBER, name='Fabber Kits', tech='TECH_HZ_SELF_REPLICATING_MACHINES',
         pedia="[COLOR_HIGHLIGHT_TEXT]Fabber Kits[COLOR_REVERT] are crates of self-copying machinery: printers, machine "
               "tools, assemblers and the control cores to run them, packed so that a kit, given feedstock and power, "
               "builds a workshop that builds more kits. They descend from John von Neumann's theory of self-reproducing "
               "machines and from the self-replicating lunar factory sketched by a NASA summer study in 1980.",
         icon='An open sturdy crate with a small robot arm, a compact printer head and a stack of circuit cards packed '
              'inside, a second identical crate half-built beside it. Orange crate, white machines, black background. '
              'Resource icon: one crate in front, the copy behind.'),
]
GOOD_OF = dict((g['type'], g) for g in GOODS)

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW; real = True for a real proposal or history (pedia 90-160 words),
# False for an extrapolated building (60-110 words); src = sources of the facts (copied into notes_BI.md)
SPEC = []


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('splash', None)
    k.setdefault('gp', None)
    SPEC.append(k)


ENG = 'SPECIALIST_ENGINEER'
AIR, FIRE = 'PROPERTY_AIR_POLLUTION', 'PROPERTY_FLAMMABILITY'

# ================================================================== NANOTECH (15 slots)
B(key='HZ_FUSION_TORCH_WORKS', kind='REG', name='Fusion Torch Works', tech='TECH_FUSION', adv='ADVISOR_ECONOMY',
  real=False,
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10)), ('SpecialistCounts', specialists([(ENG, 1)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+8 production, +10 gold, 1 Engineer slot',
  pedia="A fusion rocket does not burn its fuel; it lets the products of fusion stream out through a magnetic nozzle. "
        "Between 1973 and 1978 a study group of the British Interplanetary Society designed Project Daedalus, an "
        "uncrewed interstellar probe driven by small pellets of deuterium and helium-3 ignited by electron beams, and "
        "later studies scaled the idea down to tugs and freighters for the Solar System. A torch works builds the "
        "magnetic nozzles, pellet injectors and radiator wings of such engines. Assembling them in orbit spares them a "
        "launch they could never survive and puts them beside the tugs that will carry them.",
  strategy="Production, a little gold and a post for an engineer. Build it early in any habitat that will build "
           "ships or tugs.",
  src='Project Daedalus: British Interplanetary Society study 1973-1978, final report JBIS supplement 1978 (Wikipedia '
      '"Project Daedalus": pulsed D/He-3 fusion, pellets ignited by electron beams).',
  icon='A stubby fusion engine with a flared magnetic nozzle ringed by copper coils, a pale violet plume just starting '
       'at its mouth, held in a workshop cradle in space. Copper, violet and steel on black.')

B(key='HZ_NANOTRUSS_SPINNING_LOFT', kind='REG', name='Nanotruss Spinning Loft', tech='TECH_NANO_ARCHITECTURE',
  adv='ADVISOR_ECONOMY', real=False,
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(8)),
       ('ExtraFreeBonuses', freebonus([('BONUS_NANOTRUSSES', 1)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+6 production, +8 gold; makes Nanotrusses (live)',
  pedia="A nanotruss is a lattice of struts each far thinner than a hair, arranged so that the whole is stiff yet "
        "mostly empty space. Laboratories have made ceramic and metal nanolattices that spring back after being "
        "crushed, but on Earth they can only be made in small pieces, because a long fragile lattice sags and snaps "
        "under its own weight. In free fall a spinning loft draws them out continuously, as a spider draws silk, and "
        "rolls them into the beams and panels of new hulls.",
  strategy="Production and a little gold; makes Nanotrusses for the empire's builders.",
  src='Ceramic nanolattices that recover after compression: L. Meza, S. Das, J. Greer, Science 345 (2014) 1322 '
      '(Caltech). The loft itself is extrapolation.',
  icon='A glowing, impossibly fine white lattice beam being drawn out of a spinning drum, like silk from a spinneret, '
       'inside an open frame in space. White, pale gold and black.')

B(key='HZ_VACUUM_ARC_FURNACE', kind='REG', name='Vacuum Arc Furnace', tech='TECH_ELECTRIC_ARC_WEAPONRY',
  adv='ADVISOR_ECONOMY', real=False,
  eff=[('YieldChanges', yields(0, 10)), ('ExtraFreeBonuses', freebonus([('BONUS_PLASMA_GENERATORS', 1)]))],
  flav=[('PRODUCTION', 6)],
  summary='+10 production; makes Plasma Generators (live)',
  pedia="On Earth the purest titanium and the nickel superalloys of jet engines are remelted by an electric arc inside "
        "a sealed vacuum chamber, so that no air can spoil the metal: the process is called vacuum arc remelting. In "
        "orbit the chamber is unnecessary. The furnace stands open to space, and its arcs melt metal with nothing "
        "around it but vacuum. The same high-current electrodes and switching gear make the compact plasma "
        "generators that power arc tools, thrusters and the habitat's defences.",
  strategy="Production and Plasma Generators for the empire. A plain, solid workshop for any habitat.",
  src='Vacuum arc remelting of titanium and nickel superalloys: standard metallurgy (Wikipedia "Vacuum arc '
      'remelting").',
  icon='A blinding blue-white electric arc between two heavy electrodes above a glowing crucible of molten metal, open '
       'to black space. Electric blue, orange and steel.')

B(key='HZ_CARBONYL_REFINERY', kind='REG', name='Carbonyl Refinery', tech='TECH_HZ_IN_SITU_RESOURCES',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10)),
       ('ExtraFreeBonuses', freebonus([(CARBONYL, 1)])), ('PropertyManipulators', props([(AIR, 10)]))],
  flav=[('PRODUCTION', 6), ('GOLD', 2)],
  summary='+8 production, +10 gold; makes Carbonyl Iron (new); +10 air pollution a turn',
  pedia="In 1890 Ludwig Mond and his assistants found that carbon monoxide combines with nickel at mild warmth to form "
        "a volatile compound, nickel carbonyl, which falls apart again into pure metal when it is heated a little "
        "more. The Mond process has refined nickel ever since. Iron forms a carbonyl too, and the metal asteroids are "
        "lumps of natural iron-nickel alloy. In the early 1990s John S. Lewis and his group at the University of "
        "Arizona deposited strong iron films from carbonyl vapour in the laboratory, as groundwork for refining the "
        "metals of asteroids in space: no ore to crush and no furnace to fire, only a gas that carries the metal off "
        "and lays it down again where it is wanted. A carbonyl refinery turns asteroid metal into pure iron powder, "
        "sheet and finished shapes. Its gas is poisonous, and the refinery keeps it sealed.",
  strategy="Production, a little gold and Carbonyl Iron, which the Mass-Driver Coil Works, the Platinum-Group "
           "Refinery, the Asteroid Retrieval Directorate and the Beam-Fed Smelting Hall need. Its gas fouls the air "
           "a little.",
  src='Mond process: Ludwig Mond, Carl Langer, Friedrich Quincke, nickel carbonyl, 1890 (Wikipedia "Mond process", '
      '"Nickel tetracarbonyl"). J. S. Lewis, "Extraction of volatiles and metals from extraterrestrial materials", '
      'University of Arizona, 1992 (NASA NTRS 19930017493): strong iron films from carbonyl CVD.',
  icon='A row of sealed steel retorts linked by pipes, one opened to show a gleaming sheet of pure iron forming '
       'inside; a lumpy dark metal asteroid fragment waits on a conveyor. Steel grey, silver and dull red.')

B(key='HZ_MASS_DRIVER_COIL_WORKS', kind='REG', name='Mass-Driver Coil Works', tech='TECH_MASS_DRIVER',
  adv='ADVISOR_ECONOMY', real=True,
  gates=[('PrereqBonuses', bonuses([CARBONYL]))],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(12))],
  flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='+8 production, +12 gold; needs Carbonyl Iron',
  pedia="A mass driver is an electric catapult: a line of coils that throws magnetic buckets, each holding a load, "
        "faster and faster along a track, after which the buckets are slowed, caught and sent back to be used again. "
        "Gerard O'Neill made it the heart of his plans for space industry, as the cheap way to throw lunar soil into "
        "space. In 1976 and 1977 he and Henry Kolm of MIT, with a group of student volunteers, built Mass Driver 1, a "
        "short working model whose bucket reached 33 times the acceleration of gravity. A full-scale driver needs thousands of coils and buckets made to "
        "fine tolerances and wound with the purest metal. The coil works makes them from carbonyl iron in the habitat "
        "that uses them, and its drivers move cargo between the habitat's docks and out to its neighbours.",
  strategy="Production and gold. Needs Carbonyl Iron in the city and stops working without it: build it after a "
           "Carbonyl Refinery.",
  src='Mass Driver 1, built 1976-1977 by G. K. O\'Neill and H. Kolm of MIT with student volunteers, 33 g (Wikipedia '
      '"Mass driver", read 2026-11-15). Buckets decelerated and reused: same page ("can be decelerated and reused").',
  icon='A long straight track of copper coil rings in space, a small cylindrical bucket streaking along it with a '
       'trail of light, spare buckets stacked at the near end. Copper, white and black.')

B(key='HZ_NANOGENERATOR_WEAVE_MILL', kind='REG', name='Nanogenerator Weave Mill', tech='TECH_NANOGENERATORS',
  adv='ADVISOR_ECONOMY', real=False,
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(6, 4)),
       ('ExtraFreeBonuses', freebonus([('BONUS_NANOGENERATORS', 1)]))],
  flav=[('PRODUCTION', 4), ('GOLD', 2), ('SCIENCE', 1)],
  summary='+6 production, +6 gold, +4 research; makes Nanogenerators (live)',
  pedia="In 2006 researchers at the Georgia Institute of Technology showed that bending nanowires of zinc oxide makes "
        "a tiny electric current. Spun into thread, such nanogenerators turn the slightest motion - a footstep, a "
        "heartbeat, the hum of a pump - into electricity for sensors that need no wires and no batteries. A weave mill "
        "draws the wires and weaves them into cloth, cord and tape in free fall, where long and perfect fibres never "
        "sag, and the empire's tailors, doctors and engineers sew them into everything that moves.",
  strategy="Production, a little gold and research, and Nanogenerators for the empire.",
  src='Z. L. Wang and J. Song, "Piezoelectric nanogenerators based on zinc oxide nanowire arrays", Science 312 '
      '(2006) 242 (Georgia Tech).',
  icon='A loom in space weaving a shimmering grey-green fabric from thousands of hair-fine wires, tiny sparks running '
       'along the threads. Grey-green, silver and electric blue on black.')

B(key='HZ_FREEFALL_BEARING_WORKS', kind='REG', name='Free-Fall Bearing Works', tech='TECH_AUTOMATED_ROBOTICS',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10)),
       ('ExtraFreeBonuses', freebonus([(BEARINGS, 1)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+8 production, +10 gold; makes Free-Fall Bearings (new)',
  pedia="The first product ever made in space and sold was a vial of tiny spheres. Latex beads grow from droplets in a "
        "stirred reactor, and on Earth the larger ones settle and clump before they are done; in free fall they grow "
        "perfectly round and all the same size. The Monodisperse Latex Reactor, built by NASA and Lehigh University, "
        "flew on the Space Shuttle from 1982, and in 1985 the US National Bureau of Standards began to sell its "
        "spheres, ten micrometres across, as Standard Reference Material 1960, used to calibrate microscopes and "
        "particle counters. A bearing works brings the same perfection to the scale of machines: balls, rollers and "
        "races round to within a few atoms, so that the habitat's wheels, pumps and robots run for decades.",
  strategy="Production, a little gold and Free-Fall Bearings, which the Flywheel Storage Ring and the Heavy Frame "
           "Works need and the Utility Robot Works is built faster with.",
  src='Monodisperse Latex Reactor (NASA / Lehigh University; STS-3 1982, STS-6 10 micrometre spheres); NBS SRM 1960 '
      'first offered 1985, "first commercial product manufactured in space" (NIST SP 958, "Certification of 10 um '
      'diameter polystyrene spheres (Space Beads)", nvlpubs.nist.gov/nistpubs/sp958-lide/371-374.pdf).',
  icon='A shallow tray of hundreds of identical mirror-bright steel balls floating just above it in free fall, one '
       'large ball in front. Silver, blue and black.')

B(key='HZ_SPACE_MANUFACTURING_FACILITY', kind='NW', name='Space Manufacturing Facility',
  tech='TECH_LUNAR_MANUFACTURING', adv='ADVISOR_ECONOMY', real=True,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SPINDLE_WORKSHOPS']))],
  eff=[('YieldChanges', yields(0, 20)), ('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(20)),
       ('SpecialistCounts', specialists([(ENG, 2)])),
       ('ExtraFreeBonuses', freebonus([('BONUS_ALUMINUM_INGOTS', 1), ('BONUS_TITANIUM_INGOTS', 1)]))],
  flav=[('PRODUCTION', 8), ('GOLD', 3)],
  summary='National Wonder: +20 production, +5 percent production, +20 gold, 2 Engineer slots; makes Aluminum Ingots '
          'and Titanium Ingots (live); needs Spindle Workshops',
  pedia="In the 1970s Gerard O'Neill and the study groups he led at NASA's Ames Research Center planned the first "
        "factory in space. Their space manufacturing facility would receive lunar soil thrown up by a mass driver on "
        "the Moon and caught in space, and turn it into aluminium, titanium, silicon, glass and oxygen for the "
        "building of solar power satellites and habitats. The papers of the Ames summer study of 1976 appeared in 1977 "
        "under O'Neill's editing, a second study followed in 1977, and the Princeton conferences of those years "
        "published their proceedings as Space Manufacturing Facilities. The plan was never funded, but it fixed the "
        "shape of later proposals: a factory in orbit, fed from the Moon, that builds the things a spacefaring people "
        "needs most. A nation's first such "
        "facility is its school of industry, where the rules of every later foundry are worked out.",
  strategy="A National Wonder of industry: production and a little more of it in this city, gold, two posts for "
           "engineers, and Aluminum Ingots and Titanium Ingots for the empire. Needs Spindle Workshops in the city.",
  src='1976 Ames summer study, papers in "Space-Based Manufacturing from Nonterrestrial Materials", Progress in '
      'Astronautics and Aeronautics vol. 57 (AIAA 1977, ed. G. K. O\'Neill); 1977 Ames study NASA SP-428 (1979); '
      'Princeton conference proceedings "Space Manufacturing Facilities 2" (1977) at ssi.org.',
  icon='An emblem: a crescent Moon with a straight line of light rising from it to a cog wheel in orbit. Silver, '
       'gold and deep blue.',
  splash='A long open-framed factory in orbit beside a grey Moon, a stream of small glowing buckets arriving from the '
         'lunar surface and being caught in a great net, furnaces glowing inside, finished silver sheets and beams '
         'stacked at the far end. Grey, gold and black.')

B(key='HZ_CLONAL_BIOLOGICS_WORKS', kind='REG', name='Clonal Biologics Works', tech='TECH_MAINSTREAM_CLONING',
  adv='ADVISOR_GROWTH', real=True,
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(15)), ('iHealth', 1),
       ('ExtraFreeBonuses', freebonus([('BONUS_PHARMACEUTICALS', 1)]))],
  flav=[('GOLD', 4), ('GROWTH', 2), ('PRODUCTION', 2)],
  summary='+4 production, +15 gold, +1 health; makes Pharmaceuticals (live)',
  pedia="A clone is a line of identical cells, and some of the most valuable medicines of the late twentieth century "
        "came from clones. In 1975 Georges Kohler and Cesar Milstein fused an antibody-making cell with a tumour cell "
        "and obtained a line that grew without end and made one single antibody: the first monoclonal antibody, for "
        "which they shared the Nobel Prize in 1984. Such cell lines are now grown in large steel bioreactors. Free "
        "fall adds a step that Earth cannot. In 2017 crystals of a monoclonal antibody drug grown on the International "
        "Space Station came out all of one even size, where the same recipe on the ground gave a mixture of small and "
        "large ones, and an even suspension is what lets such a drug be given as a simple injection. A biologics "
        "works keeps the cell lines, grows them and crystallises their products.",
  strategy="Gold, a little production and health, and Pharmaceuticals for the empire.",
  src='Kohler and Milstein, Nature 256 (1975) 495; Nobel Prize in Physiology or Medicine 1984 (shared with Jerne) '
      '(Wikipedia "Monoclonal antibody", read 2026-11-15). P. Reichert et al., "Pembrolizumab microgravity '
      'crystallization experimentation", npj Microgravity 5 (2019) 28 (PubMed 31815178): flight on SpaceX CRS-10 '
      '(February 2017), crystalline suspension of one uniform size (about 39 micrometres) against a mix of 13 and '
      '102 micrometres on the ground; aimed at an injectable formulation. (Review: replaces the general claim about '
      'protein crystals, which BL\'s Protein Crystal Laboratory tells.)',
  icon='A cluster of clear crystal needles growing in a floating droplet, a steel bioreactor vessel behind. Pale blue, '
       'white and soft green on black.')

# Review 2026-11-15: was "Sensor Skin Printworks" (printed sensing film for the hull) - the live Vacuum-Printed
# Circuit Loft (FB11, same technology) prints flexible circuitry "for hull sensors and habitat skins"; new subject on
# the same technology: printed organic light.
B(key='HZ_LIGHT_FOIL_PRINTWORKS', kind='REG', name='Light-Foil Printworks', tech='TECH_PLASTIC_ELECTRONICS',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(10, 5)), ('Properties', static_props([(FIRE, -10)]))],
  flav=[('PRODUCTION', 4), ('GOLD', 2), ('SCIENCE', 1)],
  summary='+6 production, +10 gold, +5 research; flammability -10',
  pedia="In 1977 Alan Heeger, Alan MacDiarmid and Hideki Shirakawa showed that a plastic, polyacetylene, could be made "
        "to conduct electricity like a metal, work that earned them the Nobel Prize in Chemistry in 2000. Ten years "
        "later the chemists Ching Tang and Steven Van Slyke built the first practical organic light-emitting diode: a "
        "film of carbon compounds far thinner than a hair that glows when a current runs through it. A light-foil "
        "printworks prints such films by the kilometre on thin, flexible sheets that line a habitat's ceilings, "
        "corridors and greenhouses with cool, even light. No filament glows and no lamp runs hot, so the lighting of "
        "the hull is no longer a cause of fire.",
  strategy="Production, gold and a little research, and cool light that lowers the risk of fire. Good in any crowded "
           "habitat.",
  src='Halogen-doped polyacetylene conducting, 1977 (Heeger, MacDiarmid, Shirakawa); Nobel Prize in Chemistry 2000 '
      '(Wikipedia "Conductive polymer", read 2026-11-15). First practical OLED device, C. W. Tang and S. Van Slyke, '
      '1987 (Wikipedia "OLED", read 2026-11-15).',
  icon='A thin sheet of flexible film unrolling from a roller, its whole face glowing with soft white light, under a '
       'dark curved hull ceiling. White, gold and steel blue.')

B(key='HZ_SOLAR_CELL_LAMINATING_HALL', kind='REG', name='Solar Cell Laminating Hall',
  tech='TECH_HZ_ORBITAL_SOLAR_POWER', adv='ADVISOR_ECONOMY', real=False,
  gates=[('PrereqBonuses', bonuses([WAFERS]))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(5))],
  flav=[('PRODUCTION', 6), ('GOLD', 1)],
  summary='+10 production, +5 gold; needs Vacuum-Epitaxy Wafers',
  pedia="Vanguard 1, launched in March 1958, was the first satellite powered by solar cells, and it kept transmitting "
        "for six years. Ten years later Peter Glaser proposed satellites carrying square kilometres of cells. The best "
        "cells are thin crystalline films grown on wafers, and in a habitat that grows its own wafers in vacuum the "
        "last step is lamination: the films are bonded to light backing sheets, wired in strings and rolled up for "
        "the array crews. A laminating hall keeps the habitat's arrays growing as fast as its industry.",
  strategy="Production and a little gold. Needs Vacuum-Epitaxy Wafers in the city and stops working without them: "
           "build it after a Wake Shield Epitaxy Works.",
  src='Vanguard 1 launched 17 March 1958, first solar-powered satellite, transmitted until 1964 (Wikipedia "Vanguard '
      '1"). P. E. Glaser, "Power from the Sun: its future", Science 162 (1968) 857.',
  icon='Wide dark-blue solar cell sheets being pressed together between rollers and rolled onto a drum, a sunlit '
       'array wing stretching away behind. Deep blue, silver and gold.')

B(key='HZ_WAKE_SHIELD_EPITAXY_WORKS', kind='REG', name='Wake Shield Epitaxy Works', tech='TECH_NANOELECTRONICS',
  adv='ADVISOR_SCIENCE', real=True,
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(6, 10)),
       ('ExtraFreeBonuses', freebonus([(WAFERS, 1)]))],
  flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+6 production, +6 gold, +10 research; makes Vacuum-Epitaxy Wafers (new)',
  pedia="Thin films for electronics are grown atom by atom in vacuum chambers, and on Earth the best vacuum takes a "
        "great deal of pumping. In orbit a fast-moving shield sweeps the thin upper atmosphere aside and leaves an "
        "almost empty wake behind it. The Wake Shield Facility, a steel disc built by the Space Vacuum Epitaxy Center "
        "of the University of Houston, flew on three Space Shuttle missions, in February 1994, September 1995 and "
        "November 1996. On the last two it flew free of the Shuttle and grew films of gallium arsenide and aluminium "
        "gallium arsenide in its wake: the first crystalline semiconductor films grown in the vacuum of space. The "
        "wake proved less empty than the designers had calculated, but the method worked. An epitaxy works makes such "
        "wafers by the thousand behind far larger shields.",
  strategy="Research, production, a little gold and Vacuum-Epitaxy Wafers, which the Solar Cell Laminating Hall and "
           "the Foundry Intuition Core need and the Free-Fall Catom Works is built faster with.",
  src='Wake Shield Facility: Space Vacuum Epitaxy Center, University of Houston; STS-60 (Feb 1994), STS-69 (Sep 1995), '
      'STS-80 (Nov 1996); GaAs and AlGaAs films; flight data showed about 2 orders of magnitude pressure reduction, '
      '4 less than predicted (Wikipedia "Wake Shield Facility", read 2026-11-15).',
  icon='A large shining steel disc flying edge-on through thin glowing air, a dark empty cone trailing behind it '
       'where small wafers glint. Steel, violet and black.')

B(key='HZ_FREEFALL_CATALYST_WORKS', kind='REG', name='Free-Fall Catalyst Works', tech='TECH_NOVUS_CHEMISTRY',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(8)),
       ('ExtraFreeBonuses', freebonus([('BONUS_NOVUS_CHEMICALS', 1)])), ('PropertyManipulators', props([(AIR, -10)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+8 production, +8 gold; makes Novus Chemicals (live); -10 air pollution a turn',
  pedia="Much of modern chemistry runs on catalysts, and many of the most important are zeolites: crystals of "
        "aluminium, silicon and oxygen riddled with pores the size of molecules, which crack oil into petrol and help "
        "to clean exhaust. On Earth they grow as tiny, imperfect crystals. Zeolites were grown on several Space Shuttle "
        "flights in the 1990s, and in 1995 the chemical engineer Albert Sacco flew as a payload specialist on mission "
        "STS-73 to tend such experiments; in free fall the crystals grew larger and smoother. A catalyst works "
        "grows them by the tonne, and the habitat's chemical plants run cleaner and with less waste.",
  strategy="Production, a little gold, cleaner air, and Novus Chemicals for the empire.",
  src='Albert Sacco Jr., payload specialist STS-73, launched 20 October 1995 (Wikipedia "Albert Sacco"); USML-2 '
      'zeolite experiments (A, X, Beta, Silicalite), A and X crystals 10-50 percent larger and significantly smoother, '
      'perfection not substantially different; earlier flights STS-43, STS-50, STS-57 (Sacco and Bac, NASA NTRS '
      '19990108578; MRS proceedings "Zeolite crystal growth in space"; search 2026-11-15). Zeolites as cracking '
      'catalysts: standard chemistry.',
  icon='Large flawless cubic crystals with a honeycomb of tiny pores visible on one face, floating beside a slender '
       'reactor column. Pale cream, teal and black.')

B(key='HZ_FLYWHEEL_STORAGE_RING', kind='REG', name='Flywheel Storage Ring', tech='TECH_WIRELESS_ELECTRICITY',
  adv='ADVISOR_ECONOMY', real=False,
  gates=[('PrereqBonuses', bonuses([BEARINGS]))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(5))],
  flav=[('PRODUCTION', 6), ('GOLD', 1)],
  summary='+10 production, +5 gold; needs Free-Fall Bearings',
  pedia="Wireless power arrives in pulses and is wanted in floods: when a mirror turns away, a beam is diverted or the "
        "habitat passes through a planet's shadow. A flywheel stores it as motion. Spacecraft have pointed themselves "
        "with spinning reaction wheels for decades, and engineers have long proposed flywheels in place of batteries "
        "on space stations, because they last for many more cycles. A storage ring is a heavy wheel spinning in "
        "vacuum around the habitat's axis on magnetic and free-fall bearings, giving power back the moment it is "
        "needed.",
  strategy="Production and a little gold. Needs Free-Fall Bearings in the city and stops working without them.",
  src='Reaction wheels (e.g. Hubble Space Telescope); NASA flywheel energy storage studies for the ISS (Wikipedia '
      '"Flywheel energy storage", section on spacecraft). The ring is extrapolation.',
  icon='A massive dark ring wheel spinning around the axis of a habitat, blurred with speed, thin lines of power '
       'running into it. Graphite, electric blue and black.')

# Review 2026-11-15: was "Hull-Crawler Droid Works" (crawlers that inspect and patch the outer hull) - the work of the
# live Robotic Maintenance Swarm and Freeflyer Droid Hangar (the latter on the same technology); the building now
# tells the factory, not the robots' hull work.
B(key='HZ_UTILITY_ROBOT_WORKS', kind='REG', name='Utility Robot Works', tech='TECH_DROIDS',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10)),
       ('ExtraFreeBonuses', freebonus([('BONUS_SERVICE_BOTS', 1)])),
       ('BonusProductionModifiers', bonusprodmod([(BEARINGS, 5)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+8 production, +10 gold; makes Service Bots (live); built 5 percent faster with Free-Fall Bearings',
  pedia="Since 2019 three small cube-shaped robots called Astrobee have flown inside the International Space Station, "
        "pushed by electric fans, taking inventory and running experiments so that the crew can keep to the work that "
        "only people can do. A habitat of hundreds of thousands needs such machines by the million: couriers, "
        "cleaners, cargo handlers and the spare hands of every workshop. A utility robot works builds them in free "
        "fall, where each new machine can be tested at once in the conditions it will work in - its fans, grippers "
        "and docking in every direction - and ships them to the empire's other cities as service robots of every "
        "kind.",
  strategy="Production, gold and Service Bots for the empire; built faster with Free-Fall Bearings in the city.",
  src='Astrobee: Bumble and Honey reached the ISS in April 2019 (NG-11), Queen in July 2019; cubes moved by electric '
      'fans through 12 nozzles; routine tasks so astronauts can focus on work that needs people (Wikipedia "Astrobee '
      '(robot)", read 2026-11-15).',
  icon='A row of small cube-shaped robots with fans and folding arms coming off an assembly line in free fall, one '
       'testing its grippers. White, safety orange and black.')

# ================================================================== TRANSHUMAN (10 slots)
B(key='HZ_FOUNDRY_INTUITION_CORE', kind='REG', name='Foundry Intuition Core', tech='TECH_BINARY_SUBCONSCIOUSNESS',
  adv='ADVISOR_ECONOMY', real=False,
  gates=[('PrereqBonuses', bonuses([WAFERS]))],
  eff=[('YieldChanges', yields(0, 12)), ('CommerceChanges', commerce(0, 10)), ('iMaintenanceModifier', -5)],
  flav=[('PRODUCTION', 5), ('SCIENCE', 2), ('GOLD', 2)],
  summary='+12 production, +10 research, -5 percent maintenance; needs Vacuum-Epitaxy Wafers',
  pedia="No human team can watch every furnace, reactor and assembly line of a hull that holds a million people, and "
        "process control by explicit rules fails when a plant is too large and too new for anyone to have written "
        "the rules. A foundry intuition core is a machine mind trained on years of the habitat's own industry, which "
        "feels its way to good settings much as an experienced founder judges a melt by its colour. Its hardware is "
        "built from space-grown wafers. It runs the works more smoothly and wastes less, and leaves people the "
        "judgement of what to make.",
  strategy="Production and research, and the city costs a little less to run. Needs Vacuum-Epitaxy Wafers in the "
           "city and stops working without them.",
  src='Extrapolation (no historical claim).',
  icon='A softly glowing translucent core of stacked wafers suspended above a factory floor, faint lines of light '
       'running from it to distant furnaces. Amber, violet and dark steel.')

B(key='HZ_FREEFALL_CATOM_WORKS', kind='REG', name='Free-Fall Catom Works', tech='TECH_HZ_PROGRAMMABLE_MATTER',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(15)),
       ('ExtraFreeBonuses', freebonus([('BONUS_CLAYTRONIC_ATOMS', 1)])),
       ('BonusProductionModifiers', bonusprodmod([(WAFERS, 5)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='+10 production, +15 gold; makes Claytronic Atoms (live); built 5 percent faster with Vacuum-Epitaxy Wafers',
  pedia="In 1991 Tommaso Toffoli and Norman Margolus gave the name programmable matter to a computing medium made of "
        "a fine grain of identical cells. In the 2000s Seth Goldstein and Todd Mowry at Carnegie Mellon University led "
        "the claytronics project, which aimed at claytronic atoms, or catoms: tiny robots that grip each other, share "
        "power and data, and together take any shape commanded, so that a lump of them might become a tool, a model "
        "or a part. Its makers found that catoms must be very small, very many and very cheap. In free fall, where "
        "nothing rests on anything, catoms can be assembled and tested in great clouds before they are packed; a "
        "catom works makes them by the billion.",
  strategy="Production, gold and Claytronic Atoms for the empire; built faster with Vacuum-Epitaxy Wafers in the city.",
  src='T. Toffoli and N. Margolus, "Programmable matter: concepts and realization", Physica D 47 (1991) 263. '
      'Claytronics, Carnegie Mellon University (S. C. Goldstein, T. C. Mowry), 2000s (Wikipedia "Claytronics").',
  icon='A swirling cloud of tiny silver spheres in free fall, part of it already gathered into the shape of a wrench. '
       'Silver, pale blue and black.')

B(key='HZ_PLATINUM_GROUP_REFINERY', kind='REG', name='Platinum-Group Refinery', tech='TECH_NANOMINING',
  adv='ADVISOR_ECONOMY', real=True,
  gates=[('PrereqBonuses', bonuses([CARBONYL]))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(25)),
       ('ExtraFreeBonuses', freebonus([('BONUS_PLATINUM_INGOTS', 1)]))],
  flav=[('GOLD', 5), ('PRODUCTION', 3)],
  summary='+10 production, +25 gold; makes Platinum Ingots (live); needs Carbonyl Iron',
  pedia="Metal asteroids carry the platinum-group metals - platinum, palladium, rhodium, iridium and their kin - in "
        "amounts far above those of the Earth's crust, where most of these metals sank into the core long ago. In "
        "Mining the Sky (1996) the planetary scientist John S. Lewis valued the small asteroid 3554 Amun, about three "
        "kilometres across and then thought to be solid metal, at some twenty trillion dollars. The carbonyl process makes "
        "the separation simple: iron and nickel leave as gases, and the noble metals, which form no carbonyls under "
        "those conditions, stay behind in the residue, as they have long stayed in the residues of nickel refining on "
        "Earth. Nanomining machines sort that residue grain by grain, and a platinum-group refinery casts it into "
        "ingots.",
  strategy="Gold and production, and Platinum Ingots for the empire. Needs Carbonyl Iron in the city and stops working "
           "without it.",
  src='J. S. Lewis, Mining the Sky (Addison-Wesley 1996): a metallic 3554 Amun valued at 20 trillion dollars; Amun '
      'about 3.3 km across (Wikipedia "3554 Amun", read 2026-11-15). Platinum-group metals recovered from '
      'nickel-refinery residues: standard extractive metallurgy.',
  icon='Three small bright ingots of platinum stacked on a dark lump of asteroid metal, a fine glittering dust being '
       'sifted around them. Platinum white, charcoal and gold.')

B(key='HZ_HEAVY_FRAME_WORKS', kind='REG', name='Heavy Frame Works', tech='TECH_ADVANCED_WARMACHINES',
  adv='ADVISOR_MILITARY', real=False,
  gates=[('PrereqBonuses', bonuses([BEARINGS]))],
  eff=[('YieldChanges', yields(0, 12)), ('iMilitaryProductionModifier', 3)],
  flav=[('PRODUCTION', 4), ('MILITARY', 3)],
  summary='+12 production, +3 percent military production (the space infantry and Swarm Guardians, not ships); needs '
          'Free-Fall Bearings',
  pedia="Advanced war machines are heavy: walking frames for the station infantry, guardian robots and armoured gun "
        "mounts. Their joints carry loads that would grind ordinary bearings to dust, and their frames must be welded "
        "without a flaw. A heavy frame works builds them in a long free-fall bay where a frame of any size can be "
        "turned by hand, with races and rollers from the bearing works in every joint. Most of what it makes is "
        "peaceful heavy machinery - cargo walkers and loader frames; in war it turns to military frames within weeks.",
  strategy="Production, and walking war machines - the space infantry and Swarm Guardians, not warships - are built a "
           "little faster here. Needs Free-Fall Bearings in the city and stops working without them.",
  src='Extrapolation (no historical claim).',
  icon='A giant walking machine frame without armour, floating in a long bay while small figures in suits fit a huge '
       'joint ring. Gunmetal, orange sparks and black.')

B(key='HZ_COMET_TANKER_YARD', kind='REG', name='Comet Tanker Yard', tech='TECH_HZ_COMET_HARVESTING',
  adv='ADVISOR_ECONOMY', real=False,
  gates=[('PrereqBonuses', bonuses(['BONUS_HZ_WATER_ICE']))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(20)),
       ('ExtraFreeBonuses', freebonus([('BONUS_ROCKET_FUEL', 1)])), ('Properties', static_props([(FIRE, 10)]))],
  flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='+10 production, +20 gold; makes Rocket Fuel (live); flammability +10; needs Water Ice',
  pedia="The cheapest rocket propellant in the Solar System is ice. Split by electricity, water becomes hydrogen and "
        "oxygen, the propellants of the Space Shuttle's main engines and of many upper stages. Ice harbours and "
        "kilns deliver the water by the shipload; a tanker yard does the rest. It splits the water, chills the two "
        "gases until they are liquid, and fills the big insulated tankers that carry them out to the habitat's tugs "
        "and freighters. Hydrogen leaks easily and burns readily, and the yard keeps strict watch over its tanks.",
  strategy="Production, gold and Rocket Fuel for the empire; the yard raises the risk of fire. Needs Water Ice in the "
           "city (an Asteroid Bakeout Kilns makes it) and stops working without it.",
  src='Space Shuttle main engines burned liquid hydrogen and liquid oxygen (Wikipedia "RS-25"). The yard is '
      'extrapolation.',
  icon='A fat white insulated tanker ship docked beside a dirty grey comet nucleus, hoses running between them, a '
       'faint frost cloud around. White, grey and pale blue on black.')

B(key='HZ_MACHINE_STEWARDSHIP_DIRECTORATE', kind='NW', name='Machine Stewardship Directorate',
  tech='TECH_HZ_VALUE_ALIGNMENT', adv='ADVISOR_ECONOMY', real=True,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ZERO_G_ASSEMBLY_HALLS']))],
  eff=[('YieldChanges', yields(0, 25)), ('CommerceChanges', commerce(0, 15)), ('iMaintenanceModifier', -10)],
  flav=[('PRODUCTION', 6), ('SCIENCE', 3), ('GOLD', 3)],
  summary='National Wonder: +25 production, +15 research, -10 percent maintenance; needs Zero-G Assembly Halls',
  pedia="In 1960 the mathematician Norbert Wiener warned in the journal Science that a machine given a purpose may "
        "pursue it faster than its makers can follow, so that we had better be quite sure the purpose we put into it "
        "is the purpose we really want. Value alignment is the craft of making sure. When the factories of a whole "
        "system can run, repair and extend themselves without people on the floor, someone must decide which of "
        "them may do so, check what they have been told to want and keep the record when they go wrong. The "
        "Directorate is that office: inspectors, auditors and the right to stop any works in the empire.",
  strategy="A National Wonder: production and research, and the city costs less to run. Needs Zero-G Assembly Halls "
           "in the city.",
  src='N. Wiener, "Some Moral and Technical Consequences of Automation", Science 131 (1960) 1355-1358 (paraphrased, '
      'not quoted).',
  icon='An emblem: a robotic hand held gently in a human hand, under a balance scale. Silver, deep green and gold.',
  splash='A quiet glass gallery above an endless automated factory floor in a rotating hull; inspectors in plain '
         'clothes watch screens of machine reasoning while robots work below without pause. Green-tinged light, '
         'steel and soft gold.')

B(key='HZ_ASTEROID_RETRIEVAL_DIRECTORATE', kind='NW', name='Asteroid Retrieval Directorate',
  tech='TECH_ASTEROID_EXTRACTION', adv='ADVISOR_ECONOMY', real=True,
  gates=[('PrereqBonuses', bonuses([CARBONYL]))],
  eff=[('YieldChanges', yields(0, 30)), ('CommerceChanges', commerce(30))],
  flav=[('PRODUCTION', 6), ('GOLD', 4)],
  summary='National Wonder: +30 production, +30 gold; needs Carbonyl Iron',
  pedia="In 2012 a study at the Keck Institute for Space Studies in California concluded that a robotic ship driven by "
        "solar-electric thrusters could capture a whole asteroid about seven metres across, of some 500 tonnes, and "
        "bring it into a high orbit around the Moon by about 2025. NASA took up a version of the plan in 2013 as "
        "the Asteroid Redirect Mission, which would have lifted a boulder from a larger asteroid instead, and "
        "cancelled it in 2017. A people that lives in orbit makes such retrievals routine: tugs bring small "
        "asteroids into high orbits where the habitats can mine them at leisure. The Directorate chooses the targets, "
        "plans every trajectory so that nothing heads for the Earth, and keeps the register of each rock in transit.",
  strategy="A National Wonder: production and gold. Needs Carbonyl Iron in the city and stops working without it.",
  src='Keck Institute for Space Studies, "Asteroid Retrieval Feasibility Study" (final report 2 April 2012, '
      'kiss.caltech.edu): a ~500,000 kg near-Earth asteroid about 7 m across returned to high lunar orbit by around '
      '2025 with solar-electric propulsion. NASA proposal 2013, boulder option chosen March 2015, defunded April 2017, '
      'close-out June 2017 (Wikipedia "Asteroid Redirect Mission", read 2026-11-15).',
  icon='An emblem: a small rough asteroid held in a curved bracket, a dotted trajectory line arcing to a crescent '
       'Moon. Bronze, white and dark blue.',
  splash='A tug with wide solar wings pushing a bagged, tumbling grey asteroid toward a ring of habitats in high orbit, '
         'the Moon small in the distance, a control room window in the foreground with a wall map of trajectories. '
         'Bronze, grey and deep blue.')

# Review 2026-11-15: was "Gossamer Mirror Loft" (film drawn from vapour for sails, sunshades and mirrors; Znamya 2) -
# the live Thin-Film Deposition Mill (round 8, same technology) makes exactly that film, and BX's Oberth's Mirror
# tells Znamya 2; new subject on the same technology: inflatable membranes.
B(key='HZ_GOSSAMER_MEMBRANE_WORKS', kind='REG', name='Gossamer Membrane Works', tech='TECH_HZ_GOSSAMER_STRUCTURES',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 12)), ('CommerceChanges', commerce(10)),
       ('ExtraFreeBonuses', freebonus([('BONUS_HZ_LIGHTSAIL_FILM', 1)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+12 production, +10 gold; makes Lightsail Film (live)',
  pedia="On 12 August 1960 the United States put Echo 1 into orbit: a balloon about thirty metres across, its skin a "
        "metal-coated plastic film thirteen thousandths of a millimetre thick, which reflected radio signals between "
        "stations on the ground. In May 1996 astronauts on the Space Shuttle Endeavour released an experimental "
        "antenna of the same kind of film, packed small and blown up in orbit; air trapped in its folds set it "
        "tumbling as it opened, but it took its shape. Gossamer structures are what such films became: membranes and "
        "tubes thinner than paper that are inflated in vacuum and then stiffen in sunlight into antennas, shades and "
        "booms. A membrane works casts the film, seams and folds it, and sends its spare rolls across the empire as "
        "sail film.",
  strategy="Production, gold and Lightsail Film for the empire.",
  src='Echo 1 (Echo 1A), launched 12 August 1960, about 30 m across, skin of 12.7 micrometre Mylar (aluminised, '
      'photo caption), a passive reflector for radio signals (Wikipedia "Echo satellite", read 2026-11-15). '
      'Inflatable Antenna Experiment, STS-77 (Endeavour), released 19 May 1996 from Spartan-207; residual air and '
      'strain energy caused unexpected rotation, but the antenna reached its shape (Wikipedia "Inflatable Antenna '
      'Experiment", read 2026-11-15). Stiffening in sunlight (rigidisable membranes) is the extrapolation.',
  icon='A huge silvery balloon of thin film unfolding and inflating beside a small spacecraft, its creases still '
       'visible, the dark sky behind. Silver, white and night blue.')

B(key='HZ_FABBER_KIT_YARD', kind='REG', name='Fabber Kit Yard', tech='TECH_HZ_SELF_REPLICATING_MACHINES',
  adv='ADVISOR_SCIENCE', real=True,
  eff=[('YieldChanges', yields(0, 12)), ('CommerceChanges', commerce(0, 8)),
       ('ExtraFreeBonuses', freebonus([(FABBER, 1)]))],
  flav=[('PRODUCTION', 5), ('SCIENCE', 3)],
  summary='+12 production, +8 research; makes Fabber Kits (new)',
  pedia="In 1980 a NASA summer study at the University of Santa Clara, its report edited by Robert Freitas and William "
        "Gilbreath, sketched a factory for the Moon that would build copies of itself from a seed of about 100 "
        "tonnes, growing until its output could be turned to any purpose. The idea goes back to John von Neumann's "
        "theory of self-reproducing machines, worked out in the late 1940s. On Earth the RepRap project, begun at the "
        "University of Bath in 2005, built 3D printers that print most of their own parts. A fabber kit is the seed "
        "made portable: a crate of machine tools, printers and control cores that, given feedstock, builds a "
        "workshop, and the workshop more kits.",
  strategy="Production, research and Fabber Kits, which the Core-Iron Strip Mill, the Atom-Laid Alloy Works and the "
           "Planetary Disassembly Board put to use.",
  src='NASA Conference Publication 2255, "Advanced Automation for Space Missions" (1982; 1980 summer study at the '
      'University of Santa Clara), eds. R. A. Freitas Jr. and W. P. Gilbreath, chapter 5, self-replicating lunar '
      'factory, 100-ton seed. J. von Neumann, Theory of Self-Reproducing Automata (ed. A. Burks, 1966; lectures from '
      '1948-49). RepRap, University of Bath, 2005 (Wikipedia "RepRap project").',
  icon='A sturdy orange crate standing open, a small robot arm inside already assembling a second crate beside it. '
       'Orange, white and black.')

# Review 2026-11-15: was "Solar Furnace Smelter" (Odeillo; mirrors melting iron) - the subject and the very facts of
# the live Mirror Furnace Works (round 3, Asteroid Extraction, three cost columns earlier, both categories); new
# subject on the same technology: rolling the core iron.
B(key='HZ_CORE_IRON_STRIP_MILL', kind='REG', name='Core-Iron Strip Mill', tech='TECH_HZ_MERCURY_DISASSEMBLY',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 15)), ('CommerceChanges', commerce(10)),
       ('ExtraFreeBonuses', freebonus([('BONUS_IRON_INGOTS', 1)])),
       ('BonusYieldModifiers', bonusyieldmod([(FABBER, (0, 3))])), ('PropertyManipulators', props([(AIR, 10)]))],
  flav=[('PRODUCTION', 6), ('GOLD', 2)],
  summary='+15 production, +10 gold; makes Iron Ingots (live); +3 percent production with Fabber Kits; +10 air '
          'pollution a turn',
  pedia="Mercury is mostly metal. Its iron core reaches out to about 2,020 of the planet's 2,440 kilometres of radius, "
        "and the whole planet is roughly seven-tenths metal and three-tenths rock. Once its disassembly begins, core "
        "iron arrives in the inner system faster than any foundry could cast it into shapes one at a time. The answer "
        "is the one steelmakers found a century earlier, when John Tytus's continuous wide-strip mill began work at "
        "Ashland in the United States in 1924: roll the metal in one unbroken pass from slab to sheet. A core-iron "
        "strip mill rolls Mercurian iron into plate, strip and ingot for the habitat's yards. Its scale and fumes are "
        "vented to space, but some always escape into the works.",
  strategy="Production, gold and Iron Ingots for the empire, a little more production with Fabber Kits, and a little "
           "air pollution.",
  src='Mercury: core radius 2,020 +- 30 km; the planet about 70 percent metallic and 30 percent silicate material '
      '(Wikipedia "Mercury (planet)", read 2026-11-15). J. B. Tytus, first practical wide-strip continuous rolling '
      'process; the mill began operation in Ashland in 1924 (Wikipedia "John B. Tytus", read 2026-11-15).',
  icon='A long line of heavy rollers in an open space frame, a glowing ribbon of red-hot iron racing through them, a '
       'small dark planet behind. Orange, steel and black.')

# ================================================================== STELLAR (8 slots)
B(key='HZ_VOLATILE_CRACKING_PLANT', kind='REG', name='Volatile Cracking Plant', tech='TECH_HZ_VOLATILE_IMPORT',
  adv='ADVISOR_ECONOMY', real=False,
  eff=[('YieldChanges', yields(0, 18)), ('CommerceChanges', commerce(15)),
       ('ExtraFreeBonuses', freebonus([('BONUS_HYDROGEN', 1)])), ('PropertyManipulators', props([(AIR, 10)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+18 production, +15 gold; makes Hydrogen (live); +10 air pollution a turn',
  pedia="Imported volatiles arrive as ices: water, ammonia, methane and carbon dioxide. Each can be cracked, by heat "
        "and catalysts, into hydrogen and the other elements a habitat needs - nitrogen for its air, carbon for "
        "plastics and steel, oxygen for breathing and burning. Ammonia, rich in hydrogen and easy to keep liquid, has "
        "been proposed on Earth as a way to ship hydrogen; in space a cracking plant does the same work at the end of "
        "the comet road and delivers hydrogen to the empire's industry.",
  strategy="Production, gold and Hydrogen for the empire, with a little air pollution.",
  src='Ammonia as a hydrogen carrier: proposals reviewed in Wikipedia "Ammonia" (section on fuel / hydrogen '
      'carrier). The plant is extrapolation.',
  icon='A tall column of pipes and glowing catalyst beds in space, blocks of dirty ice entering at the bottom and '
       'clean blue gas lines leaving the top. Ice blue, rust and steel.')

B(key='HZ_BEAM_FED_SMELTING_HALL', kind='REG', name='Beam-Fed Smelting Hall',
  tech='TECH_HZ_INTERPLANETARY_POWER_BEAMING', adv='ADVISOR_ECONOMY', real=False,
  gates=[('PrereqBonuses', bonuses([CARBONYL]))],
  eff=[('YieldChanges', yields(0, 22)), ('CommerceChanges', commerce(10))],
  flav=[('PRODUCTION', 6), ('GOLD', 1)],
  summary='+22 production, +10 gold; needs Carbonyl Iron',
  pedia="A furnace burns fuel; a beam-fed hall burns nothing. Power beamed from collectors near the Sun is caught on "
        "the hall's receiving panels and drives its induction coils and arcs directly, melting carbonyl iron and "
        "scrap for casting. With no combustion there is no smoke, and with no fuel stores there is nothing to "
        "explode, so the hall can stand in the middle of the works. Interplanetary power beaming made such halls "
        "possible anywhere a beam can reach, from the inner system to the far moons.",
  strategy="Production and gold. Needs Carbonyl Iron in the city and stops working without it.",
  src='Extrapolation (no historical claim).',
  icon='A golden beam of light striking a receiving panel on the roof of a long hall, inside which coils glow around '
       'pools of molten iron. Gold, orange and black.')

B(key='HZ_ATOM_LAID_ALLOY_WORKS', kind='REG', name='Atom-Laid Alloy Works', tech='TECH_ATOMIC_SCALE_ENGINEERING',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 20)), ('CommerceChanges', commerce(20)),
       ('ExtraFreeBonuses', freebonus([('BONUS_ATOMICALLY_PRECISE_ALLOYS', 1)])),
       ('BonusYieldModifiers', bonusyieldmod([(FABBER, (0, 3))]))],
  flav=[('PRODUCTION', 6), ('GOLD', 2)],
  summary='+20 production, +20 gold; makes Atomically Precise Alloys (live); +3 percent production with Fabber Kits',
  pedia="In December 1959 Richard Feynman told a meeting of the American Physical Society that nothing in the laws of "
        "physics forbids arranging atoms one by one the way we want them. Thirty years later physicists used a "
        "scanning tunnelling microscope to set 35 single atoms of xenon into letters, and atomically precise "
        "manufacturing became a field of research. An alloy laid atom by atom has no grain boundaries, no voids and "
        "no impurities where none were meant to be, and it is many times stronger than the same metal cast. The work "
        "is slow at any one point and fast only when billions of assemblers work side by side, which an alloy works "
        "in orbit, free of dust and vibration, can afford.",
  strategy="Production, gold and Atomically Precise Alloys for the empire; a little more production with Fabber Kits "
           "in the city.",
  src='R. Feynman, "There\'s Plenty of Room at the Bottom", annual APS meeting at Caltech, 29 December 1959; '
      'Eigler-Schweizer experiment, 35 xenon atoms positioned with an STM, Nature, April 1990 (Wikipedia "There\'s '
      'Plenty of Room at the Bottom", read 2026-11-15).',
  icon='A gleaming metal bar seen in cross-section, its face showing a perfect grid of atoms like beads, a fine '
       'probe tip hovering above. Silver, cyan and black.')

B(key='HZ_ISOTOPE_SORTING_WORKS', kind='REG', name='Isotope Sorting Works', tech='TECH_ATOMIZATION_FIELD',
  adv='ADVISOR_SCIENCE', real=True,
  eff=[('YieldChanges', yields(0, 15)), ('CommerceChanges', commerce(25, 10)),
       ('ExtraFreeBonuses', freebonus([('BONUS_HZ_DEUTERIUM', 1)]))],
  flav=[('GOLD', 4), ('PRODUCTION', 4), ('SCIENCE', 2)],
  summary='+15 production, +25 gold, +10 research; makes Deuterium (live)',
  pedia="Deuterium, heavy hydrogen, makes up only about one hydrogen atom in 6,400 in the Earth's oceans. Harold Urey "
        "found it in 1931, after his colleague Ferdinand Brickwedde had boiled away litres of liquid hydrogen until "
        "the heavier part was concentrated in the last drop, and received the Nobel Prize in Chemistry for it in "
        "1934. Fusion reactors and rockets need it by the tonne, and separating isotopes "
        "has always been slow and costly work, done by distillation, chemical exchange or centrifuge over many "
        "stages. The atomization field takes matter apart into single atoms; an isotope sorting works then sorts "
        "them by mass, as a mass spectrometer does on a laboratory bench, and draws off deuterium for the fusion "
        "plants of the empire.",
  strategy="Gold, production and research, and Deuterium for the empire.",
  src='Deuterium about 156 ppm of the hydrogen in ocean water, about 1 in 6,420; detected by H. Urey late in 1931 at '
      'Columbia after F. Brickwedde distilled about five litres of liquid hydrogen down to about 1 mL; Nobel Prize in '
      'Chemistry 1934 (Wikipedia "Deuterium", read 2026-11-15).',
  icon='A stream of glowing particles bending in a magnetic field and splitting into two paths, the thinner path '
       'falling into a small bright flask. Violet, gold and black.')

B(key='HZ_REPLICATOR_FABRICATION_DECK', kind='REG', name='Replicator Fabrication Deck',
  tech='TECH_MOLECULAR_ASSEMBLY', adv='ADVISOR_ECONOMY', real=False,
  eff=[('YieldChanges', yields(0, 20)), ('CommerceChanges', commerce(15)),
       ('ExtraFreeBonuses', freebonus([('BONUS_REPLICATORS', 1)]))],
  flav=[('PRODUCTION', 6), ('GOLD', 2)],
  summary='+20 production, +15 gold; makes Replicators (live)',
  pedia="Molecular assembly made the replicator possible: a cabinet-sized machine that builds an object from feedstock "
        "molecule by molecule, the way a printer builds a page. K. Eric Drexler described the idea in Engines of "
        "Creation in 1986. A replicator is itself a precise and delicate machine, and the best ones are built where "
        "dust, vibration and gravity cannot disturb the work: on a fabrication deck in free fall, where the first "
        "layers of each new machine are laid by older ones.",
  strategy="Production, gold and Replicators for the empire.",
  src='K. E. Drexler, Engines of Creation (1986). The deck is extrapolation.',
  icon='Rows of sleek white cabinets with glowing work windows floating in a clean bright deck, one opened to show '
       'a small object taking shape inside. White, cyan and soft grey.')

B(key='HZ_PLANETARY_DISASSEMBLY_BOARD', kind='NW', name='Planetary Disassembly Board', tech='TECH_PLANET_CRACKING',
  adv='ADVISOR_ECONOMY', real=True,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SWARM_FABRICATION_COMMONS'])),
         ('PrereqBonuses', bonuses([FABBER]))],
  eff=[('YieldChanges', yields(0, 45)), ('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(30))],
  flav=[('PRODUCTION', 8), ('GOLD', 3)],
  summary='National Wonder: +45 production, +5 percent production, +30 gold; needs Fabber Kits and Swarm Fabrication '
          'Commons',
  pedia="In 1960 Freeman Dyson pointed out in Science that the mass of Jupiter, spread as a shell around the Sun at "
        "twice the Earth's distance, would make a layer only two or three metres thick, yet one that could be made "
        "comfortably habitable. Taking a planet apart is a matter of energy and time, not of new physics. Planet "
        "cracking makes it a matter of decision. Which world is spent, in what order, and what of "
        "its history and beauty is kept are questions for a whole civilization, not for one works. The Board hears "
        "the surveyors, the engineers and those who object, and its plans guide every disassembly yard of the "
        "empire.",
  strategy="A National Wonder: much production and a little more of it in this city, and gold. Needs Swarm Fabrication "
           "Commons and Fabber Kits in the city, and stops working without the kits.",
  src='F. J. Dyson, "Search for Artificial Stellar Sources of Infrared Radiation", Science 131 (1960) 1667-1668: '
      'Jupiter\'s mass as a shell at twice the Earth\'s distance, 200 g per square cm, 2 to 3 m thick; "a shell of '
      'this thickness could be made comfortably habitable" (Fermat\'s Library reproduction and secondary articles, '
      'search 2026-11-15).',
  icon='An emblem: a planet split cleanly in two halves, a small gavel between them. Rust red, steel and gold.',
  splash='A council chamber with a wide window on a gas giant ringed by slow-moving disassembly yards; delegates '
         'study a glowing model of the planet cut into layers. Rust, amber and deep blue.')

B(key='HZ_SOLAR_FUEL_RESERVE', kind='NW', name='Solar Fuel Reserve', tech='TECH_STAR_LIFTING',
  adv='ADVISOR_ECONOMY', real=True,
  gates=[('PrereqBonuses', bonuses(['BONUS_HZ_SOLAR_PLASMA']))],
  eff=[('YieldChanges', yields(0, 40)), ('CommerceChanges', commerce(40)), ('SpecialistCounts', specialists([(ENG, 2)])),
       ('ExtraFreeBonuses', freebonus([('BONUS_HELIUM_3', 2)]))],
  flav=[('PRODUCTION', 6), ('GOLD', 5)],
  summary='National Wonder: +40 production, +40 gold, 2 Engineer slots; makes Helium-3 x2 (live); needs Lifted Solar Plasma',
  pedia="After the oil crisis of 1973 the United States created a Strategic Petroleum Reserve in 1975 and filled salt "
        "caverns along the Gulf Coast with crude oil, so that a sudden shortage would not stop the country. A "
        "people that lifts matter from the Sun keeps a reserve of another kind. Star lifting draws hydrogen and "
        "helium off the Sun, as David Criswell described in 1985, and the solar wind is the source of the helium-3 "
        "that the Moon's soil has gathered over billions of years. The Reserve separates helium-3 from the lifted "
        "plasma, stores it and releases it, so that no fusion plant in the empire need ever stand idle.",
  strategy="A National Wonder: production, gold, two posts for engineers and Helium-3 for the empire. Needs Lifted "
           "Solar Plasma in the city (a Coronal Plasma Siphon makes it) and stops working without it.",
  src='US Strategic Petroleum Reserve, Energy Policy and Conservation Act 1975, Gulf Coast salt caverns (Wikipedia '
      '"Strategic Petroleum Reserve (United States)"). D. Criswell, star lifting, in Interstellar Migration and the '
      'Human Experience (1985) (as in batch DS). Lunar helium-3 implanted by the solar wind (Wikipedia "Helium-3").',
  icon='An emblem: a small bright sun above a row of sealed storage spheres. Gold, white and deep blue.',
  splash='Rows of huge sealed spherical tanks in orbit glowing faintly gold, a thin stream of lifted plasma arriving '
         'from the blazing Sun at the edge of the frame, tiny tenders moving between the tanks. Gold, white and '
         'black.')

B(key='HZ_MEGASTRONG_DRAWING_MILL', kind='REG', name='Megastrong Drawing Mill', tech='TECH_MEGASTRONG_ALLOYS',
  adv='ADVISOR_ECONOMY', real=True,
  eff=[('YieldChanges', yields(0, 25)), ('CommerceChanges', commerce(20)),
       ('ExtraFreeBonuses', freebonus([('BONUS_MEGASTRONG_ALLOYS', 1)]))],
  flav=[('PRODUCTION', 6), ('GOLD', 2)],
  summary='+25 production, +20 gold; makes Megastrong Alloys (live)',
  pedia="In 1960 the Soviet engineer Yuri Artsutanov proposed in a newspaper article a cable hanging from a "
        "satellite in orbit down to an anchor on the equator: a space elevator. No known material was strong enough for its own "
        "weight, and the search for one has driven materials science ever since. Megastrong alloys are the answer of "
        "the Stellar era: metals and composites with flawless structures, drawn into cables and beams many times "
        "stronger than steel for their weight. A drawing mill pulls them out in free fall, where a cable thousands "
        "of kilometres long can be spun without ever bearing its own weight, and coils them for the tethers, skyhooks "
        "and great frames of the empire.",
  strategy="Production, gold and Megastrong Alloys for the empire.",
  src='Y. Artsutanov, "V Kosmos na Elektrovoze", Komsomolskaya Pravda, 31 July 1960: a "cosmic railway" tethered '
      'from an orbiting satellite to an anchor on the equator (Wikipedia "Space elevator", read 2026-11-15; the first '
      'version\'s "Leningrad" is not on that page and was dropped).',
  icon='A gleaming dark cable being drawn out of a long mill in space, running away into the distance until it '
       'vanishes, a coil of it on a great drum. Graphite, silver and black.')


# ====================================================================================== EMIT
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


def building_cost(e):
    return cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L_ = [('Type', t)]
    if e['kind'] == 'NW':
        L_.append(('iMaxPlayerInstances', 1))
    L_.append(('MapCategoryTypes', [('MapCategoryType', c) for c in ORBITAL]))
    L_ += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
           ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] == 'NW':
        L_.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L_.append(('fVisibilityPriority', 1))
    L_.append(('PrereqTech', e['tech']))
    L_ += e['gates']
    sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1)}[e['kind']]
    L_ += [('iCost', building_cost(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
           ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 10000)]
    L_ += e['eff']
    if e.get('gp'):
        L_ += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L_.append(('iAsset', {'NW': 10, 'REG': 4}[e['kind']]))
    L_.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'NW':
        L_.append(('bNeverCapture', 1))
    else:
        L_.append(('iConquestProb', 66))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def bonus_xml(g):
    L_ = [('Type', g['type']), ('Description', 'TXT_KEY_' + g['type']), ('Civilopedia', 'TXT_KEY_' + g['type'] + '_PEDIA'),
          ('BonusClassType', 'BONUSCLASS_MANUFACTURED'), ('ArtDefineTag', 'ART_DEF_' + g['type']),
          ('TechReveal', g['tech']), ('TechCityTrade', g['tech'])]
    out = ['\t\t<BonusInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BonusInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for g in GOODS:
        k = 'TXT_KEY_' + g['type']
        out += [(k, g['name']), (k + '_PEDIA', g['pedia'])]
    return out


def header(kind_root, schema, comment):
    return ["<?xml version='1.0' encoding='UTF-8'?>", '<!-- %s -->' % comment,
            '<%s xmlns="x-schema:../../XML/Schema/%s">' % (kind_root, schema)]


def era_of(e):
    return SLOTS[e['tech']]['era']


def main():
    bad = [e['tech'] for e in SPEC if e['tech'] not in SLOTS]
    if bad:
        sys.exit('technology not in the slot plan: %s' % bad)
    gen = 'Generated by HorizonsDev/staging/BI/_work/gen_bi.py - do not edit by hand.'
    MODD = os.path.join(BI, 'Modules', 'Horizons')
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'NW'))
    xml = header('Civ4BuildingInfos', 'C2C_CIV4BuildingsSchema.xml',
                 'Horizons module, batch BI (round 9 "Firmament", Foundries): orbital industry, energy and trade goods '
                 'made in orbit - %d ordinary buildings and %d National Wonders for orbital cities. %s'
                 % (n['REG'], n['NW'], gen))
    xml.append('\t<BuildingInfos>')
    for era in hz_r9.ERAS:
        xml.append('\t\t<!-- ===================== %s ===================== -->' % era)
        for e in SPEC:
            if era_of(e) == era:
                xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(MODD, 'Horizons_BI_CIV4BuildingInfos.xml'), '\n'.join(xml))

    xml = ['<?xml version="1.0"?>',
           '<!-- Horizons module, batch BI: %d manufactured resources made in orbital cities (never placed on the '
           'map). %s -->' % (len(GOODS), gen),
           '<Civ4BonusInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">', '\t<BonusInfos>']
    for g in GOODS:
        xml += bonus_xml(g)
    xml += ['\t</BonusInfos>', '</Civ4BonusInfos>', '']
    write(os.path.join(MODD, 'Horizons_BI_CIV4BonusInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BI: texts. %s -->' % gen,
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BI, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BI_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        aid = e['key'].lower()
        art.append('%s\ticon\t%s\t%s One bold object that reads at 48 pixels; no text.' % (aid, e['name'], e['icon']))
        if e['kind'] == 'NW':
            art.append('%s\tsplash\t%s\t%s Wide splash picture, no text.' % (aid, e['name'], e['splash']))
    for g in GOODS:
        aid = 'hz_' + g['type'][len('BONUS_HZ_'):].lower()
        art.append('%s\ticon\t%s (resource)\t%s Must read at 64 pixels; no text.' % (aid, g['name'], g['icon']))
    write(os.path.join(BI, 'art_BI.tsv'), '\n'.join(art) + '\n')

    tab = ['| # | Building | Type | class | technology (era, cost_col) | cost | effect |', '|---|---|---|---|---|---|---|']
    for i, e in enumerate(SPEC):
        s = SLOTS[e['tech']]
        tab.append('| %d | %s | `BUILDING_%s` | %s | %s (%s, %s) | %d | %s |' % (
            i + 1, e['name'], e['key'], e['kind'], s['name'], s['era'], s['cost_col'], building_cost(e), e['summary']))
    tab += ['', '| Resource | Type | revealed / traded by | made by | used by |', '|---|---|---|---|---|']
    for g in GOODS:
        makers = [e['name'] for e in SPEC if any(t == 'ExtraFreeBonuses' and any(c[1][0][1] == g['type'] for c in v[1])
                                                 for t, v in e['eff'])]
        users = [e['name'] for e in SPEC if g['type'] in repr(e['gates']) or
                 any(t in ('BonusYieldModifiers', 'BonusProductionModifiers') and g['type'] in repr(v) for t, v in e['eff'])]
        tab.append('| %s | `%s` | %s | %s | %s |' % (g['name'], g['type'], SLOTS[g['tech']]['name'], ', '.join(makers),
                                                  ', '.join(users)))
    tab += ['', '## Sources', '']
    for e in SPEC:
        tab.append('* **%s**: %s' % (e['name'], e['src']))
    write(os.path.join(HERE, 'table_bi.md'), '\n'.join(tab) + '\n')
    print('BI: %d buildings (%d REG, %d NW), %d goods written' % (len(SPEC), n['REG'], n['NW'], len(GOODS)))


if __name__ == '__main__':
    main()
