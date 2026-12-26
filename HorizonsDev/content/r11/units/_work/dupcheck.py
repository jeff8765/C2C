# -*- coding: utf-8 -*-
"""Duplicate-subject search: each planned unit's key words against the NAME and PEDIA text of all 2,235 live
unit Types (culture units and heroes included) -> dupcheck.txt"""
import io, os, re, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'tools'))
import build_names_r7 as BN  # noqa
from common import U, HERE
from plan_rows import ROWS
text = BN.M.load_gametext()[0]
KW = {
    'CORVEE_LABOURERS': ['corv'], 'VELITES': ['velit'], 'KORYNEPHOROI': ['koryne', 'club-bearer', 'peisistrat'],
    'LEGIONARY': ['legionar', 'legionnaire', 'marian'], 'HUSCARLS': ['huscarl', 'housecarl', 'dane axe', 'dane-axe'],
    'ALMOGAVARS': ['almogav'], 'FIRE_POT_THROWERS': ['fire pot', 'fire-pot', 'huoqiu', 'wujing'],
    'FIRE_LANCERS': ['fire lance', 'fire-lance'], 'THUNDERCLAP_TREBUCHET': ['thunderclap', 'thunder-crash', 'thunder crash', 'pili'],
    'FRUMENTARII': ['frumentar'], 'BARID_OFFICERS': ['barid'], 'HIPPIATROI': ['hippiatr', 'apsyrtus'],
    'HORSE_LEECHES': ['horse leech', 'horse-leech', 'farrier'], 'INGENIATORS': ['ingeniat'], 'VIGILES': ['vigiles'],
    'BORDER_REIVERS': ['reiver'], 'KHABIR_GUIDES': ['khabir', 'takshif'], 'GHULAMS': ['ghulam', 'samarra'],
    'EPIBATAI': ['epibat'], 'MIDWIVES': ['midwi'], 'FALCONERS': ['falcon'],
    'PETARDIERS': ['petard'], 'SEA_SOLDIERS': ['sea soldier', 'admiral s regiment', "admiral's regiment", 'mariniers'],
    'NAVAL_BRIGADE': ['naval brigade'], 'VETERINARY_SURGEONS': ['veterinary school', 'bourgelat'], 'MILLWRIGHTS': ['millwright', 'smeaton'],
    'PALACE_GUARD': ['palace guard'], 'SECRET_SERVICE_AGENTS': ['secret service', 'okhrana'], 'BOOTLEGGERS': ['bootleg', 'prohibition'],
    'SAFARI_OUTFIT': ['safari'], 'RIFLE_GRENADIERS': ['rifle grenade'], 'ROCKET_TROOP': ['congreve', 'rocket troop'],
    'CAMEL_CORPS': ['camel corps', 'bikaner'], 'STEAM_SHOVEL_CREW': ['steam shovel'], 'OPERA_COMPANY': ['opera'], 'MAXIM_GUN_SECTION': ['maxim'],
    'MOBILE_SURGICAL_HOSPITAL': ['mash', 'mobile army surgical', 'surgical hospital'], 'FORWARD_SURGICAL_TEAM': ['forward surgical'],
    'BODY_ARMORED_INFANTRY': ['kevlar', 'body armo', 'pasgt'], 'ANTI_MATERIEL_SNIPERS': ['anti-materiel', 'anti-material', 'barrett'],
    'COUNTER_TERRORIST_TEAM': ['counter-terror', 'counterterror', 'hostage', 'gsg'], 'GRENADE_LAUNCHER_TEAM': ['grenade launcher'],
    'THERMOBARIC_ROCKET_TEAM': ['thermobaric', 'rpo', 'fuel-air'], 'LOITERING_MUNITION_TEAM': ['loitering', 'switchblade'],
    'MOBILE_POINT_DEFENCE': ['tunguska', 'point defen'], 'MINE_PROTECTED_VEHICLE': ['mrap', 'mine-protected', 'mine resistant', 'mine-resistant'],
    'AIR_CUSHION_ASSAULT_CRAFT': ['lcac', 'air-cushion', 'air cushion'], 'DRONE_RECON_TEAM': ['raven', 'hand-launched'],
    'AVIONICS_TECHNICIANS': ['avionic'], 'CLOSE_PROTECTION_DETAIL': ['close protection', 'protective detail', 'bodyguard'],
    'EXOSKELETON_GUARD': ['talos', 'exoskeleton'], 'CASE_OFFICERS': ['case officer'], 'RACKETEERS': ['racket', 'rico'],
    'COMBAT_ENGINEER_VEHICLE': ['combat engineer', 'avre'], 'ANTI_POACHING_RANGERS': ['poach'], 'EXPEDITIONARY_MARINES': ['expeditionary'],
    'TILTROTOR_ASSAULT_INFANTRY': ['tiltrotor', 'osprey', 'v-22'], 'AUTOLOADING_HOWITZER': ['howitzer', 'autoload'],
    'INCIDENT_RESPONSE_TEAM': ['incident response', 'cert ', 'morris worm'], 'TUNNEL_BORING_CREW': ['tunnel boring', 'tbm'],
    'NANOMEDIC_TEAM': ['nanomedic', 'respirocyte'], 'AUTONOMOUS_SENTRY_GUNS': ['sentry gun', 'sgr-a1'], 'COILGUN_BATTERY': ['coilgun', 'railgun'],
    'KINETIC_BOMBARDMENT_TEAM': ['kinetic bombard', 'rods from god', 'project thor'], 'LASER_POINT_DEFENCE': ['iron beam', 'thel', 'laser'],
    'ASSAULT_DRONE_SWARM': ['swarm', 'perdix'], 'SMART_DUST_CLOUD': ['smart dust', 'pister'], 'SWARM_BUILDERS': ['termes', 'swarm build'],
    'UTILITY_FOG_CREW': ['utility fog'], 'NANOFACTORY_CREW': ['nanofactory', 'drexler'], 'PLANETARY_CONSTABULARY': ['constabulary'],
    'VERIFICATION_INSPECTORS': ['inspector', 'iaea'], 'AUTONOMOUS_INFANTRY_CARRIER': ['optionally', 'omfv'], 'COILGUN_MARKSMEN': ['exacto', 'marksm'],
    'SPACE_GUARD_CUTTER': ['space guard'], 'STATION_DEFENCE_TROOPS': ['station defen'], 'HABITAT_DEFENCE_CORPS': ['habitat defen'],
    'VACUUM_ASSAULT_INFANTRY': ['vacuum'], 'OUTER_PLANET_EXPEDITION_SHIP': ['callisto', 'hope study'], 'CUSTOMS_CUTTER': ['customs'],
    'MEDEVAC_SHUTTLE': ['x-38', 'crew return'], 'ORION_BATTLESHIP': ['orion', 'nuclear pulse'],
    'PENTEKONTER': ['pentekont', 'penteconter', 'hanno'], 'URINATORES': ['urinator'], 'WAA_KAULUA': ['kaulua', 'hokule', 'double-hull', 'double hull'],
    'WOKOU_RAIDERS': ['wokou', 'wako', 'japanese pirate'], 'HEAVY_FRIGATE': ['heavy frigate', 'constitution'], 'SCREW_SHIP_OF_THE_LINE': ['screw ship', 'napoleon (1850'],
    'COMMERCE_RAIDER': ['commerce raid', 'alabama', 'emden'], 'BUCKET_DREDGER': ['dredg'], 'DESTROYER_TENDER': ['tender'],
    'FLEET_REPLENISHMENT_SHIP': ['replenish'], 'MISSILE_BOAT': ['missile boat', 'komar', 'eilat'], 'OCEANOGRAPHIC_RESEARCH_SHIP': ['oceanograph', 'glomar'],
    'UNCREWED_SURVEY_VESSEL': ['uncrewed', 'seabed 2030'], 'PLATFORM_SUPPLY_VESSEL': ['supply vessel'], 'LANDING_HELICOPTER_DOCK': ['helicopter dock', 'well deck', 'wasp class', 'tarawa'],
    'MISSILE_BATTLECRUISER': ['kirov', 'battlecruiser'], 'RAILGUN_BATTLESHIP': ['zumwalt'], 'CRUISE_MISSILE_SUBMARINE': ['ssgn', 'cruise missile sub'],
    'EM_LAUNCH_CARRIER': ['emals', 'electromagnetic aircraft launch', 'catapult'], 'DRONE_CARRIER': ['drone carrier', 'x-47'],
    'DIRECTED_ENERGY_DESTROYER': ['laws ', 'helios'], 'MOBILE_OFFSHORE_BASE': ['offshore base'], 'ABYSSAL_SUBMARINE': ['abyss', 'trieste', 'fendouzhe'],
    'LOYAL_WINGMAN': ['wingman'], 'LONG_RANGE_STRIKE_BOMBER': ['b-21', 'long-range strike', 'raider'], 'COMBAT_DRONE': ['x-45', 'x-47', 'ucav', 'unmanned combat'],
    'HIGH_ALTITUDE_PSEUDO_SATELLITE': ['pseudo-satellite', 'zephyr', 'stratospher'], 'SCRAMJET_RECON_DRONE': ['sr-72', 'x-43'],
    'CRUISE_MISSILE': ['cruise missile', 'tomahawk'], 'HYPERSONIC_GLIDE_MISSILE': ['glide vehicle', 'silbervogel', 'htv-2'],
    'TRANSATMOSPHERIC_STRIKE_CRAFT': ['dyna-soar', 'aerospace plane', 'transatmospheric'], 'OFFSHORE_PATROL_VESSEL': ['offshore patrol', 'fisheries protection'],
    'SHERDEN_GUARD': ['sherden', 'shardana', 'kadesh'], 'TEN_THOUSAND': ['ten thousand', 'anabasis', 'cunaxa', 'xenophon'],
    'COMPANION_CAVALRY': ['companion', 'hetair', 'gaugamela'], 'TENTH_LEGION': ['tenth legion', 'legio x', 'equestris'],
    'VARANGIAN_GUARD': ['varang'], 'CATALAN_COMPANY': ['catalan', 'roger de flor', 'halmyros'], 'WHITE_COMPANY': ['white company', 'hawkwood'],
    'KNIGHTS_TEMPLAR': ['templar'], 'STRELTSY': ['strelts', 'strelets'], 'BLACK_BANDS': ['bande nere', 'black band', 'giovanni de'],
    'IRONSIDES': ['ironside', 'cromwell', 'new model army'], 'BOW_STREET_RUNNERS': ['bow street', 'fielding'], 'ROGERS_RANGERS': ['rogers'],
    'WILD_GEESE': ['wild geese', 'irish brigade', 'fontenoy'], 'HAKKAPELIITTA': ['hakkapel', 'finnish cavalry'], 'MYSORE_ROCKET_CORPS': ['mysore', 'tipu'],
    'THE_THOUSAND': ['garibaldi', 'i mille', 'thousand'], 'ZOUAVES': ['zouave'], 'SCOTS_GREYS': ['scots grey', 'greys'], 'OLD_GUARD': ['old guard', 'imperial guard of napoleon', 'garde imp'],
    'BERDANS_SHARPSHOOTERS': ['berdan'], 'BUFFALO_SOLDIERS': ['buffalo soldier', '10th cavalry', '9th cavalry'], 'ROUGH_RIDERS': ['rough rider', 'kettle hill', 'san juan'],
    'HARLEM_HELLFIGHTERS': ['hellfighter', '369th'], 'LAFAYETTE_ESCADRILLE': ['lafayette', 'escadrille'], 'INTERNATIONAL_BRIGADES': ['international brigade', 'lincoln battalion'],
    'CHINDITS': ['chindit', 'wingate'], 'NIGHT_WITCHES': ['night witch', '588th', 'po-2'], 'FLYING_TIGERS': ['flying tiger', 'chennault', 'american volunteer group'],
    'DESERT_RATS': ['desert rat', '7th armoured', 'beda fomm'], 'NO_303_SQUADRON': ['303', 'battle of britain'], 'TUSKEGEE_AIRMEN': ['tuskegee', 'red tail', '332nd'],
}
docs = []
for t, r in U.items():
    nm = r['_name'] or ''
    ped = text.get(r.get('Civilopedia') or '', '') or ''
    docs.append((t, r['_origin'], nm, (nm + ' || ' + ped).lower()))
out = io.open(os.path.join(HERE, 'dupcheck.txt'), 'w', encoding='utf-8')
out.write('# planned unit -> live unit Types whose name or pedia mentions a key word (all 2,235 units incl. culture / hero)\n')
nhit = 0
for row in ROWS:
    suf = row[1]
    kws = KW.get(suf, [])
    hits = []
    for t, o, nm, d in docs:
        for k in kws:
            if k in d:
                hits.append('%s "%s" (%s) [%s]' % (t, nm, o, k))
                break
    nhit += bool(hits)
    out.write('%s "%s" keys %s: %s\n' % (suf, row[2], kws, ('; '.join(hits[:8]) + (' ...+%d' % (len(hits) - 8) if len(hits) > 8 else '')) if hits else 'no hit'))
print('rows', len(ROWS), 'with hits', nhit, 'missing kw', [r[1] for r in ROWS if r[1] not in KW])
