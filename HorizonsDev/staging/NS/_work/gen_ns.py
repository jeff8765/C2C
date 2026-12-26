# -*- coding: utf-8 -*-
"""Batch NS (round 8 "Crescendo"): unit combats and promotion lines for space units.

    python gen_ns.py

ONE table (this file) holds every name, number and text; it writes
  Modules/Horizons/Horizons_NS_CIV4UnitCombatInfos.xml      6 new UNITCOMBAT_HZ_SPACE_*
  Modules/Horizons/Horizons_NS_CIV4PromotionLineInfos.xml   6 new PROMOTIONLINE_HZ_SPACE_*
  Modules/Horizons/Horizons_NS_CIV4PromotionInfos.xml       30 new PROMOTION_HZ_SPACE_* (6 lines x 5 ranks)
  Modules/Horizons/zDepend_Horizons_NS_CIV4UnitInfos.xml    sparse merge entries: SubCombatTypes for 55 live space units
  XML/GameText/Modules/Horizons/Horizons_NS_CIV4GameText.xml
  subcombats_NS.tsv, art_NS.tsv
Never hand-edit the outputs.
"""
import os, re, sys, io

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)                       # HZ\staging\NS
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')

# Round-8 technologies of the draft plan (content/r8/TECH_DRAFT_R8.tsv). If the architect drops or renames one, set
# USE_R8_TECHS = False (every rank then uses its live fallback) or fix the name here.
USE_R8_TECHS = True

# ------------------------------------------------------------------------------------------------------------------
# 1. Unit combats
# ------------------------------------------------------------------------------------------------------------------
COMBATS = [
    # key, display, carried by (for subcombats_NS.tsv), what qualifies (note)
    ('SPACE_HULL', 'Space Hull',
     'every spacecraft that moves through space, armed or not (warships, carriers, tenders, probes, freighters, colony and work craft); NOT surface units (rovers, Mars/Venus/Lunar workers and settlers) and NOT infantry',
     'qualifies for the hull-wide lines Long Patrol and Damage Control',
     'A small silver spacecraft hull in side view, blunt nose to the left, a ring of four thruster bells at the tail; deep blue ground. One bold silhouette that reads at 32 pixels; no text.'),
    ('SPACE_ESCORT', 'Space Escort',
     'light armed hulls: escorts, corvettes, interceptors, recon probes, police cutters',
     'qualifies for Gunnery, Evasion, Point Defense; always together with SPACE_HULL',
     'A slim, arrow-shaped silver warship seen from above, with a single small gun turret on its spine; two short white motion streaks behind it; deep blue ground. Reads at 32 pixels; no text.'),
    ('SPACE_CAPITAL', 'Space Capital Ship',
     'heavy armed hulls: attack ships, monitors, assault and invasion craft, flagships',
     'qualifies for Gunnery, Evasion, Point Defense, Boarding; always together with SPACE_HULL',
     'A massive, blocky grey warship hull seen from the front three-quarter view, three heavy turrets stacked along its length; deep blue ground with a thin gold border. Reads at 32 pixels; no text.'),
    ('SPACE_CARRIER', 'Space Carrier',
     'carriers and fleet tenders (repair tender, hospital ship): hulls that carry or service other craft',
     'qualifies for Gunnery, Evasion, Point Defense; always together with SPACE_HULL',
     'A long flat grey hull with an open hangar mouth at the front, two tiny craft leaving it; deep blue ground. Reads at 32 pixels; no text.'),
    ('SPACE_CIVIL', 'Civil Spacecraft',
     'unarmed hulls: freighters, tankers, liners, colony ships and worldships, work craft, survey and prospecting craft',
     'no combat line (they earn no XP); a target for free grants (traditions, buildings); always together with SPACE_HULL',
     'A round-bellied white cargo spacecraft with a big green stripe and a stack of three cargo pods behind it; deep blue ground. Reads at 32 pixels; no text, no weapons.'),
    ('SPACE_INFANTRY', 'Space Infantry',
     'troops that fight in vacuum and on airless worlds: space infantry, space marines, habitat defenders',
     'qualifies for Boarding; NOT combined with SPACE_HULL',
     'A helmet of a hard-shell space suit in profile, dark visor with a single white reflection, a small rifle crossed behind it; dusty red ground. Reads at 32 pixels; no text.'),
]

