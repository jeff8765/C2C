# -*- coding: utf-8 -*-
"""Generator for batch MD of round 8 "Crescendo": sixteen Earth units from the Information to the Stellar era (the
late-game home guard among them) and the merge entries that give live units their upgrade edges into them.

ONE table (UNITS below) holds every name, number and text. Every unit is a deep copy of a live UnitInfo (comments
stripped) with the edits of its row; every art define a deep copy of a live UnitArtInfo with a new Type, Button and
(where the row says so) fScale. Re-run after any edit:  python gen_md.py
Writes: Modules/Horizons/Horizons_MD_CIV4UnitInfos.xml, Modules/Horizons/zDepend_Horizons_MD_CIV4UnitInfos.xml,
Modules/Horizons/Horizons_MD_CIV4ArtDefines_Unit.xml, XML/GameText/Modules/Horizons/Horizons_MD_CIV4GameText.xml,
art_MD.tsv, _work/table_md.tsv (the summary the notes quote)."""
import os, re, copy, csv
from lxml import etree
from live import load, ln, MOD, HZ

HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.abspath(os.path.join(HERE, '..'))
UNITS_LIVE, MERGES_LIVE = load('UnitInfo', merges=True)
ARTS = load('UnitArtInfo')

# ------------------------------------------------------------------ schema order (new tags go where the schema puts them)
_s = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml'), encoding='utf-8', errors='replace').read()
_a = _s.find('<ElementType name="UnitInfo"')
ORDER = re.findall(r'<element type="([^"]+)"', _s[_a:_s.find('</ElementType>', _a)])
POS = dict((t, i) for i, t in enumerate(ORDER))

# ------------------------------------------------------------------ costs: the column's unit level (content/r8/cost_levels_r8.tsv)
COST = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    COST[int(r['iGridX'])] = r
TECHS = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    TECHS[r['type']] = r


def X(s):
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def put(el, tag, value):
    """Set leaf <tag> (or replace a block when value is an element); a NEW tag is inserted at its schema position."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    p = POS[tag]
    for c in el:
        if ln(c) in POS and POS[ln(c)] > p:
            c.addprevious(new)
            return
    el.append(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is None:
            raise KeyError('cannot drop <%s>: not present' % tag)
        el.remove(c)


def lst(tag, item, values):
    return X('<%s>%s</%s>' % (tag, ''.join('<%s>%s</%s>' % (item, v, item) for v in values), tag))


def mesh_from(src_unit, groups, group_size=None, melee=None, ranged=None):
    """Keep the clone's mesh block (speeds, wave sizes) and replace its groups: groups = [(iRequired, early art), ...]."""
    m = strip_ns(copy.deepcopy(child(src_unit, 'UnitMeshGroups')))
    for g in [c for c in m if ln(c) == 'UnitMeshGroup']:
        m.remove(g)
    for tag, v in (('iGroupSize', group_size), ('iMeleeWaveSize', melee), ('iRangedWaveSize', ranged)):
        if v is not None:
            child(m, tag).text = str(v)
    for req, art in groups:
        m.append(X('<UnitMeshGroup><iRequired>%d</iRequired><EarlyArtDefineTag>%s</EarlyArtDefineTag></UnitMeshGroup>' % (req, art)))
    return m


def prop_block(prop, city, plot):
    return X('<PropertyManipulators>' + ''.join(
        '<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
        '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType><iAmountPerTurn>%d</iAmountPerTurn>'
        '</PropertySource>' % (prop, o, a) for o, a in (('GAMEOBJECT_CITY', city), ('GAMEOBJECT_PLOT', plot))) + '</PropertyManipulators>')


def heal_block(people, people_adj, animals, animals_adj):
    return X('<HealUnitCombatTypes>'
             '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_HEALS_AS_PEOPLE</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
             '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_HEALS_AS_ANIMALS</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
             '</HealUnitCombatTypes>' % (people, people_adj, animals, animals_adj))


def subcombats_replace(u, old, new):
    sub = child(u, 'SubCombatTypes')
    for c in sub:
        if c.text == old:
            if new is None:
                sub.remove(c)
            else:
                c.text = new
            return
    raise KeyError('%s not in SubCombatTypes' % old)


# =========================================================================================================== THE TABLE
# key: Type -> dict(
#   name, src (clone), tech, cost, combat (iCombat; air units: iAirCombat), art (src define, fScale or None),
#   mesh (groups after the own define: [(iRequired, live define)]; own define always first with own_req), group sizes,
#   up (UnitUpgrades of the new unit), into (live units that get an upgrade edge INTO it by merge entry),
#   edit (function for the remaining differences), pedia, help, art_brief, why (one line for the notes))
UNITS = []


def unit(**kw):
    UNITS.append(kw)


unit(type='UNIT_HZ_ACTIVE_PROTECTION_TANK', name='Active Protection Tank', src='UNIT_HEAVY_ARMOR',
     tech='TECH_MACHINE_LEARNING', cost=2300, combat=130,
     art=('ART_DEF_UNIT_MODERN_ARMOR_DENMARK', None), own_req=1, mesh=[], gsize=None,
     up=['UNIT_STEALTH_ARMOR'], into=['UNIT_HEAVY_ARMOR'],
     edit=lambda u: (put(u, 'iInterceptionProbability', 25)),
     why='tracked step Thermobaric Tank x98 -> Stealth Armor x115 (gap rank 20); interception 10 -> 25 = the active protection',
     pedia="A tank's armour had always been passive: it could only absorb a hit. Active protection systems try to stop the hit before it lands. A small radar watches the space around the vehicle; when it detects an incoming rocket or guided missile, a computer works out its path in a fraction of a second and fires a countermeasure, a charge of fragments or a small projectile, to destroy or deflect it. The Soviet Drozd, fitted to about 250 naval infantry T-55 tanks in 1981 and 1982, is considered the first operational system. Israel declared its Trophy system operational in 2009, and on 1 March 2011 a Merkava Mark 4 tank near the Gaza border used it to defeat an anti-tank missile fired at it, the first time the system stopped a missile in action.",
     help="The armoured step between the thermobaric tank and stealth armor: stronger than its predecessor and able to shoot down part of the fire aimed at it. Needs tanks and fuel like other armour.",
     brief="A modern main battle tank in desert tan seen three-quarters from the front, a small flat radar panel on the turret side and a launcher firing a burst that meets an incoming missile in a small flash just short of the hull.")


