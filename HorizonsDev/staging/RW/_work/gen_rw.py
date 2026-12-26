# -*- coding: ascii -*-
"""Generator for Horizons batch RW (round 11 "Grandeur"): the thread "the Sword" - the art of war as knowledge.

    python gen_rw.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RW_CIV4BuildingInfos.xml       9 ordinary buildings (2 orbital), 4 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_RW_CIV4UnitInfos.xml           3 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RW_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RW_CIV4GameText.xml   buildings, units, the four texts of the 8 technologies
  techs_RW.tsv, art_RW.tsv, rehome_RW.tsv, gp_names_RW.tsv, hints_RW.json, _work\\items_RW.tsv (summary for verify_rw.py)
Edit here and re-run; never hand-edit the generated files. notes_RW.md is written by hand.
Patterns: round 8 batch CL (gen_cl.py, buildings / texts) and MC (gen_mc.py, units).

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RW) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RW = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RW))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND9_GUIDE 2)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_SWORD)
BARRACKS = ['BUILDING_BARRACKS', 'BUILDING_GARRISON', 'BUILDING_MILITARY_BASE']   # the live chain, as Parade Grounds


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == 'RW')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == 'RW')
FINAL = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
# review r11-rev-t1 (2026-11-28): once the plan is final only its rows count (DECISIONS_R11 18 dropped Operational Art)
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must' and (not FINAL or t in PLAN_ROWS)]
DROPPED = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must' and t not in MUST]
LEVEL = {}
UNIT_MEDIAN = {}
for d in read_tsv(LEVELS):
    if not d.get('cost_col', '').strip() or not d.get('rule_REG', '').strip():
        continue
    cc = int(d['cost_col'])
    LEVEL.setdefault(cc, d)
    if d.get('median_unit'):
        UNIT_MEDIAN.setdefault(cc, []).append(int(float(d['median_unit'])))


def live_cost_cols():
    out = {}
    for ln in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln.split('\t')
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


def tech_col(tech):
    """live grid column (plan x_new; a draft-only tech: None)"""
    if tech in PLAN_ROWS:
        return float(PLAN_ROWS[tech]['x_new'])
    if tech in R['techs']:
        return float(R['techs'][tech]['gx'])
    return None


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


# ------------------------------------------------------------------ XML value helpers (CL pattern)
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


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def combat_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', 'UNITCOMBAT_' + c), ('iExperience', n)])
                    for c, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


MT, FC, PS, MD, GS, OA, NC, SP = ('TECH_HZ_MILITARY_TREATISES', 'TECH_HZ_FREE_COMPANIES', 'TECH_HZ_PIKE_SQUARES',
                                  'TECH_HZ_MILITARY_DRILL', 'TECH_HZ_GENERAL_STAFF', 'TECH_HZ_OPERATIONAL_ART',
                                  'TECH_HZ_NETWORK_CENTRIC_WARFARE', 'TECH_HZ_SPACEPOWER_DOCTRINE')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[MT] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:6;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:2', '',
    'Sun Tzu, The Art of War, chapter I section 18, trans. Lionel Giles (1910)',
    "Every people at war learned from experience, but at some point that experience was written down so that it could "
    "be taught to men who had not yet fought. In China the Sunzi bingfa, traditionally the work of Sun Wu of the late "
    "sixth or fifth century BC, taught that war is a matter of calculation and deception; bamboo slips found in 1972 in "
    "a Han dynasty tomb at Yinqueshan in Shandong preserve an early copy of it, together with the long-lost book of "
    "Sun Bin. In Greece Aeneas Tacticus explained in the middle of the fourth century BC how a city could survive a "
    "siege, and in India the Arthashastra gave whole books to armies, forts and campaigns. Rome added collections of "
    "stratagems such as that of Frontinus, written around 90 AD, and the Epitome of Military Science of Vegetius, "
    "written around 400 AD, was copied all through the Middle Ages. With such books generalship became something a "
    "ruler could study, and the arts of the siege and of leadership could be learned from masters long dead.",
    '"All warfare is based on deception." - Sun Tzu',
    "Military Treatises bring the Hall of Strategists and the Campus Martius, and Sun Tzu's Art of War belongs here",
    'An unrolled scroll of bamboo slips tied with cord, a bronze sword laid across it. Bamboo yellow, bronze and '
    'dark red.')
TECHS[FC] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:6;FLAVOR_GOLD:3', '',
    'Niccolo Machiavelli, The Prince (written 1513, printed 1532), chapter XII, trans. W. K. Marriott (1908)',
    "When the wars of the fourteenth century paused, the soldiers they had gathered did not go home. They formed "
    "companies under famous captains and sold their service, or lived off the country when nobody paid. The Catalan "
    "Company of Roger de Flor went east to fight for the Byzantine emperor in 1303; after the peace of Bretigny in "
    "1360 the routiers of the Hundred Years War spread over France and into Italy, where the White Company arrived in "
    "1361 and was led by the Englishman John Hawkwood from 1363 or 1364. Italian cities hired such forces by a written "
    "contract, the condotta, which fixed the number of lances, the pay and the term of service, and so their captains "
    "were called condottieri. The ablest of them founded dynasties: Francesco Sforza made himself Duke of Milan in "
    "1450. In France Charles VII took the best companies into royal pay in 1445 as the compagnies d'ordonnance, paid "
    "from taxes in peace and war, often called the first standing army in western Europe since Roman times and the "
    "root of the professional armies and leadership of later centuries.",
    '"Mercenaries and auxiliaries are useless and dangerous." - Niccolo Machiavelli',
    "Free Companies bring the Condotta Office and the Equestrian Statue of Gattamelata",
    'A steel knight\'s helmet with a closed visor resting on a sealed parchment contract and a small stack of gold '
    'coins. Steel grey, parchment cream and gold.')
TECHS[PS] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:6;FLAVOR_PRODUCTION:2', '',
    'Niccolo Machiavelli, The Prince (written 1513, printed 1532), chapter XII, trans. W. K. Marriott (1908)',
    "On 11 July 1302, outside Courtrai in Flanders, the militias of the Flemish towns, craftsmen on foot armed with "
    "pikes and the spiked club they called the goedendag, stood behind ditches and broke the charge of the French "
    "knights; the victors hung hundreds of golden spurs in the town's Church of Our Lady. Twelve years later the "
    "Scots in their close spear formations, the schiltrons, beat the English at Bannockburn. The Swiss made the long "
    "weapon their own: at Laupen in 1339 and at Sempach in 1386 their deep columns of pikes and halberds defeated the "
    "armoured horsemen of the nobility, and in the Burgundian Wars of 1474 to 1477 their squares destroyed the army "
    "of Charles the Bold. Every army now needed such a block of disciplined foot. The German landsknechts copied it, "
    "and Spain joined pikes to handguns: at Cerignola in 1503 arquebusiers behind a ditch did the shooting while the "
    "pikes kept the horsemen off, and the tercios of the 1530s made this mix of pike and shot the standard infantry "
    "of a century, until cavalry learned to answer it with pistols.",
    '"Rome and Sparta stood for many ages armed and free. The Switzers are completely armed and quite free." - '
    'Niccolo Machiavelli',
    "Pike Squares bring the Pike Yard, where the infantry of the city learns to stand against horsemen",
    'A tight square of long upright pikes seen from the front, their steel points glinting above a row of helmets. '
    'Ash brown, steel and a red banner.')
TECHS[MD] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:7;FLAVOR_PRODUCTION:2;FLAVOR_SCIENCE:1', '',
    'Vegetius, De re militari, book I, opening sentence, trans. John Clarke, The Military Institutions of the Romans '
    '(1767)',
    "Drill turned a crowd of armed men into a machine. In the Dutch Republic Maurice of Nassau and his cousins revived "
    "the exercises of the Roman legions they had read about in Aelian and Vegetius. In a letter of 8 December 1594 "
    "William Louis of Nassau described to Maurice how ranks of musketeers could fire in turn and file to the rear to "
    "reload, so that the volleys never stopped. Every handling of the weapon was broken into numbered motions, each "
    "with its own word of command, and in 1607 Jacob de Gheyn published them as engravings in his manual "
    "Wapenhandelinghe, the handling of arms, which was copied all over Europe. Drilled every day, soldiers could hold "
    "long, thin lines under fire and change formation on the battlefield. Gustavus Adolphus of Sweden built his "
    "brigades on the method, and the Prussian infantry of the eighteenth century, drilled until it fired faster than "
    "any other, became its model. Drill was the craft of the standing armies of the age of military tradition, and "
    "later of the great conscript armies.",
    '"Victory in war does not depend entirely upon numbers or mere courage; only skill and discipline will insure '
    'it." - Vegetius',
    "Military Drill brings the Drill Ground and the Duytsche Mathematique",
    'A drummer\'s side drum with crossed drumsticks in front of a musket held upright at attention. Red, white and '
    'brass.')
TECHS[GS] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:6;FLAVOR_SCIENCE:3;FLAVOR_PRODUCTION:1', '',
    'Helmuth von Moltke, "Ueber Strategie" (1871), Moltkes Militaerische Werke II (Berlin: Mittler, 1900); English '
    'wording as printed by Quote Investigator, "No Plan Survives First Contact" (4 May 2021) - review r11-rev-t1',
    "Armies had always had staff officers, but the general staff as an institution, trained officers who plan wars in "
    "peacetime, was a Prussian creation. After the defeat of 1806 Gerhard von Scharnhorst and August Neidhardt von "
    "Gneisenau reformed the army, and in 1810 Scharnhorst opened the school of war in Berlin that later became the "
    "Kriegsakademie, where chosen young officers studied history, geography and the conduct of war. From 1824 officers "
    "played the Kriegsspiel of Georg von Reisswitz, a war game on detailed maps judged by umpires. Under Helmuth von "
    "Moltke, chief of the general staff from 1857, the staff drew up mobilisation plans and railway timetables in "
    "advance and directed the wars of 1866 against Austria and of 1870 against France, in which whole armies moved by "
    "rail to the frontier in days. Other powers copied the system. Its plans, fixed long in advance, helped to carry "
    "Europe into war in 1914, where mass armies met and the fronts froze into trench warfare, and supply became a "
    "science of the staff.",
    '"No plan of operations extends with any certainty beyond the first encounter with the main enemy forces." - '
    'Helmuth von Moltke',
    "General Staff brings the Kriegsspiel Room, the Army Group Headquarters, the Frunze Military Academy and the "
    "Kriegsakademie, the capstone of the Sword",
    'A large folded campaign map with coloured pins and a pair of brass dividers lying open across it. Paper cream, '
    'Prussian blue and brass.')
TECHS[OA] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:7;FLAVOR_SCIENCE:2;FLAVOR_PRODUCTION:2', 'iPower:10',
    'Alexander Svechin, Strategy (2nd ed., Moscow 1927), trans. K. D. Lee (ed.), Strategy (East View, 1992); quoted in '
    'D. M. Glantz, Soviet Military Operational Art (1991)',
    "The First World War showed that a single battle could no longer decide a war: the fronts were too long and the "
    "armies too deep. Soviet officers looked for the level of war between tactics and strategy. Alexander Svechin, "
    "teaching at the Red Army's military academy, named it operational art in his book Strategy, in its edition of "
    "1927: the planning of an operation, a chain of battles aimed at one strategic goal. Vladimir Triandafillov's "
    "book on the nature of the operations of modern armies, of 1929, worked out how successive operations could be "
    "fed with men and supplies, and Mikhail Tukhachevsky and his colleagues made deep battle, a blow through the "
    "whole depth of the enemy's defence at once, part of the Field Regulations of 1936. The purges of 1937 and 1938 "
    "killed many of its authors, but the ideas returned in the great Soviet offensives of 1943 to 1945. Western "
    "armies took up the operational level later; the United States Army wrote it into its field manual of 1982. "
    "Tanks and motor vehicles carried out such operations, and the depth of an advance set what supply had to "
    "deliver.",
    '"Tactics makes the steps from which operational leaps are assembled; strategy points out the path." - '
    'Alexander Svechin',
    "Operational Art brings the Army Group Headquarters, the Mechanized Corps and the Frunze Military Academy",
    'A bold red arrow driving deep across a stylised map through two lines of defences. Red, olive green and pale '
    'grey.')
# review r11-rev-t1: Operational Art was DROPPED by the final plan (DECISIONS_R11 18). Its texts are kept above only
# as a record and are not written; its two buildings went to General Staff (the next earlier thread technology: the
# Frunze academy was founded in 1918 as the Red Army's Academy of the General Staff); the Mechanized Corps was dropped
# (window 7 columns on the new grid, x99 -> M60 x106; DECISIONS_R11 10 general unit rule).
if FINAL and OA not in PLAN_ROWS:
    del TECHS[OA]
TECHS[NC] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:6;FLAVOR_SCIENCE:3', '',
    'A. K. Cebrowski and J. H. Garstka, "Network-Centric Warfare - Its Origin and Future", U.S. Naval Institute '
    'Proceedings 124/1/1,139 (January 1998), first section; read in the usni.org page as archived 2026-09-17 '
    '(review r11-rev-t1: the line is inside a sentence, not the opening sentence)',
    "In the 1990s the American admiral Arthur Cebrowski and the analyst John Garstka argued that armed forces could "
    "gain as much from linking their units as business had gained from linking its computers. Their article on "
    "network-centric warfare, its origin and its future, published in the Proceedings of the United States Naval "
    "Institute in January 1998, proposed that sensors, commanders and weapons should share one picture of the battle, "
    "so that any sensor could cue any weapon. The pieces were already there: tactical data links such as Link 16, "
    "satellite navigation, and the airborne radar and command aircraft that had directed the air war over Kuwait and "
    "Iraq in 1991. Critics answered that war is not a business and that an enemy will strike at the network itself. "
    "The idea still reshaped command centres, aircraft and ships in many armed forces. Missile defence, in which "
    "distant radars hand their tracks to interceptors within seconds, depends on the same links, and so does the "
    "remote control of unmanned aircraft and vehicles.",
    '"We can gain some insight through the general observation that nations make war the same way they make '
    'wealth." - Arthur Cebrowski and John Garstka',
    "Network-Centric Warfare brings the Joint Operations Centre, which trains land, sea and air units together",
    'A glowing network of thin lines joining small icons of a ship, a plane and a tank to a central node. Electric '
    'blue, white and dark navy.')
TECHS[SP] = (
    'ADVISOR_MILITARY', 'FLAVOR_MILITARY:6;FLAVOR_SCIENCE:3', '',
    'Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space (Outer Space '
    'Treaty, 1967), Article IV; text at nasa.gov (SP-4225) and nti.org',
    "Military satellites had served armies since the 1960s, for reconnaissance, early warning, communications and "
    "later navigation, but for decades space was treated only as a support to forces on Earth. That changed early in "
    "the twenty-first century. In Astropolitik (2002) Everett Dolman applied classical geopolitics to orbits. On 11 "
    "January 2007 China destroyed its own weather satellite Fengyun-1C with a missile, leaving more than three "
    "thousand pieces of trackable debris in orbit. Several states then organised space forces of their own: France "
    "created its Space Command in September 2019, and the United States established its Space Force on 20 December "
    "2019, which published its first capstone doctrine, Spacepower, in August 2020. Such doctrine treats space as a "
    "theatre in its own right, with its own terrain of orbits and its own logistics, while the Outer Space Treaty of "
    "1967 still forbids weapons of mass destruction in orbit. Where cities themselves stand in orbit, such doctrine "
    "becomes the everyday business of their commands: patrols, traffic, debris and the defence of the docks.",
    '"States Parties to the Treaty undertake not to place in orbit around the Earth any objects carrying nuclear '
    'weapons or any other kinds of weapons of mass destruction." - Outer Space Treaty, Article IV',
    "Spacepower Doctrine brings the Orbital Command and the Orbital Tactics School for space cities",
    'A small dark satellite with folded solar wings inside a ring of orbit lines around a curved blue planet edge. '
    'Black, steel and blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Military Treatises (Classical)
B(key='HZ_HALL_OF_STRATEGISTS', kind='REG', name='Hall of Strategists', tech=MT, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('CommerceChanges', commerce(0, 2, 1)), ('iExperience', 2)],
  props=[('EDUCATION', 4)], flav=[('MILITARY', 5), ('SCIENCE', 2)], power=3,
  summary='+2 research, +1 culture, +2 experience for units trained here, education 4; needs a Barracks, Garrison or '
          'Military Base',
  pedia="The Greek cities produced the first paid teachers of war. Plato's dialogue Laches opens after a display by a "
        "master of fighting in armour, and Xenophon tells of Dionysodorus, who came to Athens offering to teach "
        "generalship for a fee. Hellenistic kings kept tacticians at court, and the manuals they wrote, from "
        "Asclepiodotus to Aelian, were read for centuries. In China the study of war became a subject of the state: "
        "under the Song dynasty seven classics of strategy, the Sunzi among them, were gathered around 1080 as the "
        "set books of the military examinations. A hall of strategists is where such books were kept and read aloud, "
        "where veterans explained old campaigns on a map scratched in sand, and where young officers learned that a "
        "war is won first in the planning.",
  strategy="Old books of war give units trained in the city a head start and add a little research and culture. It "
           "needs a barracks, and the Campus Martius needs this hall in its city.",
  icon='Two crossed scrolls in front of a small Greek bronze helmet on a stone table. Bronze, parchment and '
       'terracotta red.',
  splash=None)

B(key='HZ_CAMPUS_MARTIUS', kind='WW', name='Campus Martius', tech=MT, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 5), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HALL_OF_STRATEGISTS']))],
  eff=[('iHappiness', 2), ('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 0, 4)), ('iExperience', 3),
       ('iGreatGeneralRateModifier', 25), ('iMilitaryProductionModifier', 15)],
  gp=('UNIT_GREAT_GENERAL', 2), props=[('TOURISM', 3)], flav=[('MILITARY', 6), ('CULTURE', 2)], nuke=True, power=5,
  summary='+2 happy, +2 production, +4 culture, +3 experience, +25 percent Great General rate, +15 percent military '
          'production, Great General points, tourism 3; needs pop 5, a river and a Hall of Strategists',
  pedia="The Field of Mars was the broad plain inside a bend of the Tiber, outside the old walls of Rome, named after "
        "an altar of the god of war. Under the Republic the citizens assembled there by centuries, the voting units of "
        "the army, and young Romans exercised there with weapons and horses. Vegetius, writing around 400 AD, "
        "remembered that the Romans had chosen the Campus Martius for training because it lay beside the Tiber, so "
        "that the young men could wash off the sweat and dust of their exercises and learn to swim. The geographer "
        "Strabo admired its size, where chariot races, ball games and wrestling went on at the same time. From the "
        "first century BC the field filled with monuments, among them the Theatre of Pompey and the Pantheon, and "
        "the old training ground became the heart of the imperial city.",
  strategy="Rome's training ground makes its city a nursery of soldiers and generals and keeps its people content. "
           "It needs a river and a Hall of Strategists.",
  icon='A wide green riverside field with small figures of soldiers exercising and a round temple in the distance. '
       'Grass green, river blue and marble white.',
  splash='Ancient Rome in the second century BC: on a wide green plain inside a bend of the Tiber, rows of young men in '
         'tunics practise with wooden swords and shields, horsemen ride at a gallop and others swim in the river, '
         'while a small altar smokes in the middle and the walls and hills of the city rise behind. Warm afternoon '
         'light; green, ochre and river blue.')

# ------------------------------------------------------------------ Free Companies (Medieval)
B(key='HZ_CONDOTTA_OFFICE', kind='REG', name='Condotta Office', tech=FC, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('CommerceChanges', commerce(-2, 0, 0, 1)), ('iGreatGeneralRateModifier', 10),
       ('iMilitaryProductionModifier', 20)],
  props=[], flav=[('MILITARY', 6), ('GOLD', 1)], power=4,
  summary='+20 percent military production, +10 percent Great General rate, +1 espionage, -2 gold; needs a Barracks, '
          'Garrison or Military Base',
  pedia="An Italian city that went to war hired its army by contract. The condotta named the captain, the number of "
        "lances he must bring, each a mounted man-at-arms with his attendants, the monthly pay and the length of "
        "service, with a further period in which the captain could not fight against his employer. Officials of the "
        "city kept the registers, held musters to count the men and horses before any money was paid, and sent "
        "commissioners into the field to watch the captains, whose loyalty lasted as long as the pay. Florence, "
        "Venice, Milan and the Papacy all kept such offices, and the contracts that survive in their archives are "
        "among the best records of medieval war: who served, for how long and at what price.",
  strategy="Hiring soldiers by contract raises armies faster and finds generals, but the contracts cost gold every "
           "turn. It needs a barracks, and the Equestrian Statue of Gattamelata needs this office.",
  icon='A wax-sealed parchment contract with a quill, a money pouch and a small steel gauntlet beside it. Parchment, '
       'red wax and steel.',
  splash=None)

B(key='HZ_GATTAMELATA', kind='WW', name='Equestrian Statue of Gattamelata', tech=FC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CONDOTTA_OFFICE']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(3, 0, 6))] + culture_doubling(1) +
      [('iExperience', 2), ('iGreatGeneralRateModifier', 20)],
  gp=('UNIT_GREAT_GENERAL', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('MILITARY', 3)], nuke=True, power=2,
  summary='+2 happy, +3 gold, +6 culture (doubles), +2 experience, +20 percent Great General rate, Great General '
          'points, tourism 4; needs pop 6 and a Condotta Office',
  pedia="Erasmo da Narni, nicknamed Gattamelata, rose from a poor family of Narni in Umbria to command the armies of the "
        "Republic of Venice, and after his death in Padua in 1443 the Republic allowed his family to honour him with a "
        "monument. The commission went to the Florentine sculptor Donatello, who worked in Padua for about ten years. "
        "His bronze shows the condottiere bareheaded and in armour on a great war horse, calm and in command; it was "
        "finished by about 1450 and set up in 1453 on a high pedestal in the square before the Basilica of Saint "
        "Anthony. It was the first large bronze equestrian statue cast since antiquity, and the model for the "
        "monuments to generals and kings that followed, beginning with Verrocchio's statue of Bartolomeo Colleoni in "
        "Venice.",
  strategy="The first great equestrian monument since Rome brings lasting culture and gold and makes its city a "
           "school of captains. It needs a Condotta Office.",
  icon='A bronze statue of an armoured rider on a heavy horse, one front hoof resting on a ball, atop a tall stone '
       'pedestal. Dark green bronze and pale stone.',
  splash='Padua in the 1450s: in a sunny square before a great brick basilica with domes and slender towers, the '
         'bronze statue of an armoured captain on a powerful horse stands on a tall pedestal of pale stone, while '
         'townspeople, a friar and two soldiers look up at it. Warm brick red, bronze green and blue sky.')

# ------------------------------------------------------------------ Pike Squares (Medieval)
B(key='HZ_PIKE_YARD', kind='REG', name='Pike Yard', tech=PS, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('UnitCombatFreeExperiences', combat_xp([('MELEE', 4)])), ('iDefense', 10), ('iWarWearinessModifier', -10)],
  props=[], flav=[('MILITARY', 6)], power=4,
  summary='+4 experience for melee units, +10 percent city defence, -10 percent war weariness; needs a Barracks, '
          'Garrison or Military Base',
  pedia="A pike was a shaft of ash five to six metres long tipped with iron, useless in the hands of one man and "
        "terrible in the hands of hundreds who moved together. The towns and cantons that fought with it trained on "
        "open ground outside their walls: men learned to level their pikes at the same moment, to brace the butt "
        "against the foot to meet a charge, and to keep their places as the square turned or advanced. The guild "
        "militias of Flanders mustered by trade under their own banners, and in the Swiss valleys every able man was "
        "expected to serve; in both a soldier stood among his neighbours, which made the formation hard to break. "
        "The yard where they practised was also the place where a town counted its fighting men.",
  strategy="Practice with the pike makes foot soldiers trained here steadier and the city harder to take. It needs a "
           "barracks.",
  icon='A wooden rack of tall pikes with iron heads standing against a timber fence. Ash brown, iron grey and '
       'straw yellow.',
  splash=None)

# ------------------------------------------------------------------ Military Drill (Renaissance)
B(key='HZ_DRILL_GROUND', kind='REG', name='Drill Ground', tech=MD, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('CommerceChanges', commerce(0, 0, 1)), ('UnitCombatFreeExperiences', combat_xp([('GUN', 4), ('MOUNTED', 2)])),
       ('iWarWearinessModifier', -10)],
  props=[], flav=[('MILITARY', 6)], power=5,
  summary='+4 experience for gunpowder units, +2 for mounted units, +1 culture, -10 percent war weariness; needs a '
          'Barracks, Garrison or Military Base',
  pedia="Drill needed a large, flat open space close to the barracks where a battalion could practise every day in "
        "all weathers. Sergeants called out the motions one by one until loading, presenting and firing were done "
        "without thought, and whole battalions learned to wheel, to form a line from a column and to form a square "
        "against cavalry. Frederick William I of Prussia, the soldier king, turned the pleasure garden of his palace in Potsdam into "
        "a drill and parade ground for his regiments, and every garrison town of Europe had its parade field, many of them still "
        "open squares today. The ground was also a stage: reviews and parades before the ruler showed citizens and "
        "foreign visitors what a drilled army looked like.",
  strategy="Daily drill makes musket and horse units trained here better from the start and helps the people bear "
           "a long war. Two of them are needed for the Kriegsakademie.",
  icon='Two neat ranks of small soldiers in blue coats with muskets on their shoulders on a sandy square, a sergeant '
       'in front. Prussian blue, sand and white.',
  splash=None)

B(key='HZ_DUYTSCHE_MATHEMATIQUE', kind='WW', name='Duytsche Mathematique', tech=MD, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DRILL_GROUND']))],
  eff=[('CommerceChanges', commerce(0, 6)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 2)])),
       ('UnitCombatFreeExperiences', combat_xp([('SIEGE', 4)])), ('iExperience', 2)],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('MILITARY', 4)], nuke=True, power=3,
  summary='+6 research, 2 Engineer slots, +4 experience for siege units, +2 experience, Great Engineer points, '
          'education 10; needs pop 6 and a Drill Ground',
  pedia="In January 1600, at the wish of Prince Maurice of Nassau, a course for engineers opened at the University of "
        "Leiden. Its programme was drafted by the mathematician Simon Stevin, Maurice's tutor and adviser, and its "
        "first teachers were Ludolph van Ceulen, who had come to Leiden to run a fencing school, and the surveyor "
        "Simon Fransz van Merwen. Unusually, it was taught in Dutch instead of Latin, so that surveyors, builders and "
        "soldiers without a classical education could follow it, and for that reason it never led to a degree. "
        "Students learned arithmetic, geometry, surveying and above all fortification, the science of the bastioned "
        "works that the Dutch army built and besieged in its long war against Spain. The school trained the engineers "
        "who made the Dutch way of war famous across Europe.",
  strategy="Maurice's school of engineers brings research, engineers and Great Engineers and sends siege crews into "
           "the field already trained. It needs a Drill Ground.",
  icon='An open book showing a star-shaped fortress plan, with a brass pair of compasses lying across it. Paper '
       'cream, ink black and brass.',
  splash='Leiden around 1600: in a high, light lecture room with tall leaded windows, a teacher in a black gown and '
         'white ruff points with compasses at a large drawing of a star-shaped bastioned fortress on the wall, while '
         'young men in doublets and a few soldiers copy it into notebooks. Warm daylight, black, white and Dutch '
         'orange.')

# ------------------------------------------------------------------ General Staff (Industrial)
B(key='HZ_KRIEGSSPIEL_ROOM', kind='REG', name='Kriegsspiel Room', tech=GS, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('CommerceChanges', commerce(0, 4)), ('iExperience', 3), ('iGreatGeneralRateModifier', 15)],
  props=[('EDUCATION', 8)], flav=[('MILITARY', 5), ('SCIENCE', 3)], power=4,
  summary='+4 research, +3 experience, +15 percent Great General rate, education 8; needs a Barracks, Garrison or '
          'Military Base',
  pedia="In 1824 Georg Heinrich Rudolf von Reisswitz, a young officer of the Prussian Guard artillery, published rules for a "
        "war game played with small metal blocks on large, detailed maps, its outcomes settled by dice and tables of "
        "losses and judged by an umpire. It built on a table game his father had shown at the Prussian court. Karl von "
        "Muffling, chief of the general staff, watched it played before the king and is reported to have said that this was "
        "no ordinary game but a schooling for war, and it was recommended to the whole army. Kriegsspiel clubs spread through "
        "the Prussian officer corps, and after the victories of 1866 and 1870 armies in Britain, Russia, Japan and "
        "the United States adopted versions of it. The room where staff officers moved blocks across maps was the "
        "ancestor of every later war game and simulation.",
  strategy="War games played by its officers add research, Great Generals and experience for every unit trained in "
           "the city. Two of them are needed for the Kriegsakademie.",
  icon='A large map spread on a table with small red and blue wooden blocks and a pair of dice. Map green, red, blue '
       'and ivory.',
  splash=None)

B(key='HZ_CAPSTONE_SWORD', kind='NW', name='Kriegsakademie', tech=GS, adv='ADVISOR_MILITARY', capstone='SWORD',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_DRILL_GROUND', 2), ('BUILDING_HZ_KRIEGSSPIEL_ROOM', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t1: trimmed to the capstone rule exactly (value 14.7 against 1.5 x 1740 x 5.6 / 1000 = 14.6; it
  # was 39.4): the two GlobalBuildingExtraCommerces lines and +3 experience stay, the rest went
  # integration r11 (DECISIONS_R11 23, one rule for all thirty): investment = own 1740 + 2 x 475 + 2 x 870 = 4430;
  # target 1.5 x 4430 x 5.63 / 1000 = 37.4; the two strengthening lines +1 -> +3 research: value 38.7
  eff=[('iExperience', 3), ('iGreatGeneralRateModifier', 25),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_DRILL_GROUND', (0, 3)),
                                               ('BUILDING_HZ_KRIEGSSPIEL_ROOM', (0, 3))]))],
  props=[], flav=[('MILITARY', 6), ('SCIENCE', 3)], nuke=False, power=6,
  summary='capstone: every Drill Ground and every Kriegsspiel Room +3 research; +3 experience, +25 percent Great '
          'General rate, Tradition of the Sword for units trained here; needs 2 Drill Grounds and 2 Kriegsspiel Rooms',
  pedia="On 15 October 1810, the day the new university of Berlin opened, Gerhard von Scharnhorst opened in the same "
        "city a school of war for selected young officers. Over several years they studied military history, tactics, "
        "fortification and geography, but also mathematics, physics and languages, because Scharnhorst wanted "
        "officers who could think for themselves. Carl von Clausewitz taught there and was its director from 1818 to "
        "1830, the years in which he wrote On War. Renamed the Kriegsakademie in 1859, it supplied the officers of "
        "the Great General Staff, who passed a hard selection before they were admitted. Staff colleges in France, "
        "Britain, the United States and Japan were modelled on it or measured against it. After the First World War "
        "the Treaty of Versailles forbade the German general staff, and the academy was closed.",
  strategy="The capstone of the Sword strengthens every Drill Ground and Kriegsspiel Room you own and gives units "
           "trained in its city the Tradition of the Sword. It needs two of each in your empire.",
  icon='A stately grey stone building with a columned front and an eagle above the door, an open book in front. '
       'Grey stone, black and gold.',
  splash='Berlin in the 1820s: in a high lecture hall with tall windows, officers in dark blue uniforms sit at long '
         'desks over maps and books while a lean officer with a high collar lectures beside a large wall map of '
         'central Europe; snow lies on the roofs outside. Prussian blue, red facings, paper cream and grey light.')

# ------------------------------------------------------------------ Operational Art (Atomic)
B(key='HZ_ARMY_GROUP_HQ', kind='REG', name='Army Group Headquarters', tech=GS, adv='ADVISOR_MILITARY',   # review: tech was OA (dropped)
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(BARRACKS))],
  eff=[('UnitCombatFreeExperiences', combat_xp([('TRACKED', 4), ('WHEELED', 4), ('GUN', 2)])),
       ('iMilitaryProductionModifier', 10)],
  props=[], flav=[('MILITARY', 7)], power=6,
  summary='+4 experience for tracked and wheeled units, +2 for gunpowder units, +10 percent military production; '
          'needs a Barracks, Garrison or Military Base',
  pedia="When armies grew to millions of men, a single commander could no longer direct every army in a theatre of "
        "war. In the First World War groups of armies were placed under one headquarters, and in the Second the "
        "practice was universal: the fronts of the Red Army, the German army groups and the Allied army groups each "
        "commanded several armies across hundreds of kilometres. Such a headquarters planned operations rather than "
        "battles: where to mass tanks, aircraft and artillery for a breakthrough, how far an advance could go before "
        "fuel and shells ran out, when to commit the reserves. Its operations staff worked with maps of the whole "
        "theatre, railway schedules and supply tables, and its decisions were measured in days and in the depth of "
        "the advance.",
  strategy="A headquarters that plans whole operations raises armies faster and sends tanks, armoured cars and "
           "infantry out trained. The Frunze Military Academy needs one in its city.",
  icon='A wall map of a front with thick red and blue arrows, a field telephone on the desk below it. Olive, red '
       'and blue.',
  splash=None)

B(key='HZ_FRUNZE_ACADEMY', kind='WW', name='Frunze Military Academy', tech=GS, adv='ADVISOR_MILITARY',   # review: tech was OA (dropped)
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ARMY_GROUP_HQ']))],
  eff=[('CommerceChanges', commerce(0, 10, 4)), ('iExperience', 4), ('iGlobalExperience', 1),
       ('iMilitaryProductionModifier', 20), ('iGreatGeneralRateModifier', 25)],
  gp=('UNIT_GREAT_GENERAL', 3), props=[('EDUCATION', 15)], flav=[('MILITARY', 7), ('SCIENCE', 3)], nuke=True, power=8,
  summary='+10 research, +4 culture, +4 experience, +1 experience in every city, +20 percent military production, '
          '+25 percent Great General rate, Great General points, education 15; needs pop 10 and an Army Group '
          'Headquarters',
  pedia="On 7 October 1918, in the middle of the Civil War, the Revolutionary Military Council ordered an Academy of "
        "the General Staff for the new Red Army, and it opened in Moscow on 8 December. Many of its first teachers "
        "were officers of the old imperial army, among them Alexander Svechin, whose lectures on strategy became one "
        "of the founding books of Soviet military thought. Renamed the Military Academy of the Red Army in 1921, it "
        "took the name of Mikhail Frunze, its commandant, after his death in 1925. Its students learned to plan the "
        "operations of armies and fronts, the theory of deep battle and later the lessons of the Second World War, in "
        "which many of its graduates held command. It remained the main school of Soviet and then Russian "
        "combined-arms officers for the rest of the century.",
  strategy="The academy where operational art was taught brings research, Great Generals and experience for units "
           "trained anywhere in your empire. It needs an Army Group Headquarters.",
  icon='A broad classical building with a columned portico and a red star above it, snow on its steps. Cream, red '
       'and grey.',
  splash='Moscow in the 1930s: officers in long grey greatcoats walk across a snowy square toward a large classical '
         'building with a columned front and a red star above the entrance, while inside the lit windows instructors '
         'stand at huge maps marked with deep red arrows. Snow white, cream, red and evening blue.')

# ------------------------------------------------------------------ Network-Centric Warfare (Information)
B(key='HZ_JOINT_OPERATIONS_CENTRE', kind='REG', name='Joint Operations Centre', tech=NC, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(BARRACKS)), ('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 3, 0, 4)),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_LAND', 3), ('DOMAIN_SEA', 3), ('DOMAIN_AIR', 3)])),
       ('iDefense', 10)],
  props=[], flav=[('MILITARY', 6), ('SCIENCE', 2)], power=6,
  summary='+3 experience for land, sea and air units, +10 percent city defence, +3 research, +4 espionage; needs power '
          'and a Barracks, Garrison or Military Base',
  pedia="A joint operations centre brings the commanders and staffs of land, sea and air forces into one room with "
        "one picture of the battle. Screens show the positions of friendly forces, reported automatically by data "
        "links, the tracks of aircraft and ships seen by radar, and the targets found by drones and satellites. "
        "Officers of every service sit side by side to give each target the nearest suitable weapon, to clear the "
        "airspace and to coordinate fire so that friendly units do not strike each other. Such centres were built "
        "around the networks of the 1990s and later, and their strength is also their weakness: if the network is "
        "jammed or broken into, the picture goes dark, so they are protected, duplicated and drilled to work without "
        "it.",
  strategy="One shared picture of the battle sends land, sea and air units out with experience and makes the city "
           "harder to take. It needs power.",
  icon='A dark operations room with a large glowing wall screen of map tracks and three rows of consoles. Navy, '
       'cyan and amber.',
  splash=None)

# ------------------------------------------------------------------ Spacepower Doctrine (Nanotech; orbital)
B(key='HZ_ORBITAL_COMMAND', kind='REG', name='Orbital Command', tech=SP, adv='ADVISOR_MILITARY', cats=SPACE,
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 10, 0, 14)),   # review: Transhuman price
       ('UnitCombatFreeExperiences', combat_xp([('EARLY_SPACESHIP', 4), ('NUCLEAR_SPACESHIP', 4), ('ROBOT', 3)])),
       ('iDefense', 10)],
  props=[], flav=[('MILITARY', 6), ('ESPIONAGE', 2)], power=8,
  summary='space: +6 production, +10 research, +14 espionage, +4 experience for space warships, +3 for robot infantry, '
          '+10 percent defence',
  pedia="An orbital city of a few hundred thousand people needs its own command for the space around it. The orbital "
        "command keeps the catalogue of every object near the habitat, watches the approaches, plans the patrols of "
        "the city's warships and the defence of its docks, and runs the exercises of its garrison. Its officers "
        "think in orbits rather than distances: a ship that wants to reach a target must change its velocity, and "
        "every manoeuvre costs fuel and can be predicted. Crews trained under such a command begin their service "
        "knowing the ground they will fight on.",
  strategy="A command for the space around the habitat trains its warships and garrison troops and watches the "
           "approaches. The Orbital Tactics School needs it in the city.",
  icon='A ring-shaped space station module with antennas, surrounded by thin glowing orbit lines and small ship '
       'markers. Steel grey, white and cyan on black.',
  splash=None)

B(key='HZ_ORBITAL_TACTICS_SCHOOL', kind='REG', name='Orbital Tactics School', tech=SP, adv='ADVISOR_MILITARY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ORBITAL_COMMAND']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 20, 8, 8)), ('iExperience', 3),   # review: Transhuman price
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[], flav=[('MILITARY', 4), ('SCIENCE', 4)], power=4,
  summary='space: +20 research, +8 culture, +8 espionage, +1 happy, +3 experience, 1 Scientist slot; needs an '
          'Orbital Command',
  pedia="Fighting in orbit follows rules that no officer learns on Earth: there is no cover except distance and "
        "shadow, everything moves on predictable paths, and the debris of a weapon stays in the same orbit for "
        "years. A school of orbital tactics teaches orbital mechanics, the law of space, the handling of autonomous "
        "craft and the decisions that must be taken within seconds when a threat appears. Its simulators replay real "
        "encounters and invented ones, and its graduates staff the commands of every habitat in the system.",
  strategy="Teaching the tactics of orbit adds research and culture and a place for a scientist, and units trained "
           "in the city start with experience. It needs an Orbital Command.",
  icon='A curved console screen showing intersecting orbit ellipses in front of a round window onto a blue planet. '
       'Black, cyan and blue.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); costs between the live line neighbours
UNIT_SPEC = [
    dict(type='UNIT_HZ_CONDOTTIERI', name='Condottieri', clone='UNIT_KNIGHT', tech=FC, and_techs=[],
         art='ART_DEF_UNIT_KNIGHT_ROME', upgrades=['UNIT_CUIRASSIER'], obsolete='TECH_MATCHLOCK',
         set=dict(iCost=335, iCombat=15, iBaseUpkeep=None, iPower=None),
         neighbours='Knight x52 (320 hammers, strength 14) -> Cuirassier x58 (380, 16)',
         pedia="In Italy a mercenary company was counted in lances: a mounted man-at-arms in full plate with his "
               "attendants and horses, usually three men to the lance. Companies of a few hundred lances served "
               "whoever paid them under a condotta, a contract that fixed their numbers, wages and term, and their "
               "captains, the condottieri, gave the system its name. The best of them, among them John Hawkwood, "
               "Braccio da Montone, Muzio Attendolo Sforza and Bartolomeo Colleoni, were the most skilled professional "
               "soldiers of their time and studied each other's tactics; their heavy cavalry could charge, hold, "
               "manoeuvre and withdraw on command. Their critics, Machiavelli first among them, said that they fought "
               "to prolong wars rather than to end them. When French and Spanish armies of pikes, handguns and "
               "artillery invaded Italy from 1494, the age of the companies came to an end.",
         help="Hired heavy cavalry of the free companies: a little stronger than the knight. It needs horses, iron "
              "wares and a horse trainer, and upgrades to the cuirassier.",
         brief='An Italian man-at-arms of the fifteenth century in polished plate armour and a plumed sallet, lance '
               'raised, on a barded horse with a striped caparison. Steel, crimson and gold.'),
    dict(type='UNIT_HZ_LINE_INFANTRY', name='Line Infantry', clone='UNIT_MUSKETMAN', tech=MD, and_techs=['TECH_FLINTLOCK'],
         art='ART_DEF_UNIT_MUSKETMAN_GERMAN', upgrades=['UNIT_RIFLEMAN'], obsolete='TECH_RIFLING',
         set=dict(iCost=370, iCombat=22),
         neighbours='Musketman x61 (342 hammers, strength 20) -> Rifleman x66 (402, 26)',
         pedia="The socket bayonet, which fitted around the muzzle so that a musket could still be fired with the "
               "blade fixed, made the pikeman unnecessary around 1700, and every foot soldier now carried a flintlock "
               "and a bayonet. Infantry fought in long lines three ranks deep, so that every musket could fire, and "
               "the line held together only because of drill: battalions marched, wheeled and fired by command, by "
               "platoons in turn or in volleys. At Mollwitz in 1741 the Prussian infantry stood its ground and won "
               "the battle after its own cavalry had been driven off. Such regiments of the line formed the core of "
               "every European army for more than a century, from the War of the Spanish Succession to the "
               "Napoleonic Wars, until rifles and breech-loaders broke the lines up into open order.",
         help="Drilled musket infantry of the age of the line: stronger than the musketman. It needs Flintlock, "
              "sulphur and firearms, and upgrades to the rifleman.",
         brief='An eighteenth-century infantryman in a dark blue coat with red facings and a tricorne hat, flintlock '
               'musket with fixed bayonet held at the ready, a line of comrades behind. Prussian blue, red and white.'),
    dict(type='UNIT_HZ_MECHANIZED_CORPS', name='Mechanized Corps', clone='UNIT_TANK', tech=OA,
         and_techs=['TECH_ARMORED_VEHICLES'], art='ART_DEF_UNIT_TANK_RUSSIAN', upgrades=['UNIT_ARMOR_M60'],
         obsolete='TECH_ADVANCED_ROCKETRY',
         set=dict(iCost=1150, iCombat=45),
         neighbours='Early Tank x88 (1000 hammers, strength 36), Light Tank x89 (1100, 40), Medium Tank x89 (1200, 50) '
                    '-> Main Battle Tank x95 (1345, 72)',
         pedia="In 1932 the Red Army formed two mechanized corps, the 11th in the Leningrad Military District and the "
               "45th in Ukraine, among the first large mechanized formations in the world. Each united brigades of "
               "tanks, motorised infantry and artillery, several hundred tanks in all, under one command: a formation "
               "meant not to support the infantry but to break through and drive into the depth of the enemy's "
               "defence, as the theory of deep battle demanded. The corps were reorganised as tank corps in 1938 and "
               "broken up in 1939, then formed again in great numbers in 1940 and 1941, too fast to be trained and "
               "equipped, and most were destroyed in the first months of the German invasion. Rebuilt from 1942, "
               "Soviet tank and mechanized corps led the great offensives of 1943 to 1945.",
         help="Tanks, motor infantry and artillery under one command for deep operations, ready a step before the "
              "medium tank. It needs Armored Vehicles, tanks and fuel, and upgrades to the main battle tank.",
         brief='A Soviet tank of the 1930s with a round turret and red star, infantry riding on its hull, a truck and '
               'a towed gun behind on a dusty steppe road. Olive green, dust brown and red.'),
]
# review r11-rev-t1 (2026-11-28), the unit rule of DECISIONS_R11 10 on the final grid (grid_after.tsv): every unit must
# be trainable for at least 8 columns before all its upgrade targets are available.
#   Condottieri: Free Companies x58 -> Cuirassier (Matchlock) x63 = 5 columns; Free Companies is its only honest
#     technology (the thread's earlier one is Classical) -> DROPPED (the units plan's UM formations carry the
#     White Company and the Catalan Company).
#   Line Infantry: Military Drill landed at x68 (>= 66), so the ruling moves it to Flintlock x66 -> Rifleman
#     (Rifling) x71 = 5 columns: "if that also fails the hiding rule, drop it" -> DROPPED.
#   Mechanized Corps: its technology Operational Art was dropped; on General Staff + Armored Vehicles it opens at x99
#     -> Main Battle Tank (Advanced Rocketry) x106 = 7 columns; no honest earlier home (tanks open at x99) -> DROPPED.
# The entries above stay as a record; the thread has no unit (as RF and the threads named in DECISIONS_R11 10).
# integration r11 (DECISIONS_R11 27, "the Sword must not end without a unit"): the Condottieri are RESTORED, re-timed
#   to the live TECH_BANKING (x55; AND TECH_ARMORED_CAVALRY x54, the Knight's own technology): trainable x55 ->
#   Cuirassier (Matchlock) x63 = 8 columns. History: the condotte were money contracts - the Italian city republics
#   that hired the companies paid them through their banks and treasuries (Florence and Hawkwood, the Medici and
#   Francesco Sforza); the age of the companies (c. 1350-1494) is the age of the Italian banking houses. Free
#   Companies (x58) keeps the Condotta Office. Line Infantry stays dropped (decision 27). Mechanized Corps: NOT
#   restored - the only technologies at x98 or earlier come before the first tanks (Armored Vehicles x99, the Early
#   Tank); a 1932 formation of several hundred tanks cannot honestly precede the first tank (integration report).
DROPPED_UNITS = [u for u in UNIT_SPEC if u['type'] != 'UNIT_HZ_CONDOTTIERI']
UNIT_SPEC = [dict(u, tech='TECH_BANKING', and_techs=['TECH_ARMORED_CAVALRY'])
             for u in UNIT_SPEC if u['type'] == 'UNIT_HZ_CONDOTTIERI']

# ---------------------------------------------------------------- re-home proposals
REHOME = [
    ('BUILDING_SUN_TZUS_ART_OF_WAR', 'building', 'TECH_MILITARY_TRAINING', MT,
     "Sun Tzu's Art of War (core World Wonder) IS the subject of Military Treatises. Review r11-rev-t1, final plan: "
     "python tools/rehome_check_r11.py BUILDING_SUN_TZUS_ART_OF_WAR TECH_HZ_MILITARY_TREATISES -> VERDICT: SAFE-LATER "
     "(column 33 -> 40, later by 7, within the 9-column limit for a live wonder; nothing stranded; one reference, "
     "BUILDING_CULTURE_CHINESE BuildingProductionModifiers, not stranded). Accepted (DECISIONS_R11 10). iCost 1296 "
     "stays."),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_GENERAL', 'Vegetius', 'Roman writer on war, late fourth or early fifth century AD; Epitome of Military Science'),
    ('UNIT_GREAT_GENERAL', 'John Hawkwood', 'English condottiere, c. 1323-1394; captain of the White Company from 1363 or 1364, captain of Florence'),
    ('UNIT_GREAT_GENERAL', 'Francesco Sforza', 'Italian condottiere, 1401-1466; Duke of Milan from 1450'),
    ('UNIT_GREAT_GENERAL', 'Maurice of Nassau', 'Dutch stadtholder and general, 1567-1625; drill and army reform, founder of the Duytsche Mathematique'),
    ('UNIT_GREAT_GENERAL', 'William Louis of Nassau-Dillenburg', 'Frisian stadtholder, 1560-1620; volley countermarch letter of 8 December 1594'),
    ('UNIT_GREAT_ENGINEER', 'Simon Stevin', 'Flemish mathematician and engineer, 1548-1620; curriculum of the Leiden engineering school (1600)'),
    ('UNIT_GREAT_GENERAL', 'Gerhard von Scharnhorst', 'Prussian general, 1755-1813; army reform, founder of the Berlin war school (1810)'),
    ('UNIT_GREAT_GENERAL', 'August von Gneisenau', 'Prussian field marshal, 1760-1831; army reform, chief of staff to Bluecher'),
    ('UNIT_GREAT_GENERAL', 'Carl von Clausewitz', 'Prussian general and theorist, 1780-1831; On War, director of the war school 1818-1830'),
    ('UNIT_GREAT_GENERAL', 'Helmuth von Moltke', 'Prussian field marshal, 1800-1891; chief of the general staff 1857-1888'),
    ('UNIT_GREAT_GENERAL', 'Alexander Svechin', 'Russian and Soviet officer and theorist, 1878-1938; Strategy (1927), named operational art'),
    ('UNIT_GREAT_GENERAL', 'Vladimir Triandafillov', 'Soviet officer and theorist, 1894-1931; the nature of the operations of modern armies (1929)'),
]

HINTS = [
    "The Kriegsakademie, the capstone of the Sword, needs two Drill Grounds and two Kriegsspiel Rooms in your empire, "
    "and then makes every one of them earn research.",
    "Every military building of the Sword needs a Barracks, Garrison or Military Base in the city, and each gives a "
    "different kind of unit extra experience: melee at the Pike Yard, gunpowder and horse at the Drill Ground, armour "
    "at the Army Group Headquarters.",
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


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:      # schema: immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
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
    return [t for t in (MT, FC, PS, MD, GS, OA, NC, SP) if t in TECHS]


def strategy_text(t):
    # review r11-rev-t1: no "it leads to <technology>" any more (REVIEW_BRIEF 5, DECISIONS_R11 18: half the arrows
    # are layout arrows)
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


# ====================================================================================== EMIT: units (MC pattern)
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
    dropped = [t for t in TECHS if PLAN_ROWS and t not in PLAN_ROWS]
    if dropped:
        print('WARNING: in the round-11 plan rows for RW but missing: %s (move their content)' % dropped)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RW (round 11 "Grandeur", thread "the Sword"): the art of war as knowledge - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_rw.py -->'
           % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RW, 'Modules', 'Horizons', 'Horizons_RW_CIV4BuildingInfos.xml'), '\n'.join(xml))

    ufile = os.path.join(RW, 'Modules', 'Horizons', 'Horizons_RW_CIV4UnitInfos.xml')
    afile = os.path.join(RW, 'Modules', 'Horizons', 'Horizons_RW_CIV4ArtDefines_Unit.xml')
    if not UNIT_SPEC:          # review: no unit left - remove the stale unit files
        for f in (ufile, afile, os.path.join(HERE, 'diff_RW.txt')):
            if os.path.isfile(f):
                os.remove(f)
    units, arts, diffs = build_units() if UNIT_SPEC else ([], [], [])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RW: three units of the Sword. Every unit is a copy of a live unit of the '
           'same role with a short list of edits (staging/RW/notes_RW.md) and reuses a live model; generated by '
           '_work/gen_rw.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    if UNIT_SPEC:
        write(ufile, '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RW: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    if UNIT_SPEC:
        write(afile, '\n'.join(out))
        dl = []
        for u, d in zip(UNIT_SPEC, diffs):
            dl.append('%s (clone %s):' % (u['type'], u['clone']))
            dl += d
        write(os.path.join(HERE, 'diff_RW.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RW, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RW_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RW, 'techs_RW.tsv'), '\n'.join(rows) + '\n')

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
    write(os.path.join(RW, 'art_RW.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RW, 'rehome_RW.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RW, 'gp_names_RW.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RW, 'hints_RW.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']), str(u['set']['iCost']),
                                str(cc), 'MAPCATEGORY_EARTH', u['neighbours'])))
    write(os.path.join(HERE, 'items_RW.tsv'), '\n'.join(items) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-30s %-34s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        med = sorted(UNIT_MEDIAN.get(cc, [0]))
        print('  UNIT %-28s %-34s %6d  cc%d (column median unit cost %s)' % (u['type'], u['tech'], u['set']['iCost'], cc,
                                                                            med[len(med) // 2]))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))


if __name__ == '__main__':
    main()
