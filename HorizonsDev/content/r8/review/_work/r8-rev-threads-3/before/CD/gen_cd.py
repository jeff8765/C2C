# -*- coding: ascii -*-
"""Generator for Horizons batch CD (round 8 "Crescendo"): the thread "the Seal" - administration and statecraft.

    python gen_cd.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CD_CIV4BuildingInfos.xml     10 ordinary buildings, 5 World Wonders, 1 National Wonder
  XML\\GameText\\Modules\\Horizons\\Horizons_CD_CIV4GameText.xml   buildings + the four texts of the 8 technologies
  techs_CD.tsv, art_CD.tsv, rehome_CD.tsv, gp_names_CD.tsv, hints_CD.json
Edit here and re-run; never hand-edit the generated files. notes_CD.md is written by hand.
Pattern: round 7's batch TK (staging\\TK\\_work\\gen_tk.py).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CD = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CD))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
# every city in space: orbital habitats and the surface colonies (as round 7's batch TJ, SOL_WIDE)
SOL_WIDE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
ENVOY = 'SPECIALIST_HZ_ENVOY'
CAPSTONE = 'HZ_CAPSTONE_SEAL'
USE_TRADITION = True            # guide 4.3: the tradition promotion comes from batch NT
TRADITION = 'PROMOTION_HZ_TRADITION_SEAL'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CD' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CD = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6 (Earth and space alike)."""
    return COST_BASE[int(PLAN_CD[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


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


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


CE, PA, CH, RE, IO, EG, CG, IF = ('TECH_HZ_CENSUS', 'TECH_HZ_PROVINCIAL_ADMINISTRATION', 'TECH_HZ_CHANCERY',
                                  'TECH_HZ_RESIDENT_EMBASSIES', 'TECH_HZ_INTERNATIONAL_ORGANIZATIONS',
                                  'TECH_HZ_E_GOVERNMENT', 'TECH_HZ_COMMONS_GOVERNANCE',
                                  'TECH_HZ_INTERPLANETARY_FEDERALISM')
COUNCILS = ['BUILDING_TOWN_HALL', 'BUILDING_CITY_COUNCIL', 'BUILDING_METROPOLITAN_ADMINISTRATION']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CE] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_MILITARY:3;FLAVOR_GROWTH:2', '',
    'Gospel of Luke 2:1, King James Version (1611); text as given by kingjamesbibleonline.org, Luke 2:1',
    "A census is the count a state makes of what it rules - people, households, herds and land - so that it can tax "
    "them and call them to arms. In Old Kingdom Egypt the king's officials counted the cattle of every province, and "
    "whole years were named after the count; the royal annals on the Palermo Stone show it held every second year. In "
    "China the reformer Shang Yang bound the households of Qin into groups that answered for one another in the fourth "
    "century BC, and the Han census of AD 2 registered 57,671,400 people in 12,366,470 households, counting only the "
    "families that paid tax. Rome's censors entered every citizen and his property in a register, usually every five "
    "years from the middle Republic, and the register fixed his duties in tax and in war. In the Andes the Inca kept "
    "their counts on knotted cords. Wherever it was kept, the count turned subjects into a known number of taxpayers "
    "and soldiers, and because a king can levy only the men he has counted, it opened the way to Military Training.",
    '"And it came to pass in those days, that there went out a decree from Caesar Augustus, that all the world should '
    'be taxed." - Gospel of Luke, King James Version',
    "Census brings the Khipu House, which lowers a city's upkeep and adds gold and production, and the Palermo Stone; "
    "counted subjects can be levied, and it leads to Military Training.",
    'A clay tablet covered with neat rows of tally strokes, a small incised ox sign in its corner. Ochre clay, dark '
    'brown marks, a touch of green.')
TECHS[PA] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:4;FLAVOR_MILITARY:2', '',
    'Herodotus, The Histories 8.98, trans. A. D. Godley (Loeb, 1920); text read on Perseus, '
    'Perseus:text:1999.01.0126:book=8:chapter=98',
    "Conquest gives a king more land than he can rule in person. Provincial administration answers with governors "
    "appointed by the centre, officials who can be moved or recalled, instead of client kings who rule by right of "
    "birth. Tiglath-Pileser III of Assyria (745-727 BC) annexed many of the kingdoms he conquered and centralized the "
    "lands of his empire. Darius I of Persia gave the satrapies a fixed organization and fixed their yearly tribute, and "
    "royal couriers changing horses at stations a day's ride apart carried his orders along the Royal Road from Susa to "
    "Sardis in about nine days. After unifying China in 221 BC the First Emperor of Qin divided it into 36 commanderies, "
    "each subdivided into counties, the first two-tier administration known in China. Rome sent officials to Sicily, "
    "its first permanent province, after the First Punic War, and in time praetors governed it. Governors needed roads "
    "for their orders, taxes and troops, and Paved Roads followed.",
    '"These are stopped neither by snow nor rain nor heat nor darkness from accomplishing their appointed course with '
    'all speed." - Herodotus',
    "Provincial Administration brings the Governor's Residence and the Post House, which cut the cost of a growing "
    "realm and speed its trade and news, and the Persepolis Fortification Archive; it leads to Paved Roads.",
    'A folded official letter closed with a red wax seal and tied with a cord, a small map of provinces drawn on its '
    'outer face. Parchment cream, red wax, blue ink.')
