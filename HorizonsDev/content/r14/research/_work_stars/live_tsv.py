import os, pickle, collections
W = os.path.dirname(os.path.abspath(__file__))
d = pickle.load(open(os.path.join(W, 'scan.pkl'), 'rb'))
techs = d['techs']
ent = pickle.load(open(os.path.join(W, 'ent.pkl'), 'rb'))
# word hits that are about something else (a person, an engine, a myth, a mission inside Sol only)
NOISE = {'UNIT_DAEDALUS', 'UNIT_DOCTOR', 'UNIT_SCIENTIST', 'BONUS_JET_ENGINES', 'UNIT_SCRAMJET', 'UNIT_HZ_SCRAMJET_RECON_DRONE',
         'CIVIC_HZ_CIVIL_RELIGION', 'TECH_HZ_ORGAN_TRANSPLANTATION', 'TECH_HZ_GAME_THEORY', 'TECH_NEURAL_NETWORKS',
         'TECH_DNA_COMPUTING', 'BUILDING_HZ_FINE_HALL', 'BUILDING_HZ_MATHEMATICAL_LABORATORY', 'BUILDING_HZ_GROOTE_SCHUUR_HOSPITAL',
         'BUILDING_HZ_YERKES_OBSERVATORY', 'BUILDING_CHRISTIAN_MONASTERY', 'EVENTTRIGGER_HZ_SA_FLIGHT_START',
         'BUILDING_FB5_HELIUM_THREE_SCOOP', 'BUILDING_HZ_ATMOSPHERE_SKIMMER_HANGAR', 'TECH_SURVEYING', 'BUILDING_EINSTEINS_LABORATORY',
         'BUILDING_HZ_ICY_MOON_ICE_QUARRY', 'BUILDING_HZ_TROPOPAUSE_SUPERCONDUCTOR_LOOP', 'BUILDING_HZ_TERRAFORMERS_ICE_WHARF',
         'BUILDING_HZ_OFFICE_OF_THE_PLANETARY_TOUR', 'TECH_HZ_WAYFINDING', 'TECH_CARTOGRAPHY', 'TECH_CRYSTALPUNK'}
SOLONLY = ('WONDER_OF_NATURE', 'FEATURE_PLATY_HZ_NW', 'EVENTTRIGGER_HZ_AV_', 'TRITON_PLUME', 'DARK_VORTEX',
           'PLUTO_DOWNLINK', 'MARINER_PROGRAM', 'BUILDING_DAWN', 'NEW_HORIZONS', 'OUTER_VOLATILES', 'STELLAR_OCCULTATION',
           'LONG_HAUL_ANTENNA', 'OPTICAL_BACKGROUND', 'RECON_PROBE', 'BLUE_MARBLE', 'OVERVIEW', 'ASTEROID_BELT_PROBES')
o = open(os.path.join(W, '..', 'live_interstellar.tsv'), 'w', encoding='utf-8')
o.write('kind\ttype\tname\tfirst_prereq_tech\tcolumn\tera\tsource\tkeywords\trelevance\n')
cnt = collections.Counter()
for l in open(os.path.join(W, 'live_kw4.txt'), encoding='utf-8'):
    k, ty, nm, tech, col, kws, fp = l.rstrip('\n').split('\t')
    if ty in NOISE: continue
    rel = 'sol-only mention' if any(x in ty for x in SOLONLY) else 'interstellar'
    era = techs.get(tech, {}).get('Era', '').replace('C2C_ERA_', '')
    src = 'Horizons' if '\\Horizons\\' in fp else ('FutureBuildings' if 'FutureBuildings' in fp else ('P2K' if 'Pepper2000' in fp else 'core'))
    o.write('\t'.join([k, ty, nm, tech, col, era, src, kws, rel]) + '\n')
    cnt[(src, rel)] += 1
o.close()
print(cnt)
