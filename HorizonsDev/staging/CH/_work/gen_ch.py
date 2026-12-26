# -*- coding: ascii -*-
"""Generator for Horizons batch CH (round 8 "Crescendo"): the thread "the Shadow" - intelligence, policing, security.

    python gen_ch.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CH_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 2 National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CH_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CH.tsv, art_CH.tsv, rehome_CH.tsv, gp_names_CH.tsv, hints_CH.json
Edit here and re-run; never hand-edit the generated files. notes_CH.md is written by hand.

Switches (guide 3.4 and 4.3): USE_PREPAREDNESS puts the Preparedness sources (batch YP's property) on six buildings;
USE_TRADITION puts the tradition promotion (batch NT) on the capstone. Both go off if their batch is not installed.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CH))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

USE_PREPAREDNESS = True
USE_TRADITION = True

EARTH = ['MAPCATEGORY_EARTH']
# the seven space categories, as round 7's space buildings list them (TW, TJ, TM)
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
         'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
PREP = 'PROPERTY_HZ_PREPAREDNESS'
WARDEN = 'SPECIALIST_HZ_WARDEN'
CAPSTONE = 'HZ_CAPSTONE_SHADOW'
TRADITION = 'PROMOTION_HZ_TRADITION_SHADOW'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CH' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CH = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CH[tech]['cost_col'])] * MULT[kind]


def bcost(e):
    """A building's cost: at its own technology's column, or at the later column of its AND technology (cost_col)."""
    col = max(int(PLAN_CH[e['tech']]['cost_col']), e.get('cost_col', 0))
    return COST_BASE[col] * MULT[e['kind']]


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


def ucxp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


SP, CA, MP, SS, SI, SDA, PQC = ('TECH_HZ_SPYCRAFT', 'TECH_HZ_CRYPTANALYSIS', 'TECH_HZ_MODERN_POLICING',
                                'TECH_HZ_SECRET_SERVICES', 'TECH_HZ_SIGNALS_INTELLIGENCE',
                                'TECH_HZ_SPACE_DOMAIN_AWARENESS', 'TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY')
POLICE = ['BUILDING_POLICE_STATION', 'BUILDING_POLICE_PRECINCT', 'BUILDING_SHERIFFS_OFFICE']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[SP] = (
    'ADVISOR_MILITARY', 'FLAVOR_ESPIONAGE:7;FLAVOR_MILITARY:3;FLAVOR_GOLD:2', '',
    'Sun Tzu, The Art of War, chapter XIII "The Use of Spies", verse 4, trans. Lionel Giles (1910), Project Gutenberg '
    'ebook 132',
    "Every early state that went to war or gathered taxes learned to pay for secret knowledge. Before the battle of "
    "Kadesh in Syria, in about 1274 BC, two Shasu nomads told Ramesses II that the Hittite king was far away in the "
    "land of Aleppo; it was a story the Hittites had planted, and only two Hittite prisoners, brought in and questioned, "
    "revealed that the whole enemy army stood close at hand. In China the Art of War, ascribed to Sun Tzu, gives its "
    "last chapter to the use of spies and sorts them into five kinds. In India the Arthashastra describes a royal "
    "secret service of agents in the guise of ascetics, merchants, householders and mendicants, who tested the "
    "integrity of the king's own officials as well as watching his enemies. Envoys doubled as observers at foreign courts, and "
    "the informers of a ruler were the first police. Spycraft grew out of Siege Warfare and the courts of "
    "Monarchy, and its watch over officials helped make Civil Service possible.",
    '"Thus, what enables the wise sovereign and the good general to strike and conquer, and achieve things beyond the '
    'reach of ordinary men, is foreknowledge." - Sun Tzu',
    "Spycraft opens the Informers' Office, which trims the cost of a city's government and gathers espionage, and the "
    "Arthashastra, a wonder of statecraft; it leads to Civil Service.",
    'A half-drawn dark curtain with a single watchful eye peering through the gap, a small bronze oil lamp glowing '
    'below it. Deep indigo, bronze and a touch of gold.')
TECHS[CA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_ESPIONAGE:6;FLAVOR_SCIENCE:4', '',
    'Edgar Allan Poe, "A Few Words on Secret Writing", Graham\'s Magazine 19 (July 1841), pp. 33-38 (text: Edgar Allan '
    'Poe Society of Baltimore, eapoe.org/WORKS/essays/fwsw0741.htm)',
    "Cryptanalysis is the art of reading a cipher without its key. Its oldest known description is a treatise by the "
    "Arab philosopher al-Kindi, who worked in Baghdad in the ninth century: since every language uses some letters far "
    "more often than others, one counts the letters of the secret text and matches them, in order of frequency, "
    "against the letters of ordinary writing. Later scholars of the Arab world, among them Ibn ad-Durayhim in the "
    "fourteenth century, refined the method. Europe learned it again in the Italian courts of the Renaissance, where "
    "rival princes read one another's letters: Cicco Simonetta, chancellor of the Sforza dukes of Milan, wrote rules "
    "for breaking ciphers in 1474, and from 1506 Giovanni Soro served Venice as its secretary for ciphers. Cipher "
    "makers answered with longer keys and several alphabets, and the contest between makers and breakers never ended. "
    "Built on Algebra and on Cryptography, the reading of other states' letters became a normal part of diplomacy and "
    "helped bring about Resident Embassies.",
    '"Yet it may be roundly asserted that human ingenuity cannot concoct a cipher which human ingenuity cannot '
    'resolve." - Edgar Allan Poe',
    "Cryptanalysis brings the Cipher Secretariat, which adds research and espionage from intercepted letters, and lets "
    "you found a Black Chamber; it leads on to Resident Embassies.",
    'A parchment sheet covered in strange cipher symbols, with a column of tally marks beside it counting the letters '
    'and a quill laid across. Parchment cream, iron-gall brown and red ink.')
TECHS[MP] = (
    'ADVISOR_MILITARY', 'FLAVOR_ESPIONAGE:6;FLAVOR_GROWTH:3;FLAVOR_GOLD:2', '',
    'Richard Mayne, the "Primary Objects" of the Metropolitan Police, 1829, printed in Police Orders and later the '
    'Instruction Book (text: The Peel Web, historyhome.co.uk/peel/laworder/9points.htm)',
    "Modern policing means salaried officers in uniform who patrol to prevent crime instead of waiting to be called "
    "after it. Paris led the way: in 1667 Louis XIV created the office of lieutenant general of police, first held by "
    "Gabriel Nicolas de La Reynie. The merchants of London paid for a Marine Police on the Thames in 1798, Glasgow "
    "obtained its police act in 1800, and in 1829 Robert Peel's Metropolitan Police Act sent the first constables of "
    "the Metropolitan Police onto the streets of London; New York followed in 1845. The new forces kept records, and "
    "records made a science: in 1883 the Paris Prefecture of Police adopted Alphonse Bertillon's system of body "
    "measurements for identifying arrested people, and from 1928 radio put the patrol car within reach of "
    "the station. The new forces were created by acts of parliaments and city councils and answered to them, so "
    "modern policing grew up beside Representative Democracy; their records and detective offices led on to "
    "Criminology.",
    '"The primary object of an efficient police is the prevention of crime: the next that of detection and punishment '
    'of offenders if crime is committed." - Richard Mayne',
    "Modern Policing brings the Thames Marine Police Office for a port city and, once you also know Radio, the Police "
    "Radio Room, which lowers crime and readies a city for emergencies; it leads to Criminology.",
    'A tall dark-blue Victorian police helmet with a silver star badge on its front. Navy blue, silver and a little '
    'black.')
TECHS[SS] = (
    'ADVISOR_MILITARY', 'FLAVOR_ESPIONAGE:8;FLAVOR_MILITARY:3', '',
    'George Washington to Colonel Elias Dayton, 26 July 1777 (Founders Online, Washington Papers 03-10-02-0415; '
    'wording as reproduced by the CIA, Intelligence in the War of Independence)',
    "For most of history spies were hired for a single war and dismissed after it. In the nineteenth century states "
    "began to keep permanent intelligence services. Austria founded its military Evidenzbureau in 1850, France the "
    "Deuxieme Bureau of its general staff in 1871, and Russia in 1881 the Okhrana, a secret political police formed "
    "after the assassination of Alexander II, whose foreign bureau in Paris watched exiled revolutionaries. Britain "
    "created its Secret Service Bureau in 1909; its home and foreign sections grew into the services later known as "
    "MI5 and MI6. In the Second World War the secret services took to action as well as watching: the British Special "
    "Operations Executive, formed in July 1940, and the American Office of Strategic Services, formed in 1942, sent "
    "agents, radios and weapons to the resistance movements of occupied Europe and Asia. Secret services grew out of "
    "Foreign Policy, and their training of irregular fighters led to Guerrilla Warfare.",
    '"For upon Secrecy, Success depends in Most Enterprizes of the kind, and for want of it, they are generally '
    'defeated..." - George Washington',
    "Secret Services brings the Special Branch Office against unrest and enemy agents, and the Secret Service Bureau, "
    "the National Wonder that crowns the Shadow; it leads to Guerrilla Warfare.",
    'A closed manila dossier sealed with a blob of red wax, a small black key lying across it. Manila brown, wax red '
    'and black.')
TECHS[SI] = (
    'ADVISOR_MILITARY', 'FLAVOR_ESPIONAGE:7;FLAVOR_SCIENCE:3;FLAVOR_MILITARY:3', '',
    'Arthur Zimmermann, telegram to the German minister in Mexico, January 1917, as decoded (National Archives, '
    'Milestone Documents "Zimmermann Telegram", RG 59, 862.20212/69)',
    "Radio carried orders faster than any courier, but anyone with a receiver could hear them. In the First World War "
    "the British Admiralty gathered German naval and diplomatic messages in Room 40, from 1915 located German ships by "
    "a chain of direction-finding stations, and in January 1917 read the Zimmermann telegram, in which Germany offered "
    "Mexico an alliance against the United States; its publication helped bring the Americans into the war. Between "
    "the wars the Polish Cipher Bureau set young mathematicians against the German Enigma machine, and late in 1932 "
    "Marian Rejewski worked out the wiring of its rotors. The mass of intercepted traffic soon outran human hands: the "
    "Poles built machines called bombas in 1938, and from 1940 the British bombes of Bletchley Park searched the "
    "settings of Enigma mechanically. Signals intelligence grew from Radio and from the mass armies of the Atomic "
    "Lifestyle, and the need to read so much traffic led directly to Decryption Machines.",
    '"We intend to begin on the first of February unrestricted submarine warfare." - Arthur Zimmermann, as decoded in '
    'Room 40',
    "Signals Intelligence brings the Direction-Finding Station and Room 40, the wonder of the code-breakers; it leads "
    "to Decryption Machines.",
    'A pair of old black headphones hanging over a round radio dial, with jagged radio waves crossing the picture. '
    'Black, brass and signal green.')
TECHS[SDA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_ESPIONAGE:4;FLAVOR_MILITARY:2', '',
    'Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space (the Outer '
    'Space Treaty), 1967, Article VIII, first sentence, shortened (text read on Wikisource "Outer Space Treaty of '
    '1967"). Reviewer r8-rev-threads-3: the Kessler and Cour-Palais abstract is also the quotation of batch DF '
    '(Orbital Debris Remediation), whose subject it is',
    "Space domain awareness is the work of knowing where everything in orbit is, where it is going and to whom it "
    "belongs. It began with the first satellites: in 1957 the United States set up Project Space Track to catalogue "
    "them, and from 1961 a radar fence across the southern United States caught every object that crossed it. The "
    "catalogue grew from a handful of entries to tens of thousands of objects, most of them dead satellites, spent "
    "rocket stages and fragments. In 1978 Donald Kessler and Burton Cour-Palais warned that collisions could breed "
    "debris faster than it falls back to Earth. On 10 February 2009 the working satellite Iridium 33 and the dead "
    "Kosmos 2251 collided over Siberia at about 11.7 kilometres a second and scattered more than two thousand "
    "catalogued fragments. Today warnings of close approaches are shared with every operator, and satellites are "
    "steered out of harm's way. The watch grew out of Missile Defense and Satellite Navigation, and Commercial "
    "Spaceflight depends on it.",
    '"A State Party to the Treaty on whose registry an object launched into outer space is carried shall retain '
    'jurisdiction and control over such object..." - Outer Space Treaty, 1967',
    "Space Domain Awareness brings the Space Surveillance Radar, the Habitat Approach Watch for space cities and the "
    "Space Fence; it leads to Commercial Spaceflight.",
    'A radar dish tilted up toward a dark sky crossed by curved orbit lines dotted with tiny satellites and fragments. '
    'Steel grey, deep blue and white.')
TECHS[PQC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_ESPIONAGE:5', '',
    'Peter W. Shor, "Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum '
    'Computer", abstract (arXiv quant-ph/9508027; expanded version of the paper at the 35th Annual Symposium on '
    'Foundations of Computer Science, Santa Fe, November 1994)',
    "Most of the secrets of the digital age are protected by public-key ciphers whose safety rests on problems such as "
    "factoring very large numbers. In 1994 the mathematician Peter Shor showed that a large enough quantum computer "
    "could solve those problems quickly. No such machine yet existed, but messages recorded today could be read once "
    "one did, so cryptographers set out to find ciphers that resist both ordinary and quantum attack, built mostly on "
    "hard problems about lattices, codes and hash functions. In 2016 the United States National Institute of Standards "
    "and Technology opened a public competition; it assessed 82 algorithms from 25 countries and in August 2024 "
    "published the first three standards. The real work is migration: every bank, network and state must move its "
    "keys and signatures to the new schemes before quantum computers grow large. It builds on Advanced Computers and "
    "on Cybersocial Integration, and law executed by machines, Binary Legislation, needs its keys.",
    '"This paper considers factoring integers and finding discrete logarithms... Efficient randomized algorithms are '
    'given for these two problems on a hypothetical quantum computer." - Peter Shor',
    "Post-Quantum Cryptography brings the Security Operations Center to your cities and the Quantum-Safe Control "
    "Network to your space colonies; it leads to Binary Legislation.",
    'A padlock built of glowing points joined in a regular lattice, the grid forming both its body and its shackle. '
    'Electric cyan on deep violet.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# crime = PROPERTY_CRIME per turn (negative); prep = Preparedness source (2 / 5 / 10, behind USE_PREPAREDNESS)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('crime', 0)
    k.setdefault('prep', 0)
    k.setdefault('tourism', 0)
    k.setdefault('gates', [])
    SPEC.append(k)


# ------------------------------------------------------------------ Spycraft (Classical, cost column 38)
B(key='HZ_INFORMERS_OFFICE', kind='REG', name="Informers' Office", tech=SP, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(-1, 0, 0, 4)), ('iMaintenanceModifier', -5), ('iEspionageDefense', 3)],
  crime=-5, flav=[('ESPIONAGE', 8), ('GOLD', 3)],
  summary='-1 gold, +4 espionage, -5 percent maintenance, +3 espionage defence, -5 crime',
  pedia="Ancient rulers could not see their own officials, so they paid others to watch them. The Arthashastra of "
        "India tells the king to keep a secret service that tests the integrity of his officials, with agents "
        "disguised as merchants, cooks, doctors and mendicants. The Roman emperors turned the frumentarii, soldiers "
        "who had first handled the army's grain and carried its messages, into informers based at the Castra "
        "Peregrina on the Caelian Hill in Rome; complaints of false arrests led to their abolition, and the agentes in "
        "rebus, imperial agents who inspected the public post and the provinces, took their place. Such offices were feared and often hated, for an informer could "
        "invent what he was paid to find, but they gave a distant government ears in every town and made theft from "
        "the treasury more dangerous.",
  strategy="Informers watch the officials and the markets: this city's government costs less to run, crime falls and "
           "espionage grows. Several are needed for the Secret Service Bureau.",
  icon='A cloaked figure half hidden behind a stone column, one hand cupped to his ear, a market stall in the '
       'background. Dark brown, ochre and grey.',
  splash=None)

B(key='HZ_ARTHASHASTRA', kind='WW', name='The Arthashastra', tech=SP, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_INFORMERS_OFFICE']))],
  eff=[('CommerceChanges', commerce(0, 0, 3, 4))] + culture_doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_COURTHOUSE', (1, 0, 0, 1))]))],
  gp=('UNIT_GREAT_SPY', 2), tourism=2, flav=[('ESPIONAGE', 6), ('GOLD', 5), ('CULTURE', 3)], nuke=True,
  summary='+3 culture (doubles), +4 espionage, every Courthouse +1 gold +1 espionage, Great Spy points; needs pop 5 '
          "and an Informers' Office",
  pedia="The Arthashastra, the science of wealth and power, is a Sanskrit handbook for kings in fifteen books. It names "
        "its author Kautilya, and Indian tradition made him the minister of Chandragupta Maurya around 300 BC, but "
        "most scholars today date the text as we have it to between the first and third centuries AD, built up in "
        "layers by several hands. It deals with taxes, mines, markets, law, war and diplomacy, and at length with "
        "spies: agents in the guise of ascetics, hermits, mendicants, cooks, merchants, doctors, astrologers and "
        "householders, women among them, trained to pass on reports in coded language, and a secret service that "
        "tested the integrity of the king's officials and watched hostile kingdoms. The text was lost from view "
        "until 1905, when R. Shamasastry, librarian of the Oriental Library at Mysore, identified a manuscript of it; "
        "his English translation appeared in 1915.",
  strategy="A handbook of statecraft for every court: lasting culture and espionage here, Great Spies, and every "
           "Courthouse in your realm earns more gold and espionage. It needs an Informers' Office.",
  icon='A bundle of long palm-leaf manuscript pages tied with a cord between two carved wooden boards. Palm gold, '
       'dark wood and saffron.',
  splash='A royal hall of ancient India with carved stone pillars: a minister in white robes reads aloud from a bundle '
         'of palm-leaf pages to a king on a cushioned seat, while at the edge of the hall men dressed as an ascetic, a '
         'merchant and a student wait in the shadows to give their reports. Warm sandstone, saffron, deep green and '
         'lamplight gold.')

# ------------------------------------------------------------------ Cryptanalysis (Medieval, cost column 49)
B(key='HZ_CIPHER_SECRETARIAT', kind='REG', name='Cipher Secretariat', tech=CA, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(['BONUS_PAPER'])),
         ('PrereqOrBuildings', blist(['BUILDING_COURTHOUSE', 'BUILDING_HZ_CIPHER_OFFICE']))],
  eff=[('CommerceChanges', commerce(-1, 2, 0, 4)), ('SpecialistCounts', specialists([('SPECIALIST_SPY', 1)])),
       ('iEspionageDefense', 5)],
  flav=[('ESPIONAGE', 7), ('SCIENCE', 3)],
  summary='-1 gold, +2 research, +4 espionage, 1 Spy slot, +5 espionage defence; needs Paper and a Courthouse or '
          'a Cipher Office',
  pedia="In the Italian states of the fifteenth and sixteenth centuries every chancery of note kept secretaries for "
        "ciphers, who put the state's own letters into code and tried to read those of its rivals. Cicco Simonetta, "
        "chancellor of the Sforza dukes of Milan, set down in 1474 a set of rules for solving ciphers without the key. "
        "Venice made the post an office of state: from 1506 Giovanni Soro was the secretary for ciphers of the Council "
        "of Ten, and his name stood so high that the papacy is said to have sent him its own ciphers to test. The "
        "secretaries counted letters, looked for common words and names, and trained young clerks to follow them. "
        "Their craft spread to the courts of France, Spain and England and lasted into the age of the telegraph.",
  strategy="Cipher clerks read what rivals write: this city gains research, espionage and a Spy slot and resists "
           "enemy spies. Several are needed for the Secret Service Bureau.",
  icon='A writing desk with an opened letter, a cipher wheel of letters and a pair of brass dividers resting on it. '
       'Parchment cream, brass and Venetian red.',
  splash=None)

B(key='HZ_BLACK_CHAMBER', kind='NW', name='Black Chamber', tech=CA, adv='ADVISOR_MILITARY',
  sizes=(1, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CIPHER_SECRETARIAT']))],
  eff=[('CommerceChanges', commerce(0, 0, 0, 6)), ('GlobalCommerceModifiers', commerce(0, 0, 0, 5)),
       ('SpecialistCounts', specialists([('SPECIALIST_SPY', 2)])), ('iEspionageDefense', 10)],
  gp=('UNIT_GREAT_SPY', 1), flav=[('ESPIONAGE', 10)], nuke=False,
  summary='+6 espionage, +5 percent espionage in every city, 2 Spy slots, +10 espionage defence, Great Spy points; '
          'needs pop 6 and a Cipher Secretariat',
  pedia="A black chamber, cabinet noir in French, was the secret office where a state opened, copied and resealed the "
        "letters that passed through its post. The kings of France used such men under Louis XIII and Louis XIV and "
        "gave them a separate office under Louis XV. The most celebrated was the Geheime Kabinettskanzlei of the "
        "Habsburgs in Vienna: each morning at seven the bags of letters for the foreign embassies arrived, clerks "
        "melted the seals, stenographers copied the contents, and the letters were sealed again and back at the post "
        "office within about three hours, while cipher experts went to work on the copies. Britain had its Secret "
        "Office and its decipherers, and from 1919 to 1929 the United States ran a code-breaking office nicknamed the "
        "Black Chamber. Most European black chambers closed in the middle of the nineteenth century.",
  strategy="Every letter of the realm passes through it: espionage rises in all your cities, this city gains Spy "
           "slots and Great Spies, and foreign spies find it harder. A National Wonder; it needs a Cipher Secretariat.",
  icon='A wax seal being lifted from a folded letter with a thin heated knife, a candle beside it. Black, wax red and '
       'candle yellow.',
  splash='A windowless room in an eighteenth-century palace lit by candles: clerks in powdered wigs bend over long '
         'tables, one softening a red wax seal over a flame, another copying a letter at speed, a third working at a '
         'grid of cipher letters, while a messenger waits at the door with a leather post bag. Deep shadow, candle '
         'gold, wax red and dark green panelling.')

# ------------------------------------------------------------------ Secret Services (Industrial, cost column 70)
B(key='HZ_SPECIAL_BRANCH_OFFICE', kind='REG', name='Special Branch Office', tech=SS, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 1), gates=[('PrereqOrBuildings', blist(POLICE))],
  eff=[('CommerceChanges', commerce(-3, 0, 0, 6)), ('iEspionageDefense', 10),
       ('UnitCombatFreeExperiences', ucxp([('UNITCOMBAT_LAW_ENFORCEMENT', 2)]))],
  crime=-15, flav=[('ESPIONAGE', 8), ('MILITARY', 2)],
  summary='-3 gold, +6 espionage, +10 espionage defence, +2 experience for law-enforcement units, -15 crime; needs a '
          'police building',
  pedia="In March 1883, after a series of dynamite attacks by Irish republican Fenians in Britain, the Metropolitan "
        "Police formed a small Special Irish Branch at Scotland Yard to watch them. Its work soon widened to "
        "anarchists, foreign revolutionaries and others thought to threaten the state, and within a few years it became simply "
        "the Special Branch. Its detectives protected visiting statesmen and other public figures, examined travellers "
        "at the ports and countered foreign subversion, and after 1909 they worked closely with the new Security "
        "Service. Police forces across the Empire set up special branches of their own. Its history shows both sides "
        "of political policing: it foiled real plots, and it also kept watch on lawful dissent, from trade unions to "
        "campaigners. In 2006 the London branch was merged into a new Counter Terrorism Command.",
  strategy="Political detectives lower this city's crime, raise espionage, guard against enemy agents and give new "
           "police units extra experience. It needs a police building.",
  icon='A plain-clothes detective in a bowler hat and dark overcoat seen from behind, a folded newspaper under his '
       'arm, under a gas lamp. Charcoal, gaslight yellow and brick red.',
  splash=None)

B(key=CAPSTONE, kind='NW', name='Secret Service Bureau', tech=SS, adv='ADVISOR_MILITARY',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_INFORMERS_OFFICE', 3), ('BUILDING_HZ_CIPHER_SECRETARIAT', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 0, 10)),
       # reviewer: +2s -> +1 (round 7's capstone rule, REVIEW_R7 finding 1: at most about +3 per city)
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_INFORMERS_OFFICE', (0, 0, 0, 1)),
                                               ('BUILDING_HZ_CIPHER_SECRETARIAT', (0, 1, 0, 1))])),
       ('UnitCombatFreeExperiences', ucxp([('UNITCOMBAT_SPY', 2)])), ('iEspionageDefense', 15)],
  gp=('UNIT_GREAT_SPY', 2), prep=10, flav=[('ESPIONAGE', 10), ('MILITARY', 2)], nuke=False, capstone=True,
  summary="capstone: every Informers' Office +1 espionage, every Cipher Secretariat +1 research +1 espionage; +10 "
          "espionage, +2 experience for spies, +15 espionage defence, Great Spy points, Preparedness (large), the "
          "Shadow tradition for units trained here; needs 3 Informers' Offices and 2 Cipher Secretariats",
  pedia="In 1909, amid fears of German spies and invasion, the Admiralty and the War Office agreed to set up a "
        "permanent Secret Service Bureau. It began work in October 1909 under two officers, Vernon Kell of the Army "
        "and Mansfield Cumming of the Navy. They soon divided the work: Kell took charge of counter-espionage at home, "
        "Cumming of intelligence abroad, signing his papers with a single letter C in green ink, a habit his "
        "successors kept. When war came in August 1914 the Home Secretary told Parliament that twenty-one spies or "
        "suspected spies had been arrested across the country. The two halves became the "
        "Security Service and the Secret Intelligence Service, better known as MI5 and MI6, the"
        "model of the paired home and foreign services that most modern states keep.",
  strategy="The Shadow's crown: every Informers' Office and Cipher Secretariat in your realm earns more, spies trained "
           "here start with experience and carry its tradition, and the city stands readier for any crisis. A "
           "National Wonder; it needs several Informers' Offices and Cipher Secretariats.",
  icon="A green fountain pen above a sheet of paper signed with a single bold letter C in green ink. Green ink, paper "
       "white and dark mahogany.",
  splash='An Edwardian office in London, 1909: a naval officer at a mahogany desk signs a paper with a single green '
         'letter while an army captain studies a wall map of the North Sea coast pinned with small flags; filing '
         'cabinets, a telephone and a window onto rainy rooftops. Dark wood, green ink, grey London light and brass.')

# ------------------------------------------------------------------ Modern Policing (Renaissance, cost column 60)
# Reviewer r8-rev-threads-3 (2026-11-15): Modern Policing moved to the Renaissance (column 60), before Radio (70) and
# the live police buildings (Sheriff's Office 62, Police Station 68). The radio room keeps Modern Policing as its
# PrereqTech and gets Radio as an AND technology (TechTypes), priced at Radio's column as the validator does.
B(key='HZ_POLICE_RADIO_ROOM', kind='REG', name='Police Radio Room', tech=MP, adv='ADVISOR_MILITARY',
  and_tech='TECH_RADIO', cost_col=70,
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_RADIOS'), ('PrereqOrBuildings', blist(POLICE))],
  eff=[('CommerceChanges', commerce(-2, 0, 0, 3)), ('iInvestigation', 15),
       ('SpecialistCounts', specialists([(WARDEN, 1)]))],
  crime=-20, prep=5, flav=[('ESPIONAGE', 5), ('GROWTH', 3)],
  summary='-2 gold, +3 espionage, +15 investigation, -20 crime, 1 Civil Warden slot, Preparedness (medium); needs '
          'Radio (AND technology), Radios and a police building',
  pedia="Before radio, an officer on patrol could be reached only by a runner, a whistle or a call box. Detroit's "
        "police experimented with receivers in their patrol cars through the 1920s, and on 7 April 1928 the "
        "department began regular one-way broadcasts to them, so that a car could be sent to a robbery while it was "
        "still under way. The cars could listen but not answer. In 1933 the police of Bayonne, New Jersey, began "
        "regular two-way radio with their patrol cars, and the radio room, where operators took the calls, followed "
        "the cars on a map and sent the nearest one, became the heart of the station. London joined the system to the "
        "telephone: from 30 June 1937 anyone could dial 999 and be put straight through to the police, the fire "
        "brigade or an ambulance.",
  strategy="Calls answered in minutes: crime falls, a Civil Warden slot opens and the city grows readier for "
           "emergencies. It needs the technology Radio as well, a police building and radios.",
  icon='A 1930s police radio set with a big round dial and a desk microphone, a small black patrol car silhouette '
       'beside it. Bakelite brown, chrome and police blue.',
  splash=None)

B(key='HZ_THAMES_MARINE_POLICE_OFFICE', kind='WW', name='Thames Marine Police Office', tech=MP, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 2),
  # reviewer: no police-building gate (every live police building now comes after Modern Policing); the bonus names
  # the port chain that is live from column 49 on (the Harbor obsoletes at Compass and turns into a Port, so a bonus
  # on BUILDING_HARBOR never paid)
  gates=[('iPrereqPopulation', 8), ('bWater', 1)],
  eff=[('CommerceChanges', commerce(0, 0, 2, 4))] + culture_doubling() +
      [('iTradeRouteModifier', 25),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_COMMERCIAL_PORT', (1,)), ('BUILDING_INTERNATIONAL_PORT', (1,)),
                                              ('BUILDING_OCEAN_ADMINISTRATION', (1,))]))],
  gp=('UNIT_GREAT_DETECTIVE', 2), crime=-30, tourism=2, flav=[('GOLD', 6), ('ESPIONAGE', 5)], nuke=True,
  summary='+25 percent trade route yield, +2 culture (doubles), +4 espionage, -30 crime, every Commercial Port, '
          'International Port and Ocean Administration +1 gold, Great Detective points; coastal, needs pop 8',
  pedia="By the 1790s the Pool of London, the crowded reach of the Thames below London Bridge, lost an estimated half "
        "a million pounds of cargo a year to theft. The merchants and planters of the West India trade, whose sugar, "
        "rum and coffee came from the slave plantations of the Caribbean, paid for a remedy proposed by the master "
        "mariner John Harriott and the magistrate Patrick Colquhoun. On 2 July 1798 the Marine Police Office opened "
        "at Wapping, with patrols in rowing boats on the river and guards on the quays; Colquhoun reported that it "
        "saved cargo worth 122,000 pounds in its first year. An act of 1800 made it a public force, the Thames River "
        "Police, and in 1839 it became the Thames Division of the Metropolitan Police. Its successor still works from "
        "Wapping High Street.",
  strategy="The first river police guard a port's trade: this city's trade routes earn more, crime falls, Great "
           "Detectives are born here and every port in your realm earns gold. It must be on the coast.",
  icon='A Georgian river police rowing boat with four oarsmen and an officer in a cocked hat, a lantern on its bow. '
       'River grey-green, navy blue and lantern yellow.',
  splash='The Thames at Wapping at dawn, 1798: a plain brick police office stands on the riverbank by its own stairs, '
         'a crowd of tall-masted merchant ships and barges fills the river behind, and a rowing galley of the marine '
         'police with lanterns and cutlasses pulls alongside a lighter while porters on the quay stop to watch. Misty '
         'pink light, brick red, river grey and navy blue.')

# ------------------------------------------------------------------ Signals Intelligence (Atomic, cost column 72)
B(key='HZ_DIRECTION_FINDING_STATION', kind='REG', name='Direction-Finding Station', tech=SI, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_LOCAL_RADIO_STATION', 'BUILDING_RADAR_STATION']))],
  eff=[('CommerceChanges', commerce(-2, 0, 0, 5)), ('iEspionageDefense', 5),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  flav=[('ESPIONAGE', 6), ('MILITARY', 3)],
  summary='-2 gold, +5 espionage, +5 espionage defence, +2 experience for ships built here; needs power and a Local '
          'Radio Station or a Radar Station',
  pedia="A radio set gives away its position whenever it transmits. A direction finder measures the bearing from which "
        "a signal comes, and two or more stations far apart can plot where their bearings cross. In 1907 Ettore "
        "Bellini and Alessandro Tosi introduced a direction finder with fixed aerials. From 1915 the British Admiralty "
        "built a chain of stations at Lowestoft, York, Flamborough Head and other places, and their bearings told Room "
        "40 when German warships and submarines put to sea. In the Second World War high-frequency direction finding, "
        "called huff-duff, drew each bearing almost at once on a cathode-ray screen, so that even a short U-boat signal "
        "could be fixed. Sets ashore and on convoy escorts have been credited with a share in about a quarter of all "
        "U-boats sunk in the war.",
  strategy="Listening for the enemy's transmitters adds espionage, guards against enemy spies and gives ships built "
           "here extra experience. It needs power and a radio or radar station.",
  icon='A rotating loop aerial on a mast above a small wooden hut, a compass rose drawn faintly behind it. Weathered '
       'wood, steel grey and compass red.',
  splash=None)

B(key='HZ_ROOM_40', kind='WW', name='Room 40', tech=SI, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_DIRECTION_FINDING_STATION', 'BUILDING_INTELLIGENCE_AGENCY']))],
  eff=[('CommerceChanges', commerce(0, 4, 0, 10)), ('CommerceModifiers', commerce(0, 0, 0, 25)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_DIRECTION_FINDING_STATION', (0, 0, 0, 3))])),
       ('iEspionageDefense', 10)],
  gp=('UNIT_GREAT_SPY', 2), tourism=2, flav=[('ESPIONAGE', 10), ('SCIENCE', 3)], nuke=True,
  summary='+4 research, +10 espionage, +25 percent espionage, +10 espionage defence, every Direction-Finding Station +3 '
          'espionage, Great Spy points; needs pop 8 and a Direction-Finding Station or an Intelligence Agency',
  pedia="Room 40 was the code-breaking office of the British Admiralty in the First World War, named after the room it "
        "took over in the Admiralty's Old Building in Whitehall in November 1914. Alfred Ewing, the Director of Naval "
        "Education, had set it up the month before and staffed it with naval officers, linguists and scholars. Its "
        "first keys came by luck: a German naval codebook recovered by the Russians from the cruiser Magdeburg, "
        "wrecked off the Estonian coast in August 1914, and two others taken from a merchant ship and dredged from the "
        "North Sea. Reading the German navy's signals, it warned the Grand Fleet of the sorties that led to the battles "
        "of Dogger Bank and Jutland. In 1917 Nigel de Grey and William Montgomery broke the Zimmermann telegram. In "
        "1919 Room 40 merged with the army's code-breakers into the Government Code and Cypher School.",
  strategy="The code-breakers' wonder: espionage and research here, Great Spies, and every Direction-Finding Station "
           "you own earns more espionage. It needs a Direction-Finding Station or an Intelligence Agency.",
  icon='A heavy wooden office door with the number 40 painted on its frosted glass panel. Dark oak, frosted white and '
       'brass.',
  splash='A crowded Admiralty office in 1917: naval officers and civilian scholars in tweed sit at long tables heaped '
         'with intercepted telegrams and open codebooks, pneumatic tubes on the wall deliver new messages, one man '
         'holds up a decoded sheet in triumph, and through the tall window lies grey Whitehall. Navy blue, paper '
         'white, tweed brown and lamp yellow.')

# ------------------------------------------------------------------ Space Domain Awareness (Information, cost column 91)
B(key='HZ_SPACE_SURVEILLANCE_RADAR', kind='REG', name='Space Surveillance Radar', tech=SDA, adv='ADVISOR_SCIENCE',
  sizes=(2, 1, 2, 2), gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_RADAR_STATION']))],
  eff=[('CommerceChanges', commerce(0, 4, 0, 4)), ('iEspionageDefense', 5)],
  prep=2, flav=[('SCIENCE', 5), ('ESPIONAGE', 4)],
  summary='+4 research, +4 espionage, +5 espionage defence, Preparedness (small); needs power and a Radar Station',
  pedia="Telescopes can follow satellites only on clear, dark nights; radar works at any hour. The great example is "
        "the AN/FPS-85 at Eglin in Florida, begun in 1962 and in service from 1969, after a fire had destroyed its "
        "first transmitter building in 1965. It was the first large phased-array radar: its beam is steered "
        "electronically across a sloping face of thousands of small antennas instead of by turning a dish, so it can "
        "follow about two hundred objects at once, and it can see an object the size of a basketball tens of "
        "thousands of kilometres away. Its observations feed the catalogue of everything in orbit, from which the "
        "warnings of close approaches and the forecasts of falling debris are made.",
  strategy="Watching the orbits adds research and espionage, guards against enemy spies and gives the city a little "
           "warning of falling debris. It needs power and a Radar Station.",
  icon='A huge slanted concrete radar face covered in a grid of small antennas, a beam drawn up toward a single dot in '
       'the sky. Concrete grey, antenna white and sky blue.',
  splash=None)

B(key='HZ_HABITAT_APPROACH_WATCH', kind='REG', name='Habitat Approach Watch', tech=SDA, adv='ADVISOR_MILITARY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(0, 0, 0, 4)), ('iDefense', 10), ('iEspionageDefense', 8)],
  prep=2, flav=[('ESPIONAGE', 5), ('MILITARY', 3)],
  summary='space: +4 espionage, +10 defence, +8 espionage defence, Preparedness (small)',
  pedia="A habitat lives inside its hull, and anything that reaches it unannounced is a danger: a freighter with a "
        "failing engine, a smuggler, a drifting fragment, a hostile craft. An approach watch tracks every object "
        "within a few thousand kilometres, checks each craft against its flight plan and its signals, and hands the "
        "docking controllers only traffic it has identified. It extends to a single city in space what the space "
        "surveillance networks of Earth already do for the whole planet: cataloguing the objects in orbit and warning "
        "of close approaches.",
  strategy="Space cities know who is coming: defence, espionage and protection against enemy spies, and a little more "
           "readiness for emergencies.",
  icon='A ring-shaped space habitat seen edge-on with a dotted approach corridor leading to it and a bright tracking '
       'bracket around a small incoming craft. Black, white and amber.',
  splash=None)

B(key='HZ_SPACE_FENCE', kind='WW', name='Space Fence', tech=SDA, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 12), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_SPACE_SURVEILLANCE_RADAR']))],
  eff=[('CommerceChanges', commerce(0, 12, 0, 12)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SPACE_SURVEILLANCE_RADAR', (0, 2, 0, 2)),
                                               ('BUILDING_HZ_HABITAT_APPROACH_WATCH', (0, 0, 0, 3)),
                                               ('BUILDING_FB8_DEBRIS_SENTINEL', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), tourism=2, flav=[('SCIENCE', 6), ('ESPIONAGE', 5)], nuke=True,
  summary='+12 research, +12 espionage, every Space Surveillance Radar +2 research +2 espionage, every Habitat '
          'Approach Watch +3 espionage, every Orbital Debris Sentinel Net +2 research, Great Scientist points; needs '
          'pop 12, power and a Space Surveillance Radar',
  pedia="The first Space Fence was built for the United States Navy from 1958: a line of radio transmitters and "
        "receivers across the southern United States that cast a thin fan of radio energy into space, so that every "
        "satellite crossing it reflected a signal. Directed from Dahlgren in Virginia, it became an operational "
        "command in 1961, passed to the Air Force in 2004 and was switched off in 2013. Its successor, also called "
        "the Space Fence, stands on Kwajalein Atoll in the Marshall Islands. It uses a shorter-wavelength S-band radar "
        "that can detect much smaller satellites and debris, and it was declared operational on 28 March 2020. Each "
        "fence in its time has been one of the main sources of the catalogue of objects in orbit.",
  strategy="A radar fence across the sky: research and espionage here, Great Scientists, and every Space Surveillance "
           "Radar, Habitat Approach Watch and Orbital Debris Sentinel Net you own works better. It needs a Space "
           "Surveillance Radar.",
  icon='A long low wall of radar panels on a tropical atoll with a fan of faint beams rising from it into a starry '
       'sky. White, palm green and night blue.',
  splash='Kwajalein Atoll at dusk: a long, low white radar building with its flat antenna faces stands among palm '
         'trees beside a turquoise lagoon, and above it a fan of pale beams sweeps into a darkening sky where the '
         'streaks of satellites and tiny points of debris cross. Turquoise, white, palm green and violet dusk.')

# ------------------------------------------------------------------ Post-Quantum Cryptography (Nanotech, cost column 109)
B(key='HZ_SECURITY_OPERATIONS_CENTER', kind='REG', name='Security Operations Center', tech=PQC, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_COMPUTER_SECURITY_OFFICE']))],
  eff=[('CommerceChanges', commerce(-5, 0, 0, 8)), ('iEspionageDefense', 15),
       ('SpecialistCounts', specialists([(WARDEN, 1)]))],
  crime=-20, prep=5, flav=[('ESPIONAGE', 6), ('MILITARY', 2)],
  summary='-5 gold, +8 espionage, +15 espionage defence, -20 crime, 1 Civil Warden slot, Preparedness (medium); '
          'needs power and a Computer Security Office',
  pedia="On 3 November 1988 a self-copying program spread across the young Internet and slowed thousands of "
        "computers to a halt. The Morris worm, named after the graduate student who wrote it, led the United States "
        "government to set up the first computer emergency response team at Carnegie Mellon University that year, a "
        "desk that gathered warnings and coordinated the response to attacks. Such teams multiplied, and in banks, "
        "ministries, hospitals and power companies they grew into security operations centers: rooms of analysts who "
        "watch an organization's networks day and night, sort the alarms of their monitoring systems, hunt for "
        "intruders and lead the response when something breaks in. Their newest task is the move to quantum-safe "
        "cryptography: finding every place where old keys and ciphers are still in use and replacing them.",
  strategy="Watching the networks day and night lowers crime, keeps out enemy spies, opens a Civil Warden slot and "
           "makes the city readier for any crisis. It needs power and a Computer Security Office.",
  icon='A dark control room wall of glowing screens showing a world map and alert graphs, one red alert blinking. '
       'Dark navy, screen cyan and alarm red.',
  splash=None)

B(key='HZ_QUANTUM_SAFE_CONTROL_NETWORK', kind='REG', name='Quantum-Safe Control Network', tech=PQC,
  adv='ADVISOR_MILITARY', cats=SPACE, sizes=(1, 1, 1, 1),
  eff=[('YieldModifiers', yields(0, 5)), ('iEspionageDefense', 10)],
  crime=-10, prep=5, flav=[('PRODUCTION', 4), ('ESPIONAGE', 4)],
  summary='space: +5 percent production, +10 espionage defence, -10 crime, Preparedness (medium)',
  pedia="Everything in a space habitat, from airlocks and pumps to mirrors and reactors, obeys commands sent over its "
        "networks, and a forged command could kill as surely as a hole in the hull. A quantum-safe control network "
        "signs and encrypts every command with post-quantum algorithms of the kinds standardized on Earth from 2024, "
        "so that no attacker with a quantum computer can pose as the operators. Keys are changed on a fixed "
        "schedule, critical systems demand two independent signatures, and the habitat can fall back on manual "
        "control whenever the network is in doubt.",
  strategy="Signed commands keep a space city safe and running: more production, protection against enemy spies and "
           "readiness for emergencies.",
  icon='A glowing lattice padlock set over a schematic of a space habitat ring, thin signed command lines running to '
       'its airlocks. Cyan, violet and white.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# tools\rehome_check.py does not know round-8 technologies (it answers "cannot be answered" for every TECH_HZ_* of
# the round-8 plan), so each verdict below was made by hand with _work\deps.py (every live and staged XML entry and
# every Assets\Python file that names the Type) against the frozen cost columns (content\r7\cost_columns.tsv, plan).
REHOME = [
    ('BUILDING_SPY_HIDEOUT', 'building', 'TECH_MONARCHY', SP,
     'A hideout for the ruler\'s spies is the subject of Spycraft. VERDICT (by hand, deps.py): SAFE-LATER (nothing '
     'stranded) (column 31 -> 38; its only dependant is the Spy Safe House, PrereqInCityBuildings, Political Philosophy '
     'col 52; otherwise named only by trait production modifiers; no Python)'),
    ('BUILDING_SPYMASTERS_OFFICE', 'building', 'TECH_PARLIAMENTS', SP,
     'The spymaster\'s office is the subject of Spycraft. VERDICT (by hand, deps.py): SAFE-EARLIER (column 48 -> 38; '
     'no dependants except trait production modifiers; no Python; in practice it still waits for its King\'s Council, '
     'Parliaments col 48)'),
    ('BUILDING_INTELLIGENCE_AGENCY', 'building', 'TECH_ENCRYPTION_MACHINES', SS,
     'A permanent state intelligence agency is the subject of Secret Services. VERDICT (by hand, deps.py): SAFE-EARLIER '
     '(column 73 -> 70; dependants Cryptology Center col 74, Digital Embassy 87, Signals Intelligence Receivers 89-90, '
     'AI Surveillance 105, Special Agent unit 75, MD units 89/101, an event trigger, civics and traits - all later or '
     'without technology; no Python)'),
    ('BUILDING_SECURITY_BUREAU', 'building', 'TECH_PSYCHOLOGY', SS,
     'A domestic security service is the subject of Secret Services. VERDICT (by hand, deps.py): SAFE-LATER (nothing '
     'stranded) (column 69 -> 70, within one column; its dependant Homeland Security Agency, PrereqAmountBuildings x3, '
     'Fascism col 73; otherwise civics and traits; no Python)'),
    ('BUILDING_FB8_DEBRIS_SENTINEL', 'building', 'TECH_SMART_DUST', SDA,
     'Tracking orbital debris is the subject of Space Domain Awareness. VERDICT (by hand, deps.py): SAFE-EARLIER '
     '(column 113 -> 91; cislunar only, so in practice it waits for a cislunar city; named only by batch VB\'s '
     'CIVIC_HZ_DEBRIS_MITIGATION production modifier; no Python; a FutureBuildings-module building, not a Horizons one)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_SPY', 'Cicco Simonetta', 'Milanese chancellor of the Sforza, 1410-1480; wrote rules for solving ciphers without the key (1474)'),
    ('UNIT_GREAT_SPY', 'Giovanni Soro', 'cipher secretary of the Venetian Council of Ten from 1506, died 1544'),
    ('UNIT_GREAT_SPY', 'Thomas Phelippes', 'English decipherer, about 1556-1625; deciphered the Babington Plot letters for Walsingham (1586)'),
    ('UNIT_GREAT_SPY', 'Antoine Rossignol', 'French cryptanalyst, 1600-1682; read Huguenot ciphers for Richelieu, served Louis XIII and XIV'),
    ('UNIT_GREAT_SPY', 'Mansfield Cumming', 'first chief of the foreign section of the Secret Service Bureau, 1859-1923; signed "C" in green ink'),
    ('UNIT_GREAT_SPY', 'Vernon Kell', 'founder of the home section of the Secret Service Bureau (MI5), 1873-1942'),
    ('UNIT_GREAT_SPY', 'Nigel de Grey', 'Room 40 code-breaker, 1886-1951; with William Montgomery broke the Zimmermann telegram (1917)'),
    ('UNIT_GREAT_SPY', 'Marian Rejewski', 'Polish mathematician, 1905-1980; reconstructed the Enigma wiring (December 1932)'),
    ('UNIT_GREAT_DETECTIVE', 'Gabriel Nicolas de La Reynie', 'first lieutenant general of police of Paris (1667), 1625-1709'),
    ('UNIT_GREAT_DETECTIVE', 'Patrick Colquhoun', 'Scottish magistrate, 1745-1820; co-founder of the Thames Marine Police (1798)'),
    ('UNIT_GREAT_DETECTIVE', 'Richard Mayne', 'first joint commissioner of the Metropolitan Police, 1796-1868; wrote its 1829 instructions'),
    ('UNIT_SCIENTIST', 'Ibn ad-Durayhim', 'Arab scholar of cryptanalysis of the fourteenth century'),
]

HINTS = [
    "The Secret Service Bureau, the Shadow's crown, needs Informers' Offices and Cipher Secretariats across your "
    "realm; both stay useful for the whole game, and the Bureau makes every one of them earn more.",
    "The Police Radio Room and the Security Operations Center each open a Civil Warden slot and raise Preparedness, "
    "and the Space Fence makes every Space Surveillance Radar and Habitat Approach Watch you own more useful.",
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
    # FreePromoTypes immediately before MapCategoryTypes (guide 4.3; C2C_CIV4BuildingsSchema.xml 1024-1025)
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    if e.get('and_tech'):
        L.append(('TechTypes', [('PrereqTech', e['and_tech'])]))
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', bcost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    pl = []
    if e['crime']:
        pl.append(('PROPERTY_CRIME', e['crime']))
    if e['tourism']:
        pl.append(('PROPERTY_TOURISM', e['tourism']))
    if e['prep'] and USE_PREPAREDNESS:
        pl.append((PREP, e['prep']))
    if pl:
        L.append(('PropertyManipulators', props(pl)))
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
    return sorted(PLAN_CH, key=lambda x: float(PLAN_CH[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CH[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CH if t not in TECHS] + [t for t in TECHS if t not in PLAN_CH]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CH (round 8 "Crescendo", thread "the Shadow"): intelligence, policing and '
           'security - %d ordinary buildings, %d World Wonders, %d National Wonders -->' % (n['REG'], n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CH, 'Modules', 'Horizons', 'Horizons_CH_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CH_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CH, 'techs_CH.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CH[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CH, 'art_CH.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CH, 'rehome_CH.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CH, 'gp_names_CH.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CH, 'hints_CH.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints; '
          'USE_PREPAREDNESS=%s USE_TRADITION=%s'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS), USE_PREPAREDNESS, USE_TRADITION))
    for e in SPEC:
        print('  %-3s %-34s %-34s %6d  %s' % (e['kind'], e['key'], e['tech'], bcost(e), e['summary']))


if __name__ == '__main__':
    main()