TECHS[CH] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_ESPIONAGE:4;FLAVOR_GOLD:2', '',
    'Latin proverb "Verba volant, scripta manent", unknown author, well known by the 17th century; translation as given '
    'by Wikipedia, "Verba volant, scripta manent" (citing J. Wood, Dictionary of Quotations, 1893, p. 512)',
    "A chancery is a ruler's writing office: it drafts, writes, seals and records the acts of government. The word comes "
    "from the Latin cancelli, the latticed screen that closed off part of a church or a court. In imperial China the "
    "Central Secretariat drafted the emperor's edicts from the third century onwards, and the medieval popes counted a "
    "Chancery of Apostolic Briefs among their four great offices. In England the chancery produced the king's charters "
    "and writs, sealed with the Great Seal; in 1199, under the chancellor Hubert Walter, it began to copy every charter "
    "onto the Charter Rolls, at first to keep account of the fees for sealing, and the Patent Rolls followed in 1201 and "
    "the Close Rolls in 1204. Government by written orders that could be checked against the record made the chancellor "
    "one of the great ministers of state. Chancery secretaries also thought hard about the state they served: Niccolo "
    "Machiavelli worked in the second chancery of Florence from 1498 to 1512 before he wrote on power, and Political "
    "Philosophy followed.",
    '"Verba volant, scripta manent: spoken words fly away, written ones remain." - Latin proverb',
    "Chancery brings the Muniment Room, where title deeds and charters are kept safe, and the Archive of the Crown of "
    "Aragon; it opens the way to Political Philosophy.",
    'A large round red wax seal showing a crowned king on a throne, hanging from the foot of a parchment charter on a '
    'silk cord. Red wax, cream parchment, gold cord.')
TECHS[RE] = (
    'ADVISOR_CULTURE', 'FLAVOR_ESPIONAGE:7;FLAVOR_CULTURE:4;FLAVOR_GOLD:2', '',
    'Sir Henry Wotton, written in the album of Christopher Fleckamore at Augsburg (1604), printed in Reliquiae '
    'Wottonianae (1651); English form as given by Wikiquote, "Henry Wotton"',
    "For most of history an ambassador came with a message and went home with the answer. In fifteenth-century Italy "
    "the rival states began to keep envoys living at one another's courts: Nicodemo Tranchedini, who represented "
    "Francesco Sforza in Florence from the 1440s, is counted by some historians as the first resident ambassador, and "
    "Milan sent a representative to the court of France in 1455 while refusing to receive French ones, for fear they "
    "would spy. Venice required its ambassadors to deliver a final report, the relazione, on the politics, armies and "
    "trade of the state where they had served. The Italian states also fixed the ceremony of presenting an ambassador's "
    "credentials, and the practice spread across Europe. A resident needed protection: in 1584 the jurist Alberico "
    "Gentili was asked what England should do with a Spanish ambassador caught plotting against Elizabeth I, and from "
    "that question wrote De legationibus (1585). Cipher secretaries guarded and read the dispatches, and the steady "
    "exchange of news and ideas between capitals fed the Enlightenment.",
    '"An ambassador is an honest man sent to lie abroad for the commonwealth." - Sir Henry Wotton',
    "Resident Embassies brings the Legation with its Envoys, the Audience Hall and the Diplomatic Academy of Vienna, the "
    "Seal's National Wonder; it leads to the Enlightenment.",
    'A folded letter of credence closed with two wax seals of different colours, a ribbon running across it. Cream, '
    'crimson and dark blue.')
TECHS[IO] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_ESPIONAGE:5;FLAVOR_CULTURE:3', 'iGlobalForeignTradeModifier:10',
    'Treaty concerning the formation of a General Postal Union, signed at Bern 9 October 1874, Article 1; US '
    'translation in Bevans, Treaties and Other International Agreements of the USA, vol. 1, p. 29 ff. (Wikisource, '
    '"Treaty of Bern")',
    "Railways, steamships and the telegraph tied states together faster than treaties could keep up, and from the 1860s "
    "governments began to set up standing bodies with secretariats of their own. Between March and May 1865 the French "
    "government hosted delegations from 20 European states in Paris, and the International Telegraph Convention signed "
    "there on 17 May founded the International Telegraph Union, the first formal and permanent international "
    "organization. In 1874 a postal congress at Bern, called by the German postmaster-general Heinrich von Stephan, made "
    "its 21 signatory countries a single postal territory with one flat rate for a letter; renamed the Universal Postal "
    "Union in 1878, it still works. On 20 May 1875 seventeen states signed the Metre Convention and created the "
    "International Bureau of Weights and Measures, and the Permanent Court of Arbitration followed in 1899. Each body "
    "outlived the conference that made it, and the common rules they set for mail, signals and measures laid the "
    "ground for Globalization.",
    '"The countries between which the present treaty is concluded shall form, under the title of General Postal Union, '
    'a single postal territory..." - Treaty of Bern, 1874',
    "International Organizations makes trade with foreign partners more profitable and brings the Conference Hall, "
    "with room for an Envoy, and the Pavillon de Breteuil; it leads to Globalization.",
    'A bronze globe circled by a ring of white envelopes and a thin telegraph wire. Bronze, cream and steel blue.')
TECHS[EG] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:2', '',
    'Norbert Wiener, The Human Use of Human Beings: Cybernetics and Society (1950), pp. 17-18 (as given by Wikiquote, '
    '"Norbert Wiener")',
    "E-government moves the registers and services of the state onto networks, so that citizens deal with the state "
    "online instead of queueing at its counters. Estonia, rebuilding its administration after it regained independence "
    "in 1991, became the model. In 2001 its Information System Authority launched the X-Road, a data exchange layer "
    "through which public registers query one another instead of each keeping copies of everything; the national "
    "identity card, issued from January 2002, is a smart card for secure login and legally binding digital signatures; "
    "and in 2005 Estonia became the first country to hold legally binding elections over the internet, for its "
    "municipal councils. India's Aadhaar programme has given a unique identity number to more than a billion residents. "
    "Services delivered this way are cheaper and faster, while the gathering of personal data in a few systems raises "
    "new questions of privacy and security. E-Government leads on to Digitization, the conversion of whole archives "
    "and services into data.",
    '"To live effectively is to live with adequate information." - Norbert Wiener',
    "E-Government brings the Citizen Service Center, which lowers upkeep and crime, and the Estonian Data Embassy; it "
    "leads to Digitization.",
    'A smart identity card with a gold contact chip, a small glowing padlock sign beside it. Teal, gold and white.')
