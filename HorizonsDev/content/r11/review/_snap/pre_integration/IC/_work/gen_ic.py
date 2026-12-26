# -*- coding: ascii -*-
"""Generator for Horizons batch IC (round 11 "Grandeur"): the new civic category Doctrine and its 11 civics.

    python gen_ic.py        (from anywhere; reads content\\r11\\TECH_PLAN_R11.tsv and weave\\grid_after.tsv at generation time)

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_IC_CIV4CivicOptionInfos.xml     the option CIVICOPTION_HZ_DOCTRINE
    ..\\Modules\\Horizons\\Horizons_IC_CIV4CivicInfos.xml           11 civics (the default, Customary War, first; then by column)
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_IC_CIV4GameText.xml
    ..\\art_IC.tsv                                                 11 icon requests
    table_IC.txt, techs_used_IC.tsv (here)                        the short table for the notes; the technology each civic got
Edit here, re-run, then run verify_ic.py and compare_ic.py. Never hand-edit the generated files.

Shape: staging\\VP (round 8's new category Purpose) - option file, tech-less default, tag order. Numbers:
content\\r11\\civics\\CIVICS_PLAN_R11.tsv (batch IC) with the changes listed in notes_IC.md section 2 (whitelist: the
plan's iDomesticGreatGeneralRateModifier is NOT on the binding whitelist of ENGINE_FACTS_R7_CIVIC (a); USE_DGG = False
folds half of it into iGreatGeneralRateModifier, rounded to the 5-step ladder; USE_DGG = True restores the plan's split).

How an entry is written
    key       <NAME> of CIVIC_HZ_<NAME>
    era       the plan's era (the verifier checks it against the technology actually used)
    tech      the plan's technology; fallback = the live technology used while TECH_PLAN_R11.tsv does not hold it
              (tech None = the default: no upkeep, no anarchy, NO effect tag)
    upkeep    LOW / MEDIUM / HIGH / EXTREME;  anarchy  iAnarchyLength (1 for every Doctrine civic, DECISIONS_R11 6.2)
    gg        (iGreatGeneralRateModifier with USE_DGG False, plan's iGreatGeneralRateModifier, plan's iDomesticGreatGeneralRateModifier)
    ai        iAIWeight (per city; 0 = no tag)
    eff       ordered (tag, value) list: int for scalar tags; (g, r, c, e) CommerceModifiers;
              [(TYPE, n), ...] UnitCombatProductionModifiers / BuildingProductionModifiers
    flav      AI flavours (FLAVOR_ omitted)
    pedia, strategy, icon=(subject, brief)
Every unit combat and building named is LIVE and has units / is buildable in the civic's era (verify_ic.py checks).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IC = os.path.dirname(HERE)
HZ = os.path.abspath(os.path.join(IC, '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
BATCH = 'IC'
OPTION_NEW = 'CIVICOPTION_HZ_DOCTRINE'
OPTION_KEY = 'HZ_DOCTRINE'
OPTION_NAME = 'Doctrine'
OPTION_ABBR = 'Doct.'
USE_DGG = False

CIVICS = []


def C(**k):
    k.setdefault('ai', 0)
    k.setdefault('fallback', None)
    k.setdefault('gg', None)
    CIVICS.append(k)


# lines used by several rungs ------------------------------------------------------------------------------------------
ACADEMY = ('BUILDING_MILITARY_ACADEMY', 20)              # live, TECH_NATIONALISM (new grid 72), never obsolete
# review r11-rev-c, DECISIONS_R11 14: the RW (the Sword) pairings the author proposed, by exact staged Type; each is on
# the civic's own technology or an earlier one (content/r11/review/pairings_r11.py checks them after RW's review)
DRILL_GROUND = ('BUILDING_HZ_DRILL_GROUND', 20)           # RW, TECH_HZ_MILITARY_DRILL (68)
KRIEGSSPIEL = ('BUILDING_HZ_KRIEGSSPIEL_ROOM', 20)        # RW, TECH_HZ_GENERAL_STAFF (91)
ARMY_GROUP_HQ = ('BUILDING_HZ_ARMY_GROUP_HQ', 20)         # RW, TECH_HZ_GENERAL_STAFF (91; Operational Art was dropped)
JOINT_OPS = ('BUILDING_HZ_JOINT_OPERATIONS_CENTRE', 20)   # RW, TECH_HZ_NETWORK_CENTRIC_WARFARE (135)
ORBITAL_COMMAND = ('BUILDING_HZ_ORBITAL_COMMAND', 20)     # RW, TECH_HZ_SPACEPOWER_DOCTRINE (162), space only
PDC = ('BUILDING_PLANETARY_DEFENSE_COMMAND', 20)         # live, TECH_PLANETARY_DEFENSES (new grid 161), never obsolete

# ====================================================================================================== DOCTRINE
# The first entry is the default of the category: no tech, no upkeep, no anarchy weight and NO effect tag at all
# (an old save receives it without its effects being applied, ENGINE_FACTS_R7_CIVIC.md section 6c).
C(key='CUSTOMARY_WAR', name='Customary War', era='PREHISTORIC', tech=None, upkeep=None, anarchy=0, eff=[], flav=[],
  pedia="For most of the human past war had no theory, only custom. The cemetery of Jebel Sahaba beside the Nile in "
        "northern Sudan, more than thirteen thousand years old, holds some sixty men, women and children; two thirds of "
        "them bear healed or fresh wounds, many from stone-tipped weapons, the marks of raids repeated over years. Among "
        "the peoples of the Great Plains the most prestigious deed was counting coup: touching an enemy warrior with hand, "
        "bow or coup stick and escaping unharmed. In 1961 a Harvard expedition began filming the Dani of the Baliem Valley "
        "in New Guinea, whose rival alliances met in ritual battles and avenged their dead with raids. Such war is raid, "
        "feud and the display of courage. It has warriors and leaders, but no generals and no books.",
  strategy="The starting point of every people: it costs nothing and does nothing. Adopt a doctrine when your armies "
           "are ready to learn one.",
  icon=('A painted war club and a feathered coup stick',
        'A heavy wooden war club with painted red bands lying crossed with a long thin coup stick hung with feathers and '
        'a leather wrap, on trampled grass. Wood brown, ochre red and feather white on a dusty plain.'))

C(key='HEROIC_WARFARE', name='Heroic Warfare', era='ANCIENT', tech='TECH_BRONZE_WORKING', upkeep='LOW', anarchy=1,
  gg=(10, 10, 0),
  eff=[('UnitCombatProductionModifiers', [('UNITCOMBAT_MELEE', 10)])],
  flav=[('MILITARY', 3)],
  pedia="The oldest war poetry tells battle as the deeds of champions. In the Iliad each great warrior has his aristeia, "
        "his hour of excellence when no enemy can stand before him: Diomedes in the fifth book, Patroclus in the "
        "sixteenth, Achilles near the end. In the First Book of Samuel the Philistine champion Goliath offers to settle a "
        "war by single combat, and the young David kills him with a stone from his sling. In China the chariot came into "
        "use in the late Shang dynasty, about 1200 BC, as the vehicle of kings and nobles who fought from it with bow and "
        "dagger-axe. Heroic warfare honours the champion and the band that follows him. It breeds famous leaders, and it "
        "teaches the common fighter little beyond the clash.",
  strategy="Champions and their followers: great generals are born more often and the warriors of the line are "
           "trained faster.",
  icon=('A bronze crested helmet and a round shield',
        'A bronze helmet with a tall horsehair crest resting on a round bronze shield marked with a simple sun disc, '
        'lit by a low red sunset. Bronze gold, crest red and a dark wine sky.'))

C(key='COMBINED_ARMS', name='Combined Arms', era='CLASSICAL', tech='TECH_HZ_MILITARY_TREATISES',
  fallback='TECH_SIEGE_WARFARE', upkeep='LOW', anarchy=1,
  gg=(10, 10, 0),
  eff=[('iExpInBorderModifier', 10),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_MELEE', 10), ('UNITCOMBAT_ARCHER', 10), ('UNITCOMBAT_MOUNTED', 10)])],
  flav=[('MILITARY', 4)],
  pedia="Philip II of Macedon, king from 359 BC, made his kingdom's levies into an army of parts that fought as one. "
        "The phalanx, armed with the long pike called the sarissa, held the enemy front; the heavy horse of the "
        "Companions struck where that front gave way; archers, javelin men and light cavalry covered the flanks. His son "
        "Alexander used the system to defeat the Persian king at Gaugamela in 331 BC, where, as Arrian tells it, the "
        "phalanx held while Alexander led the Companions into a gap in the Persian line. In the same century war began to "
        "be written down as an art that could be taught: Aeneas Tacticus wrote on how a city might survive a siege, and "
        "in China the book of Master Sun treated war as a matter of calculation.",
  strategy="Foot, bow and horse trained to fight together: they are all trained faster, units fighting inside your "
           "borders gain experience faster, and great generals are born more often.",
  icon=('Crossed pike, bow and horse head',
        'A long Macedonian pike crossed with a recurved bow, and between them the head of a war horse in profile with a '
        'bronze chamfron, on a plain sand-coloured ground. Bronze, horse brown and sand gold.'))

C(key='CHIVALRIC_WARFARE', name='Chivalric Warfare', era='MEDIEVAL', tech='TECH_CHIVALRY', upkeep='LOW', anarchy=1,
  gg=(15, 10, 5),
  eff=[('iExpInBorderModifier', 10),
       ('iNationalCaptureResistanceModifier', 10),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_MELEE', 10), ('UNITCOMBAT_ARCHER', 10), ('UNITCOMBAT_MOUNTED', 15)])],
  flav=[('MILITARY', 4), ('CULTURE', 1)],
  pedia="In the eleventh and twelfth centuries the knights of western Europe came to charge with the lance held couched "
        "under the arm, so that horse and rider struck as one weight. Around that charge grew a whole way of war: the "
        "tournament, where knights trained and won renown; a code of conduct praised in romances; and the custom of taking "
        "noble enemies alive for ransom instead of killing them. Geoffroi de Charny, one of the most admired knights of "
        "France, wrote on the questions of chivalry for his king's new Company of the Star about 1352, and died at "
        "Poitiers in 1356 holding the Oriflamme, the royal battle standard. His king, John II, was taken on the same field, and the peace of Bretigny set the royal ransom at "
        "three million gold crowns. Chivalric war made a captive worth more alive than dead.",
  strategy="The knightly charge and its code: mounted units are trained fastest, foot and archers quickly, cities are "
           "harder to capture, and units fighting inside your borders gain experience faster.",
  icon=('A knight charging with a couched lance',
        'A mounted knight in mail and a white surcoat charging from left to right, his long lance held level under the '
        'arm, the horse in a flowing red caparison, a pennon at the lance tip. Steel grey, scarlet and white on a pale '
        'green field.'))

C(key='DRILL_AND_VOLLEY', name='Drill and Volley', era='RENAISSANCE', tech='TECH_HZ_MILITARY_DRILL',
  fallback='TECH_MILITARY_TRADITION', upkeep='LOW', anarchy=1,
  gg=(20, 15, 5),
  eff=[('iExpInBorderModifier', 15),
       ('iNationalCaptureResistanceModifier', 10),
       ('iWarWearinessModifier', -5),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_GUN', 15), ('UNITCOMBAT_MOUNTED', 10), ('UNITCOMBAT_SIEGE', 10)]),
       ('BuildingProductionModifiers', [DRILL_GROUND])],
  flav=[('MILITARY', 5)],
  pedia="In a letter of 8 December 1594 William Louis of Nassau described to his cousin Maurice a way for musketeers "
        "to fire in turn: each rank fired, then filed to the rear to reload while the next stepped forward, so that the "
        "fire never stopped. He had found the model for such movements in the Tactica of Aelian, a Greek writer of the "
        "Roman empire. Maurice drilled the army of the Dutch Republic by numbered motions, and Jacob de Gheyn's Exercise of "
        "Arms showed in 117 engravings every movement of caliver, musket and pike. Gustavus Adolphus of Sweden carried "
        "drill further: at Breitenfeld in 1631 his shallow formations, firing in volleys, broke the veteran army of "
        "Tilly. Drill made soldiers parts of a machine that could be taught, copied and enlarged.",
  strategy="Drilled gunpowder armies: musketeers, cavalry and guns are trained faster, generals come more often, and the "
           "people tire of war more slowly.",
  icon=('Three ranks of musketeers firing a volley',
        'Three ranks of musketeers in broad hats seen from the side, the front rank firing in one line of orange flashes '
        'and white smoke while the ranks behind wait with muskets shouldered. Smoke white, coat blue and flash orange.'))

C(key='MISSION_COMMAND', name='Mission Command', era='INDUSTRIAL', tech='TECH_HZ_GENERAL_STAFF',
  fallback='TECH_MILITARY_SCIENCE', upkeep='LOW', anarchy=1, ai=0,
  gg=(20, 15, 10),
  eff=[('iExpInBorderModifier', 20),
       ('iNationalCaptureResistanceModifier', 15),
       ('iWarWearinessModifier', -10),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_GUN', 15), ('UNITCOMBAT_SIEGE', 15), ('UNITCOMBAT_MOUNTED', 10)]),
       ('BuildingProductionModifiers', [ACADEMY, KRIEGSSPIEL])],
  flav=[('MILITARY', 6)],
  pedia="After its defeat by Napoleon in 1806 Prussia rebuilt its army around educated officers. Scharnhorst and "
        "Gneisenau led the reform, a war school opened in Berlin in 1810, and a General Staff of trained planners grew "
        "up to study war in peacetime. Helmuth von Moltke, its chief from 1857 to 1888, wrote in 1871 that no plan of "
        "operations extends with any certainty beyond the first encounter with the enemy's main strength. He therefore "
        "told his commanders the aim and its limits and left the means to them, trusting officers schooled alike to act "
        "as he would have acted. The victories over Austria in 1866 and France in 1870 made the method famous. Later "
        "writers called it Auftragstaktik, command by mission, and armies around the world teach it today.",
  strategy="A general staff and orders that state the aim: more great generals, faster experience at home, quicker "
           "training of infantry, guns and cavalry, and military academies built faster.",
  icon=('A map table with a pointer and a folded order',
        'A large military map with blue and red arrows spread on a wooden table, a brass pointer and a sealed folded '
        'order lying on it, a spiked helmet at the edge. Map cream, arrow blue and red, brass and dark wood.'))

C(key='DEEP_OPERATIONS', name='Deep Operations', era='ATOMIC', tech='TECH_HZ_OPERATIONAL_ART',
  fallback='TECH_MECHANIZED_WARFARE', upkeep='LOW', anarchy=1, ai=0,
  gg=(25, 20, 10),
  eff=[('iExpInBorderModifier', 20),
       ('iNationalCaptureResistanceModifier', 15),
       ('iWarWearinessModifier', -10),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_TRACKED', 15), ('UNITCOMBAT_WHEELED', 15), ('UNITCOMBAT_GUN', 15),
                                          ('UNITCOMBAT_SIEGE', 15)]),
       ('BuildingProductionModifiers', [ACADEMY, ARMY_GROUP_HQ])],
  flav=[('MILITARY', 7)],
  pedia="The trench deadlock of 1914 to 1918 showed that winning a battle no longer won a war. Soviet officers looked "
        "for a level of war between tactics and strategy, and Alexander Svechin named it operational art in his "
        "Strategy. Vladimir Triandafillov's study of 1929 described successive operations that would carry an offensive "
        "through the whole depth of the enemy's defences, and Mikhail Tukhachevsky championed this deep battle. The "
        "Field Regulations of 1936 made it doctrine: tanks, aircraft and artillery would strike the enemy's front and "
        "rear at once. The purges killed Tukhachevsky in 1937 and Svechin in 1938. Rebuilt during the war, the method "
        "returned in 1943 to 1945; in Operation Bagration, in the summer of 1944, it shattered a whole German army group "
        "within weeks.",
  strategy="Armour and artillery through the whole depth of the enemy: tracked, wheeled, infantry and gun units are "
           "trained faster, and war weighs less on the people.",
  icon=('Red arrows driving deep into a map',
        'A stylised map of a wide front line, crossed by three long red arrows that break through and fan out far '
        'behind it, a small tank silhouette at the tip of the central arrow. Field green, line black and arrow red.'))

C(key='NETWORKED_FORCES', name='Networked Forces', era='INFORMATION', tech='TECH_HZ_NETWORK_CENTRIC_WARFARE',
  fallback='TECH_WAR_SIMULATIONS', upkeep='LOW', anarchy=1, ai=2,
  gg=(25, 20, 10),
  eff=[('iExpInBorderModifier', 25),
       ('iNationalCaptureResistanceModifier', 20),
       ('iWarWearinessModifier', -15),
       ('CommerceModifiers', (0, 0, 0, 5)),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_GUN', 15), ('UNITCOMBAT_TRACKED', 15), ('UNITCOMBAT_HELICOPTER', 15),
                                          ('UNITCOMBAT_STEALTH', 15)]),
       ('BuildingProductionModifiers', [ACADEMY, JOINT_OPS])],
  flav=[('MILITARY', 7), ('ESPIONAGE', 2)],
  pedia="In January 1998 the naval officer Arthur Cebrowski and the analyst John Garstka argued in the Proceedings of "
        "the United States Naval Institute that the information age would change war as it had changed business. Forces "
        "whose sensors, commanders and weapons shared one network could know more, decide faster and strike with fewer "
        "losses; they called the idea network-centric warfare. The way had been prepared by the Goldwater-Nichols Act of "
        "1986, which made the American services plan and fight jointly, and by the Gulf War of 1991 with its satellite "
        "navigation and guided weapons. Critics answered at once that war remains a human contest and that a network "
        "can be blinded. The doctrine spread among the allied armies of the next two decades, and gathering and "
        "guarding information became part of every operation.",
  strategy="Every sensor serves every weapon: espionage grows, units fighting at home learn faster, and infantry, armour, "
           "helicopters and stealth aircraft are trained more quickly.",
  icon=('Linked nodes over a soldier, tank and helicopter',
        'Small dark silhouettes of a soldier, a tank and a helicopter at the bottom, joined to each other and to a '
        'satellite above by thin glowing cyan lines that form a network of nodes. Cyan, steel grey and night blue.'))

C(key='SPACE_CONTROL', name='Space Control', era='NANOTECH', tech='TECH_HZ_SPACEPOWER_DOCTRINE',
  fallback='TECH_WARMACHINES', upkeep='LOW', anarchy=1, ai=2,
  # review r11-rev-c: the final plan put Spacepower Doctrine at 162 (Transhuman), AFTER Deterrence by Denial's Planetary
  # Defenses (161): the plan's own fallback Warmachines (144, Nanotech) keeps one rung per era and the ladder in order
  use_fallback=True,
  gg=(30, 20, 15),
  eff=[('iExpInBorderModifier', 30),
       ('iNationalCaptureResistanceModifier', 20),
       ('iWarWearinessModifier', -15),
       ('CommerceModifiers', (0, 0, 0, 5)),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_ORBITAL_AIRCRAFT', 15), ('UNITCOMBAT_ROBOT', 15),
                                          ('UNITCOMBAT_HITECH', 15), ('UNITCOMBAT_ASSAULT_MECH', 15)]),
       ('BuildingProductionModifiers', [ACADEMY, JOINT_OPS])],
  flav=[('MILITARY', 8), ('ESPIONAGE', 2)],
  pedia="Navies have long spoken of command of the sea; in the space age the idea moved into orbit. Satellites came to "
        "carry the navigation, warning and communications on which armies depend, and military planners began to speak "
        "of space control: protecting one's own use of space and denying it to an enemy. In Astropolitik "
        "(2002) Everett Dolman applied the old geopolitics of sea power to the orbits and gravity wells of the solar "
        "system. In 2019 France created a Space Command and the United States a Space Force as a separate armed service. "
        "The Outer Space Treaty of 1967 still forbids weapons of mass destruction in orbit. In a settled solar system the "
        "doctrine would mean guarding orbital lanes, stations and the high ground above every inhabited world.",
  strategy="Orbit is the high ground: orbital craft, robots, mechs and high-tech infantry are trained faster, and "
           "generals and espionage grow with it.",
  icon=('A shield-shaped orbit ring around the Earth',
        'The blue Earth seen from space, ringed by a bright golden orbit line on which a few small satellites and a '
        'winged craft ride, the ring drawn thicker on one side like a shield rim. Earth blue, gold and black space.'))

C(key='DETERRENCE_BY_DENIAL', name='Deterrence by Denial', era='TRANSHUMAN', tech='TECH_PLANETARY_DEFENSES',
  upkeep='LOW', anarchy=1, ai=2,
  gg=(35, 25, 15),
  eff=[('iExpInBorderModifier', 35),
       ('iNationalCaptureResistanceModifier', 25),
       ('iWarWearinessModifier', -20),
       ('CommerceModifiers', (0, 0, 0, 5)),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_ORBITAL_AIRCRAFT', 15), ('UNITCOMBAT_ROBOT', 15),
                                          ('UNITCOMBAT_HITECH', 15), ('UNITCOMBAT_HZ_SPACE_CAPITAL', 15)]),
       ('BuildingProductionModifiers', [ACADEMY, PDC])],
  flav=[('MILITARY', 8), ('GROWTH', 1)],
  pedia="Strategists distinguish two ways of keeping an enemy from attacking, a pair the American political scientist "
        "Glenn Snyder examined in his book Deterrence and Defense of 1961. Deterrence by punishment threatens to make him pay afterwards, as the "
        "nuclear arsenals of the Cold War did. Deterrence by denial makes the attack itself unlikely to succeed, through "
        "strong defences, forces in place and the means to absorb a blow. The first rests on fear of what will follow; "
        "the second on the plain arithmetic of what an attacker could hope to win. Habitats, moons and planets far from "
        "any help would rely on the second kind: shielded hulls, interceptors on watch and garrisons able to hold until "
        "relief arrives, so that no rival could count on a quick and profitable seizure.",
  strategy="Defences so strong that attack cannot pay: cities resist capture, the planetary defence command and "
           "academies are built faster, and orbital craft, robots and space warships are trained more quickly.",
  icon=('An interceptor screen above a domed habitat',
        'A domed habitat on a grey airless plain under a black sky, with a curved shimmering blue defence screen arching '
        'above it and two small interceptor craft on patrol. Dome silver, screen blue and black.'))

C(key='LIGHT_LAG_COMMAND', name='Light-Lag Command', era='STELLAR', tech='TECH_HZ_INTERSTELLAR_LASER_LINKS',
  upkeep='LOW', anarchy=1, ai=2,
  gg=(35, 25, 20),
  eff=[('iExpInBorderModifier', 40),
       ('iNationalCaptureResistanceModifier', 30),
       ('iWarWearinessModifier', -25),
       ('CommerceModifiers', (0, 0, 0, 8)),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_ORBITAL_AIRCRAFT', 20), ('UNITCOMBAT_ROBOT', 20),
                                          ('UNITCOMBAT_HZ_SPACE_CAPITAL', 20), ('UNITCOMBAT_HZ_SPACE_ESCORT', 15)]),
       ('BuildingProductionModifiers', [ACADEMY, PDC, ORBITAL_COMMAND])],
  flav=[('MILITARY', 9), ('ESPIONAGE', 2)],
  pedia="Light needs from about three to twenty-two minutes to pass between Earth and Mars, depending on where "
        "the two planets stand, and hours to reach the outer planets. No order from a distant capital can then direct a "
        "battle while it happens. Commanders of earlier ages knew the problem: the Battle of New Orleans was fought on 8 "
        "January 1815, two weeks after British and American envoys had signed the Treaty of Ghent, because the news had "
        "not yet crossed the Atlantic. Space probes already steer themselves between the commands sent from Earth. "
        "Light-lag command carries mission command to its physical limit: every fleet, habitat and garrison is schooled "
        "in the common intent long before a crisis, and then trusted to act alone.",
  strategy="The top of the ladder: the most great generals, the fastest training of orbital craft, robots and space "
           "warships, and the strongest defence at home.",
  icon=('Two distant ships joined by a slow light beam',
        'Two small starships far apart against a starfield, joined by a thin beam of golden light broken into dashes to '
        'show that it travels slowly, a red planet between them. Gold, deep violet and star white.'))


# ---------------------------------------------------------------------------------------------------------------- plan and grid
def _tsv(path):
    rows = open(path, encoding='utf-8').read().splitlines()
    head = rows[0].split('\t')
    return [dict(zip(head, r.split('\t'))) for r in rows[1:] if r.strip()]


_cache = {}


def grid():
    """Type -> column on the new grid (weave\\grid_after.tsv: every live technology)"""
    if 'grid' not in _cache:
        _cache['grid'] = dict((r['type'], int(r['x_new'])) for r in _tsv(os.path.join(R11, 'weave', 'grid_after.tsv'))
                              if r.get('x_new', '').isdigit())
    return _cache['grid']


def plan():
    """round-11 rows of TECH_PLAN_R11.tsv: Type -> row (only rows with a column)"""
    if 'plan' not in _cache:
        _cache['plan'] = dict((r['type'], r) for r in _tsv(os.path.join(R11, 'TECH_PLAN_R11.tsv'))
                              if r.get('round') == '11' and r.get('x_new', '').isdigit())
    return _cache['plan']


def choose_tech(e):
    """(technology used, column on the new grid, how): the planned technology if the plan holds it (or it is live on the
    new grid), else the live fallback."""
    t = e['tech']
    if e.get('use_fallback') and e.get('fallback') in grid():
        return e['fallback'], grid()[e['fallback']], 'FALLBACK (review: %s placed out of ladder order)' % t
    if t in plan():
        return t, int(plan()[t]['x_new']), 'plan'
    if t in grid():
        return t, grid()[t], 'live'
    fb = e.get('fallback')
    if not fb or fb not in grid():
        raise SystemExit('%s: technology %s is neither in the plan nor live, and the fallback %s is not live' % (e['key'], t, fb))
    return fb, grid()[fb], 'FALLBACK (%s not in TECH_PLAN_R11.tsv yet)' % t


# ---------------------------------------------------------------------------------------------------------------- effects
def effects(e):
    """the civic's effect lines with the great-general lines of the chosen mode"""
    if e['tech'] is None:
        return []
    fold, gg, dgg = e['gg']
    out = []
    if USE_DGG:
        out.append(('iGreatGeneralRateModifier', gg))
        if dgg:
            out.append(('iDomesticGreatGeneralRateModifier', dgg))
    else:
        out.append(('iGreatGeneralRateModifier', fold))
    return out + list(e['eff'])