H, E, CA, CR, CI, INF = ['UNITCOMBAT_HZ_' + k for k in
                         ('SPACE_HULL', 'SPACE_ESCORT', 'SPACE_CAPITAL', 'SPACE_CARRIER', 'SPACE_CIVIL', 'SPACE_INFANTRY')]

# ------------------------------------------------------------------------------------------------------------------
# 2. Live space units and what NS adds to them (the 'unit' rows of subcombats_NS.tsv)
# ------------------------------------------------------------------------------------------------------------------
WAR_CAP = [H, CA]
WAR_ESC = [H, E]
CIV = [H, CI]
INFY = [INF]
UNITS = [
    ('UNIT_ATTACKSHIP', 'Attack Ship', WAR_CAP, 'P2K; has no sub-combat today'),
    ('UNIT_CISLUNAR_INVADER', 'Cislunar Invasion Force', WAR_CAP, 'P2K; has no sub-combat today'),
    ('UNIT_INT_INVADER', 'Interstellar Invader', WAR_CAP, 'P2K; GALACTIC map category only, untrainable on the Sol map; added for consistency'),
    ('UNIT_HZ_ASSAULT_LANDER', 'Assault Lander', WAR_CAP, 'pack (UN); has no sub-combat today'),
    ('UNIT_HZ_PATROL_CORVETTE', 'Patrol Corvette', WAR_ESC, 'pack (UN); has no sub-combat today'),
    ('UNIT_CISLUNAR_INFANTRY', 'Cislunar Infantry', INFY, 'P2K'),
    ('UNIT_LUNAR_INFANTRY', 'Lunar Infantry', INFY, 'P2K'),
    ('UNIT_MARTIAN_INFANTRY', 'Martian Infantry', INFY, 'P2K'),
    ('UNIT_VENUS_INFANTRY', 'Venus Infantry', INFY, 'P2K'),
    ('UNIT_PLANETARY_INFANTRY', 'Planetary Infantry', INFY, 'P2K'),
    ('UNIT_DEEPSPACE_INFANTRY', 'Deep Space Infantry', INFY, 'P2K'),
    ('UNIT_WORLDSHIP_DEFENDER', 'Worldship Defender', INFY, 'P2K; GALACTIC only, untrainable on the Sol map'),
    ('UNIT_HZ_TITAN_INFANTRY', 'Titan Infantry', INFY, 'pack (UN)'),
    ('UNIT_HZ_SWARM_GUARDIAN', 'Swarm Guardian', INFY, 'pack (UN)'),
    ('UNIT_CISLUNARSETTLER', 'Cislunar Settler', CIV, 'P2K'),
    ('UNIT_LUNARSETTLER', 'Lunar Settler', CIV, 'P2K'),
    ('UNIT_PLANETARYSETTLER', 'Planetary Settler', CIV, 'P2K'),
    ('UNIT_ONEILLSETTLER', 'Deep Space Settler', CIV, 'P2K'),
    ('UNIT_HZ_HABITAT_SEEDSHIP', 'Habitat Seedship', CIV, 'pack (OU)'),
    ('UNIT_HZ_COLONY_ARK', 'Colony Ark', CIV, 'pack (OU)'),
    ('UNIT_HZ_SWARM_SEEDER', 'Swarm Seeder', CIV, 'pack (OU)'),
    ('UNIT_HZ_EMIGRANT_LINER', 'Emigrant Liner', CIV, 'pack (OU)'),
    ('UNIT_HZ_EXODUS_FLEET', 'Exodus Fleet', CIV, 'pack (OU)'),
    ('UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI', 'Worldship Alpha Centauri', CIV, 'pack (AX)'),
    ('UNIT_HZ_WORLDSHIP_BARNARDS_STAR', "Worldship Barnard's Star", CIV, 'pack (AX)'),
    ('UNIT_HZ_WORLDSHIP_EPSILON_ERIDANI', 'Worldship Epsilon Eridani', CIV, 'pack (AX)'),
    ('UNIT_HZ_WORLDSHIP_ROSS_128', 'Worldship Ross 128', CIV, 'pack (AX)'),
    ('UNIT_HZ_WORLDSHIP_TAU_CETI', 'Worldship Tau Ceti', CIV, 'pack (AX)'),
    ('UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR', "Worldship Teegarden's Star", CIV, 'pack (AX)'),
    ('UNIT_HZ_CARGO_TUG', 'Cargo Tug', CIV, 'pack (UN)'),
    ('UNIT_HZ_BULK_FREIGHTER', 'Bulk Freighter', CIV, 'pack (UN)'),
    ('UNIT_HZ_VOLATILES_TANKER', 'Volatiles Tanker', CIV, 'pack (UN)'),
    ('UNIT_HZ_TORCH_FREIGHTER', 'Torch Freighter', CIV, 'pack (UN)'),
    ('UNIT_HZ_ZERO_G_ACROBATS', 'Zero-G Acrobats', CIV, 'pack (QP); a troupe on its own craft'),
    ('UNIT_SATELLITE', 'Satellite', CIV, 'P2K space worker'),
    ('UNIT_SPACE_SHUTTLE', 'Space Shuttle', CIV, 'P2K space worker'),
    ('UNIT_PLANET_PROBE', 'Interplanetary Probe', CIV, 'P2K space worker'),
    ('UNIT_SOLARSAIL_WORKER', 'Solar Sail Worker', CIV, 'P2K space worker (also merged by OT)'),
    ('UNIT_HEAVY_ROCKET', 'Heavy Rocket', CIV, 'P2K space worker'),
    ('UNIT_CONSTRUCTION_SHIP', 'Construction Ship', CIV, 'P2K space worker'),
    ('UNIT_CISLUNAR_WORKER', 'Cislunar Workship', CIV, 'P2K space worker'),
    ('UNIT_SPACE_WORK_CREW', 'Space Work Crew', CIV, 'P2K space worker'),
    ('UNIT_MAGSAIL_WORKER', 'Magsail Worker', CIV, 'P2K space worker (also merged by OT)'),
    ('UNIT_CYBERNETIC_WORK_CREW', 'Cybernetic Work Crew', CIV, 'P2K space worker'),
    ('UNIT_CAPTURED_ASTEROID', 'Captured Asteroid', CIV, 'P2K space worker'),
    ('UNIT_SOLAR_WORKER', 'Solar Workship', CIV, 'P2K space worker'),
    ('UNIT_TRANSHUMAN_WORK_CREW', 'Transhuman Work Crew', CIV, 'P2K space worker'),
    ('UNIT_CAPTURED_COMET', 'Captured Comet', CIV, 'P2K space worker (also merged by TX)'),
    ('UNIT_NANOWORKER', 'Nanoworker', CIV, 'P2K space worker (also merged by OT)'),
    ('UNIT_BRACEWELL_PROBE', 'Bracewell Probe', CIV, 'P2K; GALACTIC only, untrainable on the Sol map'),
    ('UNIT_POSTHUMAN_WORK_CREW', 'Posthuman Work Crew', CIV, 'P2K space worker'),
    ('UNIT_COSMIC_WORKER', 'Cosmic Worker', CIV, 'P2K space worker'),
    ('UNIT_COSMIC_WORK_CREW', 'Cosmic Work Crew', CIV, 'P2K space worker'),
    ('UNIT_SHAPESHIFTING_WORK_CREW', 'Shapeshifting Work Crew', CIV, 'P2K space worker'),
    ('UNIT_HYPERINTELLIGENT_WORK_CREW', 'Hyperintelligent Work Crew', CIV, 'P2K space worker'),
]
SKIPPED = [
    ('UNIT_LUNAR_ROVER', 'Lunar Rover', 'surface vehicle, not a hull'),
    ('UNIT_MARSSETTLER', 'Martian Settler', 'surface unit (no spaceship sub-combat)'),
    ('UNIT_VENUS_SETTLER', 'Venus Settler', 'surface unit'),
    ('UNIT_MARTIAN_WORKER', 'Martian Worker', 'surface unit'),
    ('UNIT_VENUS_WORKER', 'Venus Worker', 'surface unit'),
    ('UNIT_LUNAR_WORKER', 'Lunar Worker', 'surface unit'),
    ('UNIT_LUNAR_BULLDOZER', 'Lunar Bulldozer', 'surface unit'),
    ('UNIT_ENERGY_ENTITY', 'Energy Swarm', 'P2K worker with no map category; not a craft (review NS, 2026-11-14)'),
]
MS_RULE = ('escort, interceptor, recon probe, police cutter: HULL+ESCORT; monitor and flagships: HULL+CAPITAL (a carrier '
           'flagship also CARRIER); carrier, repair tender, hospital ship: HULL+CARRIER; marines: INFANTRY; civilian craft '
           '(prospector, ice hauler, surveyor, courier, rescue tender): HULL+CIVIL')