def e_cyber(u):
    put(u, 'bStealPlans', 1)
    put(u, 'iBaseUpkeep', 3000)
    put(u, 'iEspionagePoints', 1000)


unit(type='UNIT_HZ_CYBER_OPERATIVE', name='Cyber Operative', src='UNIT_SPECIAL_AGENT',
     tech='TECH_CYBERWARFARE', cost=2005, combat=None,
     art=('ART_DEF_UNIT_GREAT_SPY', None), own_req=1, mesh=[], gsize=None,
     up=['UNIT_HZ_DEEP_COVER_OFFICER'], into=['UNIT_SPECIAL_AGENT'],
     edit=e_cyber,
     why='spy step Special Agent x81 -> Nanite Spy x125 (44 columns, gap rank 6), first of two steps; no edge from the Top Secret Agent (drop range 10 it would lose); adds bStealPlans; upkeep 1000 -> 3000 (Nanite Spy 10000)',
     pedia="By the late twentieth century much of what states wanted to keep secret lived on computer networks, and intelligence services built units to get into them. Such operators rarely travelled: they mapped foreign networks from their own desks, planted software in them and copied what they found. The best-known case came to light on 17 June 2010, when security researchers first reported Stuxnet, a computer worm written to reprogram the industrial controllers that ran uranium-enrichment centrifuges at Natanz in Iran. It was the first known malicious software built to spy on and sabotage industrial machinery. In the same year the United States Cyber Command, ordered in June 2009, reached its initial operational capability, and other countries set up similar commands.",
     help="A spy for the networked age, for human players (the AI never trains spies). Needs an intelligence agency in the city; besides the usual espionage it can investigate cities and steal plans. Upgrades to the deep-cover officer.",
     brief="A young intelligence officer in a plain dark jacket at a desk lit only by three monitors full of green and white code, a network map glowing on the largest screen.")


def e_deep(u):
    put(u, 'bStealPlans', 1)
    put(u, 'bSabotage', 1)
    put(u, 'iBaseUpkeep', 6000)
    put(u, 'iEspionagePoints', 1000)
    put(u, 'iMoves', 3)


unit(type='UNIT_HZ_DEEP_COVER_OFFICER', name='Deep-Cover Officer', src='UNIT_SPECIAL_AGENT',
     tech='TECH_MASS_SURVEILLANCE', cost=3385, combat=None,
     art=('ART_DEF_UNIT_SPECIAL_AGENT', None), own_req=1, mesh=[], gsize=None,
     up=['UNIT_NANITE_SPY'], into=[],
     edit=e_deep,
     why='second spy step x112 (Cyber Operative x98 -> Nanite Spy x125); adds bStealPlans, bSabotage; moves 2 -> 3; upkeep 6000',
     pedia="Most intelligence officers abroad work under official cover, as diplomats protected by immunity. A few live as private citizens of another country under invented identities, with no embassy to shield them if they are caught; Soviet and Russian services call them illegals. William Fisher, known as Rudolf Abel, ran Soviet agents from New York until his arrest there in 1957 and was exchanged on the Glienicke Bridge between West Berlin and Potsdam in 1962. On 27 June 2010 the FBI arrested ten Russian illegals who had lived for years in American suburbs; on 9 July they were flown to Vienna and exchanged for four prisoners. Biometric passports, first issued by Malaysia in 1998, together with databases and cameras everywhere, have made a false life ever harder to build.",
     help="A late spy for a world of cameras and biometric records, for human players (the AI never trains spies). Needs an intelligence agency; it can investigate cities, steal plans and sabotage production, and upgrades to the nanite spy.",
     brief="A middle-aged man in an ordinary grey raincoat walking past a wall of security cameras on a city street at dusk, his face half in shadow, a passport with a glowing chip in his hand.")


def e_darknet(u):
    put(u, 'iEspionagePoints', 7000)
    put(u, 'iBaseTrade', 280)
    put(u, 'iInsidiousness', 175)
    put(u, 'iMoves', 2)
    put(u, 'iBaseUpkeep', 15)
    put(u, 'PropertyManipulators', prop_block('PROPERTY_CRIME', 95, 48))
    put(u, 'UnitCombatMods', X('<UnitCombatMods>' + ''.join(
        '<UnitCombatMod><UnitCombatType>%s</UnitCombatType><iUnitCombatMod>%d</iUnitCombatMod></UnitCombatMod>' % (c, v)
        for c, v in (('UNITCOMBAT_SPECIES_AI', 250), ('UNITCOMBAT_HITECH', 200), ('UNITCOMBAT_ASSAULT_MECH', 200))) + '</UnitCombatMods>'))


