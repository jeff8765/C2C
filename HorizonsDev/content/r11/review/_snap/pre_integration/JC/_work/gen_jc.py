# -*- coding: ascii -*-
"""Generator for Horizons batch JC (round 11 "Grandeur"): great companies - nine corporations.

    python gen_jc.py

ONE table (CORPS below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JC_CIV4CorporationInfo.xml      9 corporations, iTGAIndex 31-39
  Modules\\Horizons\\Horizons_JC_CIV4BuildingInfos.xml        9 headquarters + 9 offices (franchise buildings)
  Modules\\Horizons\\Horizons_JC_CIV4UnitInfos.xml            9 executives
  Modules\\Horizons\\Horizons_JC_CIV4ArtDefines_Unit.xml      9 unit art defines (live models, new buttons)
  Modules\\Horizons\\zDepend_Horizons_JC_CIV4UnitInfos.xml    Great Person merge entries (the founding route)
  XML\\GameText\\Modules\\Horizons\\Horizons_JC_CIV4GameText.xml
  art_JC.tsv, _work\\items_JC.tsv (summary for verify_jc.py)
Edit here and re-run; never hand-edit the generated files. notes_JC.md is written by hand.
Pattern: round 8 batch FC (gen_fc.py) - same XML shape; prices by round 11's rule (ROUND11_GUIDE 4.2).

Prices: the office costs the house rule's ordinary building (content\\r8\\cost_levels_r8.tsv rule_REG) at the cost_col
of the headquarters' technology: a round-11 plan technology -> the plan's cost_col; a draft `must` technology not yet
placed -> PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era (one line
"PROVISIONAL: <type>" is printed); a live technology -> content\\r7\\cost_columns.tsv. The executive costs 0.32 x the
office (the live executive 275 against the ordinary building 870 at Mass Transit), rounded to 5.
Technology choice: `tech` may be a draft technology; once TECH_PLAN_R11.final exists and the plan lacks it, the
generator falls back to `fallback` (a live technology) and says so.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
JC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(JC))
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
FINAL = os.path.join(R11, 'TECH_PLAN_R11.final')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))

EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
         'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
SOL = EARTH + SPACE          # space firms: founded on Earth by a Great Person, working everywhere in Sol (FC's rule)
EXEC_COST_SHARE = 0.32


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('priority') == 'must')
PLAN_FINAL = os.path.exists(FINAL)
LEVEL = {}
for d in read_tsv(LEVELS):
    if d.get('cost_col', '').strip() and d.get('rule_REG', '').strip():
        LEVEL.setdefault(int(d['cost_col']), d)
LIVE_COLS = {}
for l in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    if len(p) > 1 and p[1].strip():
        LIVE_COLS[p[0]] = int(float(p[1]))
PROVISIONAL = []
FALLBACKS = []


def era_middle(era):
    vals = sorted(LIVE_COLS[t] for t, d in R['techs'].items()
                  if d.get('enabled') and d.get('era') == 'C2C_ERA_' + era and t in LIVE_COLS)
    return vals[len(vals) // 2]


def hq_tech(c):
    """the technology actually used: the draft / plan technology, or the live fallback once the plan is final
    without it"""
    t = c['tech']
    if t in PLAN_ROWS or t in LIVE_COLS:
        return t
    if t in DRAFT_ROWS and not PLAN_FINAL:
        return t
    if c.get('fallback'):
        if c['fallback'] not in FALLBACKS:
            FALLBACKS.append(c['fallback'])
        return c['fallback']
    raise SystemExit('no technology for %s' % c['key'])


def cost_col(tech):
    if tech in PLAN_ROWS:
        return int(PLAN_ROWS[tech]['cost_col'])
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def office_cost(c):
    return int(LEVEL[cost_col(hq_tech(c))]['rule_REG'])


def exec_cost(c):
    return int(round(office_cost(c) * EXEC_COST_SHARE / 5.0)) * 5


# ====================================================================================== THE TABLE
# Per corporation (FC's keys):
#   key, tga, name; bonuses (prereq bonuses - disjoint from every other corporation, verify_jc.py C2)
#   corp: maint (iMaintenance), hqc (HeadquarterCommerces g,r,c), com (CommercesProduced, hundredths per bonus),
#         yld (YieldsProduced), hap, hea, mil (iMilitaryProductionModifier, optional)
#   tech (HQ / office PrereqTech; may be a round-11 draft technology), fallback (live), cats
#   gp: Great Person units whose <Buildings> list gets the HQ; gp[0] = GreatPeopleUnitType
#   hq / office / unit dicts as in FC; pedia; glyph

def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]))


def bym(bonuses, f=0, p=0, c=0):
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(f, p, c))]) for b in bonuses])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


CORPS = []


def C(**k):
    CORPS.append(k)


# ------------------------------------------------------------------------------------- 31 Peruzzi (Medieval)
PER_B = ['BONUS_WOOL', 'BONUS_GRAINS']
C(key='PERUZZI', tga=31, name='Peruzzi Company', bonuses=PER_B, tech='TECH_BANKING', cats=EARTH,
  gp=['UNIT_MERCHANT'], res_names='Wool or Grains',
  corp=dict(maint=100, hqc=(4, 0, 0), com=(150, 0, 0), yld=(0, 0, 0), hap=0, hea=0),
  pedia="The Peruzzi were bankers of Florence whose capital was first made in the cloth trade, on English wool "
        "finished in Bruges. By the opening of the fourteenth century their company dealt above all in wholesale "
        "goods, especially grain shipped from France to the cities of central Italy, for which it held a monopoly, "
        "and in banking. In the 1330s it was the second largest bank in Europe, with fifteen branches from the "
        "Middle East to London and about a hundred factors, and its account books for the years 1335 to 1343 "
        "survive. In 1343 the company collapsed, and in 1345 it was bankrupt, together with its partners in risk, "
        "the Bardi. The traditional explanation blames the unpaid loans of King Edward III of England; historians "
        "now count other blows as well: a war with Castruccio Castracani of Lucca, the war between France and "
        "England, and a revolt in Flanders.",
  glyph='A pair of merchant scales over a bale of wool, in dark blue on a white round badge. Shape: scales and bale; '
        'colour: Florentine blue.',
  hq=dict(type='BUILDING_HZ_PERUZZI_COUNTING_HOUSE', name='Peruzzi Counting House', pop=6,
          eff=[('CommerceChanges', commerce(3))],
          pedia="A Florentine merchant company of the fourteenth century was run from a counting house in the "
                "city, where the partners kept the main books of the whole company and the correspondence with "
                "its branches abroad. The Peruzzi account books that survive cover the years 1335 to 1343, the last "
                "years before the crash, and they are among the main sources for how such a company worked: "
                "capital raised from partners, goods bought in one country and sold in another, and money lent to "
                "princes on the strength of the company's name. When several blows fell at once in the 1340s, the "
                "company in Florence could not meet its own debts, and all its branches fell with it.",
          strategy="Founds the Peruzzi Company. A Great Merchant builds it in a city of at least six citizens once "
                   "you know Banking; the company turns each Wool or Grains in its cities into gold.",
          icon='A narrow stone Florentine house front with a broad arched ground-floor opening, a long table with '
               'open ledgers and stacked coins inside. Warm stone, dark blue cloth, gold coins.'),
  office=dict(type='BUILDING_HZ_PERUZZI_BRANCH_HOUSE', name='Peruzzi Branch House',
              eff=[('CommerceChanges', commerce(2)), ('BonusYieldModifiers', bym(PER_B, c=5))],
              pedia="In the 1330s the Peruzzi company had fifteen branches between the Middle East and London, "
                    "staffed by about a hundred factors: employees of the company who bought, sold, lent and kept "
                    "accounts in its name far from Florence. A branch was a merchant's house in a foreign town, with "
                    "its storerooms, its books and its letters to the partners at home. Through such branches the "
                    "great Florentine companies moved wool and cloth, grain and money across Europe, and the "
                    "failure of a company at home brought down all its branches at once.",
              strategy="An office of the Peruzzi Company: more gold, and more commerce from the company's Wool and "
                       "Grains.",
              icon='A plain merchant house on a northern quay with a wool bale being hoisted to its upper door by a '
                   'beam and rope. Grey stone, brown wool, blue sky.'),
  unit=dict(type='UNIT_HZ_PERUZZI_FACTOR', name='Peruzzi Factor', art='ART_DEF_UNIT_MERCHANT', space=False,
            pedia="A factor of the Peruzzi company: an employee sent to one of its branches abroad to buy, sell and "
                  "keep the books in the company's name.",
            help='Spreads the Peruzzi Company to a city that has Wool or Grains.',
            icon='A fourteenth-century Italian merchant in a long dark blue gown and a red hood, an account book '
                 'under his arm. Dark blue, red and brown.'))

# --------------------------------------------------------------------------------- 32 Levant Company (Renaissance)
LEV_B = ['BONUS_DRIED_FRUIT', 'BONUS_SILK_FIBERS', 'BONUS_COTTON_FIBERS']
C(key='LEVANT_COMPANY', tga=32, name='Levant Company', bonuses=LEV_B, tech='TECH_MERCANTILISM', cats=EARTH,
  gp=['UNIT_MERCHANT'], res_names='Dried Fruit, Silk Fibers or Cotton Fibers',
  corp=dict(maint=100, hqc=(4, 0, 0), com=(150, 0, 0), yld=(0, 0, 0), hap=1, hea=0),
  pedia="The Levant Company was the company of English merchants trading to the Ottoman Empire. Queen Elizabeth I "
        "approved its first charter on 11 September 1592, when the Turkey Company of 1581 and the Venice Company of "
        "1583 merged. Its factories stood at Aleppo, the hub of its trade in the Middle East, at Constantinople, "
        "Smyrna and Alexandria, and at the port of Iskenderun. English cloth and kerseys, tin and lead went out; raw "
        "silk, cotton yarn, currants and raisins, indigo, galls, carpets and drugs came back. From its first years "
        "the merchants paid the English ambassador at Constantinople, and the company chose the consuls of its "
        "ports, so that for two centuries the company was England's presence in the Levant. The British government "
        "took the company over in 1821, and an act of Parliament dissolved it in 1825.",
  glyph='A three-masted merchant ship under full sail seen from the side, in dark green on a white round badge. '
        'Shape: the ship; colour: dark green.',
  hq=dict(type='BUILDING_HZ_LEVANT_COMPANY_HOUSE', name='Levant Company House', pop=8,
          eff=[('CommerceChanges', commerce(4))],
          pedia="The Levant Company was governed from London by its court: a governor, a sub-governor and twelve "
                "assistants. Under the charter that Charles II granted in 1661, as the Company of Merchants of "
                "England trading to the Seas of the Levant, it had about three hundred members. The court admitted "
                "the members, made the rules of the trade, elected the consuls for Smyrna and Constantinople and "
                "paid the ambassador and the consuls, while deputy governors in the Levant ports saw that its "
                "orders were kept. Under the company's charters the Levant trade was reserved to its members, until "
                "Parliament opened it in the middle of the eighteenth century.",
          strategy="Founds the Levant Company. A Great Merchant builds it in a city of at least eight citizens once "
                   "you know Mercantilism; the company turns each Dried Fruit, Silk Fibers or Cotton Fibers in its "
                   "cities into gold and keeps people content.",
          icon='A sober brick London merchants\' hall with tall sash windows and a carved stone doorway, a ship weather '
               'vane on its roof. Red brick, white stone, green vane.'),
  office=dict(type='BUILDING_HZ_LEVANT_FACTORY', name='Levant Factory',
              eff=[('CommerceChanges', commerce(2)), ('BonusYieldModifiers', bym(LEV_B, c=5))],
              pedia="A factory of the Levant Company was a community of English merchants, the factors, living in an "
                    "Ottoman city or port under the protection of the company's consul. Aleppo, where the caravans "
                    "from Persia brought raw silk, was the central hub of the company's operations; Smyrna, "
                    "Constantinople and Alexandria had factories of their own. The factors sold English cloth, "
                    "bought silk, cotton yarn, currants and drugs, and shipped them home in the company's ships, "
                    "living for years far from England under the company's rules. The company also sent chaplains out to serve its "
                    "factories.",
              strategy="An office of the Levant Company: more gold, and more commerce from the company's Dried Fruit, "
                       "Silk Fibers and Cotton Fibers.",
              icon='A stone caravanserai courtyard with arcades on two storeys, bales of silk and cotton stacked under '
                   'the arches. Pale stone, cream bales, blue shadows.'),
  unit=dict(type='UNIT_HZ_LEVANT_FACTOR', name='Levant Factor', art='ART_DEF_UNIT_MERCHANT', space=False,
            pedia="A factor of the Levant Company: an English merchant living in an Ottoman port or market town, "
                  "selling English cloth and buying silk, cotton and currants for the company's ships.",
            help='Spreads the Levant Company to a city that has Dried Fruit, Silk Fibers or Cotton Fibers.',
            icon='An English merchant of about 1600 in a black doublet, a ruff and a tall hat, holding a skein of raw '
                 'silk. Black, white and golden silk.'))

# ----------------------------------------------------------------------------------- 33 Canton Cohong (Renaissance)
COH_B = ['BONUS_PORCELAIN', 'BONUS_SILVER_INGOTS']
C(key='CANTON_COHONG', tga=33, name='Canton Cohong', bonuses=COH_B, tech='TECH_ECONOMICS', cats=EARTH,
  gp=['UNIT_MERCHANT'], res_names='Porcelain or Silver Ingots',
  corp=dict(maint=100, hqc=(4, 0, 0), com=(150, 0, 100), yld=(0, 0, 0), hap=0, hea=0),
  pedia="From 1757 to 1842 Canton, today Guangzhou, was the only Chinese port where Western merchants could trade "
        "legally, and they could trade only through a guild of licensed Chinese merchants, the hong merchants, known "
        "together as the Cohong. The Qing authorities sanctioned the guild in 1760; from 1811 to 1839 it usually "
        "had ten to thirteen members. The hong merchants bought and sold the foreigners' cargoes, answered for "
        "their ships, crews and taxes. Tea above all, silk, nankeen cloth and "
        "porcelain went out; silver came in, until the opium that the British East India Company sold for silver "
        "turned the flow around; smuggled in against the emperors' bans, the drug spread addiction across "
        "China. The First Opium War followed, and the Treaty of Nanking of 1842 abolished the "
        "system and the Cohong with it, ceded Hong Kong and opened four more ports. The fortunes of the hong "
        "merchants had been among the greatest of their age.",
  glyph='A tall blue-and-white porcelain jar with a lid, in cobalt blue on a white round badge. Shape: the jar; '
        'colour: cobalt blue.',
  hq=dict(type='BUILDING_HZ_CONSOO_HALL', name='Consoo Hall', pop=8,
          eff=[('CommerceChanges', commerce(3, 0, 1))],
          pedia="The Consoo, from the Chinese gongsuo, was the office of the Cohong in Thirteen Factory Street in "
                "Canton, and the name was also given to the guild's common fund. The Consoo Fund was set up in 1781 "
                "and fed by a levy of about three percent, first on tea and later on dozens of other goods. From it "
                "the guild paid the debts of members whose hongs went bankrupt, so that foreign creditors were not "
                "left unpaid, and met the demands of the Hoppo, the customs superintendent at Canton. The hall was "
                "where the guild acted as one body towards the foreigners and towards the state.",
          strategy="Founds the Canton Cohong. A Great Merchant builds it in a city of at least eight citizens once you "
                   "know Economics; the guild turns each Porcelain or Silver Ingots in its cities into gold and "
                   "culture.",
          icon='A Chinese guild hall with a sweeping tiled roof and a red lacquered gate, two stone lions at the '
               'steps. Red, dark green tiles, grey stone.'),
  office=dict(type='BUILDING_HZ_HONG_WAREHOUSE', name='Hong Warehouse',
              eff=[('CommerceChanges', commerce(2, 0, 1)), ('BonusYieldModifiers', bym(COH_B, c=5))],
              pedia="Each hong merchant ran a firm, a hong, which bought the goods of the interior for the foreign "
                    "ships and took the foreigners' cargoes in exchange. Its storehouses held chests of black and "
                    "green tea, raw and woven silk, bolts of nankeen cotton cloth and crates of porcelain made for "
                    "export, waiting for the ships of the trading season, and its clerks kept the accounts of each "
                    "foreign customer. A hong merchant answered to the state for the ships he dealt with, their "
                    "crews and their taxes, and the duties on their cargoes were reckoned in his accounts.",
              strategy="An office of the Canton Cohong: more gold and culture, and more commerce from the guild's "
                       "Porcelain and Silver Ingots.",
              icon='A riverside Chinese warehouse with wide wooden doors open on stacked tea chests and blue-and-white '
                   'porcelain crates. Brown wood, blue and white, river green.'),
  unit=dict(type='UNIT_HZ_HONG_MERCHANT', name='Hong Merchant', art='ART_DEF_UNIT_MERCHANT', space=False,
            pedia="A licensed merchant of Canton, one of the members of the Cohong, who bought and sold the "
                  "cargoes of the foreign ships and answered to the state for them.",
            help='Spreads the Canton Cohong to a city that has Porcelain or Silver Ingots.',
            icon='A Qing-dynasty merchant in a long dark silk robe with a round hat and a court necklace, holding a '
                 'porcelain cup. Dark blue silk, red bead, white porcelain.'))

# --------------------------------------------------------------------------------- 34 Regie des Poudres (Renaissance)
POU_B = ['BONUS_HZ_NITRE', 'BONUS_CHARCOAL']
C(key='REGIE_DES_POUDRES', tga=34, name='R&#233;gie des Poudres', bonuses=POU_B, tech='TECH_CHEMISTRY', cats=EARTH,
  gp=['UNIT_SCIENTIST', 'UNIT_GREAT_GENERAL'], res_names='Nitre or Charcoal',
  corp=dict(maint=100, hqc=(4, 0, 0), com=(0, 0, 0), yld=(0, 100, 0), hap=0, hea=0, mil=10),
  pedia="Until 1775 the gunpowder of France was made and sold by a private farm, the ferme des poudres, which had "
        "failed to supply the army and navy well. In 1775 the crown replaced it with a royal administration, the "
        "Regie des poudres et salpetres, run by four commissioners. One of them, from 1775 to 1792, was the chemist "
        "Antoine Lavoisier, who lived and kept his laboratory at the Arsenal in Paris. Under the Regie France made "
        "more powder and better powder, and the service became a source of revenue for the state; among the young "
        "men trained there was E. I. du Pont. Lavoisier, who was also a member of the tax farm, was guillotined on "
        "8 May 1794. The state powder service outlived him: a law of 1797 confirmed its monopoly, and that monopoly "
        "ended only with a law of 1970.",
  glyph='A small powder keg with a flame above it, in black and orange on a white round badge. Shape: keg and flame; '
        'colour: black and orange.',
  hq=dict(type='BUILDING_HZ_ARSENAL_LABORATORY', name='Arsenal Laboratory', pop=8,
          eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1, 2))],
          pedia="From 1775 to 1792 Antoine Lavoisier, as one of the commissioners of the powder service, had his "
                "house and his laboratory at the Arsenal in Paris. Gunpowder is a mixture of saltpetre, charcoal "
                "and sulphur, and the saltpetre is the largest and the most troublesome part of it: its supply and "
                "its purity decided how much powder France could make and how well it fired. A chemist at the head "
                "of the service could test and improve every step. Lavoisier resigned his post in 1792, two years "
                "before the Revolution sent him to the guillotine.",
          strategy="Founds the R&#233;gie des Poudres. A Great Scientist or a Great General builds it in a city of at "
                   "least eight citizens once you know Chemistry; the service turns each Nitre or Charcoal in its "
                   "cities into production and speeds the training of troops there.",
          icon='A laboratory bench under tall windows with glass retorts, a balance and a small brass furnace, '
               'powder barrels in the corner. Brass, glass, dark wood.'),
  office=dict(type='BUILDING_HZ_SALTPETRE_REFINERY', name='Saltpetre Refinery',
              eff=[('YieldChanges', yields(0, 2)), ('BonusYieldModifiers', bym(POU_B, p=5))],
              pedia="Saltpetre was the largest part of black powder and the hardest to get. Before it could be used it "
                    "had to be purified, for the crude salt carried other salts and dirt that made powder damp and "
                    "uneven. Purer saltpetre made powder that burned more evenly and kept better in store, so the "
                    "state powder services of Europe ran refineries of their own instead of trusting the crude "
                    "salt of the collectors. The refinery was the point where the powder service turned a common salt into a state "
                    "monopoly. In France that work belonged from 1775 to the royal powder service.",
              strategy="An office of the R&#233;gie des Poudres: more production, and more production from the "
                       "service's Nitre and Charcoal.",
              icon='Large copper vats steaming in a brick hall, white crystals drying on wooden trays in the '
                   'foreground. Copper, white crystals, red brick.'),
  unit=dict(type='UNIT_HZ_COMMISSIONER_OF_POWDERS', name='Commissioner of Powders', art='ART_DEF_UNIT_MERCHANT',
            space=False,
            pedia="An officer of the royal powder service, sent to the provinces to oversee the gathering of "
                  "saltpetre and the work of the powder mills.",
            help='Spreads the R&#233;gie des Poudres to a city that has Nitre or Charcoal.',
            icon='An eighteenth-century French official in a powdered wig and a dark blue coat, holding a sealed '
                 'commission and a small sample jar. Dark blue, white, gold buttons.'))

# ------------------------------------------------------------------------------------- 35 Pony Express (Industrial)
PON_B = ['BONUS_SADDLES', 'BONUS_PAPER']
# reviewer r11-rev-m1: display name "Pony Express" -> "Russell, Majors and Waddell". A living courier company
# trades under the name Pony Express today (Russia, since the 1990s), so the brief's test fails for that name; the
# freight firm that ran the historical express failed in the 1860s and no longer exists. Types stay unchanged.
C(key='PONY_EXPRESS', tga=35, name='Russell, Majors and Waddell', bonuses=PON_B, tech='TECH_HZ_POSTAL_REFORM',
  fallback='TECH_RAILROAD', cats=EARTH, gp=['UNIT_MERCHANT'], res_names='Saddles or Paper',
  corp=dict(maint=100, hqc=(4, 0, 0), com=(150, 0, 0), yld=(0, 0, 0), hap=0, hea=0),
  pedia="Russell, Majors and Waddell was a freight firm of the American West, and its costly venture was the Pony "
        "Express, which carried mail on horseback between St. Joseph, Missouri, and Sacramento, California, a route "
        "of more than 1,800 miles. The first rider left St. Joseph on 3 April 1860. "
        "About eighty riders, more than four hundred horses and some 190 stations, most of them relay stations "
        "where a rider changed horses, brought a letter across in about ten days. Postage was steep: five dollars "
        "for half an ounce at first, later two dollars fifty and by July 1861 one dollar, when ordinary mail cost a "
        "few cents. The service never paid its way. The transcontinental telegraph, completed in October 1861, "
        "made it obsolete, and the Pony Express was officially closed on 26 October 1861.",
  glyph='A galloping horse with a rider bent low over its neck, in brown on a white round badge. Shape: horse and '
        'rider; colour: saddle brown.',
  hq=dict(type='BUILDING_HZ_PATEE_HOUSE', name='Patee House', pop=10,
          eff=[('CommerceChanges', commerce(4))],
          pedia="The Pony Express kept its headquarters in the Patee House, a hotel at St. Joseph, Missouri, the "
                "eastern end of the route. From St. Joseph the first westbound rider set out on 3 April 1860, and "
                "the first mail reached Sacramento on 14 April, eleven days later. Russell, Majors and Waddell, who "
                "ran the express, were a freight firm; the express was their costly venture in carrying mail at "
                "speed. It never paid its way and went bankrupt within about eighteen months, when the telegraph "
                "had overtaken it. The hotel in St. Joseph was the express's office at the eastern end, where mail "
                "from the East was handed over to the riders.",
          strategy="Founds Russell, Majors and Waddell. A Great Merchant builds it in a city of at least ten citizens "
                   "once you know Postal Reform; the firm turns each Saddles or Paper in its cities into gold.",
          icon='A large four-storey brick hotel of the 1850s on a corner, a saddled horse tied at the rail in front. '
               'Red brick, white trim, brown horse.'),
  office=dict(type='BUILDING_HZ_EXPRESS_RELAY_STATION', name='Express Relay Station',
              eff=[('CommerceChanges', commerce(3)), ('BonusYieldModifiers', bym(PON_B, c=5))],
              pedia="Of the roughly 190 stations of the Pony Express, about 157 were relay stations. At a relay "
                    "station a keeper had fresh horses ready, so that a rider could change mounts at once and ride "
                    "on with the mail, and at the larger home stations one rider handed the mail to the next. The "
                    "company kept more than four hundred horses for the line, chosen for speed and endurance. "
                    "Many stations stood alone in open country, a long way from any town, and building, stocking and "
                    "manning them across half a continent was one of the reasons why the express lost money.",
              strategy="An office of Russell, Majors and Waddell: more gold, and more commerce from the firm's "
                       "Saddles and Paper.",
              icon='A low log cabin and a rail corral on an open prairie, a fresh horse saddled at the gate. Brown '
                   'logs, dry grass, wide blue sky.'),
  unit=dict(type='UNIT_HZ_PONY_EXPRESS_RIDER', name='Express Rider', art='ART_DEF_UNIT_MERCHANT', space=False,
            pedia="A rider of the Pony Express, one of about eighty young horsemen who carried the mail between "
                  "the stations of the trail at a gallop.",
            help='Spreads Russell, Majors and Waddell to a city that has Saddles or Paper.',
            icon='A young rider in a flannel shirt and a wide hat on a running horse, a leather mail pouch across the '
                 'saddle. Brown, red shirt, dust.'))

# ------------------------------------------------------------------------- 36 Atlantic Telegraph Company (Industrial)
ATC_B = ['BONUS_COPPER_WIRES', 'BONUS_NEWSPAPERS']
C(key='ATLANTIC_TELEGRAPH', tga=36, name='Atlantic Telegraph Company', bonuses=ATC_B,
  tech='TECH_HZ_SUBMARINE_CABLES', fallback='TECH_TELEGRAPH', cats=EARTH,
  gp=['UNIT_GREAT_ENGINEER', 'UNIT_SCIENTIST'], res_names='Copper Wires or Newspapers',
  corp=dict(maint=100, hqc=(4, 0, 0), com=(100, 100, 0), yld=(0, 0, 0), hap=0, hea=0),
  pedia="The Atlantic Telegraph Company was formed in Britain in 1856 by the American Cyrus Field, John Watkins "
        "Brett and the engineer Charles Bright to lay a telegraph cable under the Atlantic. Its cable had a core of "
        "seven copper strands inside four layers of gutta-percha. A first attempt in 1857, with the warships "
        "Agamemnon and Niagara, failed. In 1858 the two ships met in mid-ocean, joined the cable and laid it to "
        "Trinity Bay in Newfoundland and to Valentia Island in Ireland, and on 16 August Queen Victoria's message "
        "of 98 words went through, taking sixteen hours. Three weeks later the cable was dead, destroyed when the "
        "chief electrician, Wildman Whitehouse, applied too high a voltage. In 1866 the giant steamship Great "
        "Eastern laid a lasting cable from Valentia to Heart's Content and recovered the cable lost the year "
        "before. The company was later merged with the Anglo-American Telegraph Company, formed after the failure "
        "of 1865.",
  glyph='A coil of cable crossing a wavy line of sea with a small lightning stroke, in dark red on a white round '
        'badge. Shape: cable and wave; colour: dark red.',
  hq=dict(type='BUILDING_HZ_VALENTIA_CABLE_STATION', name='Valentia Cable Station', pop=10,
          eff=[('CommerceChanges', commerce(2, 3))],
          pedia="Valentia Island, off the south-west coast of Ireland, was the eastern end of the Atlantic cable. In "
                "August 1858 the Agamemnon brought the cable ashore there, and in July 1866 the Great Eastern paid "
                "out the lasting cable from Valentia to Heart's Content in Newfoundland. In the station the cable "
                "ended in the instruments of the telegraph clerks, who read the faint signals from America on "
                "sensitive galvanometers, such as the mirror galvanometer of William Thomson, and wrote them down "
                "letter by letter for the telegraph lines and the newspapers of Europe.",
          strategy="Founds the Atlantic Telegraph Company. A Great Engineer or a Great Scientist builds it in a city of "
                   "at least ten citizens once you know Submarine Cables; the company turns each Copper Wires or "
                   "Newspapers in its cities into gold and research.",
          icon='A long whitewashed station building on a green island shore, a cable trench running from the beach '
               'to its door, a steamship on the grey sea. White, green, grey.'),
  office=dict(type='BUILDING_HZ_CABLE_TELEGRAM_OFFICE', name='Cable Telegram Office',
              eff=[('CommerceChanges', commerce(1, 2)), ('BonusYieldModifiers', bym(ATC_B, c=5))],
              pedia="A cable office took in messages for the other side of the ocean and charged by the word, so "
                    "senders learned to write in the fewest words possible. The cable carried one message at a "
                    "time, signal by signal, through a single copper core, and every word that crossed the ocean had "
                    "to be read by a clerk at the far end and written out again. Prices on the Atlantic cable were "
                    "very high at first, and its first customers were governments, banks, shipping firms and "
                    "newspapers, for whom news from across the ocean in hours instead of weeks was worth the price.",
              strategy="An office of the Atlantic Telegraph Company: more gold and research, and more commerce from "
                       "the company's Copper Wires and Newspapers.",
              icon='A Victorian telegraph counter with brass sounders and a clerk writing a telegram form, a large map '
                   'of the Atlantic on the wall. Brass, dark wood, paper white.'),
  unit=dict(type='UNIT_HZ_TELEGRAPH_COMPANY_AGENT', name='Telegraph Company Agent',
            art='ART_DEF_UNIT_CEO_MOONBEAN_EXECUTIVE', space=False,
            pedia="An agent of the Atlantic Telegraph Company, sent out to open cable offices and to sign up the "
                  "banks, merchants and newspapers that paid for the messages.",
            help='Spreads the Atlantic Telegraph Company to a city that has Copper Wires or Newspapers.',
            icon='A Victorian gentleman in a frock coat and top hat holding a short coil of cable. Black, white and '
                 'copper.'))

# ---------------------------------------------------------------------- 37 Geostationary Relay Company (Atomic)
GEO_B = ['BONUS_TRANSISTORS', 'BONUS_HZ_GEOSTATIONARY_ARC']
C(key='GEOSTATIONARY_RELAY', tga=37, name='Geostationary Relay Company', bonuses=GEO_B, tech='TECH_SATELLITES',
  cats=EARTH, gp=['UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER'], res_names='Transistors or Geostationary Arc',
  corp=dict(maint=100, hqc=(4, 0, 0), com=(0, 100, 100), yld=(0, 0, 0), hap=0, hea=0),
  pedia="In October 1945 Arthur C. Clarke proposed in the magazine Wireless World that satellites circling the "
        "Earth once a day, high above the equator, could relay radio and television around the world. At that "
        "height a satellite keeps pace with the turning Earth and seems to stand still in the sky, so a fixed dish "
        "can point at it. Syncom 2, launched on 26 July 1963, was the first satellite in a geosynchronous orbit; "
        "Syncom 3, launched on 19 August 1964, was the first geostationary one and carried television of the Tokyo Olympic "
        "Games to the United States. On 6 April 1965 Intelsat I, called Early Bird, was launched as the first "
        "commercial communications satellite in such an orbit, over the Atlantic. The Geostationary Relay Company "
        "stands for the industry that followed, which rents its channels to telephone companies and broadcasters.",
  glyph='A small satellite with two solar wings above a curved arc of the Earth, in teal on a white round badge. '
        'Shape: satellite and arc; colour: teal.',
  hq=dict(type='BUILDING_HZ_HQ_GEOSTATIONARY_RELAY', name='Geostationary Relay Company Headquarters', pop=12,
          eff=[('CommerceChanges', commerce(2, 4, 2))],
          pedia="A satellite operator sells something no one can see: the use of a transponder for a telephone "
                "trunk, a television feed or a data link, for an hour or for years. Its headquarters keeps the "
                "satellites on station with small firings of their thrusters, plans their replacement long before "
                "their fuel runs out, and coordinates the slots in the geostationary ring with other operators and "
                "states, for the ring above the equator is one circle shared by the whole world. The trade began "
                "small: Syncom 2 and Syncom 3 could each carry one telephone call or sixteen teletype links.",
          strategy="Founds the Geostationary Relay Company. A Great Scientist or a Great Engineer builds it in a city of "
                   "at least twelve citizens once you know Satellites; the company turns each Transistors or "
                   "Geostationary Arc in its cities into research and culture.",
          icon='A modern low office building with a large white dish antenna beside it pointing up at a bright star '
               'in a dusk sky. White, teal, deep blue.'),
  office=dict(type='BUILDING_HZ_SATELLITE_EARTH_STATION', name='Satellite Earth Station',
              eff=[('CommerceChanges', commerce(0, 2, 1)), ('BonusYieldModifiers', bym(GEO_B, c=5))],
              pedia="An earth station is the ground end of a satellite link: a large dish antenna that sends signals "
                    "up to the satellite and receives what comes down, with the receivers and transmitters in the "
                    "building beside it. In 1963 the Syncom 2 television tests used the station at Andover, Maine. "
                    "The first stations had huge steerable antennas and needed staff day and night; later ones grew "
                    "smaller, until a dish on a roof could receive a television satellite on its own. Early Bird, "
                    "launched in 1965, linked earth stations on both sides of the Atlantic and carried live "
                    "television of the Gemini 6 splashdown.",
              strategy="An office of the Geostationary Relay Company: more research and culture, and more commerce "
                       "from the company's Transistors and Geostationary Arc.",
              icon='A large white parabolic dish antenna on a concrete mount in a green field, aimed at the sky. White, '
                   'green, pale blue.'),
  unit=dict(type='UNIT_HZ_RELAY_COMPANY_AGENT', name='Relay Company Agent', art='ART_DEF_UNIT_CEO_MOONBEAN_EXECUTIVE',
            space=False,
            pedia="A sales engineer of the Geostationary Relay Company, sent to build earth stations and to sell "
                  "satellite channels to telephone companies and broadcasters.",
            help='Spreads the Geostationary Relay Company to a city that has Transistors or Geostationary Arc.',
            icon='A woman in a 1960s business suit holding a rolled antenna drawing, a dish antenna behind her. Grey '
                 'suit, white dish, teal sky.'))

# ------------------------------------------------------------------- 38 Asteroid Prospecting Company (Information)
AST_B = ['BONUS_METALLIC_ASTEROID', 'BONUS_HZ_CARBONACEOUS_ASTEROID', 'BONUS_HZ_MINIMOON']
C(key='ASTEROID_PROSPECTING', tga=38, name='Asteroid Prospecting Company', bonuses=AST_B,
  tech='TECH_ASTEROID_MINING', cats=SOL, gp=['UNIT_GREAT_ENGINEER', 'UNIT_MERCHANT'],
  res_names='Metallic Asteroid, Carbonaceous Asteroid or Minimoon',
  corp=dict(maint=25, hqc=(2, 0, 0), com=(100, 0, 0), yld=(0, 200, 0), hap=0, hea=0),
  pedia="Asteroids are leftover building blocks of the planets, and some hold what a space economy needs. "
        "Carbon-rich C-type asteroids carry a high abundance of water; metallic M-type asteroids may hold up to ten "
        "times as much metal as the stony S-types. Samples have come home: from Itokawa with the Japanese probe "
        "Hayabusa in 2010, 5.4 grams from Ryugu with Hayabusa2 in December 2020, and about 121 grams from Bennu "
        "with OSIRIS-REx in September 2023. The probe Psyche, launched in October 2023, is on its way to a "
        "metal-rich asteroid. In 2012 and 2013 two private companies set out to mine asteroids; within a few years "
        "one had wound down and the other had turned to building spacecraft engines. The Asteroid Prospecting "
        "Company takes up their plan: it surveys small worlds, files claims and sells their metal, carbon and ice.",
  glyph='A lumpy grey asteroid with a small pick crossed over it, in silver on a dark blue round badge. Shape: '
        'asteroid and pick; colour: silver.',
  hq=dict(type='BUILDING_HZ_HQ_ASTEROID_PROSPECTING', name='Asteroid Prospecting Company Headquarters', pop=12,
          eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(6))],
          pedia="A prospecting company lives on information. Its headquarters keeps the catalogue of small bodies "
                "that pass near enough to reach, with their orbits, their spectra and the samples taken from them, "
                "and decides which are worth a visit. Water-bearing bodies come first, because water means "
                "propellant and air close to where they are needed; metal-rich bodies follow, for building in space "
                "rather than for shipping home. Survey is slow work: the probe OSIRIS-REx was launched in "
                "September 2016 and brought its sample of the asteroid Bennu home only in September 2023.",
          strategy="Founds the Asteroid Prospecting Company. A Great Engineer or a Great Merchant builds it in a city "
                   "of at least twelve citizens, on Earth or in space, once you know Asteroid Mining; the company "
                   "turns each Metallic Asteroid, Carbonaceous Asteroid or Minimoon in its cities into production and "
                   "gold, its executives travel into space, and its upkeep stays low in the largest cities.",
          icon='A control room wall filled with a glowing map of asteroid orbits around the Sun, a sample capsule on '
               'a pedestal in front. Dark blue, amber lines, silver capsule.'),
  office=dict(type='BUILDING_HZ_ASTEROID_ASSAY_OFFICE', name='Asteroid Assay Office',
              eff=[('YieldChanges', yields(0, 3)), ('BonusYieldModifiers', bym(AST_B, p=5))],
              pedia="An assay office tests ore samples, measures their metal and water, and records claims. Out among the small worlds it also watches the sky "
                    "nearer home: now and then the Earth captures a tiny asteroid for a while, a minimoon, as it did "
                    "the body called 2006 RH120, which circled the Earth from July 2006 to July 2007 before it "
                    "escaped again; another, 2020 CD3, was discovered in February 2020 while it circled the Earth. "
                    "Such visitors are the cheapest asteroids of all to reach, and an assay office keeps a watch for "
                    "them.",
              strategy="An office of the Asteroid Prospecting Company: more production, and more production from the "
                       "company's Metallic Asteroid, Carbonaceous Asteroid and Minimoon.",
              icon='A gloved hand holding a cut asteroid sample that shows bright metal grains in dark stone, a '
                   'spectrometer screen behind. Dark grey, bright metal, green trace.'),
  unit=dict(type='UNIT_HZ_ASTEROID_PROSPECTOR', name='Asteroid Prospector', art='ART_DEF_UNIT_HZ_EMIGRANT_LINER',
            space=True,
            pedia="A prospector of the Asteroid Prospecting Company, travelling by shuttle between Earth and the "
                  "colonies to stake new claims and open assay offices.",
            help='Spreads the Asteroid Prospecting Company to a city that has Metallic Asteroid, Carbonaceous '
                 'Asteroid or Minimoon. Can travel between Earth and space.',
            icon='A small white shuttle with a silver asteroid emblem on its tail, a lumpy asteroid behind it. White, '
                 'silver, dark blue.'))

# ------------------------------------------------------------------------------------ 39 Cycler Lines (Transhuman)
CYC_B = ['BONUS_HZ_LOW_ENERGY_CORRIDOR', 'BONUS_HZ_LAGRANGE_POINT']
C(key='CYCLER_LINES', tga=39, name='Cycler Lines', bonuses=CYC_B, tech='TECH_ASTROGATION_CONSTELLATION', cats=SOL,
  gp=['UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_ENGINEER'], res_names='Low-Energy Corridor or Lagrange Point',
  corp=dict(maint=20, hqc=(2, 0, 0), com=(200, 0, 0), yld=(0, 100, 0), hap=0, hea=0),
  pedia="A cycler is a spacecraft on a path that meets two worlds again and again without stopping: it swings past "
        "the Earth, coasts to Mars, swings past Mars and comes back, year after year, so that a large, well-shielded "
        "ship never has to brake or refuel, and small craft carry people and freight to and from it as it passes. "
        "Such orbits between Earth and Venus were studied in 1969, and cyclers between Earth and "
        "Mars were worked out and confirmed at the Jet Propulsion Laboratory in 1985. Slow freight takes another "
        "road: in 1991 the Japanese probe Hiten reached the Moon on a low-energy path, and later the Genesis "
        "mission of 2001 to 2003 used the pathways around the Lagrange points that are called the Interplanetary "
        "Transport Network. Cycler Lines runs the fast ships and the slow freighters alike.",
  glyph='Two small circles, one blue and one red, joined by a looping orbit line, in white on a dark violet round '
        'badge. Shape: the loop; colour: white on violet.',
  hq=dict(type='BUILDING_HZ_HQ_CYCLER_LINES', name='Cycler Lines Headquarters', pop=14,
          eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(10))],
          pedia="A cycler line keeps its timetable for decades, because the planets set it: the cyclers pass each "
                "world on dates fixed by their orbits, and a missed connection waits for the next pass. The "
                "headquarters sells berths and cargo space years ahead, plans the taxi flights that meet each "
                "passing cycler, and routes slow freight along low-energy paths that save fuel at the cost of time, "
                "for cargo that is in no hurry. On the Earth-Mars cyclers worked out in 1985 the crossing between "
                "the planets took about 146 days.",
          strategy="Founds Cycler Lines. A Great Admiral or a Great Engineer builds it in a city of at least fourteen "
                   "citizens, on Earth or in space, once you know Astrogation Constellation; the line turns each "
                   "Low-Energy Corridor or Lagrange Point in its cities into gold and production, its executives "
                   "travel into space, and its upkeep stays low in the largest cities.",
          icon='A large rotating cycler ship with a ring of habitat modules passing a reddish planet, a small taxi '
               'craft rising to meet it. Silver, rust red, black space.'),
  office=dict(type='BUILDING_HZ_CYCLER_BOOKING_OFFICE', name='Cycler Booking Office',
              eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
                   ('BonusYieldModifiers', bym(CYC_B, c=5))],
              pedia="A booking office sells passage on the passing cyclers and space on the slow freighters. Its "
                    "board shows the next encounters of each cycler with the city's world, the taxi flights that "
                    "meet them and the transfer windows of the low-energy routes. Travellers book months ahead; "
                    "freight is weighed, priced by mass and speed, and sent on the cheapest path that arrives in "
                    "time. Slow paths can be very cheap: the low-energy route that engineers of the Jet Propulsion "
                    "Laboratory found in 1991 for the Japanese probe Hiten took five months to reach the Moon "
                    "instead of three days, and saved much of the fuel.",
              strategy="An office of Cycler Lines: more production and gold, and more commerce from the line's "
                       "Low-Energy Corridor and Lagrange Point.",
              icon='A departure board showing looping orbit diagrams and countdowns above a waiting hall with a window '
                   'on a planet. Amber board, violet hall, blue planet.'),
  unit=dict(type='UNIT_HZ_CYCLER_LINES_AGENT', name='Cycler Lines Agent', art='ART_DEF_UNIT_HZ_EMIGRANT_LINER',
            space=True,
            pedia="An agent of Cycler Lines, travelling between the cities of Sol to sell passage and freight "
                  "contracts and to open booking offices.",
            help='Spreads Cycler Lines to a city that has Low-Energy Corridor or Lagrange Point. Can travel between '
                 'Earth and space.',
            icon='A small white shuttle with a violet looping-orbit emblem on its tail, a large cycler ship behind '
                 'it. White, violet, black.'))


# ====================================================================================== EMIT (FC's code)
def esc(s):
    """'&' becomes 'and' except in numeric character entities (&#233;)"""
    return re.sub(r'&(?!#\d+;)', 'and', s)


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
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


def entry(elem, L, ind=2):
    out = ['\t' * ind + '<%s>' % elem]
    for tag, v in L:
        emit_value(out, ind + 1, tag, v)
    out.append('\t' * ind + '</%s>' % elem)
    return out


def cats(c):
    return [('MapCategoryType', x) for x in c]


def corp_type(c):
    return 'CORPORATION_HZ_' + c['key']


def plain_list(child, vals):
    return ('list', child, list(vals))


def corporation_xml(c):
    k = c['corp']
    t = corp_type(c)
    L = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('TechPrereq', 'NONE'), ('iHealth', k['hea']), ('iHappiness', k['hap'])]
    if k.get('mil'):
        L.append(('iMilitaryProductionModifier', k['mil']))
    L += [('iSpread', 50), ('iSpreadFactor', 200), ('iSpreadCost', 50), ('iMaintenance', k['maint']),
          ('iTGAIndex', c['tga']), ('PrereqBonuses', [('BonusType', b) for b in c['bonuses']]),
          ('HeadquarterCommerces', plain_list('iHeadquarterCommerce', k['hqc'])), ('BonusProduced', 'NONE'),
          ('CommercesProduced', plain_list('iCommerceProduced', k['com'])),
          ('YieldsProduced', plain_list('iYieldProduced', k['yld'])),
          ('Button', 'Art/Interface/Buttons/Horizons/hz_corp_%s.dds' % c['key'].lower()),
          ('MovieFile', 'NONE'), ('MovieSound', 'NONE'), ('Sound', 'AS2D_BUILD_BANK')]   # order = the schema's
    return entry('CorporationInfo', L)


