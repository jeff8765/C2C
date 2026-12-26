# -*- coding: ascii -*-
"""Generator for Horizons batch BL "Laboratories" (round 9 "Firmament"): experimental science for orbital cities -
34 slot buildings (29 ordinary, 5 National Wonders), one per BL slot of content\\r9\\SLOTS_R9.tsv.

    python gen_bl.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BL_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BL_CIV4GameText.xml
  art_BL.tsv, _work\\table_bl.md
Edit here and re-run; never hand-edit the generated files. notes_BL.md is written by hand.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BL))
R9 = os.path.join(HZ, 'content', 'r9')
SLOTS = os.path.join(R9, 'SLOTS_R9.tsv')
COSTS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


SLOT_ROWS = dict((d['type'], d) for d in read_tsv(SLOTS))
COST_RULE = {}
for d in read_tsv(COSTS):
    if d.get('cost_col'):
        COST_RULE[int(d['cost_col'])] = {'REG': int(d['rule_REG']), 'NW': int(d['rule_NW']), 'WW': int(d['rule_WW'])}


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (SLOTS_R9.tsv) - ROUND9_GUIDE 5."""
    return COST_RULE[int(SLOT_ROWS[tech]['cost_col'])][kind]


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


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                        ('PropertyType', 'PROPERTY_' + p), ('iAmountPerTurn', n)]) for p, n in pairs])


def static_props(pairs):
    # follow-up by r9-rev-b (decision 22): flammability is not a source-drain property and has no decay, so a
    # PROPERTYSOURCE_CONSTANT on it adds its amount every turn without limit; the live form is the static Properties
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', n)]) for p, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
SCI, GRO, ECO, CUL, MIL = 'ADVISOR_SCIENCE', 'ADVISOR_GROWTH', 'ADVISOR_ECONOMY', 'ADVISOR_CULTURE', 'ADVISOR_MILITARY'
GS = 'UNIT_SCIENTIST'                          # Great Scientist

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; kind REG / NW; tech = a BL slot technology (one building per slot)
# eff = effect tags in XML order; gates = in-city requirements; gp = (unit, points)
SPEC = []


def B(**k):
    k.setdefault('cats', ORBITAL)
    k.setdefault('gates', [])
    k.setdefault('gp', None)
    k.setdefault('splash', None)
    SPEC.append(k)


# ---------------------------------------------------------------------------------------------- NANOTECH (15)
B(key='HZ_COSMIC_RAY_GENOMICS_LAB', kind='REG', name='Cosmic-Ray Genomics Laboratory', tech='TECH_GENE_ENHANCEMENT',
  adv=SCI, eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 25))],
  flav=[('SCIENCE', 5), ('GROWTH', 2)],
  summary='+25 research, +1 health',
  pedia="Outside the Earth's magnetic field every cell of the body is now and then crossed by a cosmic-ray nucleus "
        "heavy enough to break both strands of its DNA. NASA's Twins Study compared the astronaut Scott Kelly, who "
        "spent 340 days on the International Space Station in 2015 and 2016, with his identical twin on the ground; "
        "its results, published in Science in April 2019, showed changes in gene expression, in telomeres and in "
        "chromosomes. In 2016 Japanese researchers reported that Dsup, a protein of the tardigrade Ramazzottius "
        "varieornatus, cut X-ray damage in cultured human cells by about forty percent. A genomics laboratory in a "
        "habitat follows such damage in its own people and tests ways of strengthening the repair of DNA.",
  strategy="Research and a little health for a city whose people live outside the Earth's magnetic shield. Worth "
           "building early: the Lazarus Institute needs one.",
  icon='A DNA double helix crossed diagonally by a bright streak of a cosmic ray, one rung of the helix snapped and '
       'glowing. Deep blue, white and orange.')

B(key='HZ_SWARM_NETWORKING_LAB', kind='REG', name='Swarm Networking Laboratory',
  tech='TECH_MESH_NETWORKS', adv=SCI, eff=[('CommerceChanges', commerce(10, 20))],
  flav=[('SCIENCE', 4), ('GOLD', 2)],
  summary='+20 research, +10 gold',
  pedia="A mesh network has no centre: every node talks to its neighbours and passes on what they send, so the "
        "network survives the loss of any one of them. Swarms of small satellites need exactly that. NASA built "
        "eight shoebox-sized satellites to test it, but they were lost when their rocket failed shortly after "
        "launch on 3 November 2015. Two of their sister craft, called Nodes, were released from the International "
        "Space Station on 16 May 2016 to test commands passed from the ground through one member of a swarm to the "
        "others, and measurements traded between the satellites themselves. The laboratory flies swarms of test craft around the habitat and tries out "
        "the rules by which thousands of machines share their links without a master.",
  strategy="Research and some gold from the networks of the habitat's machines; a cheap early laboratory for any "
           "orbital city.",
  icon='A loose cloud of tiny box-shaped satellites joined to one another by a web of thin glowing lines, no centre '
       'to it. Navy, white and green.')

B(key='HZ_MACHINE_CONSCIOUSNESS_INSTITUTE', kind='NW', name='Machine Consciousness Institute',
  tech='TECH_SYNTHETIC_SENTIENCE', adv=SCI,
  eff=[('CommerceChanges', commerce(0, 50, 10)), ('CommerceModifiers', commerce(0, 4))],
  gp=(GS, 3), flav=[('SCIENCE', 7), ('CULTURE', 2)],
  summary='National Wonder: +50 research, +10 culture, +4 percent research, 3 Great Scientist points',
  pedia="In 1950 Alan Turing asked in the journal Mind whether machines can think, and proposed to replace the "
        "question with a game: if a judge talking to it in writing cannot tell a machine from a person, the machine "
        "should be granted the word. Whether such a machine would feel anything was a different question. In 2004 "
        "Giulio Tononi proposed his integrated information theory, one of several attempts to measure consciousness in "
        "any system, and in 2023 a group of researchers published a checklist for assessing it in artificial "
        "intelligence. A nation that builds synthetic minds needs one place that decides what it has made. The "
        "institute examines every new architecture, keeps the records of each assessment and advises the government "
        "on the standing of the minds it finds.",
  strategy="The nation's judge of what its synthetic minds are: research, a little culture and Great Scientists. "
           "A National Wonder: build it in your strongest science habitat.",
  icon='A stylised human head in profile made of circuit lines, a question mark of light at its centre. Silver, '
       'violet and black.',
  splash='A quiet circular hall in an orbital habitat: in the middle a plain black pillar housing a new machine mind, '
         'around it a ring of examiners at desks, screens showing branching graphs of thought. Earth hangs in a tall '
         'window behind them. Violet, silver and soft white.')