unit(type='UNIT_HZ_DARKNET_SYNDICATE', name='Darknet Syndicate', src='UNIT_HACKER',
     tech='TECH_UBIQUITOUS_COMPUTING', cost=3245, combat=95,
     art=('ART_DEF_UNIT_HACKER', None), own_req=2, mesh=[], gsize=2,
     up=['UNIT_TECHNARCHIST'], into=['UNIT_HACKER'],
     edit=e_darknet,
     why='criminal step Hacker x98 -> Technarchist x127 (gap rank 7); values between Hacker and Technarchist; no edge from the Street Gang (its cargo would be lost)',
     pedia="Onion routing, developed at the United States Naval Research Laboratory in the mid-1990s to protect government communications, hides who is talking to whom by passing messages through a chain of relays, each of which knows only its neighbours. The Tor network that grew out of it, first released in 2002, protects journalists and dissidents, but its hidden services also host markets that are hard to trace. Silk Road, opened in February 2011, sold drugs for digital currency until the FBI shut it down in October 2013. Criminal groups also learned to extort money by locking their victims' files: the WannaCry ransomware of May 2017 reached some 200,000 computers in about 150 countries and disrupted hospitals of the British National Health Service.",
     help="A criminal network of the connected age (needs a black hat hideout): it raises crime where it hides and works against rival cities from the shadows. Hackers upgrade into it; it becomes the technarchist.",
     brief="Two hooded figures seen from behind in a dark room, faces lit blue by laptop screens covered in onion-shaped network diagrams and padlock symbols, a stack of servers blinking behind them.")


def e_drone(u):
    put(u, 'BonusType', 'BONUS_UNMANNED_AIRCRAFTS')
    put(u, 'iMoves', 5)
    put(u, 'iFirstStrikes', 3)
    put(u, 'iInvestigation', 175)
    put(u, 'iCaptureProbabilityModifier', 38)
    put(u, 'iCultureGarrison', 22)
    put(u, 'iBaseUpkeep', 15)
    put(u, 'iAsset', 22)
    put(u, 'iPower', 85)
    put(u, 'PropertyManipulators', prop_block('PROPERTY_CRIME', -48, -30))


unit(type='UNIT_HZ_DRONE_PATROL', name='Drone Patrol', src='UNIT_POLICE_MECH',
     tech='TECH_SKYROADS', cost=4315, combat=185, power=False,
     art=('ART_DEF_UNIT_RECON_DRONE', 0.16), own_req=1, mesh=[(2, 'ART_DEF_UNIT_RIOTPOLICE')], gsize=3,
     up=['UNIT_SENTINEL'], into=['UNIT_POLICE_MECH'],
     edit=e_drone,
     why='police step Police Mech x109 -> Sentinel x129 (20 columns, gap rank 9); crime -45/-28 -> -48/-30 (Sentinel -50/-32); gate bonus Mechs -> Unmanned Aircrafts',
     pedia="Police forces began to use small remotely piloted aircraft in the 2010s to search for missing people, map accident scenes and watch dangerous situations from a safe distance. On 22 October 2018 the police of Chula Vista, California, began sending drones from the roof of their headquarters to emergency calls, so that an aircraft often reached the scene before the first patrol car and could tell officers what they would find; by 2024 the programme had flown more than 20,000 missions. The method spread to other cities, and with it a public debate about privacy, recorded footage and how much watching from the air a free society should accept. A patrol of a later age pairs a few officers with a flight of such aircraft.",
     help="A police unit with its own aircraft (needs a police precinct and unmanned aircraft): it lowers crime in its city, investigates and catches criminals and sees through disguises. It fills the gap between the police mech and the sentinel.",
     brief="Two police officers in dark blue standing beside a patrol vehicle at night while a small quadcopter drone with a blue and red light hovers above them, a city street below.")


def e_tilt(u):
    put(u, 'iMoves', 5)
    put(u, 'iDropRange', 15)
    put(u, 'iNumHealSupport', 14)
    put(u, 'HealUnitCombatTypes', heal_block(35, 18, 31, 13))
    put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -41, -25))
    put(u, 'iWithdrawalProb', 28)
    put(u, 'iBaseUpkeep', 13)
    put(u, 'iAsset', 18)


unit(type='UNIT_HZ_TILTROTOR_MEDEVAC', name='Tiltrotor Medevac', src='UNIT_MODERN_MEDIVAC',
     tech='TECH_PERSONALIZED_HEALTH', cost=2625, combat=75,
     art=('ART_DEF_UNIT_UNMANNED_HELICOPTER', None), own_req=1, mesh=[], gsize=None,
     up=['UNIT_MEDEVAC_DROPSHIP'], into=['UNIT_MODERN_MEDIVAC'],
     edit=e_tilt,
     why='air healer step Modern Medevac x90 -> Medevac Dropship x119 (gap rank 8); every heal / disease value between the two',
     pedia="A tiltrotor takes off and lands like a helicopter, then tilts its rotors forward to cruise like an aeroplane, much faster than any helicopter. The V-22, first flown on 19 March 1989, entered service with the United States Marine Corps in 2007, and over Iraq and Afghanistan it carried wounded soldiers to hospital. Its speed mattered because of the idea of the golden hour, promoted by the surgeon R Adams Cowley, who led the Shock Trauma Center of the University of Maryland: the chance of saving a badly injured patient falls the longer definitive care is delayed. Researchers still argue about the exact window, but crews of air ambulances are trained to win every minute they can.",
     help="A faster air ambulance between the modern medevac helicopter and the medevac dropship: it heals units nearby, lowers disease in its city and can be dropped far from base. Needs a medical clinic or healthcare megacomplex.",
     brief="A grey tiltrotor aircraft with its two big rotors tilted halfway between up and forward, landing in a dusty clearing while medics carry a stretcher toward the open rear ramp marked with a red cross.")


