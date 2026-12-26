import json, glob, os, csv
from lxml import etree
R = json.load(open('tools/hz_refs.json', encoding='utf-8'))
T = R['techs']
info = {}
for p in glob.glob('final/Assets/Modules/Horizons/Horizons_*_CIV4BuildingInfos.xml'):
    root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
    for el in root.iter():
        if isinstance(el.tag, str) and el.tag.endswith('}BuildingInfo'):
            d = {c.tag.rsplit('}', 1)[-1]: (c.text or '').strip() for c in el if isinstance(c.tag, str)}
            info[d['Type']] = (d.get('PrereqTech'), d.get('ObsoleteTech'))
core = {}
for r in csv.DictReader(open('survey/wonders.tsv', encoding='utf-8'), delimiter='\t'):
    core[r['Type']] = (r['PrereqTech'], r['ObsoleteTech'] or None)
def look(t):
    pt, ot = info.get(t) or core.get(t) or (None, None)
    px = T[pt]['x'] if pt in T else None
    ox = T[ot]['x'] if ot and ot in T and T[ot]['enabled'] else None
    return pt, px, ot, ox
sets = [
 ('MEGALITHIC_HERITAGE', ['BUILDING_STONEHENGE', 'BUILDING_HZ_NEWGRANGE', 'BUILDING_HZ_NABTA_PLAYA']),
 ('CRADLE_OF_HUMANKIND', ['BUILDING_HZ_LAETOLI_FOOTPRINTS', 'BUILDING_HZ_OLDUVAI_GORGE', 'BUILDING_HZ_SIBUDU_CAVE']),
 ('HOUSE_OF_TABLETS', ['BUILDING_HZ_EPIC_OF_GILGAMESH', 'BUILDING_LIBRARY_OF_NINEVEH', 'BUILDING_HAMMURABI_STELE_OF_LAWS']),
 ('ROMAN_ENGINEERING', ['BUILDING_HZ_PANTHEON', 'BUILDING_HZ_BATHS_OF_CARACALLA', 'BUILDING_VIA_APPIA']),
 ('IMPERIAL_ROADS', ['BUILDING_HZ_ROYAL_ROAD', 'BUILDING_HZ_QHAPAQ_NAN', 'BUILDING_SILK_ROAD']),
 ('REPUBLIC_OF_LETTERS', ['BUILDING_HZ_ROYAL_SOCIETY', 'BUILDING_HZ_ENCYCLOPEDIE', 'BUILDING_ISAAC_NEWTONS_COLLEGE']),
 ('GREAT_CANALS', ['BUILDING_HZ_GRAND_CANAL', 'BUILDING_HZ_SUEZ_CANAL', 'BUILDING_HZ_PANAMA_CANAL']),
 ('CODEBREAKERS', ['BUILDING_HZ_SPARTAN_SCYTALE', 'BUILDING_HZ_BLETCHLEY_PARK', 'BUILDING_CHURCH_TURING_THESIS']),
 ('SKYWATCHERS', ['BUILDING_HZ_NEBRA_SKY_DISC', 'BUILDING_HZ_URANIBORG', 'BUILDING_HZ_MOUNT_WILSON']),
 ('CONSERVATION', ['BUILDING_HZ_YELLOWSTONE', 'BUILDING_HZ_KEW_GARDENS', 'BUILDING_SVALBARD_GLOBAL_SEED_VAULT']),
 ('AGE_OF_FLIGHT', ['BUILDING_HZ_MONTGOLFIER_WORKSHOP', 'BUILDING_HZ_KITTY_HAWK', 'BUILDING_HZ_VEHICLE_ASSEMBLY_BUILDING']),
 ('IRONMASTERS', ['BUILDING_HZ_MAUDSLAYS_WORKSHOP', 'BUILDING_HZ_SS_GREAT_BRITAIN', 'BUILDING_HZ_BROOKLYN_BRIDGE']),
 ('FOUNDERS_OF_MEDICINE', ['BUILDING_HIPPOCRATIC_OATH', 'BUILDING_HZ_LAZZARETTO_VECCHIO', 'BUILDING_PENICILLIN']),
 ('OBSERVERS_OF_LIFE', ['BUILDING_HZ_GARDEN_OF_THUTMOSE', 'BUILDING_HZ_LINNAEAN_GARDEN', 'BUILDING_HZ_LEEUWENHOEKS_MICROSCOPES']),
 ('PRINTED_WORD', ['BUILDING_HZ_GUTENBERGS_PRESS', 'BUILDING_HZ_FLEET_STREET', 'BUILDING_HZ_WORLD_WIDE_WEB']),
 ('FUSION_QUEST', ['BUILDING_HZ_NATIONAL_IGNITION_FACILITY', 'BUILDING_HZ_LIGO', 'BUILDING_CERN_ACCELERATOR']),
]
for name, ms in sets:
    rows = [look(m) for m in ms]
    if any(r[1] is None for r in rows):
        print('%-22s MISSING member: %s' % (name, [m for m, r in zip(ms, rows) if r[1] is None])); continue
    start = max(r[1] for r in rows)
    ends = [r[3] for r in rows if r[3] is not None]
    end = min(ends) if ends else 999
    late = [r[0] for r in rows if r[1] == start][0]
    print('%-22s open x%-3d (%s)  closes x%-4s window %s' % (name, start, late, end if end != 999 else 'never', (end - start) if end != 999 else 'open'))
    for m, r in zip(ms, rows):
        print('      %-42s x%-3d obs %s' % (m, r[1], ('x%d %s' % (r[3], r[2])) if r[3] else (r[2] or '-')))
