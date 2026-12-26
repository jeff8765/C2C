import json, os, io, re, collections
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
T = sorted(R['types'])
V = set(R['kinds']['BuildingInfo']['values'])
out = io.open(os.path.join(S, "staging", "HT", "work", "idents.txt"), 'w', encoding='utf-8')


def sec(title, items):
    out.write('\n== %s (%d)\n' % (title, len(items)))
    line = ''
    for i in items:
        if len(line) + len(i) > 180:
            out.write(line + '\n')
            line = ''
        line += i + '  '
    out.write(line + '\n')


sec('UNITCOMBAT (all types)', [t for t in T if t.startswith('UNITCOMBAT_')])
sec('UNITCOMBAT used in buildings', sorted(v for v in V if v.startswith('UNITCOMBAT_')))
sec('SPECIALIST', [t for t in T if t.startswith('SPECIALIST_')])
sec('FLAVOR', sorted(set([t for t in T if t.startswith('FLAVOR_')]) | set(v for v in V if v.startswith('FLAVOR_'))))
sec('DOMAIN', sorted(set([t for t in T if t.startswith('DOMAIN_')]) | set(v for v in V if v.startswith('DOMAIN_'))))
sec('ADVISOR', sorted(set([t for t in T if t.startswith('ADVISOR_')]) | set(v for v in V if v.startswith('ADVISOR_'))))
sec('PROPERTY', sorted(set([t for t in T if t.startswith('PROPERTY')]) | set(v for v in V if v.startswith('PROPERTY'))))
sec('GOM / TAG', sorted(v for v in V if v.startswith('GOM_') or v.startswith('TAG_')))
sec('AS2D used by buildings', sorted(v for v in V if v.startswith('AS2D_')))
sec('GP units', sorted(v for v in V if v.startswith('UNIT_') and ('GREAT' in v or v in ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_PROPHET', 'UNIT_ENGINEER'))))
rx = re.compile(r'AIR|ZEPP|BLIMP|SUBMAR|U_BOAT|UBOAT|SEAPLANE|FLYING|BIPLANE|TRIPLANE|FIGHTER|BOMBER|CARRIER|DESTROYER|FRIGATE|CRUISER|BATTLESHIP|TORPEDO|SONAR|RADAR|ROCKET|SATEL|ASTRONAUT|SHUTTLE|LUNAR|MOON|APOLLO|SPY|AGENT')
sec('UNIT_ matching', [t for t in T if t.startswith('UNIT_') and rx.search(t)])
rx2 = re.compile(r'AIRCRAFT|HYDROGEN|HELIUM|FERTIL|AMMONIA|NITR|EXPLOS|CHEMIC|ALUMIN|RUBBER|FABRIC|CLOTH|COMPUTER|MICROCHIP|PUNCH|TRANSIST|ELECTRON|COPPER_W|STEEL|CEMENT|GLASS|FUEL|PETRO|OIL|PARTS|TIRE|WHEAT|CORN|RICE|WINE|CHEESE|TRUFF|FOOD|MEAT|SPICE|SALT|GOLD|SILVER|BOOK|PAPER|RADIO|TELEPH|TELEVIS|LENS|MIRROR|OPTIC|SULPH|SULF|COAL|GAS|URANIUM|ROCKET|MOON|TITAN|DIES|ENGINE|MACHINE|TOOL|WIRE|CABLE|RUBB|CONCR|BRICK|INSTRUMENT|CLOCK|WATCH')
sec('BONUS_ matching', [t for t in T if t.startswith('BONUS_') and rx2.search(t)])
sec('BONUS_ all', [t for t in T if t.startswith('BONUS_')])
rx3 = re.compile(r'AIR|NAV|SEA|SUB|FLIGHT|PILOT|ACE|RADAR|SONAR|STEALTH|INTERCEPT|RANGE|SENTRY|FLANK|COMBAT1|DRILL1|SECUR|LOYAL|DECEP|SIGHT|RECON|EVAS|AMPHIB|COAST')
sec('PROMOTION matching', [t for t in T if t.startswith('PROMOTION_') and rx3.search(t)])
sec('PROMOTION used in buildings', sorted(v for v in V if v.startswith('PROMOTION_')))
sec('TERRAIN', sorted(set([t for t in T if t.startswith('TERRAIN_')])))
sec('FEATURE used in buildings', sorted(v for v in V if v.startswith('FEATURE_')))
sec('CIVIC used', sorted(v for v in V if v.startswith('CIVIC_'))[:5])
sec('SPECIALBUILDING', sorted(v for v in V if v.startswith('SPECIALBUILDING_')))
sec('other prefixes in building values', sorted(set(v.split('_')[0] for v in V)))
sec('PLOT/YIELD/COMMERCE/VICTORY/HURRY/VOTE etc', sorted(v for v in V if re.match(r'(PLOT|YIELD|COMMERCE|VICTORY|HURRY|DIPLOVOTE|VOTE|RELATION|PROPERTYSOURCE|MAPCATEGORY|ATTRIBUTE|IMPROVEMENT|ERA|C2C)_', v)))
out.close()
# techs in x 70..95 for obsolete choice and tech commerce changes
out = io.open(os.path.join(S, "staging", "HT", "work", "techs.txt"), 'w', encoding='utf-8')
tt = sorted(R['techs'].items(), key=lambda kv: (kv[1]['x'], kv[1]['y']))
for k, v in tt:
    if v['x'] >= 55:
        out.write('%3d %2d %s %s%s\n' % (v['x'], v['y'], k, v['desc'], '' if v['enabled'] else '   [DISABLED]'))
out.close()
print('ok')
