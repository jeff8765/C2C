# -*- coding: ascii -*-
"""Generator for Horizons batch RJ (round 11 "Grandeur"): the thread "the Jewel" - luxury crafts.

    python gen_rj.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RJ_CIV4BuildingInfos.xml       8 ordinary buildings (2 orbital), 4 World Wonders, 1 capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_RJ_CIV4GameText.xml   buildings and the four texts of the 7 technologies
  techs_RJ.tsv, art_RJ.tsv, rehome_RJ.tsv, gp_names_RJ.tsv, hints_RJ.json, _work\\items_RJ.tsv (summary for verify_rj.py)
No units (notes_RJ.md section 3). Edit here and re-run; never hand-edit the generated files. notes_RJ.md is written by
hand. Pattern: round 11 batch RC (gen_rc.py; buildings and texts code taken over), plus a sort of every building's tags
into the order of the live schema (C2C_CIV4BuildingsSchema.xml) because this batch uses tags RC did not.

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RJ) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed.
"""
import io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RJ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RJ))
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
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
USE_TRADITION = True          # the capstone's free promotion (batch NA has staged PROMOTION_HZ_TRADITION_JEWEL)


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == 'RJ')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == 'RJ')
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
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


# ------------------------------------------------------------------ XML value helpers (CL / RC pattern)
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


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def bonus_happy(pairs):                       # +n happiness in the city for each listed resource it has
    return ('raw', [('BonusHappinessChange', [('BonusType', 'BONUS_' + b), ('iHappinessChange', n)]) for b, n in pairs])


