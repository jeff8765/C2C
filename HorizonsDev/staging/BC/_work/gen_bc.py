# -*- coding: ascii -*-
"""Generator for Horizons batch BC "Agora" (round 9 "Firmament"): arts, media, law, self-government, memory and
great people for orbital cities - 34 slot buildings (29 ordinary, 5 National Wonders).

    python gen_bc.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BC_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BC_CIV4GameText.xml
  art_BC.tsv, _work\\table_bc.md
Edit here and re-run; never hand-edit the generated files. notes_BC.md is written by hand.
Costs: the mod's cost table (content\\r8\\cost_levels_r8.tsv, rule_REG / rule_NW) at the technology's cost_col
from content\\r9\\SLOTS_R9.tsv (ROUND9_GUIDE 5).
"""
import csv, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BC))
SLOTS = os.path.join(HZ, 'content', 'r9', 'SLOTS_R9.tsv')
COSTS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')


def _tsv(path):
    return list(csv.DictReader(io.open(path, encoding='utf-8-sig'), delimiter='\t'))


SLOT_ROWS = dict((r['type'], r) for r in _tsv(SLOTS))
COST_ROWS = dict((r['cost_col'], r) for r in _tsv(COSTS))


def cost(tech, kind):
    return int(COST_ROWS[SLOT_ROWS[tech]['cost_col']]['rule_' + kind])


ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']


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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    """constant property sources per turn: (PROPERTY_X, amount)"""
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', n)]) for p, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


TOUR, EDU, CRIME = 'PROPERTY_TOURISM', 'PROPERTY_EDUCATION', 'PROPERTY_CRIME'
ARTIST, LAWYER, ENVOY = 'SPECIALIST_ARTIST', 'SPECIALIST_LAWYER', 'SPECIALIST_HZ_ENVOY'
GA, GS = 'UNIT_ARTIST', 'UNIT_GREAT_STATESMAN'

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; kind REG / NW; every building lists both orbital categories (guide 2).
# eff = effect tags in XML order; gp = (great person unit, points); stab = iRevIdxLocal (negative = more stable)
SPEC = []


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('gp', None)
    SPEC.append(k)


# ------------------------------------------------------------------ Nanotech (15 slots)
B(key='HZ_PROCESSION_CONCOURSE', kind='REG', name='Procession Concourse', tech='TECH_AUTOMATED_TRAFFIC',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 15)), ('PropertyManipulators', props([(TOUR, 10)]))],
  flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+15 culture, +2 happiness, +10 tourism',
  pedia="A festival needs a street that can be closed. In the early 1930s the samba schools of Rio de Janeiro began "
        "to compete in a yearly carnival parade, and in 1984 the city opened the Sambadrome, a parade avenue designed by "
        "Oscar Niemeyer, so that the procession no longer had to fight the traffic. In a habitat whose freight and "
        "passenger pods steer themselves, the traffic system can clear a whole ring road in minutes and route every pod "
        "around it. The procession concourse is that road on festival days: wide, lit, lined with stands, and given back "
        "to the people who walk it.",
  strategy="A festival road through the habitat: culture, happiness and visitors. Worth it early in a young habitat "
           "that needs content citizens.",
  icon='A wide curved ring road inside a habitat filled with a colourful parade of dancers and floats, empty transit '
       'pods parked along the side. Bright reds, golds and steel grey.')

B(key='HZ_CONNECTOME_GALLERY', kind='REG', name='Connectome Gallery', tech='TECH_HZ_CONNECTOMICS',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 10, 15)), ('SpecialistCounts', specialists([(ARTIST, 1)]))],
  gp=(GA, 2), flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+15 culture, +10 research, 1 Artist slot, Great Artist points',
  pedia="Santiago Ramon y Cajal, who shared the Nobel Prize in Physiology or Medicine of 1906 with Camillo Golgi, drew "
        "nerve cells by hand for decades, and his drawings are now shown in art museums as well as in textbooks. "
        "Connectomics turned his single cells into whole maps: the wiring of a small worm's nervous system, traced "
        "from electron micrographs and published in 1986, and by 2024 the whole brain of an adult fruit fly, about "
        "140,000 neurons. A connectome gallery shows such maps as art - forests of glowing fibres that a "
        "visitor can float through - and commissions artists to make new ones from the habitat's own laboratories.",
  strategy="Art made from the maps of the brain: culture, a little research, an Artist and Great Artists.",
  icon='A glowing tangle of branching nerve fibres drawn like a tree in blue and gold, framed as a gallery picture. '
       'Deep blue, gold and white.')

B(key='HZ_GENOME_RIGHTS_COURT', kind='REG', name='Genome Rights Court', tech='TECH_GENE_JURISPRUDENCE',
  adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(5, 0, 10, 10)), ('SpecialistCounts', specialists([(LAWYER, 1)])),
       ('PropertyManipulators', props([(CRIME, -15)]))],
  flav=[('CULTURE', 3), ('GROWTH', 3)],
  summary='+10 culture, +5 gold, +10 espionage, 1 Lawyer slot, -15 crime',
  pedia="In 1997 the General Conference of UNESCO adopted the Universal Declaration on the Human Genome and Human "
        "Rights, which calls the human genome, in a symbolic sense, the heritage of humanity and holds that everyone "
        "has a right to respect for their dignity and rights regardless of their genetic characteristics. In 2008 the United States passed the Genetic Information Nondiscrimination Act, "
        "which bars health insurers and employers from using genetic information against people. A habitat that reads "
        "the genome of every newborn needs a court to hear what follows: who may read it, who may change it, and what a "
        "person may refuse to know.",
  strategy="A court for genetic rights: less crime, a Lawyer slot and a little culture, gold and espionage.",
  icon='A judge\'s gavel resting on a twisted DNA double helix. Dark wood brown, ivory and teal.')