B(key='HZ_EXTREMOPHILE_RESEARCH_STATION', kind='REG', name='Extremophile Research Station', tech='TECH_BIOMIMETICS',
  adv=SCI, eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 25)),
                ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  flav=[('SCIENCE', 5), ('GROWTH', 2)],
  summary='+25 research, +1 health, 1 Scientist slot',
  pedia="Biomimetics borrows from living things, and the hardiest of them have been tested in space itself. In "
        "September 2007 tardigrades flew outside the Russian capsule Foton-M3 in the experiment TARDIS; many survived "
        "the vacuum, and some even survived unfiltered solar ultraviolet light as well. Lichens lived through about two "
        "weeks of open space on the BIOPAN platform in 2005, and Japan's Tanpopo experiment reported in 2020 that "
        "pellets of the bacterium Deinococcus radiodurans had survived three years outside the International Space "
        "Station. The station keeps such organisms in exposed racks and in its laboratories, and studies how they dry "
        "out without dying, mend broken DNA and shield themselves - tricks the habitat's engineers copy into "
        "coatings, seals and stored seed.",
  strategy="Research, a Scientist slot and a little health; a good second laboratory for a young habitat.",
  icon='A plump eight-legged tardigrade clinging to the edge of an open sample tray on the outside of a space station. '
       'Amber, grey and black.')

B(key='HZ_COOL_FLAME_LAB', kind='REG', name='Cool Flame Combustion Laboratory', tech='TECH_NOVUS_CHEMISTRY',
  adv=SCI, eff=[('CommerceChanges', commerce(0, 25)), ('Properties', static_props([('FLAMMABILITY', -15)]))],
  flav=[('SCIENCE', 5), ('PRODUCTION', 1)],
  summary='+25 research, flammability -15',
  pedia="On Earth a flame is shaped by hot gas rising; in free fall a burning droplet wraps itself in a perfect sphere "
        "of flame, the cleanest test of combustion chemistry there is. In 2012 Vedha Nayagam, Forman Williams and "
        "colleagues reported a surprise from the Flame Extinguishment Experiment on the International Space Station: "
        "droplets of heptane went on burning after their visible flame had gone out, in a cool flame of a few hundred "
        "degrees that nobody had seen burn steadily before. Fire is the oldest danger of any spacecraft, as the Apollo "
        "1 fire of 1967 and the fire aboard Mir in 1997 showed. The laboratory studies new fuels, fire-resistant "
        "materials and the way fire spreads in a hull.",
  strategy="Research, and the city's hull becomes harder to set alight. Build it where flammability is a worry.",
  icon='A small perfect sphere of faint blue flame around a droplet, floating inside a round test chamber. Blue, '
       'black and steel.')

B(key='HZ_LAZARUS_INSTITUTE', kind='NW', name='Lazarus Institute', tech='TECH_HZ_DE_EXTINCTION', adv=GRO,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_COSMIC_RAY_GENOMICS_LAB']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 40, 20))],
  gp=(GS, 2), flav=[('SCIENCE', 5), ('GROWTH', 3), ('CULTURE', 2)],
  summary='National Wonder: +40 research, +20 culture, +2 happiness, 2 Great Scientist points; needs a Cosmic-Ray '
          'Genomics Laboratory',
  pedia="Palaeontologists call a species that vanishes from the fossil record and later turns up again a Lazarus "
        "taxon. De-extinction tries to make such returns happen. On 30 July 2003 a clone of the bucardo, a wild goat "
        "of the Pyrenees whose last known animal had died in January 2000, was born in Spain; it died within minutes "
        "from a defect of its lungs. In 2013 Australian researchers grew early embryos of the gastric-brooding frog, "
        "extinct since the 1980s, from preserved tissue, and called their work the Lazarus Project. The institute is a "
        "nation's single programme of revival: it holds the genomes and frozen cells, chooses which lost species to "
        "attempt, and raises them in sealed habitats that only an orbital city can keep apart from every other living "
        "thing.",
  strategy="Research, culture and some happiness as lost species return; Great Scientists. Needs a Cosmic-Ray "
           "Genomics Laboratory in the city; a National Wonder.",
  icon='A small frog and a curved-horned wild goat drawn in one continuous golden line inside a glass sphere. Gold, '
       'green and black.',
  splash='A bright terraced garden module inside a habitat: a young wild goat with backward-curving horns steps out '
         'onto real grass for the first time, keepers watching from a walkway, sealed glass tanks of frogs and plants '
         'behind them. Green, gold and white.')

