# -*- coding: utf-8 -*-
"""Generator for batch UD of round 11 "Grandeur": 25 Earth units that close the gaps of the live Atomic and
Information land lines (plan rows batch = UD of content/r11/units/UNITS_PLAN_R11.tsv), and the merge entries that
give the live units their upgrade edges into them.

ONE table (UNITS below) holds every name, number and text. Every unit is a deep copy of a LIVE UnitInfo (as the game
merges it: base entry + every later merge entry, live_ud.py) with the edits of its row; every art define a deep copy
of a live UnitArtInfo with a new Type, Button and (where the row says so) fScale. Prices: the generator reads the
round-11 tech plan / the frozen cost columns at run time and prints the cost column's live unit range next to each
price (guide 4.2); the price itself is the plan's line interpolation (UNITS_BRIEF_NOTES_R11 3).
Re-run after any edit:  python gen_ud.py
Writes: Modules/Horizons/Horizons_UD_CIV4UnitInfos.xml, Modules/Horizons/zDepend_Horizons_UD_CIV4UnitInfos.xml,
Modules/Horizons/Horizons_UD_CIV4ArtDefines_Unit.xml, XML/GameText/Modules/Horizons/Horizons_UD_CIV4GameText.xml,
art_UD.tsv, _work/table_ud.tsv."""
import os, re, copy, csv
from lxml import etree
from live_ud import load, ln, kids, strip_ns, MOD, HZ

HERE = os.path.dirname(os.path.abspath(__file__))
UD = os.path.abspath(os.path.join(HERE, '..'))
R11 = os.path.join(HZ, 'content', 'r11')
UNITS_LIVE = load('UnitInfo')
ARTS = load('UnitArtInfo')

# ------------------------------------------------------------------ schema order (new tags go where the schema puts them)
_s = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml'), encoding='utf-8', errors='replace').read()
_a = _s.find('<ElementType name="UnitInfo"')
ORDER = re.findall(r'<element type="([^"]+)"', _s[_a:_s.find('</ElementType>', _a)])
POS = dict((t, i) for i, t in enumerate(ORDER))

# ------------------------------------------------------------------ technologies: live column, new column, cost column
LIVE_COL, NEW_COL, COST_COL = {}, {}, {}
for line in open(os.path.join(R11, 'units', '_work', 'techs_by_col.txt'), encoding='utf-8'):
    f = line.split(None, 2)
    if len(f) == 3 and f[0].isdigit():
        for part in f[2].split(';'):
            k = part.split('=')[0].strip()
            if k:
                LIVE_COL['TECH_' + k] = int(f[0])
for r in csv.DictReader(open(os.path.join(R11, 'weave', 'grid_after.tsv'), encoding='utf-8'), delimiter='\t'):
    NEW_COL[r['type']] = int(r['x_new'])
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t'):
    COST_COL[r['type']] = int(r['cost_col'])