B(key='HZ_HOLOGRAM_ATELIER', kind='REG', name='Hologram Atelier', tech='TECH_HOLOGRAPHICS', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 0, 25)), ('SpecialistCounts', specialists([(ARTIST, 2)])),
       ('PropertyManipulators', props([(TOUR, 6)]))],
  flav=[('CULTURE', 5)],
  summary='+25 culture, 2 Artist slots, +6 tourism',
  pedia="Dennis Gabor invented holography in 1947 while trying to improve the electron microscope, and he received the "
        "Nobel Prize in Physics for it in 1971. Only the laser, first built in 1960, gave light pure enough for bright "
        "holograms, and artists took up the medium within a few years; a Museum of Holography opened in New York in "
        "1976. A hologram atelier is a workshop for that art: tables free of every vibration, lasers of every colour "
        "and light-field displays, where artists make works that change as the viewer moves around them - or, in free "
        "fall, drifts past them.",
  strategy="A workshop for holographic art: culture, two Artists and a few visitors.",
  icon='A sculpted head made of shimmering rainbow light hovering above a dark workbench with a small laser. '
       'Iridescent violet, green and black.')

B(key='HZ_REGISTRY_OF_KIN', kind='REG', name='Registry of Kin', tech='TECH_MAINSTREAM_CLONING', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(5, 0, 10, 10)),
       ('PropertyManipulators', props([(CRIME, -10)]))],
  flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='+10 culture, +5 gold, +10 espionage, +1 happiness, -10 crime',
  pedia="In 1538 Thomas Cromwell ordered every parish in England to keep a register of its baptisms, marriages and "
        "burials, and those books became the first lasting record of who was related to whom. Kinship has since grown "
        "harder to write down. Dolly the sheep, born in 1996, was cloned from a single adult cell, and donors, surrogates "
        "and frozen embryos can give a child several kinds of parent. A registry of kin records them all - genetic, "
        "bearing and raising - so that inheritance, care and citizenship follow the people who take responsibility, not "
        "only the genes.",
  strategy="Keeps the habitat's family records straight: a little culture, gold, espionage and "
           "happiness, and less crime.",
  icon='An open ledger with a branching family tree whose branches end in small identical figures. Parchment, sepia and '
       'blue.')

B(key='HZ_COMMONS_BROADCASTING_TRUST', kind='NW', name='Commons Broadcasting Trust', tech='TECH_MEDIA_HIVEMIND',
  adv='ADVISOR_CULTURE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_FB6_LIGHT_LAG_BROADCAST_RELAY']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 50, 15)), ('CommerceModifiers', commerce(0, 0, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_FB6_LIGHT_LAG_BROADCAST_RELAY', (0, 0, 5))])),
       ('PropertyManipulators', props([(TOUR, 15)]))],
  gp=(GA, 3), flav=[('CULTURE', 7), ('ESPIONAGE', 2)],
  summary='National Wonder: +50 culture, +15 espionage, +4 percent culture, +2 happiness, +15 tourism, Great Artist '
          'points; every Light-Lag Broadcast Relay you own +5 culture; needs a Light-Lag Broadcast Relay',
  pedia="Public-service broadcasting began as an argument about who should own the air. The British Broadcasting "
        "Corporation came into being under a Royal Charter on 1 January 1927, with John Reith as its first "
        "director-general, and it still sums up its purpose in three words credited to him: inform, educate and "
        "entertain. A charter of this kind sets a broadcaster at arm's "
        "length from the government and from advertisers alike. A commons broadcasting trust carries the idea into an "
        "age of feeds that tailor themselves to every viewer: one shared channel of news, drama and debate that every "
        "habitat of the nation receives, answerable to its charter rather than to attention.",
  strategy="The nation's public broadcaster: culture, espionage and happiness here, and every Light-Lag Broadcast Relay "
           "you own adds culture; a National Wonder that needs a Light-Lag Broadcast Relay in the city.",
  icon='A round broadcast dish on a habitat hull sending out concentric rings toward many small habitats. Silver, '
       'warm orange and navy.',
  splash='A large open studio inside a rotating habitat: presenters at a round table under soft lights, a curved window '
         'behind them showing other habitats hanging in space, each with a small glowing receiver. Warm orange, silver '
         'and deep navy.')

B(key='HZ_KINETIC_SCULPTURE_COURT', kind='REG', name='Kinetic Sculpture Court', tech='TECH_NANOROBOTICS',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 0, 20)),
       ('PropertyManipulators', props([(TOUR, 8)]))],
  flav=[('CULTURE', 4), ('PRODUCTION', 1)],
  summary='+20 culture, +5 production, +1 happiness, +8 tourism',
  pedia="Sculpture began to move in the twentieth century. Naum Gabo made his Kinetic Construction in 1919-20, a steel "
        "rod set vibrating by a motor until it looked like a standing wave, and in 1931 Marcel Duchamp gave the name "
        "mobiles to Alexander Calder's hanging sculptures. Nanorobots let the material itself move: swarms of tiny "
        "machines that hold a shape, flow, and settle into another. A habitat's kinetic sculpture court is a public "
        "square where such works change slowly through the day, in air that never pulls them down.",
  strategy="Living sculpture in a public square: culture, a little happiness and production, and visitors.",
  icon='A flowing silver sculpture made of countless tiny particles, half wave and half bird, above a round plaza. '
       'Silver, cyan and charcoal.')