def e_work(u):
    put(u, 'iWorkRate', 425)
    put(u, 'iMoves', 3)
    put(u, 'iBaseUpkeep', 6)


unit(type='UNIT_HZ_ROBOTIC_WORK_CREW', name='Robotic Work Crew', src='UNIT_WORKER_MODERN',
     tech='TECH_AUTONOMOUS_VEHICLES', cost=2000, combat=None,
     art=('ART_DEF_UNIT_MECHANIC', None), own_req=1, mesh=[(1, 'ART_DEF_UNIT_BULLDOZER')], gsize=2,
     up=['UNIT_WORKER_ANDROID'], into=['UNIT_WORKER_MODERN'],
     edit=e_work,
     why='worker step Modern Era Worker x82 -> Android Servitor x121 (Clones x113 need a cloning lab; gap rank 10); work rate 350 -> 425 (Clones 475, Android 500); moves 2 -> 3',
     pedia="From the 1990s satellite navigation began to steer earthmoving machines. A grader or bulldozer fitted with receivers and a digital design model could cut a slope to within a few centimetres without the surveyors' stakes that crews had used for centuries. Fully driverless machines came first to mining: in 2008 trials of autonomous haul trucks began at West Angelas, an iron-ore mine in the Pilbara of Western Australia, and in 2015 two mines in the same region became the first anywhere to move all their ore with driverless trucks. Survey drones, remote-controlled excavators and machines that print concrete walls layer by layer joined them, and the members of a work crew came to supervise machines more than drive them.",
     help="The worker between the modern era worker and the android servitor: it builds and improves faster and moves farther each turn, and needs no cloning laboratory.",
     brief="A driverless yellow bulldozer with a satellite antenna on a mast grading a road bed, while a worker in a hard hat and orange vest checks a tablet showing the digital terrain model.")


def e_quad(u):
    put(u, 'BonusType', 'BONUS_SERVICE_BOTS')
    drop(u, 'PrereqBonuses')
    subcombats_replace(u, 'UNITCOMBAT_WHEELED', None)
    subcombats_replace(u, 'UNITCOMBAT_MOTILITY_RIDING', 'UNITCOMBAT_MOTILITY_UNMANNED')
    put(u, 'iMoves', 4)
    put(u, 'iBaseUpkeep', 3)
    put(u, 'bCanMoveImpassable', 1)


unit(type='UNIT_HZ_QUADRUPED_SCOUT', name='Quadruped Scout', src='UNIT_UNMANNED_TRIKE',
     tech='TECH_BIOMIMETICS', cost=3300, combat=85,
     art=('ART_DEF_UNIT_SCOUT_DROID', 0.7), own_req=2, mesh=[], gsize=2,
     up=[], into=['UNIT_UNMANNED_TRIKE', 'UNIT_ACV'],
     edit=e_quad,
     why='recon step after Unmanned Trike x108 / ACV x108 (recon ends x108, gap rank 14); legs instead of wheels: crosses impassable ground, 4 moves, no tyre / fuel gate (service bots)',
     pedia="Wheels and tracks are efficient on roads but stop at rubble, stairs and steep broken ground, where animals walk with ease. Engineers who studied how animals keep their balance built legged robots in the hope of following soldiers anywhere. BigDog, begun in 2005 with funding from the United States Defense Advanced Research Projects Agency, could carry about 150 kilograms over rough ground and recover from slips on ice; its successor, the Legged Squad Support System, was tried by Marines during the RIMPAC exercise in July 2014. Both were shelved, chiefly because their engines could be heard hundreds of metres away. Quieter electric quadrupeds followed, used to inspect industrial plants, survey tunnels and walk ahead of human teams.",
     help="A legged scout robot that continues the recon line after the unmanned trike and the ACV: it crosses even impassable ground, sees camouflaged units and nearly always escapes from a lost fight.",
     brief="A four-legged robot the size of a large dog, grey with a sensor head, stepping over broken concrete and rubble in a ruined street, a red laser scan line sweeping ahead of it.")


def e_scf(u):
    put(u, 'iAirRange', 36)
    put(u, 'iEvasionProbability', 65)
    put(u, 'iBaseUpkeep', 21)


unit(type='UNIT_HZ_SWARM_COMMAND_FIGHTER', name='Swarm Command Fighter', src='UNIT_ORBITAL_FIGHTER',
     tech='TECH_FRICTIONLESS_FLIGHT', cost=5540, combat=215,
     art=('ART_DEF_UNIT_HYPERSONIC_FIGHTER', 0.52), own_req=1, mesh=[], gsize=None,
     up=['UNIT_HZ_DIRECTED_ENERGY_INTERCEPTOR'], into=['UNIT_ORBITAL_FIGHTER'],
     edit=e_scf,
     why='Transhuman air step (gap rank 5): Orbital Fighter x120 -> here x128 -> Directed-Energy Interceptor x138; air 180 -> 215, range 30 -> 36, evasion 60 -> 65',
     pedia="Fighter design in the twenty-first century turned from the single aircraft to the team. Small, cheap drones could scout, jam radars or act as decoys while a crewed fighter, or a larger drone, directed them. In October 2016 three F/A-18 Super Hornets over China Lake, California, released 103 Perdix micro-drones from their flare dispensers; the drones shared their decisions among themselves, formed up and carried out assigned tasks without being steered one by one. Several air forces then began programmes for uncrewed escorts, sometimes called loyal wingmen, to fly beside crewed fighters. The swarm command fighter carries the idea to its end: one aircraft, with its crew or its computer, leading dozens of expendable companions.",
     help="The air-superiority step after the orbital fighter: it intercepts enemy aircraft, escorts bombers and can strike ground targets. Upgrades to the directed-energy interceptor.",
     brief="A sleek dark-grey delta-winged fighter high above the clouds at sunrise, a loose cloud of small triangular drones spread out around it in formation.")


