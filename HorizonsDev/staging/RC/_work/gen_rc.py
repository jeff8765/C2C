# -*- coding: ascii -*-
"""Generator for Horizons batch RC (round 11 "Grandeur"): the thread "the Crown" - courts, dynasties, nations and their
symbols.

    python gen_rc.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RC_CIV4BuildingInfos.xml       8 ordinary buildings (2 orbital), 4 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_RC_CIV4UnitInfos.xml           2 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RC_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RC_CIV4GameText.xml   buildings, units, the four texts of the 7 technologies
  techs_RC.tsv, art_RC.tsv, rehome_RC.tsv, gp_names_RC.tsv, hints_RC.json, _work\\items_RC.tsv (summary for verify_rc.py)
Edit here and re-run; never hand-edit the generated files. notes_RC.md is written by hand.
Pattern: round 11 batch RW (gen_rw.py; buildings, texts and units code taken over unchanged).

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RC) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RC))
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
USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_CROWN)


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == 'RC')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == 'RC')
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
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



CC, CR, OK, CS, NS, SD, DS = ('TECH_HZ_COURT_CEREMONIAL', 'TECH_HZ_CORONATION_RITES', 'TECH_HZ_ORDERS_OF_KNIGHTHOOD',
                              'TECH_HZ_COURT_SOCIETY', 'TECH_HZ_NATIONAL_SYMBOLS', 'TECH_HZ_SELF_DETERMINATION',
                              'TECH_HZ_DIGITAL_STATEHOOD')
ORDER = (CC, CR, OK, CS, NS, SD, DS)

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CC] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GROWTH:2;FLAVOR_GOLD:1', '',
    'Walter Bagehot, The English Constitution (1867), chapter on the monarchy; verbatim in the 1906 edition at '
    'archive.org (englishconstitut00bage_2)',
    "Rulers have always set themselves apart, but in the great empires the distance became a fixed ritual that every "
    "courtier had to learn. On the stairways of the Apadana at Persepolis, begun under Darius I around 515 BC, carved "
    "processions of delegations from every land of the empire bring gifts to the king. Soon after 202 BC the scholar Shusun Tong, "
    "who had served the Qin court, organised the court ritual of Gaozu, the first Han emperor, and so carried the "
    "ceremonies of the Qin into the new dynasty. In Constantinople the order of processions, acclamations and "
    "audiences was written down in the Book of Ceremonies compiled under Constantine VII in the tenth century. Ritual of "
    "this kind turned the person of the ruler into an office that outlived him. Heralds began as officers of princely "
    "courts and their festivals, and knighthood was conferred in court ceremony.",
    '"We must not let in daylight upon magic." - Walter Bagehot',
    "Court Ceremonial brings the Office of Ceremonies and the Magnaura",
    'A golden throne on a stepped dais under a red canopy, two small gilded lions at its foot. Gold, crimson and '
    'marble white.')
TECHS[CR] = (
    'ADVISOR_RELIGION', 'FLAVOR_RELIGION:4;FLAVOR_CULTURE:4;FLAVOR_GROWTH:1', '',
    'William Shakespeare, Richard II (c. 1595), act III scene 2; wording as printed in Wikiquote "Richard II (play)"',
    "Coronation made a king different from every other man. In 751 Pepin the Short, who had set aside the last "
    "Merovingian king, was anointed with holy oil as king of the Franks, and in 754 Pope Stephen II anointed him again "
    "at Saint-Denis. On Christmas Day 800 Pope Leo III crowned Charlemagne emperor in Saint Peter's in Rome. Anointing, "
    "crown, sword and sceptre, oath and acclamation became a liturgy, written down in orders of service that were "
    "copied from one kingdom to the next. From the eleventh century the kings of France and of England were believed "
    "to heal the disease called scrofula by their touch. Edward I had a chair made in 1300 and 1301 to hold the Stone of "
    "Scone, taken from the Scots, and English monarchs have been crowned in it at Westminster ever since. The oath "
    "also bound the king: in 1308 Edward II swore to keep the laws that the community of the realm should choose, a "
    "promise later parliaments remembered, while the sacred anointing became the ground of the doctrine of divine right.",
    '"Not all the water in the rough rude sea / Can wash the balm from an anointed king." - William Shakespeare',
    "Coronation Rites bring the Chapel Royal, Reims Cathedral and the Yeomen of the Guard",
    'A jewelled gold crown resting on a red cushion beside a small golden oil flask. Gold, ruby red and ivory.')
TECHS[OK] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_MILITARY:3;FLAVOR_GROWTH:1', '',
    'Motto of the Order of the Garter (founded c. 1348)',
    "Around 1348 Edward III of England founded the Order of the Garter, a brotherhood of the king and twenty-five "
    "knights under the patronage of Saint George, with its own chapel at Windsor, robes, feast day and motto. Princes "
    "everywhere followed: Philip the Good of Burgundy founded the Order of the Golden Fleece at Bruges in 1430, and "
    "Louis XI of France the Order of Saint Michael in 1469. Membership was limited, granted by the ruler alone and "
    "lost for treason or cowardice, and so the greatest nobles competed for a place that tied them to the prince. "
    "Heralds kept the records and arms of the orders and proclaimed their members. Later monarchs widened the idea "
    "into orders of merit: Frederick II of Prussia founded the Pour le Merite in 1740, which became the highest "
    "award for Prussian officers, and on 19 May 1802 Napoleon Bonaparte created the Legion of Honour, open to "
    "soldiers and civilians of any birth. Decorations for service helped to make the professional officer corps, and "
    "national orders became symbols of the state itself.",
    '"Honi soit qui mal y pense." - Motto of the Order of the Garter',
    "Orders of Knighthood bring the Heralds' College and St George's Chapel",
    'A blue garter ribbon with a gold buckle wound around a small enamelled cross of Saint George. Royal blue, gold '
    'and red on white.')
TECHS[CS] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:2;FLAVOR_GROWTH:1', '',
    'Jean de La Bruyere, Les Caracteres (1688), "Of the Court" 2, trans. Henri Van Laun, The "Characters" of Jean de '
    'La Bruyere (1885); read in the archive.org scan (charactersofjean00labriala)',
    "In May 1682 Louis XIV moved his court and government for good to Versailles, a hunting lodge his father had built "
    "and he had enlarged into the largest palace in Europe. Thousands of nobles followed, because favour, office and "
    "pension now depended on being seen by the king. Every hour of the royal day, from the rising in the morning to "
    "the going to bed at night, was a ceremony with places assigned by rank, and a courtier's fortune could turn on "
    "the right to hand the king his shirt. The sociologist Norbert Elias later described this court society as a "
    "machine that tamed a warrior nobility into rivals for prestige. Other princes copied it: Peter the Great founded "
    "Saint Petersburg in 1703 as a capital looking to the west, and the margrave of Baden laid out Karlsruhe from 1715 "
    "with its streets radiating from the palace tower. The luxury of the courts fed royal manufactories, a pillar of "
    "Colbert's mercantilism, and the royal collections later became the first great public museums, the Louvre "
    "opening in 1793.",
    '"A perfect courtier can command his gestures, his eyes, and his countenance; he is profound and impenetrable." '
    '- Jean de La Bruyere',
    "Court Society brings the Noble Academy, the Crown Jewels and the Musketeers of the Guard",
    'A tall gilded mirror in a carved frame reflecting a crystal chandelier. Gold, mirror silver and pale blue.')
TECHS[NS] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GROWTH:3;FLAVOR_MILITARY:1', '',
    'Constitution of the French Republic (4 October 1958), Article 2, official English translation of the Conseil '
    'constitutionnel (conseil-constitutionnel.fr, read 2026-11-28)',
    "In the age of revolutions the symbols of the dynasty passed to the nation. God Save the King was sung in London "
    "theatres in 1745, when a Jacobite army was marching south, and became an anthem that every subject could sing. "
    "Revolutionary France adopted the blue, white and red tricolour as its national flag in 1794 and declared the "
    "Marseillaise, written by Rouget de Lisle at Strasbourg in 1792, a national song in 1795. In 1814 Francis Scott "
    "Key wrote the Star-Spangled Banner after watching the bombardment of Fort McHenry, and in 1880 the French "
    "Republic made the fourteenth of July its national day. Schools raised flags, towns put up monuments, and new "
    "nations such as Italy and Germany had to find much of their symbolism at once. Ernest Renan told a Paris audience "
    "in 1882 that a nation is a soul, a shared memory and a daily choice to live together. At the London Olympic "
    "Games of 1908 the teams marched into the stadium behind their flags, and the propaganda of the twentieth-century "
    "states was built on the same symbols.",
    '"The national emblem shall be the blue, white and red tricolour flag. The national anthem shall be La '
    'Marseillaise." - '
    'Constitution of France, Article 2',
    "National Symbols bring the Hall of Flags and the Altar of the Fatherland",
    'A tricolour flag on a tall pole, waving above a laurel wreath. Blue, white, red and laurel green.')
TECHS[SD] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GROWTH:3;FLAVOR_GOLD:1', '',
    'International Covenant on Civil and Political Rights (adopted 16 December 1966), Article 1(1); UN Treaty '
    'Series vol. 999 (read 2026-11-28)',
    "In 1918 Woodrow Wilson declared that peoples might now be governed only by their own consent, and after the "
    "First World War new states appeared on the map of Europe, from Poland to the Baltic, though not in the colonies "
    "of the victors. The Charter of the United Nations, signed at San Francisco on 26 June 1945, named the "
    "self-determination of peoples among the purposes of the organisation. India and Pakistan, Indonesia and many "
    "others won their independence, and on 14 December 1960 the General Assembly declared that all peoples have the "
    "right to freedom from colonial rule; in that year alone seventeen African states became independent, each "
    "raising its flag at the United Nations. Both covenants on human rights of 1966 open with the same article on "
    "this right. New nations needed constitutions, assemblies, anthems and squares for their celebrations, and the "
    "minorities within the new borders raised questions of their own. When Palau became "
    "independent in 1994, the Trusteeship Council, which had guided territories toward statehood, suspended its work.",
    '"All peoples have the right of self-determination." - International Covenant on Civil and Political Rights',
    "Self-Determination brings Independence Square",
    'A new flag being raised up a white pole by two hands holding the rope, against a bright sky. Green, gold, red '
    'and sky blue.')
TECHS[DS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:3;FLAVOR_CULTURE:3;FLAVOR_SCIENCE:2', '',
    'Constitution of Tuvalu (2023), section 2(1)',
    "Estonia, independent again since 1991, built its state on networks: from 2001 its registries exchanged data "
    "through a secure layer called X-Road, so that a citizen gave the state each fact only once, and in December 2014 "
    "it began to offer e-residency, a digital identity for people who live elsewhere. To survive an attack or an "
    "occupation it agreed with Luxembourg in 2017 to keep copies of its most important registries in a data embassy "
    "there, a server room with the immunity of a diplomatic mission. In 2022 the foreign minister of Tuvalu, a "
    "nation of low coral atolls threatened by the rising sea, told the climate conference that it would become the "
    "first digital nation, recording its islands, history and culture so that the state could continue even if the "
    "land were lost; its constitution of 2023 declares that the State of Tuvalu shall remain in perpetuity. "
    "Citizenship detached from territory serves communities whose members live in many places at once, and a "
    "nation kept as data must also be archived for the long term.",
    '"The State of Tuvalu ... shall remain in perpetuity in the future, notwithstanding the impacts of climate '
    'change ..." - Constitution of Tuvalu',
    "Digital Statehood brings the State Data Exchange and the Digital Citizenship Office for space cities",
    'A small island outline made of glowing grid lines floating above dark water, a flag pin on it. Cyan, deep blue '
    'and white.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Court Ceremonial (Classical)
B(key='HZ_OFFICE_OF_CEREMONIES', kind='REG', name='Office of Ceremonies', tech=CC, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 2))],
  props=[], flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+1 happy, +1 gold, +2 culture',
  pedia="Every court of any size kept officials whose only work was ritual. Under the Han dynasty the Minister of "
        "Ceremonies, one of the nine high ministers, was responsible for the state sacrifices, the music and the rites "
        "of the court, and later Chinese dynasties kept a Ministry of Rites among the six ministries of government. In "
        "Constantinople a master of ceremonies stood beside the emperor at every reception and told each dignitary "
        "where to stand, when to bow and when to speak, and lists of precedence of the Byzantine court survive. An "
        "office of ceremonies kept the calendar of feasts and audiences, the rules of rank, the costumes and insignia, "
        "and the books in which earlier ceremonies were described so that each could be repeated exactly. Its staff "
        "turned every visit of a governor or an envoy into a performance of order.",
  strategy="Ritual and precedence make the city calmer and add culture and a little gold. The Magnaura needs this office "
           "in its city, and two of them are needed for the Crown Jewels.",
  icon='A tall carved staff of office with a gilded knob lying across an open book of ceremonies. Gold, dark wood and '
       'parchment.',
  splash=None)

B(key='HZ_MAGNAURA', kind='WW', name='Magnaura', tech=CC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_OFFICE_OF_CEREMONIES']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(4, 0, 6))] + culture_doubling(1) +
      [('iGreatPeopleRateModifier', 20)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 6), ('GOLD', 2)], nuke=True,
  summary='+2 happy, +4 gold, +6 culture (doubles), +20 percent Great People rate, Great Statesman points, tourism 4; '
          'needs pop 5 and an Office of Ceremonies',
  pedia="The Magnaura was a great hall of the imperial palace of Constantinople, beside the square of the Augusteum, "
        "where the emperors received foreign envoys. Its fame came from the throne that stood in it: gilded lions lay "
        "beside the seat, and before it stood a tree of gilded bronze with mechanical birds on its branches. Liudprand, "
        "later bishop of Cremona, came there in 949 as the envoy of Berengar of Ivrea and wrote that as he bowed the "
        "birds sang, the lions struck the ground with their tails and roared, and when he raised his head the emperor "
        "sat high up near the ceiling in other robes; he could only guess that a machine like a wine press had lifted "
        "him. In the ninth century the hall also housed the school of higher learning where Leo the Mathematician "
        "taught.",
  strategy="The throne hall that awed every envoy brings lasting culture, gold and statesmen. It needs an Office of "
           "Ceremonies.",
  icon='A golden throne raised on a tall column between two roaring gilded lions, a golden tree with birds beside it. '
       'Gold, purple and porphyry red.',
  splash='Constantinople in 949: in a long hall of marble columns and gold mosaics, a foreign envoy in a travelling '
         'cloak bows low before a golden throne flanked by roaring gilded lions, while a bronze tree full of golden '
         'birds glitters and the robed emperor sits raised high above the floor. Lamplight; gold, purple and porphyry.')

# ------------------------------------------------------------------ Coronation Rites (Medieval)
B(key='HZ_CHAPEL_ROYAL', kind='REG', name='Chapel Royal', tech=CR, adv='ADVISOR_RELIGION',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3))],
  gp=('UNIT_ARTIST', 1), props=[], flav=[('CULTURE', 4), ('RELIGION', 2)],
  summary='+1 happy, +3 culture, Great Artist points',
  pedia="A chapel royal was less a building than a body of clergy, singers and organists who served the monarch and held "
        "the services of the royal household wherever the court was. The English Chapel Royal goes back to the medieval "
        "kings and became the leading choir of the country under the Tudors: Thomas Tallis and William Byrd were among "
        "its gentlemen, and Henry Purcell was one of its organists in the seventeenth century. At coronations its "
        "singers joined those of Westminster Abbey, and George Frideric Handel wrote four anthems for the coronation "
        "of George II in 1727, among them Zadok the Priest, which has been sung at every coronation since. Many courts "
        "kept such chapels, from the papal choir in Rome to the court chapels of the German princes, and their "
        "musicians made court music a school of composers.",
  strategy="The court's own singers bring culture, a little contentment and Great Artists. Reims Cathedral needs a "
           "Chapel Royal in its city, and two of them are needed for the Crown Jewels.",
  icon='Three choirboys in red and white robes singing from one open book before a small organ. Scarlet, white and '
       'gold.',
  splash=None)

B(key='HZ_REIMS_CATHEDRAL', kind='WW', name='Reims Cathedral', tech=CR, adv='ADVISOR_RELIGION',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CHAPEL_ROYAL']))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(2, 0, 8))] + culture_doubling(1),
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 6), ('RELIGION', 4)], nuke=True,
  summary='+3 happy, +2 gold, +8 culture (doubles), Great Prophet points, tourism 5; needs pop 6 and a Chapel Royal',
  pedia="Tradition holds that Bishop Remigius baptised Clovis, king of the Franks, at Reims around the year 500, and "
        "that a dove brought the holy oil for it from heaven in a small flask, the Holy Ampulla. With that oil the "
        "kings of France were anointed, and from the eleventh century almost all of them were crowned at Reims. After a "
        "fire in 1210 the present Gothic cathedral was begun in 1211, and its portals carry more than two thousand "
        "statues, among them the smiling angel. On 17 July 1429, with Joan of Arc standing by with her banner, Charles "
        "VII was crowned there, and the last coronation was that of Charles X in 1825. German shells set the cathedral "
        "on fire in September 1914; it was restored over the following decades, and in 1962 Charles de Gaulle and "
        "Konrad Adenauer attended a mass of reconciliation in it.",
  strategy="The coronation church of the French kings brings lasting culture, contentment and Great Prophets. It needs "
           "a Chapel Royal.",
  icon='The twin-towered Gothic west front of a cathedral with a great rose window, in pale golden stone. Pale gold, '
       'blue glass and grey.',
  splash='Reims, 17 July 1429: inside a soaring Gothic cathedral lit by blue and red stained glass, a young king kneels '
         'before the archbishop at the altar as the crown is lowered onto his head, while a young woman in armour holds '
         'a white banner beside him and nobles crowd the nave. Candlelight, deep blue, red and gold.')

# ------------------------------------------------------------------ Orders of Knighthood (Medieval)
B(key='HZ_HERALDS_COLLEGE', kind='REG', name="Heralds' College", tech=OK, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 1, 2)), ('iGreatGeneralRateModifier', 10)],
  props=[], flav=[('CULTURE', 3), ('GOLD', 2), ('MILITARY', 2)],
  summary='+2 gold, +1 culture, +2 espionage, +10 percent Great General rate',
  pedia="Heralds began as criers and messengers at tournaments and in war, where they could pass between the armies "
        "unharmed, carry challenges and count the dead after a battle. Because they had to know every knight by his "
        "coat of arms, they became the experts on heraldry, and kings gave them authority over it. In England the "
        "officers of arms were made a college by a charter of Richard III in 1484, and Garter King of Arms, an office "
        "created in 1415, became the chief herald and the officer of the Order of the Garter. A heralds' college "
        "recorded and granted arms, kept pedigrees, settled disputes of precedence and arranged the great state "
        "ceremonies, from coronations and the installation of knights to royal funerals. Its registers made it one of "
        "the first archives of a nation's families.",
  strategy="Officers of arms earn fees, watch over noble families and record the deeds of commanders. Saint George's "
           "Chapel needs a Heralds' College in its city.",
  icon='A heraldic shield quartered in red and blue with gold lions, a herald\'s trumpet with a hanging banner '
       'behind it. Red, blue and gold.',
  splash=None)

B(key='HZ_ST_GEORGES_CHAPEL', kind='WW', name="St George's Chapel", tech=OK, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HERALDS_COLLEGE']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(3, 0, 6))] + culture_doubling(1) +
      [('iExperience', 2), ('iGreatGeneralRateModifier', 25)],
  gp=('UNIT_GREAT_GENERAL', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('MILITARY', 3)], nuke=True,
  summary='+2 happy, +3 gold, +6 culture (doubles), +2 experience, +25 percent Great General rate, Great General points, '
          'tourism 4; needs pop 6 and a Heralds\' College',
  pedia="Edward III founded the Order of the Garter at Windsor Castle and gave it the chapel of Saint George there as "
        "its spiritual home. In 1475 Edward IV began a far grander chapel, built under the master mason Henry Janyns in "
        "the Perpendicular Gothic style; it was completed under Henry VIII in 1528. The carved oak stalls of the choir "
        "belong to the knights of the order, and above each hang the knight's banner, helm, crest and sword, while "
        "small enamelled plates on the stalls record knights back to the fourteenth century. Each June the knights walk "
        "in procession in their blue velvet robes to a service in the chapel. Many English and British monarchs are "
        "buried in it, among them Henry VIII and Charles I, and it remains a royal peculiar, answerable to the "
        "sovereign alone.",
  strategy="The chapel of the Garter brings lasting culture and makes its city a school of famous captains. It needs a "
           "Heralds' College.",
  icon='A long Perpendicular Gothic chapel with tall traceried windows and pinnacles, small banners above its roof. '
       'Pale stone, blue and red.',
  splash='Windsor in June: inside a tall Gothic choir with a stone fan vault, knights in long blue velvet robes and '
         'plumed hats walk in procession between carved oak stalls, above which hang rows of bright heraldic banners, '
         'helms and swords. Soft daylight through stained glass; blue, gold, red and pale stone.')

# ------------------------------------------------------------------ Court Society (Renaissance)
B(key='HZ_NOBLE_ACADEMY', kind='REG', name='Noble Academy', tech=CS, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 3, 2, 1))],
  props=[('EDUCATION', 6)], flav=[('CULTURE', 3), ('SCIENCE', 2)],
  summary='+3 research, +2 culture, +1 espionage, education 6',
  pedia="The court wanted nobles who could ride, fence, dance, speak foreign languages and talk well, and the old "
        "universities did not teach that. Baldassare Castiglione had described the perfect courtier in a book of 1528 "
        "read all over Europe, and from the end of the sixteenth century special academies trained young nobles in his "
        "arts. Riding schools taught the horse; the knightly academies that German princes founded in the seventeenth "
        "century, the Ritterakademien, taught the whole man: modern languages, law, history, heraldry, genealogy and "
        "fortification beside riding, fencing and dancing. Such schools "
        "prepared their pupils for the life of the court, for diplomacy and for command, and they spread a single "
        "style of behaviour among the nobility of a whole continent.",
  strategy="Schooling young nobles for court and diplomacy adds research, culture and a little espionage.",
  icon='A riding master\'s whip and a pair of fencing foils crossed over an open book, a plumed hat beside them. '
       'Leather brown, steel and crimson.',
  splash=None)

B(key='HZ_CAPSTONE_CROWN', kind='NW', name='Crown Jewels', tech=CS, adv='ADVISOR_CULTURE', capstone='CROWN',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_OFFICE_OF_CEREMONIES', 2), ('BUILDING_HZ_CHAPEL_ROYAL', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t1: trimmed to the capstone rule exactly - 34.9 -> 7.2 against 1.5 x 1160 x 4.07 / 1000 = 7.1
  # integration r11 (DECISIONS_R11 23): investment = own 1160 + 2 x 280 + 2 x 380 = 2480; target 1.5 x 2480 x 4.07 /
  # 1000 = 15.1; both strengthening lines +1 -> +2 culture, tourism 4: value 15.1
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_OFFICE_OF_CEREMONIES', (0, 0, 2)),
                                               ('BUILDING_HZ_CHAPEL_ROYAL', (0, 0, 2))]))],
  props=[('TOURISM', 4)], flav=[('CULTURE', 6), ('GOLD', 3)], nuke=False,
  summary='capstone: every Office of Ceremonies and every Chapel Royal +2 culture; tourism 4; Tradition of the Crown for units '
          'trained here; needs 2 Offices of Ceremonies and 2 Chapels Royal',
  pedia="After the execution of Charles I in 1649 Parliament ordered the English regalia to be broken up and the gold "
        "melted down, and of the medieval coronation treasures little more than the anointing spoon survived. For the "
        "coronation of Charles II in April 1661 a new set was made, with Saint Edward's Crown, orbs, sceptres and "
        "swords, and it has been used at coronations ever since. The jewels were kept in the Tower of London and shown "
        "to visitors for a fee, and in 1671 Colonel Thomas Blood nearly carried them off after overpowering their "
        "keeper. Other monarchies kept their regalia as treasures of the state: the Holy Crown of Hungary, the Iron "
        "Crown of Lombardy, the crown jewels of Denmark at Rosenborg. Shown in a jewel house, the regalia became the "
        "visible property of the nation rather than the private wealth of a king.",
  strategy="The capstone of the Crown strengthens every Office of Ceremonies and Chapel Royal you own and gives units "
           "trained in its city the Tradition of the Crown. It needs two of each in your empire.",
  icon='A jewelled gold crown with a purple cap beside a golden orb and a sceptre on dark velvet. Gold, purple and '
       'gem colours.',
  splash='London in the 1660s: in a vaulted stone chamber of the Tower, behind an iron grille, a keeper holds up a '
         'candle to show a jewelled crown, a golden orb and sceptres on a velvet-covered table to visitors in wide '
         'hats and lace collars. Candlelight on gold; deep purple, red and grey stone.')

# ------------------------------------------------------------------ National Symbols (Industrial)
B(key='HZ_HALL_OF_FLAGS', kind='REG', name='Hall of Flags', tech=NS, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3)), ('iWarWearinessModifier', -10)],
  props=[], flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+1 happy, +3 culture, -10 percent war weariness',
  pedia="Once the flag belonged to the nation, every town needed a place to keep and honour it. Regiments laid up "
        "their old colours in churches and town halls, schools raised the national flag in the morning, and town "
        "halls set aside rooms where flags, the national arms, portraits and rolls of honour hung together. In France "
        "a bust of Marianne, the figure of the Republic, came to stand in the council chamber of the town halls. "
        "Societies of veterans, gymnasts and singers marched behind their own banners on the national day, and the "
        "anthem was taught to every child. A hall of flags was the room where a community saw itself as part of the "
        "nation and remembered those of its people who had died for it.",
  strategy="The flags and rolls of honour of the city add culture and help its people bear a long war. The Altar of the "
           "Fatherland needs a Hall of Flags in its city.",
  icon='A row of three upright flags in brass stands before a panelled wall with a laurel wreath. Red, white, blue and '
       'brass.',
  splash=None)

B(key='HZ_ALTAR_OF_THE_FATHERLAND', kind='WW', name='Altar of the Fatherland', tech=NS, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HALL_OF_FLAGS']))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 10))] + culture_doubling(1) +
      [('iWarWearinessModifier', -20), ('iGlobalExperience', 1)],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 6), ('MILITARY', 2)], nuke=True,
  summary='+3 happy, +10 culture (doubles), -20 percent war weariness, +1 experience in every city, Great Artist '
          'points, tourism 6; needs pop 10 and a Hall of Flags',
  pedia="When Victor Emmanuel II, the first king of united Italy, died in 1878, the new state decided to honour him with "
        "a national monument in Rome. After two competitions the design of the young architect Giuseppe Sacconi was "
        "chosen, and work began in 1885 on the slope of the Capitoline Hill, in white marble from Botticino. The "
        "monument was inaugurated in 1911 for the fiftieth anniversary of Italian unity and finished only in 1935. It "
        "was meant as a forum of the nation: stairways and terraces rise to a great colonnade, with a gilded bronze "
        "statue of the king on horseback and, at its heart, the Altar of the Fatherland with the goddess Roma. On 4 "
        "November 1921 the Unknown Soldier, chosen from the dead of the First World War, was buried beneath the altar, "
        "and the monument became the stage of Italy's national ceremonies.",
  strategy="The altar of a whole nation brings lasting culture, steadies its people in war and gives every new unit a "
           "little experience. It needs a Hall of Flags.",
  icon='A vast white marble monument with a long curved colonnade and a gilded equestrian statue in front. White '
       'marble, gold and blue sky.',
  splash='Rome, 4 November 1921: before a vast white marble monument with a curved colonnade and a gilded bronze '
         'horseman, soldiers in grey-green uniforms carry a flag-draped coffin up the broad stairway toward an altar, '
         'while crowds with flags fill the square below. Bright autumn light; white, gold, green, white and red.')

# ------------------------------------------------------------------ Self-Determination (Atomic)
B(key='HZ_INDEPENDENCE_SQUARE', kind='REG', name='Independence Square', tech=SD, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(1, 0, 4))],
  props=[('TOURISM', 3)], flav=[('CULTURE', 4), ('GROWTH', 3)],
  summary='+2 happy, +1 gold, +4 culture, tourism 3',
  pedia="Almost every state that won its independence in the twentieth century laid out or renamed a great square for "
        "the celebration. In Accra Kwame Nkrumah had Black Star Square built beside the sea, with arches and a gate "
        "crowned by the black star of Ghana, and it was opened in 1961. The central field of Jakarta became Merdeka "
        "Square, freedom square, with the National Monument rising in its middle, and in Kyiv the main square was "
        "renamed Independence Square in 1991. On such squares the new flag was raised and the anthem played, the army "
        "and the schools marched past on independence day, and in times of crisis the people gathered to defend or to "
        "demand their rights. The square gave a young nation a stage on which it could see itself.",
  strategy="A square for the nation's festivals adds culture, contentment and visitors.",
  icon='A wide open square with a tall monumental arch at one end, small flags along its sides. White stone, green, '
       'gold and red.',
  splash=None)

# ------------------------------------------------------------------ Digital Statehood (Nanotech; orbital)
B(key='HZ_STATE_DATA_EXCHANGE', kind='REG', name='State Data Exchange', tech=DS, adv='ADVISOR_ECONOMY', cats=SPACE,
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(10, 12, 0, 8))],   # review: Transhuman price
  props=[], flav=[('GOLD', 3), ('SCIENCE', 2), ('ESPIONAGE', 2)],
  summary='space: +4 production, +10 gold, +12 research, +8 espionage',
  pedia="A habitat that governs itself keeps its registries of residents, property, companies and laws as data, and it "
        "must share them with other habitats and with the states of Earth without giving them away. The state data "
        "exchange is the secure layer through which every office asks another for a fact instead of asking the citizen "
        "again, on the model of Estonia's X-Road of 2001. Every request is signed and logged, so that residents can see "
        "who has read their records, and copies of the registries are kept on other worlds, so that the state would "
        "survive the loss of its own hull.",
  strategy="Registries that talk to each other add gold, research and espionage to a space city. The Digital "
           "Citizenship Office needs it in the city.",
  icon='Glowing data lines linking four small seal-stamped document icons around a central ring, on black. Cyan, gold '
       'and white.',
  splash=None)

B(key='HZ_DIGITAL_CITIZENSHIP_OFFICE', kind='REG', name='Digital Citizenship Office', tech=DS, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_STATE_DATA_EXCHANGE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(14, 0, 8)),   # review: Transhuman price
       ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 2)]))],
  props=[], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='space: +14 gold, +8 culture, +1 happy, 2 Merchant slots; needs a State Data Exchange',
  pedia="Citizenship in the outer system no longer means living in one place. People born in one habitat work in "
        "another, trade with a third and vote by network in the one whose citizens they are. A digital citizenship "
        "office issues the identities that let them sign contracts, found companies, pay taxes and take part in public "
        "life from anywhere, on the model of the e-residency that Estonia began to offer in 2014. It draws traders and "
        "investors to the habitat, and its rolls hold a second population, larger than the one that breathes its air.",
  strategy="Citizens who live elsewhere bring gold, culture and room for merchants. It needs a State Data Exchange.",
  icon='A glowing passport card with a small habitat ring emblem floating above an open hand. Cyan, white and gold on '
       'black.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); costs between the live line neighbours
UNIT_SPEC = [
    dict(type='UNIT_HZ_YEOMEN_OF_THE_GUARD', name='Yeomen of the Guard', clone='UNIT_EARLY_IMP_GUARD', tech=CR,
         and_techs=[], art='ART_DEF_UNIT_EARLY_IMP_GUARD', upgrades=['UNIT_REN_IMP_GUARD'], obsolete='TECH_FLINTLOCK',
         set=dict(iCost=460, iCombat=22),
         neighbours='Early Imperial Guard x47 (387 hammers, strength 18) -> Renaissance Imperial Guard x61 (568, 30)',
         pedia="Henry Tudor won the crown on the battlefield of Bosworth in August 1485 and formed a bodyguard of "
               "yeomen, men of good standing but not of noble birth, to protect his person. Fifty of them escorted him "
               "to his coronation that autumn, and the Yeomen of the Guard have attended the coronations of the "
               "monarchs ever since. Armed at first as archers and later with partisans, they guarded the royal "
               "chambers, marched beside the king on campaign and, since the Gunpowder Plot of 1605, search the "
               "cellars of Westminster before the state opening of Parliament. Their scarlet Tudor uniform, with the "
               "crown and rose on the breast, has changed little in five centuries, and they are the oldest British "
               "military corps still in existence, a guard of the royal household rather than a regiment of the "
               "army.",
         help="The bodyguard of a crowned king: stronger than the early imperial guard. One per player; it needs the "
              "Palace and iron wares, and upgrades to the Renaissance imperial guard.",
         brief='A Tudor guardsman in a scarlet tunic with gold trim and a crown-and-rose badge, a flat black hat and a '
               'tall partisan. Scarlet, gold and black.'),
    dict(type='UNIT_HZ_MUSKETEERS_OF_THE_GUARD', name='Musketeers of the Guard', clone='UNIT_REN_IMP_GUARD', tech=CS,
         and_techs=['TECH_FLINTLOCK'], art='ART_DEF_UNIT_REN_IMP_GUARD', upgrades=['UNIT_MODERN_IMP_GUARD'],
         obsolete='TECH_AUTOMATIC_WEAPONS',
         set=dict(iCost=640, iCombat=34),
         neighbours='Renaissance Imperial Guard x61 (568 hammers, strength 30) -> Palace Guard (UC, x77, 900, 42; not '
                    'named) -> Modern Imperial Guard x87 (1237, 60)',
         pedia="In 1622 Louis XIII armed a company of his mounted guards with muskets, and these Musketeers of the Guard "
               "fought both on horseback and on foot, guarded the king when he travelled and went with him on campaign. "
               "Young nobles served in their ranks as a school of the army before they bought a commission. Charles de "
               "Batz de Castelmore, sieur d'Artagnan, led the company as its captain-lieutenant under Louis XIV and was "
               "killed at the siege of Maastricht in 1673. A second company was added under Louis XIV, and the two "
               "were known as the grey and the black musketeers from the colours of their horses. Part of the military "
               "household of the king, they were admired for their courage and resented for their privileges, and on "
               "1 January 1776 Louis XVI disbanded them to save money.",
         help="The king's household musketeers, who ride and fight on foot: stronger than the Renaissance imperial "
              "guard. One per player; it needs the Palace, Flintlock and sulphur, and upgrades to the modern imperial "
              "guard.",
         brief='A seventeenth-century French guardsman in a blue tabard with a white cross, a broad plumed hat, a musket '
               'on his shoulder and a rapier at his side. Royal blue, white, silver and black.'),
]

# ---------------------------------------------------------------- re-home proposals (none: see notes_RC.md section 5)
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_STATESMAN', 'Shusun Tong', 'Han court ritualist, fl. c. 200 BC; staged the court ritual of Emperor Gaozu'),
    ('UNIT_GREAT_STATESMAN', 'Constantine VII Porphyrogennetos', 'Byzantine emperor, 905-959; the Book of Ceremonies'),
    ('UNIT_GREAT_STATESMAN', 'Liudprand of Cremona', 'Lombard historian and envoy, c. 920-972; described the Magnaura throne (949)'),
    ('UNIT_PROPHET', 'Hincmar of Reims', 'archbishop of Reims 845-882; wrote coronation orders, crowned Charles the Bald (869)'),
    ('UNIT_ARTIST', 'Thomas Tallis', 'English composer, c. 1505-1585; gentleman of the Chapel Royal'),
    ('UNIT_ARTIST', 'Henry Purcell', 'English composer, 1659-1695; organist of the Chapel Royal, coronation anthems'),
    ('UNIT_ARTIST', 'Baldassare Castiglione', 'Italian courtier and writer, 1478-1529; The Book of the Courtier (1528)'),
    ('UNIT_ARTIST', 'Claude Joseph Rouget de Lisle', 'French officer and composer, 1760-1836; the Marseillaise (1792)'),
    ('UNIT_GREAT_ENGINEER', 'Giuseppe Sacconi', 'Italian architect, 1854-1905; designer of the Vittoriano'),
    ('UNIT_GREAT_STATESMAN', 'Giuseppe Mazzini', 'Italian patriot and writer, 1805-1872; Young Italy, the nation as a duty'),
    ('UNIT_SCIENTIST', 'Ernest Renan', 'French historian and philologist, 1823-1892; What is a Nation? (1882)'),
]

HINTS = [
    "The Crown Jewels, the capstone of the Crown, need two Offices of Ceremonies and two Chapels Royal in your empire, "
    "and then make every one of them earn more culture.",
    "Each World Wonder of the Crown needs one of its ordinary buildings in the city: the Magnaura an Office of "
    "Ceremonies, Reims Cathedral a Chapel Royal, St George's Chapel a Heralds' College, the Altar of the Fatherland "
    "a Hall of Flags.",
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
    return list(ORDER)


def strategy_text(t):
    names = leads_to(t)
    if not names:
        return TECHS[t][6] + '.'
    lst = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]
    return TECHS[t][6] + '.'   # review r11-rev-t1: no "it leads to <technology>" (REVIEW_BRIEF 5)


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
        print('NOTE: the round-11 plan holds RC rows but not yet these (placing in progress, or dropped - then move their content): %s' % dropped)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RC (round 11 "Grandeur", thread "the Crown"): courts, dynasties, nations and their symbols - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_rc.py -->'
           % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RC, 'Modules', 'Horizons', 'Horizons_RC_CIV4BuildingInfos.xml'), '\n'.join(xml))

    units, arts, diffs = build_units()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RC: two units of the Crown. Every unit is a copy of a live unit of the '
           'same role with a short list of edits (staging/RC/notes_RC.md) and reuses a live model; generated by '
           '_work/gen_rc.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RC, 'Modules', 'Horizons', 'Horizons_RC_CIV4UnitInfos.xml'), '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RC: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RC, 'Modules', 'Horizons', 'Horizons_RC_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    dl = []
    for u, d in zip(UNIT_SPEC, diffs):
        dl.append('%s (clone %s):' % (u['type'], u['clone']))
        dl += d
    write(os.path.join(HERE, 'diff_RC.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RC_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RC, 'techs_RC.tsv'), '\n'.join(rows) + '\n')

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
    write(os.path.join(RC, 'art_RC.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RC, 'rehome_RC.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RC, 'gp_names_RC.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RC, 'hints_RC.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']), str(u['set']['iCost']),
                                str(cc), 'MAPCATEGORY_EARTH', u['neighbours'])))
    write(os.path.join(HERE, 'items_RC.tsv'), '\n'.join(items) + '\n')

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