B(key='HZ_HABITAT_PUBLIC_LIBRARY', kind='REG', name='Habitat Public Library', tech='TECH_INTERACTIVE_GLASS',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 10, 15)), ('PropertyManipulators', props([(EDU, 12)]))],
  flav=[('CULTURE', 3), ('SCIENCE', 3)],
  summary='+15 culture, +10 research, +12 education',
  pedia="The idea that anyone may walk in and read is younger than libraries. Between 1883 and 1929 the steel magnate "
        "Andrew Carnegie paid for 2,509 library buildings across the English-speaking world, on condition that the "
        "towns stock them and keep them free for all. A habitat public library has few shelves: its walls and tables "
        "are interactive glass, any page appears on any surface, and the librarians' work is to help people find, "
        "judge and borrow - books, tools, music and the knowledge of their neighbours.",
  strategy="A free library for every resident: culture, research and education.",
  icon='A reading room whose glass walls glow with floating pages, a few readers at round tables. Pale blue, white and '
       'warm wood.')

B(key='HZ_CITIZENS_JURY_HALL', kind='REG', name="Citizens' Jury Hall", tech='TECH_HZ_MACHINE_ETHICS',
  adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('iRevIdxLocal', -5), ('CommerceChanges', commerce(0, 0, 10)),
       ('PropertyManipulators', props([(CRIME, -10)]))],
  gp=(GS, 2), flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='+10 culture, +1 happiness, -10 crime, more stability, Great Statesman points',
  pedia="Who decides what a machine may do? In the early 1970s Peter Dienel in Germany began to bring citizens chosen "
        "at random together in planning cells to judge public projects, and from 2016 to 2018 Ireland's Citizens' "
        "Assembly of 99 randomly chosen members heard experts on abortion and other questions before the country voted. "
        "A citizens' jury on machines sits the same way: a few dozen residents drawn by lot hear the engineers and the "
        "critics, and their verdicts become the rules that the habitat's artificial minds must follow.",
  strategy="Residents drawn by lot set the rules for the habitat's machines: stability, a little happiness, less crime "
           "and Great Statesmen.",
  icon='A semicircle of ordinary people seated in a hall facing a small humanoid robot standing before them. Warm '
       'wood, cream and steel blue.')

B(key='HZ_ROBOT_REPERTORY_THEATRE', kind='REG', name='Robot Repertory Theatre', tech='TECH_HZ_ROBOT_LEAGUES',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 20)), ('SpecialistCounts', specialists([(ARTIST, 1)])),
       ('PropertyManipulators', props([(TOUR, 6)]))],
  flav=[('CULTURE', 4), ('GROWTH', 1)],
  summary='+20 culture, +2 happiness, 1 Artist slot, +6 tourism',
  pedia="The word robot was first heard on a stage. Karel Capek's play R.U.R. was given its first professional "
        "performance at the National Theatre in Prague on 25 January 1921, and on stage its artificial workers were "
        "played by human actors. A century later, robots built "
        "for leagues of football, dance and climbing had become nimble enough to act. A robot repertory theatre keeps "
        "a company of machine performers beside its human one, with its own playwrights, choreographers and "
        "technicians, and a programme that changes every few weeks, as the old repertory houses did.",
  strategy="A theatre company of robots and people: culture, happiness, an Artist and a few visitors.",
  icon='A humanoid robot actor bowing on a stage under a single spotlight, red curtains on either side. Red, gold and '
       'steel.')

B(key='HZ_GUARDIANS_CHAMBER', kind='REG', name="Guardians' Chamber", tech='TECH_HZ_SYNTHETIC_PERSONHOOD',
  adv='ADVISOR_GROWTH',
  eff=[('CommerceChanges', commerce(5, 0, 10, 10)), ('SpecialistCounts', specialists([(LAWYER, 1)])),
       ('PropertyManipulators', props([(CRIME, -15)]))],
  flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='+10 culture, +5 gold, +10 espionage, 1 Lawyer slot, -15 crime',
  pedia="In 1972 the law professor Christopher Stone asked in an essay, Should Trees Have Standing?, whether things that "
        "cannot speak could still hold rights if someone were appointed to speak for them. New Zealand answered for one "
        "river: the Te Awa Tupua Act of 2017 made the Whanganui River a legal person, spoken for by two guardians, one "
        "from the Crown and one from the river's iwi. A guardians' chamber does the same for the habitat's new persons - young "
        "synthetic minds and others not yet able to argue their own case - and stands beside them in every court.",
  strategy="Speaks in court for those who cannot yet speak for themselves: less crime, a Lawyer slot "
           "and a little culture, gold and espionage.",
  icon='Two raised open hands, one human and one of polished metal, holding up a set of scales together. Bronze, '
       'silver and deep green.')

B(key='HZ_STRAND_LIBRARY', kind='REG', name='Strand Library', tech='TECH_DNA_COMPUTING', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 5, 20)), ('CommerceModifiers', commerce(0, 0, 3)),
       ('PropertyManipulators', props([(EDU, 8)]))],
  flav=[('CULTURE', 4), ('SCIENCE', 1)],
  summary='+20 culture, +5 research, +3 percent culture, +8 education',
  pedia="DNA is the densest store of writing known. In 2012 researchers at Harvard wrote the draft of a whole book into "
        "synthetic DNA, and in 2013 a team at the European Bioinformatics Institute stored all 154 of Shakespeare's "
        "sonnets, a photograph and part of a speech by Martin Luther King in the same way. Kept cold and dry, such "
        "strands can last for thousands of years. A strand library holds the habitat's literature, music and films in "
        "vials no bigger than a thumb, and its readers turn them back into pages on demand.",
  strategy="A whole literature in a rack of small vials: culture, a little research and education.",
  icon='A rack of small glass vials, each holding a faint glowing helix, in front of an open book. Amber, white and '
       'teal.')