def e_bgb(u):
    put(u, 'iAirRange', 80)
    put(u, 'iBombRate', 40)
    put(u, 'iEvasionProbability', 55)
    put(u, 'iBaseUpkeep', 18)


unit(type='UNIT_HZ_BOOST_GLIDE_BOMBER', name='Boost-Glide Bomber', src='UNIT_ORBITAL_BOMBER',
     tech='TECH_SHIELDING', cost=6440, combat=180,
     art=('ART_DEF_UNIT_HYPERSONIC_RECON_PLANE', 0.5), own_req=1, mesh=[], gsize=None,
     up=[], into=['UNIT_ORBITAL_BOMBER'],
     edit=e_bgb,
     why='Transhuman bomber step after Orbital Bomber x120 (gap rank 5); air 150 -> 180, range 50 -> 80, bomb rate 35 -> 40, evasion 50 -> 55; heat shields = Shielding',
     pedia="A boost-glide aircraft is launched by a rocket to the edge of space and then skims back down through the upper atmosphere, using the lift of its body to stretch its range. In 1944 Eugen Saenger and Irene Bredt described such a rocket bomber, later known as the Silbervogel, that would skip along the top of the atmosphere for thousands of kilometres; it never went beyond studies and a mock-up. The United States Air Force's X-20 Dyna-Soar, a crewed boost-glide spaceplane, was under development from October 1957 until its cancellation in December 1963. The hardest problem was always heat: at such speeds the glider is wrapped in air hot enough to melt most metals, and only better heat shields made the idea practical.",
     help="The bombing step after the orbital bomber: very long range and heavy strikes against cities, defences and stacks of units.",
     brief="A black wedge-shaped glider with short swept wings diving through the thin upper atmosphere, its nose and wing edges glowing orange-white with heat, the curve of the Earth below.")


def e_sat(u):
    put(u, 'iMoves', 2)
    put(u, 'iNumHealSupport', 16)
    put(u, 'HealUnitCombatTypes', heal_block(42, 24, 36, 18))
    put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -50, -32))
    put(u, 'iBaseUpkeep', 16)
    put(u, 'iAsset', 22)


unit(type='UNIT_HZ_SUSPENDED_ANIMATION_TEAM', name='Suspended Animation Team', src='UNIT_MEDICAL_LAB_TECH',
     tech='TECH_CRYONICS', cost=4900, combat=100,
     art=('ART_DEF_UNIT_GREAT_DOCTOR', None), own_req=1, mesh=[(1, 'ART_DEF_UNIT_MEDICAL_LAB_TECH')], gsize=2,
     up=[], into=['UNIT_MEDICAL_LAB_TECH'],
     edit=e_sat,
     why='healer step after Medical Lab Technician x111 (no healer after x119, gap rank 8); heal 37+20 -> 42+24, disease -45/-28 -> -50/-32; no edge from the Medevac Dropship (it keeps its transport / drop role: an only upgrade target hides its source, CvCity::canTrain 2301)',
     pedia="A patient bleeding to death from a wound often dies before surgeons can close the injury. Emergency preservation and resuscitation tries to stop the clock. The team replaces the patient's blood with ice-cold salt solution and cools the body to about 10 degrees Celsius, where the cells need so little oxygen that surgeons gain roughly an hour to repair the damage before they warm the patient and restore the blood. Peter Safar and colleagues in Pittsburgh began testing the method on animals in the 1980s. A human trial was launched in Pittsburgh in 2014 and continued in Baltimore, where in November 2019 its leaders reported that patients had been treated. Teams trained in it would stretch the golden hour of trauma care.",
     help="The last and best healer of the Earth, after the medical lab technician: it heals units around it very fast and lowers disease in its city. Needs a healthcare megacomplex or a medical megatower level.",
     brief="A trauma team in blue scrubs around a patient on a stretcher wrapped in a frosted cooling blanket, a bank of pumps with tubes of pale cold fluid beside them, breath faintly visible in the cold room.")


def e_guard(u):
    put(u, 'iMoves', 2)
    put(u, 'iCityDefense', 25)
    put(u, 'iInterceptionProbability', 30)
    put(u, 'iBaseUpkeep', 11)


unit(type='UNIT_HZ_PLANETARY_GUARD', name='Planetary Guard', src='UNIT_SPECIAL_INFANTRY',
     tech='TECH_ATOMIC_SCALE_ENGINEERING', cost=8800, combat=280,
     art=('ART_DEF_UNIT_EXOARMORED_INFANTRY', 0.46), own_req=3, mesh=[], gsize=3,
     up=[], into=['UNIT_FERAL'],
     edit=e_guard,
     why='Stellar home guard, foot: continues the Super Soldier x124 (gap rank 3); no edge from Tesla Infantry, EMP SAM Infantry, Shockwave APC or Sentinel (collateral, anti-air, cargo, police roles: an only upgrade target hides its source, CvCity::canTrain 2301); +25 city defence like the Anthroid',
     pedia="Powered armour has been proposed for more than half a century and has always run into the same wall: power. General Electric's Hardiman, built between 1965 and 1971, was meant to let its wearer lift 340 kilograms, but it moved so violently that it was never switched on with a person inside. In 2013 the United States Special Operations Command launched TALOS, an armoured and powered suit for assault troops; it was wound up in 2019, largely because no power source light enough could run it through a whole mission. The home guards of a much later age are imagined as the answer to both problems: soldiers in suits built with atomic precision, light, strong and powered for days, who defend the cities of their own world.",
     help="The last foot soldier of the Earth: a strong city defender that can also take the field. Super soldiers upgrade into it.",
     brief="A soldier in sleek matte-white powered armour with a smooth visor standing guard on a city wall at dawn, a rifle held across the chest, the towers of a vast city behind.")