B(key='HZ_NEURAL_INTERFACE_LAB', kind='REG', name='Neural Interface Laboratory', tech='TECH_EXOCORTEX_NETWORKS',
  adv=SCI, eff=[('CommerceChanges', commerce(0, 25)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
                ('PropertyManipulators', props([('EDUCATION', 10)]))],
  flav=[('SCIENCE', 5)],
  summary='+25 research, 1 Scientist slot, +10 education a turn',
  pedia="An exocortex is an outer layer of the mind made of machines, and its door is the neural interface. In 2004 a "
        "paralysed man in the United States received an array of about a hundred electrodes in the motor cortex of "
        "his brain in the BrainGate trial and moved a cursor by thought, as reported in Nature in 2006; in 2012 "
        "another participant drank from a bottle she guided with a robotic arm. Since then implants have turned "
        "attempted speech into words on a screen. The laboratory designs and tests interfaces for people who already "
        "live surrounded by machines, and trains the specialists who fit and tune them.",
  strategy="Research, a Scientist slot and education for the city's schools.",
  icon='A small square electrode array resting on a stylised brain, thin threads of light running from it to a '
       'screen. Pink, silver and blue.')

B(key='HZ_MATERIALS_EXPOSURE_LAB', kind='REG', name='Materials Exposure Laboratory',
  tech='TECH_SUPERSTRONG_ALLOYS', adv=ECO, eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 20))],
  flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+20 research, +5 production',
  pedia="Alloys that are strong on the ground can fail in orbit, where atomic oxygen eats away surfaces, unfiltered "
        "sunlight and radiation age them, and every passage from day to night heats and cools them. NASA's Long "
        "Duration Exposure Facility, a twelve-sided cylinder carrying 57 experiments, was released by the shuttle "
        "Challenger in April 1984 and was meant to be fetched within a year; Columbia recovered it only in January "
        "1990, after almost six years in orbit, and it became the richest record of the ageing of materials in space. "
        "Since 2001 the MISSE racks on the International Space Station have continued the work. The laboratory "
        "exposes new superstrong alloys to open space for years before any hull is built of them.",
  strategy="Research and a little production: alloys that have proved themselves in open space go straight to the "
           "yards.",
  icon='A long twelve-sided cylinder covered in square trays of test samples, floating above Earth. Steel, '
       'bronze and blue.')

B(key='HZ_MEMORY_PROSTHESIS_LAB', kind='REG', name='Memory Prosthesis Laboratory',
  tech='TECH_HZ_MEMORY_PROSTHESES', adv=GRO,
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 25)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+25 research, +1 health, 1 Doctor slot',
  pedia="The hippocampus turns experience into lasting memory, and damage to it leaves people unable to form new "
        "memories. From the 1990s Theodore Berger and his colleagues worked on a prosthesis that would read the "
        "activity of one part of the hippocampus and pass the pattern on to the next. In 2011 they reported that such "
        "a device restored and even improved memory in rats; in 2018 Robert Hampson and colleagues reported that "
        "stimulation patterned on volunteers' own brain recordings improved their short-term recall by about a third. "
        "The laboratory develops prostheses for the injuries and ageing of a long-lived population, and its "
        "physicians fit them in the habitat.",
  strategy="Research, a little health and a Doctor slot.",
  icon='A small seahorse-shaped hippocampus outlined in light, a tiny chip beside it linked by two fine wires. Teal, '
       'gold and black.')

B(key='HZ_CLOSED_ECOLOGY_LAB', kind='REG', name='Closed Ecology Laboratory', tech='TECH_ENVIRONMENTAL_ECONOMICS',
  adv=GRO, eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 25)),
                ('PropertyManipulators', props([('AIR_POLLUTION', -10)]))],
  flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+25 research, +2 health, -10 air pollution a turn',
  pedia="A habitat that must buy every breath and every meal from outside cannot last; it has to close its loops. In "
        "BIOS-3 at Krasnoyarsk, Soviet researchers sealed crews of up to three people inside for as long as six "
        "months in the early 1970s, with algae and wheat renewing their air and part of their food. Biosphere 2 in "
        "Arizona held eight people from 1991 to 1993 but had to be given extra oxygen, and in 2017 and 2018 the "
        "Chinese Yuegong-1 facility kept crews inside for 370 days in all. Environmental economics in a hull means "
        "exact books of carbon, water and nitrogen. The laboratory tests new loops on sealed model ecosystems before "
        "the city trusts its people to them.",
  strategy="Research, health and cleaner air. A sound choice for any growing habitat.",
  icon='A sealed glass dome holding a small wheat field and a tank of green algae, arrows of air circling between '
       'them. Green, gold and glass blue.')

B(key='HZ_PROTEIN_CRYSTAL_LAB', kind='REG', name='Protein Crystal Laboratory', tech='TECH_HZ_MOLECULAR_MACHINES',
  adv=SCI, eff=[('CommerceChanges', commerce(0, 30))],
  flav=[('SCIENCE', 5)],
  summary='+30 research',
  pedia="The molecular machines of life - the ribosome that builds proteins, the ATP synthase that charges every cell "
        "with energy - were first seen atom by atom in crystals: John Walker's group published the structure of ATP "
        "synthase in 1994, and the Nobel Prize in Chemistry of 2009 honoured the structure of the ribosome. Good "
        "crystals are hard to grow, because on Earth convection and settling disturb them. On Spacelab 1 in 1983 "
        "Walter Littke and Christa John grew protein crystals much larger than their controls on the ground, and "
        "hundreds of crystal experiments have flown since. The laboratory grows large, regular crystals of natural and "
        "designed molecular machines so that their structures can be read and copied.",
  strategy="A plain research laboratory: more research than most of its era, nothing else.",
  icon='A large clear faceted crystal floating in a small glass cell, a tiny molecular gear visible inside it. '
       'Ice blue, white and black.')