B(key='HZ_PETITION_COMMONS', kind='REG', name='Petition Commons', tech='TECH_CYBERSOCIAL_INTEGRATION',
  adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 2), ('iRevIdxLocal', -5), ('CommerceChanges', commerce(15, 0, 10))],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+10 culture, +15 gold, +2 happiness, more stability',
  pedia="The right to petition is old. The English Bill of Rights of 1689 declared it the right of subjects to petition "
        "the king, and the First Amendment to the United States Constitution, ratified in 1791, protects petitions to "
        "the government for a redress of grievances. From 2011 the British Parliament promised to consider a debate on "
        "any online petition that 100,000 people had signed. A petition commons joins that right to the habitat's "
        "networks: any resident may start one, every signature is checked, and enough of them put the matter before "
        "the council.",
  strategy="Any resident can bring a matter before the council: happiness, stability and a little gold and culture.",
  icon='A long scroll covered in signatures unrolling from a glowing screen into a council chamber. Parchment, blue and '
       'gold.')

B(key='HZ_ORAL_HISTORY_STUDIO', kind='REG', name='Oral History Studio', tech='TECH_PERSONAL_ROBOTS',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 25)), ('PropertyManipulators', props([(EDU, 5)]))],
  flav=[('CULTURE', 4)],
  summary='+25 culture, +1 happiness, +5 education',
  pedia="Between 1936 and 1938 interviewers of the Federal Writers' Project in the United States wrote down the memories "
        "of more than 2,300 men and women who had been born into slavery, and the Library of Congress keeps them still. "
        "Such work needs patient listeners, and there are never enough. Personal robots are patient: they sit with the "
        "old and the newly arrived, ask, record and transcribe. In the oral history studio human editors turn those "
        "hours into the habitat's memory of itself, told in its own voices.",
  strategy="Records the life stories of the habitat's people: culture, a little happiness and "
           "education.",
  icon='An old woman talking beside a small round companion robot with a glowing microphone light. Warm brown, cream '
       'and soft green.')

B(key='HZ_ARCHIVE_OF_THE_HULLS', kind='NW', name='Archive of the Hulls', tech='TECH_HZ_DEEP_TIME_ARCHIVES',
  adv='ADVISOR_CULTURE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ORBITAL_MEMORY_VAULT']))],
  eff=[('CommerceChanges', commerce(0, 20, 50)), ('CommerceModifiers', commerce(0, 0, 4)),
       ('PropertyManipulators', props([(EDU, 20)]))],
  gp=(GS, 3), flav=[('CULTURE', 6), ('SCIENCE', 2)],
  summary='National Wonder: +50 culture, +20 research, +4 percent culture, +20 education, Great Statesman points; '
          'needs an Orbital Memory Vault',
  pedia="A nation keeps its own papers. Revolutionary France created its Archives nationales in 1790, and in 1838 "
        "Britain's Public Record Office Act gathered the scattered records of its courts and ministries into one "
        "keeping. The Archive of the Hulls does this for a people that lives in many habitats: charters, censuses, "
        "court rolls, ship logs and letters from every hull, copied into media meant to last for thousands of years and "
        "kept in several places at once, so that no single breach or fire can take a nation's memory.",
  strategy="The nation's archive: culture, research, education and Great Statesmen; a National "
           "Wonder that needs an Orbital Memory Vault in the city.",
  icon='A tall cylindrical vault of stacked glass discs, each etched with fine writing, under a small habitat emblem. '
       'Clear glass, gold and slate.',
  splash='A long, quiet hall inside a habitat cylinder lined floor to ceiling with glowing glass record plates; '
         'archivists in light coats move along ladders, and through a far window other habitats glint in the dark. '
         'Gold, slate and soft white.')

# ------------------------------------------------------------------ Transhuman (11 slots)
B(key='HZ_LEGISLATIVE_DRAFTING_OFFICE', kind='REG', name='Legislative Drafting Office',
  tech='TECH_BINARY_LEGISLATION', adv='ADVISOR_ECONOMY',
  eff=[('iMaintenanceModifier', -5), ('CommerceChanges', commerce(15, 0, 10, 10)),
       ('SpecialistCounts', specialists([(LAWYER, 1)]))],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='-5 percent maintenance, +15 gold, +10 culture, +10 espionage, 1 Lawyer slot',
  pedia="Britain has employed professional drafters for its statutes since the Office of the Parliamentary Counsel "
        "was set up in 1869, because laws written loosely are argued over for generations. When law is also software, "
        "the drafting must be exact twice over. In 2021 a team at the French research institute Inria published "
        "Catala, a programming language in which tax law can be written so that a computer applies it exactly as the "
        "text reads. A legislative drafting office writes each new rule in plain words and in code at once, and tests "
        "the two against each other before any vote.",
  strategy="Laws written once in words and once in code: lower maintenance, gold, a little espionage and a "
           "Lawyer slot.",
  icon='A page of legal text on the left turning into lines of program code on the right, a quill pen between them. '
       'Ivory, black and green.')

B(key='HZ_COLOUR_ORGAN_HALL', kind='REG', name='Colour Organ Hall', tech='TECH_SYNTHETIC_SYNESTHESIA',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 35)), ('SpecialistCounts', specialists([(ARTIST, 2)])),
       ('PropertyManipulators', props([(TOUR, 10)]))],
  gp=(GA, 2), flav=[('CULTURE', 5)],
  summary='+35 culture, +2 happiness, 2 Artist slots, +10 tourism, Great Artist points',
  pedia="Musicians dreamed of playing light long before machines could. In 1725 the Jesuit Louis-Bertrand Castel "
        "proposed an ocular harpsichord whose keys would show coloured light instead of sounding strings, and Alexander Scriabin wrote a part "
        "for a keyboard of light into Prometheus: The Poem of Fire, finished in 1910; it was first played with lights "
        "in New York in 1915. A colour organ hall is a concert hall for synthetic synesthesia: its orchestra plays "
        "sound, light and touch together, and in low gravity the audience floats inside the music.",
  strategy="An orchestra of sound and light: much culture, happiness, two Artists and Great Artists.",
  icon='Organ pipes that release bands of coloured light instead of sound into a dark concert hall. Violet, gold and '
       'emerald on black.')