TECHS[CG] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:4;FLAVOR_GOLD:3', '',
    'Elinor Ostrom, "Beyond Markets and States: Polycentric Governance of Complex Economic Systems", Nobel lecture '
    '(8 December 2009), printed in American Economic Review 100 (2010), pp. 435-436 (PDF read at nobelprize.org)',
    "A commons is a resource that many can draw on but nobody owns outright: a pasture, a fishery, groundwater - or the "
    "ice in a crater of the Moon. In 1968 the ecologist Garrett Hardin argued in Science that such resources are "
    "doomed, each user taking more until all is ruined. The political economist Elinor Ostrom answered from the field. "
    "In Governing the Commons (1990) she studied irrigation systems in Spain and the Philippines, mountain villages in "
    "Switzerland and Japan and fisheries in Nova Scotia and Indonesia that had governed themselves for generations, and "
    "found eight design principles they shared, among them clearly defined boundaries, monitoring and graduated "
    "sanctions. In 2009 she became the first woman to receive the Nobel Memorial Prize in Economic Sciences. Space law "
    "took up the question as the Moon came within reach: the Artemis Accords of 2020 hold that extracting space "
    "resources is not in itself national appropriation, and provide for safety zones around operations. Agreed rules "
    "for shared resources, from lunar ice to the carbon of the air, prepare Artificial Photosynthesis.",
    '"...a core goal of public policy should be to facilitate the development of institutions that bring out the best '
    'in humans." - Elinor Ostrom',
    "Commons Governance brings the Resource Rights Registry to cities in space and opens the Concord's School of "
    "Interplanetary Envoys; it leads to Artificial Photosynthesis.",
    'A grey crescent Moon divided by thin glowing boundary lines into marked plots, one plot holding a small ice '
    'crystal. Silver grey, cyan and white.')
TECHS[IF] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GROWTH:4;FLAVOR_GOLD:3', '',
    'James Madison, The Federalist No. 14, New York Packet, 30 November 1787 (text read at the Avalon Project, '
    'avalon.law.yale.edu/18th_century/fed14.asp)',
    "No capital can govern Mars or Titan as it governs a province. A radio signal needs between about three and twenty "
    "minutes to cross between Earth and Mars and more than an hour to reach the moons of Saturn, so a settlement must "
    "decide most things for itself, and it will expect a voice in whatever it shares with others. Federalism is the "
    "old answer to a union too large for one centre: self-governing members keep their own laws and give a common "
    "government a limited list of powers, as the Swiss cantons and the United States did. In 1787 James Madison argued "
    "that the natural size of a republic is set by how far its representatives can travel to meet; across the Solar "
    "System that limit is set by the speed of light. Writers on the governance of space settlements, among them a "
    "series of edited volumes on liberty, dissent and governance beyond Earth published in 2015 and 2016, have turned "
    "to federal and polycentric designs. Faster ships shorten the journeys between the worlds and each world learns to "
    "feed and build for itself; a federation that holds such worlds together opens Cosmic Perspective.",
    '"...the natural limit of a republic is that distance from the centre which will barely allow the representatives '
    'to meet as often as may be necessary for the administration of public affairs." - James Madison',
    "Interplanetary Federalism brings the Federal Delegation, with Envoys, contentment and lower upkeep, to every city "
    "in space; it leads to Cosmic Perspective.",
    'Three small worlds - a blue, a red and an ochre one - linked into a ring by a thin golden line, like a federal '
    'emblem. Gold, blue and red on black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity; cats = map categories
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('obsolete', None)
    SPEC.append(k)


# ------------------------------------------------------------------ Census (Ancient, cost column 31)
B(key='HZ_KHIPU_HOUSE', kind='REG', name='Khipu House', tech=CE, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(COUNCILS))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1)), ('iMaintenanceModifier', -5)],
  props=[], flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='+1 production, +1 gold, -5 percent maintenance; needs a Town Hall or its successors',
  pedia="Khipu are bundles of knotted cords of cotton or camelid fibre on which the peoples of the central Andes kept "
        "their records. Objects that are clearly khipu appear in the first millennium AD, probably in the Wari empire, "
        "and the Inca made them the backbone of their administration. Knots tied in a decimal positional system "
        "recorded numbers; the colour, order and place of the cords recorded what was counted. The specialists who "
        "made and read them, the khipukamayuq, kept the census, the tribute and the labour service called mita, and "
        "their census counted everyone from infants to the very old. In the first years after the Spanish conquest "
        "colonial officials often relied on khipu to settle disputes over tribute. Many khipu were later destroyed, "
        "and the signs on them that are not numbers are still not understood.",
  strategy="Record keepers who know every household make the city cheaper to run and add a little gold and "
           "production. It needs a Town Hall or one of its successors, and the Palermo Stone needs a Khipu House in "
           "its city.",
  icon='A bundle of colourful knotted cords hanging from a thick main cord, the knots in neat clusters. Undyed cotton '
       'white, red, ochre and indigo.',
  splash=None)