for r in csv.DictReader(open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t'):
    if r['cost_col']:
        COST_COL[r['type']] = int(r['cost_col'])
    if r['x_new']:
        NEW_COL[r['type']] = int(r['x_new'])
CL = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    if not r['cost_col']:
        continue
    cc = int(r['cost_col'])
    rec = CL.setdefault(cc, {'min': None, 'max': None, 'med': []})
    if r['min_unit']:
        rec['min'] = min(int(r['min_unit']), rec['min'] or 10 ** 9)
        rec['max'] = max(int(r['max_unit']), rec['max'] or 0)
    if r['median_unit']:
        rec['med'].append(int(r['median_unit']))


def unit_band(tech):
    """the live unit cost range of cost_col -3 .. +3 (validator rule R8-U6 reads the same table)."""
    cc = COST_COL.get(tech)
    if cc is None:
        return None, None, None, None
    rng = [CL[c] for c in range(cc - 3, cc + 4) if c in CL]
    lo = min([x['min'] for x in rng if x['min']] or [0])
    hi = max([x['max'] for x in rng if x['max']] or [0])
    meds = sorted(m for x in rng for m in x['med'])
    return cc, lo, hi, (meds[len(meds) // 2] if meds else None)


def X(s):
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value):
    """Set leaf <tag> (or replace a block when value is an element); a NEW tag goes to its schema position."""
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
        if c is not None:
            el.remove(c)


def lst(tag, item, values):
    return X('<%s>%s</%s>' % (tag, ''.join('<%s>%s</%s>' % (item, v, item) for v in values), tag))


def props(*rows):
    """rows of (PROPERTY, city amount, plot amount) -> PropertyManipulators (the live constant-source form)."""
    return X('<PropertyManipulators>' + ''.join(
        '<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
        '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType><iAmountPerTurn>%d</iAmountPerTurn>'
        '</PropertySource>' % (p, o, a) for p, c, pl in rows for o, a in (('GAMEOBJECT_CITY', c), ('GAMEOBJECT_PLOT', pl)))
        + '</PropertyManipulators>')


def heals(*rows):
    return X('<HealUnitCombatTypes>' + ''.join(
        '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal>'
        '</HealUnitCombatType>' % r for r in rows) + '</HealUnitCombatTypes>')


def combat_mods(*rows):
    return X('<UnitCombatMods>' + ''.join(
        '<UnitCombatMod><UnitCombatType>%s</UnitCombatType><iUnitCombatMod>%d</iUnitCombatMod></UnitCombatMod>' % r
        for r in rows) + '</UnitCombatMods>')


def or_buildings(*b):
    return lst('PrereqOrBuildings', 'BuildingType', b)


def mesh(src_unit, own, groups=None, group_size=None):
    """keep the clone's mesh block; groups=None: only group 0's define becomes the own define; else replace the groups
    by [(iRequired, define)], the own define first (it gives the button, CvUnitInfo::updateArtDefineButton)."""
    m = strip_ns(copy.deepcopy(child(src_unit, 'UnitMeshGroups')))
    gs = [c for c in m if ln(c) == 'UnitMeshGroup']
    if groups is None:
        child(gs[0], 'EarlyArtDefineTag').text = own
        return m
    for g in gs:
        m.remove(g)
    for tag in ('iGroupSize', 'iMeleeWaveSize'):
        if group_size is not None and child(m, tag) is not None:
            child(m, tag).text = str(group_size)
    for req, art in groups:
        m.append(X('<UnitMeshGroup><iRequired>%d</iRequired><EarlyArtDefineTag>%s</EarlyArtDefineTag></UnitMeshGroup>'
                   % (req, own if art == 'OWN' else art)))
    return m


# =========================================================================================================== THE TABLE
# slot, type, name, src (clone), tech, cost, combat, art (donor define, fScale or None), groups / gsize (None = the
# clone's mesh with the own define in group 0), up (own UnitUpgrades), into (live units that get the edge by merge),
# edit {tag: value} applied after the copy (value None = drop the tag), pedia, help, brief, why (diff justification).
UNITS = []


def unit(**kw):
    kw.setdefault('groups', None)
    kw.setdefault('gsize', None)
    kw.setdefault('edit', {})
    UNITS.append(kw)


unit(slot='UD01', type='UNIT_HZ_MOBILE_SURGICAL_HOSPITAL', name='Mobile Surgical Hospital', src='UNIT_AMBULANCE_II',
     tech='TECH_MODERN_HEALTH_CARE', cost=1100, combat=27,
     art=('ART_DEF_UNIT_WWII_AMBULANCE', 0.37), groups=[(1, 'OWN'), (1, 'ART_DEF_UNIT_MEDIC')], gsize=2,
     up=['UNIT_HZ_FORWARD_SURGICAL_TEAM'], into=['UNIT_AMBULANCE_II'],
     edit={'iNumHealSupport': 12, 'iBaseUpkeep': 11, 'iAsset': 13, 'iWithdrawalProb': 17,
           'HealUnitCombatTypes': heals(('UNITCOMBAT_HEALS_AS_PEOPLE', 28, 11), ('UNITCOMBAT_HEALS_AS_ANIMALS', 24, 8)),
           'PropertyManipulators': props(('PROPERTY_DISEASE', -33, -18))},
     why='ground healer step Ambulance (WWII) x90 -> here x94 -> FST x109; heal 25+8 -> 28+11, disease -30/-16 -> -33/-18, heal support 11 -> 12; cargo 2 kept',
     pedia="Wounded soldiers had always died on the long road back to a hospital. The United States Army's answer was the Mobile Army Surgical Hospital, devised in the last months of the Second World War and tested in Korea from 1950 to 1953. Each unit was a tented hospital with its own surgeons, nurses, generators and trucks, planned for sixty beds but often stretched to two hundred, set up a few miles behind the front and moved whenever the front moved. Small helicopters with stretchers fixed to their skids flew many casualties straight from the fighting to the operating tents, and a wounded man who reached a MASH alive was very likely to survive. The last of them, the 212th, cared for victims of the Pakistan earthquake of October 2005 and in October 2006 became a combat support hospital.",
     help="The ground healer between the WWII ambulance and the forward surgical team: it heals units on and around its tile, lowers disease in its city and carries two units. Needs a hospital or healthcare megacomplex.",
     brief="A cluster of olive-green army tents with a large red cross on the roof of the biggest, an ambulance truck parked beside it and a small bubble-canopy helicopter landing on a dusty pad in front.")

unit(slot='UD02', type='UNIT_HZ_FORWARD_SURGICAL_TEAM', name='Forward Surgical Team', src='UNIT_AMBULANCE_II',
     tech='TECH_HZ_MEDICAL_IMAGING', cost=1900, combat=46,
     art=('ART_DEF_UNIT_MEDIC', None), groups=[(2, 'OWN'), (1, 'ART_DEF_UNIT_HUMVEE')], gsize=3,
     up=['UNIT_MEDEVAC_DROPSHIP', 'UNIT_MEDICAL_LAB_TECH'], into=[],
     edit={'iNumHealSupport': 13, 'iBaseUpkeep': 12, 'iAsset': 15, 'iWithdrawalProb': 20,
           'HealUnitCombatTypes': heals(('UNITCOMBAT_HEALS_AS_PEOPLE', 31, 14), ('UNITCOMBAT_HEALS_AS_ANIMALS', 27, 10)),
           'PropertyManipulators': props(('PROPERTY_DISEASE', -37, -21))},
     why='second ground healer step MASH x94 -> here x109 -> Medevac Dropship x132 / Medical Lab Technician x124; heal 31+14 (Lab Tech 35+18, Dropship 37+20), disease -37/-21, heal support 13; cargo 2 kept (the Dropship has cargo, the Lab Tech none: the unit is hidden only when both are available)',
     pedia="In the 1990s the United States Army split surgery off from its field hospitals into small teams that could follow the fighting troops. A forward surgical team has about twenty people, among them four surgeons, with two operating tables and supplies for some thirty operations, packed into inflatable shelters that can be working within an hour or two of arrival. Its task is not full repair but damage control: to stop bleeding, keep the patient alive and send him on to a larger hospital. Portable ultrasound let its surgeons look for internal bleeding at the stretcher side within minutes. The wars in Afghanistan and Iraq were the first in which such teams were used widely, and the Army later rebuilt them as forward resuscitative and surgical teams.",
     help="A small surgical team that follows the army: it heals units on and around its tile faster than the mobile surgical hospital, lowers disease in its city and carries two units. Upgrades to the medevac dropship or the medical lab technician.",
     brief="Four medics in desert camouflage carrying a stretcher toward an inflatable tan shelter with a red cross, a field vehicle parked beside it and a small ultrasound screen glowing inside the open flap.")

unit(slot='UD03', type='UNIT_HZ_BODY_ARMORED_INFANTRY', name='Body-Armored Infantry', src='UNIT_MODERN_INFANTRY',
     tech='TECH_COMPOSITES', cost=1450, combat=58,
     art=('ART_DEF_UNIT_MODERN_INFANTRY', 0.45),
     up=['UNIT_HZ_NETWORKED_INFANTRY'], into=['UNIT_MODERN_INFANTRY', 'UNIT_HZ_MOUNTAIN_INFANTRY'],
     edit={},
     why='rifle line: Modern Infantry x92 (targets x118-x129) and Mountain Infantry x88 -> here x101 -> Networked Infantry x108; strength 50 -> 58 (Networked 66)',
     pedia="For most of the twentieth century a soldier's helmet stopped little more than splinters. In 1965 the chemist Stephanie Kwolek, working on fibres for tyres, discovered the polymer from which Kevlar is spun, an aramid whose fibres are far stronger than steel of the same weight; it was sold from the early 1970s. The United States armed forces built their Personnel Armor System for Ground Troops around it: a helmet and a vest of woven aramid layers, first worn in action during the invasion of Grenada in 1983. Ceramic plates slid into pockets on the vest later added protection against rifle bullets. Body armour changed the arithmetic of the battlefield: many wounds that had been fatal now were not, and infantry could fight on through fire that would once have stopped them.",
     help="The rifle infantry between modern infantry and networked infantry: stronger than its predecessors, a solid city defender and field soldier. Mountain infantry and modern infantry can upgrade into it.",
     brief="Three infantrymen in woodland camouflage with rounded aramid helmets and bulky fragmentation vests advancing through a ruined village, rifles raised.")

unit(slot='UD04', type='UNIT_HZ_ANTI_MATERIEL_SNIPERS', name='Anti-Materiel Snipers', src='UNIT_MSNIPER',
     tech='TECH_STEALTH', cost=1800, combat=85,
     art=('ART_DEF_UNIT_MODERN_SNIPER', 0.46),
     up=['UNIT_HTSNIPER'], into=['UNIT_MSNIPER'],
     edit={'iInterceptionProbability': 17, 'iDropRange': 8, 'iWithdrawalProb': 42, 'iBaseUpkeep': 11, 'iAsset': 14,
           'UnitCombatMods': combat_mods(('UNITCOMBAT_WHEELED', 25), ('UNITCOMBAT_HELICOPTER', 25))},
     why='sniper line Modern Sniper x96 -> here x106 -> High Tech Sniper x130; strength 70 -> 85 (HT 150), interception 15 -> 17, drop range 7 -> 8, withdrawal 40 -> 42; NEW +25 against wheeled vehicles and helicopters (the anti-materiel role; strength 95 of the plan cut to 85 to stay on the line curve per hammer)',
     pedia="The first rifles made to fight machines rather than men were the German Mauser anti-tank rifles of 1918, which fired a 13 millimetre bullet through the thin armour of early tanks. Armour soon outgrew them, but the idea returned in the 1980s with accurate semi-automatic rifles firing the 12.7 millimetre round of the heavy machine gun. In the hands of a trained marksman they could disable a parked aircraft, a radar, a truck engine or a stockpile of munitions from well over a kilometre away, at a fraction of the cost of the target. United States Marines used them during the Gulf War of 1991, and since then many armies have given such rifles to sniper teams, bomb-disposal units and the crews of patrol boats.",
     help="The sniper team between the modern sniper and the high tech sniper: it strikes first, slips away from losing fights and is especially effective against wheeled vehicles and helicopters. It can steal plans and sabotage, like other sniper teams.",
     brief="A sniper in a desert-pattern ghillie hood lying prone on a rocky ridge behind a very long, heavy rifle on a bipod with a large muzzle brake, a spotter with binoculars beside him.")

unit(slot='UD05', type='UNIT_HZ_COMBAT_CONTROLLERS', name='Combat Controllers', src='UNIT_SPECIAL_FORCES',
     tech='TECH_HZ_SATELLITE_NAVIGATION', cost=2100, combat=95,
     art=('ART_DEF_UNIT_ROYAL_SPECIAL_FORCES', 0.45),
     up=['UNIT_SPECIAL_INFANTRY', 'UNIT_HTSNIPER'], into=['UNIT_SPECIAL_FORCES'],
     edit={'iDropRange': 10, 'iWithdrawalProb': 25, 'iInterceptionProbability': 10, 'iBaseUpkeep': 12, 'iAsset': 16},
     why='special-forces line Special Forces x96 -> here x106 -> Special Infantry x124 and High Tech Sniper x130 (the second target is the clone\'s own: Special Infantry has no paradrop role, so with it alone this unit would lose its drop role at x124); strength 75 -> 95 (SI 110), drop range 7 -> 10, withdrawal 20 -> 25, interception 5 -> 10; every Special Forces role and gate kept (Bivouac Grounds, the paradrop AI)',
     pedia="An air force can only strike what someone on the ground has found for it. The United States Air Force formed combat control teams in 1953 from its wartime pathfinders: small groups who jumped in ahead of an airborne landing to mark drop zones and direct the transport aircraft. Their task grew into the guidance of air strikes in support of troops on the ground. In the autumn of 2001 combat controllers were among the first American soldiers in Afghanistan, riding with small special forces teams and the fighters of the Northern Alliance; with laser designators and positions from satellite navigation they directed bombers circling overhead onto targets they could see. American officials later said that most of the air strikes of that campaign had been called in by them.",
     help="A special forces team that guides air power, between the special forces and the special infantry or high tech sniper: it can be dropped from farther away, strikes first, slips away from losing fights, steals plans and sabotages.",
     brief="Two soldiers in mixed civilian and military clothing kneeling on a mountain ridge, one aiming a boxy laser designator on a tripod, the other speaking into a radio handset, a bomber contrail in the sky above.")

unit(slot='UD06', type='UNIT_HZ_GRENADE_LAUNCHER_TEAM', name='Grenade Launcher Team', src='UNIT_MODERN_MACHINE_GUN',
     tech='TECH_MODERN_WARFARE', cost=1350, combat=62,
     art=('ART_DEF_UNIT_MODERN_MACHINE_GUN', 0.46),
     up=['UNIT_UNMANNED_MACHINE_GUN'], into=['UNIT_MODERN_MACHINE_GUN'],
     edit={'UnitCombatMods': combat_mods(('UNITCOMBAT_GUN', 65), ('UNITCOMBAT_MOUNTED', 65), ('UNITCOMBAT_ARCHER', 85),
                                         ('UNITCOMBAT_MELEE', 100), ('UNITCOMBAT_ANIMAL', 100), ('UNITCOMBAT_WHEELED', 25)),
           'iInterceptionProbability': 21},
     why='machine-gun line Modern Machine Gun x92 -> here x98 -> Unmanned Machine Gun x119; strength 55 -> 62 (plan 70 cut to stay on the curve per hammer), bonuses vs gun / mounted / archer 50/50/75 -> 65/65/85 (UMG 100/100/100), melee / animal 100 kept, NEW +25 vs wheeled (UMG +75: grenades against soft-skinned vehicles), interception 20 -> 21; still a defence-only unit like its line',
     pedia="An automatic grenade launcher fires small explosive grenades the way a machine gun fires bullets, in long belts, so that a crew of two or three can cover an area rather than a single target. The United States Navy developed the Mark 19 for the river patrol boats of the Vietnam War; production weapons reached Vietnam early in 1968 on boats and helicopters. The Soviet Union's AGS-17 followed in the early 1970s and was used heavily in Afghanistan in the 1980s. Mounted on vehicles or on low tripods, such weapons could reach troops sheltering behind walls or in ditches more than a kilometre away, and they became a standard support weapon of mechanized and motorized infantry.",
     help="The defensive support team between the modern machine gun and the unmanned machine gun: very strong against infantry, mounted troops and archers, and able to shoot down some aircraft. It cannot attack.",
     brief="A two-man crew behind a squat black automatic grenade launcher on a low tripod behind sandbags, a long belt of fat grenades feeding into its side, puffs of smoke on a hillside in the distance.")

unit(slot='UD07', type='UNIT_HZ_THERMOBARIC_ROCKET_TEAM', name='Thermobaric Rocket Team', src='UNIT_MODERN_FLAMETHROWER',
     tech='TECH_INFORMATION_LIFESTYLE', cost=1700, combat=66,
     art=('ART_DEF_UNIT_SAM_INFANTRY', None),
     up=['UNIT_PLASMA_THROWER'], into=['UNIT_MODERN_FLAMETHROWER'],
     edit={'iCityAttack': 25},
     why='flame line Modern Flamethrower x99 -> here x105 -> Plasmathrower x125; strength 55 -> 66 (plan 70 cut to the curve), city attack 20 -> 25; collateral 100 and every bonus kept',
     pedia="The man-carried flamethrower of the world wars had a short range and a heavy, dangerous tank on the operator's back. Armies replaced it with rockets. The United States Army stopped using portable flamethrowers in 1978 and relied on the M202, a four-tube launcher of incendiary rockets. Soviet designers, who had studied the American weapon, produced the RPO Rys in the mid-1970s and then the RPO-A, a single-use tube firing a thermobaric warhead, which disperses a cloud of fuel and ignites it, producing a long blast and pressure wave that is most destructive inside buildings, bunkers and caves. Such weapons were used in Afghanistan and in Chechnya, and international lawyers have argued since about how far their effects on people can be squared with the laws of war.",
     help="The assault weapon team between the modern flamethrower and the plasmathrower: it damages several defenders at once and is strong against cities, infantry and animals, but weak against tanks and without defensive bonuses.",
     brief="A soldier kneeling at the corner of a ruined concrete building with a long olive-green rocket tube on his shoulder, a second soldier behind him carrying two spare tubes on his back.")

unit(slot='UD08', type='UNIT_HZ_LOITERING_MUNITION_TEAM', name='Loitering Munition Team', src='UNIT_AT_INFANTRY',
     tech='TECH_UNMANNED_AIR_VEHICLES', cost=2000, combat=76,
     art=('ART_DEF_UNIT_AT_INFANTRY', 0.45),
     up=['UNIT_SPECIAL_INFANTRY'], into=['UNIT_AT_INFANTRY'],
     edit={'iInterceptionProbability': 18,
           'UnitCombatMods': combat_mods(('UNITCOMBAT_GUN', -50), ('UNITCOMBAT_TRACKED', 75), ('UNITCOMBAT_WHEELED', 75),
                                         ('UNITCOMBAT_HELICOPTER', 25))},
     why='anti-armour line Anti-Tank x101 -> here x108 -> Special Infantry x124; strength 55 -> 76 (plan 75, set to the curve), tracked / wheeled bonus 50 -> 75, NEW +25 against helicopters, interception 15 -> 18; the -50 against guns kept',
     pedia="A loitering munition is part missile and part drone: it is launched toward an area, circles there while its operator or its own sensors look for a target, and then dives onto it. Israel's Harpy, first tested in 1989, was built to wait over enemy territory and strike the radars of air defences as soon as they were switched on. Small electric models followed that fold into a tube a soldier can carry in a backpack; American infantry received them in Afghanistan from 2012. With a camera in its nose, a loitering munition lets a team find a tank or a gun behind a hill, follow it and choose when to strike, and the operator can still call off an attack in the last seconds.",
     help="The anti-armour team between the anti-tank infantry and the special infantry: very strong against tanks and wheeled vehicles, good against helicopters, weak against riflemen. Best used to counter enemy armour.",
     brief="A soldier crouching in tall grass launching a small winged drone from a tube on the ground, a second soldier watching its camera feed on a handheld tablet.")

unit(slot='UD09', type='UNIT_HZ_MOBILE_POINT_DEFENCE', name='Mobile Point Defence', src='UNIT_MOBILE_SAM',
     tech='TECH_HZ_MISSILE_DEFENSE', cost=2000, combat=85,
     art=('ART_DEF_UNIT_MOBILE_SAM', 0.6),
     up=['UNIT_ACVSAM'], into=['UNIT_MOBILE_SAM'],
     edit={'iInterceptionProbability': 60, 'iWithdrawalProb': 42, 'iBaseUpkeep': 3},
     why='air-defence line Mobile SAM x100 -> here x111 -> ACV SAM x119; strength 70 -> 85 (ACV 100), interception 50 -> 60 (ACV 70), withdrawal 40 -> 42, upkeep 2 -> 3 (ACV 4); helicopter bonus 200 kept',
     pedia="Armoured columns on the move need air defence that moves with them. The Soviet 2K22 Tunguska, officially accepted into service in September 1982, put two pairs of 30 millimetre cannon and eight guided missiles on one tracked chassis together with its own search and tracking radars, so that a single vehicle could find a low-flying aircraft or helicopter, chase it with missiles at longer range and finish it with gunfire close in. Western armies built similar gun and missile vehicles and short-range missile carriers on trucks and tracks. From the 1990s the same systems were asked to do something new: to shoot down cruise missiles, guided bombs, rockets and, later, small drones, targets far smaller and faster than any aircraft.",
     help="The mobile air defence between the mobile SAM and the ACV SAM: it shoots down most enemy aircraft that attack nearby, is deadly against helicopters and escapes from many lost fights. Needs vehicles and fuel.",
     brief="A tracked armoured vehicle with a big round radar dish turning on top of its turret, twin cannon barrels and boxy missile tubes on each side, standing at the edge of a birch forest.")

unit(slot='UD10', type='UNIT_HZ_MINE_PROTECTED_VEHICLE', name='Mine-Protected Vehicle', src='UNIT_MECHANIZED_INFANTRY',
     tech='TECH_COMMUNICATION_NETWORKS', cost=2000, combat=85,
     art=('ART_DEF_UNIT_POLICE_APC', 0.47),
     up=['UNIT_FUTURE_APC'], into=['UNIT_MECHANIZED_INFANTRY'],
     edit={'iInterceptionProbability': 22, 'iBaseUpkeep': 3},
     why='APC line Modern APC x101 -> here x108 -> Hi-Tech APC x119; strength 70 -> 85 (H-APC 100), interception 20 -> 22; cargo 3, city defence and the march / amphibious promotions kept; combat class TRACKED of the clone kept (a wheeled vehicle in a tracked class - the promotions of the line stay)',
     pedia="Land mines and roadside bombs kill more passengers of ordinary armoured vehicles than enemy guns do, because a flat-bottomed hull takes the full force of a blast from below. In the wars of Rhodesia and South-West Africa in the 1970s engineers in Rhodesia and South Africa built troop carriers that sat high above the ground on a V-shaped hull, which sends the blast outward and away from the crew; the South African Buffel and Casspir were made in large numbers. When roadside bombs became the main killer of American soldiers in Iraq, the United States bought thousands of such vehicles from 2007 under its MRAP programme, for mine-resistant ambush-protected, and casualties in them fell sharply.",
     help="The armoured personnel carrier between the modern APC and the hi-tech APC: it carries three units, defends cities well and is strong against wheeled vehicles.",
     brief="A tall, boxy, sand-coloured armoured truck on four big wheels with a sharply angled V-shaped belly, small thick windows and a gun turret on the roof, driving along a dusty road.")

unit(slot='UD11', type='UNIT_HZ_AIR_CUSHION_ASSAULT_CRAFT', name='Air-Cushion Assault Craft', src='UNIT_MODERN_HOVERCRAFT',
     tech='TECH_HZ_SMART_FABRICS', cost=2100, combat=85,
     art=('ART_DEF_UNIT_MODERN_HOVERCRAFT', 0.34),
     up=['UNIT_HITECH_HOVERCRAFT'], into=['UNIT_MODERN_HOVERCRAFT'],
     edit={'iCargo': 4, 'iBaseUpkeep': 5},
     why='hovercraft line Modern Hovercraft x98 -> here x111 -> Hi-Tech Hovercraft x132; strength 75 -> 85 (HT 100), cargo 3 -> 4 (HT 5); smart fabrics = the flexible skirts that hold the air cushion',
     pedia="On 25 July 1959 Christopher Cockerell's experimental SR.N1 crossed the English Channel on a cushion of air. A hovercraft rides on air blown under it and held in by a flexible skirt of rubberised fabric, so it can cross water, mud, ice and beaches alike. Navies saw a landing craft that need not stop at the waterline. The United States Navy's Landing Craft Air Cushion, which entered service in the mid-1980s, carries a main battle tank or some sixty tonnes of cargo from ships far offshore at more than 40 knots and drives straight up the beach, and it can land on a far greater share of the world's coasts than boats that must ground in shallow water. The Soviet Zubr class of the late 1980s, the largest military hovercraft, can carry three tanks.",
     help="The assault hovercraft between the modern hovercraft and the hi-tech hovercraft: it moves fast over land and water alike, carries four units and attacks well, but has no defensive bonuses.",
     brief="A huge grey hovercraft with two big ducted propellers at the rear and a black rubber skirt, roaring up onto a sandy beach in a cloud of spray, a tank visible on its open deck.")

unit(slot='UD12', type='UNIT_HZ_DRONE_RECON_TEAM', name='Drone Reconnaissance Team', src='UNIT_HZ_LONG_RANGE_PATROL',
     tech='TECH_UNMANNED_AIR_VEHICLES', cost=1700, combat=45,
     art=('ART_DEF_UNIT_HZ_LONG_RANGE_PATROL', 0.43),
     up=['UNIT_UNMANNED_TRIKE'], into=['UNIT_HZ_LONG_RANGE_PATROL', 'UNIT_MOTORCYCLE'],
     edit={'iWithdrawalProb': 85, 'iBaseUpkeep': 2},
     why='recon line Long-Range Patrol x90 / Motorcycle x79 -> here x108 -> Unmanned Trike x119; strength 32 -> 45 (Trike 50), withdrawal 80 -> 85 (Trike 90), upkeep 1 -> 2 (Trike 2)',
     pedia="Scouts had always had to go and look for themselves. Small drones let a patrol see over the next hill without climbing it. From the early 2000s the United States Army issued the RQ-11 Raven, an electric aircraft of about two kilograms that a soldier launches by throwing it into the wind, steers from a handheld control unit and brings down on open ground; it sends back pictures from a daylight or an infrared camera for an hour or more. Thousands were made, and other armies adopted similar machines. Even smaller drones followed, some no bigger than a hand, and a reconnaissance team came to carry its own eyes in the sky.",
     help="The reconnaissance team between the long-range patrol and the unmanned trike: fast, it nearly always escapes from a lost fight and is best at exploring and scouting ahead of an army.",
     brief="A soldier beside a camouflaged off-road vehicle throwing a small grey drone with long thin wings into the air like a glider, a second soldier holding a chunky handheld controller.")

unit(slot='UD13', type='UNIT_HZ_AVIONICS_TECHNICIANS', name='Avionics Technicians', src='UNIT_ASTRONAUTIC_TECHNICIAN',
     tech='TECH_FLASH_MEMORY', cost=1450, combat=30,
     art=('ART_DEF_UNIT_JET_TECHNICIAN', 0.45),
     up=['UNIT_SERVICE_DROID'], into=['UNIT_ASTRONAUTIC_TECHNICIAN'],
     edit={'iNumHealSupport': 12, 'iBaseUpkeep': 10, 'iAsset': 13,
           'HealUnitCombatTypes': heals(('UNITCOMBAT_HEALS_AS_AIRCRAFT', 35, 18), ('UNITCOMBAT_HEALS_AS_SPACECRAFT', 23, 0),
                                        ('UNITCOMBAT_HEALS_AS_MECHANICAL', 19, 0))},
     why='aircraft-repair line Astronautic Technician x98 (a line end) -> here x110 -> Service Droid x132; heal aircraft 33+16 -> 35+18, spacecraft 20 -> 23, mechanical 17 -> 19 (Service Droid 37 / 27 / 37), heal support 11 -> 12, strength 25 -> 30 (Service Droid 60). TARGET CHANGED from the plan\'s Replication Mechanic x112: it heals aircraft only 17 and spacecraft not at all, and would hide this unit and the Astronautic Technician two columns after they appear',
     pedia="Modern aircraft are flown as much by electronics as by their pilots. In 1973 the United States Air Force published the standard MIL-STD-1553, a shared data cable over which an aircraft's computers, radar, navigation set and weapons could talk to each other; the F-16 fighter was among the first aircraft built around it, and the standard was soon adopted by many other air forces and by spacecraft. Fly-by-wire controls, satellite navigation receivers and glass cockpits followed. Repairing such aircraft became the work of avionics technicians, who trace faults with test sets and diagnostic software, swap whole electronic units in the field and repair them on the bench, and keep updating the software that the aircraft runs.",
     help="The repair crew between the astronautic technician and the service droid: it repairs aircraft and spacecraft on and next to its tile faster than its predecessor and some ground machines too. It does not fight.",
     brief="A technician in blue overalls kneeling under the open belly of a grey jet fighter, a laptop with wiring diagrams on a toolbox beside him and an electronic module in his hands.")

unit(slot='UD14', type='UNIT_HZ_CLOSE_PROTECTION_DETAIL', name='Close Protection Detail', src='UNIT_MODERN_IMP_GUARD',
     tech='TECH_HZ_CIVIL_DEFENSE', cost=1600, combat=76,
     art=('ART_DEF_UNIT_AGENT', None),
     up=['UNIT_HZ_EXOSKELETON_GUARD'], into=['UNIT_MODERN_IMP_GUARD'],
     edit={},
     why='guard line Modern Imperial Guard x87 -> here x100 -> Exoskeleton Guard x118 -> Robotic Imperial Guard x132; strength 60 -> 76 (plan 80 cut to the curve); Palace gate and the Imperial Guard promotion kept',
     pedia="Heads of state have always been guarded, but the modern protective detail is a creation of the age of mass politics, of open motorcades and crowds. The United States Secret Service, founded in 1865 to fight counterfeiting, took on the full-time protection of the president after William McKinley was shot in 1901. The killing of John F. Kennedy in Dallas on 22 November 1963 led the Warren Commission to criticise the arrangements, and protection was rebuilt around planning: routes and buildings checked in advance, closed cars, agents placed in a close ring around the person they guard and trained to cover and evacuate within seconds. Other states built similar services, and the work came to rely as much on intelligence and medical training as on firearms.",
     help="The guard of the capital between the modern imperial guard and the exoskeleton guard: a strong defender and counter-attacker. Can only be trained in the city with the palace.",
     brief="Three bodyguards in dark suits and sunglasses with earpieces walking in a tight ring beside a black limousine in a city street, one of them scanning the windows above.")

unit(slot='UD15', type='UNIT_HZ_EXOSKELETON_GUARD', name='Exoskeleton Guard', src='UNIT_MODERN_IMP_GUARD',
     tech='TECH_POWERED_EXOSKELETON', cost=3000, combat=130,
     art=('ART_DEF_UNIT_EXOARMORED_INFANTRY', 0.45),
     up=['UNIT_ROBOT_IMP_GUARD'], into=[],
     edit={'BonusType': 'BONUS_EXOSKELETONS', 'iBaseUpkeep': 2},
     why='second guard step CPD x100 -> here x118 -> Robotic Imperial Guard x132; strength 130 (Robotic 200); NEW gate BONUS_EXOSKELETONS (the Exo-Armored Infantry of the same column has it; a city without it keeps the Close Protection Detail), upkeep 1 -> 2 (Exo-Armored Infantry 2)',
     pedia="A powered exoskeleton is a frame worn over the body whose motors add their strength to the wearer's. In 2001 the United States Defense Advanced Research Projects Agency began a programme to build exoskeletons for soldiers, and in 2004 engineers at the University of California, Berkeley, showed a pair of powered legs that let a wearer walk under a heavy pack as if it weighed almost nothing. Hydraulic and electric suits followed, first for hospitals and factories, where they help patients walk again and spare workers' backs. The armoured suits that militaries hoped for were held back above all by power, and in this age the first to wear them on duty are the guards of a capital, who seldom stray far from a charging point.",
     help="The guard of the capital between the close protection detail and the robotic imperial guard: a very strong defender in armoured, powered suits. Can only be trained in the city with the palace, and needs exoskeletons.",
     brief="Two guards in matte black powered armour suits with visible leg struts and back-mounted power packs standing at the gates of a grand palace, rifles held across their chests.")

unit(slot='UD16', type='UNIT_HZ_CASE_OFFICERS', name='Case Officers', src='UNIT_SPECIAL_AGENT',
     tech='TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY', cost=1100, combat=None,
     art=('ART_DEF_UNIT_SPECIAL_AGENT', 0.45),
     up=['UNIT_HZ_CYBER_OPERATIVE'], into=['UNIT_SPECIAL_AGENT'],
     edit={'iEspionagePoints': 750, 'iBaseUpkeep': 2000},
     why='spy line Special Agent x89 -> here x99 -> Cyber Operative x109; espionage points 500 -> 750 (Cyber Operative 1000), upkeep 1000 -> 2000 (Cyber Operative 3000); intelligence agency gate kept; human-only (UNITAI_SPY)',
     pedia="Intelligence services learn most of what they know not from their own officers but from people inside the other side who agree to pass secrets: agents. The officers who find, recruit and run them are called case officers. Their craft is psychology and patience: to understand why someone might betray, to meet them unseen, to pass messages by dead drops, brush contacts and coded radio, and to keep them alive. The case of Oleg Penkovsky, a colonel of Soviet military intelligence who was run jointly by British and American officers in 1961 and 1962, showed what one agent could give: documents on Soviet missiles that helped the West read the Cuban missile crisis. He was arrested in October 1962 and executed the following year.",
     help="A spy of the Cold War, for human players (the AI never trains spies): it gathers more espionage points than the special agent and carries out the usual espionage missions. Needs an intelligence agency. Upgrades to the cyber operative.",
     brief="A man in a grey overcoat and hat pausing by a park bench in a misty city at dusk, slipping a small package under the bench, a tram passing behind the bare trees.")

unit(slot='UD17', type='UNIT_HZ_RACKETEERS', name='Racketeers', src='UNIT_STREET_GANG',
     tech='TECH_DERIVATIVES', cost=1900, combat=85,
     art=('ART_DEF_UNIT_MOBSTER_CAR', 0.38),
     up=['UNIT_HZ_DARKNET_SYNDICATE', 'UNIT_TECHNARCHIST'], into=['UNIT_ROBBER', 'UNIT_STREET_GANG', 'UNIT_BIKER_GANG'],
     edit={'iCargo': 2, 'iEspionagePoints': 2000, 'iInsidiousness': 110, 'iBaseTrade': 230, 'iWithdrawalProb': 67,
           'iBaseUpkeep': 14, 'iAsset': 14,
           'PropertyManipulators': None,   # replaced in fix_racketeers: the clone's block with raised values
           'PrereqOrBuildings': or_buildings('BUILDING_METH_LAB', 'BUILDING_MATERIALS_CONGLOMERATE', 'BUILDING_PAWN_SHOP',
                                             'BUILDING_MOTORCYCLE_CLUB')},
     why='criminal lines Robber x88 / Biker Gang x92 / Street Gang x101 -> here x110 -> Darknet Syndicate x124 / Technarchist x142; strength 70 -> 85, crime +5 (each value of the clone), cargo 1 -> 2 (the Robber\'s, role union), espionage 1000 -> 2000 (the Biker Gang\'s), insidiousness 75 -> 110, trade 200 -> 230, withdrawal 65 -> 67; gate = any base of the three source gangs (meth lab, materials conglomerate, pawn shop, motorcycle club) so that each can upgrade near its own; ObsoleteTech the clone\'s (Comprehensive Cybernetics)',
     pedia="Racketeering is crime run as a business: extortion of shops and unions, illegal gambling and loan-sharking, smuggling and fraud, with the profits passed through legitimate firms to hide where they came from. In 1970 the United States Congress passed the Racketeer Influenced and Corrupt Organizations Act, which let prosecutors charge the leaders of a criminal enterprise for a pattern of crimes committed on their behalf, not only the men who carried them out; from the 1980s it was used against the leaders of the New York crime families. Money laundering itself became a federal crime in the United States in 1986, and in 1989 the leading industrial nations founded the Financial Action Task Force to set rules that banks everywhere must follow.",
     help="An organised criminal network between the street gangs and the darknet syndicate: it raises crime in its city, hides its nationality, steals plans and gathers espionage points against rivals, and can carry two units. Robbers, biker gangs and street gangs upgrade into it.",
     brief="A long black 1950s sedan parked at night outside a neon-lit bar, two men in sharp suits and hats leaning on it, one counting a thick roll of banknotes.")

unit(slot='UD18', type='UNIT_HZ_COMBAT_ENGINEER_VEHICLE', name='Combat Engineer Vehicle', src='UNIT_BULLDOZER',
     tech='TECH_HZ_EARTHQUAKE_ENGINEERING', cost=1300, combat=32,
     art=('ART_DEF_UNIT_BULLDOZER', 0.37),
     up=['UNIT_HZ_ROBOTIC_WORK_CREW'], into=['UNIT_BULLDOZER'],
     edit={'iWorkRate': 410, 'iBaseUpkeep': 5},
     why='Bulldozer x79 (its only other target Clones x126) -> here x97 -> Robotic Work Crew x116; strength 20 -> 32 (armour; on the Bulldozer strength per hammer), work rate 400 -> 410 (Robotic Work Crew 425); the Bulldozer\'s clearing builds kept',
     pedia="Armies need machines that can clear rubble, fill ditches, breach obstacles and dig defences while under fire. After the Second World War, in which engineers had used converted tanks for such work, the British fielded the Centurion AVRE in the 1960s and the United States the M728 combat engineer vehicle, a tank hull with a bulldozer blade, a lifting crane and a short gun that fired a heavy demolition charge. Armoured bulldozers of the same kind were sent to earthquake and disaster zones, where they could push through collapsed streets that no ordinary machine could reach safely. Engineering for earthquakes taught the same lesson as war: the first task is to open the road.",
     help="An armoured bulldozer between the bulldozer and the robotic work crew: it clears forests, jungles and swamps quickly and can defend itself better than the bulldozer.",
     brief="A heavy olive-green tracked vehicle with a wide bulldozer blade in front and a folded crane arm on top, pushing broken concrete off a road in a ruined town.")

unit(slot='UD19', type='UNIT_HZ_ANTI_POACHING_RANGERS', name='Anti-Poaching Rangers', src='UNIT_HZ_WILDLIFE_CAPTURE_TEAM',
     tech='TECH_HZ_REWILDING', cost=1700, combat=42,
     art=('ART_DEF_UNIT_SERENGETI_RANGER', None), groups=[(1, 'OWN'), (1, 'ART_DEF_UNIT_PARK_RANGER')], gsize=2,
     up=[], into=['UNIT_HZ_WILDLIFE_CAPTURE_TEAM'],
     edit={'UnitCombatMods': combat_mods(('UNITCOMBAT_ANIMAL', 60)), 'iPower': 6},
     why='hunter role ends at Wildlife Capture Team x95, whose first target this becomes (it keeps every role and gate of the team: hunter, explore, attack AIs, the hunting promotions, the pharmaceuticals gate); strength 24 -> 42, bonus vs animals 40 -> 60; a line end',
     pedia="Between 1979 and 1989 the number of African elephants fell by about half, to perhaps six hundred thousand, as poachers killed them for ivory. In July 1989 Kenya publicly burned a great stockpile of confiscated tusks, and in October of the same year the parties to the Convention on International Trade in Endangered Species voted to ban the international ivory trade. Parks across Africa built ranger forces that were trained and armed like light infantry, patrolling on foot for days, tracking poachers, collecting snares and working with informers in nearby villages. The work is dangerous: hundreds of rangers have been killed on duty since then. Rewilding projects that bring back large animals depend on such protection to succeed.",
     help="Armed rangers who protect wildlife, the last of the hunter line after the wildlife capture team: strong against animals, good explorers and hunters, weak against cities.",
     brief="Two park rangers in olive uniforms with rifles slung walking through tall golden savanna grass at dawn, an elephant herd and an acacia tree in the background.")

unit(slot='UD20', type='UNIT_HZ_EXPEDITIONARY_MARINES', name='Expeditionary Marines', src='UNIT_MODERN_MARINE',
     tech='TECH_COMMUNICATION_NETWORKS', cost=2000, combat=70,
     art=('ART_DEF_UNIT_MODERN_MARINE', 0.45),
     up=['UNIT_HITECH_MARINE'], into=['UNIT_MODERN_MARINE'],
     edit={'UnitCombatMods': combat_mods(('UNITCOMBAT_SIEGE', 40)), 'iBaseUpkeep': 2},
     why='marine line Modern Marine x101 -> here x108 -> Hi-Tech Marine x118; strength 55 -> 70 (HTM 90), NEW +40 against siege (HTM +80), upkeep 1 -> 2 (HTM 4); the amphibious promotion kept',
     pedia="A marine expeditionary unit of the United States Marine Corps is a complete small force at sea: about 2,200 marines and sailors with their own infantry battalion, artillery, armoured vehicles, helicopters and tiltrotor aircraft, jump jets and supplies for about two weeks, carried in a group of three amphibious ships. Several sail at any time, ready to land within hours anywhere along the world's coasts. They have evacuated embassies, carried relief after earthquakes and floods and led landings in war. Satellite communications and shared computer networks let such a force plan its landing while still at sea and tie together every ship, aircraft and company ashore.",
     help="The marines between the modern marine and the hi-tech marine: amphibious attackers that land from ships without penalty, good in the attack and in defence and against siege weapons.",
     brief="Marines in desert camouflage wading ashore from an amphibious vehicle in the surf, a grey amphibious assault ship with helicopters on its flat deck offshore.")

unit(slot='UD21', type='UNIT_HZ_TILTROTOR_ASSAULT_INFANTRY', name='Tiltrotor Assault Infantry', src='UNIT_MODERN_PARATROOPER',
     tech='TECH_WEARABLE_COMPUTERS', cost=2400, combat=88,
     art=('ART_DEF_UNIT_MODERN_PARATROOPER', 0.45),
     up=['UNIT_DROPSHIP'], into=['UNIT_MODERN_PARATROOPER'],
     edit={'iDropRange': 12, 'iBaseUpkeep': 2},
     why='airborne line Modern Paratrooper x98 -> here x113 -> Dropship x132; strength 58 -> 88 (Dropship 150; the plan\'s 75 was below the curve per hammer), drop range 7 -> 12 (Dropship 20), upkeep 1 -> 2',
     pedia="Air assault, carrying infantry into battle by helicopter, was tried on a large scale by the United States Army's 1st Cavalry Division in Vietnam from 1965, but helicopters are slow and have short range. A tiltrotor flies like a helicopter at take-off and landing and like an aeroplane in between. The V-22 Osprey entered service with the United States Marine Corps in 2007 and carries about two dozen troops at twice the speed of the helicopters it replaced, so that a raid can be launched from ships or bases far beyond the reach of older aircraft. Soldiers landed this way carry wearable computers and radios that show them their own positions and their comrades' on a map.",
     help="Air assault infantry between the modern paratrooper and the dropship: it can be dropped onto a tile far from its base and attacks cities well.",
     brief="Infantry running down the lowered rear ramp of a grey tiltrotor aircraft that has just landed in a field, its two big rotors pointing straight up, dust blowing around them.")

unit(slot='UD22', type='UNIT_HZ_AUTOLOADING_HOWITZER', name='Autoloading Howitzer', src='UNIT_ROCKET_ARTILLERY',
     tech='TECH_WAR_SIMULATIONS', cost=2400, combat=78,
     art=('ART_DEF_UNIT_MOBILE_ARTILLERY', 0.6),
     up=['UNIT_NLOS_CANNON'], into=['UNIT_ROCKET_ARTILLERY'],
     edit={'iBombardRate': 23, 'iCollateralDamage': 120, 'iBaseUpkeep': 4},
     why='artillery line Rocket Artillery x101 -> here x110 -> NLOS Cannon x118 (the Rocket Artillery keeps Hover Artillery x124 too); strength 65 -> 78 (NLOS 90), bombard 20 -> 23 (NLOS 26), collateral 100 -> 120 (NLOS 140), upkeep 2 -> 4 (NLOS 6)',
     pedia="A gun crew loading heavy shells by hand can fire a few rounds a minute and soon tires. Self-propelled howitzers with automatic loaders and fire-control computers changed that. The German PzH 2000, in service from 1998, can fire three 155 millimetre shells in about ten seconds and is aimed by its own computer from satellite and inertial navigation; Sweden's Archer, in service from 2016, puts a similar automatic gun on a wheeled truck with a crew that never leaves its armoured cab. Such a gun can fire several shells on different paths so that they land on the target at the same moment, and drive away before the enemy can locate it and return fire.",
     help="The artillery between the rocket artillery and the NLOS cannon: it bombards city defences, damages several defenders at once and is strong against other siege weapons and mounted units.",
     brief="A large tracked self-propelled gun with a long barrel raised high firing in a burst of flame and smoke across an open plain, empty shell casings on the ground beside it.")

unit(slot='UD23', type='UNIT_HZ_INCIDENT_RESPONSE_TEAM', name='Incident Response Team', src='UNIT_SOFTWARE_DEVELOPER',
     tech='TECH_CYBERWARFARE', cost=2000, combat=17,
     art=('ART_DEF_UNIT_PROGRAMMER', 0.45),
     up=['UNIT_SYSTEMS_ANALYST'], into=['UNIT_SOFTWARE_DEVELOPER'],
     edit={'iNumHealSupport': 12, 'iBaseUpkeep': 10, 'iAsset': 16,
           'HealUnitCombatTypes': heals(('UNITCOMBAT_HEALS_AS_TECH', 35, 18)),
           'PropertyManipulators': None},   # replaced in build(): the clone's education block, +2 (plot scaled alike)
     why='IT line Software Developer x99 -> here x109 -> Systems Analyst x132 (the developer\'s other target, the criminal Hacker, stays); strength 15 -> 17 (SA 20), heal tech 32+15 -> 35+18 (SA 38+21), heal support 11 -> 12 (SA 12), education 15 -> 17 per turn (SA 20; plot values scaled alike)',
     pedia="On 2 November 1988 a self-copying program written by a graduate student began to spread across the young Internet, slowing or stopping thousands of computers. In its wake the United States Defense Advanced Research Projects Agency funded a Computer Emergency Response Team at Carnegie Mellon University, so that the next attack would meet a group that could warn system managers, analyse the intruder and coordinate the repair. Governments, banks and universities set up teams of their own. Their work follows a cycle: prepare and watch, detect an intrusion, contain it, remove it, restore the systems and learn from what happened.",
     help="Specialists who repair and protect computer systems, between the software developer and the systems analyst: they repair high-tech units, and raise education in their city.",
     brief="A small team in shirt sleeves in a dim room in front of a wall of screens showing network maps with red warning markers, one pointing at a screen while the others type.")

unit(slot='UD24', type='UNIT_HZ_TUNNEL_BORING_CREW', name='Tunnel Boring Crew', src='UNIT_WORKER_MODERN',
     tech='TECH_HZ_HIGH_SPEED_RAIL', cost=1400, combat=None,
     art=('ART_DEF_UNIT_HZ_SIEGE_MINERS', None), groups=[(1, 'OWN'), (1, 'ART_DEF_UNIT_WORKERMODERN')], gsize=2,
     up=['UNIT_HZ_ROBOTIC_WORK_CREW'], into=['UNIT_WORKER_MODERN'],
     edit={'iWorkRate': 385, 'iBaseUpkeep': 5},
     why='worker line Modern Era Worker x90 (other targets Clones x126, Robotic Work Crew x116) -> here x101 -> Robotic Work Crew x116; work rate 350 -> 385 (RWC 425); every build of the Modern Era Worker kept (incl. the round-10 merges)',
     pedia="Tunnels were once dug by hand behind a protective shield, as Marc Brunel's men dug the Thames Tunnel between 1825 and 1843. A tunnel boring machine does the whole job in one: a rotating cutter head as wide as the tunnel grinds the rock, conveyors carry the spoil away and the machine lines the tunnel with concrete segments as it creeps forward. Eleven such machines dug the Channel Tunnel between Britain and France from 1988; the British and French service tunnels met under the sea on 1 December 1990, and trains began to run in 1994. The Gotthard Base Tunnel under the Alps, opened in June 2016, is about 57 kilometres long, the longest railway tunnel in the world, and carries high-speed trains under the mountains.",
     help="The worker between the modern era worker and the robotic work crew: it builds and improves faster than the modern era worker.",
     brief="Workers in orange overalls and hard hats in front of the huge round cutting wheel of a tunnel boring machine inside a lit concrete-lined tunnel.")

unit(slot='UD25', type='UNIT_HZ_POLICE_AIR_SUPPORT_UNIT', name='Police Air Support Unit', src='UNIT_POLICE_HELICOPTER',
     tech='TECH_HZ_E_GOVERNMENT', cost=2000, combat=75,
     art=('ART_DEF_UNIT_POLICE_HELICOPTER', 0.4),
     up=['UNIT_POLICE_MECH'], into=['UNIT_POLICE_HELICOPTER'],
     edit={'iInvestigation': 75, 'iBaseUpkeep': 13, 'iAsset': 16,
           'PropertyManipulators': None},   # replaced in fix_police: the clone's block, crime -40 / plot scaled
     why='law line Police Helicopter x94 -> here x109 -> Police Mech x120; strength 40 -> 75 (Mech 150), crime -35 -> -40 (Mech -45; plot scaled alike), NEW investigation 75 (Mech 150; the Helicopter already lists UNITAI_INVESTIGATOR), upkeep 12 -> 13, asset 13 -> 16; cargo 1 and the police-building gate kept',
     pedia="Police forces took to the air soon after the aeroplane, New York's among the first. Helicopters made it a daily service from the 1960s, able to follow a fleeing car, search for a missing child or light up a scene at night. Thermal cameras that see the warmth of a body in the dark, stabilised zoom lenses and live video links to the control room turned the aircraft into the eyes of every officer on the ground. In 2012 the police forces of England and Wales merged their helicopter units into one National Police Air Service, and in the following years many forces began to send small drones to calls, at a fraction of the cost of a helicopter flight.",
     help="The police air unit between the police helicopter and the police mech: it lowers crime in its city, investigates and uncovers hidden criminals, and can carry one unit. Needs a police station or police precinct.",
     brief="A dark blue police helicopter with a ball-shaped thermal camera under its nose and a bright searchlight beam, hovering above city rooftops at night.")


# =========================================================================================================== build
LOST_UNIT_TAGS = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def scale_props(u, prop, add):
    """add `add` to the city value of one property of the copied block and scale its plot value alike."""
    pm = child(u, 'PropertyManipulators')
    city = plot = None
    for s in pm:
        if ln(s) != 'PropertySource' or (child(s, 'PropertyType').text or '').strip() != prop:
            continue
        g = (child(s, 'GameObjectType').text or '').strip()
        if g == 'GAMEOBJECT_CITY':
            city = s
        elif g == 'GAMEOBJECT_PLOT':
            plot = s
    c0 = int(child(city, 'iAmountPerTurn').text)
    c1 = c0 + add
    child(city, 'iAmountPerTurn').text = str(c1)
    if plot is not None:
        p0 = int(child(plot, 'iAmountPerTurn').text)
        child(plot, 'iAmountPerTurn').text = str(int(round(p0 * c1 / float(c0))))


def col(t):
    for s in UNITS:
        if s['type'] == t:
            return LIVE_COL[s['tech']]
    return LIVE_COL.get((child(UNITS_LIVE[t], 'PrereqTech').text or '').strip())


def tech_of(t):
    for s in UNITS:
        if s['type'] == t:
            return s['tech']
    return (child(UNITS_LIVE[t], 'PrereqTech').text or '').strip()


WN_LAND_BUILDS = ['BUILD_HZ_SUMMER_PASTURE', 'BUILD_HZ_CATTLE_RANCH', 'BUILD_HZ_TUNTIAN', 'BUILD_HZ_POLDER',
                  'BUILD_HZ_VILLAGE_TANK', 'BUILD_HZ_SALTPETRE_BEDS']
WN_LAND_BUILDS_FOR = ('UNIT_HZ_TUNNEL_BORING_CREW',)   # the Combat Engineer Vehicle (a Bulldozer copy) carries no farm build


def build():
    out = []
    for s in UNITS:
        t = s['type']
        src = UNITS_LIVE[s['src']]
        u = copy.deepcopy(src)
        put(u, 'Type', t)
        put(u, 'Description', 'TXT_KEY_%s' % t)
        put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
        put(u, 'Help', 'TXT_KEY_%s_HELP' % t)
        put(u, 'PrereqTech', s['tech'])
        drop(u, 'TechTypes')            # the clone's second technology belongs to its own column
        put(u, 'iCost', s['cost'])
        if s['combat'] is not None:
            old = int(child(src, 'iCombat').text)
            put(u, 'iCombat', s['combat'])
            if child(src, 'iPower') is not None and old:
                put(u, 'iPower', int(round(int(child(src, 'iPower').text) * s['combat'] / float(old))))
        if s['up']:
            put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', s['up']))
            latest = max(s['up'], key=col)
            put(u, 'ObsoleteTech', tech_of(latest))
        else:
            drop(u, 'UnitUpgrades', 'ObsoleteTech')
        own = 'ART_DEF_%s' % t
        put(u, 'UnitMeshGroups', mesh(src, own, s['groups'], s['gsize']))
        for tag, val in s['edit'].items():
            if val is None:
                continue
            put(u, tag, copy.deepcopy(val) if isinstance(val, etree._Element) else val)
        if t in WN_LAND_BUILDS_FOR:
            # review r11-rev-u2: batch WN (staging\WN\notes_WN.md, "Request to other batches' reviewers") gives its six
            # land builds to every live BUILD_FARM carrier by merge; this full copy of the Modern Era Worker gets them here.
            bl = child(u, 'Builds')
            have = set((c.text or '').strip() for c in bl)
            for b in WN_LAND_BUILDS:
                if b not in have:
                    e = etree.SubElement(bl, 'BuildType')
                    e.text = b
        if t == 'UNIT_HZ_RACKETEERS':
            scale_props(u, 'PROPERTY_CRIME', 5)
        if t == 'UNIT_HZ_INCIDENT_RESPONSE_TEAM':
            scale_props(u, 'PROPERTY_EDUCATION', 2)
        if t == 'UNIT_HZ_POLICE_AIR_SUPPORT_UNIT':
            scale_props(u, 'PROPERTY_CRIME', -5)
        mc = child(u, 'MapCategoryTypes')
        assert mc is not None and [c.text for c in mc] == ['MAPCATEGORY_EARTH'], t
        assert child(u, 'FormationType') is not None, t
        out.append((s, u))
    return out


def merge_entries():
    want = {}
    for s in UNITS:
        for live in s['into']:
            want.setdefault(live, []).append(s['type'])
    ents = []
    for live in sorted(want):
        src = UNITS_LIVE[live]
        e = etree.Element('UnitInfo')
        etree.SubElement(e, 'Type').text = live
        e.append(lst('UnitUpgrades', 'UnitType', want[live]))
        for tag in LOST_UNIT_TAGS:
            c = child(src, tag)
            if c is not None:
                e.append(copy.deepcopy(c))
        etree.SubElement(e, 'FormationType').text = 'FORMATION_TYPE_DEFAULT'
        ks = sorted(list(e), key=lambda c: POS[ln(c)])
        for c in ks:
            e.remove(c)
        for c in ks:
            e.append(c)
        old_up = [c.text for c in child(src, 'UnitUpgrades')] if child(src, 'UnitUpgrades') is not None else []
        ents.append((live, want[live], old_up, e))
    return ents


def ser(el, depth, out):
    ind = '\t' * depth
    ks = [c for c in el if ln(c)]
    if not ks:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in ks:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def esc(s):
    assert not re.search(r'[<>&%–—‘’“”…]', s), s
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
    c = child(UNITS_LIVE[t], 'Description')
    return (c.text or t).replace('TXT_KEY_', '')


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')


def main():
    built = build()
    mods = os.path.join(UD, 'Modules', 'Horizons')
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 "Grandeur", batch UD: 25 Earth units of the Atomic and Information eras that close the gaps of the live unit lines. Generated by HorizonsDev/staging/UD/_work/gen_ud.py - do not edit. Every unit is a copy of a live unit of the same role with the edits listed in notes_UD.md (diff: _work/diff_ud.py); every unit is MAPCATEGORY_EARTH. -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for s, u in built:
        out.append('\t\t<!-- %s: clone of %s; %s -->' % (s['name'], s['src'], cmt(s['why'])))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    write(os.path.join(mods, 'Horizons_UD_CIV4UnitInfos.xml'), out)
    ents = merge_entries()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch UD: upgrade edges from live units INTO the batch UD units. -->',
           '<!-- Sparse merge entries: CvUnitInfo::copyNonDefaults unites the UnitUpgrades lists (CopyNonDefaultsFromVector), so each live unit keeps its old upgrades and gains the new one. -->',
           '<!-- FormationType is restated as FORMATION_TYPE_DEFAULT so that the engine keeps the live value; CivilizationNames / ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier are restated verbatim where the live unit has them (PRIMER_R11 4.0). -->',
           '<!-- Generated by HorizonsDev/staging/UD/_work/gen_ud.py - do not edit. Do not add other tags: a restated tag replaces the live value. -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for live, new, old_up, e in ents:
        out.append('\t\t<!-- %s: upgrades %s + %s -->' % (live, ', '.join(old_up) or 'none', ', '.join(new)))
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    write(os.path.join(mods, 'zDepend_Horizons_UD_CIV4UnitInfos.xml'), out)
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch UD: unit art defines. Every model, animation and shadow is an existing one; only Type, Button and in some cases fScale are new. Generated by gen_ud.py. -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for s, u in built:
        asrc, sc = s['art']
        a = copy.deepcopy(ARTS[asrc])
        child(a, 'Type').text = 'ART_DEF_%s' % s['type']
        b = child(a, 'Button')
        if b is None:
            b = etree.SubElement(a, 'Button')
        b.text = 'Art/Interface/Buttons/Horizons/%s.dds' % ('hz_' + s['type'][len('UNIT_HZ_'):].lower())
        if sc is not None:
            child(a, 'fScale').text = str(sc)
        out.append('\t\t<!-- %s: copy of %s (model %s)%s -->' % (s['name'], asrc, (child(a, 'NIF').text or '').strip(),
                                                                   '' if sc is None else ', fScale %s' % sc))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>']
    write(os.path.join(mods, 'Horizons_UD_CIV4ArtDefines_Unit.xml'), out)
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for s, u in built:
        for key, val in (('TXT_KEY_%s' % s['type'], s['name']), ('TXT_KEY_%s_PEDIA' % s['type'], s['pedia']),
                         ('TXT_KEY_%s_HELP' % s['type'], s['help'])):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>']
    write(os.path.join(UD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UD_CIV4GameText.xml'), out)
    rows = ['id\tkind\tsubject\tbrief']
    for s, u in built:
        rows.append('\t'.join(['hz_' + s['type'][len('UNIT_HZ_'):].lower(), 'icon', s['name'],
                               esc(s['brief'] + ' Unit button: one clear silhouette that reads at 64 pixels, no text.')]))
    write(os.path.join(UD, 'art_UD.tsv'), rows)
    rows = ['slot\ttype\tname\ttech\tlive_x\tnew_x\tcost_col\tcol_unit_range\tcol_unit_median\tcost\tcombat\tclone\tupgrades\tfrom(merge)\tpedia_words']
    for s, u in built:
        cc, lo, hi, med = unit_band(s['tech'])
        rows.append('\t'.join(map(str, [s['slot'], s['type'], s['name'], s['tech'], LIVE_COL.get(s['tech']),
                                        NEW_COL.get(s['tech']), cc, '%s-%s' % (lo, hi), med, s['cost'],
                                        s['combat'] if s['combat'] is not None else '-', s['src'],
                                        ','.join(s['up']) or '-', ','.join(s['into']) or '-', len(s['pedia'].split())])))
        if cc is None:
            print('PROVISIONAL: %s (no cost_col)' % s['tech'])
    write(os.path.join(HERE, 'table_ud.tsv'), rows)
    for r in rows:
        print(r)
    print('units: %d  merge entries: %d  art defines: %d' % (len(built), len(ents), len(built)))


if __name__ == '__main__':
    main()