# ------------------------------------------------------------------------------------------------------------------
# 3. Promotion lines and ranks
#    tech: (round-8 tech or None, live fallback or None). effects: tag -> value (all tags read by CvPromotionInfo::read,
#    CvInfos.cpp 4706ff, and scored by CvPlayerAI::AI_promotionValue)
# ------------------------------------------------------------------------------------------------------------------
ARMED = [E, CA, CR]
LINES = [
    dict(key='SPACE_GUNNERY', name='Gunnery', line_name='Space Gunnery Promotion Line', combats=ARMED, pacifist=True,
         ranks=[
             (None, None, {'iAttackCombatModifierChange': 10},
              'Hitting a moving ship from a moving ship is a problem of prediction: the gun must be aimed where the target will be when the shot arrives. Navies solved it with mechanical computers called rangekeepers, which tracked the target, predicted its course and corrected for wind and the wear of the barrels; the United States Navy first took one to sea aboard the battleship USS Texas in 1916. A warship of the Solar System faces the same problem over greater distances and at higher speeds, and its gunners train for it.'),
             (None, None, {'iAttackCombatModifierChange': 10},
              'The gun crews drill on firing solutions against faster and more distant targets until the routine holds under fire.'),
             (None, 'TECH_SOLAR_ORDNANCE', {'iAttackCombatModifierChange': 10, 'iChanceFirstStrikesChange': 1},
              'Fire control is tied to the ship\'s own sensors and to the fleet\'s, so the first shot is often fired before the enemy has a solution.'),
             (None, 'TECH_FUSION_SPACECRAFT', {'iAttackCombatModifierChange': 10},
              'Gunners learn to fire while their own ship is under fusion thrust, allowing for its acceleration in every solution.'),
             (None, 'TECH_WEAPONIZED_ANTIMATTER', {'iAttackCombatModifierChange': 15, 'iFirstStrikesChange': 1},
              'A master gunnery crew strikes first and hardest: the ship opens every engagement at the edge of its range.'),
         ]),
    dict(key='SPACE_EVASION', name='Evasion', line_name='Space Evasion Promotion Line', combats=ARMED, pacifist=True,
         ranks=[
             (None, None, {'iWithdrawalChange': 10},
              'In orbit the commonest danger is not an enemy but debris. The International Space Station fires its thrusters to step aside when a tracked fragment is predicted to pass too close; NASA counted 32 such debris avoidance maneuvers between 1999 and the end of 2022. Crews who read warnings early and move in time can break off a losing fight in the same way.'),
             (None, None, {'iWithdrawalChange': 10},
              'The helm keeps a reserve of propellant for a sudden change of orbit and never commits it to anything else.'),
             (None, 'TECH_FRICTIONLESS_FLIGHT', {'iWithdrawalChange': 10},
              'Pilots learn to break contact along orbits that an attacker cannot follow without spending far more fuel.'),
             (None, 'TECH_HZ_BEAMED_PROPULSION', {'iWithdrawalChange': 10},
              'Escape courses are planned before every engagement, so the ship can leave a lost fight within moments.'),
             (None, 'TECH_GRAVITY_CONTROL', {'iWithdrawalChange': 15},
              'A crew of this rank is almost never caught: it chooses when a fight begins and when it ends.'),
         ]),
    dict(key='SPACE_POINT_DEFENSE', name='Point Defense', line_name='Space Point Defense Promotion Line', combats=ARMED,
         pacifist=True,
         ranks=[
             (None, None, {'iDefenseCombatModifierChange': 10, 'iCollateralDamageProtection': 10},
              'Point defense protects a ship against whatever gets through: missiles, fragments, small craft. The Phalanx close-in weapon system, built by the Pomona division of General Dynamics, was tried aboard the destroyer leader USS King in 1973 and first fitted in full to the aircraft carrier USS Coral Sea in 1980; it finds, tracks and fires at incoming missiles by itself. Trained crews keep such guns tuned and the hull\'s shielding in good repair.'),
             (None, None, {'iDefenseCombatModifierChange': 10, 'iCollateralDamageProtection': 10},
              'The defense crews learn to sort real threats from decoys and to spread their fire across many small targets.'),
             ('TECH_HZ_DIRECTED_ENERGY_DEFLECTION', 'TECH_ADVANCED_SHIELDING',
              {'iDefenseCombatModifierChange': 10, 'iCollateralDamageProtection': 10},
              'Laser turrets that once pushed rocks off course now burn incoming missiles and fragments out of the sky.'),
             (None, 'TECH_PLANETARY_DEFENSES', {'iDefenseCombatModifierChange': 10, 'iCollateralDamageProtection': 10},
              'The ship\'s defenses are linked with those of the fleet and of nearby habitats into one shield.'),
             (None, 'TECH_WEAPONIZED_GRAVITY_FIELDS', {'iDefenseCombatModifierChange': 15, 'iCollateralDamageProtection': 15},
              'A veteran defense crew lets almost nothing reach the hull, and what does reach it strikes armor already braced for it.'),
         ]),
    dict(key='SPACE_BOARDING', name='Boarding', line_name='Space Boarding Promotion Line', combats=[INF, CA], pacifist=True,
         ranks=[
             (None, None, {'iCityAttack': 10, 'iCityDefense': 10},
              'To board an enemy vessel is to turn a fight between ships into a fight between soldiers. In the First Punic War the Romans, weaker at sea than Carthage, fitted their galleys with the corvus, a boarding bridge with an iron spike that held fast to the enemy deck; Polybius tells how it helped win the Battle of Mylae in 260 BC. Troops trained to fight through airlocks and narrow corridors take and hold habitats and ships the same way.'),
             (None, None, {'iCityAttack': 10, 'iCityDefense': 10, 'iCaptureResistanceModifierChange': 10},
              'Boarding teams learn to fight through a hull deck by deck and to hold their own corridors against boarders.'),
             (None, 'TECH_WARMACHINES', {'iCityAttack': 10, 'iCityDefense': 10},
              'Machines go through the hatch first: robot sappers open the way and draw the first fire.'),
             (None, 'TECH_ADVANCED_WARMACHINES', {'iCityAttack': 10, 'iCityDefense': 10, 'iCaptureResistanceModifierChange': 10},
              'The troops fight in pressurized and airless sections alike and know where every habitat keeps its control rooms.'),
             (None, 'TECH_MEGASTRONG_ALLOYS', {'iCityAttack': 15, 'iCityDefense': 15, 'iCaptureResistanceModifierChange': 10},
              'A veteran boarding force can take a habitat section by section with few losses, and hold its own against any assault.'),
         ]),
    dict(key='SPACE_LONG_PATROL', name='Long Patrol', line_name='Space Long Patrol Promotion Line', combats=[H],
         pacifist=False,
         ranks=[
             (None, None, {'iVisibilityChange': 1},
              'Long patrols are a contest of endurance. The physician Valeri Polyakov lived aboard the Mir space station for 437 days, from January 1994 to March 1995, still the longest single stay in space, to learn how the human body would bear a voyage to Mars. Crews hardened to long missions watch further, cost less to keep in service and cover more ground.'),
             (None, None, {'iUpkeepModifier': -10},
              'The crew learns to make its stores and spare parts last, and the craft needs less from home to stay in service.'),
             ('TECH_HZ_CYCLER_ORBITS', 'TECH_ORBITAL_MEGASTRUCTURES', {'iMovesChange': 1},
              'Navigators use the swing of the planets to shorten every passage between worlds.'),
             (None, 'TECH_NUCLEAR_PULSE_PROPULSION', {'iVisibilityChange': 1, 'iUpkeepModifier': -10},
              'Patrols last for years; the crew keeps watch over a wide sweep of space and asks little of the shipyards.'),
             (None, 'TECH_ANTIMATTER_ROCKETS', {'iMovesChange': 1},
              'A veteran long-patrol crew knows the lanes of the Solar System as a sailor knows home waters.'),
         ]),
    dict(key='SPACE_DAMAGE_CONTROL', name='Damage Control', line_name='Space Damage Control Promotion Line', combats=[H],
         pacifist=False,
         ranks=[
             (None, None, {'iFriendlyHealChange': 10},
              'Skylab, the first American space station, was damaged on its launch in May 1973: it lost its micrometeoroid shield and one of its main solar panels, and debris jammed the other. Its first crew put up a parasol sunshade through a small airlock to cool the overheated workshop, and on 7 June two of them went outside and freed the stuck solar panel. Crews trained in damage control repair their own craft wherever they are.'),
             (None, None, {'iNeutralHealChange': 10},
              'The crew carries patches, spare parts and the skill to fit them far from any friendly dock.'),
             ('TECH_HZ_IN_SPACE_ASSEMBLY', 'TECH_ORBITAL_MEGASTRUCTURES', {'iEnemyHealChange': 10},
              'Repair crews work in suits on the outside of the hull, even in hostile space.'),
             (None, 'TECH_HZ_SELF_REPLICATING_MACHINES', {'iSelfHealModifier': 5, 'iSameTileHealChange': 10},
              'Repair machines aboard print new parts from stored feedstock and help the craft that travel alongside.'),
             (None, 'TECH_MOLECULAR_ASSEMBLY', {'iFriendlyHealChange': 10, 'iNeutralHealChange': 10, 'iEnemyHealChange': 10},
              'A veteran damage-control crew can rebuild almost any part of its craft wherever it happens to be.'),
         ]),
]
ROMAN = ['I', 'II', 'III', 'IV', 'V']