def hq_xml(c):
    h = c['hq']
    t = h['type']
    L = [('Type', t), ('iMaxGlobalInstances', 1), ('MapCategoryTypes', cats(c['cats'])),
         ('SpecialBuildingType', 'SPECIALBUILDING_CORPORATION_HQ'),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', 'ADVISOR_ECONOMY'), ('ArtDefineTag', 'ART_DEF_' + t),
         ('ConstructSound', 'AS2D_BUILD_BANK'), ('fVisibilityPriority', 1), ('PrereqTech', hq_tech(c)),
         ('iCost', -1),     # = the engine default when absent (CvBuildingInfo.cpp 2119): never built by production;
         ('iPrereqPopulation', h['pop'])]     # a Great Person still can (CvUnit::canConstruct -> bIgnoreCost)
    L += h['eff']
    L += [('GreatPeopleUnitType', c['gp'][0]), ('iGreatPeopleRateChange', 1),
          ('FoundsCorporation', corp_type(c)), ('GlobalCorporationCommerce', corp_type(c)), ('iAsset', 8),
          ('Flavors', flavors([('GOLD', 10)])), ('iConquestProb', 100), ('bNukeImmune', 1)]
    return entry('BuildingInfo', L)


def office_xml(c):
    o = c['office']
    t = o['type']
    L = [('Type', t), ('MapCategoryTypes', cats(c['cats'])), ('SpecialBuildingType', 'SPECIALBUILDING_CORPORATION'),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', 'ADVISOR_ECONOMY'), ('ArtDefineTag', 'ART_DEF_' + t),
         ('ConstructSound', 'AS2D_BUILD_BANK'), ('fVisibilityPriority', 1), ('PrereqTech', hq_tech(c)),
         ('PrereqCorporation', corp_type(c)),
         ('iCost', office_cost(c)), ('iCostSizeModifier', 1), ('iCostCountModifier', 1),
         ('iCostMaterialsModifier', 1), ('iCostComplexityModifier', 1), ('iHurryCostModifier', 100)]
    L += o['eff']
    L += [('iAsset', 8), ('Flavors', flavors([('GOLD', 10)])), ('iConquestProb', 100), ('bNukeImmune', 1)]
    return entry('BuildingInfo', L)


