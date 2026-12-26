# -*- coding: ascii -*-
"""Generator for Horizons batch BM "Wardens" (round 9 "Firmament"): defence and safety buildings for orbital cities -
33 slot buildings (28 ordinary, 5 National Wonders) on the late technologies of ROUND9_GUIDE section 4 / 6.2.

    python gen_bm.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BM_CIV4BuildingInfos.xml          33 buildings
  XML\\GameText\\Modules\\Horizons\\Horizons_BM_CIV4GameText.xml  99 texts (name, pedia, strategy)
  art_BM.tsv                                                    33 icons + 5 National Wonder splashes
  notes_BM.md                                                   head (NOTES_HEAD below) + the table + the sources
  _work\\table_bm.md                                             the table alone
Edit here and re-run; never hand-edit the generated files.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BM))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402  (read-only tables: slot plan, cost table)

SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()

ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']

# Preparedness (round 8, batch YP; staging\YP\preparedness_block.md): the property is live and acts in space cities
# (its five good levels have no map category; YP's own three space source buildings exist) - so up to six of our
# buildings carry a constant source of 2 / 5 / 10. Switch off together with YP.
USE_PREPAREDNESS = True

# Slot moves (ROUND9_GUIDE 4: same era, within three cost columns; at most six). slot tech -> building tech
MOVES = {
    'TECH_ION_BEAMS': 'TECH_HZ_MACHINE_ETHICS',          # Nanotech 107 -> 106
    'TECH_PHASING': 'TECH_ANTIMATTER_ROCKETS',           # Stellar 135 -> 132
}
MOVE_REASONS = {
    'TECH_ION_BEAMS': 'Ion Beams already gives orbital cities three buildings (Cislunar Ion Cannon, Cislunar Space Junk '
                      'Removal, Zeus Cannon); its one honest warden subject, an ion-beam shepherd for debris, is the '
                      'live Space Junk Removal. Moved to Machine Ethics (cost column 106, cis_n 0): the review of '
                      'autonomous weapons is a defence subject that orbit lacks.',
    'TECH_PHASING': 'Phasing (a "fill" slot) is phase-shifting through matter - nothing a hard-science warden service '
                    'can honestly follow from. Moved to Antimatter Rockets (cost column 132, cis_n 1): the exclusion '
                    'lanes that keep a torch drive\'s exhaust off a habitat.',
}

# unit combats of the live units an orbital city can train (scan of Assets *UnitInfos*.xml, 2026-11-15; the city's
# free experience counts the unit's main combat type: CvCity.cpp getProductionExperience 3231-3235)
UC_NUCLEAR = 'UNITCOMBAT_NUCLEAR_SPACESHIP'      # Patrol Corvette, Escort Frigate, Strike Carrier, Attack Ship ...
UC_ANTIMATTER = 'UNITCOMBAT_ANTIMATTER_SPACESHIP'  # Bombardment Monitor, the flagships Goddard / Korolev / Tsiolkovsky
UC_ROBOT = 'UNITCOMBAT_ROBOT'                    # Cislunar / Deep Space / Planetary Infantry, Swarm Guardian
UC_HITECH = 'UNITCOMBAT_HITECH'                  # Boarding Marines (Nanoshielding), Void Marines
UC_LAW = 'UNITCOMBAT_LAW_ENFORCEMENT'            # Police Cutter, Constabulary Cutter
UC_HEALTH = 'UNITCOMBAT_HEALTH_CARE'             # Rescue Tender, Fleet Hospital Ship

WARDEN = 'SPECIALIST_HZ_WARDEN'                  # "Civil Warden" (round 8, batch YS; live)
INVESTIGATOR = 'SPECIALIST_INVESTIGATOR'

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; kind REG / NW; slot = the slot technology (SLOTS_R9.tsv); tech = MOVES.get(slot, slot)
# fx keys: defense bombard los adjdmg nuke recov alldef espdef | gold research culture esp | prod | happy health |
#          crime disease prep (per-turn sources) | flam (static property) | xp [(combat, n)] | spec [(type, n)] |
#          cmod (g, r, c, e) percent | milprod percent (infantry only - decision 21) | ucprod [(combat, percent)]
# real = True: the pedia tells real history (90-160 words); False: extrapolated (60-110 words)
SPEC = []


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('cats', ORBITAL)
    k['tech'] = MOVES.get(k['slot'], k['slot'])
    SPEC.append(k)


# ------------------------------------------------------------------------------------------------ NANOTECH (15)
B(key='HZ_KEYED_ARMOURY', kind='REG', name='Keyed Armoury', slot='TECH_BIOMETRIC_WARFARE', adv='ADVISOR_MILITARY',
  fx=dict(defense=10, crime=-15), flav=[('MILITARY', 4)], real=True,
  summary='+10 percent defence; crime -15 a turn',
  pedia="A weapon that fires only for its owner was a recurring idea of the late twentieth century: grips that read a "
        "fingerprint, rings that unlocked a trigger, chips that recognised a hand. New Jersey passed a law in 2002 that "
        "would have tied the state's handgun market to such guns once they were on sale, and the argument over it ran "
        "for nearly two decades. In a habitat the case is stronger than on Earth. The worst danger of a boarding is not "
        "the boarders' own arms but the station's, taken from a rack in the first minutes. A keyed armoury registers "
        "every weapon to the hands of trained wardens and militia; in any other grip it is inert metal. Arms that "
        "cannot be turned against their keepers are also arms that are seldom stolen.",
  strategy="Strengthens the city's defences and cuts crime, since its weapons are useless to thieves and boarders. A "
           "cheap first step for any habitat that may be attacked.",
  icon='A wall rack of compact sidearms, each grip glowing with a small green handprint lock. Steel grey, green and '
       'black.',
  src=['New Jersey Childproof Handgun Law, signed December 2002 (N.J. Stat. 2C:58-2.2 ff.); replaced in 2019 - '
       'Wikipedia "Smart gun", section New Jersey.'])

B(key='HZ_THERMAL_DECOY_FIELD', kind='REG', name='Thermal Decoy Field', slot='TECH_INVISIBILITY',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=5, bombard=8, espdef=5), flav=[('MILITARY', 4)], real=True,
  summary='+5 percent defence, +8 bombard defence, +5 espionage defence',
  pedia="Against the deep sky, which glows at less than three degrees above absolute zero, a habitat is a beacon: its "
        "radiators must throw away the heat of every machine and every person aboard, and no paint can hide that. What "
        "can be done is to confuse. Aircraft have dropped burning flares since the Vietnam War to draw heat-seeking "
        "missiles away from their engines. A thermal decoy field is the same idea on the scale of orbit: a cloud of "
        "inflatable shells and small heated panels drifting around the hull, each glowing like a radiator or a docking "
        "craft, so that an attacker's sensors see a dozen targets and cannot tell which one to strike.",
  strategy="Makes the city harder to bombard and a little harder to spy on. Build it when enemy warships can reach "
           "the habitat.",
  icon='A dark habitat ring surrounded by a dozen small glowing orange balloons and panels, all looking alike. Orange, '
       'black and deep blue.',
  src=['Cosmic microwave background temperature 2.725 K - NASA WMAP pages.',
       'Infrared countermeasure flares in use from the Vietnam War era - Wikipedia "Flare (countermeasure)".'])

B(key='HZ_ARRIVALS_QUARANTINE_DOCK', kind='REG', name='Arrivals Quarantine Dock', slot='TECH_PROTOTYPED_PATHOGENS',
  adv='ADVISOR_GROWTH',
  fx=dict(esp=10, health=1, disease=-20), flav=[('GROWTH', 3), ('ESPIONAGE', 2)], real=True,
  summary='+1 health, +10 espionage; disease -20 a turn',
  pedia="In 1377 the city of Ragusa, today Dubrovnik, ordered that travellers from places struck by plague spend "
        "thirty days apart before entering the town. In 1423 Venice turned the island of Santa Maria di Nazareth in "
        "its lagoon into a plague hospital and quarantine station, the Lazzaretto, and in 1448 it lengthened the wait "
        "to forty days, the quaranta giorni that gave quarantine its name. A habitat whose hundreds of "
        "thousands of people share one supply of air cannot be careless with arrivals. Its quarantine dock holds "
        "incoming crews and passengers in sealed suites, tests them, and keeps cargo from doubtful places out of the "
        "hull until it is cleared.",
  strategy="Keeps disease out of the city, adds a little health and lets the dock's inspectors report on who comes "
           "and goes. Worth having in any busy port habitat.",
  icon='A round docking port with a sealed glass antechamber, a red and white quarantine band painted around it. White, '
       'red and steel.',
  src=['Ragusa document of 1377 (trentine, thirty days); Venetian Senate prolonged the wait to 40 days in 1448 - '
       'Wikipedia "Quarantine", History (read 2026-11-15).',
       'Island of Santa Maria di Nazareth made a quarantine station and plague hospital in 1423 (full operation '
       'January 1424) - Wikipedia "Lazzaretto Vecchio" (read 2026-11-15). (Review: the Apollo quarantine of the '
       'first version is told by BS\'s Sample Receiving Facility on the same technology.)'])

B(key='HZ_HULL_CONSTABULARY', kind='REG', name='Hull Constabulary', slot='TECH_ELECTRIC_ARC_WEAPONRY',
  adv='ADVISOR_MILITARY',
  fx=dict(crime=-25, xp=[(UC_LAW, 2)], spec=[(WARDEN, 1)]), flav=[('MILITARY', 2), ('GROWTH', 3)], real=True,
  summary='crime -25 a turn; law-enforcement units trained here +2 experience; 1 Civil Warden slot',
  pedia="Law in space began as a matter of flags. The Outer Space Treaty of 1967 keeps every spacecraft under the "
        "jurisdiction of the state that registered it, and the agreement of 1998 between the partners of the "
        "International Space Station lets each of them apply its criminal law to its own nationals aboard. Neither was "
        "written for a city. A habitat of hundreds of thousands needs police of its own, and police of a particular "
        "kind: a stray shot inside a pressure hull can cut a cable, crack a window or wound someone three decks away. "
        "The hull constabulary carries electric stunners and nets instead of firearms, and trains as much in talking "
        "people down as in restraining them.",
  strategy="The habitat's own police: much less crime, a post for a Civil Warden, and better-trained police cutters. "
           "Build it as soon as the city grows past a few dozen citizens.",
  icon='A warden in a light pressure suit holding a short baton crackling with a blue electric arc, a hull corridor '
       'behind. Blue, white and grey.',
  src=['Outer Space Treaty 1967, Article VIII (jurisdiction and control over a registered object) - UNOOSA text.',
       'ISS Intergovernmental Agreement of 29 January 1998, Article 22 (criminal jurisdiction) - NASA / ESA text.'])

B(key='HZ_CUSTOMS_SCANNING_HALL', kind='REG', name='Customs Scanning Hall', slot='TECH_MASS_SURVEILLANCE',
  adv='ADVISOR_ECONOMY',
  fx=dict(gold=10, esp=15, espdef=10, crime=-10), flav=[('ESPIONAGE', 3), ('GOLD', 2)], real=True,
  summary='+10 gold, +15 espionage, +10 espionage defence; crime -10 a turn',
  pedia="Every crate that crosses a customs line hides what is inside it, and inspectors have never been able to open "
        "more than a few. From the 1990s ports began to look through containers instead, with X-ray and gamma-ray "
        "scanners large enough to take a whole truck. A United States law of 2007 demanded that every container "
        "shipped to the country be scanned in its foreign port by 2012; the deadline was put off again and again, "
        "because so much trade could not be slowed. A habitat has fewer doors and more reason to care what comes "
        "through them. Its scanning hall looks into every parcel at the docks, levies the duties, and catches what "
        "should not come aboard.",
  strategy="Customs duties, information on everyone who trades with the city, protection against foreign agents and "
           "less smuggling. Good in any habitat that trades.",
  icon='A cargo container sliding through a ring-shaped scanner, its contents shown as a glowing outline. Amber, '
       'steel and black.',
  src=['Implementing Recommendations of the 9/11 Commission Act of 2007, section 1701: 100 percent scanning of US-bound '
       'containers by July 2012; extended repeatedly - US GAO reports; Wikipedia "Container Security Initiative".'])

B(key='HZ_ACOUSTIC_FIRE_BRIGADE', kind='REG', name='Acoustic Fire Brigade', slot='TECH_ACOUSTIC_WEAPONRY',
  adv='ADVISOR_GROWTH',
  fx=dict(happy=1, health=1, flam=-20), flav=[('GROWTH', 5)], real=True,
  summary='+1 happiness, +1 health; flammability -20',
  pedia="Fire is the oldest fear of anyone who lives in a sealed vessel. In February 1997 an oxygen generator burst "
        "into flame aboard the Mir station, and the six people aboard fought it in thick smoke wearing masks. "
        "Experiments on the International Space Station have since shown that flames without gravity creep and "
        "smoulder in ways no fire brigade on Earth expects, and water and foam do not fall in free fall: they float. "
        "In 2012 an American defence research programme reported that loudspeakers set on either side of a small "
        "fire could put it out with sound alone, by thinning the layer of burning vapour around the flame. An acoustic "
        "brigade puts out fires with sound and leaves nothing behind to drift in the air.",
  strategy="Lowers the risk of fire and makes the habitat a calmer, healthier place. A sensible early building for a "
           "growing hull.",
  icon='A firefighter in a white pressure suit aiming a wide horn-shaped emitter at a small curling flame, sound rings '
       'spreading. White, red and blue.',
  src=['Mir fire of 23 February 1997 (lithium perchlorate oxygen candle), six people aboard - Wikipedia "Mir", '
       'Mishaps; NASA Shuttle-Mir history.',
       'Flame Extinguishment Experiment (FLEX) on the ISS, from 2009 - NASA Glenn.',
       'DARPA Instant Fire Suppression programme (from 2008), Phase II results released 2012: two speakers on either '
       'side of a small fire put it out; the acoustic field thins the flame boundary layer - Firehouse / Gizmodo '
       'coverage of the DARPA release (search 2026-11-15). (Review: the George Mason student extinguisher of 2015 was '
       'removed - only a student paper could be found.)'])

# Review 2026-11-15: was "Hardened Command Post" (Starfish Prime, solar storms, Cheyenne Mountain) - the same subject
# and facts as BG's Pulse-Hardened Keep and Bastion Charter; new subject on the same technology: emanation screening.
B(key='HZ_SCREENED_COMMAND_POST', kind='REG', name='Screened Command Post', slot='TECH_ELECTROMAGNETIC_FIELD_SHIELDING',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=10, bombard=5, espdef=15), flav=[('MILITARY', 4), ('ESPIONAGE', 1)], real=True,
  summary='+10 percent defence, +5 bombard defence, +15 espionage defence',
  pedia="Every working machine leaks its secrets as faint radio noise. During the Second World War the Bell System "
        "found that a teleprinter cipher machine it had supplied to the American forces gave off pulses that could be "
        "picked up at a distance and read as plain text, and the American government began the long, secret effort "
        "later known as TEMPEST to screen its own equipment. In 1985 a Dutch engineer showed in an open paper that the "
        "picture on an ordinary computer screen could be rebuilt from a distance with little more than a modified "
        "television set. A habitat's command post sits behind electromagnetic screens and filtered lines, so that an "
        "enemy listening outside the hull hears nothing of the orders given inside.",
  strategy="Strengthens the city's defences and keeps its orders hidden from enemy agents. The Continuity Directorate "
           "must be built where one stands.",
  icon='A dim command room lined with fine copper mesh, a glowing plotting table at its centre and faint field lines '
       'stopping at the walls. Copper, blue and black.',
  src=['Bell System 131-B2 mixer, a teleprinter cipher device supplied to the US military in the Second World War, '
       'found to radiate recoverable plaintext; origin of TEMPEST (emanation security) - Wikipedia "Tempest '
       '(codename)" (read 2026-11-15).',
       'W. van Eck, "Electromagnetic radiation from video display units: an eavesdropping risk?", Computers and '
       'Security 4 (1985): first unclassified analysis, display rebuilt with cheap equipment including a television '
       'set - same page.'])

B(key='HZ_AUTOMATIC_HATCH_NETWORK', kind='REG', name='Automatic Hatch Network', slot='TECH_NANOELECTRONICS',
  adv='ADVISOR_GROWTH',
  fx=dict(health=1, prep=5, flam=-10), flav=[('GROWTH', 4)], real=True,
  summary='+1 health; Preparedness +5 a turn; flammability -10',
  pedia="On 25 June 1997 an unmanned Progress supply ship struck the Spektr module of the Mir station during a docking "
        "test and holed it. The crew had to cut the cables running into the module before they could close its hatch "
        "and save the rest of the station, in minutes they barely had. Every space station since has been built so "
        "that its modules can be sealed off from one another. A habitat carries the same rule down to every corridor: "
        "each hatch has its own small controller and its own sense of pressure, closes by itself when the air begins "
        "to move the wrong way, and opens again only for those who are safe on the far side.",
  strategy="Makes the habitat readier for disaster and less prone to fire. Build it early: a breach is the commonest "
           "emergency of life in a hull.",
  icon='A round corridor hatch swinging shut on its own, a small green status light above it turning red. Steel, red '
       'and green.',
  src=['Progress M-34 collision with Spektr, 25 June 1997; crew cut cables to close the hatch - Wikipedia "Mir", '
       'Mishaps; NASA Shuttle-Mir history.'])

B(key='HZ_PUNCTURE_REPAIR_SWARM', kind='REG', name='Puncture Repair Swarm', slot='TECH_NANOROBOTICS',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=5, recov=25, health=1), flav=[('MILITARY', 2), ('GROWTH', 2)], real=True,
  summary='+5 percent defence, damaged defences recover 25 percent faster; +1 health',
  pedia="In August 2018 the crew of the International Space Station noticed a slow fall of pressure and tracked it to "
        "a hole about two millimetres wide in the wall of a docked Soyuz capsule. They sealed it by hand, first with "
        "tape and then with an epoxy sealant. Most leaks in space come from smaller wounds - the strikes of grains of dust and debris that travel "
        "faster than any bullet. A habitat has too much hull for anyone to watch. Its repair swarm is a store of tiny "
        "machines spread through the walls; when air starts to whistle through a puncture they crowd into it, bind "
        "together and harden into a patch long before a person could reach the spot.",
  strategy="Adds to the city's defences and lets them recover faster after a bombardment, and keeps the air clean. "
           "Most useful in a habitat under siege.",
  icon='A swarm of glittering specks converging on a small star-shaped hole in a hull plate. Silver, black and blue.',
  src=['ISS air leak traced to a 2 mm hole in the orbital module of Soyuz MS-09, August 2018; Kapton tape first, '
       'then an epoxy-sealant repair kit - Wikipedia "Soyuz MS-09" (read 2026-11-15; the first version\'s "gauze" '
       'is not in the source).'])

B(key='HZ_MILITIA_DRILL_HALL', kind='REG', name='Militia Drill Hall', slot='TECH_WARMACHINES', adv='ADVISOR_MILITARY',
  fx=dict(defense=8, xp=[(UC_ROBOT, 3)]), flav=[('MILITARY', 5)], real=True,
  summary='+8 percent defence; robot units (station infantry, guardians) trained here +3 experience',
  pedia="Switzerland has long kept a militia army: most of its soldiers are citizens who train for a few weeks a year "
        "and then go back to their work. A habitat is in the same position as a small mountain state. It can never "
        "keep a standing army large enough to match a great power, but almost every adult knows the hull, its "
        "corridors, its airlocks and its weak points. The drill hall trains them in powered suits and in handling the "
        "station's defence robots, so that in an emergency a working city can become a garrison within hours.",
  strategy="Better station infantry and guardian robots, and a stronger city. Build it where the habitat must defend "
           "itself.",
  icon='Citizens in work overalls and light helmets drilling in ranks in a hall under a habitat emblem, a guardian '
       'robot beside them. Olive, steel and white.',
  src=['Swiss militia principle (Federal Constitution of 1999, Article 58) - Swiss Armed Forces; Wikipedia "Swiss '
       'Armed Forces".'])

B(key='HZ_WEAPONS_AUTONOMY_BOARD', kind='REG', name='Weapons Autonomy Board', slot='TECH_ION_BEAMS',
  adv='ADVISOR_CULTURE',
  fx=dict(esp=10, happy=2, espdef=5), flav=[('GROWTH', 3), ('MILITARY', 2)], real=True,
  summary='+2 happiness, +10 espionage, +5 espionage defence',
  pedia="Habitat defences must react faster than people can: a missile or a debris cloud closes the last thousand "
        "kilometres in seconds. That puts the decision to fire into the hands of machines, a question that troubled "
        "Earth's governments from the early twenty-first century. In November 2012 the United States Department of "
        "Defense issued a directive requiring that autonomous weapons allow commanders appropriate levels of human "
        "judgment over the use of force, and from 2017 a group of government experts met in Geneva under the "
        "Convention on Certain Conventional Weapons to debate limits. The habitat's board reviews every armed system "
        "before it is switched on, sets what it may engage alone, and answers to the habitat's council for every shot.",
  strategy="Citizens trust defences that answer to them: more happiness and a little espionage. A good choice for a "
           "large habitat that is starting to feel its size.",
  icon='A round council table under a hanging model of a defence turret, one hand raised in a vote. Wood brown, steel '
       'and gold.',
  src=['US DoD Directive 3000.09 "Autonomy in Weapon Systems", 21 November 2012 ("appropriate levels of human judgment '
       'over the use of force") - DoD issuances.',
       'CCW Group of Governmental Experts on lethal autonomous weapons systems, first session November 2017, Geneva - '
       'UNODA.'])

B(key='HZ_RESCUE_COORDINATION_CENTRE', kind='NW', name='Rescue Coordination Centre', slot='TECH_ORBITAL_FLIGHT',
  adv='ADVISOR_GROWTH',
  fx=dict(happy=2, health=2, prep=10, xp=[(UC_HEALTH, 2)], spec=[(WARDEN, 2)]), flav=[('GROWTH', 7)],
  real=True,
  summary='National Wonder: +2 happiness, +2 health; Preparedness +10 a turn; 2 Civil Warden slots; rescue and '
          'hospital ships trained here +2 experience',
  pedia="The Outer Space Treaty of 1967 called astronauts envoys of mankind, and the Rescue Agreement of 1968 bound "
        "its parties to help any crew in distress or landed by accident, and to send them home. At sea the same duty "
        "was organised by the Hamburg convention of 1979, which divided the oceans into search and rescue regions, "
        "each with a coordination centre that takes every distress call and sends whatever ship is nearest. Space "
        "needs the same, but in three dimensions and with orbits instead of currents. The Rescue Coordination Centre "
        "keeps the plot of every craft and hull within the nation's reach, works out who can arrive first, and trains "
        "the crews who go.",
  strategy="Makes its habitat readier for disaster, happier and healthier, gives posts for two Civil Wardens and "
           "better-trained rescue ships. A National Wonder.",
  icon='An emblem of a lifebuoy ring around a small orbit ellipse and a star. Orange, white and navy.',
  splash='A circular operations room in orbit, its walls one great display of glowing orbits and craft icons, '
         'controllers in headsets at a ring of desks while a rescue tug launches outside the window. Navy, orange and '
         'white.',
  src=['Outer Space Treaty 1967, Article V (astronauts as envoys of mankind) - UNOOSA.',
       'Agreement on the Rescue of Astronauts, the Return of Astronauts and the Return of Objects Launched into Outer '
       'Space, 22 April 1968 - UNOOSA.',
       'International Convention on Maritime Search and Rescue, Hamburg, 27 April 1979 (SAR regions, rescue '
       'coordination centres) - IMO.'])

B(key='HZ_PASSIVE_SENSOR_PICKET', kind='REG', name='Passive Sensor Picket', slot='TECH_CLOAKING',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=8, los=1, esp=10, espdef=10), flav=[('MILITARY', 3), ('ESPIONAGE', 2)], real=False,
  summary='+8 percent defence, +1 sight, +10 espionage, +10 espionage defence',
  pedia="An active radar announces itself: every pulse it sends tells an enemy where it is. Passive sensors only listen. "
        "They pick up the heat of a drive, the glint of sunlight off a hull, the faint radio noise of a ship's "
        "machinery, or the shadow it casts across the stars behind it. A picket of small, silent platforms flying a "
        "few thousand kilometres around a habitat gives warning of craft that are trying not to be seen, and gives an "
        "attacker nothing to aim at.",
  strategy="Sees farther and catches stealthy ships and agents. Build it when cloaked enemies are about.",
  icon='A small dark disc-shaped sensor platform with a wide lens, faint stars behind it and a dim ship outline in the '
       'distance. Black, violet and silver.',
  src=[])

B(key='HZ_OUTBREAK_ISOLATION_RING', kind='REG', name='Outbreak Isolation Ring', slot='TECH_DYSTOPIA_PATHOGENS',
  adv='ADVISOR_GROWTH',
  fx=dict(health=2, disease=-30), flav=[('GROWTH', 5)], real=True,
  summary='+2 health; disease -30 a turn',
  pedia="In February 2020 the cruise ship Diamond Princess was held in quarantine at Yokohama with some 3,700 people "
        "aboard while a new coronavirus spread through its shared air and corridors; about seven hundred of them were "
        "infected before all had been taken ashore. A habitat is that ship a hundred times over. It cannot send its people "
        "ashore, so it must be able to cut a part of itself off. The isolation ring is a section of hull with its own "
        "air, water and kitchens, linked to the rest of the habitat only through sealed locks, where the sick and those "
        "who have been near them can live for weeks without sharing a breath with the city.",
  strategy="A strong defence against disease, and better health. Build it in a crowded habitat before an epidemic, not "
           "during one.",
  icon='A separate small ring section of a habitat held apart by sealed locks, tinted pale green. Pale green, white and '
       'steel.',
  src=['Diamond Princess quarantine at Yokohama, February 2020, 3,711 aboard, 712 infected - Wikipedia "COVID-19 '
       'pandemic on Diamond Princess".'])

B(key='HZ_HABITAT_CIPHER_BUREAU', kind='NW', name='Habitat Cipher Bureau', slot='TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY',
  adv='ADVISOR_MILITARY',
  gates=[('PrereqInCityBuildings', 'BUILDING_HZ_CUSTOMS_SCANNING_HALL')],
  fx=dict(esp=40, espdef=30, cmod=(0, 0, 0, 5), spec=[(INVESTIGATOR, 2)]), flav=[('ESPIONAGE', 6)], real=True,
  summary='National Wonder: +40 espionage, +5 percent espionage, +30 espionage defence, 2 Investigator slots; needs a '
          'Customs Scanning Hall',
  pedia="In 1994 the mathematician Peter Shor showed that a working quantum computer could break the ciphers that "
        "protect most of the world's communications. It took thirty years for the answer to become standard: in August "
        "2024 the United States National Institute of Standards and Technology published its first ciphers designed to "
        "resist quantum attack, built on mathematical problems that quantum machines are not known to solve. Codes have "
        "always been a contest between bureaus: the code-makers who set a nation's ciphers and the code-breakers who "
        "read its rivals'. The Cipher Bureau is both for a spacefaring nation. It chooses and changes the keys of its "
        "fleets, envoys and habitats, sets its own code-breakers on them before anyone else can, and listens to the "
        "traffic of everyone else.",
  strategy="The nation's code-makers and code-breakers: much espionage, strong protection against enemy agents and two "
           "Investigator posts. A National Wonder that needs a Customs Scanning Hall in its city.",
  icon='An emblem of a key whose bit is a lattice of points, inside a ring. Gold, black and teal.',
  splash='A quiet dim hall inside a habitat, rows of analysts before screens of scrolling lattices of numbers, a '
         'great vault door at the far end. Teal, gold and black.',
  src=['P. W. Shor, "Algorithms for quantum computation: discrete logarithms and factoring", FOCS 1994.',
       'NIST FIPS 203, 204 and 205, published 13 August 2024 - NIST news release.'])

# ------------------------------------------------------------------------------------------------ TRANSHUMAN (10)
B(key='HZ_CRYOGENIC_QUENCH_BRIGADE', kind='REG', name='Cryogenic Quench Brigade', slot='TECH_FROST_BEAMS',
  adv='ADVISOR_GROWTH',
  fx=dict(defense=5, happy=1, flam=-25), flav=[('GROWTH', 3), ('MILITARY', 1)], real=True,
  summary='+5 percent defence, +1 happiness; flammability -25',
  pedia="Superconducting magnets keep their power only while liquid helium holds them close to absolute zero. On 19 "
        "September 2008, nine days after the Large Hadron Collider at CERN first sent beams around its ring, a faulty "
        "joint between two magnets melted; the electric arc punctured the helium system and about six tonnes of helium "
        "escaped into the tunnel, damaging dozens of magnets and stopping the machine for more than a year. A late "
        "habitat is full of such machines: magnetic shields, power stores, drives and coolers. Its quench brigade is "
        "trained for their accidents - flash-boiling cryogens, cold burns, compartments suddenly empty of oxygen - and "
        "smothers fires under blankets of cold inert gas.",
  strategy="A fire and accident brigade for the habitat's great machines: much less risk of fire and a calmer city. "
           "Build it as the hull fills with heavy machinery.",
  icon='Firefighters in silver suits spraying a white cloud of frost over a glowing magnet coil. Silver, white and '
       'icy blue.',
  src=['LHC incident of 19 September 2008 (first beams 10 September), faulty bus connection between two magnets, '
       'helium released into the tunnel, up to 24 dipoles and 5 quadrupoles to repair - CERN "CERN releases analysis '
       'of LHC incident" (read 2026-11-15); about six tonnes of helium lost - Physics World; beams again November 2009.'])

# Review 2026-11-15: was "Whipple Bumper Yard" (Whipple 1947, ISS bumpers) - the subject and facts of BQ's World Wonder
# "The Great Whipple Shield"; new subject on the same technology: civil defence shelters (guide 6.2).
B(key='HZ_CIVIL_DEFENCE_SHELTERS', kind='REG', name='Civil Defence Shelters', slot='TECH_SHIELDING',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=13, bombard=10), flav=[('MILITARY', 5)], real=True,
  summary='+13 percent defence, +10 bombard defence',
  pedia="In 1963 Switzerland passed a law that every new home must have a shelter against bombs and fallout, or its "
        "builder must pay towards a public one, and the country now holds roughly as many shelter places as it has "
        "people. A habitat cannot send its people into the countryside, so it must do the same inside its own hull. "
        "Shielding made such shelters worth building: each district keeps rooms behind thick layers of water, metal "
        "and field screens, stocked with air, water and food, where its people can wait out a bombardment or a breach "
        "while the wardens fight. Drills are held twice a year, and every child knows the way.",
  strategy="Shelters for every citizen: the city is harder to take and suffers less from bombardment. Build it in "
           "habitats within reach of enemy warships.",
  icon='A thick round shelter door standing open in a corridor wall, a green shelter sign above it and rows of bunks '
       'inside. Green, steel and white.',
  src=['Swiss Federal Law of 4 October 1963 on civil protection constructions: a shelter in every new dwelling, or a '
       'replacement fee; about 9 million shelter places for about 8.8 million people - swissinfo.ch and iamexpat.ch '
       'reports (search 2026-11-15).'])

B(key='HZ_SYNTHETIC_WARDEN_CORPS', kind='REG', name='Synthetic Warden Corps', slot='TECH_SAPIENTROIDS',
  adv='ADVISOR_MILITARY',
  fx=dict(crime=-20, xp=[(UC_ROBOT, 2)], spec=[(WARDEN, 1)]), flav=[('MILITARY', 3), ('GROWTH', 2)], real=True,
  summary='crime -20 a turn; robot units trained here +2 experience; 1 Civil Warden slot',
  pedia="After the Fukushima Daiichi accident of March 2011, when no robot could do the work that people could not "
        "survive, an American defence research agency ran a robotics challenge from 2012 to 2015 for machines that "
        "could drive a vehicle, open doors, climb ladders and turn valves in a ruined plant. The winners were slow and "
        "clumsy. The sapient machines of the Transhuman era are neither, and they do not need to breathe. The Synthetic "
        "Warden Corps enlists them as rescuers, guards and keepers of the peace in places too cold, too hot or too "
        "airless for people, under the same oath and law as the human wardens.",
  strategy="Less crime, a Civil Warden post and better-trained robot units. Useful in every large habitat.",
  icon='A slender humanoid robot in a warden\'s orange vest standing in an airlock, helmet-free. Orange, white and '
       'steel.',
  src=['DARPA Robotics Challenge, 2012-2015, prompted by Fukushima Daiichi (March 2011) - DARPA programme pages.'])

B(key='HZ_LASER_POINT_DEFENCE_RING', kind='REG', name='Laser Point-Defence Ring',
  slot='TECH_HZ_DIRECTED_ENERGY_DEFLECTION', adv='ADVISOR_MILITARY',
  fx=dict(defense=13, bombard=10, adjdmg=10), flav=[('MILITARY', 6)], real=True,
  summary='+13 percent defence, +10 bombard defence; enemy units next to the city take 10 percent damage each turn',
  pedia="In 2014 the United States Navy mounted an experimental laser weapon on the ship USS Ponce in the Persian Gulf "
        "and used it to burn small drones and boats. Lasers have one great virtue for defence in space: their shot "
        "arrives at the speed of light and needs no ammunition, only power and a way to throw off heat. A ring of beam "
        "directors around a habitat watches every approach and burns out the guidance of a missile or the engine of a "
        "boarding craft in the last seconds before it arrives. It is the inner layer of a habitat's "
        "defence: it cannot stop a fleet, but it can make sure that little of what is fired gets through.",
  strategy="Strong defence that also damages enemy ships lying next to the city; build it in frontier habitats. The "
           "Picket Fleet Academy must be built where one stands.",
  icon='A ring of small turret mirrors around a habitat hub, one firing a thin red beam at a distant missile. Red, '
       'steel and black.',
  src=['Laser Weapon System (LaWS) aboard USS Ponce, deployed 2014, tested against drones and small boats - US Navy '
       '/ Office of Naval Research releases.'])

B(key='HZ_ABLATIVE_HULL_ARMOUR', kind='REG', name='Ablative Hull Armour', slot='TECH_THERMAL_NEGATION',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=8, bombard=13, flam=-10), flav=[('MILITARY', 5)], real=False,
  summary='+8 percent defence, +13 bombard defence; flammability -10',
  pedia="The heat shields of the Apollo capsules were not meant to survive. They were made of a resin that charred, "
        "melted and boiled away as the capsule fell back from the Moon, carrying the heat of re-entry off with it. "
        "Armour against beam weapons works the same way. A laser that strikes a habitat's outer hull meets a layer "
        "that turns to gas and soot, and that cloud scatters and swallows the rest of the beam. Thermal negation gives "
        "the layer enough capacity to absorb a long burn and to spread its heat around the hull before it reaches "
        "anything that matters.",
  strategy="Protects the city against bombardment and beam weapons and lowers the risk of fire. Build it where enemy "
           "warships can reach the habitat.",
  icon='A section of dark hull plating with a glowing scorched patch where a beam struck, wisps of vapour rising. '
       'Charcoal, orange and white.',
  src=['Apollo command module heat shield of AVCOAT ablative resin - NASA history pages.'])

B(key='HZ_DEBRIS_CATALOGUE_OFFICE', kind='REG', name='Debris Catalogue Office',
  slot='TECH_HZ_ORBITAL_DEBRIS_REMEDIATION', adv='ADVISOR_MILITARY',
  fx=dict(bombard=5, los=1, esp=10, prep=5), flav=[('MILITARY', 2), ('GROWTH', 3)], real=True,
  summary='+5 bombard defence, +1 sight, +10 espionage; Preparedness +5 a turn',
  pedia="In 1978 the NASA scientists Donald Kessler and Burton Cour-Palais warned that collisions between objects in "
        "low orbit could become self-sustaining, each crash making fragments that cause more crashes. Two events made "
        "the warning real: in January 2007 China destroyed one of its own weather satellites with a missile, and in "
        "February 2009 the American communications satellite Iridium 33 and the dead Russian satellite Kosmos-2251 "
        "collided by accident. Each left thousands of tracked fragments. The debris catalogue office keeps the list of "
        "every object large enough to see, works out its path days ahead, and warns habitats and ships to move before "
        "anything comes too close.",
  strategy="Readiness for disaster, a wider view and a little espionage. The Earthguard Directorate must be built where "
           "one stands.",
  icon='A dark globe surrounded by thousands of tiny dots on tracked orbit lines, one pair circled in red. Black, white '
       'and red.',
  src=['D. J. Kessler and B. G. Cour-Palais, "Collision frequency of artificial satellites: the creation of a debris '
       'belt", Journal of Geophysical Research 83 (1978).',
       'Chinese anti-satellite test on Fengyun-1C, 11 January 2007 - Wikipedia "2007 Chinese anti-satellite missile '
       'test".',
       'Iridium 33 / Kosmos-2251 collision, 10 February 2009 - Wikipedia "2009 satellite collision".'])

B(key='HZ_BOARDING_DRILL_HALL', kind='REG', name='Boarding Drill Hall', slot='TECH_NANOSHIELDING',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=8, xp=[(UC_HITECH, 3)]), flav=[('MILITARY', 5)], real=True,
  summary='+8 percent defence; marines (high-tech units) trained here +3 experience',
  pedia="Marines - soldiers trained to fight from ships - are as old as navies; England raised its first regiment of "
        "them in 1664. Fighting inside a spacecraft is harder than anything they knew. There is no up or down, every "
        "wall carries air, power or water, and a hatch can be held by one person against many. Armour of nanoshielding "
        "at last made it possible to send people through a breach without losing them in the first second. The drill "
        "hall is a full-sized maze of corridors, airlocks and compartments, kept at every pressure from full air to "
        "vacuum, in which boarding marines train for the attack and the defence of a hull.",
  strategy="Better-trained Boarding and Void Marines, and a stronger city. Build it in the habitat that trains your "
           "marines.",
  icon='Armoured marines in sleek suits floating through a hatch into a dark corridor, lights on their helmets. Steel, '
       'amber and black.',
  src=['Duke of York and Albany\'s Maritime Regiment of Foot, raised 28 October 1664 - Royal Navy / Wikipedia "Royal '
       'Marines".'])

B(key='HZ_EARTHGUARD_DIRECTORATE', kind='NW', name='Earthguard Directorate', slot='TECH_PLANETARY_DEFENSES',
  adv='ADVISOR_MILITARY',
  gates=[('PrereqInCityBuildings', 'BUILDING_HZ_DEBRIS_CATALOGUE_OFFICE')],
  fx=dict(defense=20, bombard=15, alldef=10, prep=10, xp=[(UC_NUCLEAR, 3)]), flav=[('MILITARY', 8)], real=True,
  summary='National Wonder: +20 percent defence, +15 bombard defence; +10 percent defence in every city of the '
          'empire, Earth included; Preparedness +10 a turn; nuclear-drive warships trained here +3 experience; needs '
          'a Debris Catalogue Office',
  pedia="On 15 February 2013 a stone about eighteen metres wide exploded in the air above Chelyabinsk in Russia; its "
        "shock wave broke windows across the city, and about 1,500 people needed medical help, most of them cut by "
        "flying glass. Nobody had seen it coming. Astronomers "
        "had urged a survey to find the larger objects that cross Earth's orbit since a NASA report of 1992, and on 26 "
        "September 2022 the DART spacecraft struck the small moon Dimorphos and shortened its orbit, showing that a "
        "collision could turn an asteroid aside. Once there are habitats in space, the defence of the home world "
        "becomes their duty and their pride. The Earthguard Directorate watches the inner system for anything that "
        "could strike the Earth, commands the interceptors that would deflect it, and keeps the habitats themselves on "
        "guard.",
  strategy="Guards the whole nation: every city, on Earth as in space, is better defended, and its own habitat is "
           "strongly held and trains the best warships. A National Wonder that needs a Debris Catalogue Office in its city.",
  icon='An emblem of the blue Earth behind a shield-shaped orbit, a small bright interceptor on it. Blue, silver and '
       'gold.',
  splash='A command deck in a habitat facing a huge window filled by the blue Earth, a red asteroid track marked on a '
         'glass display and a squadron of interceptors departing. Blue, silver and red.',
  src=['Chelyabinsk superbolide, 15 February 2013, about 18 m (NASA earlier 17-20 m), 1,491 people sought medical '
       'treatment, mostly from broken glass, undetected before entry - Wikipedia "Chelyabinsk meteor" (read '
       '2026-11-15).',
       'D. Morrison (ed.), "The Spaceguard Survey: Report of the NASA International Near-Earth-Object Detection '
       'Workshop", 1992.',
       'DART impact on Dimorphos, 26 September 2022, orbit shortened by about 32 minutes - NASA.'])

B(key='HZ_ORDNANCE_DISPOSAL_BAY', kind='REG', name='Ordnance Disposal Bay', slot='TECH_NANO_DISASSEMBLY',
  adv='ADVISOR_ECONOMY',
  fx=dict(prod=5, happy=1, crime=-10, flam=-15), flav=[('MILITARY', 2), ('PRODUCTION', 2)], real=True,
  summary='+5 production, +1 happiness; crime -10 a turn; flammability -15',
  pedia="Wars leave their weapons behind. More than seventy years after the Second World War, its bombs are still "
        "found on building sites in Europe, and whole districts of cities are emptied while specialists make them "
        "safe. Space keeps its litter even longer: a dead missile, a mine left in orbit or an abandoned reactor will "
        "circle for centuries. The disposal bay brings such things into a shielded hangar, where machines that can "
        "take them apart atom by atom reduce them to harmless metal and gas. What can be used goes to the city's "
        "workshops.",
  strategy="Makes the habitat safer from fire and crime and turns old weapons into a little production. A modest "
           "building for any habitat.",
  icon='A rusty old warhead held in a shielded bay by fine robotic arms that peel it apart into glittering dust. '
       'Rust, silver and yellow.',
  src=['Unexploded Second World War bombs still found in Germany (for example the evacuation of about 60,000 people in '
       'Frankfurt, September 2017) - Wikipedia "Unexploded ordnance", Germany.'])

B(key='HZ_SENTINEL_MOTE_SWARM', kind='REG', name='Sentinel Mote Swarm', slot='TECH_NANOTROIDS',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=10, los=1, espdef=15, recov=15), flav=[('MILITARY', 4), ('ESPIONAGE', 2)], real=True,
  summary='+10 percent defence, +1 sight, +15 espionage defence; damaged defences recover 15 percent faster',
  pedia="In the late 1990s engineers at the University of California, Berkeley, began work on what they called smart "
        "dust: sensors and radios so small that thousands of them could be scattered over a field to watch it. The "
        "nanotroids of the Transhuman era carry the idea to its end. A habitat's sentinel swarm is a thin cloud of "
        "motes, each no bigger than a grain of sand, spread through the space around the hull and along its "
        "corridors. Together they see every craft that approaches, feel every tremor of the hull, and can gather "
        "around an intruder to mark it for the wardens.",
  strategy="A watchful, self-repairing defence that sees farther and catches enemy agents. Build it in habitats that "
           "face spies or raids.",
  icon='A faint glittering haze of tiny motes around a habitat ring, a few clustering on a dark intruder craft. Silver, '
       'violet and black.',
  src=['"Smart Dust" project, University of California, Berkeley, from 1997 (DARPA funded) - Berkeley EECS pages.'])

# ------------------------------------------------------------------------------------------------ STELLAR (8)
# Review 2026-11-15: was "Replicator Firebreak Ring" (a sterilised band that contains runaway replicators) - the
# subject of the live Replicator Containment Facility on the same technology (round 8), with BQ's Asilomar Compact
# there too; new subject on the same technology: the patrol that hunts machines that got out.
B(key='HZ_STRAY_MACHINE_PATROL', kind='REG', name='Stray Machine Patrol', slot='TECH_HZ_REPLICATOR_SAFEGUARDS',
  adv='ADVISOR_GROWTH',
  fx=dict(defense=5, health=2, happy=1), flav=[('GROWTH', 4)], real=True,
  summary='+5 percent defence, +2 health, +1 happiness',
  pedia="Islands have shown how hard it is to remove something that copies itself once it has got loose. Rats reached "
        "South Georgia in the South Atlantic on the ships of its first visitors more than two hundred years ago and "
        "spread over the island. Between 2011 and 2015 helicopters laid bait over more than a thousand square "
        "kilometres of it, and in 2018, after a search with trained dogs and thousands of detectors, the island was "
        "declared free of them. Replicators are kept behind safeguards, but a habitat assumes that one day a few will "
        "slip out. The stray machine patrol sweeps the hull's voids, ducts and outer skin with detectors and hunting "
        "drones, and takes any self-copying machine it finds where it has no right to be.",
  strategy="Hunts down escaped self-copying machines: a healthier, calmer and slightly safer habitat. Build it in any "
           "city that runs replicators.",
  icon='A small armoured drone with a searchlight hovering in a dark service duct, a tiny spidery machine caught in '
       'its beam. Steel, amber and black.',
  src=['South Georgia rodent eradication: bait dropped by helicopters 2011-2015 over about 1,087 square kilometres; '
       'monitoring with three sniffer dogs and over 4,600 detection devices; declared rodent-free on 8 May 2018, the '
       'first time since humans arrived over 200 years earlier - Mongabay, ITV, Irish Times reports (search '
       '2026-11-15).'])

B(key='HZ_BONDED_SEAL_OFFICE', kind='REG', name='Bonded Seal Office', slot='TECH_HZ_VERIFICATION_REGIMES',
  adv='ADVISOR_ECONOMY',
  fx=dict(gold=25, esp=25, espdef=10, crime=-15), flav=[('GOLD', 3), ('ESPIONAGE', 3)], real=True,
  summary='+25 gold, +25 espionage, +10 espionage defence; crime -15 a turn',
  pedia="Customs officers have long trusted seals more than searches. Under the TIR Convention, signed in Geneva in "
        "1975 to replace an agreement of 1959, a truck sealed by customs where its journey begins may cross many "
        "borders without being opened, as long as the seal is whole. Seals have grown harder to fake since: the "
        "International Atomic Energy Agency uses metal and electronic seals that no one can open and close again "
        "without leaving a trace. The bonded seal office brings that trade to a habitat's docks. It seals the cargo of "
        "trusted carriers so that it can pass from hull to hull without delay, keeps the bonded stores where goods "
        "wait untaxed, and investigates every broken seal.",
  strategy="Customs income and a steady flow of information, with less smuggling. Good in any habitat that trades "
           "across borders.",
  icon='A wire-and-lead customs seal with a bright stamped emblem, hanging from the latch of a cargo container. Lead '
       'grey, gold and blue.',
  src=['Customs Convention on the International Transport of Goods under Cover of TIR Carnets, Geneva, 14 November '
       '1975 (replacing the TIR Convention of 1959) - UNECE.',
       'IAEA safeguards seals (metal and electronic seals, tamper indication) - IAEA safeguards pages.'])

# Review 2026-11-15: was "Breach-Plug Lockers" (shape-changing matter that flows over a hull breach and seals it) -
# the same thing as this batch's own Puncture Repair Swarm; new subject on the same technology: rescue in wreckage.
B(key='HZ_MORPHING_RESCUE_SWARM', kind='REG', name='Morphing Rescue Swarm', slot='TECH_NANOMORPHIC_TROIDS',
  adv='ADVISOR_GROWTH',
  fx=dict(happy=1, health=1, prep=5), flav=[('GROWTH', 4), ('MILITARY', 1)], real=True,
  summary='+1 happiness, +1 health; Preparedness +5 a turn',
  pedia="After the earthquake that struck Mexico City on 19 September 2017, a team from Carnegie Mellon University "
        "brought a snake robot - sixteen jointed modules about five centimetres thick, with a camera in its head - to "
        "a collapsed building and sent it through gaps in the rubble that no rescue camera could reach. It found no "
        "survivors there, but it showed where machines could go. Nanomorphic troids change their shape at will. A "
        "habitat's rescue swarm keeps them in lockers along every corridor; after a collision or an explosion they "
        "pour into the wreckage as thin as wire, find the trapped, bring them air and light, and stiffen into props "
        "that hold the debris off until the crews arrive.",
  strategy="Finds and shields people trapped in wreckage: a calmer, healthier habitat that is readier for disaster. "
           "Build it in any large habitat.",
  icon='A stream of small grey shape-shifting machines flowing like liquid into a gap in twisted wreckage, a light '
       'glowing at its tip. Grey, yellow and white.',
  src=['Carnegie Mellon Biorobotics Lab snake robot (16 modules, about two inches across, camera in the head) '
       'deployed with the Mexican Red Cross after the Mexico City earthquake of September 2017; first use in a real '
       'disaster; no survivors found - CMU news release and Robotics Institute paper "Snake Robot Urban Search After '
       'the 2017 Mexico City Earthquake" (SSRR 2018) (search 2026-11-15).'])

B(key='HZ_CONTINUITY_DIRECTORATE', kind='NW', name='Continuity Directorate', slot='TECH_HZ_EXISTENTIAL_SECURITY',
  adv='ADVISOR_MILITARY',
  gates=[('PrereqInCityBuildings', 'BUILDING_HZ_SCREENED_COMMAND_POST')],
  fx=dict(defense=15, espdef=20, esp=40, happy=2, health=2, prep=10, spec=[(WARDEN, 2)]),
  flav=[('MILITARY', 4), ('GROWTH', 4), ('ESPIONAGE', 2)], real=True,
  summary='National Wonder: +15 percent defence, +40 espionage, +20 espionage defence, +2 happiness, +2 health; '
          'Preparedness +10 a turn; 2 Civil Warden slots; needs a Screened Command Post',
  pedia="For about thirty years a luxury hotel in the mountains of West Virginia hid a bunker built for the United "
        "States Congress, with dormitories, a hospital and halls where it could meet after a nuclear war; a newspaper "
        "revealed it in 1992 and it was closed. In 2008 Norway opened the Svalbard Global Seed Vault in a mountain on "
        "an Arctic island to keep the seeds of the world's crops safe from any disaster. A spacefaring nation can do "
        "both on a grander scale. The Continuity Directorate keeps copies of its laws, records and knowledge in "
        "hardened vaults, plans how government and the habitats' life support would carry on after any catastrophe, "
        "and rehearses it.",
  strategy="The nation's plan for the worst day: a fortified, well-informed habitat that is ready for disaster, with "
           "two Civil Warden posts. A National Wonder that needs a Screened Command Post in its city.",
  icon='An emblem of a vault door with a small seedling and a scroll in its centre. Steel, green and gold.',
  splash='A deep vault inside a habitat, shelves of sealed archive cylinders and seed canisters under cold light, a '
         'warden closing a huge round door. Steel blue, green and gold.',
  src=['Greenbrier bunker (Project Greek Island), built about 1959-1962, sleeping quarters, a hospital and two '
       'auditoriums for the House and Senate, stocked for about 30 years, revealed by The Washington Post in 1992 and '
       'decommissioned - Wikipedia "Project Greek Island" (read 2026-11-15).',
       'Svalbard Global Seed Vault, opened 26 February 2008 - Norwegian government pages.'])

B(key='HZ_PICKET_FLEET_ACADEMY', kind='NW', name='Picket Fleet Academy', slot='TECH_WEAPONIZED_DISINTEGRATION',
  adv='ADVISOR_MILITARY',
  gates=[('PrereqInCityBuildings', 'BUILDING_HZ_LASER_POINT_DEFENCE_RING')],
  fx=dict(defense=10, culture=20, ucprod=[(UC_ANTIMATTER, 5)], xp=[(UC_ANTIMATTER, 3)]), flav=[('MILITARY', 8)],
  real=True,
  summary='National Wonder: +10 percent defence, +20 culture; antimatter-drive warships (Anti-Matter Spaceships) built '
          '5 percent faster and trained with +3 experience here; needs a Laser Point-Defence Ring',
  pedia="Navies learned in the nineteenth century that officers could not be trained on board ship alone: the United "
        "States Naval Academy at Annapolis opened in 1845, and others followed. A space fleet needs such a school even "
        "more. Its officers must master orbital mechanics, the physics of beams and drives, and the law of a crowded "
        "sky, and they will fight at distances where one mistake in arithmetic loses a ship. The Picket Fleet Academy "
        "trains the officers and gunners of the nation's warships in simulators that reproduce every orbit of the "
        "system, and keeps the doctrine by which they guard the habitats.",
  strategy="The best antimatter warships of the nation are trained here, and Anti-Matter Spaceships are built a little "
           "faster in its city. A National Wonder that needs a Laser Point-Defence Ring in its city.",
  icon='An emblem of a stylised warship crossing an orbit ellipse, laurel branches below. Navy, gold and white.',
  splash='Cadets in dark uniforms at simulator consoles in a curved hall, a giant display of the Solar System above '
         'them and a real warship visible through the window. Navy, gold and black.',
  src=['United States Naval Academy, Annapolis, founded 10 October 1845 - USNA history.'])

B(key='HZ_TRACTOR_RESCUE_STATION', kind='REG', name='Tractor Rescue Station', slot='TECH_WEAPONIZED_GRAVITY_FIELDS',
  adv='ADVISOR_GROWTH',
  fx=dict(defense=5, happy=2, health=2), flav=[('GROWTH', 6)], real=True,
  summary='+5 percent defence, +2 happiness, +2 health',
  pedia="In 2005 two NASA scientists, Edward Lu and Stanley Love, proposed a gravity tractor: a spacecraft hovering "
        "beside an asteroid could pull it, very slowly, by its own gravity alone, without ever touching it. Weaponised "
        "gravity fields turn that faint pull into a strong one, and their gentlest use is rescue. A tumbling capsule, "
        "a worker swept off the hull or a ship with a dead drive cannot be seized by an arm or a net without being "
        "torn; a field can catch them softly, stop the spin and draw them in. The tractor station keeps such fields "
        "ready around the habitat day and night.",
  strategy="A habitat that knows no one will be left to drift is happier and healthier. Build it in any large "
           "habitat.",
  icon='A small capsule caught in soft blue concentric field rings, being drawn toward a habitat dock. Blue, white and '
       'steel.',
  src=['E. T. Lu and S. G. Love, "Gravitational tractor for towing asteroids", Nature 438 (2005), 177-178.'])

B(key='HZ_ANNIHILATION_SAFETY_OFFICE', kind='REG', name='Annihilation Safety Office', slot='TECH_WEAPONIZED_ANTIMATTER',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=8, esp=20, espdef=10, flam=-25), flav=[('MILITARY', 3), ('GROWTH', 2)], real=True,
  summary='+8 percent defence, +20 espionage, +10 espionage defence; flammability -25',
  pedia="Antimatter is the most concentrated store of energy there is: a gram of it meeting a gram of matter would "
        "release roughly three times the energy of the bomb that destroyed Hiroshima. Until the twenty-first century it "
        "existed only an atom at a time; in 2010 the ALPHA experiment at CERN trapped 38 atoms of antihydrogen, and in "
        "2011 kept some for about a quarter of an hour. Holding fuel by the gram in magnetic traps is the business of "
        "the Stellar era, and every trap becomes a bomb if its field fails. The safety office inspects every store and "
        "drive, sets the limits on what may be kept where, and stands ready to throw a failing trap clear of the hull.",
  strategy="Guards the city against its own antimatter and against enemy strikes, and lowers the risk of fire. Build "
           "it wherever antimatter is stored or made.",
  icon='A small glowing magnetic trap bottle inside a ring of warning stripes, an inspector\'s hand on a release lever. '
       'Magenta, yellow and black.',
  src=['Mass-energy: 2 g annihilated = 1.8e14 J, about 43 kt TNT; Hiroshima about 15 kt - Wikipedia "Antimatter", '
       '"Atomic bombings of Hiroshima and Nagasaki".',
       'ALPHA collaboration, "Trapped antihydrogen", Nature 468 (2010) - 38 atoms; "Confinement of antihydrogen for '
       '1,000 seconds", Nature Physics 7 (2011).'])

B(key='HZ_TORCH_EXCLUSION_PATROL', kind='REG', name='Torch Exclusion Patrol', slot='TECH_PHASING',
  adv='ADVISOR_MILITARY',
  fx=dict(defense=10, bombard=8, gold=15, crime=-10), flav=[('MILITARY', 4), ('GOLD', 1)], real=True,
  summary='+10 percent defence, +8 bombard defence, +15 gold; crime -10 a turn',
  pedia="Every rocket range on Earth has had a range safety officer, empowered to destroy a launcher that strays off "
        "course before it can fall on anyone. The great drives of the Stellar era make that duty permanent. The exhaust "
        "of a fusion or antimatter torch is a jet of plasma stretching thousands of kilometres, and a careless pilot "
        "could sweep a habitat with it. The exclusion patrol enforces the zones around the city in which no torch may "
        "burn, fines the ships that stray into them, and is armed to stop any ship that turns its drive toward the "
        "habitat on purpose.",
  strategy="Keeps dangerous traffic in its lanes: stronger defence, a little income from fines and less lawlessness. "
           "Build it in habitats on busy trade routes.",
  icon='A patrol cutter with flashing lights beside a glowing lane marker, a long torch flame of a big ship kept at a '
       'distance. Orange, blue and black.',
  src=['Range safety officers and flight termination systems on launch ranges since the 1950s - Wikipedia "Range '
       'safety".'])

# ====================================================================================== NOTES (hand-written head)
NOTES_HEAD = r"""# Batch BM "Wardens" - notes (round 9 "Firmament")