def bonus_gold(pairs):                        # hundredths of gold per listed resource (as the live Gemcutter / Jeweler)
    return ('raw', [('BonusCommercePercentChange', [('BonusType', 'BONUS_' + b),
                                                    ('CommercePercents', ('list', 'iCommercePercent', [n]))])
                    for b, n in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', 'BONUS_' + b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


GS, EN, GC, RM, SG, DS, MG = ('TECH_HZ_GOLDSMITHING', 'TECH_HZ_ENAMELLING', 'TECH_HZ_GEM_CUTTING',
                              'TECH_HZ_ROYAL_MANUFACTORIES', 'TECH_HZ_SYNTHETIC_GEMS', 'TECH_HZ_DIAMOND_SYNTHESIS',
                              'TECH_HZ_MICROGRAVITY_CRYSTAL_GROWTH')
ORDER = (GS, EN, GC, RM, SG, DS, MG)

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[GS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_CULTURE:3;FLAVOR_GROWTH:1', 'iHappiness:1',
    'Exodus 31:4, King James Version (1611)',
    "Gold lies in rivers and rocks as a soft metal that never tarnishes, and it was the first metal to be made into "
    "treasure: the graves of Varna on the Black Sea coast, from the fifth millennium BC, hold the oldest large hoard of "
    "worked gold yet found. Goldsmiths learned to cast it, to beat it into thin sheet and leaf, to draw it into wire for "
    "filigree, and to solder tiny grains onto a surface, the technique called granulation, which goes back some five thousand years to Sumer and was perfected by Etruscan workshops in the first millennium BC. To know what they "
    "were working they drew the metal across a dark touchstone and judged its purity by the colour of the streak. In Lydia, in the seventh century BC, lumps of electrum, the natural "
    "alloy of gold and silver, were first stamped as coins, and the refiners of Sardis later learned to part the two "
    "metals. The goldsmith served temple and palace alike, gilding statues and shrines and the glass of mosaics.",
    '"To devise cunning works, to work in gold, and in silver, and in brass." - Exodus 31:4',
    "Goldsmithing brings the Goldsmiths' Workshop and the Gold Refinery of Sardis, and a little contentment in every city",
    'A small golden cup with a band of fine granulation beside a goldsmith\'s hammer and a dark touchstone. Gold, '
    'black stone and warm brown.')
TECHS[EN] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:2;FLAVOR_RELIGION:2', '',
    'Abbot Suger of Saint-Denis, verses on the bronze doors of the abbey church (c. 1140), in his De administratione; '
    'translation after E. Panofsky (1946); wording verified by the review as printed in Wikipedia "Renaissance of the '
    '12th century" (read 2026-11-28)',
    "Enamel is glass ground to powder, laid on metal and fired until it melts and fuses to it. Goldsmiths of Cyprus "
    "were filling small gold cells with it more than three thousand years ago. In cloisonne the colours are held in cells "
    "built of thin gold strips soldered to a base; Byzantine workshops made it the art of icons, crosses and "
    "reliquaries, and in China it flourished at the Ming court in the Jingtai reign of the 1450s. In champleve the "
    "cells are dug out of a thick copper plate, a cheaper way that let the workshops of Limoges in the twelfth and "
    "thirteenth centuries send enamelled caskets, crosiers and book covers all over Europe. Early in the twelfth "
    "century a monk who called himself Theophilus wrote On Divers Arts, a handbook that taught painting, glass and "
    "metalwork, enamel among them, as one body of craft. Heraldry, born in the same century, still calls its colours "
    "enamels, and the enamelled plaque made for the tomb at Le Mans of Geoffrey Plantagenet, who died in 1151, is one "
    "of the earliest pictures of a coat of arms.",
    '"The dull mind rises to truth through that which is material." - Abbot Suger',
    "Enamelling brings the Enamellers' Workshop and the Pala d'Oro",
    'A small round enamel medallion with bright blue, green and white cells divided by thin gold lines. Gold, deep '
    'blue and turquoise.')
TECHS[GC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_CULTURE:2;FLAVOR_SCIENCE:2', '',
    'William Shakespeare, Measure for Measure (c. 1603), act II scene 1 (Angelo)',
    "For thousands of years hard stones were rounded, polished or carved, but rarely given flat facets. Late in the "
    "Middle Ages lapidaries learned to grind facets on a turning wheel charged with diamond powder in oil, for only "
    "diamond scratches diamond. The point cut merely polished the faces of the natural crystal; the table cut ground "
    "away its tip; the rose cut of the sixteenth century covered a flat-backed stone with triangular facets; and late "
    "in the seventeenth century the first brilliants were cut to send the light back out through the top of the stone. "
    "Bruges and then Antwerp became the cutting centres of Europe, fed with Indian diamonds from the mines of the "
    "Golconda region, which the French merchant Jean-Baptiste Tavernier visited on six voyages to the East between "
    "1630 and 1668. The skill served science as well as display: spectacle lenses were once ground from clear beryl, "
    "which may have given the German word Brille, and in 1704 a London patent described pierced rubies as bearings "
    "for watches.",
    '"The jewel that we find, we stoop and take\'t / Because we see it; but what we do not see / We tread upon, and '
    'never think of it." - William Shakespeare',
    "Gem Cutting brings the Lapidary Mill and the Peacock Throne",
    'A brilliant-cut diamond seen from the side, light breaking into small rainbows from its facets, above a turning '
    'iron wheel. White, steel grey and spectral colours.')
TECHS[RM] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3;FLAVOR_CULTURE:3', '',
    'Adam Smith, An Inquiry into the Nature and Causes of the Wealth of Nations (1776), book IV, chapter 8',
    "In the seventeenth century luxury drained gold out of France: tapestry came from Flanders, mirror glass from "
    "Venice, silk from Italy. Jean-Baptiste Colbert, minister of Louis XIV, set out to make it at home. In 1662 the "
    "crown bought the Gobelins workshops in Paris and made them a royal manufactory of furnishings for the palaces. Colbert also founded a royal manufactory of mirror glass that broke the Venetian monopoly, and its first great order lined the Hall of Mirrors at Versailles. Colbert granted manufactures privileges, loans and "
    "monopolies, sent inspectors to enforce their rules, and tried to stop skilled French workers from leaving. Other "
    "princes followed. Augustus the Strong of Saxony founded the porcelain manufactory of Meissen in 1710, the first "
    "in Europe to make hard-paste porcelain; Russia opened an imperial porcelain factory at Saint Petersburg in 1744, "
    "and the French manufactory of Vincennes moved to Sevres in 1756. Royal manufactories were showpieces of a policy "
    "which held that a state grows rich by selling more than it buys.",
    '"Consumption is the sole end and purpose of all production; and the interest of the producer ought to be '
    'attended to, only so far as it may be necessary for promoting that of the consumer." - Adam Smith',
    "Royal Manufactories bring the Pietre Dure Workshop, the Gobelins Manufactory and the Green Vault",
    'A tall gilded vase with a painted porcelain body on a marble stand, a crowned monogram on its side. White, gold '
    'and royal blue.')
TECHS[SG] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GOLD:3;FLAVOR_PRODUCTION:2', '',
    'Pliny the Elder, Natural History (c. 77), book 37, chapter 75, on counterfeit gems; translation of J. Bostock and '
    'H. T. Riley (1855); wording verified by the review at the Perseus Digital Library (read 2026-11-28)',
    "Chemists of the nineteenth century tried to make gems in the laboratory, and Edmond Fremy grew small crystals of ruby from molten alumina. Fremy's assistant Auguste Verneuil found a way to make them by the kilogram. In "
    "his flame-fusion method a fine powder of alumina with a little chromium oxide falls through a flame of oxygen and "
    "hydrogen and builds up below as a single crystal, a pear-shaped boule. He announced it in 1902 and described it "
    "fully in 1904; within a few years factories in France, Switzerland and Germany were making millions of carats of "
    "ruby a year, and of sapphire coloured with iron and titanium. They were true rubies and sapphires, and jewellers "
    "had to learn to tell them by curved growth lines and tiny bubbles. Their greatest use was hidden, as jewel "
    "bearings in watches and instruments. In 1916 Jan Czochralski found that a crystal could be pulled slowly from a "
    "melt; his method later grew the silicon of almost every chip, and in 1960 Theodore Maiman built the first laser "
    "around a rod of synthetic ruby.",
    '"Indeed, there is no kind of fraud practised, by which larger profits are made." - Pliny the Elder',
    "Synthetic Gems bring the Synthetic Ruby Works",
    'A pear-shaped red crystal boule standing upright on a small ceramic pedestal under a blue flame. Ruby red, '
    'blue and white.')