B(key='HZ_IMMERSION_PLAYHOUSE', kind='REG', name='Immersion Playhouse', tech='TECH_SIMULATED_REALITY',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 30)), ('SpecialistCounts', specialists([(ARTIST, 1)])),
       ('PropertyManipulators', props([(TOUR, 10)]))],
  flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+30 culture, +3 happiness, 1 Artist slot, +10 tourism',
  pedia="In 1787 Robert Barker patented the panorama, a painting that wrapped all the way around its viewers, and "
        "London crowded into his rotunda in Leicester Square to stand inside a landscape. In 1962 Morton Heilig "
        "patented the Sensorama, a booth that added stereo film, a moving seat, wind and smells. An immersion playhouse "
        "goes the rest of the way: its audience walks inside a simulated world while actors, some human and some not, "
        "play the story around them. No two performances are the same, and the best are remembered as long as any "
        "play.",
  strategy="Theatre the audience walks into: culture, a good deal of happiness, an Artist and visitors.",
  icon='A theatre-goer stepping through a glowing doorway into a painted forest that wraps all around. Deep green, '
       'gold and violet.')

B(key='HZ_LIBRARY_OF_IDEAL_COMMONWEALTHS', kind='REG', name='Library of Ideal Commonwealths',
  tech='TECH_UTOPIA_DESTINY', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 15, 25)), ('PropertyManipulators', props([(EDU, 12)]))],
  flav=[('CULTURE', 3), ('SCIENCE', 2), ('GROWTH', 1)],
  summary='+25 culture, +15 research, +12 education',
  pedia="In the nineteenth century the English scholar Henry Morley edited Ideal Commonwealths, a single volume that "
        "gathered Thomas More's Utopia of 1516, Francis Bacon's New Atlantis and Tommaso Campanella's City of the Sun. A habitat is a "
        "commonwealth designed on purpose, and its citizens study what earlier designers hoped for and where they "
        "went wrong. The library collects every plan for a better society, from Plato's Republic to the charters of "
        "the first habitats, and holds seminars where they are argued over by anyone who comes.",
  strategy="Every plan ever made for a better society, open to all: culture, research and "
           "education.",
  icon='An open old book whose pages rise into the outline of a small ideal city on an island. Parchment, gold and sea '
       'blue.')

B(key='HZ_TRANSLATION_COMMONS', kind='REG', name='Translation Commons', tech='TECH_BINARY_SEMIOTICS',
  adv='ADVISOR_CULTURE',
  eff=[('iEspionageDefense', 3), ('CommerceChanges', commerce(10, 0, 20, 15)),
       ('SpecialistCounts', specialists([(ENVOY, 1)]))],
  flav=[('CULTURE', 3), ('ESPIONAGE', 2), ('GOLD', 1)],
  summary='+20 culture, +15 espionage, +10 gold, +3 percent espionage defence, 1 Envoy slot',
  pedia="At the Nuremberg trials of 1945 and 1946, interpreters speaking into microphones carried every word into "
        "English, French, Russian and German at once, and simultaneous interpretation became a profession. On 7 "
        "January 1954 a computer translated more than sixty Russian sentences into English, and its makers expected "
        "machine translation to be solved within three to five years; it proved far harder. A translation "
        "commons serves a habitat where hundreds of languages meet: machines carry everyday speech, and human "
        "translators handle law, poetry and the words the machines still get wrong.",
  strategy="Carries every language of the habitat into every other: culture, espionage, gold, a little espionage "
           "defence and an Envoy.",
  icon='Two speech bubbles in different scripts joined by a glowing bridge of symbols. Teal, white and amber.')

B(key='HZ_HABITAT_CENSUS_BUREAU', kind='REG', name='Habitat Census Bureau', tech='TECH_SMART_DUST',
  adv='ADVISOR_ECONOMY',
  eff=[('iMaintenanceModifier', -5), ('CommerceChanges', commerce(15, 0, 0, 20))],
  flav=[('GOLD', 3), ('ESPIONAGE', 2)],
  summary='-5 percent maintenance, +15 gold, +20 espionage',
  pedia="The United States has counted its people every ten years since 1790, and for the census of 1890 Herman "
        "Hollerith's punched-card machines did in months what had taken clerks years. Smart dust, sensors the size of "
        "grains, can count far more: air, water, traffic and every door that opens. A habitat census bureau decides "
        "what may be counted and what may not, publishes its tables to every citizen, and keeps the raw data locked "
        "away, so that the habitat can know itself without anyone being watched.",
  strategy="Counts the habitat without watching anyone: lower maintenance, gold and espionage.",
  icon='A cloud of tiny glittering specks forming a bar chart above a habitat ring. Silver, blue and white.')

B(key='HZ_PARTICIPATORY_BUDGET_COUNCIL', kind='REG', name='Participatory Budget Council',
  tech='TECH_SOCIAL_CALCULUS', adv='ADVISOR_ECONOMY',
  eff=[('iHappiness', 2), ('iRevIdxLocal', -5), ('CommerceChanges', commerce(20, 0, 10))],
  flav=[('GOLD', 3), ('GROWTH', 3)],
  summary='+20 gold, +10 culture, +2 happiness, more stability',
  pedia="In 1989 the city of Porto Alegre in Brazil began to let its residents decide, in open neighbourhood "
        "assemblies, how part of the city's investment budget would be spent, and participatory budgeting spread from "
        "there to cities on every continent. Social calculus lets a habitat model what each choice would cost and "
        "change before anyone votes. The participatory budget council puts those models before the residents every "
        "year, and they vote on what the habitat will build, mend and fund.",
  strategy="Residents vote on the habitat's spending: gold, happiness, culture and steadier citizens.",
  icon='Many raised hands holding coloured voting cards above a round table with a glowing budget chart. Orange, blue '
       'and cream.')

