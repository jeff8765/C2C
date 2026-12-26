# -*- coding: ascii -*-
"""Generator for Horizons batch RF (round 11 "Grandeur"): the thread "the Forum" - politics and participation.

    python gen_rf.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RF_CIV4BuildingInfos.xml       9 ordinary buildings (2 for space cities), 4 World Wonders,
                                                             1 National Wonder (the capstone)
  Modules\\Horizons\\Horizons_RF_CIV4UnitInfos.xml           1 unit (a clone of a live unit with a short edit list)
  Modules\\Horizons\\Horizons_RF_CIV4ArtDefines_Unit.xml     the unit's art define (live model, own button)
  XML\\GameText\\Modules\\Horizons\\Horizons_RF_CIV4GameText.xml   buildings, unit and the four texts of the 8 techs
  techs_RF.tsv, art_RF.tsv, rehome_RF.tsv, gp_names_RF.tsv, hints_RF.json
No zDepend file: no upgrade edge leads into the new unit.
Edit here and re-run; never hand-edit the generated files. notes_RF.md is written by hand.
Pattern: round 11 batch RY (itself from round 8 CL and MB).

Prices (ROUND11_GUIDE 4.2): read at EVERY run from content\\r11\\TECH_PLAN_R11.tsv (rows thread RF, round 11:
`cost_col`); a technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live
technologies of its draft era, and one line `PROVISIONAL: <type>` is printed. House rule at cost_col
(content\\r8\\cost_levels_r8.tsv rule_REG / rule_NW / rule_WW; units: median_unit).
"""
import collections, copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RF = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RF))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PLAN_BY_THREAD = os.path.join(R11, 'weave', 'plan_by_thread_r11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'RF'
TRADITION = 'PROMOTION_HZ_TRADITION_FORUM'   # the capstone's free promotion; batch NA writes it (ROUND11_GUIDE 3.1)


def tradition_known():
    """True once the promotion exists (installed game or a staged batch's PromotionInfos): until then the
    FreePromoTypes block is left out, because the validator refuses an unknown identifier (rule of 2026-11-28:
    staging/NA did not exist yet). Re-run this generator after NA is staged."""
    if TRADITION in set(R.get('types') or []):
        return True
    stg = os.path.dirname(RF)
    for b in os.listdir(stg):
        d = os.path.join(stg, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if f.endswith('PromotionInfos.xml'):
                if ('<Type>%s</Type>' % TRADITION) in io.open(os.path.join(d, f), encoding='utf-8', errors='replace').read():
                    return True
    return False


USE_TRADITION = tradition_known()


# ====================================================================================== plan / draft / prices
def read_tsv(path):
    if not os.path.isfile(path):
        return []
    lines = io.open(path, encoding='utf-8').read().splitlines()
    if not lines:
        return []
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def plan_rows():
    """round-11 rows of this thread from the plan (TECH_PLAN_R11.tsv, else weave\\plan_by_thread_r11.tsv)"""
    for path in (PLAN, PLAN_BY_THREAD):
        rows = [r for r in read_tsv(path) if r.get('thread') == THREAD and r.get('round', '11') == '11'
                and r.get('type', '').startswith('TECH_')]
        if rows:
            return dict((r['type'], r) for r in rows), path
    return {}, None


PLAN_RF, PLAN_SRC = plan_rows()
DRAFT_RF = collections.OrderedDict((r['type'], r) for r in read_tsv(DRAFT)
                                   if r.get('batch') == THREAD and r.get('priority') == 'must')
DRAFT_ALL = dict((r['type'], r) for r in read_tsv(DRAFT))


def era_key(s):
    s = (s or '').strip().upper()
    return 'C2C_ERA_GALACTIC' if s == 'STELLAR' else ('C2C_ERA_' + s)


def era_middle_cols():
    d = collections.defaultdict(list)
    for t, v in R['techs'].items():
        if v.get('enabled') and v.get('era'):
            d[v['era']].append(v['x'])
    out = {}
    for e, l in d.items():
        l.sort()
        out[e] = l[(len(l) - 1) // 2] if len(l) % 2 else (l[len(l) // 2 - 1] + l[len(l) // 2]) // 2
    return out


ERA_MID = era_middle_cols()
PROVISIONAL = []


ERA_ORDER = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
             'NANOTECH', 'TRANSHUMAN', 'STELLAR']


def our_techs():
    """the thread's technologies: the draft's must rows plus any plan row of the thread (a placed spare), in era
    order, then plan column (draft order inside an era for rows the plan does not hold yet). The plan is written
    era by era (2026-11-28: only some eras placed), so a must row missing from the plan is NOT taken as dropped
    until the plan is complete - see notes_RF.md 2."""
    order = list(DRAFT_RF) + [t for t in PLAN_RF if t not in DRAFT_RF]

    def key(t):
        row = PLAN_RF.get(t) or DRAFT_ALL[t]
        era = ERA_ORDER.index((row.get('era') or '').upper())
        x = float(PLAN_RF[t]['x_new']) if t in PLAN_RF and PLAN_RF[t].get('x_new') else None
        return (era, order.index(t) if x is None else -1, x or 0)
    return sorted(order, key=key)


def tech_cost_col(t):
    if t in PLAN_RF and PLAN_RF[t].get('cost_col'):
        return int(float(PLAN_RF[t]['cost_col']))
    if t in DRAFT_ALL:
        c = ERA_MID[era_key(DRAFT_ALL[t]['era'])]
        if t not in PROVISIONAL:
            PROVISIONAL.append(t)
        return c
    return int(R['techs'][t]['x'])             # a live technology: its frozen cost column


def levels():
    out = {}
    for r in read_tsv(LEVELS):
        if not r.get('cost_col', '').strip():
            continue
        c = int(float(r['cost_col']))
        if c not in out:
            out[c] = r
        elif not out[c].get('median_unit') and r.get('median_unit'):
            out[c]['median_unit'] = r['median_unit']
    return out


LEVELS_BY_COL = levels()


def cost(e):
    """the house rule at the most advanced cost column of PrereqTech + TechTypes"""
    col = max([tech_cost_col(e['tech'])] + [tech_cost_col(t) for t in e.get('and_techs', [])])
    return int(LEVELS_BY_COL[col][RULE[e['kind']]])


def unit_cost(tech):
    col = tech_cost_col(tech)
    for c in range(col, 0, -1):                 # median_unit is empty on a few columns: nearest earlier one
        v = LEVELS_BY_COL.get(c, {}).get('median_unit')
        if v:
            return int(float(v))
    raise KeyError(tech)


def tech_name(t):
    if t in PLAN_RF:
        return PLAN_RF[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    """display names of the technologies that require t: the plan's required_by, else the draft's `to`"""
    if t in PLAN_RF:
        return [tech_name(x.split(':')[0]) for x in PLAN_RF[t].get('required_by', '').split() if x]
    names = []
    for part in DRAFT_ALL[t].get('to', '').split(';'):
        part = part.strip()
        if part:
            names.append(re.sub(r'\s*\(TECH_[A-Z0-9_]+\)\s*$', '', part))
    return names


def strategy_text(t):
    names = leads_to(t)
    if not names:
        return TECHS[t][6] + '.'
    return TECHS[t][6] + '.'   # review r11-rev-t1: no "it leads to <technology>" (REVIEW_BRIEF 5)


# ====================================================================================== XML value helpers (CL pattern)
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


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_above(n):
    """ONE-TIME big-city gate (ROUND3_GUIDE tag table): more than n citizens while it is being built"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


MC, TA, PM, PP, MP, OP, CA, IR = ('TECH_HZ_MIXED_CONSTITUTION', 'TECH_HZ_THING_ASSEMBLIES', 'TECH_HZ_PAMPHLETEERING',
                                  'TECH_HZ_POLITICAL_PARTIES', 'TECH_HZ_MASS_PETITIONS', 'TECH_HZ_OPINION_POLLING',
                                  'TECH_HZ_CITIZENS_ASSEMBLIES', 'TECH_HZ_INTERGENERATIONAL_REPRESENTATION')


def bhappy(pairs):
    """BuildingHappinessChanges: player-wide, every building of the type gives this much more happiness"""
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', n)]) for b, n in pairs])


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[MC] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', 'iHappiness:1',
    'Polybius, Histories VI.11.11, trans. W. R. Paton (Loeb Classical Library, 1923): "it was impossible even for a '
    'native to pronounce with certainty whether the whole system was aristocratic, democratic, or monarchical" '
    '(LacusCurtius text of the Loeb translation, checked 2026-11-28); the opening "that" dropped',
    "Greek thinkers sorted governments by who ruled: one man, a few or the many, and each form, they said, decayed "
    "into its corrupt twin - kingship into tyranny, aristocracy into oligarchy, democracy into the rule of the mob. "
    "Aristotle in his Politics praised a blend of oligarchy and democracy that he called polity. In the second "
    "century BC the Greek hostage Polybius, living in Rome, explained in the sixth book of his Histories why Rome "
    "had risen so fast: its consuls held the power of kings, its Senate that of the best men and its assemblies "
    "that of the people, and each checked the others, so that the mixture escaped the cycle of decay. Cicero took up "
    "the argument in On the Republic, written between 54 and 51 BC. The idea returned with Machiavelli's Discourses "
    "on Livy, Montesquieu's separation of powers in The Spirit of the Laws of 1748 and the checks and balances of the "
    "constitution of the United States, written in 1787. Modern constitutions rest on the same idea.",
    '"It was impossible even for a native to pronounce with certainty whether the whole system was aristocratic, '
    'democratic, or monarchical." - Polybius',
    "Mixed Constitution brings the Comitium and the Curia Julia, and makes every city a little happier",
    'Three linked rings, one gold, one purple and one white, balanced on a stone column like a pair of scales. Marble '
    'white, senatorial purple and gold.')
TECHS[TA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GROWTH:3;FLAVOR_MILITARY:1', '',
    "Njal's Saga (Njal on Gunnar's settlement with the namesakes; chapter 70 of the Icelandic editions), trans. George "
    'Webbe Dasent (Edinburgh, 1861), text of sagadb.org; the Old Norse "Med logum skal land byggja" also opens the '
    'Jutland Law of 1241',
    "Across the Norse world free men met in the open air to make law and settle quarrels. A thing met at a fixed "
    "place and season, often on a mound or a plain by water, under a lawspeaker who knew the law by heart. In Iceland, "
    "which had no king, the chieftains founded the Althing at Thingvellir around 930, and every summer a lawspeaker "
    "recited a third of the law from the Law Rock. Norway had its regional things such as the Gulating, the Isle of "
    "Man its Tynwald, and the English shires and hundreds their moots, where free men answered for crimes and "
    "witnessed sales of land. Further south, kings called greater assemblies of the realm: at Leon in 1188 King "
    "Alfonso IX met a curia that seated townsmen beside the bishops and nobles. The judgments of such local courts "
    "fed the common law, and the assemblies of the realm grew into the parliaments of the later Middle Ages.",
    '"With law shall our land be built up and settled, and with lawlessness wasted and spoiled." - Njal\'s Saga',
    "Thing Assemblies brings the Thing Mound and Tynwald Hill",
    'A low round grassy mound with stepped tiers under an open sky, a single standing stone on top and a ring of '
    'people below. Turf green, grey stone and pale northern sky.')
TECHS[PM] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3;FLAVOR_GOLD:1', '',
    'John Milton, Areopagitica: A Speech of Mr. John Milton for the Liberty of Unlicenc\'d Printing, to the Parlament '
    'of England (London, November 1644)',
    "A pamphlet was a few sheets folded and stitched, cheap enough for an apprentice to buy and short enough to read "
    "aloud in a tavern. In the 1520s the pamphlets of the Reformation, many of them Luther's, spread through the "
    "German lands faster than any book before them. The English Civil War brought a flood: when the censorship "
    "collapsed in 1641 thousands of tracts poured from London presses, and the bookseller George Thomason collected "
    "more than twenty thousand of them. In 1644 John Milton's Areopagitica argued against licensing books before "
    "they were printed; in 1647 soldiers and officers of the New Model Army debated at Putney who should have a vote; "
    "and in January 1776 Thomas Paine's Common Sense made the case for American independence in plain words. Cheap "
    "printed argument created a public that judged its rulers, and the newspapers of the next century grew out of it.",
    '"Give me the liberty to know, to utter, and to argue freely according to conscience, above all liberties." - '
    'John Milton',
    "Pamphleteering brings the Pamphlet Press and the Thomason Tracts",
    'A thin stitched pamphlet with a bold black title block, lying on a wooden press bed beside a composing stick. '
    'Paper cream, ink black and oak brown.')
TECHS[PP] = (
    'ADVISOR_CULTURE', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:3;FLAVOR_GROWTH:2', '',
    'James Madison, The Federalist No. 10, "The Same Subject Continued: The Union as a Safeguard Against Domestic '
    'Faction and Insurrection", New York Daily Advertiser, 22 November 1787',
    "A party is an organisation that lasts beyond one quarrel and competes for power through elections. In England "
    "the first two took shape in the Exclusion Crisis of 1679 to 1681, when those who wished to bar the Catholic "
    "Duke of York from the throne and those who defended his right called each other Whigs and Tories. In 1770 "
    "Edmund Burke defended party as a body of men united on a principle, against the charge that it was mere "
    "faction. In the United States, whose founders distrusted factions, Federalists and Republicans organised "
    "within a few years of 1789. In the nineteenth century parties became mass organisations with members, branches, "
    "newspapers, conventions and programmes, and in 1911 the sociologist Robert Michels argued that every such "
    "organisation falls under the rule of a few leaders. The one-party states of the twentieth century were built on "
    "the mass party.",
    '"Liberty is to faction what air is to fire, an aliment without which it instantly expires." - James Madison',
    "Political Parties brings the Political Club",
    'Two rosettes of ribbon, one blue and one orange, pinned side by side on a dark coat lapel. Ribbon blue, orange and '
    'black cloth.')
TECHS[MP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GROWTH:3;FLAVOR_GOLD:1', 'iHappiness:1',
    'Motto of the seal of the Society for Effecting the Abolition of the Slave Trade, adopted in 1787 and made as a '
    'jasperware medallion by Josiah Wedgwood the same year (an honest epigraph from the society\'s own emblem)',
    "In May 1787 a dozen men, most of them Quakers, met at a printing shop in the City of London and formed a society "
    "for the abolition of the slave trade. They invented most of the tools of the modern campaign: local committees, "
    "subscriptions, a newsletter of evidence, the plan of the slave ship Brookes with its packed bodies, a seal "
    "showing a kneeling African in chains, a boycott of slave-grown sugar and, above all, petitions to Parliament "
    "signed by tens of thousands. Britain abolished its slave trade in 1807 and slavery in most of its "
    "colonies in 1833. The Chartists used the same means to demand the vote for working men, presenting petitions "
    "with more than a million signatures in 1839 and more than three million in 1842, and in 1893 a petition of "
    "nearly 32,000 women in New Zealand helped win them the vote. The end of slavery and the vote for women "
    "were won by such campaigns.",
    '"Am I not a man and a brother?" - Society for Effecting the Abolition of the Slave Trade',
    "Mass Petitions brings the Campaign Committee Room and the Abolition Committee, the capstone of the Forum, and "
    "makes every city a little happier",
    'A long scroll of paper unrolling across the floor, covered with columns of tiny signatures, a quill on top. Paper '
    'white, ink brown and a red sealing-wax blob.')
TECHS[OP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:2', '',
    'Abraham Lincoln, first debate with Stephen A. Douglas, Ottawa, Illinois, 21 August 1858 (Collected Works of '
    'Abraham Lincoln, ed. Basler, vol. 3, p. 27)',
    "How can anyone know what millions of people think without asking them all? For a long time newspapers ran straw "
    "polls, counting whatever ballots readers sent in. In 1936 an American magazine mailed ten million ballots, "
    "received about 2.4 million back and predicted that the Republican Alf Landon would win the presidency; "
    "Franklin Roosevelt won by a landslide. The magazine had drawn its names from its readers, car owners and "
    "telephone users, who were richer than most voters. George Gallup's institute, questioning a far smaller sample "
    "chosen to match the country, called the winner correctly, and the method won the argument: what matters is not how many answer but how they are chosen. In Britain the "
    "Mass-Observation project, begun in 1937, recorded the everyday lives and opinions of ordinary people through "
    "volunteer diarists and observers. Exit polls, market research and the social surveys of later decades use "
    "the same methods.",
    '"Public sentiment is everything. With public sentiment, nothing can fail; without it nothing can succeed." - '
    'Abraham Lincoln',
    "Opinion Polling brings the Polling Institute",
    'A bar chart of three coloured bars on a clipboard, a pencil and a small sample of paper questionnaires fanned '
    'beside it. Paper white, chart blue and pencil yellow.')
TECHS[CA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GROWTH:3;FLAVOR_SCIENCE:2', '',
    'Thucydides, History of the Peloponnesian War II.40 (the funeral oration of Pericles), trans. Richard Crawley '
    '(1874)',
    "In Athens most offices and the council of five hundred were filled by lot, on the belief that any citizen could "
    "judge public affairs. Late in the twentieth century the idea returned. Political scientists began to gather "
    "random samples of citizens, give them balanced briefings and expert witnesses and let them deliberate in small "
    "groups before stating a view, a method called the deliberative poll, first proposed in 1988. In 2004 British "
    "Columbia drew a citizens' assembly of 160 members to study the province's voting system and propose a new one "
    "to a referendum. Ireland's Citizens' Assembly of 99 members, sitting from 2016 to 2018, recommended changing the "
    "constitution on abortion, and the voters agreed in the referendum of May 2018. France drew 150 citizens by lot "
    "for a convention on climate in 2019 and 2020. In each case the members were paid for their time, heard expert "
    "witnesses and reached their own conclusions.",
    '"Instead of looking on discussion as a stumbling-block in the way of action, we think it an indispensable '
    'preliminary to any wise action at all." - Pericles',
    "Citizens' Assemblies brings the Deliberation Hall and the Palais d'Iena",
    'A circle of mismatched chairs around a low round table with papers and a water jug, seen from above, each chair a '
    'different colour. Warm wood, many bright colours and white paper.')
TECHS[IR] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_CULTURE:3;FLAVOR_SCIENCE:3', '',
    'Edmund Burke, Reflections on the Revolution in France (London: J. Dodsley, 1790)',
    "Elections give a voice to the living, but laws on debt, climate, waste and heritage bind people not yet born. "
    "From the 1990s governments began to build institutions for them. Finland's parliament set up a Committee for the "
    "Future in 1993. Israel's Knesset had a Commissioner for Future Generations until 2006; Hungary created an ombudsman for future generations in 2008; and the Welsh "
    "Well-being of Future Generations Act of 2015 gave Wales a commissioner who advises public bodies on what they "
    "leave behind. In Japan, future design, proposed by economists in 2012, has been practised in towns such as Yahaba in "
    "Iwate, where some residents take the part of imaginary citizens of the future. In 2024 the United Nations adopted a Declaration on Future "
    "Generations. Institutions meant to last a millennium, and an assembly of the Solar System that weighs whole "
    "worlds, both need representatives for those not yet born.",
    '"A partnership not only between those who are living, but between those who are living, those who are dead, and '
    'those who are to be born." - Edmund Burke',
    "Intergenerational Representation brings the Future Design Council and the Generations Chamber for space cities",
    'A tall empty chair with a high carved back standing among ordinary seats, a faint outline of a child on its '
    'cushion. Deep blue, silver and soft white light.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('props', [])
    SPEC.append(k)


# ------------------------------------------------------------------ Mixed Constitution (Classical)
B(key='HZ_COMITIUM', kind='REG', name='Comitium', tech=MC, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 2))],
  flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+1 happy, +1 gold, +2 culture',
  pedia="The comitium of Rome was the place of assembly at the north-west corner of the Forum, an open space in "
        "front of the Senate house where the citizens gathered by their voting divisions to hear magistrates, "
        "elect officials and pass laws. On its edge stood the Rostra, the speakers' platform named after the bronze "
        "rams of ships taken at the battle of Antium in 338 BC, from which orators addressed the crowd. Roman "
        "colonies copied the arrangement of senate house and assembly place side by side, and at Cosa the curved "
        "steps of its comitium were found in front of the senate house. As Rome grew, speakers turned to address the "
        "larger crowd in the Forum, and the assembly of the centuries met on the Field of Mars outside the walls.",
  strategy="An open place of assembly beside the council house makes a city a little happier and earns culture and "
           "gold. The Curia Julia makes every one richer.",
  icon='A small round stepped open-air amphitheatre of stone beside a speakers\' platform decorated with bronze ship '
       'rams. Travertine cream, bronze green and blue sky.',
  splash=None)

B(key='HZ_CURIA_JULIA', kind='WW', name='Curia Julia', tech=MC, adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COMITIUM']))],
  eff=[('CommerceChanges', commerce(3, 0, 4))] + culture_doubling(1) +
      [('iHappiness', 2), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_COMITIUM', (0, 0, 1))]))],   # review: 1.72 x -> 1.33 x the median
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('GOLD', 3)], nuke=True,
  summary='+3 gold, +4 culture (doubles), +2 happy, every Comitium +1 culture, Great Statesman points, '
          'tourism 3; needs pop 5 and a Comitium',
  pedia="After a fire destroyed the old senate house of Rome in 52 BC, Julius Caesar began a new one on a new site "
        "in 44 BC, and Augustus completed and dedicated it in 29 BC, naming it after Caesar. The building that stands "
        "in the Forum today is the rebuilding by the emperor Diocletian after a fire in AD 283: a tall brick hall "
        "with a plain front, a floor of coloured marble and low steps along the side walls where the senators' "
        "chairs stood. It survived the fall of Rome because Pope Honorius I made it the church of Sant'Adriano in "
        "630. In the 1930s the church fittings were removed and the hall was restored to its "
        "ancient form, with a bronze door copied from the original.",
  strategy="The senate house of Rome brings lasting culture, gold, contentment and Great Statesmen, and every "
           "Comitium you own earns more. It needs a Comitium in the city.",
  icon='A tall plain brick hall with a triangular gable, three windows above a great bronze door, at the end of a '
       'paved forum. Brick red, travertine and bronze.',
  splash='The Roman Forum in the time of Augustus: the newly finished senate house with its stuccoed front and '
         'gleaming bronze doors, senators in white togas with purple borders climbing its steps, a crowd gathered '
         'on the open comitium before it, the speakers\' platform with its ship rams on the left and temples '
         'behind. Marble white, purple, bronze and warm afternoon light.')

# ------------------------------------------------------------------ Thing Assemblies (Medieval)
B(key='HZ_THING_MOUND', kind='REG', name='Thing Mound', tech=TA, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))],
  props=[('CRIME', -5)], flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+1 happy, +2 culture, crime -5',
  pedia="Many Norse and Gaelic assemblies met on a mound, natural or raised by hand, where the lawspeaker and the "
        "chieftains stood above the free men gathered below. The thing of a district met at the same place every "
        "year, often near water and a road, and the place gave its name to farms, parishes and towns across the "
        "lands the Norse settled. At the thing men declared feuds settled, paid fines for injuries, "
        "witnessed marriages and sales of land and heard the law recited, so that a quarrel had somewhere to go "
        "other than the sword. Many such mounds can still be seen, and a few, like Tynwald Hill, are still used.",
  strategy="An open-air place of law and judgment makes a city a little happier, earns culture and lowers crime. "
           "Tynwald Hill makes every Thing Mound in your realm a source of contentment.",
  icon='A low round grassy mound with a flat top, a single standing stone and a ring of stones at its foot. Turf '
       'green, grey stone and pale sky.',
  splash=None)

B(key='HZ_TYNWALD_HILL', kind='WW', name='Tynwald Hill', tech=TA, adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_THING_MOUND']))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_THING_MOUND', 1)]))],   # review: 1.79 x -> 1.44 x the median
  gp=('UNIT_GREAT_STATESMAN', 1), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('GROWTH', 2)], nuke=True,
  summary='+5 culture (doubles), every Thing Mound in the realm +1 happy, Great Statesman points, tourism '
          '3; needs a Thing Mound',
  pedia="At St John's on the Isle of Man stands a small round hill of four grassy tiers, joined by a processional "
        "path to the chapel of St John. Here the parliament of the island, Tynwald, whose name comes from the Norse "
        "thing-vollr, the field of the assembly, meets in the open air once a year on Tynwald Day in early July. "
        "The Lieutenant Governor presides for the Lord of Mann, the laws passed during the year are proclaimed in "
        "English and in Manx, and any citizen may present a petition. Tradition dates Tynwald to 979, and it is "
        "called the oldest continuous parliament in the world; its millennium was celebrated in 1979.",
  strategy="The open-air seat of an old parliament brings lasting culture and Great Statesmen, and every Thing "
           "Mound in your realm makes its city happier. It needs a Thing Mound in the city.",
  icon='A round four-tiered grassy hill with a flagpole on top and a white path leading to a small chapel. Turf '
       'green, chapel white and flag red.',
  splash='Tynwald Day at St John\'s, Isle of Man: a round grassy hill of four tiers under a summer sky, officials in '
         'dark robes and cocked hats seated on its levels around a canopy at the top, a crowd of islanders on the '
         'field, a rush-strewn path running to a small grey chapel. Grass green, robe black, flag red and sky blue.')

# ------------------------------------------------------------------ Pamphleteering (Renaissance)
B(key='HZ_PAMPHLET_PRESS', kind='REG', name='Pamphlet Press', tech=PM, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 1, 2))],
  props=[('EDUCATION', 5)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+1 research, +2 culture, education 5',
  pedia="Most political pamphlets did not come from the great printing houses but from small jobbing shops with one "
        "or two wooden presses, a few cases of worn type and an apprentice to ink the forme. A tract of eight or "
        "sixteen quarto pages could be set in a day and printed in hundreds of copies overnight, to be sold the "
        "next morning by hawkers in the streets, in the booksellers' shops of St Paul's Churchyard and in the "
        "coffee-houses, where one copy might be read aloud to a roomful of listeners. Printers who issued "
        "unlicensed tracts risked fines, the pillory or prison, and many of them printed anyway.",
  strategy="A small press for argument and news earns culture and a little research and raises education in its "
           "city. Two are needed for the Abolition Committee, the capstone of the Forum.",
  icon='A wooden hand press with a long iron bar, stacks of freshly printed folded sheets beside it. Oak brown, '
       'iron black and paper cream.',
  splash=None)

B(key='HZ_THOMASON_TRACTS', kind='WW', name='Thomason Tracts', tech=PM, adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PAMPHLET_PRESS']))],
  eff=[('CommerceChanges', commerce(0, 5, 4))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_PAMPHLET_PRESS', (0, 1))]))],   # review: 1.65 x -> 1.39 x
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 4), ('CULTURE', 4)], nuke=True,
  summary='+5 research, +4 culture (doubles), every Pamphlet Press +1 research, Great Scientist points, '
          'education 10; needs a Pamphlet Press',
  pedia="George Thomason, a London bookseller and publisher with a shop in St Paul's Churchyard, decided in 1640, "
        "as the quarrel between King and Parliament began, to keep a copy of everything printed on it. For twenty "
        "years he bought pamphlets, newspapers, broadsides, sermons and manuscripts as they appeared and kept them "
        "in the order of their dates. When he stopped in 1661 the collection held more than "
        "twenty-two thousand items, bound in nearly two thousand volumes. In the 1760s it was bought for King "
        "George III, who gave it to the British Museum; it is now in the British Library. Historians of the English Revolution "
        "still work from it day by day.",
  strategy="A great archive of the pamphlet wars brings research, lasting culture, education and Great Scientists, "
           "and every Pamphlet Press you own earns more. It needs a Pamphlet Press in the city.",
  icon='A tall bookcase of uniform leather-bound volumes, one open on a lectern showing a small pamphlet with a '
       'handwritten date. Leather brown, gilt and paper cream.',
  splash='A London bookshop in St Paul\'s Churchyard in the 1640s: a bookseller in a dark doublet and white collar '
         'writing a date on a freshly printed pamphlet at his counter, piles of tracts and newsbooks around him, '
         'hawkers and apprentices crowding the doorway with bundles of paper, the old cathedral\'s grey bulk '
         'outside. Oak brown, paper cream, ink black and grey London light.')

# ------------------------------------------------------------------ Political Parties (Renaissance)
B(key='HZ_POLITICAL_CLUB', kind='REG', name='Political Club', tech=PP, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 1))],
  flav=[('GOLD', 3), ('CULTURE', 2)],
  summary='+1 happy, +2 gold, +1 culture',
  pedia="Before parties had offices they had clubs. From about 1675 opponents of the court met at the King's Head "
        "tavern in Chancery Lane, from 1679 as the Green Ribbon Club, which served as debating society and "
        "intelligence office of the Whigs, and in the elections of 1679 a committee sitting there managed the Whig "
        "interest across the country. In 1789 deputies from Brittany began to meet at Versailles, then in the "
        "refectory of a Dominican monastery in Paris, the Jacobins, and by August 1790 their society had 152 "
        "affiliated clubs. A political club offered dinners, newspapers, a room for "
        "speeches and a list of members who could be asked for money, votes and crowds.",
  strategy="A meeting place for a faction earns gold and a little culture and makes a city a little happier.",
  icon='A panelled tavern room with a long table, tankards and a pinned party ribbon on the wall above a fireplace. '
       'Dark oak, ribbon green and firelight orange.',
  splash=None)

# ------------------------------------------------------------------ Mass Petitions (Industrial)
B(key='HZ_CAMPAIGN_COMMITTEE_ROOM', kind='REG', name='Campaign Committee Room', tech=MP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 3))],
  flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+2 happy, +3 culture',
  pedia="A great campaign of the nineteenth century was run from hundreds of small rooms: the back room of a chapel, "
        "an upstairs room over a shop, a hall hired one evening a week. There the local committee kept its "
        "subscription book and its petition sheets, read the letters and newsletters sent from the central "
        "committee, chose delegates and planned public meetings. Volunteers carried the sheets from door to door "
        "and pasted them together into rolls, and the finished petition was sent to the member of parliament for "
        "the town. Abolitionists, Chartists, temperance societies and women's suffrage societies all worked this "
        "way.",
  strategy="A local campaign room makes a city happier and earns culture. Two are needed for the Abolition "
           "Committee, the capstone of the Forum.",
  icon='A plain room with a trestle table heaped with long paper sheets of signatures, an ink pot and a poster on '
       'the wall. Whitewash, paper white and ink blue.',
  splash=None)

B(key='HZ_CAPSTONE_FORUM', kind='NW', name='Abolition Committee', tech=MP, adv='ADVISOR_CULTURE', capstone='FORUM',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_PAMPHLET_PRESS', 2), ('BUILDING_HZ_CAMPAIGN_COMMITTEE_ROOM', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t1: the capstone rule EXACTLY on the final plan (Mass Petitions is Renaissance, cost column 60):
  # 1.5 x 1160 x 4.07 / 1000 = 7.1; value 7.2 (was 14.6): the two culture lines and the tradition stay
  # integration r11 (DECISIONS_R11 23): investment = own 1160 + 2 x 580 + 2 x 580 = 3480; target 1.5 x 3480 x 4.07 /
  # 1000 = 21.2; both strengthening lines +1 -> +3 culture: value 21.6
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_PAMPHLET_PRESS', (0, 0, 3)),
                                               ('BUILDING_HZ_CAMPAIGN_COMMITTEE_ROOM', (0, 0, 3))]))],
  flav=[('CULTURE', 5), ('GROWTH', 2), ('GOLD', 2)],
  nuke=False,
  summary='capstone: every Pamphlet Press and Campaign Committee Room +3 culture; Tradition of the Forum for units '
          'trained here; needs 2 Pamphlet Presses and 2 Campaign Committee Rooms',
  pedia="On 22 May 1787 twelve men met at the printing shop of the Quaker James Phillips in George Yard, in "
        "London, and formed the Society for Effecting the Abolition of the Slave Trade. Nine "
        "of them were Quakers; Granville Sharp, who had fought slavery in the courts, became its chairman, and "
        "Thomas Clarkson travelled the ports gathering evidence from sailors. The committee printed "
        "tracts and the plan of the slave ship Brookes, adopted a seal of a kneeling African asking 'Am I not a man "
        "and a brother?', worked with William Wilberforce in Parliament and called up petitions from towns across "
        "Britain. Parliament abolished the British slave trade in 1807.",
  strategy="The committee that crowns the Forum: every Pamphlet Press and Campaign Committee Room in your realm "
           "earns more culture, and units trained here carry the Tradition of the Forum. A National Wonder that "
           "never grows obsolete.",
  icon='An oval medallion of white figures on a pale blue ground: a kneeling man in chains with raised hands. '
       'Jasper blue, white and a thin gold rim.',
  splash='A printing shop in George Yard, London, in May 1787: a dozen men in plain dark Quaker coats and a few in '
         'wigs seated round a table among type cases and a wooden press, one writing in a minute book, sheets of '
         'freshly printed tracts drying on lines overhead, a window onto a narrow City yard. Oak brown, coat grey, '
         'paper white and candle gold.')

# ------------------------------------------------------------------ Opinion Polling (Atomic)
B(key='HZ_POLLING_INSTITUTE', kind='REG', name='Polling Institute', tech=OP, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3, 3))],
  flav=[('GOLD', 3), ('SCIENCE', 3)],
  summary='+1 happy, +3 gold, +3 research',
  pedia="A polling institute measures public opinion by asking a small sample of people questions chosen with care. "
        "Its statisticians draw the sample so that it resembles the whole population, its interviewers knock on "
        "doors, stop people in the street or later telephone them, and its analysts weight and tabulate the answers "
        "and state the margin of error. Governments, parties, newspapers and firms buy its findings, and its "
        "election forecasts are tested in public on polling day. The same methods measure trust in institutions, "
        "the popularity of policies and the worries of the day, so that rulers can learn of a grievance before it "
        "reaches the streets.",
  strategy="Measuring what the public thinks earns gold and research and makes a city a little happier.",
  icon='A clipboard with a printed questionnaire and ticked boxes beside a desk telephone and a small bar chart. '
       'Paper white, telephone black and chart blue.',
  splash=None)

# ------------------------------------------------------------------ Citizens' Assemblies (Information)
B(key='HZ_DELIBERATION_HALL', kind='REG', name='Deliberation Hall', tech=CA, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 3, 4))],
  props=[('CRIME', -10)], flav=[('CULTURE', 4), ('GROWTH', 3), ('SCIENCE', 2)],
  summary='+2 happy, +3 research, +4 culture, crime -10',
  pedia="A citizens' assembly needs a room unlike a parliament: no benches facing each other, but round tables for "
        "groups of seven or eight, each with a trained facilitator, and a plenary floor where expert witnesses "
        "speak and members put their questions. Members are drawn by lot and paid for their time, so that a "
        "cleaner, a farmer and a retired engineer sit at the same table. Over several weekends they hear the "
        "evidence, argue in small groups and vote in secret on their recommendations. Rooms of this kind were "
        "fitted out for assemblies from Vancouver to Dublin and Paris.",
  strategy="A hall where citizens drawn by lot deliberate makes a city happier, earns research and culture and "
           "lowers crime. The Palais d'Iena makes every one richer.",
  icon='A round hall with small round tables of people in a circle, a large screen and a speaker\'s lectern at one '
       'side. Pale wood, white walls and green chairs.',
  splash=None)

B(key='HZ_PALAIS_DIENA', kind='WW', name="Palais d'Iena", tech=CA, adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 16), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DELIBERATION_HALL']))],
  eff=[('CommerceChanges', commerce(0, 11, 13))] + culture_doubling(1) +   # review: was 0.98 x the median
      [('iHappiness', 3), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_DELIBERATION_HALL', (0, 1, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('SCIENCE', 3), ('GROWTH', 2)],
  nuke=True,
  summary='+11 research, +13 culture (doubles), +3 happy, every Deliberation Hall +1 research +1 culture, Great '
          'Statesman points, tourism 4; needs pop 16 and a Deliberation Hall',
  pedia="On the Place d'Iena in Paris stands a building of bare reinforced concrete designed by Auguste Perret, the "
        "pioneer of the material in architecture, and built for the Paris Exposition of 1937 to house a museum of public works, which opened in its first "
        "wing in 1939. With the Palais de Tokyo and the Palais de Chaillot it is one of the three permanent "
        "buildings left by that exhibition. Since 1960 it has been the seat of France's Economic, Social and "
        "Environmental Council, the assembly of employers, unions and associations. In October 2019 that council "
        "set up the Citizens' Convention for Climate, 150 people drawn by lot from across France, which sat for "
        "seven weekend sessions and published 149 proposals in June 2020.",
  strategy="The house of a great citizens' convention brings research, lasting culture, contentment and Great "
           "Statesmen, and every Deliberation Hall you own earns more. It needs a large city with a Deliberation "
           "Hall.",
  icon='A curved colonnade of slender pale concrete columns that widen at the top, a rotunda behind. Concrete beige, '
       'sky blue and window grey.',
  splash='The Palais d\'Iena in Paris on a spring morning: the curved concrete colonnade of tall tapering columns '
         'and its rotunda, people of all ages with name badges climbing the steps to a convention session, a '
         'glimpse of the floating spiral staircase inside, chestnut trees in flower. Concrete beige, leaf green and '
         'morning gold.')

# ------------------------------------------------------------------ Intergenerational Representation (Transhuman): space
# Caps (ROUND9_GUIDE 5, Transhuman, ordinary building; checked in verify_rf.py): flat commerce <= 60, production
# <= 15, happiness + health <= 5, specialist slots <= 2, one percent modifier <= 3 / maintenance -5, no food, no
# per-citizen effect, property sources 10-35.
B(key='HZ_FUTURE_DESIGN_COUNCIL', kind='REG', name='Future Design Council', tech=IR, adv='ADVISOR_CULTURE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_BERNAL_SPHERE'])), pop_above(60)],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 15, 15)),
       ('SpecialistCounts', specialists([('SPECIALIST_LAWYER', 1)]))],
  flav=[('CULTURE', 4), ('SCIENCE', 3), ('GROWTH', 2)],
  cap='R9 ordinary Transhuman: commerce 30 of 60, happiness + health 2 of 5, 1 of 2 slots, no production, no food, '
      'no per-citizen effect, no percent modifier',
  summary='space: +15 research, +15 culture, +2 happy, 1 Lawyer slot; needs a Bernal Sphere and more than 60 '
          'citizens while it is built',
  pedia="Future design meetings, held in Japanese towns since the 2010s, ask some participants to speak as "
        "imaginary residents of the town decades from now. A habitat that must keep its hull, air and soil sound for centuries carries the "
        "method into its government: a council of residents drawn by lot, half of them charged to argue for the "
        "people who will live aboard a century hence, reviews every plan for new decks, reserves and population "
        "before the habitat council votes.",
  strategy="A council that speaks for the habitat's future residents earns research and culture, keeps people "
           "content and adds a Lawyer. It needs a Bernal Sphere and a city of more than sixty citizens while it "
           "is built.",
  icon='A ring of seats inside a curved habitat hall, half of them glowing pale blue as if occupied by ghostly '
       'future figures. Steel white, soft blue and warm wood.',
  splash=None)

B(key='HZ_GENERATIONS_CHAMBER', kind='REG', name='Generations Chamber', tech=IR, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_FUTURE_DESIGN_COUNCIL']))],
  eff=[('iMaintenanceModifier', -5), ('iHealth', 2), ('CommerceChanges', commerce(20))],
  props=[('AIR_POLLUTION', -15)], flav=[('GOLD', 4), ('GROWTH', 3)],
  cap='R9 ordinary Transhuman: maintenance -5 (the ordinary value), commerce 20 of 60, happiness + health 2 of 5, '
      'air pollution -15 (10-35), no food, no per-citizen effect',
  summary='space: -5 percent maintenance, +20 gold, +2 health, air pollution -15; needs a Future Design Council',
  pedia="Proposals for representing future generations range from ombudsmen to reserved seats held by delegates "
        "who answer to no living constituency. A long-lived habitat gives the idea a chamber of its own: a few "
        "seats in its council for trustees of the unborn, who may delay any law that spends the habitat's "
        "reserves, defers the upkeep of its hull or loads its life support beyond safe margins, until the residents "
        "have heard the case again.",
  strategy="Trustees for the unborn keep a space city's upkeep honest: cheaper to run, richer and healthier, with "
           "cleaner air. It needs a Future Design Council.",
  icon='A small semicircular chamber with a row of empty high-backed seats lit from above, a curved habitat window '
       'behind showing stars. Deep blue, silver and starlight white.',
  splash=None)

# ---------------------------------------------------------------- units (MB pattern: deep copy of a live unit + edits)
UNITS = [
    dict(t='UNIT_HZ_PAMPHLETEER', name='Pamphleteer', era='Renaissance', src='UNIT_ENTERTAINER', tech=PM, cost=525,
         upg=['UNIT_CELEBRITY'], from_=[], art_src='ART_DEF_UNIT_ENTERTAINER', scale=1.0,
         pedia="The pamphleteer wrote for the moment and sold his argument in the street. Some were gentlemen and "
               "clergymen, many were poor writers paid by the sheet, and a few, like the Leveller John Lilburne, "
               "spent years in prison for what they printed. They wrote in plain words for readers of every rank, "
               "answered each other within days and read their tracts aloud in taverns and coffee-houses to people "
               "who could not read. Daniel Defoe, Jonathan Swift and Thomas Paine all made their names as "
               "pamphleteers before the newspaper took over their trade.",
         help="A political writer: stationed in a city it raises education, and like an Entertainer it can perform "
              "in a city once, reading and selling its tracts to the crowd for culture and a shorter anarchy. It "
              "cannot build the dances of the Entertainer. Pamphleteers upgrade to Celebrities.",
         brief="A man in a plain coat and broad hat standing on a crate in a crowded street, waving a small printed "
               "pamphlet, a satchel of tracts at his side. Coat brown, paper cream and brick red."),
]
# review r11-rev-t1: DECISIONS_R11 10 - the Pamphleteer is DROPPED (a copy of the Entertainer keeps the action label
# "Entertain"); the thread has no unit. Kept above as a record only.
DROPPED_UNITS = UNITS
UNITS = []

# ---------------------------------------------------------------- re-home proposals (verdicts: notes_RF.md 3)
REHOME = [
    ('BUILDING_HZ_ALTHING', 'building', 'TECH_PARLIAMENTS', TA,
     'The Althing at Thingvellir IS the subject of Thing Assemblies (founded c. 930). Review r11-rev-t1, final plan: '
     'rehome_check_r11.py BUILDING_HZ_ALTHING TECH_HZ_THING_ASSEMBLIES -> VERDICT: SAFE-EARLIER (48 -> 42, EARLIER by '
     '6, nothing stranded); accepted (DECISIONS_R11 10). Its ObsoleteTech Representative Democracy stays.'),
    ('BUILDING_HZ_CITIZENS_ASSEMBLY', 'building', 'TECH_CYBERSOCIAL_INTEGRATION', CA,
     'The National Citizens\' Assembly (NW, batch FW) IS the institution of Citizens\' Assemblies. Review '
     'r11-rev-t1, final plan: Citizens\' Assemblies has cost column 96 (>= 94, DECISIONS_R11 10); '
     'rehome_check_r11.py -> VERDICT: SAFE-EARLIER (109 -> 96, EARLIER by 13, inside -15, nothing stranded); '
     'accepted.'),
]
# integration r11 (item 8, the final re-home table): `tools\rehome_check_r11.py --all` on the final plan measures the
# National Citizens' Assembly's move at d = -16 on the new grid (not a World Wonder: outside round 8's -15 window) and
# REFUSES it - the row is withdrawn; the building stays on Cybersocial Integration.
REHOME = [r for r in REHOME if r[0] != 'BUILDING_HZ_CITIZENS_ASSEMBLY']

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_GREAT_STATESMAN', 'Polybius', 'Greek historian, c. 200-c. 118 BC; Histories book VI on the mixed constitution of Rome'),
    ('UNIT_GREAT_STATESMAN', 'Gaius Gracchus', 'Roman tribune, 154-121 BC; turned to face the Forum when addressing the people (Plutarch)'),
    ('UNIT_GREAT_STATESMAN', 'Snorri Thorgrimsson', 'Icelandic chieftain, c. 963-1031; leading figure of the Althing in the sagas'),
    ('UNIT_GREAT_STATESMAN', 'John Lilburne', 'English Leveller and pamphleteer, c. 1614-1657'),
    ('UNIT_SCIENTIST', 'George Thomason', 'London bookseller, died 1666; collected the Thomason Tracts 1640-1661'),
    ('UNIT_GREAT_STATESMAN', 'Thomas Clarkson', 'English abolitionist, 1760-1846; founding member of the abolition society (1787)'),
    ('UNIT_GREAT_STATESMAN', 'Granville Sharp', 'English abolitionist, 1735-1813; chairman of the abolition society (1787)'),
    ('UNIT_GREAT_STATESMAN', 'William Lovett', 'English Chartist, 1800-1877; drafted the People\'s Charter (1838)'),
    ('UNIT_GREAT_STATESMAN', 'Kate Sheppard', 'New Zealand suffragist, 1847-1934; organised the women\'s suffrage petitions (1891-1893)'),
    ('UNIT_SCIENTIST', 'George Gallup', 'American statistician, 1901-1984; pioneered sample polling (1935-1936)'),
    ('UNIT_SCIENTIST', 'Tom Harrisson', 'English anthropologist, 1911-1976; co-founder of Mass-Observation (1937)'),
]

HINTS = [
    "The Abolition Committee, the capstone of the Forum, needs two Pamphlet Presses and two Campaign Committee Rooms "
    "in your empire, and makes every one of them earn more culture.",
    "Tynwald Hill makes every Thing Mound in your realm a source of happiness, wherever it stands.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child_, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child_, x, child_))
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
    if e.get('capstone') and USE_TRADITION:      # schema order: FreePromoTypes immediately before MapCategoryTypes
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
    if is_space(e) and e['kind'] == 'REG':
        s = (1, 1, 1, 1)
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 20 if is_space(e) else 10, 'NW': 6, 'REG': 4}[e['kind']]))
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


# ====================================================================================== EMIT: units (lxml)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, want):
    """Type -> [elements] for the wanted Types: every entry (full ones and zDepend merge entries) in load order"""
    out = collections.defaultdict(list)
    for rel in R['kinds'][kind]['files']:
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in want:
                    out[tt[0].text.strip()].append((rel, e))
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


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
        raise KeyError('<%s> not in clone and no anchor given' % tag)
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def full_entry(entries):
    for rel, e in entries:
        if not os.path.basename(rel).lower().startswith('zdepend') and child(e, 'Domain') is not None:
            return e
    raise KeyError('no full entry')


def union_builds(entries):
    seen = []
    for rel, e in entries:
        b = child(e, 'Builds')
        if b is None:
            continue
        for c in b:
            if ln(c) == 'BuildType' and c.text and c.text.strip() not in seen:
                seen.append(c.text.strip())
    return seen


def art_type(r):
    return 'ART_DEF_UNIT_HZ_' + r['t'][len('UNIT_HZ_'):]


def build_unit(r, live):
    entries = live[r['src']]
    u = strip_ns(copy.deepcopy(full_entry(entries)))
    t = r['t']
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', r['tech'])
    put(u, 'UnitUpgrades', X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in r['upg'])))
    if r.get('upkeep') is not None:
        put(u, 'iBaseUpkeep', r['upkeep'])
    if r['cost'] == 'rule':
        put(u, 'iCost', unit_cost(r['tech']))
    elif isinstance(r['cost'], int):
        put(u, 'iCost', r['cost'])
    b = union_builds(entries)
    if b:
        put(u, 'Builds', X('<Builds>%s</Builds>' % ''.join('<BuildType>%s</BuildType>' % x for x in b)))
    k = t[len('UNIT_HZ_'):]
    if k == 'PAMPHLETEER':
        put(u, 'Capture', t)
        dances = child(u, 'Buildings')               # the Entertainer's ritual dances are not a pamphleteer's work
        if dances is not None:
            u.remove(dances)
    else:
        raise KeyError(k)
    # the button is mesh group 0's early art define: ours
    groups = [g for g in child(u, 'UnitMeshGroups') if ln(g) == 'UnitMeshGroup']
    child(groups[0], 'EarlyArtDefineTag').text = art_type(r)
    return u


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


def write_units():
    if not UNITS:          # review: no unit - remove the stale unit files
        for f in ('Horizons_RF_CIV4UnitInfos.xml', 'Horizons_RF_CIV4ArtDefines_Unit.xml',
                  'zDepend_Horizons_RF_CIV4UnitInfos.xml'):
            f = os.path.join(RF, 'Modules', 'Horizons', f)
            if os.path.isfile(f):
                os.remove(f)
        return [], {}
    live = load_live('UnitInfo', set(r['src'] for r in UNITS) | set(s for r in UNITS for s in r['from_']))
    arts = load_live('UnitArtInfo', set(r['art_src'] for r in UNITS))
    built = [(r, build_unit(r, live)) for r in UNITS]
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 batch RF (thread "the Forum"): one unit, a clone of a live unit with a short '
           'edit list; generated by HorizonsDev/staging/RF/_work/gen_rf.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RF, 'Modules', 'Horizons', 'Horizons_RF_CIV4UnitInfos.xml'), '\n'.join(out))

    merges = collections.OrderedDict()
    for r in UNITS:
        for src in r['from_']:
            merges.setdefault(src, []).append(r['t'])
    zdep = os.path.join(RF, 'Modules', 'Horizons', 'zDepend_Horizons_RF_CIV4UnitInfos.xml')
    if not merges:
        if os.path.isfile(zdep):
            os.remove(zdep)
        merges = {}
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 batch RF: upgrade edges from live units into the new units. Sparse merge '
           'entries: Type + UnitUpgrades (lists unite, every live upgrade stays); FormationType restated as '
           'FORMATION_TYPE_DEFAULT; CivilizationNames / ExtraHoverText / combat modifiers copied where the live entry '
           'has them. Generated by gen_rf.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for src, tgts in merges.items():
        lv = full_entry(live[src])
        e = etree.Element('UnitInfo')
        etree.SubElement(e, 'Type').text = src
        for tag in ('CivilizationNames', 'ExtraHoverText'):
            c = child(lv, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        e.append(X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in tgts)))
        for tag in ('iAttackCombatModifier', 'iDefenseCombatModifier'):
            c = child(lv, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        etree.SubElement(e, 'FormationType').text = 'FORMATION_TYPE_DEFAULT'
        out.append('\t\t<!-- %s gains the upgrade %s -->' % (src, ', '.join(tgts)))
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    if merges:
        write(zdep, '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11 batch RF: unit art defines. Every model, animation and shadow is an existing '
           'one; only Type, Button and fScale are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        a = strip_ns(copy.deepcopy(arts[r['art_src']][0][1]))
        for k in list(a.attrib):
            del a.attrib[k]
        put(a, 'Type', art_type(r))
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())
        if r['scale'] != 1.0:
            sc = child(a, 'fScale')
            sc.text = '%.3g' % (float(sc.text) * r['scale'])
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RF, 'Modules', 'Horizons', 'Horizons_RF_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    return built, merges


# ====================================================================================== main
def text_entries():
    out = []
    for t in our_techs():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        k = 'TXT_KEY_' + r['t']
        out += [(k, r['name']), (k + '_PEDIA', r['pedia']), (k + '_HELP', r['help'])]
    return out


def main():
    techs = our_techs()
    missing = [t for t in techs if t not in TECHS] + [t for t in TECHS if t not in techs]
    if missing:
        # a technology the plan dropped or placed: move its content (ROUND11_GUIDE 4.2) - stop until the table follows
        sys.exit('technologies not matching the plan / draft: %s' % missing)
    for e in SPEC:
        if e['tech'] not in techs:
            sys.exit('building %s on a technology outside the thread: %s' % (e['key'], e['tech']))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RF (round 11 "Grandeur", thread "the Forum"): cities and their planning - '
           '%d ordinary buildings (%d for space cities), %d World Wonders, %d National Wonder; generated by '
           'HorizonsDev/staging/RF/_work/gen_rf.py -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'REG' and is_space(e)),
               sum(1 for e in SPEC if e['kind'] == 'WW'), sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RF, 'Modules', 'Horizons', 'Horizons_RF_CIV4BuildingInfos.xml'), '\n'.join(xml))

    built, merges = write_units()

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RF_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in techs:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RF, 'techs_RF.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in techs:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'], r['brief'] + ' Unit button, readable at 64 pixels.')))
    write(os.path.join(RF, 'art_RF.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RF, 'rehome_RF.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RF, 'gp_names_RF.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RF, 'hints_RF.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s' % (PLAN_SRC or 'none (draft rows)'))
    if not USE_TRADITION:
        print('TRADITION: %s is not staged yet (batch NA): the capstone carries no FreePromoTypes block - re-run '
              'gen_rf.py once NA is staged' % TRADITION)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)'
              % (t, tech_cost_col(t), DRAFT_ALL[t]['era']))
    print('written: %d buildings, %d units, %d merge entries, %d text entries, %d art rows, %d re-homes, %d names, %d hints'
          % (len(SPEC), len(built), len(merges), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    for r, u in built:
        print('  UNIT %-24s %-32s cost %s' % (r['t'], r['tech'], (child(u, 'iCost').text if child(u, 'iCost') is not None else '(none, as its clone)')))


if __name__ == '__main__':
    main()