TECHS[DS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:4;FLAVOR_GOLD:2', '',
    'Jeremiah 17:1, King James Version (1611)',
    "In 1797 Smithson Tennant showed that diamond is pure carbon, and chemists set out to make it from charcoal and "
    "graphite. Claims of success, among them James Hannay's in Glasgow in 1879 and Henri Moissan's in Paris in 1893, could "
    "never be repeated. The obstacle is pressure: graphite turns to diamond only at tens of thousands of atmospheres and at "
    "temperatures far above a thousand degrees. In February 1953 a team of the Swedish electrical company ASEA in "
    "Stockholm made small diamonds in a high-pressure apparatus of its own design but kept the result to itself. On 16 December 1954 Tracy "
    "Hall, working at the General Electric research laboratory at Schenectady, "
    "made diamonds in a press of his own design, the belt, and the company announced the feat in February 1955. "
    "Diamond grit made this way soon outgrew the natural kind in saws, drill bits and grinding wheels. From the 1980s "
    "thin diamond films were also grown from a mixture of methane and hydrogen, and in the twenty-first century grown "
    "stones of gem quality came to be sold beside mined ones.",
    '"The sin of Judah is written with a pen of iron, and with the point of a diamond." - Jeremiah 17:1',
    "Diamond Synthesis brings the Diamond Press Works",
    'A heavy steel press anvil opened to show a small heap of glittering grey-yellow diamond grit. Steel grey, '
    'yellow and white sparkle.')
TECHS[MG] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', '',
    'Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space (1967), Article I',
    "On Earth a crystal growing from a melt or a solution is stirred by convection, warm fluid rising and cool fluid "
    "sinking, and the stirring leaves striations and defects in it, while heavier parts settle and the walls of the "
    "container press on it. In free fall convection almost vanishes. The crews of Skylab, the American space station of 1973 and 1974, ran experiments in crystal growth among its studies of materials. From 1983 the Spacelab laboratory of the Space Shuttle flew furnaces for crystals, "
    "alloys and glasses, and crystals of proteins grown on the shuttles and on the International Space Station helped "
    "chemists to work out the shapes of large molecules for the design of medicines. On Earth the cost of the launch "
    "has always outweighed the gain. A factory or a city already in orbit pays no launch: there furnaces in "
    "microgravity can grow semiconductor and optical crystals, fibres of exotic glass and flawless gems as daily work.",
    '"The exploration and use of outer space ... shall be carried out for the benefit and in the interests of all '
    'countries ..." - Outer Space Treaty, Article I',
    "Microgravity Crystal Growth brings the Orbital Crystal Furnace and the Microgravity Gem Works for space cities",
    'A glowing hexagonal crystal floating free inside a ring-shaped furnace, with the curve of the Earth behind. '
    'Violet, white and deep blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Goldsmithing (Ancient)
B(key='HZ_GOLDSMITHS_WORKSHOP', kind='REG', name="Goldsmiths' Workshop", tech=GS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 1)), ('BonusHappinessChanges', bonus_happy([('GOLD_WARES', 1), ('SILVER_WARES', 1)]))],
  props=[('CRIME', 2)], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='+2 gold, +1 culture, +1 happy with Gold Wares and with Silver Wares, crime 2',
  pedia="Wherever there was gold there was a quarter where it was worked, close to the palace or the temple and "
        "closely watched. Paintings in the tombs of Egyptian officials show goldsmiths weighing metal, blowing through pipes to heat a crucible and soldering jewellery. Because "
        "gold and silver could be debased with cheaper metal, rulers set rules for the trade: a statute of Edward I of "
        "England in 1300 ordered that silver be of the sterling standard and be marked with a leopard's head before it "
        "left the maker's hands. The goldsmith's shop was workshop, strongroom and often bank at once, and the "
        "goldsmiths of seventeenth-century London took deposits and wrote the receipts from which early banknotes "
        "grew.",
  strategy="The goldsmiths add gold and culture, and make the city happier when it has gold or silver wares. The Gold "
           "Refinery of Sardis needs this workshop in its city, and two of them are needed for the Green Vault.",
  icon='A goldsmith\'s bench with a small anvil, a blowpipe and a half-finished golden necklace. Gold, dark wood and '
       'brass.',
  splash=None)

