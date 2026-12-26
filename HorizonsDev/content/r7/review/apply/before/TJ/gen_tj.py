# -*- coding: ascii -*-
"""Generator for Horizons batch TJ (round 7 "Tapestry", thread "the Scales": law and rights).

    python gen_tj.py

ONE table (TECHS, SPEC, ART, REHOME, GP, HINTS below) holds every name, number and text; this script writes
    techs_TJ.tsv, art_TJ.tsv, rehome_TJ.tsv, gp_names_TJ.tsv, hints_TJ.json,
    Modules/Horizons/Horizons_TJ_CIV4BuildingInfos.xml,
    XML/GameText/Modules/Horizons/Horizons_TJ_CIV4GameText.xml
and prints a self-check. Edit here, then re-run; never hand-edit the generated files.
Costs of Earth buildings come from the mod's cost table at the technology's cost_col of content/r7/TECH_PLAN_R7.tsv.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TJ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TJ))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r7                                                    # noqa: E402

R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
PLAN = dict((t['type'], t) for t in hz_r7.thread_techs('TJ'))

EARTH = ['MAPCATEGORY_EARTH']
SOL_WIDE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def earth_cost(tech, kind):
    return COST_BASE[PLAN[tech]['cost_col']] * MULT[kind]


# =============================================================================================== technologies
# type, advisor, flavours, effect (empty or ONE 'tag:value'), quote source, name (= plan), pedia, quote, strategy
TECHS = []


def T(**k):
    TECHS.append(k)


T(type='TECH_HZ_TREATIES', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_ESPIONAGE:5;FLAVOR_GOLD:4;FLAVOR_CULTURE:2',
  effects='iGlobalForeignTradeModifier:5',
  quote_source='Egyptian-Hittite peace treaty of Ramesses II and Hattusili III (c. 1259 BC), Egyptian version at Karnak; '
               'tr. J. H. Breasted, Ancient Records of Egypt III (1906)',
  pedia="A treaty is a promise between rulers, written down and sworn before the gods of both sides. The oldest known "
        "come from Mesopotamia and Syria. Before 2500 BC King Mesilim of Kish settled a border quarrel between the cities "
        "of Lagash and Umma and set up a stone to mark the line, and the archives of Ebla hold a treaty with the city of "
        "Abarsal from the 24th century BC. The best preserved is the peace that Ramesses II of Egypt and the Hittite king "
        "Hattusili III made in 1259 BC, after years of war over Syria: its Egyptian text is carved in the temple of Karnak, "
        "and Akkadian copies on clay were found in the Hittite capital Hattusa. Such texts were the work of scribes trained "
        "in the scribal schools, who also kept the archives where the tablets could be found again. Written, witnessed "
        "agreements made lasting diplomacy possible: envoys, alliances and the habit of settling quarrels by words.",
  quote='"There shall be no hostilities between them, forever." - Treaty of Ramesses II and Hattusili III',
  strategy="Opens the Treaty Archive, the Treaty of Kadesh and the Treaty Diplomacy civic, and makes foreign trade "
           "routes a little richer in every city.")

T(type='TECH_HZ_CITIZENSHIP', advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:5;FLAVOR_CULTURE:4;FLAVOR_GOLD:3',
  effects='',
  quote_source='Aristotle, Politics III.1 (1275b), tr. Benjamin Jowett (1885)',
  pedia="Citizenship is membership of a political community, with rights and duties fixed by its law. In the Greek "
        "city-states the citizen voted in the assembly, sat on juries and fought in the phalanx; a law proposed by "
        "Pericles in 451 BC limited Athenian citizenship to the children of two Athenian parents, and Aristotle's "
        "Politics defined the citizen as one who shares in judging and in ruling. Rome made citizenship something that "
        "could be granted and extended: after the Social War of 91 to 88 BC it was given to the Italian allies, and in AD "
        "212 the edict of the emperor Caracalla, the Constitutio Antoniniana, made almost every free inhabitant of the "
        "empire a citizen. A Roman citizen could not be flogged without trial and could appeal to the emperor, as the "
        "apostle Paul did. The idea grew out of Greek philosophy and the practice of democracy; it shaped the civil "
        "service of the empires that followed, and every later claim to equal rights before the law.",
  quote='"He who has the power to take part in the deliberative or judicial administration of any state is said by us '
        'to be a citizen of that state." - Aristotle, Politics',
  strategy="Opens the Citizen Registry and the Twelve Tables, and civics of the citizen body: a stronger tax and levy "
           "base and a better-kept law in the cities of a growing realm.")

T(type='TECH_HZ_COMMON_LAW', advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:6;FLAVOR_CULTURE:4;FLAVOR_GOLD:3',
  effects='',
  quote_source='Oliver Wendell Holmes Jr., The Common Law (1881), Lecture I',
  pedia="The common law is law made by judges case by case and binding on later courts as precedent. It took shape in "
        "England after 1154, when Henry II sent royal justices on circuits through the shires and offered free men royal "
        "writs that brought their disputes before the king's courts. The Assize of Clarendon of 1166 had juries of local "
        "men name suspected criminals; after the Church forbade priests in 1215 to take part in trials by ordeal, juries "
        "came to decide guilt as well. Royal justice was popular because it was quicker and the same everywhere, and its "
        "rulings, noted down from the late thirteenth century in the Year Books, became a law common to the whole realm. "
        "It grew from the king's justice over life and death and from feudal custom; it led to the charters that bound "
        "the king himself and to the parliaments that made new law, and it travelled with English settlers and "
        "administrators to North America, India and Australia.",
  quote='"The life of the law has not been logic: it has been experience." - Oliver Wendell Holmes Jr., The Common Law',
  strategy="Opens the Assize Court, the Coroner's Office and Westminster Hall, and the Rule of Law and Jury Trial "
           "civics: the tools to hold down crime in a medieval realm.")

T(type='TECH_HZ_LAW_OF_NATIONS', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:5;FLAVOR_ESPIONAGE:5;FLAVOR_CULTURE:3',
  effects='iGlobalForeignTradeModifier:10',
  quote_source='Hugo Grotius, De Jure Belli ac Pacis (1625), Prolegomena 28, tr. Francis W. Kelsey (1925)',
  pedia="The law of nations is the body of rules that sovereign states owe one another in peace and war: the safety of "
        "envoys, the keeping of treaties, the rights of neutrals and of ships on the open sea. Roman lawyers had spoken "
        "of a ius gentium; in the sixteenth century the Spanish theologian Francisco de Vitoria and the Italian Alberico "
        "Gentili, who taught at Oxford, asked what law could bind princes who had no superior. The Dutch jurist Hugo "
        "Grotius answered in The Free Sea (1609), defending the freedom of the seas, and in On the Law of War and Peace "
        "(1625), which grounded the rules in a natural law that reason could know. The Peace of Westphalia, which ended "
        "the Thirty Years' War in 1648, was the first great settlement among states that treated each other as equals. "
        "Emer de Vattel's handbook of 1758 sat on diplomats' desks for a century, and Jeremy Bentham coined the word "
        "international for the field. Grotius' natural law also became a root of the Enlightenment.",
  quote='"Throughout the Christian world I observed a lack of restraint in relation to war, such as even barbarous '
        'races should be ashamed of." - Hugo Grotius',
  strategy="Opens the Consular Office, the Prize Court, the Munster Hall of Peace and the Inns of Court, and the Balance "
           "of Power civic, and makes foreign trade routes richer in every city.")

T(type='TECH_HZ_HUMANITARIAN_LAW', advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:6;FLAVOR_CULTURE:4;FLAVOR_MILITARY:2',
  effects='',
  quote_source='Convention for the Amelioration of the Condition of the Wounded in Armies in the Field, Geneva, '
               '22 August 1864, Article 6',
  pedia="Humanitarian law sets limits to war itself: how the wounded, the sick and prisoners must be treated, who may "
        "not be attacked, which weapons are forbidden. Its modern form began with a Swiss businessman, Henry Dunant, who "
        "saw thousands of wounded left without care after the battle of Solferino in June 1859 and described it in A "
        "Memory of Solferino (1862). A committee of five Genevans founded in 1863 became the International Committee of "
        "the Red Cross, and on 22 August 1864 twelve states signed the first Geneva Convention: army medical services "
        "and their helpers were to be neutral and protected. In 1863 Francis Lieber had written a code of conduct for "
        "the Union armies in the American Civil War, and the Hague conferences of 1899 and 1907 set down the laws and "
        "customs of war on land and sea. It came out of an age of mass armies, empires and newspapers that carried "
        "reports from the battlefield to every breakfast table, and it led to a foreign policy of conferences, "
        "conventions and arbitration.",
  quote='"Wounded or sick combatants, to whatever nation they may belong, shall be collected and cared for." - '
        'First Geneva Convention, 1864',
  strategy="Opens the Judge Advocate's Office and the Peace Palace, and the Collective Security civic: a nation that "
           "keeps the laws of war bears a war better and makes war on it costlier.")

T(type='TECH_HZ_HUMAN_RIGHTS', advisor='ADVISOR_CULTURE', flavors='FLAVOR_CULTURE:8;FLAVOR_GROWTH:5;FLAVOR_GOLD:2',
  effects='iHappiness:1',
  quote_source='Universal Declaration of Human Rights, UN General Assembly resolution 217 A (10 December 1948), Article 1',
  pedia="Human rights are the rights every person holds simply by being human, whatever state they belong to. Older "
        "charters had protected the liberties of a city, an estate or a nation; after the Second World War and the "
        "Holocaust the new United Nations set out to protect them for everyone. A commission chaired by Eleanor "
        "Roosevelt, with Rene Cassin, Peng Chun Chang, Charles Malik and John Humphrey among the drafters, wrote the "
        "Universal Declaration of Human Rights, adopted in Paris on 10 December 1948 by 48 votes to none, with eight "
        "abstentions. The day before, the General Assembly had adopted the Genocide Convention. The European Convention "
        "on Human Rights of 1950 gave individuals a court to which they could bring their own governments, and the two "
        "international covenants of 1966 turned the Declaration into binding treaty law. The idea drew on the global "
        "institutions of the post-war world, and it opened the way for the protection of minorities and of every group "
        "once left outside the law.",
  quote='"All human beings are born free and equal in dignity and rights." - Universal Declaration of Human Rights, '
        'Article 1',
  strategy="Makes every city a little happier and opens the Legal Aid Office and several civics of an open society; "
           "the Human Rights Declaration and Amnesty International are the wonders to pursue here.")

T(type='TECH_HZ_DIGITAL_RIGHTS', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_ESPIONAGE:5;FLAVOR_CULTURE:4;FLAVOR_SCIENCE:3',
  effects='',
  quote_source='Louis D. Brandeis, dissenting, Olmstead v. United States, 277 U.S. 438 (1928)',
  pedia="Digital rights carry old freedoms - privacy, expression, association - into a life lived through computers and "
        "networks. The first data protection law was passed in the German state of Hesse in 1970; Sweden followed with "
        "a national Data Act in 1973 and the United States with the Privacy Act in 1974. In 1983 West Germany's "
        "Constitutional Court struck down parts of a census law and named a right to informational self-determination: "
        "each person decides what others may know about them. The essay of 1890 in which Samuel Warren and Louis "
        "Brandeis had argued for a right to be let alone found a new audience when personal computers, the internet and "
        "the mobile phone turned every movement into a record. Public-key cryptography, published in 1976, put private "
        "communication within reach of anyone. The European Union's General Data Protection Regulation, applied from "
        "2018, became a model far beyond Europe. The always-carried device made the question urgent and online "
        "communities argued it out; virtual societies are built on the answers.",
  quote='"The right to be let alone - the most comprehensive of rights and the right most valued by civilized men." - '
        'Louis Brandeis',
  strategy="Opens the Data Protection Office and the Liquid Democracy civic: happier networked cities that are harder "
           "for foreign spies to read.")

T(type='TECH_HZ_SPACE_LAW', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:5;FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:3',
  effects='',
  quote_source='Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space '
               '(Outer Space Treaty), 1967, Article II',
  pedia="Space law began almost as soon as spaceflight. Two years after Sputnik the United Nations set up a permanent "
        "Committee on the Peaceful Uses of Outer Space (1959), and in 1967 the Outer Space Treaty laid down the "
        "principles that still hold: space is free for exploration by all, no nation may claim the Moon or any other "
        "body, nuclear weapons may not be placed in orbit, and every state answers for the activities of its citizens "
        "and companies in space. Four agreements followed, on the rescue of astronauts (1968), liability for damage "
        "(1972), the registration of launched objects (1975) and the Moon (1979), which few states joined. When the "
        "Soviet satellite Cosmos 954 scattered radioactive debris over northern Canada in 1978, Canada claimed "
        "compensation under the liability convention. Commercial launches since the 1980s, and national laws since 2015 "
        "that let companies own the resources they extract, have turned the old principles into practical questions of "
        "licences and claims - questions that the coming age of asteroid mining must answer.",
  quote='"Outer space, including the Moon and other celestial bodies, is not subject to national appropriation by '
        'claim of sovereignty, by means of use or occupation, or by any other means." - Outer Space Treaty',
  strategy="Opens the Launch Licensing Office on Earth, the Orbital Arbitration Court for cities off the Earth and the "
           "Solar Compact civic.")

T(type='TECH_HZ_SYNTHETIC_PERSONHOOD', advisor='ADVISOR_CULTURE', flavors='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:5;FLAVOR_CULTURE:4',
  effects='',
  quote_source='Alan M. Turing, "Computing Machinery and Intelligence", Mind 59 (1950), section 1',
  pedia="Synthetic personhood is the step by which the law recognises a mind that was built, not born, as a person with "
        "rights and duties of its own. The law has long known persons that are not human beings: medieval lawyers called "
        "the corporation a fictitious person, and in 2017 New Zealand made the Whanganui River a legal person, with "
        "guardians to speak for it. In 1950 Alan Turing proposed to judge machine intelligence by conversation alone, "
        "and in 1964 the philosopher Hilary Putnam asked whether a robot that behaved like a person should be treated "
        "as one. In 2017 the European Parliament asked whether the most capable robots might one day need a status as "
        "electronic persons. This technology imagines the question answered: once machines that reason and feel have "
        "been made, courts and legislatures settle what such a mind may own, what it is owed, and who answers for what "
        "it does - and only then may androids take their place among citizens.",
  quote='"I propose to consider the question, \'Can machines think?\'" - Alan Turing, Computing Machinery and '
        'Intelligence',
  strategy="Opens the Personhood Tribunal and the Synthetic Jurists civic: built minds join your cities as free "
           "specialists.")


# =============================================================================================== buildings
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):              # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):
    return ('raw', [('Bonus', b) for b in items])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def ucprod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)]) for u, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture(n):                                  # wonder culture, doubling after 1000 years as core Earth wonders do
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity ratings;
# gates / eff = ordered (tag, value); gp = (unit, points); props = per-turn property sources; space = space house rules
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('space', False)
    k.setdefault('gp', None)
    k.setdefault('props', [])
    k.setdefault('obsolete', None)
    k.setdefault('sound', None)
    k.setdefault('nuke', k['kind'] == 'WW')
    SPEC.append(k)


# ---------------------------------------------------------------------------------------------- Treaties (Ancient)
B(key='HZ_TREATY_ARCHIVE', kind='REG', name='Treaty Archive', tech='TECH_HZ_TREATIES', adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 1, 1),
  gates=[('PrereqBonuses', bonus_or(['BONUS_TABLETS', 'BONUS_SCROLLS']))],
  eff=[('CommerceChanges', commerce(0, 0, 1, 2)), ('iForeignTradeRouteModifier', 5)],
  flav=[('ESPIONAGE', 4), ('GOLD', 3)],
  pedia="Early states kept their sworn agreements as carefully as their tax lists. At Ebla in Syria an Italian "
        "expedition found from 1974 the palace archive of the 24th century BC: thousands of clay tablets that had "
        "fallen from their wooden shelves when the palace burned, among them a treaty with the city of Abarsal. The "
        "Hittite kings kept the tablets of their treaties at their capital Hattusa, where excavators recovered them from "
        "1906, and the Amarna letters, the diplomatic correspondence of the pharaohs of the fourteenth century BC with "
        "the kings of Babylon, Mitanni and Canaan, were found at Amarna, the site of the royal city of Akhetaten. A ruler "
        "who could produce the very tablet a neighbour had sworn to held a weapon of words: proof of what had been "
        "promised, and the list of gods who would punish the breaker.",
  strategy="An early building for espionage and a little culture that also makes the city's foreign trade routes "
           "richer; build it where foreign merchants arrive.")

B(key='HZ_TREATY_OF_KADESH', kind='WW', name='Treaty of Kadesh', tech='TECH_HZ_TREATIES', adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 1), obsolete='TECH_HZ_LAW_OF_NATIONS', sound='AS2D_BUILD_COURTHOUSE',
  gates=[('iPrereqPopulation', 3), ('Bonus', 'BONUS_SILVER_WARES'),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_TREATY_ARCHIVE']))],
  eff=culture(3) + [('iGlobalWarWearinessModifier', -15)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 3)], flav=[('MILITARY', 3), ('CULTURE', 4)],
  pedia="Fifteen years after their armies met at Kadesh in Syria, Ramesses II of Egypt and the Hittite king "
        "Hattusili III made peace, in 1259 BC. The treaty was written on tablets of silver and exchanged between the two "
        "courts; the Egyptian text was carved on the walls of the temple of Karnak and of the Ramesseum, and Akkadian "
        "copies on clay were dug up at the Hittite capital Hattusa from 1906. Because both versions survive, scholars can "
        "see how each side told it: the Egyptian text has the Hittite king ask for peace, while the Hittite text credits "
        "the will of the gods. The treaty promised peace and "
        "brotherhood forever, help against enemies and rebels and the return of fugitives, with a thousand gods of each "
        "land as witnesses. Years later Ramesses married a Hittite princess. A copy of the clay tablet hangs at the "
        "headquarters of the United Nations in New York.",
  strategy="Your people bear war much better while it stands, and it brings Great Statesmen; it loses its force when "
           "the Law of Nations replaces oaths before the gods.")

# ---------------------------------------------------------------------------------------------- Citizenship (Classical)
B(key='HZ_CITIZEN_REGISTRY', kind='REG', name='Citizen Registry', tech='TECH_HZ_CITIZENSHIP', adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 1, 1),
  gates=[('PrereqBonuses', bonus_or(['BONUS_TABLETS', 'BONUS_SCROLLS']))],
  eff=[('CommerceModifiers', commerce(5)), ('iMilitaryProductionModifier', 10)],
  flav=[('GOLD', 4), ('MILITARY', 2)],
  pedia="Citizenship needs a list. In Athens every young man was entered at eighteen in the register of his deme, his "
        "village or city ward, after its members had voted on whether he was free-born and of Athenian parents; only "
        "then could he take part in the assembly. Rome counted its citizens in a census held, in principle, every five "
        "years: the censors recorded each man's name, family, property and tribe, and his place in the census fixed his "
        "tax, his voting class and the kind of soldier he would be. Augustus recorded the totals in his own account of "
        "his reign: over four million citizens in 28 BC. To be on the roll was to be protected by the city's law and "
        "bound by its duties; to be struck off was to lose both.",
  strategy="Raises the city's gold and speeds the training of its soldiers: the roll tells the treasury whom to tax "
           "and the army whom to call.")

B(key='HZ_TWELVE_TABLES', kind='WW', name='The Twelve Tables', tech='TECH_HZ_CITIZENSHIP', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 1), sound='AS2D_BUILD_COURTHOUSE',
  gates=[('iPrereqPopulation', 4), ('Bonus', 'BONUS_BRONZE_WARES'),
         ('PrereqInCityBuildings', blist(['BUILDING_COURTHOUSE']))],
  eff=culture(3),
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('EDUCATION', 10), ('CRIME', -15), ('TOURISM', 3)],
  flav=[('CULTURE', 5), ('GROWTH', 3)],
  pedia="In 451 BC, after years of struggle between patricians and plebeians, Rome suspended its usual magistrates and "
        "gave ten men, the decemviri, the task of writing down the law. Their code, completed the next year, was set up "
        "in the Forum on twelve tablets for every citizen to read: rules on summons and trial, debt, family and "
        "inheritance, property, injury and burial. The historian Livy called it the source of all public and private "
        "law. Cicero recalled that as boys they had learned it by heart like a set chant, though no one did so any "
        "longer. The tablets themselves were lost, traditionally when the Gauls sacked Rome about 390 BC, and the text "
        "survives only in quotations by later writers. It begins: if he summons him to court, he shall go.",
  strategy="Raises education and lowers crime in its city, gives culture and Great Statesmen: a fine wonder for the "
           "capital of a young republic.")

# ---------------------------------------------------------------------------------------------- Common Law (Medieval)
B(key='HZ_ASSIZE_COURT', kind='REG', name='Assize Court', tech='TECH_HZ_COMMON_LAW', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), sound='AS2D_BUILD_COURTHOUSE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_COURTHOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 0, 1)), ('SpecialistCounts', specialists([('LAWYER', 1)]))],
  props=[('CRIME', -15)], flav=[('GROWTH', 3), ('GOLD', 2)],
  pedia="From the reign of Henry II royal judges rode out from Westminster on circuits through the counties and sat at "
        "the assizes, sessions held in the county towns to try the cases that local courts could not. Juries of local "
        "men presented suspects and later decided guilt; barristers travelled from town to town with the judges, and "
        "the arrival of the judges, with trumpeters and the sheriff's escort, was an event in every assize town. The "
        "assizes carried the same royal law into every shire for some eight hundred years, until the Courts Act of 1971 "
        "replaced them with a permanent Crown Court. Many county towns still have the grand courthouses built for them, "
        "with the judges' lodgings close by.",
  strategy="Lowers crime and adds a Lawyer to a city that already has a Courthouse; the Inns of Court need several.")

B(key='HZ_CORONERS_OFFICE', kind='REG', name="Coroner's Office", tech='TECH_HZ_COMMON_LAW', adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(2)), ('SpecialistCounts', specialists([('INVESTIGATOR', 1)]))],
  props=[('CRIME', -10)], flav=[('GOLD', 3), ('GROWTH', 2)],
  pedia="The office of coroner was created in England in 1194, when the Articles of Eyre ordered that every county elect "
        "three knights and a clerk to keep the pleas of the crown. The coroner viewed every sudden or suspicious death "
        "with a jury of local men, recorded the finding, and secured for the king the goods of felons and the deodand, "
        "the object or animal that had caused a death, which was forfeit to the crown. His rolls served the king's "
        "justices when they came to the county. Over the centuries the money duties fell away and the inquest became "
        "the heart of the office: an open, public inquiry into how a person died. Coroners still hold inquests across "
        "much of the common-law world.",
  strategy="Investigates crime and brings in a little gold from forfeits; useful in large cities where crime runs high.")

B(key='HZ_WESTMINSTER_HALL', kind='WW', name='Westminster Hall', tech='TECH_HZ_COMMON_LAW', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), sound='AS2D_BUILD_COURTHOUSE',
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ASSIZE_COURT']))],
  eff=culture(4) + [('SpecialistCounts', specialists([('LAWYER', 2)])),
                    ('BuildingHappinessChanges', bhappy([('BUILDING_COURTHOUSE', 1)]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('CRIME', -20), ('TOURISM', 4)], flav=[('GROWTH', 6), ('CULTURE', 4)],
  pedia="Westminster Hall was built for William II between 1097 and 1099, the largest hall in England. Under Richard II "
        "the master mason Henry Yevele and the carpenter Hugh Herland remodelled it from 1393, raising the great "
        "hammerbeam roof that still spans it without a single pillar. For centuries the hall was the seat of English "
        "justice: the courts of King's Bench, Common Pleas and Chancery sat in it, divided only by wooden partitions, "
        "and later in courtrooms built against its walls until the Royal Courts of Justice opened in 1882. Some of the most famous trials in English history were held "
        "there, among them those of William Wallace, Thomas More, Guy Fawkes and King Charles I. Lawyers walked its "
        "floor between hearings, and many precedents of the common law were made under its roof.",
  strategy="Every Courthouse in your empire makes its city happier, and its own city gains Lawyers, culture and Great "
           "Statesmen while crime falls.")

# ---------------------------------------------------------------------------------------------- Law of Nations (Renaissance)
B(key='HZ_CONSULAR_OFFICE', kind='REG', name='Consular Office', tech='TECH_HZ_LAW_OF_NATIONS', adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 0, 1)), ('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 10)],
  flav=[('GOLD', 5), ('ESPIONAGE', 2)],
  pedia="Merchants abroad needed someone to speak for them. From the twelfth century the trading cities of the "
        "Mediterranean had consuls in foreign ports: officers who judged disputes among their own merchants, dealt with "
        "the local ruler and looked after the warehouse and church of their community. The customs of the sea that they "
        "applied were collected in Barcelona's Book of the Consulate of the Sea, whose oldest surviving printed "
        "edition dates from 1494. In the fifteenth "
        "century the Italian states added the permanent resident ambassador, and by the time of Grotius a network of "
        "consuls and envoys, protected by the law of nations, covered Europe and the ports of the Levant. Consuls still "
        "issue papers, register births and help travellers in trouble.",
  strategy="Adds a trade route and makes foreign trade routes richer: a good building for trading cities with many "
           "foreign partners.")

B(key='HZ_PRIZE_COURT', kind='REG', name='Prize Court', tech='TECH_HZ_LAW_OF_NATIONS', adv='ADVISOR_MILITARY',
  sizes=(1, 0, 1, 1),
  gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(3)), ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  flav=[('GOLD', 3), ('MILITARY', 3)],
  pedia="When a warship or a privateer took an enemy merchant ship, the capture was not lawful until a prize court had "
        "judged it. The court asked whether the ship really was enemy property, whether a neutral's goods on board had "
        "to be returned and whether the captors held a valid commission; only then could ship and cargo be sold and the "
        "money shared. In 1603 ships of the Dutch East India Company seized the Portuguese carrack Santa Catarina near "
        "Singapore with a cargo of silk and porcelain. The admiralty court of Amsterdam declared her good prize in 1604, "
        "and the young Hugo Grotius was engaged to defend the capture, in the work from which his Free Sea grew. Prize "
        "courts sat in every naval war until the twentieth century.",
  strategy="A coastal court that earns gold and gives ships built in the city some experience; build it in your naval "
           "ports.")

B(key='HZ_MUNSTER_HALL_OF_PEACE', kind='WW', name='Munster Hall of Peace', tech='TECH_HZ_LAW_OF_NATIONS',
  adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2), sound='AS2D_BUILD_COURTHOUSE',
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CONSULAR_OFFICE']))],
  eff=[('CommerceChanges', commerce(0, 0, 5, 3)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('iAnarchyModifier', -25)],
  gp=('UNIT_GREAT_STATESMAN', 3), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('ESPIONAGE', 3)],
  pedia="For five years the envoys of Europe negotiated in two towns of Westphalia, France and the Catholic states at "
        "Munster, Sweden and the Protestant states at Osnabruck, to end the Thirty Years' War. On 15 May 1648 the "
        "delegates of Spain and the Dutch Republic swore to the Peace of Munster in the council chamber of the city's "
        "town hall, ending eighty years of war and recognising the Netherlands as independent; Gerard ter Borch painted "
        "the scene. On 24 October the treaties with the Emperor, France and Sweden were signed. The panelled chamber has "
        "been called the Hall of Peace ever since. Bombing destroyed the town hall in 1944, but the carved woodwork had "
        "been taken to safety, and the hall was restored and reopened in 1958. The Peace of Westphalia is remembered as "
        "the founding settlement of a Europe of sovereign states.",
  strategy="Shortens every period of anarchy when you change civics or religion, and brings culture, espionage and "
           "Great Statesmen.")

B(key='HZ_INNS_OF_COURT', kind='NW', name='The Inns of Court', tech='TECH_HZ_LAW_OF_NATIONS', adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1), sound='AS2D_BUILD_COURTHOUSE', nuke=False,
  gates=[('iPrereqPopulation', 5),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_ASSIZE_COURT', 3), ('BUILDING_HZ_CORONERS_OFFICE', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 4)),
       ('SpecialistCounts', specialists([('LAWYER', 3)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ASSIZE_COURT', (2, 1)),
                                              ('BUILDING_HZ_CORONERS_OFFICE', (2, 0, 0, 1)),
                                              ('BUILDING_HZ_LEGAL_AID_OFFICE', (0, 2, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('EDUCATION', 10)], flav=[('GROWTH', 5), ('GOLD', 4)],
  pedia="Every barrister in England and Wales must belong to one of four ancient societies in London: the Inner Temple, "
        "the Middle Temple, Lincoln's Inn and Gray's Inn. They grew up in the fourteenth century as hostels where "
        "apprentices of the common law lived near the courts at Westminster and learned by watching them, by readings "
        "and by moots, mock trials argued before senior members. Only an Inn can call a student to the bar. Under "
        "Elizabeth I the Inns were the finishing school of the gentry, and a writer of 1615 called them the third "
        "university of England; Shakespeare's Twelfth Night was performed in Middle Temple Hall in 1602. Their halls, "
        "chapels, libraries and gardens still stand between the Thames and Gray's Inn Road, and students still dine there as "
        "part of their training.",
  strategy="The crown of the Scales: needs Assize Courts and Coroner's Offices across your empire, and in return every "
           "Assize Court, Coroner's Office and Legal Aid Office earns more.")

# ---------------------------------------------------------------------------------------------- Humanitarian Law (Industrial)
B(key='HZ_JUDGE_ADVOCATES_OFFICE', kind='REG', name="Judge Advocate's Office", tech='TECH_HZ_HUMANITARIAN_LAW',
  adv='ADVISOR_MILITARY', sizes=(1, 0, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_COURTHOUSE']))],
  eff=[('iWarWearinessModifier', -20), ('SpecialistCounts', specialists([('LAWYER', 1)]))],
  props=[('CRIME', -10)], flav=[('MILITARY', 3), ('GROWTH', 3)],
  pedia="A judge advocate is the lawyer of an army: he prosecutes at courts-martial and advises commanders on military "
        "law and, in modern armies, on the laws of war. The Continental Army appointed William Tudor its judge advocate in "
        "1775; the title of Judge Advocate General followed a year later. In 1863, during the Civil War, the Union army issued "
        "General Orders No. 100, the code written by the jurist Francis Lieber, telling soldiers how to treat "
        "prisoners, civilians and the wounded, and judge advocates enforced it. Since 1977 an additional protocol to the "
        "Geneva Conventions has asked states to make legal advisers available to their commanders, and military lawyers "
        "now sit in the operations rooms of many armies, judging whether a target may lawfully be struck.",
  strategy="Steadies a city in wartime: less war weariness and crime, and a Lawyer; build it in your largest cities "
           "before a long war.")

B(key='HZ_PEACE_PALACE', kind='WW', name='The Peace Palace', tech='TECH_HZ_HUMANITARIAN_LAW', adv='ADVISOR_MILITARY',
  sizes=(2, 0, 2, 2), sound='AS2D_BUILD_COURTHOUSE',
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_JUDGE_ADVOCATES_OFFICE']))],
  eff=culture(6) + [('iEnemyWarWearinessModifier', 25)],
  gp=('UNIT_GREAT_STATESMAN', 3), props=[('TOURISM', 6)], flav=[('MILITARY', 3), ('CULTURE', 5)],
  pedia="The Peace Palace in The Hague was built for the Permanent Court of Arbitration, which the first Hague Peace "
        "Conference created in 1899 so that states could settle their disputes by law instead of war. The Scottish-born "
        "American steel magnate Andrew Carnegie paid for it, the French architect Louis Cordonnier won the design "
        "competition, and the palace opened on 28 August 1913. The nations of the world furnished it with gifts, among "
        "them marble from Italy, a great vase from the Russian tsar, silk tapestries from Japan and wrought-iron gates "
        "from Germany. It has become the home of international law: the Permanent Court of International Justice sat "
        "there from 1922, the International Court of Justice has sat there since 1946, and the Hague Academy of "
        "International Law and one of the great law libraries of the world share the building.",
  strategy="Any nation at war with you grows weary of the war faster; it also brings culture, visitors and Great "
           "Statesmen.")

# ---------------------------------------------------------------------------------------------- Human Rights (Atomic)
B(key='HZ_LEGAL_AID_OFFICE', kind='REG', name='Legal Aid Office', tech='TECH_HZ_HUMAN_RIGHTS', adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_COURTHOUSE']))],
  eff=[('iHappiness', 1), ('SpecialistCounts', specialists([('LAWYER', 1)]))],
  props=[('CRIME', -20)], flav=[('GROWTH', 5), ('CULTURE', 2)],
  pedia="A right that only the rich can defend in court is not much of a right. After the Second World War legal aid "
        "made the right to a lawyer real for people who could not pay: Britain's Legal Aid and Advice Act of 1949 paid "
        "lawyers from public funds to act for the poor, and in 1963 the United States Supreme Court ruled in Gideon v. "
        "Wainwright that a state must provide counsel to anyone accused of a serious crime who cannot afford one. "
        "Clarence Gideon, who had written his appeal in pencil in his prison cell, was tried again with a lawyer and "
        "acquitted. Public defenders, law centres and legal aid offices followed in many countries, and the "
        "International Covenant on Civil and Political Rights made free legal assistance, where justice requires it, "
        "a right of everyone charged with a crime.",
  strategy="Cuts crime, makes the city happier and adds a Lawyer: the law within reach of everyone.")

# ---------------------------------------------------------------------------------------------- Digital Rights (Information)
B(key='HZ_DATA_PROTECTION_OFFICE', kind='REG', name='Data Protection Office', tech='TECH_HZ_DIGITAL_RIGHTS',
  adv='ADVISOR_SCIENCE', sizes=(1, 0, 0, 1),
  gates=[('Bonus', 'BONUS_COMPUTERS'), ('bPrereqPower', 1)],
  eff=[('iHappiness', 1), ('iEspionageDefense', 10)],
  flav=[('ESPIONAGE', 4), ('GROWTH', 3)],
  pedia="The first official charged with protecting personal data took office in the German state of Hesse in 1971, "
        "after its parliament had passed the world's first data protection law the year before. Sweden followed in 1973 "
        "with a national Data Inspection Board, which had to approve every computer register of personal data. Today "
        "every member state of the European Union has an independent data protection authority, required by its "
        "Charter of Fundamental Rights and its General Data Protection Regulation, with the power to inspect databases, "
        "order records deleted and fine companies large sums. Similar commissioners serve in Canada, Japan, South Korea, "
        "Brazil and many other countries. Most of their work is never seen: an audit, a complaint answered, a breach "
        "reported in time.",
  strategy="Makes a networked city happier and harder for foreign spies to read; build it where computers are common.")

# ---------------------------------------------------------------------------------------------- Space Law (Information)
B(key='HZ_LAUNCH_LICENSING_OFFICE', kind='REG', name='Launch Licensing Office', tech='TECH_HZ_SPACE_LAW',
  adv='ADVISOR_ECONOMY', sizes=(1, 0, 0, 1),
  gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(4)), ('UnitCombatProdModifiers', ucprod([('UNITCOMBAT_EARLY_SPACESHIP', 15)]))],
  flav=[('GOLD', 4), ('PRODUCTION', 3)],
  pedia="Article VI of the Outer Space Treaty makes every state answerable for what its citizens and companies do in "
        "space, and requires their activities to be authorized and continually supervised. Countries meet that duty "
        "with licences. The United States passed the Commercial Space Launch Act in 1984 and set up an office, now part "
        "of the Federal Aviation Administration, that reviews each private launch and re-entry for the safety of the "
        "public, for insurance and for the risk to property on the ground. Britain's Outer Space Act of 1986 and later "
        "laws in France, Australia, Japan and New Zealand do the same. A licence turns a rocket into a lawful "
        "enterprise: it names who is liable if something falls, and it tells other states whom to call.",
  strategy="Earns licence fees and speeds the building of early spacecraft; build it in the city that builds your "
           "ships for space.")

B(key='HZ_ORBITAL_ARBITRATION_COURT', kind='REG', name='Orbital Arbitration Court', tech='TECH_HZ_SPACE_LAW',
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), cats=SOL_WIDE, space=True, cost=4555,
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(5)), ('iMaintenanceModifier', -5)],
  props=[('CRIME', -20)], flav=[('GROWTH', 4), ('GOLD', 3)],
  pedia="In a habitat where every breath of air is shared, a quarrel cannot wait for a court on Earth. An arbitration "
        "court of the colony hears disputes over water, salvage, docking rights and the edges of claims, under rules "
        "agreed in advance by the settlers and the states that license them, as merchants at sea have long done. Earth "
        "already has the model: the Permanent Court of Arbitration in The Hague adopted rules for disputes about "
        "activities in outer space in 2011. The colony court sits in a quiet module with a window on the stars, and its "
        "rulings are copied to every node of the habitat's network.",
  strategy="Calms a city off the Earth: less crime, a little more happiness, lower upkeep and court fees in gold.")

# ---------------------------------------------------------------------------------------------- Synthetic Personhood (Nanotech)
B(key='HZ_PERSONHOOD_TRIBUNAL', kind='REG', name='Personhood Tribunal', tech='TECH_HZ_SYNTHETIC_PERSONHOOD',
  adv='ADVISOR_CULTURE', sizes=(1, 0, 0, 1),
  gates=[('bPrereqPower', 1)],
  eff=[('iFreeSpecialist', 2), ('iHappiness', 1)],
  flav=[('GROWTH', 4), ('SCIENCE', 4)],
  pedia="When a built mind asks to be recognised as a person, someone has to hear the claim. The personhood tribunal is "
        "that court: a bench of judges, ethicists and engineers who examine an artificial mind's record, question it at "
        "length, and decide whether it may own property, sign contracts and refuse orders. It extends a long line of "
        "legal persons that are not human beings - the corporation, the charitable foundation and, since 2017, New "
        "Zealand's Whanganui River. Each favourable judgment adds a colleague, a voter and a taxpayer to the city.",
  strategy="Built minds recognised as persons join the city as free specialists and make it a little happier.")


# =============================================================================================== art requests
# id -> (subject, brief). Technologies: one bold object. Buildings: icon. Wonders: icon + splash (same id).
ART = {}
ART['hz_tech_treaties'] = (
    'A silver treaty tablet with a round seal in its centre.',
    'One upright rectangular tablet of polished silver with rounded corners, rows of tiny wedge-shaped marks and a round '
    'stamped seal in the middle. Silver and gold on a deep blue ground; bold outline, reads at 48 pixels.')
ART['hz_tech_citizenship'] = (
    'A Roman bronze citizenship diploma: two small hinged bronze plates.',
    'Two small bronze plates joined by wire rings like a little book, half open, the inside covered with neat engraved '
    'lines, as given to Roman veterans with their citizenship. Bronze and green-brown patina on warm red; one bold shape.')
ART['hz_tech_common_law'] = (
    'A rolled parchment writ with a red wax seal hanging from it.',
    'A cream parchment roll tied with a cord, a large round red wax seal hanging below on a tag. Cream, red and dark '
    'brown on a muted green ground; bold and simple.')
ART['hz_tech_law_of_nations'] = (
    'A quill pen laid across a small seventeenth-century globe.',
    'A small terrestrial globe on a wooden stand, oceans pale blue, lands ochre, with a long white quill lying across it '
    'diagonally. Blue, ochre and white on dark brown; readable at 48 pixels.')
ART['hz_tech_humanitarian_law'] = (
    'A plain white flag of truce on a short wooden staff.',
    'A white cloth flag, slightly rippled, on a short wooden staff held upright; no emblem or lettering of any kind on it. '
    'White and wood brown on a smoky grey-blue ground; one bold silhouette.')
ART['hz_tech_human_rights'] = (
    'A broken iron shackle, sprung open.',
    'A single iron shackle ring, broken open, its hinge sprung, lying on a field of clear sky blue with a soft light '
    'behind it. Dark iron, white light and sky blue; one bold shape.')
ART['hz_tech_digital_rights'] = (
    'A padlock drawn in glowing circuit lines.',
    'A closed padlock whose body is a pattern of thin glowing circuit traces and small solder dots, the shackle a solid '
    'bright line. Cyan and white on near-black; crisp and bold at 48 pixels.')
ART['hz_tech_space_law'] = (
    'A judge\'s wooden gavel in silhouette against a full Moon.',
    'A dark wooden gavel seen from the side, large, in front of a pale grey full Moon with a few craters, on black space. '
    'Grey, black and warm brown; one strong silhouette.')
ART['hz_tech_synthetic_personhood'] = (
    'A human head in profile made of circuit lines, with a small pair of scales inside.',
    'A side view of a human head outlined in glowing circuit traces; where the brain would be, a small golden pair of '
    'balance scales. Gold and pale blue on deep violet; bold outline.')

ART['hz_treaty_archive'] = (
    'Clay tablets standing on wooden shelves in a mud-brick room.',
    'Icon: a corner of an ancient archive room with low wooden shelves holding rows of clay tablets standing on edge, a '
    'scribe\'s reed stylus and a clay envelope on a bench. Warm clay browns and lamp light.')
ART['hz_treaty_of_kadesh'] = (
    'Two ancient kings, one Egyptian and one Hittite, clasping hands over a silver tablet.',
    'An Egyptian pharaoh in the blue war crown and a Hittite king in a tall pointed cap and long robe clasp right hands '
    'across a low table on which lies a gleaming silver tablet covered in wedge script. Behind them, scribes of both '
    'courts and the painted columns of a temple hall; sunlight through a doorway. Gold, silver, Egyptian blue and red.')
ART['hz_citizen_registry'] = (
    'A Roman censor\'s clerk writing names on a wax tablet at a table.',
    'Icon: a small Roman office with a clerk at a table writing on a wax tablet, a citizen in a toga standing before '
    'him, scroll racks on the wall. White togas, red wall plaster, wood brown.')
ART['hz_twelve_tables'] = (
    'Twelve bronze tablets of laws set up on a wall in the Roman Forum.',
    'The Roman Forum in the fifth century BC: a plain stone wall near the speakers\' platform on which twelve bronze '
    'tablets with engraved lines of Latin letters (unreadable) are fixed in two rows of six; citizens in togas read them '
    'and a father points them out to his small son. Early Roman simplicity, warm stone, bronze glints, morning light.')
ART['hz_assize_court'] = (
    'A classical county courthouse with a portico and a coat-of-arms pediment.',
    'Icon: a stone courthouse with four columns and a triangular pediment carved with a plain shield, wide steps, a '
    'judge in a red robe and white wig arriving with a trumpeter. Pale stone, scarlet and black.')
ART['hz_coroners_office'] = (
    'A medieval coroner with a roll of parchment and twelve jurors in a village street.',
    'Icon: a medieval officer in a hooded cloak holding a long parchment roll, a small group of villagers behind him as '
    'jurors, a timber-framed house. Earth browns, dark green and parchment cream.')
ART['hz_westminster_hall'] = (
    'The vast medieval hall with the great hammerbeam timber roof, courts in session.',
    'Inside Westminster Hall in the seventeenth century: an immensely long stone hall under a dark oak hammerbeam roof '
    'with carved angels on the beam ends; along one side, three courts sit behind low wooden partitions with judges in '
    'scarlet, lawyers in black gowns, clerks and petitioners crowding the stone floor; daylight from the great window '
    'at the end. Dark oak, grey stone, scarlet and black.')
ART['hz_consular_office'] = (
    'A merchants\' consulate in a Mediterranean port with a flag over the door.',
    'Icon: a narrow stone house on a harbour quay with a plain coloured flag over the door, bales and barrels in front, '
    'a consul in a dark cloak greeting a ship\'s captain. Warm sandstone, sea blue, sail white.')
ART['hz_prize_court'] = (
    'A captured merchant ship moored before a harbour court building.',
    'Icon: a three-masted merchant ship with furled sails moored at a quay, guards at her gangway, and beside it a brick '
    'court building with a tall door where officials carry ledgers. Dutch brick red, grey water, dark wood.')
ART['hz_munster_hall_of_peace'] = (
    'Envoys swearing an oath with raised hands in a wood-panelled council chamber.',
    'The council chamber of Munster town hall in 1648: dark carved wooden panelling all round, a long table with a red '
    'cloth, documents and seals; two groups of envoys in black clothes with white collars raise their right hands to '
    'swear the peace while others watch. Window light falling across the room. Dark oak, black, white lace and red.')
ART['hz_inns_of_court'] = (
    'A Tudor brick gatehouse and hall around a quiet lawyers\' courtyard in London.',
    'A red-brick Tudor gatehouse with two towers and a large hall with tall mullioned windows around a green lawn, plane '
    'trees and a garden; barristers in black gowns and students with books cross the court; the dome of a church beyond. '
    'Red brick, green lawn, black gowns, soft London light.')
ART['hz_judge_advocates_office'] = (
    'A military court-martial in a tent: officers behind a table, a lawyer standing.',
    'Icon: a canvas army tent with a table covered by a dark blue cloth, three officers in nineteenth-century uniforms '
    'seated, a lawyer in uniform standing with papers. Blue, khaki and brass.')
ART['hz_peace_palace'] = (
    'The Peace Palace in The Hague: a red-brick and stone palace with a tall clock tower.',
    'The Peace Palace seen from its garden gates: a long neo-Renaissance building of red brick and pale stone with steep '
    'grey roofs, a tall clock tower at the left corner and a smaller tower at the right, ornate wrought-iron gates in '
    'front, lawns and a fountain; people in early twentieth-century dress arriving. Red brick, grey slate, green lawn, '
    'soft Dutch sky.')
ART['hz_legal_aid_office'] = (
    'A small street-front law office with an open door and a lawyer helping a client.',
    'Icon: a modest storefront office on a city street, door open, a young lawyer at a desk with papers explaining '
    'something to a worried man in work clothes. Warm lamp light, wood and pale green walls.')
ART['hz_data_protection_office'] = (
    'An office where an inspector examines rows of data records on a screen beside a shield symbol.',
    'Icon: a modern glass office desk with a monitor showing columns of records, a plain shield shape glowing on the '
    'screen, an inspector in a suit reviewing a printout. Cool blue, white and steel grey.')
ART['hz_launch_licensing_office'] = (
    'An official stamping a launch licence with a rocket on its pad visible through the window.',
    'Icon: a desk with a stamped licence document in the foreground, behind it a large window showing a white rocket on '
    'a launch pad under a blue sky. White, blue and red-orange.')
ART['hz_orbital_arbitration_court'] = (
    'A circular courtroom module in a space habitat with a window on the stars.',
    'Icon: a small round chamber with a curved bench for three arbiters, two parties at a low table, a large round '
    'window behind showing stars and the edge of a planet. Soft white panels, deep blue space, warm light.')
ART['hz_personhood_tribunal'] = (
    'A humanoid robot standing before a bench of judges in a bright courtroom.',
    'Icon: a slender humanoid robot with a calm face stands at a witness stand before a raised bench of three human '
    'judges, light falling from a tall window. White and silver, warm wood, soft gold light.')


# =============================================================================================== re-homes, people, hints
REHOME = [
    ('BUILDING_HUMAN_RIGHTS_DECLARATION', 'building', 'TECH_REPRESENTATIVE_DEMOCRACY', 'TECH_HZ_HUMAN_RIGHTS',
     'Its pedia is the Universal Declaration of Human Rights of 1948, the exact subject of Human Rights (it sits on a '
     'Renaissance tech today). rehome_check.py: column 60 -> 78, LATER by 18, stranded: nothing. VERDICT: SAFE-LATER. '
     'Its iCost 3480 stays low for the Atomic era.'),
    ('BUILDING_AMNESTY_INTERNATIONAL', 'building', 'TECH_MINORITY_RIGHTS', 'TECH_HZ_HUMAN_RIGHTS',
     'A human-rights organisation founded 1961 to defend the rights the Declaration lists. rehome_check.py: column 82 '
     '-> 78, EARLIER by 4. VERDICT: SAFE-EARLIER.'),
    ('BUILDING_RED_CROSS', 'building', 'TECH_MEDICINE', 'TECH_HZ_HUMANITARIAN_LAW',
     'The Red Cross (1863) and the first Geneva Convention (1864) are the founding acts of humanitarian law. '
     'rehome_check.py: column 67 -> 68.5, LATER by 1.5, stranded: nothing. VERDICT: SAFE-LATER.'),
    ('BUILDING_HZ_MAGNA_CARTA', 'building', 'TECH_WARRANTS_AND_DECREES', 'TECH_HZ_COMMON_LAW',
     'The charter of 1215 in which the king accepted the law of the land and the lawful judgment of peers; the plan '
     'note of Common Law names it. Borderline: Charters (which now requires Common Law) would also fit. rehome_check.py: '
     'column 48 -> 44, EARLIER by 4. VERDICT: SAFE-EARLIER.'),
]

GP = [
    ('UNIT_GREAT_STATESMAN', 'Hugo Grotius', '1583-1645; Dutch jurist, author of The Free Sea and On the Law of War and Peace'),
    ('UNIT_GREAT_STATESMAN', 'Emer de Vattel', '1714-1767; Swiss diplomat, author of The Law of Nations (1758)'),
    ('UNIT_GREAT_STATESMAN', 'Alberico Gentili', '1552-1608; Italian jurist, Regius Professor of Civil Law at Oxford, On the Law of War'),
    ('UNIT_PROPHET', 'Francisco de Vitoria', 'about 1483-1546; Dominican theologian at Salamanca, lectures on the rights of the Indies'),
    ('UNIT_GREAT_STATESMAN', 'Henry de Bracton', 'died 1268; English royal judge, treatise on the laws and customs of England'),
    ('UNIT_GREAT_STATESMAN', 'William Blackstone', '1723-1780; English judge, author of the Commentaries on the Laws of England'),
    ('UNIT_MERCHANT', 'Gustave Moynier', '1826-1910; Geneva lawyer, co-founder and long-time president of the ICRC'),
    ('UNIT_DOCTOR', 'Louis Appia', '1818-1898; Geneva surgeon, one of the Committee of Five that founded the Red Cross'),
    ('UNIT_GREAT_STATESMAN', 'Francis Lieber', '1798-1872; German-American jurist, author of the Lieber Code of 1863'),
    ('UNIT_GREAT_STATESMAN', 'Rene Cassin', '1887-1976; French jurist, a principal drafter of the Universal Declaration, Nobel 1968'),
    ('UNIT_GREAT_STATESMAN', 'Raphael Lemkin', '1900-1959; Polish-Jewish jurist who coined the word genocide and drove the 1948 convention'),
    ('UNIT_SCIENTIST', 'Vladimir Mandl', '1899-1941; Czech lawyer, author of the first book on space law (1932)'),
]

HINTS = [
    "The Peace Palace makes war against you unpopular in your enemies' own cities: their people grow weary of fighting "
    "you faster.",
    "The Inns of Court need Assize Courts and Coroner's Offices across your empire; once built, every one of them, and "
    "every Legal Aid Office, earns more gold and research.",
]


# =============================================================================================== emit
def esc(s):
    return s.replace('&', 'and')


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


def cost_of(e):
    return e['cost'] if e['space'] else earth_cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    wonder = e['kind'] in ('WW', 'NW')
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if wonder:
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    if e['sound']:
        L.append(('ConstructSound', e['sound']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e['obsolete']:
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost_of(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if e['space'] else 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', (20 if e['space'] else 10) if wonder else 4))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if e['space'] else 75))
    if e['nuke']:
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def bad_chars(s):
    return any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&\t\n[]')


def check():
    problems = []
    plan_types = [t['type'] for t in hz_r7.thread_techs('TJ')]
    if [t['type'] for t in TECHS] != plan_types:
        problems.append('TECHS does not list the plan technologies in plan order: %s' % plan_types)
    for t in TECHS:
        p = PLAN.get(t['type'])
        if p is None:
            problems.append('%s not in the plan' % t['type'])
            continue
        for label in ('pedia', 'quote', 'strategy', 'quote_source'):
            if bad_chars(t[label]):
                problems.append('%s %s: bad character' % (t['type'], label))
        if not 120 <= words(t['pedia']) <= 200:
            problems.append('%s pedia %d words (120-200)' % (t['type'], words(t['pedia'])))
        if len(t['quote']) > 220 or not t['quote'].startswith('"') or '" - ' not in t['quote']:
            problems.append('%s quote form/length (%d)' % (t['type'], len(t['quote'])))
        if re.search(r'\d', t['strategy']) or words(t['strategy']) > 60:
            problems.append('%s strategy has a digit or is too long' % t['type'])
        if 'hz_tech_' + t['type'][len('TECH_HZ_'):].lower() not in ART:
            problems.append('%s: no art' % t['type'])
    keys = set()
    for e in SPEC:
        k = e['key']
        if k in keys:
            problems.append('duplicate key ' + k)
        keys.add(k)
        if e['tech'] not in PLAN:
            problems.append('%s: PrereqTech %s is not a TJ technology' % (k, e['tech']))
        for label in ('name', 'pedia', 'strategy'):
            if bad_chars(e[label]):
                problems.append('%s %s: bad character' % (k, label))
        lo, hi = (60, 110) if k in ('HZ_ORBITAL_ARBITRATION_COURT', 'HZ_PERSONHOOD_TRIBUNAL') else (90, 160)
        if not lo <= words(e['pedia']) <= hi:
            problems.append('%s pedia %d words (%d-%d)' % (k, words(e['pedia']), lo, hi))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', e['strategy'])) > 2:
            problems.append('%s strategy has more than two sentences' % k)
        if 'hz_' + k[3:].lower() not in ART:
            problems.append('%s: no art' % k)
    for i, (s, b) in ART.items():
        if bad_chars(s) or bad_chars(b):
            problems.append('art %s: bad character' % i)
    for h in HINTS:
        if bad_chars(h):
            problems.append('hint: bad character')
    return problems


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def main():
    problems = check()
    counts = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    print('technologies %d; buildings %d (ordinary %d, World Wonders %d, National Wonders %d)'
          % (len(TECHS), len(SPEC), counts['REG'], counts['WW'], counts['NW']))
    for t in TECHS:
        p = PLAN[t['type']]
        print('  TECH %-30s cc%-3d pedia %3d w  quote %3d ch  %s' % (t['type'], p['cost_col'], words(t['pedia']),
                                                                    len(t['quote']), t['effects'] or '-'))
    for e in SPEC:
        print('  %-3s %-30s %-28s %6d  pedia %3d w' % (e['kind'], e['key'], e['tech'], cost_of(e), words(e['pedia'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # techs_TJ.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join((t['type'], t['advisor'], t['flavors'], t['effects'], t['quote_source'])))
    write(os.path.join(TJ, 'techs_TJ.tsv'), '\n'.join(rows) + '\n')

    # building XML
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TJ (round 7 "Tapestry", thread the Scales: law and rights): %d ordinary '
           'buildings, %d World Wonders, %d National Wonder; generated by _work/gen_tj.py -->'
           % (counts['REG'], counts['WW'], counts['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TJ, 'Modules', 'Horizons', 'Horizons_TJ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    # game text
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def put(k, v):
        txt.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>'])
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        put(k, PLAN[t['type']]['name'])
        put(k + '_PEDIA', t['pedia'])
        put(k + '_QUOTE', t['quote'])
        put(k + '_STRATEGY', t['strategy'])
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        put(k, e['name'])
        put(k + '_PEDIA', e['pedia'])
        put(k + '_STRATEGY', e['strategy'])
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TJ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TJ_CIV4GameText.xml'), '\n'.join(txt))

    # art
    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        i = 'hz_tech_' + t['type'][len('TECH_HZ_'):].lower()
        rows.append('\t'.join((i, 'icon', ART[i][0], ART[i][1] + ' Technology icon for %s; no text.' % PLAN[t['type']]['name'])))
    for e in SPEC:
        i = 'hz_' + e['key'][3:].lower()
        s, b = ART[i]
        if e['kind'] == 'REG':
            rows.append('\t'.join((i, 'icon', s, b + ' Building button for %s; no text.' % e['name'])))
        else:
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            rows.append('\t'.join((i, 'icon', s, b + ' Square button crop of the same painting for %s; one bold '
                                   'shape, readable at 64 pixels; no text.' % e['name'])))
            rows.append('\t'.join((i, 'splash', s, b + ' %s splash for %s, landscape; no text.' % (label, e['name']))))
    write(os.path.join(TJ, 'art_TJ.tsv'), '\n'.join(rows) + '\n')

    # re-homes, great people, hints
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TJ, 'rehome_TJ.tsv'), '\n'.join(rows) + '\n')
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TJ, 'gp_names_TJ.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TJ, 'hints_TJ.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: techs_TJ.tsv, building XML, game text, art_TJ.tsv (%d rows), rehome_TJ.tsv, gp_names_TJ.tsv, '
          'hints_TJ.json' % (len(rows) and sum(1 for _ in open(os.path.join(TJ, 'art_TJ.tsv'))) - 1))


if __name__ == '__main__':
    main()