B(key='HZ_PALERMO_STONE', kind='WW', name='Palermo Stone', tech=CE, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_KHIPU_HOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 2))] + culture_doubling(1) +
      [('GlobalCommerceModifiers', commerce(2))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 2)], flav=[('GOLD', 4), ('CULTURE', 4)], nuke=True,
  summary='+2 percent gold in all cities, +2 culture (doubles), Great Statesman points; needs pop 4 and a Khipu House',
  pedia="The Palermo Stone is a slab of black stone about 43 centimetres high, one of seven surviving "
        "fragments of the Royal Annals of the Old Kingdom of Egypt. Made probably in the Fifth Dynasty, around 2450 BC, "
        "the stele listed the kings from before the First Dynasty down to Neferirkare and noted the chief events of "
        "every year of their reigns: festivals, the height of the Nile flood, buildings, wars and taxes. Its entries "
        "record the count of the herds that the king's officials made, as a rule every second year, by which years "
        "were named. A Sicilian lawyer bought the fragment in 1859, and in 1877 his family gave it to the "
        "archaeological museum of Palermo, where it remains; the other fragments are in Cairo and London. It is "
        "probably the oldest historical text to survive from ancient Egypt.",
  strategy="The annals of the royal count raise gold in every city of your realm, and bring lasting culture and "
           "Great Statesmen. It needs a Khipu House in the city.",
  icon='An irregular shield-shaped slab of black stone covered with horizontal bands of small hieroglyphs. Black '
       'basalt, pale incised lines, a gold frame.',
  splash='A cool museum room in Palermo: the black stone fragment stands upright in a glass case under a spotlight, '
         'its bands of tiny hieroglyphs catching the light. Behind it, a faded painted reconstruction shows the whole '
         'stele in an Egyptian temple court, with scribes counting long lines of cattle beside the Nile. Black, '
         'sand gold and Nile blue.')

# ------------------------------------------------------------------ Provincial Administration (Classical, cost column 36)
B(key='HZ_GOVERNORS_RESIDENCE', kind='REG', name="Governor's Residence", tech=PA, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_COURTHOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 1)), ('iMaintenanceModifier', -10), ('iRevIdxLocal', -5)],
  props=[], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='-10 percent maintenance, +1 culture, -5 revolution index; needs a Courthouse',
  pedia="Every empire that ruled through appointed governors gave them a seat in the provinces: a residence that was "
        "also an office, a court and a treasury. The Persian satraps were not kings but viceroys who ruled in the "
        "king's name, although many tried to make their power their own. Rome first sent a quaestor and later praetors "
        "to Sicily, its first permanent province; praetors could command troops, and in time the governor's residence "
        "in a city came to be called the praetorium. After 221 BC the commanderies of Qin China, each with its "
        "counties below it, were run from the seat of an appointed governor. A governor who could be moved, recalled "
        "or replaced made it possible to hold distant lands without handing them to local dynasties, and the "
        "residence was where the province met the empire.",
  strategy="A governor's seat lowers the city's upkeep, steadies it and adds culture. It needs a Courthouse, and the "
           "Diplomatic Academy of Vienna asks for several.",
  icon='A stately two-storey residence with a columned porch and a banner over the door, a small courtyard in front. '
       'Pale stone, terracotta roof, purple banner.',
  splash=None)

B(key='HZ_POST_HOUSE', kind='REG', name='Post House', tech=PA, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_ROADS', 'BUILDING_PAVED_ROADS'])),
                             ('PrereqBonuses', bonuses(['BONUS_HORSE', 'BONUS_CAMEL', 'BONUS_DONKEY']))],
  obsolete='TECH_TELEGRAPH',
  eff=[('CommerceChanges', commerce(0, 0, 0, 2)), ('iTradeRouteModifier', 10)],
  props=[], flav=[('GOLD', 3), ('ESPIONAGE', 3)],
  summary='+10 percent trade route yield, +2 espionage; needs Roads (or Paved Roads) and horses, camels or donkeys; obsolete with the Telegraph',
  pedia="A state that rules from afar lives by its messengers. The Persian kings kept stations a day's ride apart "
        "along the Royal Road, each with fresh men and horses, so that a royal message passed from rider to rider "
        "from Susa to Sardis in about nine days instead of some ninety on foot; Herodotus compared the relay to the "
        "torch race the Greeks ran in honour of Hephaestus. The riders served the Great King alone. Augustus created "
        "the cursus publicus to carry messages, officials and tax money between the provinces and Italy, with "
        "simple change stations for fresh animals and larger stations that offered lodging, and in late antiquity "
        "the provinces along the roads bore its costs. Post houses of this kind tied provinces to the centre for "
        "centuries.",
  strategy="Royal couriers make the city's trade routes richer and bring news that serves as espionage, until the "
           "telegraph outruns them. It needs roads and horses, camels or donkeys.",
  icon='A walled roadside post station with a stable door and a courier on a galloping horse leaving it. Sand brown, '
       'dark bay horse, red courier cloak.',
  splash=None)

B(key='HZ_PERSEPOLIS_FORTIFICATION_ARCHIVE', kind='WW', name='Persepolis Fortification Archive', tech=PA,
  adv='ADVISOR_ECONOMY', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_POST_HOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_POST_HOUSE', (1,))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('EDUCATION', 5), ('TOURISM', 2)], flav=[('GOLD', 4), ('CULTURE', 4)],
  nuke=True,
  summary='every Post House +1 gold, +3 culture (doubles), +5 education, Great Statesman points; needs pop 4 and a '
          'Post House',
  pedia="In 1933 and 1934 archaeologists of the Oriental Institute of Chicago, digging at Persepolis, found tens of "
        "thousands of clay tablets and fragments in two rooms of the fortification wall at the north-east corner of "
        "the great terrace, where they had lain since the doorways were bricked up in antiquity. The tablets date from "
        "509 to 493 BC, the 13th to the 28th year of Darius I, and most are written in Elamite, with somewhat under a "
        "thousand in Aramaic. They are the accounts of the royal economy around Persepolis: cereals, fruit and "
        "livestock received and stored, and flour, beer, wine and oil handed out to courtiers, priests, officials, "
        "travellers and workers. Lent to Chicago in 1935, they are still being read, and they are the most important "
        "source for how the Persian empire actually worked.",
  strategy="The accounts of an empire teach administration: lasting culture, education and Great Statesmen here, and "
           "every Post House you own earns gold. It needs a Post House in the city.",
  icon='A small clay tablet with wedge-shaped writing and a round seal impression of a hero between two beasts. '
       'Ochre clay, dark shadows, a touch of lapis blue.',
  splash='A sunlit storeroom inside the mud-brick fortification wall of Persepolis, about 500 BC: Persian scribes in '
         'long robes press styluses into clay tablets and roll seals across them, while porters carry jars of wine '
         'and sacks of grain past shelves stacked with tablets. Through a doorway the columns of the great terrace '
         'rise against a blue sky. Ochre, sand, lapis blue and white.')