B(key='HZ_GOLD_REFINERY_OF_SARDIS', kind='WW', name='Gold Refinery of Sardis', tech=GS, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_GOLDSMITHS_WORKSHOP']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(6, 0, 3)),
       ('ExtraFreeBonuses', free_bonus([('GOLD_INGOTS', 1), ('SILVER_INGOTS', 1)]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=True,
  summary='+1 happy, +6 gold, +3 culture, one Gold Ingots and one Silver Ingots, Great Merchant points, tourism 3; '
          'needs pop 4 and a Goldsmiths\' Workshop',
  pedia="Sardis, the capital of Lydia, grew rich on the gold that the Pactolus stream washed down from Mount Tmolus. "
        "The Harvard and Cornell expedition, at work at Sardis since 1958, found beside the stream a Lydian industrial quarter where electrum was parted into pure gold and pure silver. With refined metal Lydia could strike coins of pure gold and pure "
        "silver. Herodotus tells how Croesus sent to Delphi one hundred and seventeen half-bricks of gold, four of them "
        "of refined gold, and a lion of refined gold, and his name became a proverb for wealth.",
  strategy="The refinery of Croesus brings gold, a supply of gold and silver ingots and Great Merchants. It needs a "
           "Goldsmiths' Workshop.",
  icon='A low mud-brick workshop by a stream with small glowing clay pots on a row of hearths, a gold bar in front. '
       'Gold, ochre and river blue.',
  splash='Sardis in the sixth century BC: beside a shallow stream at the foot of a steep hill crowned with walls, '
         'workers in short tunics tend rows of small glowing hearths with clay pots, while an official in a long robe '
         'weighs bright gold bars on a balance. Warm light, gold, ochre and green hills.')

# ------------------------------------------------------------------ Enamelling (Medieval)
B(key='HZ_ENAMELLERS_WORKSHOP', kind='REG', name="Enamellers' Workshop", tech=EN, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(1, 0, 3)), ('BonusHappinessChanges', bonus_happy([('COPPER_WARES', 1), ('GOLD_WARES', 1)]))],
  gp=('UNIT_ARTIST', 1), props=[], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+1 gold, +3 culture, +1 happy with Copper Wares and with Gold Wares, Great Artist points',
  pedia="In the twelfth and thirteenth centuries the workshops of Limoges, in central France, made enamel for much of "
        "Europe. They worked in champleve: the craftsman carved hollows into a plate of copper, filled them with "
        "ground glass of deep blue, turquoise, green and white, fired the plate until the glass melted, then polished "
        "it and gilded the bare copper between the colours. Copper cost far less than gold, so parish churches as well "
        "as cathedrals could buy enamelled crosses, crosiers, pyxes and reliquary caskets, and inventories across "
        "Europe name this work of Limoges. After Thomas Becket was murdered in his cathedral in 1170, Limoges caskets "
        "showing his death were sent to churches in many lands, and dozens of them survive.",
  strategy="Enamel adds culture and Great Artists, and makes the city happier when it has copper or gold wares. The "
           "Pala d'Oro needs an Enamellers' Workshop in its city.",
  icon='A small house-shaped reliquary casket of gilded copper covered in deep blue enamel with gold figures. Blue, '
       'gold and turquoise.',
  splash=None)

B(key='HZ_PALA_D_ORO', kind='WW', name="Pala d'Oro", tech=EN, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ENAMELLERS_WORKSHOP']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(3, 0, 8))] + culture_doubling(1),
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 6), ('RELIGION', 3)], nuke=True,
  summary='+2 happy, +3 gold, +8 culture (doubles), Great Artist points, tourism 5; needs pop 6 and an Enamellers\' '
          'Workshop',
  pedia="The Pala d'Oro, the golden altarpiece of Saint Mark's Basilica in Venice, was first commissioned in 976 under Doge Pietro I Orseolo. It was renewed in 1105 under Doge Ordelafo Falier, "
        "enlarged in 1209 with enamels probably taken from Constantinople in the Fourth Crusade, and from 1342 Andrea "
        "Dandolo, who became doge the next year, had the goldsmith Giovanni Paolo Boninsegna set it in its present "
        "Gothic frame of gilded silver. More than three metres wide, it holds nearly two hundred Byzantine cloisonne "
        "enamels of Christ, the Virgin, prophets, apostles and saints, framed by nearly two thousand pearls and gems. For most of "
        "the year it was hidden behind a painted cover and opened only on great feasts.",
  strategy="The golden altar of Venice brings lasting culture, contentment and Great Artists. It needs an Enamellers' "
           "Workshop.",
  icon='A wide golden altarpiece divided into many small enamelled panels of saints, studded with pearls and gems. '
       'Gold, blue and red.',
  splash='Venice: in the dim gold-mosaic apse of a great basilica, candles light a wide golden altarpiece crowded with '
         'small enamelled saints and studded with pearls and coloured stones, as a priest in white and gold opens its '
         'painted cover before a kneeling crowd. Gold, deep blue and candle glow.')