# the ladder: these lines may never fall from one rung to the next (by column); the sums of the two production lists neither
LADDER_SCALARS = [('iGreatGeneralRateModifier', 1), ('iDomesticGreatGeneralRateModifier', 1), ('iExpInBorderModifier', 1),
                  ('iNationalCaptureResistanceModifier', 1), ('iWarWearinessModifier', -1)]


def ladder_key(e):
    d = dict(effects(e))
    v = [s * d.get(k, 0) for k, s in LADDER_SCALARS]
    v.append(d.get('CommerceModifiers', (0, 0, 0, 0))[3])
    v.append(sum(n for _, n in d.get('UnitCombatProductionModifiers', [])))
    v.append(sum(n for _, n in d.get('BuildingProductionModifiers', [])))
    return v


# ---------------------------------------------------------------------------------------------------------------- writer
# live tag order of CIV4CivicInfos.xml (round 7's order.py, as VP), plus iDomesticGreatGeneralRateModifier where the core
# file has it (right after iGreatGeneralRateModifier)
ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iDomesticGreatGeneralRateModifier',
         'iStateReligionGreatPeopleRateModifier',
         'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iExtraHealth', 'iFreeExperience',
         'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier', 'iMilitaryProductionModifier',
         'iFreeUnitUpkeepMilitaryPopPercent', 'iHappyPerMilitaryUnit', 'iMaxConscript', 'iExpInBorderModifier',
         'iLargestCityHappiness', 'iCivicHappiness', 'iWarWearinessModifier', 'iFreeSpecialist', 'iTradeRoutes', 'bNoForeignTrade',
         'bNoCorporations', 'bNoForeignCorporations', 'iCivicPercentAnger', 'bStateReligion', 'bNoNonStateReligionSpread',
         'iStateReligionHappiness', 'iNonStateReligionHappiness', 'iStateReligionUnitProductionModifier',
         'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience', 'YieldModifiers', 'CapitalYieldModifiers',
         'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces',
         'SpecialistCommercePercentChanges', 'Hurrys', 'SpecialistValids', 'BuildingHappinessChanges', 'BuildingHealthChanges',
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iRevIdxLocal', 'iRevIdxNational',
         'iRevIdxSwitchTo', 'iRevReligiousFreedom', 'iRevLaborFreedom', 'iRevEnvironmentalProtection', 'iRevDemocracyLevel',
         'bCommunism', 'bCanDoElection', 'iNationalCaptureProbabilityModifier', 'iNationalCaptureResistanceModifier',
         'WeLoveTheKing', 'iAttitudeShareMod', 'UnitCombatProductionModifiers', 'BuildingProductionModifiers',
         'iForeignTradeRouteModifier', 'UnitProductionModifiers', 'CivicAttitudeChanges', 'iPopulationgrowthratepercentage',
         'iFreeUnitUpkeepCivilianPopPercent', 'Flavors', 'FreeSpecialistCounts']