# ------------------------------------------------------------------ Chancery (Medieval, cost column 49)
B(key='HZ_MUNIMENT_ROOM', kind='REG', name='Muniment Room', tech=CH, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_SCROLLS', 'BONUS_PAPER', 'BONUS_BOOKS']))],
  eff=[('CommerceChanges', commerce(0, 0, 2, 1))],
  props=[('CRIME', -10), ('EDUCATION', 2)], flav=[('CULTURE', 3), ('ESPIONAGE', 2)],
  summary='+2 culture, +1 espionage, -10 crime, +2 education; needs Scrolls, Paper or Books',
  pedia="A muniment is a document that proves a right: a charter, a deed, a will or a judgment through which an "
        "estate passed from one owner to the next. The word comes from the Latin munimentum, a fortification or "
        "defence, because these papers were the written evidence with which a landowner defended his title. Medieval "
        "landowners kept them in dedicated strong rooms and in iron-bound chests; the English Exchequer stored its "
        "documents in an iron-covered chest in the fourteenth century, and at Dunster Castle in Somerset the Luttrell "
        "family kept the title deeds of its many estates in a muniments room. Because a title could depend on a deed "
        "centuries old, every document that had ever been used to pass an estate had to be kept, and such rooms "
        "preserved them for good.",
  strategy="Safely kept charters and title deeds reduce crime and add culture, espionage and education. It needs "
           "scrolls, paper or books.",
  icon='A heavy iron-bound oak chest with its lid open, rolled charters with hanging wax seals inside. Dark oak, iron '
       'grey, cream and red.',
  splash=None)

B(key='HZ_ARCHIVE_CROWN_OF_ARAGON', kind='WW', name='Archive of the Crown of Aragon', tech=CH, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_MUNIMENT_ROOM']))],
  eff=[('CommerceChanges', commerce(0, 0, 4, 3))] + culture_doubling(1) + [('iAnarchyModifier', -20)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('CULTURE', 5), ('ESPIONAGE', 3)],
  nuke=True,
  summary='-20 percent anarchy (player-wide), +4 culture (doubles), +3 espionage, +10 education, Great Statesman '
          'points; needs pop 6 and a Muniment Room',
  pedia="In 1318 King James II of Aragon founded in Barcelona a single archive for all the realms of the Crown of "
        "Aragon, where the documents of the royal chancery were to be kept together. The kings had kept papers long "
        "before: an earlier compilation of the rights of the Crown, the Liber feudorum maior, already listed more "
        "than a thousand documents, the oldest from the ninth century. But now there was a true archive, the single "
        "central archive of the Crown, whose rule reached from Aragon and Catalonia to Valencia, the Balearic "
        "Islands, Sicily and later Naples. Its registers of royal letters and grants grew over the centuries into one "
        "of the great collections of medieval Europe. For most of its history it was housed in the royal palace of "
        "Barcelona; since the 1990s most of its documents have been kept in a new building in the city.",
  strategy="The records of a whole crown let your state change its laws and faith with less anarchy, and bring "
           "lasting culture, espionage, education and Great Statesmen. It needs a Muniment Room in the city.",
  icon='A Gothic arched doorway of golden stone with a striped red and gold heraldic shield above it and shelves of '
       'bound registers glimpsed inside. Golden stone, red and gold.',
  splash='The arcaded Gothic courtyard of a palace in Barcelona in the fourteenth century: clerks carry bundles of '
         'parchment registers bound in leather up a broad stone staircase, while an archivist in a dark robe checks '
         'a charter with a hanging seal against a great register on a lectern. Red and gold striped banners hang '
         'from the gallery. Warm golden stone, deep red, gold and ink black.')

# ------------------------------------------------------------------ Resident Embassies (Renaissance, cost column 53)
B(key='HZ_LEGATION', kind='REG', name='Legation', tech=RE, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_PAPER', 'BONUS_BOOKS']))],
  eff=[('CommerceChanges', commerce(0, 0, 1, 2)), ('SpecialistCounts', specialists([(ENVOY, 2)]))],
  props=[], flav=[('ESPIONAGE', 4), ('CULTURE', 3)],
  summary='2 Envoy slots, +2 espionage, +1 culture; needs Paper or Books',
  pedia="Until the twentieth century most diplomatic missions were not embassies but legations, headed not by an "
        "ambassador but by an envoy extraordinary and minister plenipotentiary, usually called simply the minister. "
        "Ambassadors were held to be the personal representatives of their sovereign, while envoys and ministers "
        "represented their government, so only great monarchies exchanged ambassadors; republics and smaller states "
        "sent envoys and opened legations, and by reciprocity even a great power kept only a legation in a small "
        "state. In the last years of the French Second Empire, for example, the North German Confederation had an "
        "embassy in Paris, while Bavaria and the United States had legations. Through the nineteenth century the "
        "legation was the ordinary working mission of diplomacy, and only in 1893 did the United States begin to "
        "send ambassadors at all.",
  strategy="A standing mission abroad adds espionage and culture and room for two Envoys. It needs paper or books, "
           "and the Diplomatic Academy of Vienna asks for several.",
  icon='A town house with a small flag above the door and a brass plate beside it, a carriage waiting outside. Cream '
       'stucco, brass, dark green.',
  splash=None)