def e_dia(u):
    put(u, 'iFirstStrikes', 2)
    put(u, 'iBombardRate', 45)
    put(u, 'iBaseUpkeep', 151)


unit(type='UNIT_HZ_DIAMONDOID_TANK', name='Diamondoid Tank', src='UNIT_DREADNOUGHT',
     tech='TECH_ATOMIC_SCALE_ENGINEERING', cost=9100, combat=290,
     art=('ART_DEF_UNIT_HITECH_HOVERCRAFT', 0.5), own_req=1, mesh=[], gsize=None,
     up=[], into=['UNIT_DREADNOUGHT', 'UNIT_FUTURE_ARMOR', 'UNIT_STEALTH_ARMOR', 'UNIT_PLASMA_ARMOR', 'UNIT_DROID_TANK'],
     edit=e_dia,
     why='Stellar home guard, armour: every armour line ends x108-x129 (Dreadnought Armor x129; gap rank 3); 240 -> 290, bombard 40 -> 45',
     pedia="Diamond is the hardest natural material and conducts heat better than any other known solid, but for most of history it came only as small natural stones. In December 1954 a team at General Electric grew diamonds by a process that could be repeated, and from the 1950s chemists in the Soviet Union and the United States learned to deposit diamond from hot gases at low pressure, a method studied intensively around the world since the early 1980s. In his lecture There's Plenty of Room at the Bottom, given at the California Institute of Technology on 29 December 1959, Richard Feynman asked what could be done by arranging atoms one by one; later writers proposed diamondoid structures built in that way. Armour of such material would fulfil an old wish: harder and lighter at once.",
     help="The armoured step after dreadnought armor and every other late tank: the strongest tank of the Earth, ignoring city defences and terrain, bombarding defences and striking first.",
     brief="A low angular battle tank whose armour plates gleam clear and faceted like cut diamond over a dark frame, hovering slightly above a plain, its long gun pointing forward.")


def e_robot(u):
    # self-repair = the live promotion Nanoids (iSelfHealModifier 10; robots qualify), given free. The unit tag
    # iSelfHealModifier would work too (CvUnit::getSelfHealModifierTotal, CvUnit.cpp 35357) but no live unit uses it.
    put(u, 'FreePromotions', X('<FreePromotions><FreePromotion><PromotionType>PROMOTION_NANOIDS</PromotionType>'
                               '<bFreePromotion>1</bFreePromotion></FreePromotion></FreePromotions>'))
    put(u, 'iBaseUpkeep', 21)
    put(u, 'iInterceptionProbability', 20)      # the Assault Mech's interception and bombard: its only upgrade
    put(u, 'iBombardRate', 20)                  # target must not lose a role (coordinator 2026-11-15)


unit(type='UNIT_HZ_SELF_REPAIRING_WAR_ROBOT', name='Self-Repairing War Robot', src='UNIT_HITECH_ROBOT',
     tech='TECH_NANOMORPHIC_TROIDS', cost=9800, combat=340,
     art=('ART_DEF_UNIT_SIEGE_DROID', 0.9), own_req=1, mesh=[], gsize=None,
     up=[], into=['UNIT_HITECH_ROBOT', 'UNIT_ASSAULT_MECH'],
     edit=e_robot,
     why='Stellar home guard, robot: robot line ends with Hi-Tech Robot x131, mech line with Assault Mech x129 (gap rank 3); 290 -> 340; free promotion Nanoids (self-heal +10); interception 20 and bombard 20 of the Assault Mech, whose only upgrade it becomes',
     pedia="A machine in the field breaks down far from any workshop. In February 2001 researchers at the University of Illinois described a plastic that heals its own cracks: tiny capsules of liquid healing agent, about a tenth of a millimetre across, burst when a crack passes through them, and the liquid hardens when it meets a catalyst embedded in the material, giving back much of the original strength. Self-healing coatings, concretes and metals followed, and robotics researchers began to build soft machines that can seal cuts in their own skins. A combat robot made largely of such materials, and able to rebuild damaged parts from stores it carries, could keep fighting long after an older machine would have been hauled away for repair.",
     help="The robot step after the hi-tech robot and the assault mech: a powerful city attacker that repairs itself, healing faster than other units wherever it stands.",
     brief="A tall two-legged combat robot of dark metal standing in smoke, a gash in its armoured flank visibly closing up with a silvery flowing material, sensor lights glowing.")


def e_dei(u):
    put(u, 'iAirRange', 40)
    put(u, 'iEvasionProbability', 70)
    put(u, 'iBaseUpkeep', 21)