B(key='HZ_GREAT_LEXICON', kind='NW', name='The Great Lexicon', tech='TECH_HZ_DEEP_TIME_SEMIOTICS',
  adv='ADVISOR_CULTURE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PLAQUE_ENGRAVERS']))],
  eff=[('CommerceChanges', commerce(0, 30, 70)), ('CommerceModifiers', commerce(0, 0, 5)),
       ('PropertyManipulators', props([(EDU, 20)]))],
  gp=(GA, 3), flav=[('CULTURE', 7), ('SCIENCE', 2)],
  summary="National Wonder: +70 culture, +30 research, +5 percent culture, +20 education, Great Artist points; needs "
          "Plaque Engravers' Works",
  pedia="Words change their meaning faster than stone wears away. When the Philological Society of London resolved in "
        "January 1858 to make a new dictionary of English that would trace every word through its history, nobody guessed that "
        "the Oxford English Dictionary would not be finished until 1928. The Great Lexicon is that work for all human "
        "languages at once: every word with its sounds, its senses and its history, cross-referenced so that a reader "
        "thousands of years from now, knowing only one language, can climb back to all the others.",
  strategy="The dictionary of every human language: much culture, research, education and Great Artists; a National "
           "Wonder that needs Plaque Engravers' Works in the city.",
  icon='A massive open book whose pages fan out into many scripts and alphabets drifting upward like leaves. Ivory, '
       'black and gold.',
  splash='A vast spherical reading hall in free fall, its inner surface lined with shelves of glowing volumes; '
         'lexicographers float among drifting pages of many scripts, joining them with fine threads of light. Ivory, '
         'gold and deep blue.')

B(key='HZ_EPIDEMIC_MEMORIAL', kind='REG', name='Epidemic Memorial', tech='TECH_APOCALYPTIC_PATHOGENS',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('iHealth', 1), ('CommerceChanges', commerce(0, 0, 25)),
       ('PropertyManipulators', props([(TOUR, 5)]))],
  flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+25 culture, +2 happiness, +1 health, +5 tourism',
  pedia="The dead of an epidemic are often remembered by the people who loved them before any state remembers them. On "
        "11 October 1987 a quilt of 1,920 panels, each sewn for someone who had died of AIDS, was laid out on the "
        "National Mall in Washington. In March 2021 bereaved families and volunteers began painting red hearts along a "
        "wall on the bank of the Thames opposite Parliament, one for every person in the United Kingdom who had died with COVID-19. "
        "A habitat that has learned to fear natural and engineered disease alike keeps such a memorial too: a quiet "
        "place in the hull bearing the names of those lost to every epidemic, where the habitat remembers why its "
        "quarantine rules exist.",
  strategy="A memorial to the dead of every epidemic: culture, happiness and a little health.",
  icon='A long curved wall covered in small painted red hearts and handwritten names, a single lit lamp at its foot. '
       'Red, pale stone and dark blue.')

B(key='HZ_MYTHOGRAPHERS_HALL', kind='REG', name="Mythographers' Hall", tech='TECH_MYTHOLOGICAL_BESTIARY',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 0, 35)), ('SpecialistCounts', specialists([(ARTIST, 1)])),
       ('PropertyManipulators', props([(TOUR, 8)]))],
  gp=(GA, 2), flav=[('CULTURE', 5)],
  summary='+35 culture, 1 Artist slot, +8 tourism, Great Artist points',
  pedia="The beasts of myth survive because someone wrote them down. The Physiologus, a Greek book of animals real and "
        "imagined, written in Alexandria in the early centuries AD, was copied for a thousand years into the bestiaries "
        "of medieval Europe, and in 1835 Elias Lonnrot published the Kalevala from songs he had gathered in Finland and "
        "Karelia. A mythographers' hall gathers the myths of every people of Earth, retells them for children born in "
        "space, and gives the habitat's own new stories - of the hull, the dark and the long voyage - a place among "
        "them.",
  strategy="Keeps and retells the myths of every people: much culture, an Artist, visitors and Great Artists.",
  icon='A medieval-style illuminated page showing a winged beast curling around a small habitat ring. Red, gold and '
       'deep blue.')

B(key='HZ_EQUAL_STANDING_COMMISSION', kind='REG', name='Equal Standing Commission', tech='TECH_TRANSHUMANISM',
  adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 15, 10)),
       ('PropertyManipulators', props([(CRIME, -15)]))],
  flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='+15 culture, +10 espionage, +2 happiness, -15 crime',
  pedia="The first article of the Universal Declaration of Human Rights, adopted on 10 December 1948, says that all "
        "human beings are born free and equal in dignity and rights. In an essay of 1957 the biologist Julian Huxley "
        "wrote of transhumanism, the hope that humanity could go beyond itself through science. When some residents carry extra "
        "senses, longer lives or faster minds and others choose none of them, the two ideas pull against each other. "
        "The equal standing commission hears complaints from both sides and keeps the augmented and the unaugmented "
        "equal before the habitat's law.",
  strategy="Keeps augmented and unaugmented citizens equal before the law: happiness, less crime and a "
           "little culture and espionage.",
  icon='A balanced scale holding a plain human figure on one side and a glowing augmented figure on the other. Bronze, '
       'white and cyan.')