B(key='HZ_ULTRACOLD_ATOM_LAB', kind='REG', name='Ultracold Atom Laboratory', tech='TECH_QUANTUM_COMPUTING',
  adv=SCI, eff=[('CommerceChanges', commerce(0, 25)), ('CommerceModifiers', commerce(0, 3)),
                ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  flav=[('SCIENCE', 6)],
  summary='+25 research, +3 percent research, 1 Scientist slot',
  pedia="Atoms cooled to a few billionths of a degree above absolute zero merge into a Bose-Einstein condensate, a "
        "single quantum object that Eric Cornell and Carl Wieman first made in 1995. On Earth gravity pulls such a "
        "cloud down within a fraction of a second. In January 2017 the German sounding rocket MAIUS-1 made the first "
        "condensate in space, and from 2018 NASA's Cold Atom Lab produced them on the International Space Station, "
        "where they can be watched for longer and cooled further. The quantum control that runs a quantum computer "
        "also steers such atoms one by one. The laboratory uses the free fall and quiet of an orbital city to build "
        "quantum simulators, which imitate materials atom for atom, and atom interferometers, among the most exact "
        "instruments for measuring gravity.",
  strategy="Research, a Scientist slot and a small boost to all research in the city; best in a habitat that "
           "already does a lot of science.",
  icon='A tiny glowing cloud of atoms held between the crossing beams of red lasers inside a small vacuum cell. Red, '
       'violet and black.')

B(key='HZ_SPACEFLIGHT_IMMUNOLOGY_LAB', kind='REG', name='Spaceflight Immunology Laboratory',
  tech='TECH_CYBERIMMUNOLOGY', adv=GRO,
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 25)), ('PropertyManipulators', props([('DISEASE', -15)]))],
  flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+25 research, +1 health, -15 disease a turn',
  pedia="The immune system changes in space. On Spacelab 1 in 1983 an experiment of Augusto Cogoli showed that human "
        "white blood cells, given the signal that normally makes them multiply, hardly responded in free fall. Later "
        "studies on the shuttle and the International Space Station found that dormant herpes viruses wake up in many "
        "astronauts and that the balance of immune cells shifts during long flights. A habitat of hundreds of "
        "thousands, far from Earth's hospitals, must understand this better than any crew of six. The laboratory "
        "studies immunity in free fall and in spin, and tests the engineered defences of cyberimmunology before they "
        "reach the city's clinics.",
  strategy="Research, a little health and less disease; build it before a megacity's sickness grows.",
  icon='A white blood cell drawn as a soft sphere inside a floating drop of fluid, a small shield emblem beside it. '
       'White, red and teal.')

B(key='HZ_COMPLEX_PLASMA_LAB', kind='REG', name='Complex Plasma Laboratory', tech='TECH_ELECTROMAGNETIC_VOLTAGE',
  adv=SCI, eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 30))],
  flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='+30 research, +5 production',
  pedia="A plasma that carries microscopic dust grains is called complex: the grains charge up and arrange "
        "themselves into flowing liquids or ordered crystals large enough to watch with a camera. Such plasma crystals "
        "were first reported in laboratories in 1994. On Earth gravity pulls the grains to the bottom of the chamber, "
        "so German and Russian scientists took the experiment into orbit: the PKE-Nefedov apparatus worked on the "
        "International Space Station from 2001, followed by PK-3 Plus in 2006 and PK-4 in 2014. The laboratory studies "
        "complex plasmas as models of how matter melts and freezes, and applies what it learns to the electrical "
        "systems, thrusters and dust of a habitat.",
  strategy="Research and a little production for the city's electrical works.",
  icon='A violet glowing chamber in which tiny dust grains have formed a neat hexagonal lattice. Violet, white and '
       'black.')

B(key='HZ_BIOMINING_LAB', kind='REG', name='Biomining Laboratory', tech='TECH_DESIGNER_MICROBIOLOGY', adv=ECO,
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(0, 25))],
  flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+25 research, +8 production',
  pedia="Bacteria have long helped to win metals on Earth: copper is leached from heaps of low-grade ore by microbes "
        "that free it from its minerals. In 2019 the BioRock experiment of the University of Edinburgh tried the idea "
        "on the International Space Station, growing microbes on slices of basalt in free fall, in simulated Martian "
        "gravity and in Earth gravity; Charles Cockell and colleagues reported in 2020 that the bacterium Sphingomonas "
        "desiccabilis raised the release of rare-earth elements from the rock in all three. Designer microbiology "
        "breeds strains that work faster still. The laboratory develops such microbes for the habitat's asteroid ore "
        "and keeps them safely contained.",
  strategy="Research and some production from microbes that work the city's ore.",
  icon='A slice of grey rock in a small culture chamber, coated with a glowing green film of bacteria, bright metal '
       'flecks rising from it. Green, grey and gold.')

# ---------------------------------------------------------------------------------------------- TRANSHUMAN (11)
B(key='HZ_NEURAL_ORGANOID_LAB', kind='REG', name='Neural Organoid Laboratory', tech='TECH_NEURON_ENGINEERING',
  adv=SCI, eff=[('CommerceChanges', commerce(0, 35)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  flav=[('SCIENCE', 6)],
  summary='+35 research, 2 Scientist slots',
  pedia="Organoids are small, simplified organs grown from stem cells. In 2013 Madeline Lancaster and Juergen "
        "Knoblich reported in Nature cerebral organoids that formed some of the layers of a developing human brain and "
        "could be used to study disease. In 2019 brain organoids were flown to the International Space Station to "
        "learn how free fall affects developing nerve cells, and other flights followed. Neuron engineering needs such "
        "living models, because human brains cannot be experimented on. The laboratory grows and studies organoids in "
        "every gravity a habitat can offer, and trains the scientists who will repair and extend the nervous system.",
  strategy="Research and two Scientist slots; a fine home for the city's specialists.",
  icon='A small pale sphere of brain tissue with folds and fine red vessels, floating in a round culture dish. Pink, '
       'red and pale blue.')

B(key='HZ_COMPARATIVE_COGNITION_LAB', kind='REG', name='Comparative Cognition Laboratory',
  tech='TECH_SPECIES_UPLIFTING', adv=SCI,
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 30, 10))],
  flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+30 research, +10 culture, +1 happiness',
  pedia="Animals have flown in orbit since Laika in 1957, and some showed how minds cope with free fall. On Skylab in "
        "1973 two garden spiders, Arabella and Anita, flown at the suggestion of a schoolgirl from Massachusetts, "
        "spun ragged webs at first and more nearly normal ones after some days. Small fish called mummichogs on the "
        "same station swam in tight loops, lost without a down. Species uplifting would raise "
        "the minds of other animals, and a habitat that tries it must first understand those minds. The laboratory "
        "studies the perception, learning and welfare of animals in space, under rules that put their welfare "
        "first.",
  strategy="Research, a little culture and happiness - people like having animals about.",
  icon='A garden spider in the middle of a slightly uneven web stretched inside a square frame, floating in a space '
       'station window. Silver, amber and black.')