ART_RANK = {
    'SPACE_GUNNERY': 'A silver gun turret firing a thin gold beam to the right at a small red target ring',
    'SPACE_EVASION': 'A small silver spacecraft swerving along a curved white trail away from a red streak',
    'SPACE_POINT_DEFENSE': 'A blue hexagonal shield in front of a ship\'s bow, three small red streaks breaking on it',
    'SPACE_BOARDING': 'An open round airlock hatch seen head-on, a gold grappling spike crossing it',
    'SPACE_LONG_PATROL': 'A white elliptical orbit around a small orange sun, a tiny ship on the far end of it',
    'SPACE_DAMAGE_CONTROL': 'A wrench crossed over a silver hull plate with a bright weld seam',
}

# ------------------------------------------------------------------------------------------------------------------
# 4. Writers
# ------------------------------------------------------------------------------------------------------------------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def rank_tech(rank):
    r8, live = rank[0], rank[1]
    if r8 and USE_R8_TECHS:
        return r8
    return live


def promo_type(line, i):
    return 'PROMOTION_HZ_%s%d' % (line['key'], i + 1)


def button(artid):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % artid


def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


LOST_TAGS = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def live_unit_blocks():
    """Live UnitInfo entries of the units NS merges into: Pepper2000 and the installed Horizons files."""
    files = [os.path.join(ASSETS, 'Modules', 'Pepper2000', 'P2K_CIV4UnitInfos.xml')]
    hdir = os.path.join(ASSETS, 'Modules', 'Horizons')
    files += [os.path.join(hdir, f) for f in sorted(os.listdir(hdir))
              if f.startswith('Horizons_') and f.endswith('_CIV4UnitInfos.xml')]
    out = {}
    for f in files:
        raw = io.open(f, encoding='utf-8').read()
        s = blank_comments(raw)
        for m in re.finditer(r'<UnitInfo>(.*?)</UnitInfo>', s, re.S):
            t = re.search(r'<Type>(.*?)</Type>', m.group(1)).group(1)
            out[t] = (os.path.basename(f), raw[m.start(1):m.end(1)])
    return out


