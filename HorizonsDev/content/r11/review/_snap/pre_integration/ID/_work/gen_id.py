# -*- coding: ascii -*-
"""Generator for Horizons batch ID (round 11 "Grandeur"): new civics in the live categories, part 1 - Government, Rule,
Power, Military, Religion, Society and Economy. Fifteen civics: the eighteen ID rows of
content\\r11\\civics\\CIVICS_PLAN_R11.tsv minus the three that decision 6.3 drops (Deliberative Democracy, Home Rule,
Distributed Manufacturing - reasons in ..\\notes_ID.md).

    python gen_id.py            writes the files below
    python gen_id.py --nopair   the same without the round-11 building pairings (see PAIR_R11)

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_ID_CIV4CivicInfos.xml           15 civics (no civic option: all categories are live)
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_ID_CIV4GameText.xml
    ..\\art_ID.tsv                                                  15 icon requests
    table_ID.txt, techs_used_ID.tsv (here)                         the short table and the technology actually used
Edit here, re-run, then run verify_id.py. Do not hand-edit the generated files.
Writer and short forms: round 8's staging\\VA\\_work\\gen_va.py (shape taken from VA's staged XML).

Technologies (brief + DECISIONS_R11 9): each civic names its planned technology `tech` (a live technology at new-grid
column 25 or later, or a `must` technology of TECH_DRAFT_R11.tsv) and a live `fallback`. At every run this script
reads content\\r11\\TECH_PLAN_R11.tsv: a draft technology the plan holds is used, otherwise the fallback; it prints
which. Era and column come from the plan row (draft technology) or from techs_live.tsv + weave\\grid_after.tsv (live).

How an entry is written
    key       <NAME> of CIVIC_HZ_<NAME> (fixed by the plan)
    option    category without CIVICOPTION_
    upkeep    LOW / MEDIUM / HIGH / EXTREME
    anarchy   iAnarchyLength: the most common value of the live non-default civics of the category (1 in all seven;
              verify_id.py rule L computes it)
    eff       ordered (tag, value) list, the civic's effect lines (forms as in gen_va.py):
                int; (f, p, c) yields; (g, r, c, e) commerce; [(TYPE, n), ...] pair lists; [(PROPERTY, n)] properties
    pair      round-11 building pairings suggested by the thread authors: [(tag, [(BUILDING_HZ_X, n)])]. DECISIONS_R11
              14 allows a civic of ID to name buildings of "the thread their plan row names": a pairing is written
              only if the staged building's batch is the TECH_DRAFT_R11 batch of the civic's PLANNED technology
              (else it is skipped and printed). PAIR_R11 False (`--nopair`) leaves all pairings out. Each civic stays
              at 4 lines or fewer.
    ai        iAIWeight (per city, CvPlayerAI.cpp:13150): on civics whose main line the AI cannot see (properties,
              other-area maintenance), 2 to 3
    rev       Revolution-only tags (inert in the player's game), copied from a similar live civic
    flav      AI flavours (FLAVOR_ omitted), from the plan
    wltk      celebration text key (Government civics only, a live key)
    pedia, strategy, icon=(subject, brief)
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ID = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(ID))
R11 = os.path.join(HZ, 'content', 'r11')
BATCH = 'ID'

PAIR_R11 = '--nopair' not in sys.argv


def _staged_building_batches():
    """BUILDING_HZ_* Type -> staged batch (two-letter folders of staging)"""
    out = {}
    st = os.path.join(HZ, 'staging')
    for b in os.listdir(st):
        md = os.path.join(st, b, 'Modules', 'Horizons')
        if len(b) != 2 or b == BATCH or not os.path.isdir(md):
            continue
        for f in os.listdir(md):
            if f.lower().endswith('_civ4buildinginfos.xml') and not f.startswith('zDepend'):
                for m in re.finditer(r'<Type>(BUILDING_HZ_[A-Z0-9_]+)</Type>', open(os.path.join(md, f), encoding='utf-8',
                                                                                    errors='replace').read()):
                    out.setdefault(m.group(1), b)
    return out


def _draft_batches():
    with open(os.path.join(R11, 'TECH_DRAFT_R11.tsv'), encoding='utf-8') as f:
        return {r['type']: r['batch'] for r in csv.DictReader(f, delimiter='\t')}


SKIPPED_PAIRS = []
STAGED_B = _staged_building_batches()
DRAFT_B = _draft_batches()

CIVICS = []


def C(**k):
    CIVICS.append(k)


# texts that are not name / pedia / strategy of a civic (none: the celebration keys are live keys)
EXTRA_TEXT = []

# ====================================================================================================== GOVERNMENT
C(key='TWO_PARTY_SYSTEM', option='GOVERNMENT', name='Two-Party System', tech='TECH_HZ_POLITICAL_PARTIES', fallback='TECH_JOURNALISM',
  upkeep='MEDIUM', anarchy=1,
  eff=[('CommerceModifiers', (5, 2, 0, 0)),
       ('iCivicPercentAnger', -10),
       ('iWarWearinessModifier', -15),
       ('iNumCitiesMaintenanceModifier', 10)],
  pair=[('BuildingHappinessChanges', [('BUILDING_HZ_POLITICAL_CLUB', 1)])],
  rev=[('iRevIdxLocal', -2), ('iRevIdxNational', -2), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 15), ('bCanDoElection', 1)],
  flav=[('GOLD', 3), ('GROWTH', 2)], wltk='TXT_KEY_CIVIC_WE_LOVE_PRESIDENT',
  pedia="In the Exclusion Crisis of 1679 to 1681 the English Parliament split over whether the Catholic Duke of York "
        "might inherit the throne, and the two sides kept each other's insults as their names: Whigs and "
        "Tories. In 1796 George Washington warned in his Farewell Address against the dangers of party, yet Federalists "
        "and Republicans already faced each other. Around Andrew Jackson's election of 1828 Martin Van Buren built the "
        "Democratic Party as an organisation meant to outlast any defeat, and since the 1850s Democrats and Republicans "
        "have taken turns in power. A phrase first heard in Parliament in 1826 names the party out of office His "
        "Majesty's Loyal Opposition. In 1951 the political scientist Maurice Duverger argued that elections won by a plurality in "
        "single-member districts tend to leave two great parties. The party out of office gives discontent a lawful "
        "voice; the price is patronage.",
  strategy="Two great parties take turns in office: campaign money raises gold, the opposition gives discontent a lawful "
           "voice, Political Clubs please their cities and both parties close ranks in war. Patronage makes every extra city "
           "cost more.",
  icon=('Two lecterns facing each other across an aisle',
        'Two plain wooden lecterns on a low stage, turned towards each other across a narrow aisle, one draped in deep blue '
        'cloth and one in warm orange, a single lamp hanging above between them. Dark panelled background.'))

C(key='SOCIAL_DEMOCRACY', option='GOVERNMENT', name='Social Democracy', tech='TECH_HZ_WELFARE_STATE', fallback='TECH_APPLIED_ECONOMICS',
  upkeep='HIGH', anarchy=1,
  eff=[('YieldModifiers', (2, 3, 2)),
       ('iCivicHappiness', 2),
       ('iExtraHealth', 1),
       ('CommerceModifiers', (-3, 0, 0, 0)),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', -2), ('iRevIdxNational', -1), ('iRevIdxSwitchTo', 20), ('iRevLaborFreedom', 5), ('iRevDemocracyLevel', 15),
       ('bCanDoElection', 1)],
  flav=[('GROWTH', 4), ('PRODUCTION', 2)], wltk='TXT_KEY_CIVIC_WE_LOVE_PRIME_MINISTER',
  pedia="In 1899 the German socialist Eduard Bernstein argued that workers could win a better life through votes and "
        "reforms rather than revolution, and opened a long quarrel inside his party. Sweden showed what the reformist "
        "road could build. In 1928 the Social Democratic leader Per Albin Hansson described the nation as a people's "
        "home, folkhemmet, where no one is favoured and no one neglected. From 1932 his party governed for forty-four "
        "years with only a short break, and brought in unemployment insurance, pensions, child allowances and public "
        "housing, paid for by high taxes, while most firms stayed in private hands. Denmark and Norway followed similar "
        "paths, and in 1959 the German Social Democrats gave up their remaining Marxist aims at Bad Godesberg. "
        "Secure, healthy citizens work well and live contentedly; the treasury pays for it.",
  strategy="A welfare state built at the ballot box: every yield rises a little and cities are happier and healthier. High "
           "taxes cost gold in every city, and each new city adds to the cost of the services.",
  icon=('A broad roof sheltering a family, a worker and an elder',
        'A simple wide house roof in warm red tiles, drawn as a sheltering shape, under it three small figures side by '
        'side: a child holding a parent\'s hand, a worker with a cap and an old man with a stick. Soft evening blue.'))

# ====================================================================================================== RULE
C(key='DIGITAL_RESIDENCY', option='RULE', name='Digital Residency', tech='TECH_HZ_DIGITAL_STATEHOOD', fallback='TECH_HZ_E_GOVERNMENT',
  upkeep='MEDIUM', anarchy=1,
  eff=[('CommerceModifiers', (4, 2, 0, -5)),
       ('iTradeRoutes', 1),
       ('iForeignTradeRouteModifier', 10),
       ('iDistanceMaintenanceModifier', -10)],
  flav=[('GOLD', 4), ('SCIENCE', 1)],
  pedia="After Estonia regained its independence in 1991 it had little money and few officials, and chose to build its "
        "state on networks. The X-Road, which lets public registers exchange data, went live in 2001. From 2002 every "
        "citizen received an identity card that could sign documents digitally, and in 2005 Estonia became the first "
        "country to offer internet voting nationwide, in its local elections. From April 2007 waves of cyber attacks "
        "shut down government, bank and newspaper sites, a warning that a digital state can be "
        "struck from afar. In December 2014 Estonia began to issue e-residency, a digital identity that lets foreigners "
        "found and run a company there online, and in 2017 it agreed with Luxembourg to keep copies of its vital data "
        "in a data embassy abroad. Anyone may join such a state as a customer.",
  strategy="The state as a service anyone can join: foreign founders bring gold and research, every city opens another "
           "trade route, foreign routes pay more and distance costs less. A state on the open net is easy to spy on.",
  icon=('An identity card with a gold chip and a small globe of light',
        'A plain plastic identity card seen at a slight angle, with a gold contact chip; from the chip rises a small '
        'glowing wireframe globe. Pale blue card, gold chip, cyan light on a deep navy ground.'))

C(key='SELF_GOVERNING_COLONIES', option='RULE', name='Self-Governing Colonies', tech='TECH_HZ_FOUNDER_POPULATIONS',
  fallback='TECH_DEEP_SPACE_COLONIES', upkeep='HIGH', anarchy=1, ai=3,
  eff=[('iOtherAreaMaintenanceModifier', -15),
       ('iCivicPercentAnger', -5),
       ('CapitalCommerceModifiers', (-5, 0, -5, 0)),
       ('iDistanceMaintenanceModifier', -10)],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  pedia="A colony that cannot wait for orders must govern itself. In 1619 the Virginia Company let its settlers elect burgesses "
        "to a General Assembly, and in November 1620 the men aboard the Mayflower, about to land outside the territory of "
        "their patent, signed a compact to combine themselves into a civil body politic and obey the laws it would make. "
        "Britain learned the lesson slowly: after the rebellions in the Canadas, Lord Durham's report of 1839 advised "
        "that colonial ministers answer to the colonists' own assembly, and in 1848 Nova Scotia and then the Province of "
        "Canada received such responsible government. Beyond Earth distance is counted in light: a message to Mars takes "
        "between about three and twenty-two minutes each way, and to Jupiter more than half an hour, so no ministry at "
        "home can steer a habitat's daily affairs. Self-rule keeps distant settlements content and cheap to run.",
  strategy="Distant settlements rule themselves: cities on other land masses and in space cost far less to run, distance "
           "matters less and a share of the unrest disappears. The capital loses part of its gold and culture.",
  icon=('A glass-domed habitat with a sealed charter before it',
        'A small glass-domed habitat with a few lit windows on a rust-red rocky plain, and in the foreground a rolled '
        'parchment charter with a red wax seal. Rust red, warm parchment and cool glass under a black sky.'))

# ====================================================================================================== POWER
C(key='UNIVERSAL_SUFFRAGE', option='POWER', name='Universal Suffrage', tech='TECH_WOMENS_SUFFRAGE', fallback=None,
  upkeep='MEDIUM', anarchy=1,
  eff=[('iCivicHappiness', 2),
       ('iExtraHealth', 1),
       ('iWarWearinessModifier', 10)],
  pair=[('BuildingHappinessChanges', [('BUILDING_HZ_CAMPAIGN_COMMITTEE_ROOM', 1)])],
  flav=[('GROWTH', 3), ('CULTURE', 2)],
  pedia="For most of history a vote, where there was one, belonged to men of property. In 1893 New Zealand became the "
        "first self-governing country to let women vote in national elections, after petitions organised by Kate "
        "Sheppard gathered some thirty-two thousand signatures. Finland in 1906 gave all adults both the vote and the "
        "right to stand, and nineteen women entered its parliament the next year. Britain let women over thirty vote "
        "in 1918 and on the same terms as men in 1928; the Nineteenth Amendment opened the ballot to American women in "
        "1920, France followed in 1944 and Swiss federal elections only in 1971. In 1948 the Universal Declaration of "
        "Human Rights required elections by universal and equal suffrage. New voters bring new demands: in 1921 the "
        "American Congress passed the Sheppard-Towner Act, which paid for clinics for mothers and infants.",
  strategy="Every adult votes: cities are happier and healthier. Voters who bear the cost of a war tire of it sooner.",
  icon=('Many hands dropping slips into one ballot box',
        'A plain wooden ballot box seen from slightly above, with five hands of different skin tones reaching in from '
        'all sides, women\'s and men\'s sleeves, each dropping a white folded slip into the slot. Warm wood on deep teal.'))

C(key='TRIPARTISM', option='POWER', name='Tripartism', tech='TECH_HZ_OCCUPATIONAL_SAFETY', fallback='TECH_LABOR_UNIONS',
  upkeep='MEDIUM', anarchy=1,
  eff=[('YieldModifiers', (0, 4, 0)),
       ('iCivicHappiness', 1),
       ('BuildingHappinessChanges', [('BUILDING_LABOR_UNION', 2)]),
       ('iNumCitiesMaintenanceModifier', 5)],
  pair=[('BuildingHappinessChanges', [('BUILDING_HZ_SAFETY_INSPECTORATE', 1)])],
  flav=[('PRODUCTION', 4), ('GROWTH', 2)],
  pedia="When the peace treaties of 1919 founded the International Labour Organization, they gave it an unusual shape: "
        "every member state sends two delegates of its government, one of its employers and one of its workers, and "
        "each of them votes. Sweden made the idea a national habit. After years of bitter strikes and lockouts the "
        "employers' confederation and the trade union confederation LO met at the Grand Hotel in Saltsjobaden and on "
        "20 December 1938 signed a basic agreement on how to bargain and when to strike, with no law forcing them. The "
        "Netherlands founded its Social and Economic Council in 1950, and other countries of Europe built similar "
        "councils. Pay, hours and safety at work are settled at one table by those who must live with the answer. "
        "Labour peace keeps the works running; the councils make decisions slow.",
  strategy="Government, employers and unions decide together: production rises in every city, people are a little "
           "happier, and the Labor Union and every Safety Inspectorate please their cities still more. Each new city adds "
           "to the councils' cost.",
  icon=('Three hands joined in a triangle',
        'Three hands meeting palm over palm at the centre, seen from above: one in a blue work-overall sleeve, one in a '
        'dark suit sleeve with a white cuff, one in a plain grey official\'s sleeve. Warm skin tones on a dark green ground.'))

C(key='CONSTITUTIONAL_COURT', option='POWER', name='Constitutional Court', tech='TECH_HZ_HUMAN_RIGHTS', fallback=None,
  upkeep='MEDIUM', anarchy=1, ai=3,
  eff=[('CommerceModifiers', (3, 3, 3, 0)),
       ('iCivicHappiness', 1),
       ('PropertyManipulators', [('PROPERTY_CRIME', -8)])],
  flav=[('CULTURE', 3), ('GOLD', 2)],
  pedia="In Marbury v. Madison in 1803 Chief Justice John Marshall wrote that it is emphatically the province and duty "
        "of the judicial department to say what the law is, and the Supreme Court of the United States set aside part "
        "of an act of Congress as contrary to the Constitution. Europe took another road. The Austrian jurist Hans "
        "Kelsen designed a separate court whose only task was to judge laws against the constitution, and the Austrian "
        "constitution of 1920 created it. After the "
        "Second World War such courts became the guardians of new democracies. West Germany's Federal Constitutional "
        "Court began its work at Karlsruhe in 1951, and any person who believes the state has violated a basic right "
        "may bring a complaint before it. Rights that a court will defend make the law hard to bend, whoever holds power.",
  strategy="Judges guard the constitution: a little more gold, research and culture, content citizens and less crime, at "
           "a moderate cost.",
  icon=('A wooden gavel resting on an open constitution',
        'A thick red-bound book lying open on a stone lectern under a classical round arch, a dark wooden gavel resting '
        'across its pages. Deep red, warm wood and pale stone on a dusky purple ground.'))

# ====================================================================================================== MILITARY
C(key='CONDOTTIERI', option='MILITARY', name='Condotta', tech='TECH_HZ_FREE_COMPANIES', fallback='TECH_CHIVALRY',
  upkeep='MEDIUM', anarchy=1,
  eff=[('iGreatGeneralRateModifier', 15),
       ('iMilitaryProductionModifier', 10),
       ('iWarWearinessModifier', -10),
       ('CommerceModifiers', (-4, 0, 0, 0))],
  flav=[('MILITARY', 5), ('GOLD', 1)],
  pedia="In the cities of late medieval Italy war was a business done under contract. A condotta, a written agreement, "
        "bound a captain, the condottiero, to bring a stated number of men for a stated time and pay. Companies of "
        "adventurers had sold their swords before: the Catalan Company entered the service of the Byzantine emperor in "
        "1303. After 1360, when a treaty paused the war between England and France, the White Company crossed into "
        "Italy; its English captain John Hawkwood served Pisa, Milan, the Pope and at last Florence, which buried him "
        "with great honour in 1394 and had Paolo Uccello paint his memorial in the cathedral. Francesco Sforza rose from "
        "captain to Duke of Milan in 1450. Machiavelli warned in The Prince that such troops were disunited, ambitious "
        "and unfaithful. They spared the citizens the fighting, and cost a great deal of gold.",
  strategy="Captains fight under written contract: great generals arise sooner, armies are raised faster and losses abroad "
           "weigh less at home. The contracts are paid in gold from every city.",
  icon=('A sealed contract with a sword and gold coins',
        'A parchment contract with a hanging red wax seal, a straight sword laid diagonally across it and a small stack '
        'of gold florins at one corner. Parchment cream, steel grey and gold on a deep crimson ground.'))

C(key='RESERVE_SYSTEM', option='MILITARY', name='Reserve System', tech='TECH_HZ_GENERAL_STAFF', fallback='TECH_MILITARY_SCIENCE',
  upkeep='MEDIUM', anarchy=1,
  eff=[('iMaxConscript', 3),
       ('iFreeUnitUpkeepMilitaryPopPercent', 20),
       ('iFreeExperience', 3),
       ('iWarWearinessModifier', 10)],
  flav=[('MILITARY', 6)],
  pedia="Defeated by Napoleon and held by the peace to an army of forty-two thousand men, Prussia tried to train more men "
        "than it was allowed to keep: under Gerhard von Scharnhorst some recruits were drilled for a short time and then "
        "sent home. The law of 1814 made short service the rule: young men served a few years with the colours, then "
        "stayed liable to recall, first in the reserve and later in the Landwehr. When war came, the General Staff under "
        "Helmuth von Moltke called up the reservists and brought them to the frontier by railway timetable, against "
        "Austria in 1866 and against France in 1870. Other powers copied the system before 1914. Switzerland kept its "
        "own form, in which every soldier trains, keeps his rifle at home and returns for periodic training. Such an "
        "army costs little in peace and grows large in days.",
  strategy="Short service, long reserves: reservists can be called up in war, a large army costs little upkeep in peace "
           "and new units arrive trained. Every call-up empties homes, so war weariness grows.",
  icon=('A rifle on wall pegs above a farmhouse table',
        'Inside a plain farmhouse room: a bolt-action rifle resting on two wooden pegs on a whitewashed wall, a soldier\'s '
        'cap hanging on a third peg, a printed call-up notice pinned beside them. Whitewash, wood brown and field grey.'))

# ====================================================================================================== RELIGION
C(key='CIVIL_RELIGION', option='RELIGION', name='Civil Religion', tech='TECH_HZ_NATIONAL_SYMBOLS', fallback='TECH_ROMANTICISM',
  upkeep='MEDIUM', anarchy=1,
  eff=[('CommerceModifiers', (0, 0, 4, 0)),
       ('iCivicHappiness', 1),
       ('iNonStateReligionHappiness', 1),
       ('iWarWearinessModifier', -10),
       ('iNumCitiesMaintenanceModifier', 10)],
  flav=[('CULTURE', 4), ('MILITARY', 1)],
  pedia="In the next to last chapter of The Social Contract (1762) Jean-Jacques Rousseau asked for a civil religion: a "
        "few simple articles that every citizen should profess, namely the existence of a beneficent God, the life to "
        "come, the happiness of the just and the punishment of the wicked, and the sanctity of the social contract and "
        "the laws, with one article forbidden, intolerance. Each person might hold any other faith besides. "
        "Revolutionary France staged such rites in the Festival of the Supreme Being in June 1794. In 1967 the "
        "sociologist Robert Bellah argued in the journal Daedalus that the United States had long had a civil religion "
        "distinct from its churches: God named in presidents' inaugural addresses, holy days such as Memorial Day and "
        "Thanksgiving, and Lincoln's words on sacrifice. Shared rites bind citizens of every faith and sustain "
        "them in war.",
  strategy="A shared civic creed beside every faith, with no state church: culture rises, cities are content, believers of "
           "every faith feel at home and the nation bears war more steadily. Its festivals add to the cost of every city.",
  icon=('A flame on a stone altar under a plain striped flag',
        'A low square stone altar with a single steady flame, and behind it a flag of plain horizontal stripes without any '
        'emblem hanging from a pole with a laurel wreath at its foot. Stone grey, flame orange, muted stripes on blue.'))

C(key='LIBERATION_THEOLOGY', option='RELIGION', name='Liberation Theology', tech='TECH_HZ_SLUM_UPGRADING',
  fallback='TECH_URBAN_CULTURE', upkeep='LOW', anarchy=1,
  eff=[('bStateReligion', 1),
       ('iStateReligionHappiness', 1),
       ('iCivicPercentAnger', -5),
       ('CommerceModifiers', (-3, 0, 3, 0))],
  flav=[('RELIGION', 4), ('GROWTH', 2)],
  pedia="In 1968 the Catholic bishops of Latin America met at Medellin in Colombia and resolved that the church must "
        "stand with the poor against the injustice that kept them poor. In 1971 the Peruvian priest Gustavo Gutierrez "
        "published A Theology of Liberation, which read the Gospel from the side of the oppressed and asked what "
        "salvation means for people without land or work. In small base communities, above all in Brazil, lay people met "
        "to read scripture together and to organise for water, schools and land. The bishops' conference at Puebla in "
        "1979 spoke of a preferential option for the poor. Archbishop Oscar Romero of San Salvador, who preached against "
        "the killings in his country, was shot at the altar in March 1980; the Church declared him a saint in 2018. The "
        "Vatican warned in 1984 against borrowing from Marxism.",
  strategy="The faith stands beside the poor: believers in the state religion are more content, a share of the unrest in "
           "every city disappears and culture grows. Alms and schools for the poor cost gold.",
  icon=('A wooden cross above tin-roofed houses at dawn',
        'A simple wooden cross standing on a hillside above a cluster of small houses with corrugated tin roofs, a few '
        'lit windows, warm dawn light rising behind. Weathered wood, rust and silver roofs, orange and violet sky.'))

# ====================================================================================================== SOCIETY
C(key='CIVIC_NATIONALISM', option='SOCIETY', name='Civic Nationalism', tech='TECH_HZ_NATIONAL_SYMBOLS', fallback='TECH_ROMANTICISM',
  upkeep='MEDIUM', anarchy=1,
  eff=[('CommerceModifiers', (2, 0, 4, 0)),
       ('iCivicHappiness', 1),
       ('iGreatGeneralRateModifier', 10)],
  flav=[('CULTURE', 3), ('MILITARY', 2)],
  pedia="On 11 March 1882 the French scholar Ernest Renan gave a lecture at the Sorbonne, What is a Nation? He rejected "
        "race, language, religion and geography as its foundation: a nation is a soul, a shared memory of sacrifices "
        "and the present wish to live together, and its existence is a daily plebiscite. Switzerland, with several "
        "languages and two great confessions, served him as an example. In 1944 the historian Hans Kohn contrasted a "
        "nationalism of citizens, bound by laws and loyalty to common institutions, with nationalisms built on descent. "
        "Revolutionary France had shown the power of the first kind: in August 1793 the Convention decreed a levee en "
        "masse that called all French citizens to the defence of the republic. A nation that anyone may join by taking "
        "up its laws gains loyal citizens and willing soldiers.",
  strategy="A nation of citizens, not of descent: gold and culture rise, cities are content and great generals arise "
           "sooner from willing citizen soldiers.",
  icon=('Many hands holding up one plain banner',
        'A long plain banner in two colours held up high by six raised hands of different skin tones, seen from below '
        'against an open sky; no emblem on the banner. Bright banner colours, warm hands, clear blue sky.'))

C(key='FREE_PRESS', option='SOCIETY', name='Free Press', tech='TECH_HZ_PAMPHLETEERING', fallback='TECH_LIBERALISM',
  upkeep='MEDIUM', anarchy=1,
  eff=[('CommerceModifiers', (0, 5, 5, -5)),
       ('iGreatPeopleRateModifier', 10),
       ('iWarWearinessModifier', 15)],
  pair=[('BuildingHappinessChanges', [('BUILDING_HZ_PAMPHLET_PRESS', 1)])],
  flav=[('SCIENCE', 3), ('CULTURE', 3)],
  pedia="In 1644 John Milton published Areopagitica, a speech to Parliament against the licensing of books: who kills a "
        "man kills a reasonable creature, he wrote, but he who destroys a good book kills reason itself. Licensing came "
        "back with the Restoration, but in 1695 the House of Commons let the Licensing Act lapse, and English printers "
        "no longer needed leave to print. In 1735 a New York jury acquitted the printer John Peter Zenger of seditious "
        "libel against the governor. Sweden abolished censorship by law in 1766 and Denmark in 1770, and in 1791 the "
        "First Amendment forbade the American Congress to abridge the freedom of the press. Cheap print carried science "
        "and argument to every town, and bad news as well: the reports of William Howard Russell from the Crimea in "
        "1854 turned British opinion against the conduct of the war.",
  strategy="Printers are free of the censor: research and culture rise, great people appear sooner and every Pamphlet "
           "Press pleases its city. Secrets leak into print, and the press reports every hardship of war.",
  icon=('A hand press lifting a fresh sheet beside a broken padlock',
        'A wooden hand printing press seen from the side, a freshly printed sheet curling up from the bed, and on the '
        'floor beside it an iron padlock broken open. Dark oak, white paper with black lines, rust on a warm ochre ground.'))

# ====================================================================================================== ECONOMY
C(key='JUST_WEIGHTS', option='ECONOMY', name='Just Weights', tech='TECH_HZ_MARKET_WARDENS', fallback='TECH_CODE_OF_LAWS',
  upkeep='LOW', anarchy=1, ai=2,
  eff=[('CommerceModifiers', (5, 0, 0, 0)),
       ('BuildingHappinessChanges', [('BUILDING_MARKET_SCALES', 1)]),
       ('PropertyManipulators', [('PROPERTY_CRIME', -3)])],
  flav=[('GOLD', 4)],
  pedia="\"A false balance is abomination to the Lord: but a just weight is his delight,\" says the Book of Proverbs, "
        "and cities enforced it. Aristotle's Constitution of the Athenians describes ten market wardens, the "
        "agoranomoi, who saw that goods were sold pure and unadulterated, and ten metronomoi who made sure that sellers "
        "used just weights and measures. In Rome the aediles policed the markets, and their edict on the sale of slaves "
        "and animals made sellers declare defects. Magna Carta in 1215 promised one measure of wine, of ale and of corn "
        "throughout England. In the cities of the Islamic world the muhtasib walked the markets, tested scales and "
        "punished cheats. Where buyers can trust the weight, strangers trade freely and the market pays its dues.",
  strategy="Honest measures in the market: gold rises in every city, the public Market Scales make their cities content "
           "and cheating falls.",
  icon=('A level bronze balance with stamped weights',
        'A bronze balance scale hanging perfectly level, its two pans empty, with a row of stamped bronze weights of '
        'falling size standing in front of it on a stone counter. Bronze and green patina on a warm sand ground.'))

C(key='MARKET_DESIGN', option='ECONOMY', name='Market Design', tech='TECH_HZ_MECHANISM_DESIGN', fallback='TECH_HZ_DISTRIBUTED_LEDGERS',
  upkeep='MEDIUM', anarchy=1,
  eff=[('CommerceModifiers', (6, 3, 0, 0)),
       ('TradeYieldModifiers', (0, 0, 3)),
       ('iExtraHealth', 1),
       ('iCorporationMaintenanceModifier', -15)],
  flav=[('GOLD', 5)],
  pedia="Markets need not grow by accident; they can be engineered. In 1962 the mathematicians David Gale and Lloyd "
        "Shapley showed how to match applicants to colleges so that no applicant and college would both rather have each "
        "other than the partners they were given, a method called deferred acceptance. From July 1994 the United States "
        "Federal Communications Commission sold radio licences in simultaneous auctions designed with the help of the "
        "economists Paul Milgrom and Robert Wilson, which raised billions of dollars and were copied abroad. Alvin Roth "
        "redesigned the match of American medical graduates to hospitals in the late 1990s and the assignment of pupils to New "
        "York high schools in 2003, and helped to found kidney exchanges in which patients swap willing but unsuited "
        "donors. Roth and Shapley shared the Nobel prize in economics in 2012, Milgrom and Wilson in 2020.",
  strategy="Auctions and matching rules built by economists: gold and research rise, trade pays more, corporations cost "
           "less to run and organ exchanges keep citizens healthier.",
  icon=('Two columns of dots joined pair by pair',
        'Two neat columns of coloured dots facing each other, every dot on the left joined to one dot on the right by a '
        'clean straight line, and a small wooden auction gavel lying below. Bright dots and lines on a dark slate ground.'))


# ---------------------------------------------------------------------------------------------------------------- technologies
def read_tsv(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def tech_tables():
    """-> plan {type: (era, x_new)} of the round-11 rows of TECH_PLAN_R11.tsv, live {type: (era, x_new)} of live techs"""
    plan = {}
    for r in read_tsv(os.path.join(R11, 'TECH_PLAN_R11.tsv')):
        if r.get('round') == '11':
            plan[r['type']] = (r['era'].upper(), int(r['x_new']))
    grid = {r['type']: int(r['x_new']) for r in read_tsv(os.path.join(R11, 'weave', 'grid_after.tsv'))}
    live = {}
    for r in read_tsv(os.path.join(R11, 'scout', 'r11-scout-state', 'techs_live.tsv')):
        if r['type'] in grid:
            live[r['type']] = (r['era'].upper(), grid[r['type']])
    return plan, live


def resolve(e, plan, live):
    """-> (tech used, era, new-grid column, how)"""
    t = e['tech']
    if t in plan:
        return (t,) + plan[t] + ('plan',)
    if t in live:
        return (t,) + live[t] + ('live',)
    fb = e.get('fallback')
    assert fb and fb in live, '%s: %s is not in the plan and the fallback %s is not live' % (e['key'], t, fb)
    return (fb,) + live[fb] + ('fallback (plan lacks %s)' % t,)


# ---------------------------------------------------------------------------------------------------------------- writer
ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iStateReligionGreatPeopleRateModifier',
         'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iExtraHealth', 'iFreeExperience',
         'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier', 'iMilitaryProductionModifier',
         'iFreeUnitUpkeepMilitaryPopPercent', 'iHappyPerMilitaryUnit', 'iMaxConscript', 'iExpInBorderModifier',
         'iLargestCityHappiness', 'iCivicHappiness', 'iWarWearinessModifier', 'iFreeSpecialist', 'iTradeRoutes', 'bNoForeignTrade',
         'bNoCorporations', 'bNoForeignCorporations', 'iCivicPercentAnger', 'bStateReligion', 'bNoNonStateReligionSpread',
         'iStateReligionHappiness', 'iNonStateReligionHappiness', 'iStateReligionUnitProductionModifier',
         'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience', 'YieldModifiers', 'CapitalYieldModifiers',
         'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces',
         'Hurrys', 'SpecialistValids', 'BuildingHappinessChanges', 'BuildingHealthChanges',
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iRevIdxLocal', 'iRevIdxNational',
         'iRevIdxSwitchTo', 'iRevReligiousFreedom', 'iRevLaborFreedom', 'iRevEnvironmentalProtection', 'iRevDemocracyLevel',
         'bCommunism', 'bCanDoElection', 'iNationalCaptureProbabilityModifier', 'iNationalCaptureResistanceModifier',
         'WeLoveTheKing', 'iAttitudeShareMod', 'UnitCombatProductionModifiers', 'BuildingProductionModifiers',
         'iForeignTradeRouteModifier', 'UnitProductionModifiers', 'CivicAttitudeChanges', 'iPopulationgrowthratepercentage',
         'iFreeUnitUpkeepCivilianPopPercent', 'Flavors', 'FreeSpecialistCounts']

YIELD3 = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers')
COMM4 = ('CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
PAIRS = {  # tag -> (entry element, type element, value element)
    'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
    'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'iHealthChange'),
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
    'UnitProductionModifiers': ('UnitProductionModifier', 'UnitType', 'iProductionModifier'),
    'UnitCombatProductionModifiers': ('UnitCombatProductionModifier', 'UnitCombatType', 'iProductionModifier'),
    'SpecialistValids': ('SpecialistValid', 'SpecialistType', 'bValid'),
    'FreeSpecialistCounts': ('FreeSpecialistCount', 'SpecialistType', 'iFreeSpecialistCount'),
    'Hurrys': ('Hurry', 'HurryType', 'bHurry'),
    'Flavors': ('Flavor', 'FlavorType', 'iFlavor'),
}


def effects(e):
    """the civic's effect lines, with the round-11 pairings merged in when PAIR_R11 is on"""
    eff = [(k, list(v) if isinstance(v, list) else v) for k, v in e['eff']]
    if PAIR_R11:
        for tag, items in e.get('pair', []):
            ok = []
            for b, n in items:
                owner, thread = STAGED_B.get(b), DRAFT_B.get(e['tech'])
                if owner and owner == thread:
                    ok.append((b, n))
                else:
                    SKIPPED_PAIRS.append('%s: %s skipped (staged by %s; planned technology %s belongs to %s)'
                                         % (e['key'], b, owner or 'nobody', e['tech'], thread or 'no round-11 thread'))
            items = ok
            if not items:
                continue
            for i, (k, v) in enumerate(eff):
                if k == tag:
                    eff[i] = (k, v + items)
                    break
            else:
                eff.append((tag, list(items)))
    return eff