B(key='HZ_MINIMAL_GENOME_LAB', kind='REG', name='Minimal Genome Laboratory', tech='TECH_ARTIFICIAL_LIFE', adv=SCI,
  eff=[('CommerceChanges', commerce(0, 40))],
  gp=(GS, 2), flav=[('SCIENCE', 6)],
  summary='+40 research, 2 Great Scientist points',
  pedia="How few genes does a living cell need? In 2010 Daniel Gibson, Craig Venter and their colleagues put a genome "
        "assembled in the laboratory from chemical pieces into a bacterial cell, which then lived and divided under "
        "its control. In 2016 the same group reported a cell with only 473 genes, fewer than any natural free-living "
        "organism, and for about a third of them nobody yet knew what they did. Artificial life starts from such "
        "minimal cells and adds what it needs. In orbit the work is done in sealed modules surrounded by vacuum, the "
        "safest isolation there is. The laboratory designs cells that make medicines and recycle waste.",
  strategy="Research and Great Scientist points.",
  icon='A single simple round cell with a short loop of DNA inside it, a sealed module window around it. Green, '
       'white and black.')

B(key='HZ_AUTONOMOUS_DISCOVERY_LAB', kind='REG', name='Autonomous Discovery Laboratory',
  tech='TECH_TECHNOLOGICAL_SINGULARITY', adv=SCI,
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 35)), ('CommerceModifiers', commerce(0, 3))],
  flav=[('SCIENCE', 6), ('PRODUCTION', 1)],
  summary='+35 research, +5 production, +3 percent research',
  pedia="In 2009 Ross King and his colleagues reported in Science on Adam, a robot scientist that formed hypotheses "
        "about the genes of baker's yeast, designed and ran the experiments to test them and identified the genes of "
        "several enzymes with little human help; a successor named Eve searched for drugs against tropical diseases. "
        "Since then self-driving laboratories have been built for chemistry and materials, running hundreds of "
        "experiments a day. After the technological singularity such machines no longer need people to choose their "
        "questions. The laboratory gives them a module of their own and a steady supply of materials, and passes their "
        "results to the city's human researchers and their new materials and processes to its workshops.",
  strategy="Research, a little production and a small boost to all research in the city.",
  icon='A robotic arm lifting a test tube from a rack of hundreds, a glowing question mark above it. Steel, white '
       'and orange.')

B(key='HZ_LIVING_MATERIALS_LAB', kind='REG', name='Living Materials Laboratory',
  tech='TECH_ANIMAMATERIALS', adv=ECO, eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 30))],
  flav=[('SCIENCE', 4), ('PRODUCTION', 4)],
  summary='+30 research, +10 production',
  pedia="Animamaterials are materials that are partly alive, and the first of them were grown rather than made. In "
        "2020 a team at the University of Colorado Boulder reported in the journal Matter bricks of sand and gelatin "
        "bound by the calcium carbonate that cyanobacteria laid down inside them; cut in two, each half could grow back into a "
        "whole brick, and in three generations one brick became eight. NASA's Innovative Advanced Concepts programme "
        "funded in 2018 a study of habitats grown on Mars or the Moon from fungal mycelium, which would be carried as "
        "spores and fed on site. The laboratory breeds such organisms and their scaffolds, and grows panels, "
        "fittings and furniture for the habitat's workshops.",
  strategy="Research and production: parts that grow themselves save the workshops work.",
  icon='A brick-shaped block of pale sand threaded with fine green living strands, one corner already growing a new '
       'block beside it. Sand, green and white.')

B(key='HZ_SUPERHEAVY_ELEMENT_LAB', kind='REG', name='Superheavy Element Laboratory',
  tech='TECH_ARTIFICIAL_NUCLEOSYNTHESIS', adv=SCI, eff=[('CommerceChanges', commerce(0, 45))],
  flav=[('SCIENCE', 6)],
  summary='+45 research',
  pedia="The heaviest elements are made one atom at a time by firing beams of ions into targets. Element 118, "
        "oganesson, was first produced in 2002 at Dubna in Russia by a Russian and American team; it was named in "
        "2016, completing the seventh row of the periodic table. Nuclear theory has predicted since the 1960s an "
        "island of stability, where some superheavy nuclei might live far longer than their neighbours. Artificial "
        "nucleosynthesis needs to know where that island lies. The laboratory runs a heavy-ion accelerator and its "
        "separators in a habitat, searching for elements 119 and 120 and for long-lived isotopes.",
  strategy="A plain research laboratory with a large output for its era.",
  icon='A periodic-table tile with no symbol, glowing white, at the end of a curved accelerator beam line. White, '
       'blue and black.')

B(key='HZ_SPACE_EMBRYOLOGY_INSTITUTE', kind='NW', name='Space Embryology Institute',
  tech='TECH_SPECULATIVE_PHYSIOLOGY', adv=GRO,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_STANFORD_TORUS']))],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 70)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1), ('SPECIALIST_DOCTOR', 1)]))],
  flav=[('SCIENCE', 6), ('GROWTH', 4)],
  summary='National Wonder: +70 research, +3 health, 1 Scientist and 1 Doctor slot; needs a Stanford Torus',
  pedia="Whether a mammal can begin its life away from the Earth is one of the oldest open questions of space "
        "biology. In December 1983 the Soviet satellite Kosmos 1514 carried pregnant rats, launched on the "
        "thirteenth day of their three-week pregnancy, for five days in orbit; back on the ground they gave birth to "
        "normal litters. In 2021 frozen mouse embryos were sent to the International Space Station, thawed there "
        "and grown for four days, and some reached the blastocyst stage, the ball of cells that would implant in a "
        "womb, as on Earth; the result was published in 2023. By then no mammal had ever been carried from "
        "conception to birth away from the Earth. Speculative physiology needs the answer before habitats raise their own "
        "children. The institute studies development from the first cell onward, under the spin of a torus and in "
        "free fall, and follows its findings into the habitat's maternity wards.",
  strategy="Research, health and specialist slots from the nation's study of how life begins in space. Needs a "
           "Stanford Torus in the city; a National Wonder.",
  icon='A small glowing sphere of a few cells inside a ring-shaped habitat drawn as a halo around it. Rose, gold and '
       'deep blue.',
  splash='A calm, softly lit laboratory on the rim of a turning habitat: rows of small glass incubators, researchers '
         'at microscopes, and through a curved window the inner surface of the torus with its houses and gardens '
         'rising out of sight. Rose, warm white and deep blue.')