unit(type='UNIT_HZ_DIRECTED_ENERGY_INTERCEPTOR', name='Directed-Energy Interceptor', src='UNIT_ORBITAL_FIGHTER',
     tech='TECH_FUSION_SPACECRAFT', cost=8200, combat=260,
     art=('ART_DEF_UNIT_ORBITAL_FIGHTER', 0.55), own_req=1, mesh=[], gsize=None,
     up=[], into=[],
     edit=e_dei,
     why='Stellar home guard, air: Orbital Fighter x120 -> Swarm Command Fighter x128 -> here x138 (gap rank 3 and 5); air 260, range 40, evasion 70; compact fusion power = Fusion Spacecraft',
     pedia="The idea of shooting down missiles with light is nearly as old as the laser itself. The Airborne Laser, a Boeing 747 freighter carrying a megawatt-class chemical laser behind a turret in its nose, was built for the United States missile defence programme to destroy ballistic missiles while their rockets were still burning. On 11 February 2010, over the sea range off central California, it tracked a liquid-fuelled missile and destroyed it with its beam. The programme was cancelled in December 2011, largely because the laser would have needed many times its power to be fired from a safe distance, and its chemical fuel lasted for only about twenty shots before the aircraft had to land. An interceptor with a compact power source able to feed a strong electric laser would answer both objections.",
     help="The last air-superiority fighter of the Earth: it intercepts enemy aircraft with near certainty, is hard to shoot down and can strike ground targets.",
     brief="A slim silver interceptor aircraft at high altitude firing a thin straight beam of pale violet light from a nose turret at a distant missile trail, the dark blue sky of the stratosphere around it.")


def e_ars(u):
    put(u, 'iBombardRate', 45)
    put(u, 'iCollateralDamage', 90)
    put(u, 'iCollateralDamageLimit', 90)
    put(u, 'iCollateralDamageMaxUnits', 10)
    put(u, 'iBaseUpkeep', 4)


unit(type='UNIT_HZ_ARSENAL_SHIP', name='Arsenal Ship', src='UNIT_FUSION_BATTLESHIP',
     tech='TECH_MOLECULAR_ASSEMBLY', cost=10500, combat=185,
     art=('ART_DEF_UNIT_UNMANNED_DESTROYER', 0.65), own_req=1, mesh=[], gsize=None,
     up=[], into=['UNIT_FUSION_BATTLESHIP'],
     edit=e_ars,
     why='Stellar home guard, sea: continues the Fusion Battleship x129 (gap rank 3; the Fusion Cruiser and Destroyer keep their anti-air / missile roles, so no edge from them: an only upgrade target hides its source, CvCity::canTrain 2301); 150 -> 185, bombard 35 -> 45, collateral 80 -> 90 on up to 10 units; onboard munition making = Molecular Assembly',
     pedia="In the mid-1980s Vice Admiral Joseph Metcalf of the United States Navy proposed a warship that would be little more than a floating magazine: a low, simple hull packed with missiles and run by a small crew, firing at targets found by other ships and aircraft. The Navy took the idea up again in 1996 as the arsenal ship, planning as many as 500 vertical launch tubes in one hull, and the Defense Advanced Research Projects Agency paid contractors to design it, but Congress removed its funding in 1998. A home fleet of a much later age could revive the concept with a ship that makes its own munitions from stored feedstock while at sea, so that its magazines never run dry as it guards the coasts.",
     help="The last warship of the Earth's oceans, the successor of the fusion battleship: it bombards coastal defences and damages several enemy ships at once.",
     brief="A long, low grey warship with almost no superstructure, its flat deck covered in rows of hatches, several of them open and launching missiles on white smoke trails over a calm sea.")


# =========================================================================================================== build
LOST_UNIT_TAGS = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def x_of(tech):
    return int(TECHS[tech]['iGridX'])


def build():
    out = []
    for s in UNITS:
        t = s['type']
        u = strip_ns(copy.deepcopy(UNITS_LIVE[s['src']]))
        put(u, 'Type', t)
        put(u, 'Description', 'TXT_KEY_%s' % t)
        put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
        if child(u, 'Help') is None:
            child(u, 'Civilopedia').addnext(etree.Element('Help'))
        put(u, 'Help', 'TXT_KEY_%s_HELP' % t)
        put(u, 'PrereqTech', s['tech'])
        put(u, 'iCost', s['cost'])
        src = UNITS_LIVE[s['src']]
        if s['combat'] is not None:
            tag = 'iAirCombat' if child(src, 'iAirCombat') is not None and (child(src, 'iCombat') is None or child(src, 'Domain').text == 'DOMAIN_AIR') else 'iCombat'
            old = int(child(src, tag).text)
            put(u, tag, s['combat'])
            if s.get('power', True) and child(src, 'iPower') is not None:
                put(u, 'iPower', int(round(int(child(src, 'iPower').text) * s['combat'] / float(old))))
        if s['up']:
            put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', s['up']))
        elif child(u, 'UnitUpgrades') is not None:
            drop(u, 'UnitUpgrades')
        own = 'ART_DEF_%s' % t
        put(u, 'UnitMeshGroups', mesh_from(src, [(s['own_req'], own)] + list(s['mesh']), group_size=s['gsize'],
                                           melee=s['gsize'], ranged=None))
        s['edit'](u)
        # every Earth unit says so (guide 6); the clones all have it, assert rather than trust
        mc = child(u, 'MapCategoryTypes')
        assert mc is not None and [c.text for c in mc] == ['MAPCATEGORY_EARTH'], t
        out.append((s, u))
    return out