Author: r9-bm, 2026-11-15. Everything below the line "Table" is written by `_work\gen_bm.py` from its one table;
this head is a string in the same generator. Files:

| file | what |
|---|---|
| `Modules\Horizons\Horizons_BM_CIV4BuildingInfos.xml` | 33 buildings: 28 ordinary, 5 National Wonders |
| `XML\GameText\Modules\Horizons\Horizons_BM_CIV4GameText.xml` | 99 texts (name, pedia, strategy) |
| `art_BM.tsv` | 33 icons, 5 splashes (one per National Wonder) |
| `_work\gen_bm.py` | the table and the writer |
| `_work\verify_bm.py` | this batch's own rules (slots, quotas, caps, texts) - run after the generator |

## Design

What keeps half a million people in a hull alive and unconquered. Main outputs, as guide 6.2 asks: city defence
(`iDefense`, `iBombardDefense`, `iLineOfSight`, `iAdjacentDamagePercent`, defence recovery), espionage and espionage
defence, crime and disease sources (`PropertyManipulators`, constant sources), flammability (the static `Properties`
form that the live Deep Space Shielding and round 8's buildings use), unit experience, Civil Warden and Investigator
slots, and Preparedness. Little else: four buildings give some gold (customs, fines), one +5 production (salvage), one
National Wonder +20 culture. No food, no per-citizen effect, no research.

* **Categories**: every building lists exactly `MAPCATEGORY_CISLUNAR` and `MAPCATEGORY_SOLAR_SYSTEM` (guide 2); no
  terrain or feature gates.
* **Costs**: `rule_REG` / `rule_NW` of `content\r8\cost_levels_r8.tsv` at the technology's `cost_col` from
  `SLOTS_R9.tsv` (read through `tools_wip\hz_r9.py`), exactly; for the two moved slots the cost column of the
  technology the building now sits on.
* **Experience** (guide 6.2: at most 3 per building, at most eight buildings): 7 buildings, each one unit combat. The
  combats are the main combat types of the live units an orbital city can train (scan of every `*UnitInfos*.xml` under
  `Assets`, 2026-11-15): `UNITCOMBAT_NUCLEAR_SPACESHIP` (Patrol Corvette, Escort Frigate, Strike Carrier, Attack Ship,
  Orbital / Torch Interceptor ...), `_ANTIMATTER_SPACESHIP` (Bombardment Monitor, the flagships), `_ROBOT` (Cislunar /
  Deep Space / Planetary Infantry, Swarm Guardian), `_HITECH` (Boarding Marines - unlocked by Nanoshielding, the
  technology of the Boarding Drill Hall - and Void Marines), `_LAW_ENFORCEMENT` (Police / Constabulary Cutter),
  `_HEALTH_CARE` (Rescue Tender, Fleet Hospital Ship). The engine adds the city's free experience of the unit's MAIN
  combat type and of each sub-combat (`engine\c2c\Sources\CvCity.cpp :: getProductionExperience` 3231-3242); most
  space units carry no sub-combats, so the main type is what counts.
* **Preparedness** (round 8's `PROPERTY_HZ_PREPAREDNESS`, block of `staging\YP\preparedness_block.md`): YP's notes say
  the property acts in space cities - its five good levels carry no map category and YP made three space source
  buildings (YP notes, "Space" and decision 4) - so it is used, on exactly six buildings: medium 5 on the Automatic
  Hatch Network, the Debris Catalogue Office and the Morphing Rescue Swarm (buildings whose main purpose is disaster
  readiness), large 10 on three National Wonders (Rescue Coordination Centre, Earthguard Directorate, Continuity
  Directorate). Behind the generator switch `USE_PREPAREDNESS` (off together with YP).
* **Defence recovery** (`iBuildingDefenseRecoverySpeedModifier`) only works on a building that also has `iDefense`
  (`CvCity.cpp` 4883-4885) - both buildings that carry it have.
* **`iAllCityDefense`** (Earthguard Directorate, 10) is applied to the PLAYER: every city of the empire, Earth's
  included (`CvPlayer.cpp` 7558 `changeCityDefenseModifier`) - the guide's "planetary-defence stations that also guard
  Earth". Live National Wonder precedent: `NationalWonders_CIV4BuildingInfos.xml` 1236 (10).
* **Percent modifiers**: no ordinary building has an economic one; two National Wonders have one each (Cipher Bureau
  +5 percent espionage, Picket Fleet Academy +5 percent production of Anti-Matter Spaceships - `UnitCombatProdModifiers` since the review,
  decision 21; NW cap 8). Defence recovery (two
  ordinary buildings, 25 and 15) and all-city defence (one National Wonder) are defence, not economy modifiers; the
  validator agrees (no R9-E6 / R9-E16 finding on them). An `iNukeModifier` -20 on the Annihilation Safety Office was
  taken out after the validator's R9-E16 warning (percent above 3).
* **Requirements** inside the batch: Habitat Cipher Bureau needs a Customs Scanning Hall, Earthguard Directorate a
  Debris Catalogue Office, Continuity Directorate a Screened Command Post, Picket Fleet Academy a Laser Point-Defence
  Ring, each in the same city and each unlocked no later than the wonder. Nothing references another round-9 batch
  or makes a round-9 building a requirement of anything live.

## Doubts and open points

* `PROPERTY_FLAMMABILITY` in space cities - READ by the reviewer (2026-11-15): the property has no levels, no
  decay and no map category (`Assets\XML\GameInfo\CIV4PropertyInfos.xml`); it acts only through the seven city-fire
  event triggers of `Assets\XML\Events\CIV4EventTriggerInfos.xml` (`EVENTTRIGGER_CITY_FIRE_LOWEST` ... `_HIGHEST`,
  `_INDUSTRIAL_FIRE`, `_CIGARETTE_SMOKER`: `PrereqMinProperties` flammability 5 / 25 / 50 / 100 / 150, no map
  category, no building or terrain gate), so a fire can strike an orbital city whenever its flammability is 5 or
  more. The static `Properties` form used here is right for this property: a `PROPERTYSOURCE_CONSTANT` would add its
  amount EVERY turn without limit, since flammability is not a source-drain property (`CvPropertySource.cpp`
  `CvPropertySourceConstant::getSourcePredict`; `CvProperties.cpp` `clearForRecalculate` keeps only source-drain
  values). Lowering it below 0 does nothing more. The six flammability lines are a side effect; nothing depends on
  them.
* Two buildings (Ablative Hull Armour, Passive Sensor Picket) are extrapolations; their pedias are kept in the
  60-110 word band and claim no history beyond what is sourced.
* The Earthguard Directorate's all-city defence also reaches Earth cities - intended (guide 6.2, decision 15), but
  it is the one effect of the batch that leaves its own city.
* City defence was halved in the review (decisions 13 and 15): +365 percent / bombard +145 as staged, now +171 /
  +74 (`verify_bm.py` prints the sums and holds them at or below 185 / 75).

## Validation (2026-11-15)

* `validate_r9.py staging\BM`: `ERRORS: 0  WARNINGS: 3` - the two slot moves (R9-L1, legal, reasons below) and
  R9-BM2 (Preparedness on six buildings; YP's notes say it acts in space - see Design).
* `_work\verify_bm.py`: `BM CHECK: 0 errors`. `names_r9.py --batch BM`: 0 clashes.
* Fixed after the first validator run: FLAVOR_HAPPY does not exist (now GROWTH); the nuke modifier was removed;
  five Strategy texts cut to two sentences.

## Review (2026-11-15)

Reviewed through this generator; the full record is `content\r9\review\REVIEW_BM.md`. Four subjects replaced on
their own technologies (Whipple Bumper Yard -> Civil Defence Shelters, Hardened Command Post -> Screened Command
Post, Replicator Firebreak Ring -> Stray Machine Patrol, Breach-Plug Lockers -> Morphing Rescue Swarm), city defence
halved, several facts corrected. The validation lines above are the author's; the review's own runs are in the
review file.

## For a later round

* A space police / customs UNIT line (round 8's research found none for crime in space beyond the two cutters) and a
  promotion line for space hulls - not this round's scope (decision 1).
"""


# ====================================================================================== EMIT
def esc(s):
    return s.replace('&', 'and')


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def cost_of(e):
    cc = SLOTS[e['tech']]['cost_col']
    return COSTS[cc][e['kind']]


def prop_sources(fx):
    out = []
    for key, prop in (('crime', 'PROPERTY_CRIME'), ('disease', 'PROPERTY_DISEASE')):
        if fx.get(key):
            out.append((prop, fx[key]))
    if fx.get('prep') and USE_PREPAREDNESS:
        out.append(('PROPERTY_HZ_PREPAREDNESS', fx['prep']))
    return out


def building_xml(e):
    t = 'BUILDING_' + e['key']
    fx = e['fx']
    T = '\t\t\t'
    o = ['\t\t<BuildingInfo>', T + '<Type>%s</Type>' % t]
    if e['kind'] == 'NW':
        o.append(T + '<iMaxPlayerInstances>1</iMaxPlayerInstances>')
    o.append(T + '<MapCategoryTypes>')
    for c in e['cats']:
        o.append(T + '\t<MapCategoryType>%s</MapCategoryType>' % c)
    o.append(T + '</MapCategoryTypes>')
    o += [T + '<Description>TXT_KEY_%s</Description>' % t, T + '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t,
          T + '<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t, T + '<Advisor>%s</Advisor>' % e['adv'],
          T + '<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t]
    if e['kind'] == 'NW':
        o.append(T + '<MovieDefineTag>ART_DEF_MOVIE_%s</MovieDefineTag>' % e['key'])
    o.append(T + '<fVisibilityPriority>1</fVisibilityPriority>')
    o.append(T + '<PrereqTech>%s</PrereqTech>' % e['tech'])
    for tag, val in e['gates']:
        if tag == 'PrereqInCityBuildings':
            o += [T + '<PrereqInCityBuildings>', T + '\t<BuildingType>%s</BuildingType>' % val,
                  T + '</PrereqInCityBuildings>']
        else:
            raise ValueError(tag)
    rat = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1)}[e['kind']]
    o += [T + '<iCost>%d</iCost>' % cost_of(e), T + '<iCostSizeModifier>%d</iCostSizeModifier>' % rat[0],
          T + '<iCostCountModifier>%d</iCostCountModifier>' % rat[1],
          T + '<iCostMaterialsModifier>%d</iCostMaterialsModifier>' % rat[2],
          T + '<iCostComplexityModifier>%d</iCostComplexityModifier>' % rat[3],
          T + '<iHurryCostModifier>10000</iHurryCostModifier>']
    if fx.get('prod'):
        o += [T + '<YieldChanges>', T + '\t<iYield>0</iYield>', T + '\t<iYield>%d</iYield>' % fx['prod'],
              T + '</YieldChanges>']
    com = trim([fx.get('gold', 0), fx.get('research', 0), fx.get('culture', 0), fx.get('esp', 0)])
    if com:
        o.append(T + '<CommerceChanges>')
        o += [T + '\t<iCommerce>%d</iCommerce>' % v for v in com]
        o.append(T + '</CommerceChanges>')
    if fx.get('cmod'):
        o.append(T + '<CommerceModifiers>')
        o += [T + '\t<iCommerce>%d</iCommerce>' % v for v in trim(fx['cmod'])]
        o.append(T + '</CommerceModifiers>')
    for key, tag in (('happy', 'iHappiness'), ('health', 'iHealth'), ('milprod', 'iMilitaryProductionModifier')):
        if fx.get(key):
            o.append(T + '<%s>%d</%s>' % (tag, fx[key], tag))
    if fx.get('ucprod'):
        # decision 21: iMilitaryProductionModifier reaches only units flagged bMilitaryProduction (no space warship);
        # ship production goes through the unit combat (shape of BX's Fusion Drive Proving Ground)
        o.append(T + '<UnitCombatProdModifiers>')
        for u, n in fx['ucprod']:
            o += [T + '	<UnitCombatProdModifier>', T + '		<UnitCombatProd>%s</UnitCombatProd>' % u,
                  T + '		<iUnitCombatProdModifier>%d</iUnitCombatProdModifier>' % n, T + '	</UnitCombatProdModifier>']
        o.append(T + '</UnitCombatProdModifiers>')
    if fx.get('spec'):
        o.append(T + '<SpecialistCounts>')
        for s, n in fx['spec']:
            o += [T + '\t<SpecialistCount>', T + '\t\t<SpecialistType>%s</SpecialistType>' % s,
                  T + '\t\t<iSpecialistCount>%d</iSpecialistCount>' % n, T + '\t</SpecialistCount>']
        o.append(T + '</SpecialistCounts>')
    if fx.get('xp'):
        o.append(T + '<UnitCombatFreeExperiences>')
        for u, n in fx['xp']:
            o += [T + '\t<UnitCombatFreeExperience>', T + '\t\t<UnitCombatType>%s</UnitCombatType>' % u,
                  T + '\t\t<iExperience>%d</iExperience>' % n, T + '\t</UnitCombatFreeExperience>']
        o.append(T + '</UnitCombatFreeExperiences>')
    for key, tag in (('defense', 'iDefense'), ('bombard', 'iBombardDefense'), ('alldef', 'iAllCityDefense'),
                     ('recov', 'iBuildingDefenseRecoverySpeedModifier'), ('adjdmg', 'iAdjacentDamagePercent'),
                     ('los', 'iLineOfSight'), ('nuke', 'iNukeModifier'), ('espdef', 'iEspionageDefense')):
        if fx.get(key):
            o.append(T + '<%s>%d</%s>' % (tag, fx[key], tag))
    if fx.get('flam'):
        o += [T + '<Properties>', T + '\t<Property>', T + '\t\t<PropertyType>PROPERTY_FLAMMABILITY</PropertyType>',
              T + '\t\t<iPropertyValue>%d</iPropertyValue>' % fx['flam'], T + '\t</Property>', T + '</Properties>']
    srcs = prop_sources(fx)
    if srcs:
        o.append(T + '<PropertyManipulators>')
        for prop, n in srcs:
            o += [T + '\t<PropertySource>', T + '\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>',
                  T + '\t\t<PropertyType>%s</PropertyType>' % prop, T + '\t\t<iAmountPerTurn>%d</iAmountPerTurn>' % n,
                  T + '\t</PropertySource>']
        o.append(T + '</PropertyManipulators>')
    o.append(T + '<iAsset>%d</iAsset>' % {'REG': 4, 'NW': 10}[e['kind']])
    o.append(T + '<Flavors>')
    for f, n in e['flav']:
        o += [T + '\t<Flavor>', T + '\t\t<FlavorType>FLAVOR_%s</FlavorType>' % f, T + '\t\t<iFlavor>%d</iFlavor>' % n,
              T + '\t</Flavor>']
    o.append(T + '</Flavors>')
    if e['kind'] == 'NW':
        o.append(T + '<bNeverCapture>1</bNeverCapture>')
    else:
        o.append(T + '<iConquestProb>66</iConquestProb>')
    o.append('\t\t</BuildingInfo>')
    return o


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def era(e):
    return SLOTS[e['tech']]['era']


def table_lines():
    tab = ['| Type | name | class | technology (slot) | era | cost | effect |', '|---|---|---|---|---|---|---|']
    for e in SPEC:
        tech = e['tech'] if e['tech'] == e['slot'] else '%s (slot %s)' % (e['tech'], e['slot'])
        tab.append('| BUILDING_%s | %s | %s | %s | %s | %d | %s |' % (e['key'], e['name'], e['kind'], tech, era(e),
                                                                   cost_of(e), e['summary']))
    return tab


def main():
    gen = 'Generated by HorizonsDev/staging/BM/_work/gen_bm.py - do not edit by hand.'
    n_nw = sum(1 for e in SPEC if e['kind'] == 'NW')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BM (round 9 "Firmament", Wardens): defence and safety for orbital cities - '
           '%d ordinary buildings and %d National Wonders. %s -->' % (len(SPEC) - n_nw, n_nw, gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BM, 'Modules', 'Horizons', 'Horizons_BM_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        for tag, v in ((k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])):
            txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BM_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; '
                                                                 'no text.')))
        if e['kind'] == 'NW':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' National Wonder splash; no readable text.')))
    write(os.path.join(BM, 'art_BM.tsv'), '\n'.join(art) + '\n')

    tab = table_lines()
    write(os.path.join(HERE, 'table_bm.md'), '# Batch BM - what the generator wrote\n\n' + '\n'.join(tab) + '\n')

    notes = [NOTES_HEAD.rstrip(), '', '## Slot moves (guide 4)', '', '| slot technology | building now on | reason |',
             '|---|---|---|']
    for f, t in MOVES.items():
        notes.append('| %s (cost column %d) | %s (cost column %d) | %s |' % (f, SLOTS[f]['cost_col'], t,
                                                                          SLOTS[t]['cost_col'], MOVE_REASONS[f]))
    notes += ['', '## Table', ''] + tab
    notes += ['', '## Sources of the historical claims in the pedia texts', '']
    for e in SPEC:
        if e['src']:
            notes.append('* **%s**: %s' % (e['name'], ' '.join(e['src'])))
        else:
            notes.append('* **%s**: no historical claim (extrapolated text).' % e['name'])
    write(os.path.join(BM, 'notes_BM.md'), '\n'.join(notes) + '\n')

    print('written: %d buildings (%d REG, %d NW), %d texts, %d art rows' % (
        len(SPEC), len(SPEC) - n_nw, n_nw, 3 * len(SPEC), len(art) - 1))


if __name__ == '__main__':
    main()