EXEC_SUB = ['UNITCOMBAT_PACIFIST', 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_SPECIES_HUMAN', 'UNITCOMBAT_MOTILITY_FOOT',
            'UNITCOMBAT_QUALITY_PATHETIC', 'UNITCOMBAT_GROUP_PARTY', 'UNITCOMBAT_SIZE_MEDIUM',
            'UNITCOMBAT_HEALS_AS_PEOPLE']


def unit_xml(c):
    u = c['unit']
    t = u['type']
    L = [('Type', t), ('iInstanceCostModifier', 10), ('Special', 'SPECIALUNIT_PEOPLE'),
         ('Combat', 'UNITCOMBAT_EXECUTIVE'), ('SubCombatTypes', [('SubCombatType', s) for s in EXEC_SUB]),
         ('Domain', 'DOMAIN_LAND'), ('MapCategoryTypes', cats(c['cats']))]
    if u['space']:
        L.append(('TerrainImpassableTypes', [('TerrainType', 'TERRAIN_SUN')]))
    L += [('DefaultUnitAI', 'UNITAI_MISSIONARY'), ('Description', 'TXT_KEY_' + t),
          ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Help', 'TXT_KEY_' + t + '_HELP'),
          ('Advisor', 'ADVISOR_ECONOMY')]
    if u['space']:
        L += [('bCanMoveAllTerrain', 1), ('bCanMoveImpassable', 1), ('bIgnoreTerrainCost', 1)]
    L += [('UnitAIs', [('UnitAI', [('UnitAIType', 'UNITAI_MISSIONARY'), ('bUnitAI', 1)])]),
          ('CorporationSpreads', [('CorporationSpread', [('CorporationType', corp_type(c)),
                                                         ('iCorporationSpread', 40)])]),
          ('PrereqCorporation', corp_type(c)),
          ('PrereqAndBuildings', [('BuildingType', c['hq']['type'])]),
          ('iCost', exec_cost(c)), ('iAdvancedStartCost', -1), ('iBaseUpkeep', 1),
          ('iMoves', 4 if u['space'] else 2), ('iAsset', 1),
          ('UnitMeshGroups', [('iGroupSize', 1), ('fMaxSpeed', 1.75), ('fPadTime', 1), ('iMeleeWaveSize', 1),
                              ('iRangedWaveSize', 1),
                              ('UnitMeshGroup', [('iRequired', 1), ('EarlyArtDefineTag', 'ART_DEF_' + t),
                                                 ('LateArtDefineTag', 'ART_DEF_' + t)])]),
          ('FormationType', 'FORMATION_TYPE_DEFAULT')]
    return entry('UnitInfo', L)