B(key='HZ_BRAIN_TO_BRAIN_LAB', kind='REG', name='Brain-to-Brain Interface Laboratory',
  tech='TECH_BINARY_PSYCHOKINESIS', adv=ECO, eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 35))],
  flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+35 research, +10 production',
  pedia="Binary psychokinesis moves things by thought; the next step is to move another mind's hand. On 12 August "
        "2013 Rajesh Rao at the University of Washington wore a cap that read the electrical activity of his brain "
        "and imagined moving his right hand to fire a cannon in a simple video game; the signal went over the "
        "internet to a magnetic coil over the head of his colleague Andrea Stocco across the campus, whose finger "
        "pressed the key. In 2019 the same group reported in Scientific Reports that three people linked this way, "
        "two senders and a receiver, could together play a game like Tetris. The laboratory studies how crews might "
        "share an intention without words, and measures what such links can and cannot carry.",
  strategy="Research and production from work crews whose members learn to act as one.",
  icon='Two stylised heads in profile facing each other, joined by a single bright pulse of light. Gold, white and '
       'black.')

B(key='HZ_TORPOR_RESEARCH_LAB', kind='REG', name='Torpor Research Laboratory', tech='TECH_HUMAN_TRANSMUTATION',
  adv=GRO, eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 35))],
  flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+35 research, +2 health',
  pedia="Some animals survive hard seasons by slowing their bodies down. The fat-tailed dwarf lemur of Madagascar, a "
        "primate like us, hibernates for months in tree holes, as Kathrin Dausmann and colleagues reported in Nature "
        "in 2004. Doctors already cool patients after cardiac arrest to protect the brain. A study for NASA's "
        "Innovative Advanced Concepts programme in 2013 and 2014 proposed to carry crews to Mars in torpor, saving "
        "food, water and living space, and the European Space Agency has studied hibernation for long voyages as "
        "well. Human transmutation could make such sleep natural. The laboratory studies induced torpor in animals "
        "and volunteers, and the safe waking that matters most.",
  strategy="Research and health.",
  icon='A small lemur curled asleep in a tree hollow, mirrored by a human figure asleep in a softly lit pod. Brown, '
       'blue and silver.')

B(key='HZ_DIGITAL_EARTH_INSTITUTE', kind='NW', name='Digital Earth Institute', tech='TECH_TERRA_COMPUTER', adv=SCI,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_FB8_COMPUTE_ANNEX']))],
  eff=[('CommerceChanges', commerce(20, 80)), ('CommerceModifiers', commerce(0, 4))],
  gp=(GS, 3), flav=[('SCIENCE', 7), ('GOLD', 2)],
  summary='National Wonder: +80 research, +20 gold, +4 percent research, 3 Great Scientist points; needs an Orbital '
          'Compute Annex',
  pedia="On 31 January 1998 Al Gore, then Vice President of the United States, described a Digital Earth: a model of "
        "the whole planet at fine resolution, into which all knowledge about it could be put and explored. Japan's "
        "Earth Simulator, the fastest computer in the world from 2002 to 2004, was built to model the climate and the "
        "solid Earth, and in the 2020s the European Union's Destination Earth initiative began to build digital twins "
        "of the planet. A terra computer turns that ambition into models of whole worlds, down to the weather of a "
        "single valley. The institute keeps the nation's twins of Earth, of the other worlds and of its habitats, and "
        "tests every great project in them before it is built.",
  strategy="Much research, some gold and Great Scientists. Needs an Orbital Compute Annex in the city; a "
           "National Wonder.",
  icon='A globe made entirely of fine glowing grid lines and data points, its weather drawn in light. Blue, green and '
       'white.',
  splash='A dark observation room in orbit; a huge holographic Earth turns in mid-air, every cloud and current traced '
         'in light, while the real Earth shines through the window behind it. Researchers stand inside the projection '
         'pointing at a storm. Blue, white and soft green.')

B(key='HZ_METAMATERIAL_OPTICS_LAB', kind='REG', name='Metamaterial Optics Laboratory', tech='TECH_NANOMORPHICS',
  adv=SCI, eff=[('CommerceChanges', commerce(0, 40, 0, 10))],
  flav=[('SCIENCE', 5), ('ESPIONAGE', 2)],
  summary='+40 research, +10 espionage',
  pedia="Metamaterials are built from structures smaller than the waves they act on, and so can bend those waves in "
        "ways no natural material does. Victor Veselago described materials with a negative index of refraction in "
        "1967; in 2006 John Pendry, David Schurig and David Smith showed how such materials could guide waves around an "
        "object, and within months a team at Duke University demonstrated a simple cloak for microwaves. Nanomorphics "
        "builds structures that can change their shape, and so their optical properties, at will. The laboratory "
        "designs flat lenses, steerable antennas and tunable filters for the habitat's communication and sensing, "
        "and its sharper sensors serve the city's watchers as well as its scientists.",
  strategy="Research and a little espionage from sharper sensors.",
  icon='A ring-shaped lattice of tiny copper resonators, light rays bending smoothly around a hidden centre. Copper, '
       'violet and black.')