def xml_value(tag, v):
    if tag in YIELD3:
        assert len(v) == 3, tag
        return [('iYield', x) for x in v]
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    if tag == 'PropertyManipulators':
        return [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                    ('GameObjectType', 'GAMEOBJECT_CITY'), ('RelationType', 'RELATION_ASSOCIATED'),
                                    ('iAmountPerTurn', n)]) for p, n in v]
    assert isinstance(v, (int, str)), (tag, v)
    return v


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def civic_tags(e):
    t = 'CIVIC_HZ_' + e['key']
    d = [('CivicOptionType', 'CIVICOPTION_' + e['option']), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', e['used'][0]), ('iAnarchyLength', e['anarchy']), ('Upkeep', 'UPKEEP_' + e['upkeep'])]
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += effects(e) + list(e.get('rev', []))
    if e.get('wltk'):
        d.append(('WeLoveTheKing', e['wltk']))
    if e['flav']:
        d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


def civic_xml(e):
    out = ['\t\t<CivicInfo>']
    for tag, v in civic_tags(e):
        emit(out, 3, tag, xml_value(tag, v))
    out.append('\t\t</CivicInfo>')
    return out


# ---------------------------------------------------------------------------------------------------------------- short forms
def short(tag, v):
    s = {'iCivicHappiness': '%+d happy', 'iLargestCityHappiness': '%+d happy in the largest cities',
         'iDistanceMaintenanceModifier': 'distance maintenance %+d', 'iNumCitiesMaintenanceModifier': 'city-count maintenance %+d',
         'iOtherAreaMaintenanceModifier': 'other-area maintenance %+d', 'iCorporationMaintenanceModifier': 'corporation maintenance %+d',
         'iWarWearinessModifier': 'war weariness %+d', 'iMilitaryProductionModifier': 'military production %+d',
         'iGreatPeopleRateModifier': 'great people %+d', 'iGreatGeneralRateModifier': 'great generals %+d',
         'iFreeExperience': '%+d XP', 'iCivicPercentAnger': 'anger %+d percent of citizens',
         'iStateReligionHappiness': '%+d happy with the state religion', 'iNonStateReligionHappiness': '%+d happy per other religion',
         'iExtraHealth': '%+d health', 'iMaxConscript': 'draft %d', 'iForeignTradeRouteModifier': 'foreign routes %+d percent',
         'iFreeUnitUpkeepMilitaryPopPercent': 'free military upkeep %d per 100 citizens'}
    if tag in s:
        return s[tag] % v
    if tag == 'bStateReligion':
        return 'state religion'
    if tag == 'iTradeRoutes':
        return '%+d trade route%s' % (v, '' if abs(v) == 1 else 's')
    if tag in YIELD3:
        return {'YieldModifiers': 'yields', 'CapitalYieldModifiers': 'capital yields', 'TradeYieldModifiers': 'trade yields'}[tag] + \
            ' %s (F/P/C)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag in COMM4:
        return {'CommerceModifiers': 'commerce', 'CapitalCommerceModifiers': 'capital commerce',
                'SpecialistExtraCommerces': 'per specialist'}[tag] + ' %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == 'PropertyManipulators':
        return ', '.join('%s %+d' % (p.replace('PROPERTY_', '').lower().replace('_', ' '), n) for p, n in v)
    if tag in PAIRS:
        word = {'BuildingHappinessChanges': 'happy', 'BuildingHealthChanges': 'health', 'BuildingProductionModifiers': 'production',
                'UnitProductionModifiers': 'production', 'UnitCombatProductionModifiers': 'production'}[tag]
        return '; '.join('%s %+d %s' % (t.split('_', 1)[1].replace('HZ_', '').replace('_', ' ').title(), n, word) for t, n in v)
    return '%s %s' % (tag, v)


def summary(e):
    parts = [short(k, v) for k, v in effects(e)]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


# ---------------------------------------------------------------------------------------------------------------- checks + main
def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def main():
    plan, live = tech_tables()
    problems = []
    seen = set()
    for e in CIVICS:
        e['used'] = resolve(e, plan, live)
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
            if '--' in s:
                problems.append('%s %s: double hyphen' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 2:
            problems.append('%s strategy has %d sentences' % (k, sentences(e['strategy'])))
        if words(e['strategy']) > 45:
            problems.append('%s strategy has %d words (at most 45)' % (k, words(e['strategy'])))
        if e['used'][2] <= 24:
            problems.append('%s: technology %s at new-grid column %d (cut-off 24)' % (k, e['used'][0], e['used'][2]))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    mod = os.path.join(ID, 'Modules', 'Horizons')
    txt = os.path.join(ID, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ID (round 11 "Grandeur"): %d civics in the live categories Government, Rule, Power, '
           'Military, Religion, Society and Economy. Generated by _work\\gen_id.py%s - do not edit by hand. -->'
           % (len(CIVICS), ' (round-11 building pairings ON)' if PAIR_R11 else ''),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e in CIVICS:
        xml += civic_xml(e)
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_ID_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    for e in CIVICS:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    for k, v in EXTRA_TEXT:
        text(k, v)
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_ID_CIV4GameText.xml'), t)

    rows = ['id\tkind\tsubject\tbrief']
    for e in CIVICS:
        rows.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                               'Civic button for "%s" (category %s). %s One bold symbol, no text, readable at 48 pixels.'
                               % (e['name'], e['option'].title(), e['icon'][1]))))
    write(os.path.join(ID, 'art_ID.tsv'), rows)

    tab = ['category\tname\ttype\tera\ttech\tcol\tupkeep\tanarchy\teffects']
    used = ['type\tplanned\tfallback\tused\tera\tcol\thow']
    for e in CIVICS:
        tech, era, col, how = e['used']
        tab.append('\t'.join((e['option'].title(), e['name'], 'CIVIC_HZ_' + e['key'], era.title(), tech, str(col), e['upkeep'],
                              str(e['anarchy']), summary(e))))
        used.append('\t'.join(('CIVIC_HZ_' + e['key'], e['tech'], e.get('fallback') or '-', tech, era, str(col), how)))
    write(os.path.join(HERE, 'table_ID.txt'), tab)
    write(os.path.join(HERE, 'techs_used_ID.tsv'), used)

    print('civics %d; text keys %d; art rows %d; round-11 pairings %s' % (
        len(CIVICS), 3 * len(CIVICS) + len(EXTRA_TEXT), len(rows) - 1, 'ON' if PAIR_R11 else 'off'))
    for e in CIVICS:
        tech, era, col, how = e['used']
        print('  %-10s %-24s %-11s %-34s x%-4d %-7s pedia %3d w  strategy %2d w | %s' % (
            e['option'], e['name'], era.title(), tech, col, e['upkeep'], words(e['pedia']), words(e['strategy']), how))
    for s in sorted(set(SKIPPED_PAIRS)):
        print('  pairing ' + s)
    print('written: Horizons_ID_CIV4CivicInfos.xml, Horizons_ID_CIV4GameText.xml, art_ID.tsv, _work\\table_ID.txt, '
          '_work\\techs_used_ID.tsv')


if __name__ == '__main__':
    main()