# Unit art: every model, animation and shadow is a live one (FC's three clones); Type and Button are new.
ART_CLONES = {
    'ART_DEF_UNIT_MERCHANT': [
        ('fScale', 0.44), ('fInterfaceScale', 0.8), ('NIF', 'Art/Units/GreatPeople/Merchant/GreatMerchantAncient.nif'),
        ('KFM', 'Art/Units/GreatPeople/Merchant/GreatMerchantAncient.kfm'),
        ('SHADERNIF', 'Art/Units/GreatPeople/Merchant/GreatMerchantAncient_FX.nif'),
        ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/GreatMerchantShadow.nif'),
                       ('ShadowAttachNode', 'BIP Pelvis'), ('fShadowScale', 1.0)]),
        ('fBattleDistance', 0.35), ('fRangedDeathTime', 0.31), ('TrainSound', 'AS2D_UNIT_BUILD_UNIT')],
    'ART_DEF_UNIT_CEO_MOONBEAN_EXECUTIVE': [
        ('fScale', 0.44), ('fInterfaceScale', 1.0), ('NIF', 'Art/units/Vincentz_Corporations/Executive/CEO.nif'),
        ('KFM', 'Art/Units/CEO/CEO.kfm'), ('SHADERNIF', 'Art/units/Vincentz_Corporations/Executive/CEO.nif'),
        ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/UnitShadow.nif'),
                       ('ShadowAttachNode', 'BIP Pelvis'), ('fShadowScale', 1.0)]),
        ('fBattleDistance', 0.35), ('fRangedDeathTime', 0.31), ('TrainSound', 'AS2D_UNIT_BUILD_UNIT')],
    'ART_DEF_UNIT_HZ_EMIGRANT_LINER': [
        ('fScale', 0.35), ('fInterfaceScale', 1.0), ('bActAsAir', 1), ('NIF', 'Art/Units/spacecraft_settler/shuttle.nif'),
        ('KFM', 'Art/Units/Gunship/GunShip.kfm'), ('SHADERNIF', 'Art/Units/spacecraft_settler/shuttle.nif'),
        ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/StealthBomberShadow.nif'),
                       ('ShadowAttachNode', 'BIP Pelvis'), ('fShadowScale', 0.5)]),
        ('iDamageStates', 4), ('fBattleDistance', 0.35), ('fRangedDeathTime', 0.31), ('bSmoothMove', 1),
        ('fBankRate', 0.35), ('TrainSound', 'AS2D_UNIT_BUILD_UNIT'), ('PatrolSound', 'AS3D_UN_JET_PATROL'),
        ('SelectionSound', 'AS3D_UN_JET_COMMAND_PATROL'), ('ActionSound', 'AS3D_UN_JET_COMMAND_PATROL')],
}