# ------------------------------------------------------------------ Gem Cutting (Medieval)
B(key='HZ_LAPIDARY_MILL', kind='REG', name='Lapidary Mill', tech=GC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(3, 0, 1)),
       ('BonusHappinessChanges', bonus_happy([('DIAMOND', 1), ('RUBIES', 1), ('SAPPHIRES', 1)])),
       ('BonusCommercePercentChanges', bonus_gold([('DIAMOND', 100), ('RUBIES', 100), ('SAPPHIRES', 100)]))],
  props=[], flav=[('GOLD', 4), ('CULTURE', 1)],
  summary='+3 gold, +1 culture, +1 happy and +1 gold with each of Diamonds, Rubies and Sapphires',
  pedia="A lapidary mill turned the wheels on which stones were cut and polished. At Idar-Oberstein on the river Nahe, where agate and "
        "jasper were found in the hills, water from the streams drove grinding mills from the eighteenth century on, in which the grinders pressed the stones against great sandstone wheels. In the diamond workshops of Antwerp and later Amsterdam a horizontal iron wheel charged "
        "with diamond powder and oil spun at speed, turned by a helper at a crank, and the cutter held the stone against "
        "it in a holder called a dop, checking each facet by eye. A mill turned rough pebbles into beads, cameos, cups "
        "and faceted stones for the jewellers of a whole region.",
  strategy="The cutters make every diamond, ruby and sapphire of the city worth more gold and more contentment. The "
           "Peacock Throne needs a Lapidary Mill in its city, and two of them are needed for the Green Vault.",
  icon='A large grey sandstone grinding wheel beside a small water wheel, a polished red agate slice in front. Grey, '
       'agate red and wet green.',
  splash=None)

B(key='HZ_PEACOCK_THRONE', kind='WW', name='Peacock Throne', tech=GC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LAPIDARY_MILL']))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(6, 0, 5)), ('iGreatPeopleRateModifier', 15)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 5)], flav=[('GOLD', 5), ('CULTURE', 4)], nuke=True,
  summary='+3 happy, +6 gold, +5 culture, +15 percent Great People rate, Great Statesman points, tourism 5; needs pop 8 '
          'and a Lapidary Mill',
  pedia="The Mughal emperor Shah Jahan ordered a throne to display the gems of the imperial treasury, and after seven "
        "years of work it was first used at Agra in March 1635. Its making was overseen by the master goldsmith Said "
        "Gilani, who was given the title Bebadal Khan, the peerless. Raised on legs of gold under a canopy borne by columns set with emeralds, with jewelled "
        "peacocks above, it glittered with rubies, emeralds, diamonds and pearls; the court historian Abdul Hamid "
        "Lahori put its cost at ten million rupees. Later it stood in the Red Fort at Delhi, where the French gem merchant Jean-Baptiste Tavernier saw and described it in 1665. In 1739 Nader Shah "
        "of Persia sacked Delhi and carried it away, and after his murder in 1747 it disappeared, most likely broken up for its gems.",
  strategy="The jewelled throne of the Mughals brings gold, contentment, culture and great statesmen. It needs a "
           "Lapidary Mill.",
  icon='A golden throne on short legs under a jewelled canopy, two peacocks of gems spreading their tails above it. '
       'Gold, emerald green and ruby red.',
  splash='Delhi in the 1660s: in a white marble hall of scalloped arches inlaid with flowers of coloured stone, the '
         'emperor sits on a golden throne under a jewelled canopy crowned by two glittering peacocks, while courtiers '
         'in white muslin and jewelled turbans bow. Gold, white marble, emerald and ruby.')

# ------------------------------------------------------------------ Royal Manufactories (Renaissance)
B(key='HZ_PIETRE_DURE_WORKSHOP', kind='REG', name='Pietre Dure Workshop', tech=RM, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(2, 0, 3)),
       ('BonusHappinessChanges', bonus_happy([('HZ_LAPIS_LAZULI', 1), ('HZ_MALACHITE', 1)]))],
  props=[], flav=[('CULTURE', 4), ('GOLD', 2), ('PRODUCTION', 1)],
  summary='+1 production, +2 gold, +3 culture, +1 happy with Lapis Lazuli and with Malachite',
  pedia="Pietre dure, hard stones, is a mosaic of thin slices of agate, jasper, lapis lazuli, chalcedony and other "
        "coloured stones, sawn and ground so that they fit together without visible joints and form pictures of "
        "flowers, birds and landscapes. In 1588 Grand Duke Ferdinando I de' Medici gathered the craftsmen who worked "
        "for his court in Florence into a court workshop, which spent generations lining the Chapel of "
        "the Princes, the Medici mausoleum, with inlaid stone. Tables and cabinets of pietre dure were among the costliest "
        "furniture of Baroque Europe, and the Florentine workshop still exists as an institute for restoration.",
  strategy="Stone mosaic for palaces adds culture, gold and a little production, and contentment where lapis lazuli or "
           "malachite is at hand. The Gobelins Manufactory needs a Pietre Dure Workshop in its city.",
  icon='A round table top of black stone inlaid with a wreath of coloured stone flowers and birds. Black, lapis blue, '
       'jasper red and malachite green.',
  splash=None)