B(key='HZ_AUDIENCE_HALL', kind='REG', name='Audience Hall', tech=RE, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_PALACE', 'BUILDING_FORBIDDEN_PALACE', 'BUILDING_HZ_GOVERNORS_RESIDENCE']))],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('iHappiness', 1)],
  props=[('TOURISM', 2)], flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+3 culture, +1 happiness, +2 tourism; needs a Palace, a Forbidden Palace or a Governor\'s Residence',
  pedia="Receiving an ambassador was a ceremony in which every step said something about rank. In Constantinople the "
        "emperors received foreign envoys in the Magnaura, a great hall beside the palace, where the throne was said "
        "to be surrounded by mechanical trees with singing birds and by roaring lions. The Italian states that "
        "invented the resident embassy also fixed the ritual of presenting an ambassador's credentials to the head of "
        "state, still the first act of every new ambassador. Precedence was fought over for centuries: in 1768 the "
        "French and Russian ambassadors in London fought a duel over who should sit next to the imperial ambassador "
        "at a court ball. The Congress of Vienna ended such quarrels in 1815 by ranking the diplomats instead of their "
        "countries, with precedence inside each rank set by the date on which credentials had been presented.",
  strategy="A hall of state ceremony adds culture, happiness and visitors. It can be built where a Palace, a "
           "Forbidden Palace or a Governor's Residence stands.",
  icon='A long throne hall with a red carpet leading to a canopied throne, tall candelabra on either side. Crimson, '
       'gold and marble white.',
  splash=None)

B(key=CAPSTONE, kind='NW', name='Diplomatic Academy of Vienna', tech=RE, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_LEGATION', 3), ('BUILDING_HZ_GOVERNORS_RESIDENCE', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LEGATION', (0, 0, 1, 1)),
                                               ('BUILDING_HZ_GOVERNORS_RESIDENCE', (1, 0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('EDUCATION', 10)], flav=[('CULTURE', 5), ('ESPIONAGE', 3)],
  summary="capstone: every Legation +1 culture +1 espionage, every Governor's Residence +1 gold +1 culture; +3 "
          "culture, +10 education, Great Statesman points, Tradition of the Seal for units trained here; needs 3 "
          "Legations and 2 Governor's Residences",
  pedia="On 1 January 1754 the Empress Maria Theresa founded in Vienna the Oriental Academy, a school that taught the "
        "languages of the East to young men for the service of the Habsburg state. It is held to be the oldest school "
        "for diplomats in the world. At the end of the nineteenth century it was reorganized as the Consular Academy, "
        "and between 1920 and 1938 it taught students of many nations, until the National Socialist regime closed it "
        "after the annexation of Austria. In 1964 the foreign minister Bruno Kreisky refounded it as the Diplomatic "
        "Academy of Vienna; its first students moved into the Theresianum in January 1965, into rooms the old academy "
        "had once used. Its seal still shows Athena, a pyramid, a palm and a volume of Persian poetry of 1778, with a "
        "Persian motto: for the law, for the king.",
  strategy="The school of diplomats that crowns the Seal: every Legation and Governor's Residence in your realm earns "
           "more, and the city gains culture, education and Great Statesmen. Units trained here carry the Tradition "
           "of the Seal. A National Wonder that needs several Legations and Governor's Residences.",
  icon='A round academic seal with an owl-helmed Athena beside a small pyramid and a palm tree, a ribbon below. Gold, '
       'deep red and ivory.',
  splash='A lecture room in an eighteenth-century Viennese palace: young students in powdered wigs and blue coats sit '
         'at long desks copying Turkish and Persian script from a master who points to a large manuscript, while '
         'globes, maps of the Ottoman lands and a portrait of the empress hang on the pale green panelled walls. Tall '
         'windows open on a baroque garden. Pale green, gold, ivory and deep blue.')

# ------------------------------------------------------------------ International Organizations (Industrial, cost column 70)
B(key='HZ_CONFERENCE_HALL', kind='REG', name='Conference Hall', tech=IO, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_LEGATION', 'BUILDING_HZ_AUDIENCE_HALL']))],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('iForeignTradeRouteModifier', 10),
       ('SpecialistCounts', specialists([(ENVOY, 1)]))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 3), ('GOLD', 3), ('ESPIONAGE', 2)],
  summary='1 Envoy slot, +3 culture, +10 percent foreign trade route yield, +2 tourism; needs a Legation or an '
          'Audience Hall',
  pedia="International organizations grew out of conferences: delegations of many states meeting in one city for "
        "weeks, with secretaries, interpreters, committees and a final act to sign. The French government hosted "
        "twenty European states in Paris from March to May 1865 to agree on the rules and tariffs of the telegraph; "
        "postal delegates met at Bern in 1874, and the Diplomatic Conference of the Metre met in Paris in 1875. In "
        "October 1884 the International Meridian Conference in Washington chose Greenwich as the prime meridian of the "
        "world, and in 1899 the peace conference at The Hague founded the Permanent Court of Arbitration. A city that "
        "could house such meetings gained prestige and trade, and the delegates went home with rules that their "
        "governments then wrote into law.",
  strategy="A city that hosts international conferences gains culture, visitors, more profitable foreign trade and "
           "room for an Envoy. It needs a Legation or an Audience Hall.",
  icon='A semicircle of delegates\' desks with small name cards facing a raised presidium table under a large clock. '
       'Dark wood, green baize, brass.',
  splash=None)

