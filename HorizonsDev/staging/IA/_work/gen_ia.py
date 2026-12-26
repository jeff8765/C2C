# -*- coding: ascii -*-
"""Generator for Horizons batch IA (round 11 "Grandeur"): the new civic category Family and its 11 civics.

    python gen_ia.py        (from anywhere; reads content\\r11\\TECH_PLAN_R11.tsv at generation time)

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_IA_CIV4CivicOptionInfos.xml     the option CIVICOPTION_HZ_FAMILY
    ..\\Modules\\Horizons\\Horizons_IA_CIV4CivicInfos.xml           11 civics (the default, Kin Band, first; then by column)
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_IA_CIV4GameText.xml
    ..\\art_IA.tsv                                                 11 icon requests
    table_IA.txt (here)                                           the short table for the notes
Edit here, re-run, then run verify_ia.py (and compare_ia.py). Never hand-edit the generated files.

Shape: staging\\VP (round 8's category Purpose) - the option file, the tech-less default, the tag order.
Numbers: content\\r11\\civics\\CIVICS_PLAN_R11.tsv (batch IA) and DECISIONS_R11 6 (anarchy: Family 0, the two Ancient
clans 1); building lines by me (notes_IA.md "Numbers").

How an entry is written
    key       <NAME> of CIVIC_HZ_<NAME>
    era       the plan's era (the verifier checks it against the column of the technology used)
    tech      the plan's technology; fallback = the live technology used while TECH_PLAN_R11.tsv does not hold it
              (tech None = the default: no upkeep, no anarchy, NO effect tag)
    upkeep    LOW / MEDIUM / HIGH
    anarchy   iAnarchyLength
    ai        iAIWeight (per city, <= 10; 0 = no tag)
    eff       ordered (tag, value) list. int for scalar tags; (g, r, c, e) CommerceModifiers; (f, p, c) YieldModifiers;
              [(BUILDING, n), ...] BuildingHappinessChanges
    flav      AI flavours (FLAVOR_ omitted)
    pedia, strategy, icon=(subject, brief)

Building lines name live buildings and the Cradle's (batch RD) staged buildings that RD's notes offer to IA ("For
other batches"). USE_RD switches the RD names on; a RD Type that is not staged (any more) is DROPPED from the line
with a printed RD-PENDING note, so the XML never names an unknown Type.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IA = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import live_ia

BATCH = 'IA'
OPTION_NEW = 'CIVICOPTION_HZ_FAMILY'
OPTION_KEY = 'HZ_FAMILY'
OPTION_NAME = 'Family'
OPTION_ABBR = 'Fam.'
USE_RD = True
RD_TYPES = {'BUILDING_HZ_BIRTHING_HOUSE', 'BUILDING_HZ_FOUNDLING_WHEEL', 'BUILDING_HZ_JUVENILE_COURT',
            'BUILDING_HZ_FAMILY_PLANNING_CLINIC', 'BUILDING_HZ_GERIATRIC_WARD', 'BUILDING_HZ_SPACEBORN_CRECHE'}

CIVICS = []


def C(**k):
    k.setdefault('ai', 0)
    k.setdefault('fallback', None)
    CIVICS.append(k)


# ====================================================================================================== FAMILY
# The first entry is the default of the category: no tech, no upkeep, no anarchy weight and NO effect tag at all
# (an old save receives it without its effects being applied, ENGINE_FACTS_R7_CIVIC.md section 6c).
C(key='KIN_BAND', name='Kin Band', era='PREHISTORIC', tech=None, upkeep=None, anarchy=0, eff=[], flav=[],
  pedia="For most of the human past people lived in bands: small groups of relatives and in-laws, rarely more than "
        "thirty to fifty people, who camped, hunted, gathered and moved together. The Hadza of Tanzania, among the "
        "last peoples to live by foraging, still live in camps of twenty to thirty, and in the berry season camps of "
        "more than a hundred may gather. A band had no written law. Who belonged to whom was known by living "
        "together, by the names that tied each person to parents, siblings and in-laws, and by the gifts and duties "
        "that passed between families. Every child grew up among relatives, and the band itself was the family.",
  strategy="The way every people begins: it costs nothing and does nothing. Choose a family order once your people "
           "are ready to grow.",
  icon=('A ring of figures around a campfire',
        'A small campfire on bare earth at dusk, ringed by a few seated silhouettes of adults and children close '
        'together under a vast violet sky, a single shelter of branches behind them. Ember orange, earth brown and '
        'violet.'))

C(key='MATRILINEAL_CLANS', name='Matrilineal Clans', era='ANCIENT', tech='TECH_MATRIARCHY', upkeep='LOW', anarchy=1,
  eff=[('iPopulationgrowthratepercentage', -5),
       ('iExtraHealth', 1)],
  flav=[('GROWTH', 2)],
  pedia="In many societies a child belongs to the mother's clan. Among the Minangkabau of West Sumatra, ancestral "
        "land and the great houses with their horn-shaped roofs pass from mother to daughter, while a council of the "
        "mother's brothers and uncles helps to run the family's affairs. Among the Akan of Ghana the abusua, the "
        "mother's lineage, governs inheritance and succession to high office, and the queen mother puts forward the "
        "candidate for chief. Among the Haudenosaunee a married couple lived in the longhouse of the wife's "
        "relatives, and the clan mothers chose the chiefs who spoke for the clan in council and could remove one "
        "who led badly. Matrilineal descent is not rule by women, since authority often lay with the men of the "
        "mother's line. What it secured was the continuity of land, house and name through women.",
  strategy="Descent through the mother keeps households together: cities grow a little faster and are healthier. "
           "A sidegrade of descent through the father.",
  icon=('A longhouse with a woman at its door',
        'A long bark-covered longhouse with a rounded roof in a forest clearing, a woman in a red shawl standing at '
        'its open door holding a child by the hand, smoke rising from roof holes. Bark brown, forest green and red.'))

# plan: Y 0/2/0 - replaced by great people +5 (live precedent: round 7's Council of Elders, Prehistoric, GP +5): a yield
# line that no later Family civic carries would make the Ancient sidegrade beat every later rung wherever happiness
# is not short (notes_IA.md "Ladder").
C(key='PATRILINEAL_CLANS', name='Patrilineal Clans', era='ANCIENT', tech='TECH_PATRIARCHY', upkeep='LOW', anarchy=1,
  eff=[('iPopulationgrowthratepercentage', -5),
       ('iGreatPeopleRateModifier', 5)],
  flav=[('GROWTH', 1), ('CULTURE', 1)],
  pedia="In other societies descent and property follow the father. A Roman citizen carried the name of his gens, "
        "his father's clan, and the father of the household, the paterfamilias, held legal power over his children "
        "for as long as he lived: even grown sons stayed under his authority and could not become heads of a "
        "household in their own right while he was alive. In China a lineage traced its men back to a founding "
        "ancestor, kept a written genealogy and made offerings in an ancestral hall, and in the eleventh century "
        "the statesman Fan Zhongyan founded a charitable estate for his clan that paid for the schooling and support "
        "of its members. A famous name carried weight: in Rome a man who was the first of his family to reach the "
        "consulship was called a new man, novus homo.",
  strategy="Descent through the father carries a family's name and ambitions: cities grow a little faster and great "
           "people arise a little more often. A sidegrade of descent through the mother.",
  icon=('An ancestral tablet hall with a family tree scroll',
        'A small wooden ancestral hall with a curved tiled roof, its doors open on rows of lacquered name tablets, '
        'and in front an unrolled scroll drawn with a branching family tree. Lacquer red, dark wood and paper '
        'cream.'))

# plan: TECH_CONFUCIANISM - but that is a religion-founding technology with bGlobal 1, which only ONE team can ever
# research (CvPlayer.cpp 8365 canResearch: a global tech known to any team is closed to all others). Same column
# (new grid 41), same era, not global: TECH_PHILOSOPHY (notes_IA.md "Deviations from the plan").
C(key='FILIAL_DUTY', name='Filial Duty', era='CLASSICAL', tech='TECH_PHILOSOPHY', upkeep='LOW', anarchy=0,
  eff=[('iPopulationgrowthratepercentage', -5),
       ('iExtraHealth', 1),
       ('iCivicHappiness', 1),
       ('iGreatPeopleRateModifier', 5),
       ('CommerceModifiers', (0, 0, 1, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_BIRTHING_HOUSE', 1)])],
  flav=[('GROWTH', 2), ('CULTURE', 1)],
  pedia="The Classic of Filial Piety, written in the late Warring States or early Han period as a conversation "
        "between Confucius and his disciple Zengzi, teaches that as people serve their fathers, so they serve their "
        "rulers. In 134 BC the Han emperor Wu ordered each commandery to recommend one filial and one incorrupt man, "
        "xiaolian, for office, and the recommendation became a regular road into government. Rome honoured pietas, the duty owed to gods, country and parents: Virgil's Aeneas carries his "
        "old father Anchises on his shoulders out of burning Troy. The Ten Commandments of the Hebrew Bible say, "
        "Honour thy father and thy mother, that thy days may be long upon the land. A people that honours its "
        "elders keeps households whole and raises its gifted children to serve.",
  strategy="Honour for parents and elders: cities grow faster and are healthier and more content, great people "
           "come more often and the rites of the household add a little culture. Every gain of the clans, and more.",
  icon=('A son carrying his old father on his back',
        'A young man in a simple robe walking forward with his white-bearded old father carried on his back, the '
        'father holding a walking staff, a red sunset behind them. Robe blue, sunset red and silver hair.'))

C(key='MARRIAGE_BY_CONSENT', name='Marriage by Consent', era='MEDIEVAL', tech='TECH_THEOLOGY', upkeep='LOW', anarchy=0, ai=4,   # review: LOW (ladder, 161 cities)
  eff=[('iPopulationgrowthratepercentage', -8),
       ('iExtraHealth', 1),
       ('iCivicHappiness', 1),
       ('iGreatPeopleRateModifier', 5),
       ('CommerceModifiers', (0, 0, 2, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_BIRTHING_HOUSE', 1), ('BUILDING_HZ_FOUNDLING_WHEEL', 1)])],
  flav=[('GROWTH', 2), ('CULTURE', 2)],
  pedia="Who makes a marriage, the families or the couple? The churchmen of medieval Europe answered that it is the "
        "consent of the two. Peter Lombard, teaching in Paris in the twelfth century, held that the mutual consent of "
        "the parties makes a marriage that cannot be dissolved, and Pope Alexander III, who reigned from 1159 to "
        "1181, endorsed his teaching. A promise given in the present tense bound the couple even without a priest or "
        "witnesses. To stop secret unions, the Fourth Lateran Council of 1215 ordered banns to be announced in church "
        "before a wedding. In Islamic law marriage is a contract, and the Hanafi and Hanbali schools require the "
        "consent of a bride who has come of age. Families still arranged most matches, but the couple's word now "
        "counted.",
  strategy="A marriage needs the word of both: cities grow faster and gain some culture, on top of everything the "
           "honour of elders gave.",
  icon=('Two joined hands under a pointed church arch',
        'Two right hands clasped in the centre, one in a dark sleeve and one in a pale embroidered sleeve, framed by '
        'a pointed stone arch with a small rose window above. Warm stone, deep blue and gold thread.'))

C(key='COMPANIONATE_MARRIAGE', name='Companionate Marriage', era='RENAISSANCE', tech='TECH_ENLIGHTENMENT', upkeep='LOW',
  anarchy=0, ai=4,
  eff=[('iPopulationgrowthratepercentage', -8),
       ('iExtraHealth', 1),
       ('iCivicHappiness', 2),
       ('iGreatPeopleRateModifier', 10),
       ('CommerceModifiers', (0, 0, 3, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_BIRTHING_HOUSE', 1), ('BUILDING_HZ_FOUNDLING_WHEEL', 1),
                                     ('BUILDING_ORPHANAGE', 1)])],
  flav=[('GROWTH', 2), ('CULTURE', 3)],
  pedia="In 1965 the demographer John Hajnal described a European marriage pattern found west of a line from "
        "Trieste to Saint Petersburg: men and women married late, in their middle twenties, many never married at "
        "all, and a new couple set up a household of its own instead of moving in with parents. The English Book of "
        "Common Prayer of 1549 named as one cause of marriage the mutual society, help and comfort that the one ought "
        "to have of the other. In 1977 the historian Lawrence Stone argued in The Family, Sex and Marriage in England "
        "that affectionate, companionate marriage became widespread only in the eighteenth century; medievalists "
        "answered with evidence of loving marriages long before. Ideals changed all the same, and the household came "
        "to be seen as a partnership of two people who had chosen each other.",
  strategy="Marriage as a partnership of two people: more content cities, more great people and more culture, on "
           "top of every earlier family order.",
  icon=('A couple reading together by a window',
        'A man and a woman seated side by side at a small table by a tall bright window, sharing one open book, a '
        'teapot and a candle beside them. Soft daylight cream, walnut brown and sage green.'))

C(key='PROTECTED_CHILDHOOD', name='Protected Childhood', era='INDUSTRIAL', tech='TECH_HZ_CHILD_PROTECTION',
  fallback='TECH_HZ_PEDAGOGY', upkeep='LOW', anarchy=0, ai=4,
  eff=[('iPopulationgrowthratepercentage', -10),
       ('iExtraHealth', 2),
       ('iCivicHappiness', 2),
       ('iGreatPeopleRateModifier', 10),
       ('CommerceModifiers', (0, 2, 3, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_KINDERGARTEN', 1), ('BUILDING_ORPHANAGE', 1),
                                     ('BUILDING_HZ_JUVENILE_COURT', 1)])],
  flav=[('GROWTH', 3), ('SCIENCE', 2)],
  pedia="Until the nineteenth century most children worked as soon as they could. Britain's Factory Act of 1833 "
        "barred children under nine from most factories and set up a professional inspectorate to enforce it; other "
        "countries passed their own laws, and schooling became compulsory across Europe and North America. After the "
        "case of a beaten ten-year-old girl in 1874, New York founded the world's first society for the protection of "
        "children, and in 1899 Illinois heard the first juvenile court case in the United States, treating young "
        "offenders as children to be helped. In 1900 the Swedish writer Ellen Key called the coming age the century "
        "of the child, and in 1924 the League of Nations adopted the Declaration of the Rights of the Child, drafted "
        "by Eglantyne Jebb. Childhood became a protected time for growing, learning and play.",
  strategy="Children kept alive, safe and in school: faster growth, better health and more research, and the "
           "kindergartens, orphanages and juvenile courts make cities more content.",
  icon=('A child with a slate under a sheltering hand',
        'A small child seated on a school bench writing on a slate, and above the child a large open adult hand '
        'held like a roof, against a pale schoolroom wall with a blackboard. Slate grey, ochre and soft blue.'))

C(key='PLANNED_FAMILIES', name='Planned Families', era='ATOMIC', tech='TECH_HZ_FAMILY_PLANNING',
  fallback='TECH_COUNTERCULTURE', upkeep='LOW', anarchy=0, ai=5,
  eff=[('iPopulationgrowthratepercentage', -10),
       ('iExtraHealth', 2),
       ('iCivicHappiness', 2),
       ('iGreatPeopleRateModifier', 15),
       ('CommerceModifiers', (2, 3, 3, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_FAMILY_PLANNING_CLINIC', 1), ('BUILDING_DAY_CARE_CENTER', 1),
                                     ('BUILDING_HZ_KINDERGARTEN', 1)])],
  flav=[('GROWTH', 3), ('SCIENCE', 2), ('GOLD', 1)],
  pedia="As fewer children died, parents chose to have fewer of them. In France births began to fall in the late "
        "eighteenth century, much earlier than in the rest of Europe; most of the world followed in the twentieth. "
        "Demographers call this the demographic transition. Smaller families could feed, school and care for each "
        "child better, and mothers could work outside the home. In 1994 the delegations of 179 nations met in Cairo "
        "at the International Conference on Population and Development and put reproductive rights and the education "
        "and empowerment of women at the centre of population policy. Some faiths teach against artificial "
        "contraception and honour large families. Where states imposed targets, as in India's compulsory "
        "sterilisation campaign of 1976 or China's one-child policy, imposed in 1980 and ended in 2015, choice gave "
        "way to coercion. Planned families choose for themselves.",
  strategy="Fewer, healthier, better-schooled children: gold and research join growth, health and great people, and "
           "family planning clinics, day care centres and kindergartens make cities more content.",
  icon=('A small family under a calendar sun',
        'Two parents and two children standing hand in hand on a green hill, seen from behind, looking toward a '
        'rising sun drawn as the circle of a calendar dial. Fresh green, sun yellow and clear sky blue.'))

C(key='BEANPOLE_FAMILIES', name='Beanpole Families', era='INFORMATION', tech='TECH_HZ_GERONTOLOGY',
  fallback='TECH_MOLECULAR_MEDICINE', upkeep='LOW', anarchy=0, ai=5,
  eff=[('iPopulationgrowthratepercentage', -12),
       ('iExtraHealth', 3),
       ('iCivicHappiness', 3),
       ('iGreatPeopleRateModifier', 15),
       ('CommerceModifiers', (2, 4, 4, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_GERIATRIC_WARD', 1), ('BUILDING_RETIREMENT_HOME', 1),
                                     ('BUILDING_DAY_CARE_CENTER', 1)])],
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  pedia="As lives grew longer and families smaller, the family tree changed its shape. Life expectancy at birth "
        "across the world rose from under fifty years in 1950 to more than seventy in the early twenty-first "
        "century, while the number of children per woman fell. Sociologists call the result the beanpole family: "
        "several generations alive at once, with few members in each. Many children now know their grandparents for decades, and "
        "grandparents have become a mainstay of child care while parents work. The old, in turn, are cared for by "
        "fewer children who are themselves growing old. A society that plans for four generations at once keeps "
        "its knowledge and its care inside the family.",
  strategy="Four living generations share the work of raising children: still faster growth, more health and "
           "contentment, and geriatric wards, retirement homes and day care centres make cities happier.",
  icon=('A tall thin family tree of five generations',
        'A tall slender tree with a single straight trunk and five short pairs of branches stacked one above the '
        'other, each holding one round portrait medallion, the oldest at the bottom. Bark brown, leaf green and '
        'medallion gold.'))

C(key='HABITAT_NATALISM', name='Habitat Natalism', era='TRANSHUMAN', tech='TECH_HZ_SPACEBORN_CHILDHOOD',   # review: final plan 166 = Transhuman
  fallback='TECH_HZ_SPIN_GRAVITY', upkeep='LOW', anarchy=0, ai=5,
  eff=[('iPopulationgrowthratepercentage', -15),
       ('iExtraHealth', 3),
       ('iCivicHappiness', 3),
       ('iGreatPeopleRateModifier', 20),
       ('CommerceModifiers', (2, 5, 4, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_SPIN_NURSERY', 2), ('BUILDING_HZ_SPACEBORN_CRECHE', 1),
                                     ('BUILDING_RETIREMENT_HOME', 1)])],
  flav=[('GROWTH', 5), ('SCIENCE', 2)],
  pedia="No human child has yet been conceived or born off the Earth, and nobody knows whether one could grow up "
        "normally without gravity. Experiments began with animals: quail chicks hatched from eggs aboard the Mir "
        "station in 1990, on the Spacelab-J mission of 1992 frog eggs were fertilised in orbit to see how tadpoles "
        "develop in weightlessness, and in 1994 small medaka fish mated aboard the shuttle Columbia and their eggs "
        "hatched there. A settlement that means to last cannot depend on ships from Earth for its people. The "
        "Stanford torus, studied by NASA in 1975, was a spinning wheel for ten thousand residents under a gravity "
        "close to the Earth's. Natalism, the policy of encouraging births, is old on Earth. In a habitat it means "
        "nurseries, creches and spin gravity for the first generation born there.",
  strategy="Space cities raise their own citizens: the strongest growth of the category before the Stellar era, and "
           "spin nurseries and creches make habitats much happier.",
  icon=('A cradle inside a spinning ring habitat',
        'A small white cradle seen inside the curved floor of a spinning ring habitat, the ring arcing up on both '
        'sides with tiny windows, and beyond it black space and a blue planet. White, steel grey and deep blue.'))

C(key='GENERATIONAL_KINSHIP', name='Generational Kinship', era='STELLAR', tech='TECH_HZ_WORLDSHIP_SOCIETIES',
  upkeep='LOW', anarchy=0, ai=6,
  eff=[('iPopulationgrowthratepercentage', -15),
       ('iExtraHealth', 3),
       ('iCivicHappiness', 4),
       ('iGreatPeopleRateModifier', 25),
       ('CommerceModifiers', (3, 6, 5, 0)),
       ('iCivicPercentAnger', -5),
       ('BuildingHappinessChanges', [('BUILDING_HZ_SPIN_NURSERY', 2), ('BUILDING_HZ_SPACEBORN_CRECHE', 1),
                                     ('BUILDING_HZ_GERIATRIC_WARD', 1)])],
  flav=[('GROWTH', 5), ('SCIENCE', 3), ('CULTURE', 2)],
  pedia="A ship bound for another star would carry not a crew but a people, and only their descendants would "
        "arrive. How many must set out? The anthropologist John Moore reckoned that 160 people would allow normal "
        "family life on a voyage of two hundred years, each person with about ten possible partners. The "
        "anthropologist Cameron Smith, counting accidents, disease and at least one severe catastrophe on the way, "
        "put the founding population in the tens of thousands. In 2018 the astrophysicists Frederic Marin and "
        "Camille Beluffi ran a Monte Carlo code called HERITAGE and found that a crew of at least ninety-eight people "
        "was needed for a voyage of 6,300 years. Whatever the number, the voyagers would set out as families. In a "
        "closed world every child is known by name and lineage, and kinship becomes the frame of the whole society.",
  strategy="The best family order: cities grow fastest, megacities stay calmer, great people come often and research "
           "rises, and nurseries, creches and geriatric wards make cities happier.",
  icon=('A worldship with a glowing family tree inside',
        'A long cylindrical starship drifting among distant stars, its hull cut away along one side to show a '
        'glowing golden tree with many branches growing along its axis. Hull silver, tree gold and night blue.'))


# ---------------------------------------------------------------------------------------------------------------- technology
def choose_tech(e):
    """(technology used, column on the new grid, how) - the planned technology when TECH_PLAN_R11.tsv holds it with a
    column (or it is live on the new grid), else the live fallback."""
    t = e['tech']
    x = live_ia.col(t)
    if x is None:
        p = live_ia.plan().get(t)
        if p and p.get('x_new'):
            x = int(p['x_new'])
    if x is not None:
        return t, x, 'plan' if t in live_ia.plan() else 'live'
    fb = e.get('fallback')
    if not fb:
        raise SystemExit('%s: technology %s is not on the new grid and has no fallback' % (e['key'], t))
    xf = live_ia.col(fb)
    if xf is None:
        raise SystemExit('%s: fallback %s is not on the new grid either' % (e['key'], fb))
    return fb, xf, 'FALLBACK (%s not in the plan yet)' % t


def rd_filter(e):
    """drop RD Types that are not staged (or USE_RD False); returns notes"""
    out = []
    for i, (tag, v) in enumerate(e['eff']):
        if tag != 'BuildingHappinessChanges':
            continue
        keep = []
        for b, n in v:
            if b in RD_TYPES and (not USE_RD or live_ia.building(b) is None):
                out.append('RD-PENDING %s: %s dropped from BuildingHappinessChanges' % (e['key'], b))
                continue
            keep.append((b, n))
        e['eff'][i] = (tag, keep)
    e['eff'] = [(t, v) for t, v in e['eff'] if not (t == 'BuildingHappinessChanges' and not v)]
    return out


# ---------------------------------------------------------------------------------------------------------------- writer
ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iExtraHealth', 'iCivicHappiness', 'iCivicPercentAnger', 'YieldModifiers',
         'CommerceModifiers', 'BuildingHappinessChanges', 'iPopulationgrowthratepercentage', 'Flavors']
YIELD3 = ('YieldModifiers',)
COMM4 = ('CommerceModifiers',)
PAIRS = {'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
         'Flavors': ('Flavor', 'FlavorType', 'iFlavor')}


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
    d = [('CivicOptionType', OPTION_NEW), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', e.get('tech_used') or 'NONE')]
    if e['tech'] is None:
        assert not e['eff'] and not e['flav'] and e['upkeep'] is None and not e['anarchy'] and not e.get('ai')
        return d
    d.append(('iAnarchyLength', e['anarchy']))
    if e['upkeep']:
        d.append(('Upkeep', 'UPKEEP_' + e['upkeep']))
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += list(e['eff'])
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


def short(tag, v):
    s = {'iCivicHappiness': '%+d happy', 'iExtraHealth': '%+d health', 'iGreatPeopleRateModifier': 'great people %+d',
         'iPopulationgrowthratepercentage': 'food to grow %+d percent', 'iCivicPercentAnger': 'anger %+d percent'}
    if tag in s:
        return s[tag] % v
    if tag == 'YieldModifiers':
        return 'yields %s (F/P/C)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == 'CommerceModifiers':
        return 'commerce %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == 'BuildingHappinessChanges':
        return 'happy: ' + ', '.join('%s %+d' % (b.replace('BUILDING_HZ_', '').replace('BUILDING_', '').replace('_', ' ').title(), n)
                                     for b, n in v)
    return '%s %s' % (tag, v)


def summary(e):
    if e['tech'] is None:
        return '(default: no effect, no upkeep)'
    parts = [short(k, v) for k, v in e['eff']]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def main():
    problems = []
    notes = []
    seen = set()
    for e in CIVICS:
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 2:
            problems.append('%s strategy has %d sentences (1-2)' % (k, sentences(e['strategy'])))
        if e['tech'] is None:
            e['tech_used'], e['col'], e['how'] = None, None, 'default'
        else:
            e['tech_used'], e['col'], e['how'] = choose_tech(e)
            notes += rd_filter(e)
    if CIVICS[0]['tech'] is not None:
        problems.append('the first Family civic must be the tech-less default')
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # the ladder is by column: default first, then by the column of the technology used (stable for equal columns)
    order = [CIVICS[0]] + sorted(CIVICS[1:], key=lambda e: e['col'])

    mod = os.path.join(IA, 'Modules', 'Horizons')
    txt = os.path.join(IA, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    write(os.path.join(mod, 'Horizons_IA_CIV4CivicOptionInfos.xml'), [
        "<?xml version='1.0' encoding='UTF-8'?>",
        '<!-- Horizons module, batch IA (round 11 "Grandeur"): the new civic category Family -->',
        '<Civ4CivicOptionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
        '\t<CivicOptionInfos>', '\t\t<CivicOptionInfo>', '\t\t\t<Type>%s</Type>' % OPTION_NEW,
        '\t\t\t<Description>TXT_KEY_%s</Description>' % OPTION_NEW, '\t\t</CivicOptionInfo>', '\t</CivicOptionInfos>',
        '</Civ4CivicOptionInfos>'])

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch IA (round 11 "Grandeur"): the %d civics of the new category Family (its default, '
           'Kin Band, first; the others by technology column) -->' % len(order),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e in order:
        xml += civic_xml(e)
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_IA_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    text('TXT_KEY_' + OPTION_NEW, OPTION_NAME)
    text('TXT_KEY_CIVICOPTION_ABBR_' + OPTION_KEY, OPTION_ABBR)
    for e in order:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_IA_CIV4GameText.xml'), t)

    rows = ['id\tkind\tsubject\tbrief']
    for e in order:
        rows.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                               'Civic button for "%s" (category Family). %s One bold symbol, no text, readable at 48 pixels.'
                               % (e['name'], e['icon'][1]))))
    write(os.path.join(IA, 'art_IA.tsv'), rows)

    tab = ['name\ttype\tera\ttech\tcol\thow\tupkeep\tanarchy\teffects']
    for e in order:
        tab.append('\t'.join((e['name'], 'CIVIC_HZ_' + e['key'], e['era'].title(), e.get('tech_used') or 'NONE',
                              str(e['col'] or '-'), e['how'], e['upkeep'] or '-', str(e['anarchy']), summary(e))))
    write(os.path.join(HERE, 'table_IA.txt'), tab)

    print('plan final marker: %s' % ('YES' if live_ia.plan_is_final() else 'no (provisional plan)'))
    print('civics %d (Family); text keys %d; art rows %d' % (len(order), 2 + 3 * len(order), len(rows) - 1))
    for e in order:
        print('  %-22s %-11s %-30s %4s %-8s pedia %3d w  strategy %2d w / %d s' % (
            e['name'], e['era'].title(), e.get('tech_used') or 'NONE', e['col'] or '-', e['upkeep'] or '-',
            words(e['pedia']), words(e['strategy']), sentences(e['strategy'])))
        if e['how'].startswith('FALLBACK'):
            print('      TECH %s' % e['how'])
    for n in notes:
        print('  ' + n)
    print('written: Horizons_IA_CIV4CivicOptionInfos.xml, Horizons_IA_CIV4CivicInfos.xml, Horizons_IA_CIV4GameText.xml, '
          'art_IA.tsv, _work\\table_IA.txt')


if __name__ == '__main__':
    main()