B(key='HZ_GOBELINS_MANUFACTORY', kind='WW', name='Gobelins Manufactory', tech=RM, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PIETRE_DURE_WORKSHOP']))],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(4, 0, 8))] + culture_doubling(1) +
      [('iGreatPeopleRateModifier', 25)],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 6), ('PRODUCTION', 3), ('GOLD', 2)], nuke=True,
  summary='+4 production, +4 gold, +8 culture (doubles), +25 percent Great People rate, Great Artist points, tourism 5; '
          'needs pop 8 and a Pietre Dure Workshop',
  pedia="On the little river Bievre at the edge of Paris the Gobelin family had dyed wool since the fifteenth century, "
        "and in the reign of Henri IV Flemish tapestry weavers were installed in their buildings. In 1662 Jean-Baptiste "
        "Colbert bought the site for the crown, and under the painter Charles Le Brun, its director from 1663 to 1690, it became a general manufactory of furnishings for the royal palaces, making tapestry and every kind of furniture. War and debt closed it in 1694; it reopened a few years later to weave tapestry alone, and has "
        "woven for the French state ever since.",
  strategy="The king's own workshops bring lasting culture, production, gold and great people of every kind. It needs "
           "a Pietre Dure Workshop.",
  icon='A large tapestry on a high-warp loom showing a king visiting a workshop, golden vessels heaped below it. '
       'Royal blue, gold and warm wool colours.',
  splash='Paris, 1667: in a long sunlit courtyard of a manufactory, a king in a plumed hat and his courtiers inspect '
         'goldsmiths\' vases, silver furniture, carpets and a great half-woven tapestry held up by craftsmen in '
         'aprons. Royal blue, gold, silver and warm wool colours.')

B(key='HZ_CAPSTONE_JEWEL', kind='NW', name='Green Vault', tech=RM, adv='ADVISOR_CULTURE', capstone='JEWEL',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_GOLDSMITHS_WORKSHOP', 2), ('BUILDING_HZ_LAPIDARY_MILL', 2)]))],
  # review: trimmed to the capstone rule exactly (1.5 x own iCost 1160 x Renaissance median 4.07 = 7.1; the
  # prerequisites are ordinary buildings, so capstone_plan.py's investment is the own cost; was 23.8): 7.4. The
  # happiness from Ivory, Amber and Pearls went too (no reward for ivory).
  # integration r11 (DECISIONS_R11 23): investment = own 1160 + 2 x 200 + 2 x 380 = 2320; target 1.5 x 2320 x 4.07 /
  # 1000 = 14.2; both strengthening lines +1 -> +2 culture: value 14.6
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_GOLDSMITHS_WORKSHOP', (0, 0, 2)),
                                               ('BUILDING_HZ_LAPIDARY_MILL', (0, 0, 2))]))],
  props=[('TOURISM', 1)], flav=[('GOLD', 5), ('CULTURE', 5)], nuke=False,
  summary='capstone: every Goldsmiths\' Workshop and every Lapidary Mill +2 culture; '
          'tourism 1, Tradition of the Jewel '
          'for units trained here; needs 2 Goldsmiths\' Workshops and 2 Lapidary Mills',
  pedia="Augustus the Strong, Elector of Saxony and King of Poland, collected treasure on a scale few rulers matched. "
        "Between 1723 and 1729 he had the vaulted treasury rooms of his palace at Dresden rebuilt as a suite of "
        "chambers lined with mirrors and gilded shelves, to show the treasures of his house to visitors in a fixed "
        "order; the name came from the green-painted columns of the first rooms. Among its pieces are the Court at Delhi "
        "on the Birthday of the Grand Mogul Aurangzeb, made by the court jeweller Johann Melchior Dinglinger and his "
        "brothers between 1701 and 1708, a crowd of figures of gold and enamel set with nearly five thousand diamonds, "
        "and the Dresden Green, a natural green diamond of 41 carats bought by his son in 1742. One room holds carvings of ivory, a material that cost "
        "the lives of many elephants.",
  strategy="The capstone of the Jewel strengthens every Goldsmiths' Workshop and Lapidary Mill you own and gives units "
           "trained in its city the Tradition of the Jewel. It needs two of each in your empire.",
  icon='A mirrored baroque cabinet with gilded shelves holding a jewelled golden figure group and a green diamond. '
       'Green, gold and mirror silver.',
  splash='Dresden in the 1730s: visitors in powdered wigs walk through a vaulted chamber whose walls are mirrors and '
         'gilded consoles crowded with golden vessels, ivory carvings and jewelled figures, candle flames reflected '
         'endlessly. Gold, mirror silver, malachite green and deep red.')