# ------------------------------------------------------------------ Stellar (8 slots)
B(key='HZ_CHAMBER_OF_LOTS', kind='REG', name='Chamber of Lots', tech='TECH_HZ_WEIGHTED_REPRESENTATION',
  adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 2), ('iRevIdxLocal', -5), ('CommerceChanges', commerce(15, 0, 25))],
  gp=(GS, 2), flav=[('GROWTH', 3), ('CULTURE', 3)],
  summary='+25 culture, +15 gold, +2 happiness, more stability, Great Statesman points',
  pedia="Athens filled its Council of Five Hundred and most of its offices by lot, using a slotted stone allotment "
        "machine, the kleroterion, of which pieces survive in the Agora. From 1268 Venice mixed lot and vote in a long "
        "chain of rounds to elect its doge, so that no faction could fix the result. A chamber of lots is the "
        "habitat's answer to the problem of weighting: beside its elected delegates sits a second chamber drawn at "
        "random from every hull in proportion to its people, and renewed every year.",
  strategy="A second chamber chosen by lot: stability, happiness, culture, gold and Great Statesmen.",
  icon='A carved stone slab full of small slots with coloured tokens, a hand dropping one more in. Marble white, '
       'bronze and blue.')

B(key='HZ_BLUE_MARBLE_GALLERY', kind='REG', name='Blue Marble Gallery', tech='TECH_HZ_ASTROETHICS',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 50)), ('SpecialistCounts', specialists([(ARTIST, 2)])),
       ('PropertyManipulators', props([(TOUR, 15)]))],
  flav=[('CULTURE', 5)],
  summary='+50 culture, +2 happiness, 2 Artist slots, +15 tourism',
  pedia="On 7 December 1972 the crew of Apollo 17 photographed the whole sunlit Earth, the picture known as the Blue "
        "Marble, and on 14 February 1990 Voyager 1, about six billion kilometres away, turned its camera back and caught "
        "the Earth as a single pale dot. Such pictures changed how people thought of their planet. A habitat far from "
        "Earth keeps a gallery of them, the old photographs and the new views its own instruments take, so that people "
        "born in space can see the world that the rules of astroethics were first written to protect.",
  strategy="Pictures of the home world for people who never saw it: much culture, happiness, two Artists and "
           "visitors.",
  icon='A framed photograph of the full blue and white Earth hanging on a dark gallery wall, a tiny pale dot in a '
       'second frame beside it. Blue, white and black.')

B(key='HZ_HIGH_COURT_OF_THE_HABITATS', kind='NW', name='High Court of the Habitats',
  tech='TECH_HZ_INTERPLANETARY_FEDERALISM', adv='ADVISOR_GROWTH',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_HABITAT_ASSEMBLY_HALL']))],
  eff=[('iRevIdxLocal', -10), ('CommerceChanges', commerce(60, 0, 60)),
       ('SpecialistCounts', specialists([(LAWYER, 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FEDERAL_DELEGATION', (0, 0, 5))])),
       ('PropertyManipulators', props([(CRIME, -30)]))],
  gp=(GS, 4), flav=[('GROWTH', 5), ('CULTURE', 4)],
  summary='National Wonder: +60 culture, +60 gold, 2 Lawyer slots, -30 crime, more '
          'stability, Great Statesman points; every Federal Delegation you own +5 culture; needs a Habitat Council '
          'Hall',
  pedia="A federation needs a court to say where the powers of its members end and those of the union begin. The "
        "Judiciary Act of 1789 organised the Supreme Court of the United States, and in Marbury v. Madison in 1803 the "
        "court claimed the power to set aside laws that broke the Constitution. The High Court of Australia first sat in "
        "1903, two years after the colonies federated. The High Court of the Habitats hears disputes between the "
        "habitats and the federation, and its judges sit in several places at once, so that light-lag never keeps a "
        "party from its hearing.",
  strategy="The nation's federal court: culture, gold, Lawyers, much less crime and steadier "
           "citizens, and every Federal Delegation adds culture. A National Wonder that needs a Habitat Council Hall in "
           "the city.",
  icon='A columned courthouse front set on a ring of small habitats, scales above its door. White marble, gold and '
       'navy.',
  splash='A great circular courtroom inside a habitat, judges in dark robes seated on a raised arc; on screens around '
         'the walls, parties from distant habitats wait to speak, their images slightly delayed. White marble, gold and '
         'deep navy.')

B(key='HZ_SEEDSHIP_INHERITANCE_LIBRARY', kind='REG', name='Seedship Inheritance Library',
  tech='TECH_HZ_EMBRYO_COLONIZATION', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 20, 40)), ('PropertyManipulators', props([(EDU, 15)]))],
  flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+40 culture, +20 research, +15 education',
  pedia="In 1658 Johann Amos Comenius published Orbis Sensualium Pictus in Nuremberg, a picture book that taught "
        "children the names of everything in their world, and schools used it for generations. Children grown from "
        "embryos far from Earth will need such a book more than any child before them: nobody aboard will remember the "
        "world their ancestors came from. The inheritance library composes what a seedship carries - primers, songs, "
        "stories, laws and the languages of the parent peoples - and sends a copy with every ship that sails.",
  strategy="Composes the culture a seedship carries to its unborn crew: much culture, research and education.",
  icon='A small illustrated children\'s primer open beside a frosted embryo capsule. Warm cream, pale blue and gold.')

B(key='HZ_KEEPERS_OF_THE_CALENDAR', kind='NW', name='Keepers of the Calendar',
  tech='TECH_HZ_MILLENNIAL_INSTITUTIONS', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 4), ('CommerceChanges', commerce(0, 0, 95)),
       ('CommerceModifiers', commerce(0, 0, 5)), ('PropertyManipulators', props([(TOUR, 20)]))],
  flav=[('CULTURE', 7), ('GROWTH', 2)],
  summary='National Wonder: +95 culture, +5 percent culture, +4 happiness, +20 tourism',
  pedia="A calendar is among the longest-lived institutions people have. Julius Caesar's reform took effect in 45 BC, "
        "and when Pope Gregory XIII corrected its drift in 1582, ten days were dropped, so that 4 October was followed "
        "by 15 October. Habitats have no seasons of their own: their days, years and festivals are whatever they agree "
        "to keep. The Keepers of the Calendar hold that agreement for the whole nation - the reckoning of days across "
        "light-lag, the festival year and the long count of anniversaries - and change it only with a millennium in "
        "mind.",
  strategy="Keeps the nation's days and festivals: much culture, happiness and visitors. A National "
           "Wonder.",
  icon='A great ring-shaped calendar dial marked with festival symbols around a small Sun. Gold, bronze and midnight '
       'blue.',
  splash='A festival night inside a huge rotating habitat: crowds in the curving streets under a sky-wide calendar '
         'ring of light whose marker clicks over to a new year, keepers in long coats watching from a high gallery. '
         'Gold, warm red and midnight blue.')