def unit_art_xml(c):
    u = c['unit']
    i = u['type'][len('UNIT_HZ_'):].lower()
    L = [('Type', 'ART_DEF_' + u['type']), ('Button', 'Art/Interface/Buttons/Horizons/hz_%s.dds' % i)]
    L += ART_CLONES[u['art']]
    out = ['\t\t<!-- %s: clone of %s (live model), new Type and Button only -->' % (u['name'], u['art'])]
    return out + entry('UnitArtInfo', L)


GP_ORDER = ['UNIT_MERCHANT', 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_GENERAL']


def gp_merges():
    lists = {}
    for c in CORPS:
        for g in c['gp']:
            lists.setdefault(g, []).append(c['hq']['type'])
    out = []
    for g in GP_ORDER:
        if g in lists:
            out += entry('UnitInfo', [('Type', g), ('Buildings', [('BuildingType', b) for b in lists[g]]),
                                      ('FormationType', 'FORMATION_TYPE_DEFAULT')])
    return out, lists


def text_entries():
    out = []
    for c in CORPS:
        t = 'TXT_KEY_' + corp_type(c)
        out += [(t, c['name']), (t + '_PEDIA', c['pedia'])]
        for part in (c['hq'], c['office']):
            k = 'TXT_KEY_' + part['type']
            out += [(k, part['name']), (k + '_PEDIA', part['pedia']), (k + '_STRATEGY', part['strategy'])]
        u = c['unit']
        k = 'TXT_KEY_' + u['type']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def doc(comment, root, schema, inner, body):
    return '\n'.join(["<?xml version='1.0' encoding='UTF-8'?>", '<!-- %s -->' % comment,
                      '<%s xmlns="x-schema:../../XML/Schema/%s">' % (root, schema), '\t<%s>' % inner]
                     + body + ['\t</%s>' % inner, '</%s>' % root, ''])


def plain(s):
    return re.sub(r'&#233;', 'e', s)


def main():
    mod = os.path.join(JC, 'Modules', 'Horizons')
    body = []
    for c in CORPS:
        body += corporation_xml(c)
    write(os.path.join(mod, 'Horizons_JC_CIV4CorporationInfo.xml'),
          doc('Horizons module, batch JC (round 11 "Grandeur"): nine corporations, iTGAIndex 31-39, prereq bonuses '
              'disjoint from every other corporation. Generated by _work/gen_jc.py',
              'Civ4CorporationInfo', 'C2C_CIV4GameInfoSchema.xml', 'CorporationInfos', body))
    body = []
    for c in CORPS:
        body += hq_xml(c) + office_xml(c)
    write(os.path.join(mod, 'Horizons_JC_CIV4BuildingInfos.xml'),
          doc('Horizons module, batch JC: the headquarters (built by a Great Person, no iCost) and the office of each '
              'corporation. Generated by _work/gen_jc.py',
              'Civ4BuildingInfos', 'C2C_CIV4BuildingsSchema.xml', 'BuildingInfos', body))
    body = []
    for c in CORPS:
        body += unit_xml(c)
    write(os.path.join(mod, 'Horizons_JC_CIV4UnitInfos.xml'),
          doc('Horizons module, batch JC: one executive per corporation (FC pattern; the two space firms\' executives '
              'move like the Emigrant Liner). Generated by _work/gen_jc.py',
              'Civ4UnitInfos', 'C2C_CIV4UnitSchema.xml', 'UnitInfos', body))
    merges, gpl = gp_merges()
    write(os.path.join(mod, 'zDepend_Horizons_JC_CIV4UnitInfos.xml'),
          doc('Horizons module, batch JC: Great Person merge entries - Type + Buildings (lists are united with the '
              'live ones, CvUnitInfo.cpp 5116) + restated FormationType. They let these Great People build the JC '
              'headquarters, which founds the corporations. Generated by _work/gen_jc.py',
              'Civ4UnitInfos', 'C2C_CIV4UnitSchema.xml', 'UnitInfos', merges))
    art = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch JC: executive art defines. Every model, animation and shadow is a live one; '
           'only the buttons are new. Generated by _work/gen_jc.py -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for c in CORPS:
        art += unit_art_xml(c)
    art += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(mod, 'Horizons_JC_CIV4ArtDefines_Unit.xml'), '\n'.join(art))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(JC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_JC_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['id\tkind\tsubject\tbrief']
    for c in CORPS:
        cid = 'hz_corp_' + c['key'].lower()
        rows.append('\t'.join((cid, 'icon', plain(c['name']) + ' (corporation button)',
                               'The company emblem, as in its glyph: ' + c['glyph'] +
                               ' Corporation button: one bold image, readable at 64 px; no text.')))
        rows.append('\t'.join((cid, 'glyph', plain(c['name']) + ' (font glyph, corporation TGA %d: cells %d and %d)'
                               % (c['tga'], 8650 + 2 * c['tga'], 8651 + 2 * c['tga']),
                               c['glyph'] + ' Two pictures at 20 px and 16 px: the badge, and the same badge with a '
                               'small gold star top right (headquarters), like the live corporation cells.')))
        for part, what in ((c['hq'], 'headquarters'), (c['office'], 'office')):
            rows.append('\t'.join(('hz_' + part['type'][len('BUILDING_HZ_'):].lower(), 'icon', part['name'],
                                   part['icon'] + ' Button icon (%s): one bold silhouette, readable at 64 px; no text.'
                                   % what)))
        u = c['unit']
        rows.append('\t'.join(('hz_' + u['type'][len('UNIT_HZ_'):].lower(), 'icon', u['name'],
                               u['icon'] + ' Unit button: one figure or craft, readable at 64 px; no text.')))
    write(os.path.join(JC, 'art_JC.tsv'), '\n'.join(rows) + '\n')

    items = ['key\ttga\tname\ttech\tcost_col\toffice\texec\tbonuses\tgp\tcats']
    for c in CORPS:
        items.append('\t'.join(map(str, (c['key'], c['tga'], plain(c['name']), hq_tech(c), cost_col(hq_tech(c)),
                                         office_cost(c), exec_cost(c), ' '.join(c['bonuses']), ' '.join(c['gp']),
                                         'SOL' if c['cats'] == SOL else 'EARTH'))))
    write(os.path.join(HERE, 'items_JC.tsv'), '\n'.join(items) + '\n')

    print('written: %d corporations, %d buildings, %d units, %d merge entries, %d text entries, %d art rows'
          % (len(CORPS), 2 * len(CORPS), len(CORPS), len(gpl), len(text_entries()), len(rows) - 1))
    for c in CORPS:
        print('  TGA %d %-28s %-32s cc %3d office %5d exec %4d  %s  GP %s' % (
            c['tga'], plain(c['name']), hq_tech(c), cost_col(hq_tech(c)), office_cost(c), exec_cost(c),
            ' '.join(b[6:].lower() for b in c['bonuses']), '/'.join(g[5:].lower() for g in c['gp'])))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d, not yet placed by the plan)' % (t, cost_col(t)))
    for t in FALLBACKS:
        print('FALLBACK: %s used (the final plan lacks the draft technology)' % t)


if __name__ == '__main__':
    main()