# ------------------------------------------------------------------ Synthetic Gems (Industrial)
B(key='HZ_SYNTHETIC_RUBY_WORKS', kind='REG', name='Synthetic Ruby Works', tech=SG, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(3, 2)),
       ('ExtraFreeBonuses', free_bonus([('GEMSTONE', 1)]))],
  props=[], flav=[('PRODUCTION', 3), ('GOLD', 3), ('SCIENCE', 2)],
  summary='+2 production, +3 gold, +2 research, one Gemstone',
  pedia="Verneuil's flame-fusion method needed little more than pure alumina, a gas flame and patience, and in the "
        "early twentieth century rows of small furnaces in France, the Swiss Jura and Germany each grew a boule of "
        "ruby or sapphire in a few hours. Most of the crystals were sliced and drilled into jewel bearings for the "
        "watch and instrument trades, which counted the quality of a watch by its number of jewels, and for the "
        "pivots of compasses, meters and later aircraft instruments. The rest went to jewellers, who sold them openly "
        "as synthetic stones or, now and then, passed them off as natural ones. Such works also grew colourless "
        "sapphire and spinel for lenses and windows.",
  strategy="Grown rubies and sapphires add production, gold and research, and supply the city with gemstones for its "
           "jewellers.",
  icon='A row of small upright furnaces with blue flames, each with a red crystal boule growing beneath. Red, blue '
       'and white enamel.',
  splash=None)

# ------------------------------------------------------------------ Diamond Synthesis (Atomic)
B(key='HZ_DIAMOND_PRESS_WORKS', kind='REG', name='Diamond Press Works', tech=DS, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(2, 1))],
  props=[], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+3 production, +5 percent production, +2 gold, +1 research',
  pedia="After 1955 synthetic diamond became an industry. A diamond press works holds rows of hydraulic presses of the "
        "belt type, or later of the cubic type with six anvils, in which a mixture of graphite and a molten metal "
        "catalyst is squeezed at some fifty thousand atmospheres and heated to about fourteen hundred degrees for "
        "minutes at a time. Each run yields a crop of tiny crystals, sorted by size and toughness into grit for "
        "grinding wheels, saw blades for stone and concrete, and the bits that drill oil and gas wells and bore "
        "tunnels. Within a few decades most of the industrial diamond used in the world was made, not mined, and hard "
        "cutting became cheap in every workshop and quarry.",
  strategy="Diamond tools speed every kind of production in the city and add a little gold.",
  icon='A massive hydraulic press with a ring-shaped steel belt around its anvils and a tray of glittering grit. '
       'Steel grey, oil black and yellow.',
  splash=None)

# ------------------------------------------------------------------ Microgravity Crystal Growth (Nanotech; orbital)
B(key='HZ_ORBITAL_CRYSTAL_FURNACE', kind='REG', name='Orbital Crystal Furnace', tech=MG, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(6, 10))],
  props=[], flav=[('SCIENCE', 3), ('PRODUCTION', 2), ('GOLD', 2)],
  summary='space: +4 production, +6 gold, +10 research',
  pedia="In the free fall of an orbiting habitat a melt can float without touching any wall, held in place by electric "
        "or acoustic fields, and freeze into a crystal without the strains, impurities and striations that a crucible "
        "and convection leave on Earth. An orbital crystal furnace grows such crystals as a routine product: large "
        "crystals of silicon and gallium arsenide for electronics, laser crystals and optical windows. Its distant "
        "ancestors are the small furnaces of Skylab and Spacelab; its power comes from sunlight, and its waste heat "
        "radiates into the dark.",
  strategy="Flawless crystals for electronics and optics add research, gold and production to a space city. The "
           "Microgravity Gem Works needs it in the city.",
  icon='A ring-shaped furnace module on a space station truss, a glowing crystal floating at its centre. Silver, '
       'violet glow and black space.',
  splash=None)

B(key='HZ_MICROGRAVITY_GEM_WORKS', kind='REG', name='Microgravity Gem Works', tech=MG, adv='ADVISOR_CULTURE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ORBITAL_CRYSTAL_FURNACE']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(10, 0, 4))],
  props=[], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='space: +2 happy, +10 gold, +4 culture; needs an Orbital Crystal Furnace',
  pedia="Where crystals grow without convection, gems can be grown larger and cleaner than any Earth furnace yields: "
        "rubies and sapphires without a growth line, diamonds laid down from a gas layer by layer without a flaw. "
        "For centuries the luxuries of the jeweller were paid for elsewhere, by elephants killed for ivory, reefs "
        "stripped of coral and miners and divers who worked in danger for little. The gem works of an orbital city "
        "cuts and sets jewels for its own people and for export, so that the finest stones of the age come from "
        "space.",
  strategy="Gems grown in orbit bring gold, culture and contentment to a space city. It needs an Orbital Crystal "
           "Furnace.",
  icon='A cluster of large clear and red faceted gems floating in a glass sphere inside a bright space workshop. '
       'Ruby red, crystal white and steel.',
  splash=None)

# ---------------------------------------------------------------- units: none (notes_RJ.md section 3)
UNIT_SPEC = []