# ---------------------------------------------------------------------------------------------- STELLAR (8)
B(key='HZ_ANTIPROTON_THERAPY_LAB', kind='REG', name='Antiproton Therapy Laboratory',
  tech='TECH_ANTIMATTER_PRODUCTION', adv=GRO, eff=[('CommerceChanges', commerce(0, 55))],
  flav=[('SCIENCE', 6), ('GROWTH', 1)],
  summary='+55 research',
  pedia="Antimatter already serves medicine: the positron emission tomography scanners of hospitals detect the "
        "annihilation of positrons released by a tracer in the body. Beams of particles are used against tumours, "
        "because they give up most of their energy where they stop. The ACE experiment at CERN fired "
        "antiprotons into living hamster cells held in gelatine and compared them with protons; in 2006 it reported "
        "that, for the same harm on the way in, antiprotons did about four times as much damage where they came to "
        "rest. Antimatter production makes beams of them plentiful for the first time. The laboratory studies their "
        "effect on cells and tissue, and how such a treatment could ever be made safe.",
  strategy="A plain research laboratory with a large output for its era.",
  icon='A thin violet beam entering a translucent block and ending in a small bright star of light. Violet, white and '
       'black.')

B(key='HZ_SUNSHADE_CRYOGENICS_LAB', kind='REG', name='Sunshade Cryogenics Laboratory',
  tech='TECH_HZ_PLANETARY_SUNSHADES', adv=SCI,
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 55))],
  flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='+55 research, +10 production',
  pedia="A shade in space makes cold without machinery: behind it, a body sees only the dark sky and radiates its "
        "heat away. The Planck satellite, launched on 14 May 2009 to map the faint afterglow of the Big Bang, kept "
        "its instruments in the shadow of its own shields and radiators and then cooled its detectors with a chain "
        "of refrigerators until, on 3 July 2009, they reached a tenth of a degree above absolute zero; the coldest of "
        "them worked until their helium ran out in January 2012. Planetary sunshades bring such shields to the scale "
        "of worlds, and a laboratory in their shadow starts its cooling far below room temperature. It studies "
        "superconductors, quantum devices and frozen samples at temperatures reached for almost no power.",
  strategy="Research and a little production from cold that costs nothing.",
  icon='A layered silver shield, bright on one side, deep blue frost on the other, a small laboratory pod in its '
       'shadow. Silver, white and deep blue.')

B(key='HZ_SOCIAL_SIMULATION_LAB', kind='REG', name='Social Simulation Laboratory', tech='TECH_CULTURAL_EVOLUTION',
  adv=CUL, eff=[('CommerceChanges', commerce(0, 45, 20)), ('PropertyManipulators', props([('EDUCATION', 15)]))],
  flav=[('SCIENCE', 4), ('CULTURE', 3)],
  summary='+45 research, +20 culture, +15 education a turn',
  pedia="Cultural evolution can be studied by experiment if the society is simulated. In 1971 Thomas Schelling showed "
        "with counters on a board that mild preferences of individuals could produce strongly separated "
        "neighbourhoods. In 1980 Robert Axelrod invited programs to play the repeated prisoner's dilemma against each "
        "other, and the simplest, Anatol Rapoport's tit for tat, won; in 1997 Axelrod modelled how cultures spread and "
        "why they stay distinct. Today models with millions of simulated people test policies before they are tried "
        "on real ones. The laboratory simulates the habitat's own society, trains its social scientists and publishes "
        "what it finds.",
  strategy="Research, culture and education - a laboratory that also teaches.",
  icon='A chessboard-like grid of small coloured counters slowly sorting itself into patches. Red, blue and ivory.')

B(key='HZ_ISOLATION_STUDIES_LAB', kind='REG', name='Isolation Studies Laboratory', tech='TECH_HZ_GENERATION_SHIPS',
  adv=GRO, eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 45))],
  flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+45 research, +2 happiness',
  pedia="A generation ship is an isolated crew that never goes home. The closest experiment so far was Mars-500: from "
        "June 2010 to November 2011 six men lived for 520 days in sealed modules in Moscow, through a simulated "
        "flight to Mars, a landing and the long return. They completed it, but several slept poorly and grew less "
        "active as the months went by, and one showed signs of depression for much of the time. Antarctic winter "
        "stations and long stays on the International Space Station tell similar stories. The laboratory studies how "
        "crews and whole societies cope with isolation, and advises the habitat on light, work, privacy and company.",
  strategy="Research and happiness for a habitat that lives far from everyone else.",
  icon='A single lit porthole in a dark hull, a figure inside looking out at a field of distant stars. Warm yellow, '
       'black and blue.')

B(key='HZ_LABORATORY_OF_NATIONS', kind='NW', name='Laboratory of Nations', tech='TECH_HZ_PERPETUAL_PEACE', adv=SCI,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_FREEFALL_INSTITUTES']))],
  eff=[('CommerceChanges', commerce(0, 120, 30)), ('CommerceModifiers', commerce(0, 5))],
  gp=(GS, 3), flav=[('SCIENCE', 7), ('CULTURE', 3)],
  summary='National Wonder: +120 research, +30 culture, +5 percent research, 3 Great Scientist points; needs '
          'Freefall Institutes',
  pedia="Science has served peace before. CERN was founded in 1954 by twelve European states, some of which had been "
        "at war with one another less than ten years earlier, to share physics too costly for any of them alone. "
        "SESAME, a synchrotron light source opened in Jordan in 2017, is run by members that include Cyprus, Egypt, "
        "Iran, Israel, Pakistan, Palestine and Turkey. The International Space Station has been crewed jointly by "
        "former rivals since 2000. Perpetual peace needs institutions where old enemies work side by side every day. "
        "A nation that hosts the Laboratory of Nations opens its greatest instruments to the scientists of every "
        "people of the system, and shares the honour of what they discover.",
  strategy="The largest research of the batch, culture and Great Scientists. Needs Freefall Institutes in the city; "
           "a National Wonder.",
  icon='A ring of many small different-coloured flags around a single bright accelerator ring. Gold, white and many '
       'colours.',
  splash='A long experimental hall in a great habitat, its walls hung with the banners of many peoples; scientists in '
         'varied dress work together along a gleaming beam line that curves away into the distance. Gold, white and '
         'rich mixed colours.')