def merge_entries():
    """{live Type: [new unit types]} -> merge entries: Type, UnitUpgrades (lists unite), FormationType DEFAULT and the
    other tags a sparse merge would lose, restated with the live values."""
    want = {}
    for s in UNITS:
        for live in s['into']:
            want.setdefault(live, []).append(s['type'])
    if 'UNIT_SPY' not in want:
        want['UNIT_SPY'] = ['UNIT_HZ_INTELLIGENCER']     # guide 6, row MD: the merge edge Spy -> Intelligencer (round 2, UA)
    ents = []
    for live in sorted(want):
        src = UNITS_LIVE[live]
        e = etree.Element('UnitInfo')
        etree.SubElement(e, 'Type').text = live
        e.append(lst('UnitUpgrades', 'UnitType', want[live]))
        for tag in LOST_UNIT_TAGS:
            c = child(src, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        etree.SubElement(e, 'FormationType').text = 'FORMATION_TYPE_DEFAULT'
        # keep the schema order of the few tags
        kids = sorted(list(e), key=lambda c: POS[ln(c)])
        for c in kids:
            e.remove(c)
        for c in kids:
            e.append(c)
        old_up = [c.text for c in child(src, 'UnitUpgrades')] if child(src, 'UnitUpgrades') is not None else []
        ents.append((live, want[live], old_up, e))
    return ents


def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def esc(s):
    assert not re.search(r'[<>&%–—‘’“”]', s), s
    s.encode('ascii')
    return s


def cmt(s):
    assert '--' not in s, s
    s.encode('ascii')
    return s


def name_of(t):
    for s in UNITS:
        if s['type'] == t:
            return s['name']
    for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'research', 'r8-res-units', 'units_r8.tsv'),
                                 encoding='utf-8'), delimiter='\t'):
        if r['Type'] == t:
            return r['name']
    return t


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')


def main():
    built = build()
    mods = os.path.join(MD, 'Modules', 'Horizons')
    # units
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8 "Crescendo", batch MD: sixteen Earth units from the Information to the Stellar era, the late-game home guard among them. Generated by HorizonsDev/staging/MD/_work/gen_md.py - do not edit. Every unit is a copy of a live unit of the same role with the edits listed in notes_MD.md; every unit is MAPCATEGORY_EARTH. -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for s, u in built:
        out.append('\t\t<!-- %s: clone of %s; %s -->' % (s['name'], s['src'], cmt(s['why'])))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    write(os.path.join(mods, 'Horizons_MD_CIV4UnitInfos.xml'), out)
    # merge entries
    ents = merge_entries()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8, batch MD: upgrade edges from live units INTO the batch MD units (and the Spy -> Intelligencer edge of the round-8 guide). -->',
           '<!-- Sparse merge entries: CvUnitInfo::copyNonDefaults unites the UnitUpgrades lists (CopyNonDefaultsFromVector), so each live unit keeps its old upgrades and gains the new one. -->',
           '<!-- FormationType is restated as FORMATION_TYPE_DEFAULT so that the engine keeps the live value; CivilizationNames / ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier are restated verbatim where the live unit has them (ENGINE_FACTS_R8_UNITS 3.2 trap 1). -->',
           '<!-- Generated by HorizonsDev/staging/MD/_work/gen_md.py - do not edit. Do not add other tags: a restated tag replaces the live value. -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for live, new, old_up, e in ents:
        out.append('\t\t<!-- %s: upgrades %s + %s -->' % (name_of(live), ', '.join(old_up) or 'none', ', '.join(new)))
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    write(os.path.join(mods, 'zDepend_Horizons_MD_CIV4UnitInfos.xml'), out)
    # art defines
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 8, batch MD: unit art defines. Every model, animation and shadow is an existing one; only Type, Button and in some cases fScale are new. Generated by gen_md.py. -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for s, u in built:
        asrc, scale = s['art']
        a = strip_ns(copy.deepcopy(ARTS[asrc]))
        child(a, 'Type').text = 'ART_DEF_%s' % s['type']
        b = child(a, 'Button')
        if b is None:
            b = etree.SubElement(a, 'Button')
        b.text = 'Art/Interface/Buttons/Horizons/%s.dds' % s['type'][len('UNIT_'):].lower()
        if scale is not None:
            child(a, 'fScale').text = str(scale)
        out.append('\t\t<!-- %s: copy of %s (model %s)%s -->' % (s['name'], asrc, (child(a, 'NIF').text or '').strip(),
                                                                   '' if scale is None else ', fScale %s' % scale))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>']
    write(os.path.join(mods, 'Horizons_MD_CIV4ArtDefines_Unit.xml'), out)
    # text
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for s, u in built:
        for key, val in (('TXT_KEY_%s' % s['type'], s['name']), ('TXT_KEY_%s_PEDIA' % s['type'], s['pedia']),
                         ('TXT_KEY_%s_HELP' % s['type'], s['help'])):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>']
    write(os.path.join(MD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MD_CIV4GameText.xml'), out)
    # art requests
    rows = ['id\tkind\tsubject\tbrief']
    for s, u in built:
        rows.append('\t'.join(['hz_' + s['type'][len('UNIT_HZ_'):].lower(), 'icon', s['name'],
                               esc(s['brief'] + ' Unit button: one clear silhouette that reads at 64 pixels, no text.')]))
    write(os.path.join(MD, 'art_MD.tsv'), rows)
    # summary table for the notes
    rows = ['type\tname\tera\tx\ttech\tclone\tcombat\tcost\tcol_unit_median\tcol_REG\tupgrades\tfrom (merge)\tpedia_words']
    for s, u in built:
        x = x_of(s['tech'])
        c = COST.get(x, {})
        rows.append('\t'.join(map(str, [s['type'], s['name'], TECHS[s['tech']]['era'], x, s['tech'], s['src'],
                                        s['combat'] if s['combat'] is not None else '-', s['cost'],
                                        c.get('median_unit', ''), c.get('rule_REG', ''), ','.join(s['up']) or '-',
                                        ','.join(s['into']) or '-', len(s['pedia'].split())])))
    write(os.path.join(HERE, 'table_md.tsv'), rows)
    for r in rows:
        print(r)
    print('units: %d  merge entries: %d  art defines: %d' % (len(built), len(ents), len(built)))


if __name__ == '__main__':
    main()