B(key='HZ_HALL_OF_LOST_WORKS', kind='REG', name='Hall of Lost Works',
  tech='TECH_HZ_ANCESTRAL_RECONSTRUCTION', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 50)), ('PropertyManipulators', props([(TOUR, 12)]))],
  flav=[('CULTURE', 5)],
  summary='+50 culture, +1 happiness, +12 tourism',
  pedia="In October 1941 German soldiers took apart the Amber Room of the Catherine Palace near Saint Petersburg and "
        "carried it to Konigsberg, and after the war it was never found. In 1979 the Soviet government decided to "
        "rebuild it from photographs and surviving pieces; the work took 24 years, and the new room was opened in 2003. "
        "The methods that reconstruct the ancestors themselves - their genes, faces and voices - can also rebuild what "
        "they made. The hall of lost works shows such reconstructions: burned libraries, broken statues and vanished "
        "rooms, each labelled with what is known and what is guessed.",
  strategy="Lost art of every age rebuilt for the habitat: much culture, visitors and a little happiness.",
  icon='An ornate golden-amber wall panel half rebuilt, its missing pieces outlined in thin lines of light. Amber, '
       'gold and black.')

B(key='HZ_GEROUSIA', kind='REG', name='Gerousia', tech='TECH_GERONTOCRACY', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('iMaintenanceModifier', -5), ('CommerceChanges', commerce(30, 0, 20))],
  gp=(GS, 2), flav=[('GROWTH', 3), ('GOLD', 2), ('CULTURE', 2)],
  summary='+20 culture, +30 gold, -5 percent maintenance, +1 happiness, Great Statesman points',
  pedia="Sparta was guided by its Gerousia, a council of twenty-eight men over sixty, chosen for life by the shouts of "
        "the assembly, who sat with the two kings, prepared the business of the assembly and judged the gravest cases. "
        "Habitats whose citizens live for centuries face the old question again: how much weight the long memory of "
        "the old should carry against the young. A habitat gerousia is a chamber of the eldest residents that reviews "
        "every law for its effect a century on, and may send it back once for a second vote.",
  strategy="A council of the eldest that looks a century ahead: culture, gold, slightly lower maintenance and "
           "Great Statesmen.",
  icon='A semicircle of white-haired elders in simple robes seated on stone benches under a habitat\'s curved sky. '
       'Stone grey, white and gold.')

B(key='HZ_MUSEUM_OF_THE_HUMAN_FORM', kind='REG', name='Museum of the Human Form', tech='TECH_POSTHUMANISM',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 60)), ('SpecialistCounts', specialists([(ARTIST, 1)])),
       ('PropertyManipulators', props([(TOUR, 15)]))],
  flav=[('CULTURE', 5)],
  summary='+60 culture, +2 happiness, 1 Artist slot, +15 tourism',
  pedia="In the fifth century BC the sculptor Polykleitos wrote a Canon of ideal proportions for the human body and made "
        "a statue, the Spear-Bearer, to show it, and around 1490 Leonardo da Vinci drew his Vitruvian Man inside a "
        "circle and a square. When people can choose new bodies, the old one becomes a heritage. The museum of the "
        "human form keeps that body as it was for some three hundred thousand years - casts, scans, anatomies and art "
        "- so that posthumans remember the shape they came from.",
  strategy="Keeps the old human body as a heritage: much culture, happiness, an Artist and visitors.",
  icon='A classical marble statue of a standing human figure inside a circle and a square drawn in light. Marble '
       'white, gold and charcoal.')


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
           ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]),
           ('iHurryCostModifier', 10000)]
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
    return out


def main():
    bad = [e['key'] for e in SPEC if e['tech'] not in SLOT_ROWS]
    if bad:
        sys.exit('technology not in SLOTS_R9.tsv: %s' % bad)
    gen = 'Generated by HorizonsDev/staging/BC/_work/gen_bc.py - do not edit by hand.'
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BC (round 9 "Firmament", "Agora"): arts, media, law, self-government, memory and '
           'great people for orbital cities - %d ordinary buildings and %d National Wonders. %s -->' % (n['REG'], n['NW'],
                                                                                                      gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BC, 'Modules', 'Horizons', 'Horizons_BC_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BC_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; '
                                                                 'no text.')))
        if e['kind'] == 'NW':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' National Wonder splash; no readable text.')))
    write(os.path.join(BC, 'art_BC.tsv'), '\n'.join(art) + '\n')

    tab = ['# Batch BC - what the generator wrote (table)', '',
           '| Type | name | class | technology | era | cost | effect |', '|---|---|---|---|---|---|---|']
    for e in SPEC:
        tab.append('| BUILDING_%s | %s | %s | %s | %s | %d | %s |' % (e['key'], e['name'], e['kind'], e['tech'],
                                                                   SLOT_ROWS[e['tech']]['era'], building_cost(e),
                                                                   e['summary']))
    write(os.path.join(HERE, 'table_bc.md'), '\n'.join(tab) + '\n')
    print('written: %d buildings (%d REG, %d NW), %d text entries, %d art rows' % (
        len(SPEC), n['REG'], n['NW'], len(text_entries()), len(art) - 1))


if __name__ == '__main__':
    main()