B(key='HZ_PAVILLON_DE_BRETEUIL', kind='WW', name='Pavillon de Breteuil', tech=IO, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CONFERENCE_HALL']))],
  eff=[('CommerceChanges', commerce(0, 5, 2))] + culture_doubling(1) + [('GlobalYieldModifiers', yields(0, 3))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('SCIENCE', 5), ('PRODUCTION', 4)],
  nuke=True,
  summary='+3 percent production in all cities, +5 research, +2 culture (doubles), +10 education, Great Scientist '
          'points; needs pop 8 and a Conference Hall',
  pedia="The Pavillon de Breteuil stands in the park of Saint-Cloud above the Seine, south-west of Paris. Built by "
        "Thomas Gobert and inaugurated by Louis XIV in 1672 as the Trianon de Saint-Cloud, it was renamed several "
        "times and was badly damaged by shelling in the Franco-Prussian War of 1870. In 1875 the Diplomatic "
        "Conference of the Metre created the International Bureau of Weights and Measures, and the French government "
        "offered the war-damaged pavilion as its home; the bureau has worked there ever since. The international "
        "prototypes of the metre and the kilogram, chosen at the first General Conference on Weights and Measures in "
        "1889, set the measure for the national copies of every member state. The kilogram kept at Breteuil lost its "
        "place as the standard only in 2019, when the unit was redefined by a constant of nature.",
  strategy="World standards raise production in every city you own, and bring research, lasting culture and Great "
           "Scientists here. It needs a Conference Hall in the city.",
  icon='A polished platinum metre bar with an X-shaped cross-section lying beside a small cylinder under a glass bell. '
       'Silver, glass and deep blue.',
  splash='A classical French pavilion of pale stone with tall windows and a slate roof among the trees of the park of '
         'Saint-Cloud, the Seine and the roofs of Paris in the distance. In a vaulted room below, scientists in '
         'nineteenth-century frock coats lower a platinum kilogram cylinder under its triple glass bells beside a '
         'precision balance. Pale stone, slate grey, autumn gold and platinum silver.')

# ------------------------------------------------------------------ E-Government (Information, cost column 89)
B(key='HZ_CITIZEN_SERVICE_CENTER', kind='REG', name='Citizen Service Center', tech=EG, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_COMPUTERS'), ('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(3)), ('iMaintenanceModifier', -10)],
  props=[('CRIME', -5)], flav=[('GOLD', 5)],
  summary='-10 percent maintenance, +3 gold, -5 crime; needs Computers and power',
  pedia="A citizen service center brings the counters of many offices of the state under one roof and behind "
        "one network. Georgia created its Public Service Hall agency in 2011 and opened halls in towns across the country; "
        "the main hall in Tbilisi offers up to four hundred services of the civil registry, the public registry of "
        "property and businesses, the national archives, the enforcement bureau and the notaries. Visitors are guided "
        "to a self-service area for documents that can be printed at once, a quick-service area for tasks of a minute "
        "or two, and a long-service area for applications such as passports and the registration of property, all "
        "ruled by an electronic queue. Identity cards, marriage and birth registration, passports and property "
        "records are the services most in demand. Behind the counters the registers are shared online, so that no "
        "citizen has to carry papers from one office to the next.",
  strategy="Services under one roof and online lower the city's upkeep and crime and add gold. It needs computers and "
           "power.",
  icon='A bright modern public hall with a row of service counters, a ticket machine and a large queue number '
       'display. White, glass blue and warm orange.',
  splash=None)

B(key='HZ_ESTONIAN_DATA_EMBASSY', kind='WW', name='Estonian Data Embassy', tech=EG, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CITIZEN_SERVICE_CENTER'])),
         ('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 0, 0, 6)), ('iGlobalMaintenanceModifier', -10), ('iEspionageDefense', 20)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[], flav=[('GOLD', 5), ('ESPIONAGE', 4)], nuke=True,
  summary='-10 percent maintenance in all cities, +6 espionage, +20 espionage defence here, Great Statesman points; '
          'needs pop 10, a Citizen Service Center and power',
  pedia="Estonia runs its state almost without paper, so many of its most important databases exist only as data. "
        "After the cyberattacks of 2007 had disrupted the websites of its parliament, newspapers and banks, the "
        "government looked for a way to keep the state working even if its own territory were lost to natural "
        "disaster, a cyberattack or invasion. Its answer was the data embassy: servers holding copies of critical "
        "state registers, under Estonian jurisdiction but located in another country. Using ordinary embassies was "
        "rejected, since they lacked the technical safety of a data centre, and on 20 June 2017 the prime ministers "
        "of Estonia and Luxembourg signed an agreement to place the data embassy in Luxembourg; both parliaments "
        "ratified it in 2018. It holds copies of the court files, the treasury, the land, tax, business and "
        "population registers, the state gazette and the register of identity documents.",
  strategy="A state that cannot lose its registers runs cheaper everywhere and guards its secrets: lower upkeep in "
           "all your cities, espionage and defence against spies here, and Great Statesmen. It needs a Citizen "
           "Service Center in the city.",
  icon='A sealed server rack behind a glass door bearing a small embassy crest, blue status lights glowing. Graphite, '
       'blue light and silver.',
  splash='A cool, bright data centre hall at night: long rows of black server racks with blinking blue lights stand '
         'behind a glass wall, and on the door a small crest marks the room as diplomatic territory. A technician in '
         'a grey jacket checks a tablet while thin lines of light run from the racks across a stylised map of the '
         'Baltic and of Europe. Graphite, ice blue, silver and a touch of gold.')

# ------------------------------------------------------------------ Commons Governance (Nanotech, cost column 109; space)
B(key='HZ_RESOURCE_RIGHTS_REGISTRY', kind='REG', name='Resource Rights Registry', tech=CG, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), cats=SOL_WIDE, gates=[],
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(4)), ('iHappiness', 1)],
  props=[('CRIME', -10)], flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='space cities: +5 percent production, +4 gold, +1 happiness, -10 crime',
  pedia="Mining the Moon and the asteroids raises the oldest question of the commons: who may take what, and where. "
        "Since the Registration Convention came into force in 1976, states have reported to the United Nations the "
        "orbit of every object they launch, and the Artemis Accords of 2020 added a promise to share where operations "
        "take place and to announce safety zones around them. A resource rights registry carries the idea to its end: "
        "a public record of every claim to ice, metal or volatiles, its boundaries, its holder and what it yields, "
        "kept by the users together. Elinor Ostrom found that commons last where boundaries are clear, users watch "
        "one another and penalties rise step by step; a shared registry is how scattered settlements can do all three.",
  strategy="Clear claims on shared ice and metal make a space city more productive, more content and less lawless, "
           "and add gold. Space cities only.",
  icon='A glowing holographic map of an asteroid divided into numbered claim plots, a stylus touching one of them. '
       'Cyan, white and slate grey.',
  splash=None)