def write(path, text):
    p = os.path.join(B, path)
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(p, 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write(text)


def gen():
    texts = []          # (key, english)
    art = []            # (id, kind, subject, brief)

    # unit combats
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch NS (round 8): sub-combats for space units. Generated by HorizonsDev/staging/NS/_work/gen_ns.py - do not edit. -->',
         '<!-- No stats on purpose: they only decide which promotions a unit may take (CvUnit::canAcquirePromotion). -->',
         '<Civ4UnitCombatInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitCombatInfos>']
    for key, disp, carried, note, brief in COMBATS:
        t = 'UNITCOMBAT_HZ_' + key
        artid = 'hz_ucombat_' + key.lower()
        x += ['\t\t<UnitCombatInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
              '\t\t\t<Button>%s</Button>' % button(artid), '\t\t</UnitCombatInfo>']
        texts.append(('TXT_KEY_' + t, disp))
        art.append((artid, 'promo', disp + ' (unit combat)', brief))
    x += ['\t</UnitCombatInfos>', '</Civ4UnitCombatInfos>', '']
    write(r'Modules\Horizons\Horizons_NS_CIV4UnitCombatInfos.xml', '\n'.join(x))

    # promotion lines
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch NS (round 8): promotion lines for space units. Generated by gen_ns.py - do not edit. -->',
         '<Civ4PromotionLineInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionLineInfos>']
    for L in LINES:
        t = 'PROMOTIONLINE_HZ_' + L['key']
        x += ['\t\t<PromotionLineInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
              '\t\t\t<Button>%s</Button>' % button('hz_promo_%s1' % L['key'].lower()),
              '\t\t\t<UnitCombatPrereqTypes>']
        x += ['\t\t\t\t<UnitCombatPrereqType>%s</UnitCombatPrereqType>' % c for c in L['combats']]
        x += ['\t\t\t</UnitCombatPrereqTypes>']
        if L['pacifist']:
            x += ['\t\t\t<NotOnUnitCombatTypes>', '\t\t\t\t<NotOnUnitCombatType>UNITCOMBAT_PACIFIST</NotOnUnitCombatType>',
                  '\t\t\t</NotOnUnitCombatTypes>']
        x += ['\t\t</PromotionLineInfo>']
        texts.append(('TXT_KEY_' + t, L['line_name']))
    x += ['\t</PromotionLineInfos>', '</Civ4PromotionLineInfos>', '']
    write(r'Modules\Horizons\Horizons_NS_CIV4PromotionLineInfos.xml', '\n'.join(x))

    # promotions (tag order as the live core file: PROMOTION_COMBAT2 / NAVIGATION1)
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch NS (round 8): six lines of five ranks for space hulls and space infantry. -->',
         '<!-- Generated by HorizonsDev/staging/NS/_work/gen_ns.py - do not edit. Who qualifies: the line\'s UnitCombatPrereqTypes,',
         '     restated on every rank as UnitCombats (CvPromotionInfo::setQualifiedUnitCombatTypes unites both). -->',
         '<Civ4PromotionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionInfos>']
    for L in LINES:
        for i, rank in enumerate(L['ranks']):
            t = promo_type(L, i)
            artid = 'hz_promo_%s%d' % (L['key'].lower(), i + 1)
            tech = rank_tech(rank)
            x += ['\t\t<PromotionInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
                  '\t\t\t<Help>TXT_KEY_%s_PEDIA</Help>' % t, '\t\t\t<Sound>AS2D_IF_LEVELUP</Sound>']
            if i > 0:
                x += ['\t\t\t<PromotionPrereq>%s</PromotionPrereq>' % promo_type(L, i - 1)]
            if tech:
                x += ['\t\t\t<TechPrereq>%s</TechPrereq>' % tech]
            x += ['\t\t\t<PromotionLine>PROMOTIONLINE_HZ_%s</PromotionLine>' % L['key'],
                  '\t\t\t<iLinePriority>%d</iLinePriority>' % (i + 1), '\t\t\t<UnitCombats>']
            for c in L['combats']:
                x += ['\t\t\t\t<UnitCombat>', '\t\t\t\t\t<UnitCombatType>%s</UnitCombatType>' % c,
                      '\t\t\t\t\t<bUnitCombat>1</bUnitCombat>', '\t\t\t\t</UnitCombat>']
            x += ['\t\t\t</UnitCombats>']
            if L['pacifist']:
                x += ['\t\t\t<NotOnUnitCombatTypes>',
                      '\t\t\t\t<NotOnUnitCombatType>UNITCOMBAT_PACIFIST</NotOnUnitCombatType>', '\t\t\t</NotOnUnitCombatTypes>']
            for tag, val in rank[2].items():
                x += ['\t\t\t<%s>%d</%s>' % (tag, val, tag)]
            x += ['\t\t\t<Button>%s</Button>' % button(artid), '\t\t</PromotionInfo>']
            disp = '%s %s' % (L['name'], ROMAN[i])
            texts.append(('TXT_KEY_' + t, disp))
            texts.append(('TXT_KEY_%s_PEDIA' % t, rank[3]))
            art.append((artid, 'promo', disp + ' (promotion)',
                        '%s; %s small gold chevron%s along the bottom edge mark the rank. Deep blue ground; one bold emblem that reads at 32 pixels; no text.'
                        % (ART_RANK[L['key']], ['one', 'two', 'three', 'four', 'five'][i], '' if i == 0 else 's')))
    x += ['\t</PromotionInfos>', '</Civ4PromotionInfos>', '']
    write(r'Modules\Horizons\Horizons_NS_CIV4PromotionInfos.xml', '\n'.join(x))

    # merge entries
    live = live_unit_blocks()
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch NS (round 8): gives the live space units the UNITCOMBAT_HZ_SPACE_* sub-combats. -->',
         '<!-- Sparse merge entries (CvXMLLoadUtilitySet.cpp 1631-1643, case 5-2): CvUnitInfo::copyNonDefaults unites the',
         '     SubCombatTypes lists (CvUnitInfo.cpp 5539, CopyNonDefaultsFromVector, CvXMLLoadUtility.h 679-691), so the',
         '     units keep every sub-combat they have. FormationType is restated as FORMATION_TYPE_DEFAULT so that the engine',
         '     keeps the live value; CivilizationNames / ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier are',
         '     restated verbatim where the live unit has them (memory c2c-merge-entry-losses). Generated by gen_ns.py. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for t, disp, subs, note in UNITS:
        if t not in live:
            sys.exit('live unit not found: ' + t)
        src, block = live[t]
        x += ['\t\t<!-- %s (%s) -->' % (disp, src), '\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<SubCombatTypes>']
        x += ['\t\t\t\t<SubCombatType>%s</SubCombatType>' % c for c in subs]
        x += ['\t\t\t</SubCombatTypes>']
        bl = blank_comments(block)
        for tag in LOST_TAGS:
            m = re.search(r'<%s>.*?</%s>|<%s/>' % (tag, tag, tag), bl, re.S)
            if m:
                x += ['\t\t\t' + block[m.start():m.end()].strip()]
        x += ['\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    x += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(r'Modules\Horizons\zDepend_Horizons_NS_CIV4UnitInfos.xml', '\n'.join(x))

    # game text
    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts:
        x += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    x += ['</Civ4GameText>', '']
    write(r'XML\GameText\Modules\Horizons\Horizons_NS_CIV4GameText.xml', '\n'.join(x))

    # tables
    rows = ['kind\tType\tdisplay\tcarried_by_or_added\tnote']
    for key, disp, carried, note, brief in COMBATS:
        rows.append('combat\tUNITCOMBAT_HZ_%s\t%s\t%s\t%s' % (key, disp, carried, note))
    for t, disp, subs, note in UNITS:
        rows.append('unit\t%s\t%s\t%s\t%s' % (t, disp, ','.join(subs), note))
    for t, disp, note in SKIPPED:
        rows.append('skip\t%s\t%s\t-\t%s' % (t, disp, note))
    rows.append('ms\t(new MS units)\trule for batch MS\t%s\tput them in SubCombatTypes of the unit itself; NS adds them to live units only' % MS_RULE)
    write('subcombats_NS.tsv', '\n'.join(rows) + '\n')
    write('art_NS.tsv', '\n'.join(['id\tkind\tsubject\tbrief'] + ['\t'.join(a) for a in art]) + '\n')
    print('NS: %d unit combats, %d lines, %d promotions, %d merge entries, %d texts, %d art rows'
          % (len(COMBATS), len(LINES), sum(len(L['ranks']) for L in LINES), len(UNITS), len(texts), len(art)))


if __name__ == '__main__':
    gen()