# ---------------------------------------------------------------- re-home proposals
REHOME = [
    ('BUILDING_HZ_MALACHITE_LAPIDARY_WORKS', 'building', 'TECH_ROMANTICISM', 'TECH_HZ_ROYAL_MANUFACTORIES',
     "Malachite Lapidary Works (round 7, batch TR) tells of the imperial lapidary works of Peterhof and Yekaterinburg, "
     "royal manufactories of hardstone: its subject is Royal Manufactories. python tools\\rehome_check_r11.py "
     "BUILDING_HZ_MALACHITE_LAPIDARY_WORKS TECH_HZ_ROYAL_MANUFACTORIES (2026-11-28): VERDICT SAFE-EARLIER (column 62 "
     "-> 60.5, earlier by 1.5; nothing stranded; plan not final yet). iCost 630 stays (cost column 62 vs 60)."),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_ARTIST', 'Benvenuto Cellini', 'Florentine goldsmith and sculptor, 1500-1571; the salt cellar for Francis I, treatises on goldsmithing'),
    ('UNIT_ARTIST', 'Nicholas of Verdun', 'goldsmith and enameller, c. 1130-1205; the Klosterneuburg altar (1181)'),
    ('UNIT_ARTIST', 'Johann Melchior Dinglinger', 'court jeweller of Augustus the Strong, 1664-1731; the Court at Delhi (1701-1708)'),
    ('UNIT_ARTIST', 'Giovanni Paolo Boninsegna', "Venetian goldsmith, fl. 1345; set the Pala d'Oro in its Gothic frame"),
    ('UNIT_ARTIST', 'Charles Le Brun', 'French painter, 1619-1690; first director of the royal manufactory of the Gobelins'),
    ('UNIT_MERCHANT', 'Jean-Baptiste Tavernier', 'French gem merchant, 1605-1689; six voyages to the East, the diamonds of Golconda'),
    ('UNIT_SCIENTIST', 'Auguste Verneuil', 'French chemist, 1856-1913; flame-fusion synthesis of ruby (1902)'),
    ('UNIT_SCIENTIST', 'Jan Czochralski', 'Polish chemist, 1885-1953; growing crystals by pulling them from a melt (1916)'),
    ('UNIT_SCIENTIST', 'Tracy Hall', 'American chemist, 1919-2008; the belt press and reproducible diamond synthesis (1954)'),
    ('UNIT_PROPHET', 'Eligius of Noyon', 'Frankish goldsmith, royal minister and bishop, c. 588-660; patron saint of goldsmiths'),
    ('UNIT_GREAT_ENGINEER', 'Nicolas Fatio de Duillier', 'Swiss mathematician, 1664-1753; the London patent for jewel bearings (1704)'),
]

HINTS = [
    "The Green Vault, the capstone of the Jewel, needs two Goldsmiths' Workshops and two Lapidary Mills in your empire, "
    "and then makes every one of them earn more gold.",
    "The luxury workshops of the Jewel make a city happier for each matching luxury it has: gold, silver and copper "
    "wares, diamonds, rubies and sapphires, lapis lazuli and malachite.",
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
    """element order of BuildingInfo in the live schema (XDR eltOnly = sequence)"""
    root = etree.parse(SCHEMA).getroot()
    for el in root.iter():
        if isinstance(el.tag, str) and el.tag.endswith('ElementType') and el.get('name') == 'BuildingInfo':
            return [c.get('type') for c in el if isinstance(c.tag, str) and c.tag.endswith('element')]
    raise SystemExit('BuildingInfo not found in the schema')


ORDER_OF = dict((t, i) for i, t in enumerate(schema_order()))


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
    if e.get('capstone'):      # review: as the installed round-8 capstone BUILDING_HZ_CAPSTONE_BELL
        L.append(('bForceNoPrereqScaling', 1))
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
    unknown = [tag for tag, v in L if tag not in ORDER_OF]
    if unknown:
        raise SystemExit('%s: tags not in the BuildingInfo schema: %s' % (t, unknown))
    L.sort(key=lambda p: ORDER_OF[p[0]])          # stable: list order kept inside one tag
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
    return TECHS[t][6] + '.'      # review: no "it leads to <technology>" (layout arrows, DECISIONS_R11 18)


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
    return out


# ====================================================================================== main
def main():
    missing = [t for t in MUST if t not in TECHS] + [t for t in TECHS if t not in MUST]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    dropped = [t for t in TECHS if PLAN_ROWS and t not in PLAN_ROWS]
    if dropped:
        print('NOTE: the round-11 plan holds RJ rows but not yet these (placing in progress, or dropped - then move '
              'their content): %s' % dropped)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RJ (round 11 "Grandeur", thread "the Jewel"): luxury crafts - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_rj.py -->' % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RJ, 'Modules', 'Horizons', 'Horizons_RJ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RJ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RJ_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RJ, 'techs_RJ.tsv'), '\n'.join(rows) + '\n')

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
    write(os.path.join(RJ, 'art_RJ.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RJ, 'rehome_RJ.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RJ, 'gp_names_RJ.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RJ, 'hints_RJ.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    write(os.path.join(HERE, 'items_RJ.tsv'), '\n'.join(items) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-30s %-38s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))


if __name__ == '__main__':
    main()