# ------------------------------------------------------------------ Interplanetary Federalism (Stellar, cost column 127; space)
B(key='HZ_FEDERAL_DELEGATION', kind='REG', name='Federal Delegation', tech=IF, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), cats=SOL_WIDE, gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 5)), ('iHappiness', 2), ('iMaintenanceModifier', -15),
       ('iRevIdxLocal', -10), ('SpecialistCounts', specialists([(ENVOY, 2)]))],
  props=[], flav=[('CULTURE', 4), ('GOLD', 3), ('GROWTH', 2)],
  summary='space cities: 2 Envoy slots, +2 happiness, -15 percent maintenance, +5 culture, -10 revolution index',
  pedia="In a federation of worlds every settlement sends delegates to the common assembly, and with the speed of "
        "light setting the pace the delegation becomes an institution of its own: a standing office that speaks for "
        "its city in federal bodies weeks away by ship and minutes or hours away by signal. Its envoys bargain over "
        "shares of common budgets, argue for their world before the federal courts and carry home what the assembly "
        "decided. Federations on Earth faced the same problem of distance on a smaller scale; Madison held that the "
        "size of a republic was limited by how often its representatives could meet. A delegation that never goes "
        "home is the federal answer when the meeting itself is spread across the Solar System.",
  strategy="A standing delegation to the federation of worlds makes a space city more content and stable, lowers its "
           "upkeep, adds culture and holds two Envoys. Space cities only.",
  icon='A small round chamber with a ring of seats facing a glowing display of three linked planets. Gold, deep blue '
       'and white.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
HOW = ("tools\\rehome_check.py run on 2026-11-15 against the round-8 plan (HZ_R7_DIR = a scratch copy of content\\r7 "
       "whose TECH_PLAN_R7.tsv and weave\\columns.tsv are the round-8 files of 08:44)")
REHOME = [
    ('BUILDING_CHANCELLORS_OFFICE', 'building', 'TECH_PARLIAMENTS', CH,
     "The Chancellor's Office IS the chancery's head office (the chancellor heads the writing office of the "
     "technology); same era, one cost column later. " + HOW + ": VERDICT: SAFE-LATER (nothing stranded) (column 48 -> "
     "49; it still needs the King's Council and Monarchy or Feudal civics; iCost 368 stays)"),
    ('BUILDING_DIGITAL_VOTING', 'building', 'TECH_DIRECT_MERCHANDISING', EG,
     "Digital Voting is online voting, a subject of E-Government (Estonia's internet elections, 2005); same era. " + HOW +
     ": VERDICT: SAFE-EARLIER (column 93 -> 89; it still waits for Blockchain Authentication, column 90.5)"),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_STATESMAN', 'Li Si', 'Chancellor of Qin, c. 280-208 BC; helped unify laws, weights and measures and the written characters'),
    ('UNIT_GREAT_STATESMAN', 'Xiao He', 'first chancellor of the Han dynasty, 257-193 BC; added the Households Code to the Han laws'),
    ('UNIT_GREAT_STATESMAN', 'Hubert Walter', 'English chancellor, c. 1160-1205; began the Charter Rolls of the chancery in 1199'),
    ('UNIT_GREAT_STATESMAN', 'Nicodemo Tranchedini', 'Milanese envoy at Florence 1445-49 and 1453-68, called the first resident ambassador by some historians'),
    ('UNIT_GREAT_STATESMAN', 'Heinrich von Stephan', 'German postmaster-general, 1831-1897; founder of the General (Universal) Postal Union, 1874'),
    ('UNIT_MERCHANT', 'Rowland Hill', 'English postal reformer, 1795-1879; the uniform penny post and prepaid letters'),
    ('UNIT_SCIENTIST', 'William Farr', 'British statistician, 1807-1883; vital registration at the General Register Office from 1837'),
    ('UNIT_GREAT_STATESMAN', 'Ernest Satow', 'British diplomat, 1843-1929; wrote A Guide to Diplomatic Practice'),
    ('UNIT_GREAT_STATESMAN', 'Bruno Kreisky', 'Austrian foreign minister and chancellor, 1911-1990; refounded the Diplomatic Academy of Vienna in 1964'),
    ('UNIT_SCIENTIST', 'Elinor Ostrom', 'American political economist, 1933-2012; Governing the Commons (1990), Nobel Memorial Prize 2009'),
]

HINTS = [
    "The Diplomatic Academy of Vienna, the Seal's National Wonder, needs several Legations and Governor's Residences, "
    "and together with the Altar's capstone it opens the Concord's School of Interplanetary Envoys.",
    "The Palermo Stone raises gold in every city you own, and the Persepolis Fortification Archive makes every Post "
    "House earn gold: the Seal's record houses pay best when built early.",
]


# ====================================================================================== EMIT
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


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e['key'] == CAPSTONE and USE_TRADITION:
        # guide 4.3: exactly this block, immediately before MapCategoryTypes (schema order)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', TRADITION)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e['obsolete']:
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e['nuke']:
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


def plan_order():
    return sorted(PLAN_CD, key=lambda x: float(PLAN_CD[x]['x_new']))


def text_entries():
    out = []
    for t in plan_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CD[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CD if t not in TECHS] + [t for t in TECHS if t not in PLAN_CD]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    count = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CD (round 8 "Crescendo", thread "the Seal"): administration and statecraft - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder -->' % (count['REG'], count['WW'], count['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CD, 'Modules', 'Horizons', 'Horizons_CD_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CD_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in plan_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CD, 'techs_CD.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in plan_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CD[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CD, 'art_CD.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CD, 'rehome_CD.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CD, 'gp_names_CD.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CD, 'hints_CD.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-36s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
