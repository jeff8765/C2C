# -*- coding: ascii -*-
"""Generator for Horizons batch RP (round 11 "Grandeur"): the thread "the Powder" - explosives, firearms science and
rocketry as crafts.

    python gen_rp.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RP_CIV4BuildingInfos.xml       8 ordinary buildings (2 space), 4 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_RP_CIV4UnitInfos.xml           3 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RP_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RP_CIV4GameText.xml   buildings, units, the four texts of the 7 technologies
  techs_RP.tsv, art_RP.tsv, rehome_RP.tsv, gp_names_RP.tsv, hints_RP.json, _work\\items_RP.tsv (summary for verify_rp.py)
Edit here and re-run; never hand-edit the generated files. notes_RP.md is written by hand.
Pattern: round-11 batch RW (gen_rw.py); building tags are written in the order of the BuildingInfo schema
(Assets\\XML\\Schema\\C2C_CIV4BuildingsSchema.xml, read at run time).

Tone (AGENT_RULES 10): museum labels - what a weapon or explosive was and what it changed; never composition,
quantities or method.

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RP) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RP))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
SCHEMA = os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4BuildingsSchema.xml')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND9_GUIDE 2)
LUNAR = ['MAPCATEGORY_LUNAR']                                    # DECISIONS_R11 10 (PH ruling): named world allowed
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']                              # deep space and small bodies only (ROUND3_GUIDE)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
USE_TRADITION = True          # review r11-rev-t1: NA has staged PROMOTION_HZ_TRADITION_POWDER (the validator knows it)
BARRACKS = ['BUILDING_BARRACKS', 'BUILDING_GARRISON', 'BUILDING_MILITARY_BASE']   # the live chain, as RW
AMMO = ['BUILDING_AMMUNITIONS_WORKSHOP', 'BUILDING_FACTORY_AMMUNITION', 'BUILDING_MILITARY_INDUSTRIAL_COMPLEX']  # live chain


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == 'RP')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == 'RP')
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
PLACED_SPARES = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'spare' and t in PLAN_ROWS]
LEVEL = {}
for d in read_tsv(LEVELS):
    if not d.get('cost_col', '').strip() or not d.get('rule_REG', '').strip():
        continue
    LEVEL.setdefault(int(d['cost_col']), d)


def live_cost_cols():
    out = {}
    for ln_ in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln_.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


LIVE_COLS = live_cost_cols()
PROVISIONAL = []


def era_middle(era):
    """middle cost_col of the enabled live technologies of a draft era (ROUND11_GUIDE 4.2)"""
    vals = sorted(LIVE_COLS[t] for t, d in R['techs'].items()
                  if d.get('enabled') and d.get('era') == 'C2C_ERA_' + era and t in LIVE_COLS)
    return vals[len(vals) // 2]


def cost_col(tech):
    if tech in PLAN_ROWS:
        return int(PLAN_ROWS[tech]['cost_col'])
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ROWS:
        return DRAFT_ROWS[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    if t in PLAN_ROWS:
        return [tech_name(x.split(':')[0]) for x in PLAN_ROWS[t]['required_by'].split()]
    return [tech_name(x) for x in re.findall(r'TECH_[A-Z0-9_]+', DRAFT_ROWS[t]['to'])]


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return int(LEVEL[max(cols)][MULT[e['kind']]])


# ------------------------------------------------------------------ XML value helpers (CL / RW pattern)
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


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def combat_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', 'UNITCOMBAT_' + c), ('iExperience', n)])
                    for c, n in pairs])


def combat_prod(pairs):                       # live shape: Horizons_BG / BX (UnitCombatProd + iUnitCombatProdModifier)
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', 'UNITCOMBAT_' + c), ('iUnitCombatProdModifier', n)])
                    for c, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def flammability(n):                          # one-time form (PRIMER 4.1), live shape of Cannon Forge / Fireworks Shop
    return [('Properties', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', n)])])]


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


FL, CF, GU, WR, PI, SP, EE = ('TECH_HZ_FIRE_LANCES', 'TECH_HZ_CANNON_FOUNDING', 'TECH_HZ_GUNNERY', 'TECH_HZ_WAR_ROCKETS',
                              'TECH_HZ_PERCUSSION_IGNITION', 'TECH_HZ_SOLID_PROPELLANTS',
                              'TECH_HZ_EXPLOSIVE_EXCAVATION')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[FL] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:5;FLAVOR_SCIENCE:3', '',
    'Francis Bacon, Novum Organum (1620), book I, aphorism 129, trans. Spedding, Ellis and Heath (1863); verbatim in '
    'Wikisource "Novum Organum/Book I (Spedding)" (the sentence goes on after a semicolon)',
    "Chinese alchemists searching for elixirs of long life came upon a mixture that flared and burned, and called it "
    "huoyao, the fire drug. By the tenth century it had gone to war: a Buddhist painting from Dunhuang of about 950 "
    "shows a demon holding a fire lance, a tube that spat flame from the end of a spear. The Wujing Zongyao, a military "
    "compendium completed for the Song court in 1044, preserves the oldest written formulas for the drug that survive "
    "and describes fire arrows and bombs thrown by catapults. At the siege of De'an in 1132 the Song garrison sallied "
    "against the Jin with fire lances; at Kaifeng in 1232 the Jin met the Mongols with iron-cased bombs whose "
    "roar was called thunder-crash; the Mongol army that landed in Japan in 1274 used bombs; and a small bronze hand "
    "gun found in Heilongjiang was made no later than 1288. All this happened before gunpowder reached Europe. The "
    "technology called Gunpowder in this game stands for what grew from these weapons: the cannon and the matchlock.",
    '"For these three have changed the whole face and state of things throughout the world; the first in literature, '
    'the second in warfare, the third in navigation." - Francis Bacon',
    "Fire Lances bring the Fire-Drug Workshop, the first arsenal of gunpowder weapons, and the Fireworks Shop belongs "
    "here",
    'A bamboo fire lance spitting a tongue of orange flame from the tip of a short spear, against a dark red ground. '
    'Bamboo yellow, flame orange and dark red.')
TECHS[CF] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:5;FLAVOR_PRODUCTION:4', '',
    'Motto cast on French cannon by order of Louis XIV (Wikipedia "Ultima ratio regum"; Musee de l\'Armee collections)',
    "A great gun was a casting, and the first men who could make one were the founders of church bells. The fifteenth "
    "century built bombards of a size never seen again: Mons Meg, forged from iron bars at Mons in 1449 for the Duke of "
    "Burgundy and later given to the king of Scots; the great guns cast by the founder Orban for Sultan Mehmed II at "
    "the siege of Constantinople in 1453; the bronze Dardanelles Gun of 1464. In Moscow Andrey Chokhov cast the Tsar "
    "Cannon in 1586. Bronze was costly, and from 1543 the furnaces of the English Weald cast guns of iron, cheap "
    "enough to arm whole fleets of broadside ships. A gun cast in the mould was then bored true, and the boring "
    "machine that John Wilkinson patented in 1774 was so accurate that James Watt took Wilkinson's cylinders for his "
    "steam engines from 1776. The founder's craft armed the ship of the line and gave the steam engine its first "
    "true cylinder.",
    '"Ultima ratio regum: the last argument of kings." - Motto cast on the cannon of Louis XIV',
    "Cannon Founding brings the Boring Mill and the Tsar Cannon",
    'A bronze cannon barrel hanging from chains above a glowing casting pit, sparks rising. Bronze, fire orange and '
    'soot black.')
TECHS[GU] = (
    'ADVISOR_SCIENCE', 'FLAVOR_MILITARY:5;FLAVOR_SCIENCE:4', 'iPower:10',
    'Galileo Galilei, Dialogues Concerning Two New Sciences (1638), Third Day, trans. Henry Crew and Alfonso de Salvio '
    '(1914); verbatim in Wikiquote "Galileo Galilei" (Crew and de Salvio text)',
    "For two centuries gunners aimed by experience and rules of thumb. Niccolo Tartaglia of Brescia, asked by a gunner "
    "at what elevation a cannon threw farthest, answered at forty-five degrees, and in 1537 he published Nova Scientia, "
    "the first book to treat the flight of a shot with mathematics. Galileo showed in his Two New Sciences of 1638 "
    "that a projectile would follow a parabola if the air did not resist it. The air does resist, and Benjamin Robins "
    "showed how much: his New Principles of Gunnery of 1742 measured the speed of musket balls with his ballistic "
    "pendulum and proved that the drag of the air at such speeds was far greater than anyone had believed. Leonhard "
    "Euler translated the book into German in 1745 with a long commentary of his own. Schools for officers of artillery "
    "taught the new science, among them the Royal Military Academy at Woolwich (1741) and the artillery college at "
    "Segovia (1764), and the range tables computed from it guided the aim of guns for two hundred years.",
    '"My purpose is to set forth a very new science dealing with a very ancient subject." - Galileo Galilei',
    "Gunnery brings the Gunnery School, the Royal Artillery College, the Howitzer and the Mitrailleuse",
    'A brass quadrant with a plumb line laid against a cannon muzzle, a dotted parabola arcing above. Brass, iron grey '
    'and parchment.')
TECHS[WR] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:5;FLAVOR_PRODUCTION:2;FLAVOR_SCIENCE:2', '',
    'Francis Scott Key, "Defence of Fort M\'Henry" (1814), first stanza, lines 5-6, wording as printed in Wikipedia "The '
    'Star-Spangled Banner" (read by the reviewer 2026-11-28; the line break is written as a comma)',
    "Rockets had flown in Chinese warfare since the Song dynasty, but it was the iron-cased rockets of Mysore that made "
    "them a weapon of armies. Hyder Ali and his son Tipu Sultan kept companies of rocket men, and at Pollilur in 1780 "
    "and before Srirangapatna in 1792 and 1799 their rockets fell among the troops of the East India Company. Rocket "
    "cases from Mysore were sent to Britain for study, and from 1804 William Congreve developed rockets of his own at "
    "the Royal Arsenal at Woolwich. Congreve rockets set Copenhagen on fire in 1807 and were fired over Fort McHenry at "
    "Baltimore in 1814, a night that Francis Scott Key put into the anthem of the United States. William Hale's rockets "
    "of 1844 spun in flight and needed no guiding stick. Rifled guns soon outranged them all, but the rocket found "
    "peaceful work as well: line-throwing rockets carried a rescue line from the shore to ships aground, and Edward "
    "Boxer's two-stage rocket of 1865 became the standard of the British coast. The powder rocket was the "
    "ancestor of every later rocket.",
    '"And the rockets\' red glare, the bombs bursting in air, gave proof through the night that our flag was still '
    'there." - Francis Scott Key',
    "War Rockets bring the Rocket Manufactory, Srirangapatna Fort and the Royal Arsenal, the capstone of the Powder",
    'An iron rocket with a long wooden guide stick rising at an angle on a trail of smoke over a dark fortress wall. '
    'Iron grey, smoke white and night blue.')
TECHS[PI] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:5;FLAVOR_SCIENCE:3', '',
    'Alfred Nobel to Bertha von Suttner, 1891, on his dynamite factories; wording and year as nobelprize.org, "Alfred '
    'Nobel\'s thoughts about war and peace" (read by the reviewer 2026-11-28)',
    "A flintlock fired when a spark from flint and steel fell into a pan of priming powder: slow, unreliable in wind and "
    "rain, and a warning flash to any bird the hunter aimed at. In 1800 the chemist Edward Howard described fulminates, "
    "compounds that exploded at a blow, and in 1807 the Scottish minister Alexander Forsyth, a keen wildfowler, "
    "patented a lock that fired a charge by striking such a primer. The small copper percussion cap of the 1820s made "
    "the idea simple and weatherproof, and armies converted their muskets to it. Johann Nikolaus von Dreyse put primer, "
    "powder and bullet into one paper cartridge fired by a long needle, and Prussia adopted his breech-loading needle "
    "gun in 1841. Metal cartridges followed, rimfire in the 1840s and centrefire in the 1860s, and with them came "
    "repeating and later self-loading arms. Alfred Nobel's blasting cap of 1865 carried the same principle into mining "
    "and tunnelling and made nitroglycerin usable; the fortune he made from explosives endowed the Nobel Prizes.",
    '"Perhaps my factories will put an end to war sooner than your congresses." - Alfred Nobel',
    "Percussion Ignition brings the Cartridge Works and the Royal Small Arms Factory",
    'A small copper percussion cap sitting on the nipple of a gun lock, the hammer raised above it. Copper, steel and '
    'walnut brown.')
TECHS[SP] = (
    'ADVISOR_SCIENCE', 'FLAVOR_MILITARY:4;FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:2', '',
    'Robert H. Goddard, valedictory oration "On Taking Things for Granted" (South High School, Worcester, 1904), as '
    'quoted in Wikipedia "Robert H. Goddard" from D. Clary, Rocket Man (2003), p. 19 (the end of a longer sentence)',
    "Powder rockets burned for seconds and could not be made much larger without bursting. In 1936 a small group around "
    "the students of Theodore von Karman tested rocket motors in the dry bed of the Arroyo Seco near Pasadena, and in "
    "1942 Jack Parsons of the group found how to cast a solid propellant that burned steadily from end to end; the "
    "group's motors were soon helping heavy aircraft into the air. After the war rubbery polymer binders made much "
    "larger and stronger charges possible. A solid motor could be stored for years and fired at a moment's notice, and "
    "that changed the strategic balance: the Polaris missile was first launched from a submerged submarine in 1960 and "
    "the Minuteman stood ready in its silo from 1962. The same craft gave space launchers their strap-on boosters. The "
    "two boosters of the Space Shuttle, first flown in 1981, were the largest solid rocket motors yet flown, and they "
    "were recovered from the sea and refilled after each flight.",
    '"It has often proved true that the dream of yesterday is the hope of today and the reality of tomorrow." - '
    'Robert H. Goddard',
    "Solid Propellants bring the Propellant Casting Plant, which speeds missiles and every spaceship part",
    'A tall white booster rocket standing on a launch stand, a sliced cutaway showing its thick solid core. White, '
    'steel grey and rust orange.')
TECHS[EE] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:2', '',
    'Isaiah 2:4, King James Version (1611); Project Plowshare (US Atomic Energy Commission, 1957-1977) was to show '
    '"that the atomic sword could be beaten into a plowshare" (Wikipedia "Project Plowshare")',
    "Explosives had opened mines since the 1620s, when blasting at Banska Stiavnica in 1627 was among the first "
    "anywhere, and later cut the railway tunnels and canals of the industrial age. In the 1960s the United States and the Soviet Union even tested "
    "nuclear charges for digging harbours and canals; the American programme took the name Plowshare, and its Sedan "
    "test of 1962 left a great crater in the Nevada desert, but fears of fallout ended such plans. In space, charges were "
    "first used to see into rock. Apollo crews fired small charges to sound the ground beneath their landing sites, "
    "and Apollo 17 left explosive packages that were set off after the astronauts had gone. On 5 April 2019 the Japanese "
    "probe Hayabusa2 fired a copper projectile into the asteroid Ryugu to dig a crater, and later collected the fresh "
    "rock it had exposed; in 2022 the DART spacecraft struck the small moon Dimorphos and changed its orbit. Building "
    "on the Moon and taking asteroids apart will need charges that work in vacuum and in almost no gravity.",
    '"And they shall beat their swords into plowshares, and their spears into pruninghooks: nation shall not lift up '
    'sword against nation." - Isaiah 2:4',
    "Explosive Excavation brings the Lunar Excavation Works and the Regolith Blasting Rig for lunar and orbital "
    "cities",
    'A small grey asteroid with a fresh crater, a fan of dust and rock spraying from it and a tiny probe above. Grey, '
    'dust brown and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Fire Lances (Medieval)
B(key='HZ_FIRE_DRUG_WORKSHOP', kind='REG', name='Fire-Drug Workshop', tech=FL, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_SULPHUR')],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 1)),
       ('UnitCombatProdModifiers', combat_prod([('SIEGE', 15)]))] + flammability(15),
  props=[], flav=[('MILITARY', 4), ('SCIENCE', 2)], power=3,
  summary='+1 production, +1 research, +15 percent production of siege units, flammability 15; needs Sulphur',
  pedia="Under the Song dynasty the fire drug left the alchemist's bench and entered the arsenal. The state workshops "
        "of the capital at Kaifeng made weapons that burned or burst: fire arrows, smoking and burning balls thrown by "
        "catapults, and later the fire lances of the foot soldiers, a tube of the drug bound to a spear that spat "
        "flame for a few moments at close quarters. The work was dangerous, and fires and explosions in such "
        "workshops are recorded more than once. The knowledge did not stay inside the empire. The Jin and the "
        "Mongols who fought the Song took over its workshops and craftsmen, and from them the fire drug travelled to "
        "the Islamic world and to Europe.",
  strategy="The first arsenal of gunpowder weapons adds a little production and research and speeds siege units. It "
           "needs Sulphur.",
  icon='A low timber workshop with a tiled roof, bamboo tubes stacked by the door and a thin curl of smoke. Timber '
       'brown, roof grey and flame orange.',
  splash=None)

# ------------------------------------------------------------------ Cannon Founding (Renaissance)
B(key='HZ_BORING_MILL', kind='REG', name='Boring Mill', tech=CF, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_CANNON_FORGE']))],
  eff=[('YieldChanges', yields(0, 2)), ('UnitCombatProdModifiers', combat_prod([('SIEGE', 15)]))] + flammability(10),
  props=[('AIR_POLLUTION', 3)], flav=[('MILITARY', 4), ('PRODUCTION', 4)], power=3,
  summary='+2 production, +15 percent production of siege units, air pollution 3; needs a Cannon Forge in the city',
  pedia="A gun cast around a core left the mould with a rough and often crooked bore. In the eighteenth century "
        "founders learned to cast guns solid and bore them out: the heavy casting turned on its axis while a cutting "
        "head, driven by a water wheel or by horses, advanced into it. The Swiss founder Jean Maritz introduced the "
        "method in the foundries of France, and in 1774 John Wilkinson patented a mill in which the cutting bar was "
        "held at both ends, so that the bore ran perfectly straight. Guns made this way were stronger, lighter and "
        "more accurate, and every gun of a calibre would take the same shot. The same machines soon bored other "
        "cylinders: Wilkinson's ironworks supplied the cylinders of James Watt's first steam engines.",
  strategy="Boring guns from solid castings adds production and speeds every siege unit. It needs a Cannon Forge, and "
           "two Boring Mills are needed for the Royal Arsenal.",
  icon='A long iron cannon barrel lying on a horizontal machine, a cutter bar entering its muzzle and a water wheel '
       'behind. Iron grey, timber brown and water blue.',
  splash=None)

B(key='HZ_TSAR_CANNON', kind='WW', name='Tsar Cannon', tech=CF, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_CANNON_FORGE']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 0, 6))] + culture_doubling(1) +
      [('iDefense', 25), ('UnitCombatProdModifiers', combat_prod([('SIEGE', 25)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 4), ('MILITARY', 4)], nuke=True, power=4,
  summary='+2 happy, +2 gold, +6 culture (doubles), +25 percent defence, +25 percent production of siege units, Great '
          'Engineer points, tourism 5; needs pop 8 and a Cannon Forge',
  pedia="In 1586 the master founder Andrey Chokhov cast at the Cannon Yard of Moscow a bronze bombard of a size no "
        "other foundry attempted. Its barrel is decorated with friezes and with a portrait of Tsar Feodor I on "
        "horseback, and it was meant as much to show the power of the tsar and the skill of his founders as for war. "
        "It was never used in war, although the barrel shows traces of at least one firing. The ornate carriage and the "
        "great iron balls piled beside it were made in 1834 and 1835 as decoration and could never have been fired "
        "from it. The Tsar "
        "Cannon stands in the Moscow Kremlin, one of the city's most visited sights, a monument to the founders' "
        "craft rather than to any victory.",
  strategy="The greatest bombard ever cast draws visitors for good and makes its city a centre of gun founding. It "
           "needs a Cannon Forge.",
  icon='An enormous ornate bronze cannon on a decorated carriage, a pyramid of huge iron balls in front of it. Bronze '
       'green-gold and dark iron.',
  splash='The Moscow Kremlin in winter: an enormous ornate bronze cannon rests on a richly decorated carriage beside '
         'a white bell tower, a pyramid of giant cannonballs in front of it, and visitors in fur hats look up at it '
         'in the snow. Snow white, bronze gold and sky grey.')

# ------------------------------------------------------------------ Gunnery (Renaissance)
B(key='HZ_GUNNERY_SCHOOL', kind='REG', name='Gunnery School', tech=GU, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('CommerceChanges', commerce(0, 2)), ('UnitCombatFreeExperiences', combat_xp([('SIEGE', 3)]))],
  props=[('EDUCATION', 5)], flav=[('MILITARY', 4), ('SCIENCE', 3)], power=3,
  summary='+2 research, +3 experience for siege units, education 5; needs a Barracks, Garrison or Military Base',
  pedia="The gunners of the sixteenth century formed guilds and passed their craft on as a secret, with rules of "
        "thumb for the charge, the elevation and the care of the piece. As guns grew in number and range this was "
        "no longer enough, and states founded schools in which young gunners and officers learned arithmetic, "
        "geometry and the new science of the flight of the shot. Pupils learned to calculate a range, to lay a gun "
        "by the quadrant, to survey the ground for a battery and to record every trial firing, and they practised "
        "on ranges with real guns. From such schools came the range tables that let a battery hit what it could not "
        "see, and the scientific officers who later led the corps of artillery and engineers.",
  strategy="Teaching the science of the shot adds research and sends siege units out trained. It needs a barracks, "
           "and two Gunnery Schools are needed for the Royal Arsenal.",
  icon='A classroom slate with a chalk parabola and numbers beside a small brass gunner\'s quadrant. Slate black, '
       'chalk white and brass.',
  splash=None)

B(key='HZ_ROYAL_ARTILLERY_COLLEGE', kind='WW', name='Royal Artillery College', tech=GU, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_GUNNERY_SCHOOL']))],
  eff=[('CommerceChanges', commerce(0, 8, 4)), ('iExperience', 2),
       ('UnitCombatFreeExperiences', combat_xp([('SIEGE', 4)])), ('iGreatGeneralRateModifier', 15)],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 12), ('TOURISM', 3)], flav=[('SCIENCE', 5), ('MILITARY', 4)],
  nuke=True, power=4,
  summary='+8 research, +4 culture, +2 experience, +4 more for siege units, +15 percent Great General rate, Great '
          'Scientist points, education 12, tourism 3; needs pop 8 and a Gunnery School',
  pedia="King Charles III of Spain founded the Royal College of Artillery and lodged it in the Alcazar of Segovia, the "
        "castle-palace on its rock above the city, where it opened in 1764 under the director of the artillery, "
        "Count Felix Gazzola. Its cadets studied mathematics, physics and chemistry before they joined the corps, and "
        "Segovia became a seat of science: the French chemist Joseph Louis Proust taught at its school of chemistry. "
        "After a fire in 1862 damaged the Alcazar, the college moved into the city, where the Spanish army's artillery academy still trains its officers.",
  strategy="Spain's college of artillery makes its city a school of science and of gunners. It needs a Gunnery "
           "School.",
  icon='A slender castle with conical slate spires on a rocky spur, a small bronze cannon in front. Pale stone, slate '
       'blue and bronze.',
  splash='Segovia in the 1770s: on a rocky spur above two river valleys rises a castle-palace with slender towers and '
         'pointed slate roofs; in its courtyard young cadets in blue coats gather round a bronze cannon and an '
         'instructor with a quadrant, while the town and its aqueduct lie behind. Stone cream, slate blue and green '
         'valley.')

# ------------------------------------------------------------------ War Rockets (Industrial)
B(key='HZ_ROCKET_MANUFACTORY', kind='REG', name='Rocket Manufactory', tech=WR, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_SULPHUR')],
  eff=[('YieldChanges', yields(0, 2)), ('iMilitaryProductionModifier', 10),
       ('UnitCombatFreeExperiences', combat_xp([('SIEGE', 2)]))] + flammability(25),
  props=[('AIR_POLLUTION', 3)], flav=[('MILITARY', 5), ('PRODUCTION', 2)], power=4,
  summary='+2 production, +10 percent military production, +2 experience for siege units, flammability 25, air '
          'pollution 3; needs Sulphur',
  pedia="Making war rockets was a trade of its own. A rocket manufactory rolled the iron cases, shaped the heads and "
        "the long guide sticks, filled and finished the rockets under strict rules against fire, and proved samples "
        "of every batch on a range. In Mysore the rocket men formed a corps of their own; in Britain William Congreve "
        "made his rockets at the Royal Arsenal at Woolwich, and Austria and Russia set up rocket works of their own "
        "and kept rocket batteries in their armies for half a century. When rifled guns made war rockets obsolete, "
        "the rocket makers turned to signal rockets, line-throwing rockets for the coast and fireworks.",
  strategy="A works for war rockets raises military units faster and sends siege units out trained. It needs "
           "Sulphur, and Srirangapatna Fort needs one in its city.",
  icon='A rack of iron war rockets with long wooden sticks leaning against a brick wall, a barrel beside them. Iron '
       'grey, timber and brick red.',
  splash=None)

B(key='HZ_SRIRANGAPATNA_FORT', kind='WW', name='Srirangapatna Fort', tech=WR, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ROCKET_MANUFACTORY']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 0, 5)), ('iDefense', 50), ('iBombardDefense', 25),
       ('UnitCombatFreeExperiences', combat_xp([('SIEGE', 4)])), ('iGreatGeneralRateModifier', 20)],
  gp=('UNIT_GREAT_GENERAL', 2), props=[('TOURISM', 4)], flav=[('MILITARY', 5), ('CULTURE', 3)], nuke=True, power=6,
  summary='+2 happy, +2 gold, +5 culture, +50 percent defence, +25 percent bombard defence, +4 experience for siege '
          'units, +20 percent Great General rate, Great General points, tourism 4; needs pop 8, a river and a Rocket '
          'Manufactory',
  pedia="Srirangapatna lies on an island in the Kaveri river, and Hyder Ali and his son Tipu Sultan made it the "
        "capital of the Kingdom of Mysore and one of the strongest fortresses of India. From it Tipu's armies, with "
        "their companies of rocket men, fought four wars against the East India Company and its allies. The British "
        "besieged the island in 1792 and again in 1799, when the walls were stormed and Tipu was killed defending the "
        "fort on 4 May. Rocket cases from Mysore were sent to Britain to be studied. The ramparts, gates "
        "and dungeons of the fort still stand, together with Tipu's summer palace, the Daria Daulat Bagh, and his "
        "mausoleum.",
  strategy="Tipu Sultan's island fortress makes its city very hard to take and its siege units veterans. It needs a "
           "river and a Rocket Manufactory.",
  icon='Massive stone ramparts and a gate tower on a river island, a rocket trail arcing above. Granite grey, river '
       'blue and gold.',
  splash='Mysore in the 1790s: the massive granite walls and gate towers of an island fortress rise from the Kaveri '
         'river under a hot sky, a white mosque with two minarets behind them, while on the ramparts turbaned rocket '
         'men launch iron rockets that trail white smoke across the water. Granite grey, river green and white.')

B(key='HZ_CAPSTONE_POWDER', kind='NW', name='Royal Arsenal', tech=WR, adv='ADVISOR_MILITARY', capstone='POWDER',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_BORING_MILL', 2), ('BUILDING_HZ_GUNNERY_SCHOOL', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t1: trimmed to the capstone rule exactly - value 55.3 -> 7.3 against 1.5 x 1160 x 4.07 / 1000 =
  # 7.1 (War Rockets is Renaissance in the final plan): +1 research on every Gunnery School, +15 percent military
  # production, the experience lines (unvalued) and the tradition stay
  # integration r11 (DECISIONS_R11 23): investment = own 1160 + 2 x 580 + 2 x 580 = 3480; target 1.5 x 3480 x 4.07 /
  # 1000 = 21.2; Gunnery School +1 -> +3 research, military production 15 -> 35 percent: value 20.9
  eff=[('iMilitaryProductionModifier', 35),
       ('UnitCombatFreeExperiences', combat_xp([('SIEGE', 3), ('GUN', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_GUNNERY_SCHOOL', (0, 3))]))],
  props=[], flav=[('MILITARY', 6), ('PRODUCTION', 3)], nuke=False,
  power=8,
  summary='capstone: every Gunnery School +3 research; +35 percent military production, +3 experience for siege and '
          '+2 for gunpowder units, Tradition of the Powder for units trained here; needs 2 Boring Mills and 2 '
          'Gunnery Schools',
  pedia="On the bank of the Thames at Woolwich the British crown gathered every craft of the powder in one place. "
        "Guns were proved there from the seventeenth century, the Royal Brass Foundry cast them from 1717, and the "
        "Royal Laboratory made shells, fuzes and cartridges. In 1741 the Royal Military Academy was founded inside "
        "the walls to teach artillery officers and engineers, and George III gave the whole the name Royal Arsenal in "
        "1805. William Congreve's rockets were developed and made there. At its height, in the First World War, the "
        "Arsenal employed close to eighty thousand people. Its factories closed in 1967 and the army left in 1994; "
        "its old buildings now hold homes and public halls.",
  strategy="The capstone of the Powder makes every Gunnery School you own earn research and gives units trained in "
           "its city the Tradition of the Powder. It needs two Boring Mills and two Gunnery Schools in your empire.",
  icon='A brick gateway with a clock turret and a pair of old cannon flanking it beside a river. Brick red, white '
       'stone and gunmetal.',
  splash='Woolwich in the 1810s: on the bank of the Thames a walled arsenal of red-brick workshops and foundry '
         'chimneys stretches away, rows of iron cannon lie on the proving ground, carts carry shells to barges at '
         'the wharf, and an officer of artillery in blue watches a rocket rise from the range. Brick red, river grey '
         'and smoke white.')

# ------------------------------------------------------------------ Percussion Ignition (Industrial)
B(key='HZ_CARTRIDGE_WORKS', kind='REG', name='Cartridge Works', tech=PI, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(AMMO))],
  eff=[('YieldChanges', yields(0, 2)), ('UnitCombatProdModifiers', combat_prod([('GUN', 15)]))] + flammability(15),
  props=[('AIR_POLLUTION', 2)], flav=[('MILITARY', 4), ('PRODUCTION', 3)], power=4,
  summary='+2 production, +15 percent production of gunpowder units, flammability 15, air pollution 2; needs an '
          'Ammunitions Workshop, Factory (Ammunition) or Military-Industrial Complex',
  pedia="Percussion caps and cartridges were needed by the million, and they were among the first goods made by "
        "machines in whole series. A cap works stamped tiny cups from copper sheet, primed them in separate rooms "
        "behind heavy walls and varnished them against damp; a cartridge works rolled paper cartridges by hand, and "
        "after the 1860s drew metal cases from brass on presses. Much of the work was done by women and children, "
        "and accidents were frequent: explosions in cartridge and cap works were among the worst industrial disasters "
        "of the century. Every army's ability to fight now depended on such works, and their output decided how "
        "long a campaign could go on.",
  strategy="Cap and cartridge works add production and raise gunpowder infantry faster. It needs an ammunition works, "
           "and the Royal Small Arms Factory needs one in its city.",
  icon='Rows of small brass cartridges standing upright on a factory tray, a stamping press behind. Brass yellow, '
       'steel grey and dark green.',
  splash=None)

B(key='HZ_ROYAL_SMALL_ARMS_FACTORY', kind='WW', name='Royal Small Arms Factory', tech=PI, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 10), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CARTRIDGE_WORKS']))],
  # review r11-rev-t1: at the final plan's Renaissance price it measured 1.74 x the era median; commerce 3/3/3 -> 2/2/2
  # and Great Engineer points 3 -> 2 bring it to 1.42 x (the review brief's ceiling is about 1.6 x)
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(2, 2, 2)),
       ('iMilitaryProductionModifier', 25),
       ('UnitCombatProdModifiers', combat_prod([('GUN', 25)])), ('UnitCombatFreeExperiences', combat_xp([('GUN', 3)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[], flav=[('MILITARY', 5), ('PRODUCTION', 4)], nuke=True, power=8,
  summary='+1 happy, +5 production, +2 gold, +2 research, +2 culture, +25 percent military production, +25 percent production '
          'of gunpowder units, +3 experience for gunpowder units, Great Engineer points; needs pop 10, a river and a '
          'Cartridge Works',
  pedia="The British government opened its own small arms factory at Enfield Lock on the River Lea in 1816, so as "
        "not to depend on private gunmakers in time of war. In the 1850s it was rebuilt with machines bought in the "
        "United States, and it began to make the Pattern 1853 rifle-musket, the percussion rifle of the Crimean War, "
        "with parts that fitted any rifle of the type. Later models followed one another from its workshops: the "
        "breech-loading Snider and Martini-Henry, and the Lee-Enfield, whose name joined the inventor of its bolt "
        "action to the factory, the rifle of the British Empire in two world wars. The factory closed in 1988, and "
        "its island site by the river is now a village of homes.",
  strategy="The government's own rifle factory raises military units faster and sends gunpowder infantry out "
           "trained. It needs a river and a Cartridge Works.",
  icon='A long brick factory hall with a clock tower beside a canal lock, a rifle laid in front. Brick red, water blue '
       'and walnut.',
  splash='Enfield Lock in the 1860s: long brick workshops with a clock tower stand beside the River Lea and its lock, '
         'barges at the wharf, while inside a high hall belts and shafts drive rows of machines at which workers '
         'shape rifle parts. Brick red, river blue and machine black.')

# ------------------------------------------------------------------ Solid Propellants (Atomic)
B(key='HZ_PROPELLANT_CASTING_PLANT', kind='REG', name='Propellant Casting Plant', tech=SP, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 2)), ('iSpaceProductionModifier', 10),
       ('UnitCombatProdModifiers', combat_prod([('MISSILE', 15)]))] + flammability(25),
  props=[('AIR_POLLUTION', 3)], flav=[('SCIENCE', 3), ('PRODUCTION', 3), ('MILITARY', 3)], power=5,
  summary='+3 production, +2 research, +10 percent production of spaceship parts, +15 percent production of missiles, '
          'flammability 25, air pollution 3; needs power',
  pedia="A solid rocket motor is not filled but cast. In a propellant plant the charge is poured into the motor case "
        "itself, in buildings set far apart behind earth walls, and left to cure into a firm rubbery mass that will "
        "keep its shape for years; every finished motor is then X-rayed for the smallest crack or bubble, because a "
        "flaw can make it burst. Such plants were built from the 1950s for missiles and later for the boosters of "
        "space launchers, which were cast in segments, carried to the launch site by rail and stacked there. Each new "
        "design was proved by firing it on a test stand in the desert, held down while it roared for a minute or two.",
  strategy="Casting the motors of missiles and launch boosters speeds missiles and every spaceship part built in the "
           "city. It needs power.",
  icon='A thick rocket-motor segment hanging from a crane inside a tall concrete hall, earth walls outside. Concrete '
       'grey, rust orange and white.',
  splash=None)

# ------------------------------------------------------------------ Explosive Excavation (Nanotech; space)
B(key='HZ_LUNAR_EXCAVATION_WORKS', kind='REG', name='Lunar Excavation Works', tech=EE, adv='ADVISOR_ECONOMY',
  cats=LUNAR, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_SPACE_COLONY_LUNAR_BASE']))],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(2, 4))],
  props=[], flav=[('PRODUCTION', 5), ('SCIENCE', 2)], power=0,
  summary='space (Moon): +8 production, +2 gold, +4 research; needs a Lunar Base',
  pedia="A lunar settlement must dig: shelters are buried under metres of regolith against radiation and the heat "
        "of the lunar day, and roads, pads and trenches are cut into ground that is loose dust above and hard rock "
        "below. Small, carefully timed charges loosen what machines cannot scrape. The Apollo crews already set off "
        "charges on the Moon to read the echoes from the rock beneath them, and the excavation works continues that "
        "practice: every blast is also a seismic sounding that maps the ground for the next tunnel.",
  strategy="Blasting and digging on the Moon adds production and a little research to a lunar city. It needs a "
           "Lunar Base.",
  icon='A trench cut into grey lunar soil with a small dust plume rising and a white domed shelter half buried '
       'beside it. Lunar grey, white and black.',
  splash=None)

B(key='HZ_REGOLITH_BLASTING_RIG', kind='REG', name='Regolith Blasting Rig', tech=EE, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_SPACE_COLONY_CISLUNAR', 'BUILDING_SPACE_COLONY_DEEP_SPACE']))],
  eff=[('YieldChanges', yields(0, 7)), ('CommerceChanges', commerce(4)), ('YieldModifiers', yields(0, 3))],
  props=[], flav=[('PRODUCTION', 5), ('GOLD', 2)], power=0,
  summary='space (orbital): +7 production, +4 gold, +3 percent production; needs a Cislunar Habitat or Deep Space '
          'Colony core',
  pedia="On a small asteroid a shovel can push a miner off into space, and loose rubble drifts away at the touch of "
        "a drill. A blasting rig anchors itself to the body, or to a boulder towed into a habitat's orbit, cuts a "
        "shallow chamber and loosens rock with small charges whose debris is caught in nets and bags, an extension "
        "of the impact Hayabusa2 used to open a crater on Ryugu in 2019. The broken rock feeds the city's smelters "
        "and radiation shields.",
  strategy="Loosening asteroid rock with small charges adds production and some gold to an orbital city. Build it "
           "early in a new colony.",
  icon='A spidery rig clamped to a dark rocky asteroid, a net catching a small burst of rubble. Charcoal, steel and '
       'orange.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); costs between the live line neighbours
UNIT_SPEC = [
    dict(type='UNIT_HZ_HOWITZER', name='Howitzer', clone='UNIT_MOTAR', tech=GU, and_techs=[],
         art='ART_DEF_UNIT_CANNON', upgrades=['UNIT_LIGHT_ARTILLERY'], obsolete='TECH_ARTILLERY',
         set=dict(iCost=620, iCombat=27),
         neighbours='Mortar new x72 (580 hammers, strength 26), Heavy Cannon x71 (555, 25) -> Light Artillery x87 '
                    '(830, 30)',
         pedia="The word came into Western European languages from the Czech houfnice, a short gun of the Hussite "
               "wars of the fifteenth century, by way of the Dutch houwitser. A howitzer was shorter and lighter than "
               "a cannon of the same bore and fired hollow explosive shells on a curved path, over walls and into "
               "trenches, but it was mobile enough to go into the field with the guns. In the eighteenth century the "
               "new science of gunnery made it a regular part of every field battery: Russia's licorne of 1758 "
               "and the howitzers of Gribeauval's French system of 1765 could fire shot and shell alike. Napoleon's "
               "batteries mixed guns and howitzers, and the howitzer remained a pillar of artillery ever since.",
         help="A field howitzer firing shells on a curved path: a little stronger than the mortar. It needs iron wares, "
              "sulphur and a Cannon Forge, and upgrades to light artillery.",
         brief='A short bronze howitzer on a two-wheeled wooden field carriage, its stubby barrel raised high, a gunner '
               'with a rammer beside it. Bronze, olive wood and blue coat.'),
    dict(type='UNIT_HZ_MITRAILLEUSE', name='Mitrailleuse', clone='UNIT_ORGAN_GUN', tech=GU, and_techs=[],   # review: was PI
         art='ART_DEF_UNIT_GATLING_GUN', upgrades=['UNIT_GATLING_GUN'], obsolete='TECH_SEMI_AUTOMATIC_WEAPONS',
         set=dict(iCost=640, iCombat=23),
         neighbours='Organ Gun new x68 (495 hammers, strength 20) -> Gatling Gun x84 (770, 25)',
         pedia="The mitrailleuse was a volley gun: a bundle of rifle barrels in one casing, loaded together with a "
               "plate of metal cartridges and fired in quick succession by turning a crank. The first was built in "
               "Belgium in the 1850s and 1860s by Fafschamps and Montigny, and the French army adopted an improved "
               "model by Verchere de Reffye in 1866, kept so secret that few officers learned how to use it. In the "
               "Franco-Prussian War of 1870 it was mounted on a gun carriage and deployed with the artillery, far "
               "back, where Prussian guns outranged it; used at close range, as at Gravelotte, it proved effective. It is "
               "remembered as the weapon that came before the machine gun and the lesson in how not to employ one.",
         help="A cranked volley gun firing metal cartridges: stronger than the organ gun. It needs iron wares, sulphur "
              "and a Cannon Forge, and upgrades to the Gatling gun.",
         brief='A bundle of rifle barrels in a bronze casing on a field-gun carriage with large wheels, a crank at the '
               'breech. Bronze, iron grey and dark blue.'),
    dict(type='UNIT_HZ_TACTICAL_ROCKET_BATTERY', name='Tactical Rocket Battery', clone='UNIT_MOBILE_ARTILLERY', tech=SP,
         and_techs=[], art='ART_DEF_UNIT_ROCKET_ARTILLERY', upgrades=['UNIT_ROCKET_ARTILLERY'],
         obsolete='TECH_COMPOSITES',
         set=dict(iCost=1150, iCombat=45),
         neighbours='Artillery new x99 (1030 hammers, strength 40), Mobile Artillery x105 (1180, 48) -> Rocket '
                    'Artillery x112 (1700, 65)',
         pedia="Solid propellants made it possible to put a heavy rocket on a lorry and keep it ready to fire for "
               "years. The American Honest John, in service from 1953, was an unguided rocket fired from a rail on a "
               "truck and set spinning in flight to hold its course; the Soviet army fielded rockets of the same kind "
               "on tracked and wheeled launchers from the late 1950s. Such battalions could strike far behind the "
               "front with the heaviest warheads of their armies, and they moved and hid like artillery. Guided "
               "missiles replaced them from the 1970s, but the battery of solid-fuel rockets on mobile launchers "
               "remained the model for all later rocket artillery.",
         help="Unguided solid-fuel rockets on mobile launchers, ready a little before rocket artillery. It needs "
              "petroleum products and an ammunition works, and upgrades to rocket artillery.",
         brief='An olive-green military truck carrying a long white rocket on a raised launch rail, raised at an angle '
               'in an open field. Olive, white and earth brown.'),
]
# review r11-rev-t1 (2026-11-28), DECISIONS_R11 10 (8 columns before all upgrade targets are available, final grid):
#   Howitzer      Gunnery x75 -> Light Artillery (Artillery) x87 = 12: kept.
#   Mitrailleuse  Percussion Ignition x77 -> Gatling Gun (Semi-Automatic Weapons) x84 = 7: RE-TIMED to Gunnery x75
#                 (window 9): the mitrailleuse was an artillery weapon, designed by an artillery officer (Reffye) and
#                 served in batteries; Gunnery is the thread's science of the artillery. Percussion Ignition loses its
#                 iPower (no unit left on it).
#   Tactical Rocket Battery  Solid Propellants x119 is AFTER Rocket Artillery (Composites x112): never trainable ->
#                 DROPPED (no honest earlier RP technology).
DROPPED_UNITS = [u for u in UNIT_SPEC if u['type'] == 'UNIT_HZ_TACTICAL_ROCKET_BATTERY']
UNIT_SPEC = [u for u in UNIT_SPEC if u not in DROPPED_UNITS]

# ---------------------------------------------------------------- re-home proposals
REHOME = [
    ('BUILDING_FIREWORKS_SHOP', 'building', 'TECH_GUNPOWDER', FL,
     "Fireworks grew from the Chinese fire drug of the Song dynasty, the subject of Fire Lances (fireworks are part of "
     "the same story in the Song capital). rehome_check.py does not know round-11 technologies; run against "
     "TECH_ALCHEMY, the from-technology of Fire Lances: VERDICT: SAFE-EARLIER by 7 old columns, nothing stranded "
     "(gives BONUS_FIRECRACKERS, which works from Gunpowder: before it the bonus is idle, harmless). Fire Lances: plan "
     "x_new 51 / cost_col 45; Gunpowder x_new 61 / cost_col 51: d = -6 cost columns, inside -15..+9. Gunpowder (live "
     "57) is after the cut-off and unowned in the player's game (DECISIONS_R11 3). Needs Sulphur (trade from Ancient "
     "Ballistics). iCost 410 stays."),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Zeng Gongliang', 'Song official and scholar, 998-1078; chief compiler of the Wujing Zongyao (1044)'),
    ('UNIT_GREAT_ENGINEER', 'Orban', 'cannon founder, fl. 1450s; great bombards for Mehmed II at Constantinople (1453)'),
    ('UNIT_GREAT_ENGINEER', 'Andrey Chokhov', 'Russian master founder, c. 1545-1629; cast the Tsar Cannon (1586)'),
    ('UNIT_SCIENTIST', 'Niccolo Tartaglia', 'Italian mathematician, 1499/1500-1557; Nova Scientia (1537)'),
    ('UNIT_SCIENTIST', 'Benjamin Robins', 'English mathematician and engineer, 1707-1751; New Principles of Gunnery (1742)'),
    ('UNIT_GREAT_GENERAL', 'Jean-Baptiste de Gribeauval', 'French artillery officer, 1715-1789; the Gribeauval system (1765)'),
    ('UNIT_GREAT_ENGINEER', 'William Congreve', 'British inventor, 1772-1828; Congreve rockets (from 1804)'),
    ('UNIT_GREAT_ENGINEER', 'Alexander Forsyth', 'Scottish minister and inventor, 1768-1843; percussion lock patent (1807)'),
    ('UNIT_GREAT_ENGINEER', 'Johann Nikolaus von Dreyse', 'German gunsmith, 1787-1867; needle gun (adopted by Prussia 1841)'),
    ('UNIT_GREAT_ENGINEER', 'Edward Boxer', 'British artillery officer, 1822-1898; two-stage life-saving rocket, Boxer primer'),
    ('UNIT_SCIENTIST', 'Paul Vieille', 'French chemist, 1854-1934; smokeless Poudre B (1884)'),
    ('UNIT_SCIENTIST', 'Frank Malina', 'American aeronautical engineer, 1912-1981; GALCIT rocket group, co-founder of JPL'),
]

HINTS = [
    "The Royal Arsenal, the capstone of the Powder, needs two Boring Mills and two Gunnery Schools in your empire, and "
    "then makes every Gunnery School earn research.",
    "A Boring Mill needs a Cannon Forge in its city, and the Propellant Casting Plant of Solid Propellants speeds every "
    "spaceship part built where it stands.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, ch, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, ch, x, ch))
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


def schema_order():
    """element order of BuildingInfo in the live schema"""
    txt = io.open(SCHEMA, encoding='latin-1').read()
    txt = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), txt, flags=re.S)
    body = re.search(r'<ElementType name="BuildingInfo" content="eltOnly">(.*?)</ElementType>', txt, re.S).group(1)
    return re.findall(r'<element type="([A-Za-z0-9_]+)"', body)


ORDER = dict((t, i) for i, t in enumerate(schema_order()))


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (e['kind'] == 'WW' and is_space(e)) else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    if e.get('power'):
        L.append(('iPower', e['power']))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    tags = [x[0] for x in L]
    unknown = [x for x in tags if x not in ORDER]
    if unknown or len(set(tags)) != len(tags):
        sys.exit('%s: tags not in the schema or doubled: %s' % (t, unknown or tags))
    L.sort(key=lambda x: ORDER[x[0]])
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return [FL, CF, GU, WR, PI, SP, EE]


def strategy_text(t):
    # review r11-rev-t1: no "it leads to <technology>" (REVIEW_BRIEF 5; half the plan's arrows are layout arrows)
    return TECHS[t][6] + '.'


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for u in UNIT_SPEC:
        k = 'TXT_KEY_' + u['type']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    return out


# ====================================================================================== EMIT: units (MC / RW pattern)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, wanted):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        path = os.path.join(MOD, rel)
        if not os.path.isfile(path):
            continue
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in wanted and tt[0].text.strip() not in out:
                    out[tt[0].text.strip()] = (e, rel)
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def lst(outer, inner, items):
    return etree.fromstring('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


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


def build_units():
    live_u = load_live('UnitInfo', set(u['clone'] for u in UNIT_SPEC))
    live_a = load_live('UnitArtInfo', set(u['art'] for u in UNIT_SPEC))
    units, arts, diffs = [], [], []
    for u in UNIT_SPEC:
        src, rel = live_u[u['clone']]
        el = strip_ns(copy.deepcopy(src))
        put(el, 'Type', u['type'])
        put(el, 'Description', 'TXT_KEY_%s' % u['type'])
        put(el, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % u['type'])
        put(el, 'Help', 'TXT_KEY_%s_HELP' % u['type'], after='Civilopedia')
        if child(el, 'Strategy') is not None:
            el.remove(child(el, 'Strategy'))
        put(el, 'PrereqTech', u['tech'])
        if u['and_techs']:
            put(el, 'TechTypes', lst('TechTypes', 'PrereqTech', u['and_techs']), after='PrereqTech')
        put(el, 'ObsoleteTech', u['obsolete'], after='PrereqTech')
        put(el, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', u['upgrades']))
        for k, v in u['set'].items():
            if v is not None:
                put(el, k, v)
        if child(el, 'Capture') is not None and (child(el, 'Capture').text or '').strip() == u['clone']:
            put(el, 'Capture', u['type'])
        mg = child(el, 'UnitMeshGroups')
        g0 = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
        put(g0, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
        for g in [c for c in mg if ln(c) == 'UnitMeshGroup'][1:]:
            if child(g, 'EarlyArtDefineTag') is not None:
                put(g, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
            for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
                if child(g, tg) is not None:
                    g.remove(child(g, tg))
        for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
            if child(g0, tg) is not None:
                g0.remove(child(g0, tg))
        units.append((u, el, rel))
        a, arel = live_a[u['art']]
        a = strip_ns(copy.deepcopy(a))
        put(a, 'Type', 'ART_DEF_' + u['type'])
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % u['type'][len('UNIT_'):].lower())
        arts.append((u, a))
        diffs.append(unit_diff(strip_ns(copy.deepcopy(src)), el))
    return units, arts, diffs


def flat(el, prefix=''):
    out = {}
    for c in el:
        if not ln(c):
            continue
        k = prefix + ln(c)
        kids_ = [x for x in c if ln(x)]
        if kids_:
            out[k] = ' '.join(sorted(etree.tostring(x, encoding='unicode').replace('\n', '').replace('\t', '')
                                     for x in kids_))
        else:
            out[k] = (c.text or '').strip()
    return out


def unit_diff(a, b):
    fa, fb = flat(a), flat(b)
    lines = []
    for k in sorted(set(fa) | set(fb)):
        if fa.get(k) != fb.get(k):
            va, vb = fa.get(k, '-'), fb.get(k, '-')
            lines.append('  %-22s %s  ->  %s' % (k, va[:90], vb[:90]))
    return lines


# ====================================================================================== main
def main():
    missing = [t for t in MUST if t not in TECHS] + [t for t in TECHS if t not in MUST]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    dropped = [t for t in TECHS if os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final')) and t not in PLAN_ROWS]
    if dropped:
        print('WARNING: the final plan dropped %s (move their content to a thread neighbour)' % dropped)
    if PLACED_SPARES:
        print('WARNING: the plan placed spare technologies %s (give each texts and one building)' % PLACED_SPARES)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RP (round 11 "Grandeur", thread "the Powder"): explosives, firearms science and '
           'rocketry as crafts - %d ordinary buildings, %d World Wonders, %d National Wonder. Generated by '
           '_work/gen_rp.py -->' % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RP, 'Modules', 'Horizons', 'Horizons_RP_CIV4BuildingInfos.xml'), '\n'.join(xml))

    units, arts, diffs = build_units()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RP: two units of the Powder. Every unit is a copy of a live unit of '
           'the same role with a short list of edits (staging/RP/notes_RP.md) and reuses a live model; generated by '
           '_work/gen_rp.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RP, 'Modules', 'Horizons', 'Horizons_RP_CIV4UnitInfos.xml'), '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RP: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RP, 'Modules', 'Horizons', 'Horizons_RP_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    dl = []
    for u, d in zip(UNIT_SPEC, diffs):
        dl.append('%s (clone %s):' % (u['type'], u['clone']))
        dl += d
    write(os.path.join(HERE, 'diff_RP.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RP_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RP, 'techs_RP.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for u in UNIT_SPEC:
        art.append('\t'.join((u['type'][len('UNIT_'):].lower(), 'icon', u['name'] + ' (unit)',
                              u['brief'] + ' Unit button; one figure or vehicle, readable at 64 px; no text.')))
    write(os.path.join(RP, 'art_RP.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RP, 'rehome_RP.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RP, 'gp_names_RP.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RP, 'hints_RP.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']), str(u['set']['iCost']),
                                str(cc), 'MAPCATEGORY_EARTH', u['neighbours'])))
    write(os.path.join(HERE, 'items_RP.tsv'), '\n'.join(items) + '\n')

    print('%-38s %-4s %-30s %6s %4s  %s' % ('item', 'kind', 'tech', 'iCost', 'cc', 'summary'))
    for e in SPEC:
        print('%-38s %-4s %-30s %6d %4d  %s' % ('BUILDING_' + e['key'], e['kind'], e['tech'], cost(e), cost_col(e['tech']),
                                               e['summary'][:90]))
    for u in UNIT_SPEC:
        print('%-38s %-4s %-30s %6d %4d  %s' % (u['type'], 'UNIT', u['tech'], u['set']['iCost'], cost_col(u['tech']),
                                               u['neighbours'][:90]))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s' % t)
    print('RP GEN: %d buildings, %d units, %d text entries' % (len(SPEC), len(UNIT_SPEC), len(text_entries())))


if __name__ == '__main__':
    main()