COMM4 = ('CommerceModifiers',)
PAIRS = {  # tag -> (entry element, type element, value element)
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
    'UnitCombatProductionModifiers': ('UnitCombatProductionModifier', 'UnitCombatType', 'iProductionModifier'),
    'Flavors': ('Flavor', 'FlavorType', 'iFlavor'),
}


def xml_value(tag, v):
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    assert isinstance(v, (int, str)), (tag, v)
    return v


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def civic_tags(e, tech):
    t = 'CIVIC_HZ_' + e['key']
    d = [('CivicOptionType', OPTION_NEW), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', tech or 'NONE')]
    if e['tech'] is None:
        assert not e['eff'] and not e['flav'] and e['upkeep'] is None and not e['anarchy'] and not e.get('ai')
        return d
    d.append(('iAnarchyLength', e['anarchy']))
    d.append(('Upkeep', 'UPKEEP_' + e['upkeep']))
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += effects(e)
    if e['flav']:
        d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


def civic_xml(e, tech):
    out = ['\t\t<CivicInfo>']
    for tag, v in civic_tags(e, tech):
        emit(out, 3, tag, xml_value(tag, v))
    out.append('\t\t</CivicInfo>')
    return out


# ---------------------------------------------------------------------------------------------------------------- short forms
def short(tag, v):
    s = {'iGreatGeneralRateModifier': 'great generals %+d', 'iDomesticGreatGeneralRateModifier': 'domestic great generals %+d',
         'iExpInBorderModifier': 'experience in own borders %+d', 'iNationalCaptureResistanceModifier': 'capture resistance %+d',
         'iWarWearinessModifier': 'war weariness %+d'}
    if tag in s:
        return s[tag] % v
    if tag == 'CommerceModifiers':
        return 'commerce %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag in PAIRS:
        names = [t.split('_', 1)[1].replace('_', ' ').title() for t, n in v]
        vals = set(n for t, n in v)
        if len(vals) == 1:
            return '%s: %+d production' % (' / '.join(names), list(vals)[0])
        return '; '.join('%s %+d production' % (nm, n) for nm, (t, n) in zip(names, v))
    return '%s %s' % (tag, v)


def summary(e):
    if e['tech'] is None:
        return '(default: no effect, no upkeep)'
    parts = [short(k, v) for k, v in effects(e)]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


# ---------------------------------------------------------------------------------------------------------------- checks + main
def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def ordered():
    """[(entry, tech used, column, how)] - the default first, then by the column of the technology used"""
    rows = []
    for e in CIVICS:
        if e['tech'] is None:
            rows.append((e, None, -1, 'default'))
        else:
            t, x, how = choose_tech(e)
            rows.append((e, t, x, how))
    return sorted(rows, key=lambda r: r[2])


def main():
    problems = []
    seen = set()
    for e in CIVICS:
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 2:
            problems.append('%s strategy has %d sentences (1-2)' % (k, sentences(e['strategy'])))
    if CIVICS[0]['tech'] is not None:
        problems.append('the first Doctrine civic must be the tech-less default')

    rows = ordered()
    if [r[0]['key'] for r in rows] != [e['key'] for e in CIVICS]:
        problems.append('column order %s differs from the table order: move the rung values with their era (the ladder is '
                        'by column)' % [r[0]['key'] for r in rows])
    cols = [r[2] for r in rows[1:]]
    if len(set(cols)) != len(cols):
        problems.append('two Doctrine civics share a column: %s' % cols)
    for (a, ta, xa, _), (b, tb, xb, _) in zip(rows[1:], rows[2:]):
        ka, kb = ladder_key(a), ladder_key(b)
        if any(y < x for x, y in zip(ka, kb)) or kb == ka:
            problems.append('ladder: %s (col %d) %s is not above %s (col %d) %s' % (b['key'], xb, kb, a['key'], xa, ka))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    mod = os.path.join(IC, 'Modules', 'Horizons')
    txt = os.path.join(IC, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    write(os.path.join(mod, 'Horizons_IC_CIV4CivicOptionInfos.xml'), [
        "<?xml version='1.0' encoding='UTF-8'?>",
        '<!-- Horizons module, batch IC (round 11 "Grandeur"): the new civic category Doctrine -->',
        '<Civ4CivicOptionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
        '\t<CivicOptionInfos>', '\t\t<CivicOptionInfo>', '\t\t\t<Type>%s</Type>' % OPTION_NEW,
        '\t\t\t<Description>TXT_KEY_%s</Description>' % OPTION_NEW, '\t\t</CivicOptionInfo>', '\t</CivicOptionInfos>',
        '</Civ4CivicOptionInfos>'])

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch IC (round 11 "Grandeur"): the %d civics of the new category Doctrine (its default, '
           'Customary War, first; then a ladder by technology column) -->' % len(CIVICS),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e, t, x, how in rows:
        xml += civic_xml(e, t)
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_IC_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    text('TXT_KEY_' + OPTION_NEW, OPTION_NAME)
    text('TXT_KEY_CIVICOPTION_ABBR_' + OPTION_KEY, OPTION_ABBR)
    for e, _, _, _ in rows:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_IC_CIV4GameText.xml'), t)

    art = ['id\tkind\tsubject\tbrief']
    for e, _, _, _ in rows:
        art.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                              'Civic button for "%s" (category Doctrine). %s One bold symbol, no text, readable at 48 pixels.'
                              % (e['name'], e['icon'][1]))))
    write(os.path.join(IC, 'art_IC.tsv'), art)

    tab = ['name\ttype\tera\ttech\tcol\thow\tupkeep\tanarchy\teffects']
    used = ['type\tplanned_tech\ttech_used\tcol_new_grid\thow']
    for e, tech, x, how in rows:
        tab.append('\t'.join((e['name'], 'CIVIC_HZ_' + e['key'], e['era'].title(), tech or 'NONE', str(x) if x >= 0 else '-',
                              how, e['upkeep'] or '-', str(e['anarchy']), summary(e))))
        used.append('\t'.join(('CIVIC_HZ_' + e['key'], e['tech'] or 'NONE', tech or 'NONE', str(x) if x >= 0 else '-', how)))
    write(os.path.join(HERE, 'table_IC.txt'), tab)
    write(os.path.join(HERE, 'techs_used_IC.tsv'), used)

    final = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
    print('civics %d (Doctrine); text keys %d; art rows %d; USE_DGG %s; plan %s' % (
        len(CIVICS), 2 + 3 * len(CIVICS), len(art) - 1, USE_DGG, 'FINAL' if final else 'not final (TECH_PLAN_R11.final absent)'))
    for e, tech, x, how in rows:
        print('  %-21s %-11s %-34s %3s %-48s pedia %3d w  strat %2d w' % (
            e['name'], e['era'].title(), tech or 'NONE', x if x >= 0 else '-', how, words(e['pedia']), words(e['strategy'])))
    print('written: Horizons_IC_CIV4CivicOptionInfos.xml, Horizons_IC_CIV4CivicInfos.xml, Horizons_IC_CIV4GameText.xml, '
          'art_IC.tsv, _work\\table_IC.txt, _work\\techs_used_IC.tsv')


if __name__ == '__main__':
    main()