B(key='HZ_ANALOGUE_GRAVITY_LAB', kind='REG', name='Analogue Gravity Laboratory',
  tech='TECH_SINGULARITY_STABILIZATION', adv=SCI, eff=[('CommerceChanges', commerce(0, 65))],
  gp=(GS, 2), flav=[('SCIENCE', 6)],
  summary='+65 research, 2 Great Scientist points',
  pedia="Black holes should glow faintly, Stephen Hawking showed in 1974, but the glow of any real black hole is far "
        "too weak to detect. In 1981 William Unruh pointed out that sound in a flowing fluid behaves like light near a "
        "black hole: where the flow is faster than sound, sound cannot travel back upstream. In 2016 and 2019 Jeff "
        "Steinhauer reported in Nature Physics and in Nature that such a sonic horizon in a Bose-Einstein condensate "
        "gave off the analogue of Hawking radiation. Singularity stabilization deals with the real thing. The "
        "laboratory builds analogue horizons in fluids, light and cold atoms to test the theories that the real thing "
        "relies on.",
  strategy="Research and Great Scientist points.",
  icon='A swirling funnel of pale fluid drawn like a whirlpool, faint sparks escaping from its rim. Blue, white and '
       'black.')

B(key='HZ_EXOTIC_ATOM_LAB', kind='REG', name='Exotic Atom Laboratory', tech='TECH_PICOTECHNOLOGY', adv=SCI,
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 70))],
  flav=[('SCIENCE', 6), ('PRODUCTION', 1)],
  summary='+70 research, +10 production',
  pedia="Replace an electron with a heavier particle and an atom shrinks. A muon is about 200 times heavier than an "
        "electron, so muonic hydrogen is about 200 times smaller and feels the size of its proton far more strongly. "
        "In 2010 Randolf Pohl and colleagues measured muonic hydrogen at the Paul Scherrer Institute and found the "
        "proton about four percent smaller than earlier measurements had shown, a puzzle that took a decade to settle. "
        "In 1956 the group of Luis Alvarez had seen muons catalyse the fusion of hydrogen nuclei in cold liquid "
        "hydrogen. Picotechnology works on this scale. The laboratory makes muonic, pionic and antiprotonic atoms and "
        "studies the nuclei inside them.",
  strategy="Research and a little production.",
  icon='A tiny atom drawn with a heavy orbiting particle hugging its nucleus, beside a normal atom many times '
       'larger. Gold, white and black.')

B(key='HZ_REVERSIBLE_COMPUTING_LAB', kind='REG', name='Reversible Computing Laboratory',
  tech='TECH_STELLAR_COMPUTING', adv=SCI,
  eff=[('CommerceChanges', commerce(0, 60)), ('CommerceModifiers', commerce(0, 3))],
  flav=[('SCIENCE', 7)],
  summary='+60 research, +3 percent research',
  pedia="In 1961 Rolf Landauer showed that erasing one bit of information must release a minimum amount of heat; in "
        "1973 Charles Bennett showed that a computation can in principle avoid erasure by being reversible, keeping "
        "enough information to run backwards. In 2012 Antoine Berut and colleagues reported in Nature that a single "
        "bead held in a laser trap gave off close to Landauer's limit of heat when its bit was erased. A computer that "
        "uses the whole output of the Sun is limited by how it gets rid of heat, and reversible logic is the main way "
        "to compute more for the same heat. The laboratory develops reversible circuits for the swarm's great "
        "computers.",
  strategy="Research and a small boost to all research in the city; build it last, where research is already high.",
  icon='A logic gate symbol with arrows running both ways through it, glowing cool blue with no trace of red heat. '
       'Blue, white and black.')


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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L_ = [('Type', t)]
    if e['kind'] == 'NW':
        L_.append(('iMaxPlayerInstances', 1))
    L_.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L_ += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
           ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] == 'NW':
        L_.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L_ += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L_ += e['gates']
    sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1)}[e['kind']]
    L_ += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
           ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 10000)]
    L_ += e['eff']
    if e['gp']:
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


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def by_x(e):
    return (int(SLOT_ROWS[e['tech']]['x']), int(SLOT_ROWS[e['tech']]['cost_col']))


def main():
    for e in SPEC:
        if e['tech'] not in SLOT_ROWS or 'BL' not in SLOT_ROWS[e['tech']]['slots'].split():
            sys.exit('%s: %s is not a BL slot technology' % (e['key'], e['tech']))
    gen = 'Generated by HorizonsDev/staging/BL/_work/gen_bl.py - do not edit by hand.'
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BL (round 9 "Firmament", Laboratories): experimental science for orbital '
           'cities - %d ordinary buildings and %d National Wonders. %s -->' % (n['REG'], n['NW'], gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BL, 'Modules', 'Horizons', 'Horizons_BL_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        for tag, v in ((k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])):
            txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BL, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BL_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; '
                                                                 'no text.')))
        if e['kind'] == 'NW':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' National Wonder splash; no readable text.')))
    write(os.path.join(BL, 'art_BL.tsv'), '\n'.join(art) + '\n')

    tab = ['# Batch BL - what the generator wrote (table)', '',
           '| Type | name | class | technology | era | cost_col | cost | effect |', '|---|---|---|---|---|---|---|---|']
    for e in sorted(SPEC, key=by_x):
        r = SLOT_ROWS[e['tech']]
        tab.append('| BUILDING_%s | %s | %s | %s | %s | %s | %d | %s |' % (
            e['key'], e['name'], e['kind'], e['tech'], r['era'], r['cost_col'], cost(e['tech'], e['kind']),
            e['summary']))
    write(os.path.join(HERE, 'table_bl.md'), '\n'.join(tab) + '\n')

    print('written: %d buildings (%d REG, %d NW), %d text entries, %d art rows' % (
        len(SPEC), n['REG'], n['NW'], 3 * len(SPEC), len(art) - 1))
    for e in sorted(SPEC, key=by_x):
        print('  %-3s %-36s %-36s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']),
                                             e['summary'][:80]))


if __name__ == '__main__':
    main()
