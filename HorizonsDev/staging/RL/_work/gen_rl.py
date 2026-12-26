# -*- coding: ascii -*-
"""Generator for Horizons batch RL (round 11 "Grandeur"): the thread "the Tongue" - language itself.

    python gen_rl.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules/Horizons/Horizons_RL_CIV4BuildingInfos.xml        9 ordinary buildings, 4 World Wonders, 1 capstone NW
  Modules/Horizons/Horizons_RL_CIV4UnitInfos.xml            2 units (deep copies of live units + edit lists)
  Modules/Horizons/Horizons_RL_CIV4ArtDefines_Unit.xml      their art defines (live models, own buttons)
  Modules/Horizons/zDepend_Horizons_RL_CIV4UnitInfos.xml    upgrade edges from live units INTO the new recon unit
  XML/GameText/Modules/Horizons/Horizons_RL_CIV4GameText.xml   buildings, units + the four texts of the 8 technologies
  techs_RL.tsv, art_RL.tsv, rehome_RL.tsv, gp_names_RL.tsv, hints_RL.json, _work/units_RL.tsv
Edit here and re-run; never hand-edit the generated files. notes_RL.md is written by hand.
Patterns: round 8 thread CL (gen_cl.py) for buildings / texts, round 8 unit batch MC (gen_mc.py) for units.

Prices (ROUND11_GUIDE 4.2): read at EVERY run from content/r11/TECH_PLAN_R11.tsv (rows thread RL, round 11: cost_col).
While a technology is not in the plan, its cost_col is PROVISIONAL = the median cost_col of the live technologies of
its draft era (content/r7/cost_columns.tsv over the installed game), and one line "PROVISIONAL: <type>" is printed.
Buildings: house rule x1 / x2 / x6 of the column base (tools/hz_refs_r11_installed.json cost_base = rule_REG of
content/r8/cost_levels_r8.tsv). Units: the median unit cost of the cost column (cost_levels_r8.tsv median_unit).
"""
import copy, io, json, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RL = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RL))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 5)
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'RL'
TRADITION = 'PROMOTION_HZ_TRADITION_TONGUE'   # the capstone's free promotion; batch NA writes it


def tradition_defined():
    """USE_TRADITION switches itself on as soon as the promotion exists: in the installed game (validator base) or in a
    staged NA promotion file. Until then the FreePromoTypes block is left out (the validator refuses an unknown Type)."""
    if TRADITION in set(R.get('types', [])):
        return True
    na = os.path.join(HZ, 'staging', 'NA', 'Modules', 'Horizons')
    if os.path.isdir(na):
        for f in os.listdir(na):
            if 'PromotionInfos' in f and ('<Type>%s</Type>' % TRADITION) in io.open(os.path.join(na, f), encoding='utf-8',
                                                                                    errors='replace').read():
                return True
    return False


USE_TRADITION = tradition_defined()

LEX, STD, SGN, DEC, CON, MT, COL = (
    'TECH_HZ_LEXICOGRAPHY', 'TECH_HZ_STANDARD_LANGUAGES', 'TECH_HZ_SIGN_LANGUAGES', 'TECH_HZ_DECIPHERMENT',
    'TECH_HZ_CONSTRUCTED_LANGUAGES', 'TECH_HZ_MACHINE_TRANSLATION', 'TECH_HZ_COLONY_DIALECTS')
# review r11-rev-t4: TECH_HZ_INTERSPECIES_COMMUNICATION was DROPPED by the final plan (DECISIONS_R11 18); its texts went,
# its two Earth buildings moved to Machine Translation (the next earlier technology of the thread, Atomic).
DROPPED_TECHS = ['TECH_HZ_INTERSPECIES_COMMUNICATION']
ORDER = [LEX, STD, SGN, DEC, CON, MT, COL]


# ------------------------------------------------------------------ plan / draft / costs
def read_tsv(path):
    if not os.path.exists(path):
        return []
    lines = io.open(path, encoding='utf-8-sig').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('thread') == THREAD and d.get('round') == '11')
ALL_PLAN_NAMES = dict((d['type'], d.get('name', '')) for d in read_tsv(PLAN) if d.get('type'))
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('type'))
MY_DRAFT = [d['type'] for d in read_tsv(DRAFT) if d.get('batch') == THREAD]


def live_cost_cols():
    out = {}
    for d in read_tsv(COLS):
        if d.get('cost_col', '').strip():
            out[d['type']] = int(float(d['cost_col']))
    return out


LIVE_COLS = live_cost_cols()
ERA_KEY = {'PREHISTORIC': 'C2C_ERA_PREHISTORIC', 'ANCIENT': 'C2C_ERA_ANCIENT', 'CLASSICAL': 'C2C_ERA_CLASSICAL',
           'MEDIEVAL': 'C2C_ERA_MEDIEVAL', 'RENAISSANCE': 'C2C_ERA_RENAISSANCE', 'INDUSTRIAL': 'C2C_ERA_INDUSTRIAL',
           'ATOMIC': 'C2C_ERA_ATOMIC', 'INFORMATION': 'C2C_ERA_INFORMATION', 'NANOTECH': 'C2C_ERA_NANOTECH',
           'TRANSHUMAN': 'C2C_ERA_TRANSHUMAN', 'STELLAR': 'C2C_ERA_GALACTIC', 'GALACTIC': 'C2C_ERA_GALACTIC'}


def era_median(era):
    e = ERA_KEY[era.strip().upper()]
    v = sorted(LIVE_COLS.get(t, d.get('x')) for t, d in R['techs'].items() if d.get('enabled') and d.get('era') == e)
    return int(statistics.median_low(v))


PROVISIONAL = []


def tech_era(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['era']
    return DRAFT_ROWS[t]['era']


def cost_col(t):
    if t in PLAN_ROWS:
        return int(float(PLAN_ROWS[t]['cost_col']))
    if t in DRAFT_ROWS:
        if t not in PROVISIONAL:
            PROVISIONAL.append(t)
        return era_median(DRAFT_ROWS[t]['era'])
    return LIVE_COLS[t]


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ROWS:
        return DRAFT_ROWS[t]['name']
    return ALL_PLAN_NAMES.get(t) or R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    """display names of the technologies t leads to: the plan's required_by, else the draft's 'to' column"""
    if t in PLAN_ROWS:
        return [tech_name(x.split(':')[0]) for x in PLAN_ROWS[t].get('required_by', '').split() if x]
    out = []
    for part in DRAFT_ROWS[t].get('to', '').split(';'):
        m = re.search(r'\((TECH_[A-Z0-9_]+)\)', part)
        if m:
            out.append(tech_name(m.group(1)))
    return out


def unit_cost_table():
    out = {}
    for d in read_tsv(LEVELS):
        if not d.get('cost_col', '').strip():
            continue
        c = int(float(d['cost_col']))
        if d.get('median_unit', '').strip() and c not in out:
            out[c] = int(float(d['median_unit']))
    return out


UNIT_COST = unit_cost_table()


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return COST_BASE[max(cols)] * MULT[e['kind']]


def unit_cost(tech):
    c = cost_col(tech)
    while c not in UNIT_COST:
        c -= 1
    return UNIT_COST[c]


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


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy lead, icon brief)
TECHS = {}
TECHS[LEX] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:4', 'bGoodyTech:1',
    'Samuel Johnson, Preface to A Dictionary of the English Language (London, 1755), paragraph 18 (Project Gutenberg '
    'ebook 5430, "Preface to a Dictionary of the English Language")',
    "Lexicography is the making of dictionaries: collecting the words of a language, putting them in an order that can "
    "be searched and explaining each one. The oldest word lists are the bilingual tablets of the Sumerian and Akkadian "
    "scribes, but the dictionary as a book of explanations grew up in several places. In China the Erya, compiled from "
    "about the third century BC, grouped words by subject, and around AD 100 Xu Shen finished the Shuowen Jiezi, the "
    "first dictionary to analyse characters and order them under 540 radicals. In Alexandria Zenodotus and his "
    "successors collected the rare words of Homer, and in the second century AD Julius Pollux arranged Greek vocabulary "
    "by topic in his Onomasticon. The Amarakosha of Amarasimha became the standard thesaurus of Sanskrit, and in Basra "
    "in the eighth century al-Khalil ibn Ahmad began the Kitab al-Ayn, the first dictionary of Arabic. Dictionaries were "
    "kept in the scribal schools, translators worked from them, and the Catholicon, a Latin dictionary printed at Mainz "
    "in 1460, was among the first books of the Printing Press.",
    '"I am not yet so lost in lexicography, as to forget that words are the daughters of earth, and that things are '
    'the sons of heaven." - Samuel Johnson',
    "Lexicography brings the Hall of Glosses and the Shuowen Jiezi",
    'An open bamboo-slip book unrolled flat, columns of black characters on pale strips, with a single red seal mark. '
    'Bamboo yellow, ink black and seal red.')
TECHS[STD] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_SCIENCE:3;FLAVOR_GOLD:1', '',
    'Antonio de Nebrija, Gramatica de la lengua castellana (Salamanca, 1492), prologue to Queen Isabella: "siempre la '
    'lengua fue companera del imperio" (own literal translation; Biblioteca Virtual Miguel de Cervantes edition)',
    "A standard language is one written form chosen, fixed and taught for a whole realm, above the dialects people "
    "speak at home. In 1446 King Sejong of Joseon promulgated the Hunminjeongeum, an alphabet designed so that ordinary "
    "Koreans could write their own speech. In 1492 Antonio de Nebrija presented Queen Isabella with his grammar of "
    "Castilian, one of the first grammars of a modern European language, and in 1539 the Ordinance of "
    "Villers-Cotterets ordered that French, not Latin, be used in the courts and records of the kingdom. Printing "
    "carried one spelling from a few presses to every town, and academies took charge of the words: the Accademia della "
    "Crusca was founded in Florence in 1583 and published its Vocabolario in 1612, the Academie francaise followed in "
    "1635 and finished its dictionary in 1694, and Samuel Johnson gave English its great dictionary in 1755. Standard "
    "dictionaries became the backbone of the great encyclopedias, and the belief that a people is defined by its "
    "language fed Nationalism.",
    '"Language was always the companion of empire." - Antonio de Nebrija',
    "Standard Languages brings the Language Academy, the Dragomans and the Hunminjeongeum",
    'A thick leather-bound dictionary standing upright, a quill pen laid across its top and a small gold crown stamped '
    'on the spine. Brown leather, gold and cream.')
TECHS[SGN] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GROWTH:3;FLAVOR_CULTURE:2', '',
    'George W. Veditz, The Preservation of the Sign Language, filmed address in American Sign Language for the National '
    'Association of the Deaf (1913), English rendering as published by the Library of Congress and Gallaudet University',
    "Deaf people have always signed among themselves, but sign languages entered history when schools gathered deaf "
    "children together. In sixteenth-century Spain the Benedictine monk Pedro Ponce de Leon taught the deaf sons of "
    "noble families at the monastery of Ona, and in 1620 Juan Pablo Bonet printed a manual alphabet in Madrid. Around "
    "1760 the Abbe Charles-Michel de l'Epee opened a free school in Paris and built his teaching on the signs his pupils "
    "already used; in 1791 the revolutionary government made it a national institute. Its deaf teacher "
    "Laurent Clerc sailed to America with Thomas Hopkins Gallaudet, and in 1817 they opened the school at Hartford from "
    "which American Sign Language grew. Doctors of the mind took an interest: from 1800 the physician of the Paris "
    "institute, Jean Itard, taught Victor, the wild boy of Aveyron, whom the alienist Philippe Pinel had judged "
    "incurable. A congress at Milan voted in 1880 to banish signs from classrooms, and only in 1960, with William "
    "Stokoe's study of its structure, was American Sign Language shown to be a complete language. The schools for the "
    "deaf showed that every child could be taught, a lesson on the way to Compulsory Education.",
    '"As long as we have deaf people on earth, we will have signs." - George Veditz',
    "Sign Languages brings the Deaf Society, the School for the Deaf and the Institut National de Jeunes Sourds",
    'Two open hands in mid-gesture, fingers shaping a sign, drawn with soft motion lines around them. Warm skin tones '
    'on a deep teal ground with white lines.')
TECHS[DEC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_CULTURE:4', '',
    'Michael Ventris, BBC radio talk, 1 July 1952; wording as printed in Wikipedia "Linear B" (its note 113), checked '
    'by the reviewer 2026-11-28 (the earlier "Knossos and Pylos tablets must, after all, be written in Greek" could not '
    'be found printed on any page fetched)',
    "Decipherment is the art of reading a script that nobody can read any more. In 1799 French soldiers at Rashid in "
    "the Nile Delta found a stone carrying one decree in hieroglyphs, demotic and Greek, and on 27 September 1822 "
    "Jean-Francois Champollion announced in his Lettre a M. Dacier that hieroglyphs wrote sounds as well as ideas. "
    "Between 1835 and 1847 Henry Rawlinson copied the inscription of Darius on the cliff of Behistun, and in 1857 the "
    "Royal Asiatic Society sent a newly found Assyrian text to four scholars, Rawlinson, Edward Hincks, William Henry "
    "Fox Talbot and Julius Oppert, whose separate translations agreed closely enough to prove that cuneiform could be "
    "read. In 1872 George Smith found a Babylonian story of the flood on a tablet in the British Museum, and in 1952 the "
    "architect Michael Ventris showed that Linear B wrote an early form of Greek. Archeology supplied the texts, "
    "Lithography printed exact copies of them, and public museums such as the British Museum, which received the Stone "
    "in 1802, became the decipherers' workrooms.",
    '"A difficult and archaic Greek, seeing that it\'s five hundred years older than Homer, and written in a rather '
    'abbreviated form, but Greek nevertheless." - Michael Ventris',
    "Decipherment brings the Epigraphy Institute, the Epigraphic Expedition, the Rosetta Stone and the New English "
    "Dictionary, the capstone of the Tongue",
    'A grey stone slab fragment with three bands of carved writing, hieroglyphs on top, a cursive script in the middle '
    'and Greek letters below, one sign circled in gold. Granite grey, gold and black.')
TECHS[CON] = (
    'ADVISOR_ECONOMY', 'FLAVOR_CULTURE:4;FLAVOR_GOLD:3;FLAVOR_SCIENCE:3', 'iGlobalForeignTradeModifier:5',
    'Genesis 11:1, The Holy Bible, King James Version (1611)',
    "A constructed language is one designed on purpose rather than inherited. In 1668 John Wilkins, a founder of the "
    "Royal Society, published An Essay towards a Real Character and a Philosophical Language, which tried to give every "
    "idea its own sign in a logical order. Most later projects aimed at something humbler: a neutral second tongue "
    "that every nation could learn. The German priest Johann Martin Schleyer published Volapuk in 1879 and 1880, and for "
    "a few years it had clubs across Europe. In 1887 Ludwik Lejzer Zamenhof, an eye doctor in Warsaw, published his "
    "first textbook of an international language under the pen name Doktoro Esperanto; its regular grammar and "
    "international roots made Esperanto the most successful of them all, and its first world congress met at "
    "Boulogne-sur-Mer in 1905. In 1922 a report of the League of Nations spoke well of Esperanto, but France opposed "
    "its use in the League. C. K. Ogden cut English down to 850 words in his Basic English of 1930. The dream of a "
    "neutral tongue belonged to the age of the telegraph and of the first international congresses and unions.",
    '"And the whole earth was of one language, and of one speech." - Genesis 11:1',
    "Constructed Languages brings the Esperanto Society and the Esperanto Museum and makes trade with foreign cities a "
    "little more profitable",
    'A green five-pointed star on a white disc, with thin lines radiating outward to small dots like a network. Green, '
    'white and dark blue.')
TECHS[MT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GOLD:3', '',
    'Warren Weaver, letter to Norbert Wiener, 4 March 1947, quoted in his memorandum "Translation" (Carlsbad, New '
    'Mexico, 15 July 1949); text in W. N. Locke and A. D. Booth (eds.), Machine Translation of Languages (1955), and '
    'the MT Archive copy (aclanthology.org mt-archive Weaver-1949)',
    "Machine translation began as a problem for code-breakers. In July 1949 Warren Weaver of the Rockefeller Foundation "
    "circulated a memorandum, simply called Translation, which proposed that the new electronic computers might treat "
    "a foreign text as a message in code. On 7 January 1954 Georgetown University and IBM showed an IBM 701 turning more "
    "than sixty Russian sentences into English with a vocabulary of about 250 words and six rules of grammar, and the "
    "press predicted fluent machines within a few years. They did not come: in 1966 the ALPAC report to the American "
    "government found the results poor, and the funding was cut. Useful systems appeared in narrow fields, such as the "
    "METEO system that translated Canadian weather bulletins from 1977. Around 1990 researchers at IBM learned "
    "translation statistically from the bilingual records of the Canadian Parliament, and in 2017 the Transformer, the "
    "network design behind today's Language Models, was introduced and tested as a translation system. In the 2020s "
    "the same learning methods were turned on the clicks of sperm whales off Dominica, in the hope of one day "
    "translating them.",
    '"When I look at an article in Russian, I say: This is really written in English, but it has been coded in some '
    'strange symbols. I will now proceed to decode." - Warren Weaver',
    "Machine Translation brings the Translation Bureau, the Cetacean Listening Station and the Dominica Sperm Whale "
    "Reserve, and retires the Dragomans",
    'Two speech bubbles, one with Cyrillic-like strokes and one with Latin-like strokes, joined by a glowing circuit '
    'line through a small square chip. Steel blue, amber and white.')
TECHS[COL] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:1', '',
    'Charles Darwin, The Descent of Man, and Selection in Relation to Sex (London, 1871), vol. I, Part I, chapter II '
    '("Comparison of the mental powers of man and the lower animals", continued); wording checked by the reviewer '
    'against en.wikisource The Descent of Man, chapter III of the 1874 edition, identical',
    "Small isolated communities change their speech quickly. The Bounty mutineers and the Tahitians who came with them "
    "settled Pitcairn Island in 1790, and their descendants speak Pitkern, a blend of eighteenth-century English and "
    "Tahitian. The few hundred people of Tristan da Cunha in the South Atlantic, descended from a handful of families "
    "who stayed on after a British garrison left in 1817, have an English of their own. In 2019 phoneticians reported in the Journal of the Acoustical Society of America that eleven people "
    "wintering together at an Antarctic research station had begun, within months, to share small but measurable "
    "changes in their vowels. Settlements across the Solar System will be far more isolated: light needs between about "
    "three and twenty-two minutes to cross from Earth to Mars, and hours to reach the outer planets, so that no "
    "habitat can hold a live conversation with a distant one. Each will grow its own slang, accents and in time its "
    "own creoles, a living record of how the settlements grew apart.",
    '"The formation of different languages and of distinct species, and the proofs that both have been developed '
    'through a gradual process, are curiously parallel." - Charles Darwin',
    "Colony Dialects brings the Habitat Creole Society and the Lingua Franca School for space cities",
    'A ring-shaped space habitat seen edge-on with three speech bubbles of different colours drifting out of it toward '
    'distant stars. Silver, orange, violet and black.')


def strategy_text(t):
    # review: no "it leads to <technology>" any more (THREAD_NOTES 3, REVIEW_BRIEF 5: half the arrows are layout arrows)
    return TECHS[t][6] + '.'


# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size / Count / Materials / Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Lexicography (Classical)
B(key='HZ_HALL_OF_GLOSSES', kind='REG', name='Hall of Glosses', tech=LEX, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_SCROLLS', 'BONUS_BOOKS', 'BONUS_PAPER']))],
  eff=[('CommerceChanges', commerce(0, 2, 1))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('CULTURE', 2)],
  summary='+2 research, +1 culture, education 3; needs Scrolls, Books or Paper; never obsolete (capstone prerequisite)',
  pedia="A gloss was a short explanation written above or beside a hard word, and collections of glosses were the "
        "first dictionaries of the West. Around 300 BC the poet and scholar Philitas of Cos compiled his Disorderly "
        "Words, a list of rare words from poetry and the dialects, and Zenodotus, the first head of the Library of "
        "Alexandria, gathered the obscure words of Homer. Commentators added glossaries to every classic the schools "
        "taught, and in late antiquity Hesychius of Alexandria put more than fifty thousand rare words into one "
        "alphabetical lexicon. In Han China court scholars explained the old classics word by word in the same "
        "spirit. A hall of glosses was where such lists were copied, argued over and handed on to students: the "
        "working room behind every library.",
  strategy="A room of word lists adds research, culture and education wherever scrolls, books or paper are at hand. It "
           "never grows obsolete, and two of them are needed for the New English Dictionary.",
  icon='A low wooden lectern holding an open scroll covered in small lines of writing, with tiny notes squeezed between '
       'the lines in red ink. Papyrus beige, black and red.',
  splash=None)

B(key='HZ_SHUOWEN_JIEZI', kind='WW', name='Shuowen Jiezi', tech=LEX, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HALL_OF_GLOSSES']))],
  eff=[('CommerceChanges', commerce(0, 4, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_HALL_OF_GLOSSES', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('CULTURE', 3)], nuke=True,
  summary='+4 research, +3 culture (doubles), every Hall of Glosses +1 research, Great Scientist points, education 8, '
          'tourism 2; needs pop 5 and a Hall of Glosses',
  pedia="The Shuowen Jiezi, Explaining Graphs and Analysing Characters, is the oldest Chinese dictionary to analyse "
        "how characters are built. Its author Xu Shen, a scholar of the Eastern Han dynasty at its capital Luoyang, "
        "dated his postface to the year AD 100, and in 121 his son Xu Chong presented the work to Emperor An. It "
        "explains 9,353 characters, with more than a thousand variant forms, and orders them under 540 radicals, the "
        "shared components by which a reader can find a character. For each character Xu Shen gave its meaning, its "
        "old seal-script form and the principle by which it was made. Scholars of every later dynasty studied it, and "
        "the 214 radicals of the Kangxi Dictionary of 1716 descend from its method.",
  strategy="The first dictionary to order characters by their parts brings research, lasting culture and Great "
           "Scientists, and every Hall of Glosses you own adds research. It needs a Hall of Glosses in the city.",
  icon='A stack of thread-bound Chinese books with a top cover showing one large seal-script character. Indigo blue '
       'covers, cream paper and black ink.',
  splash='A quiet study in the Eastern Han capital Luoyang: an elderly scholar in dark robes and a black cap kneels at a '
         'low table covered in bamboo slips and silk sheets, brushing a large seal-script character, while shelves of '
         'tied slip bundles rise behind him and a young man waits holding a lacquered box. Lamp gold, lacquer red, '
         'bamboo yellow and ink black.')

# ------------------------------------------------------------------ Standard Languages (Renaissance)
B(key='HZ_LANGUAGE_ACADEMY', kind='REG', name='Language Academy', tech=STD, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(['BONUS_BOOKS'])),
         ('PrereqOrBuildings', blist(['BUILDING_UNIVERSITY', 'BUILDING_ACADEMY']))],
  eff=[('CommerceChanges', commerce(0, 2, 2))],
  props=[('EDUCATION', 5)], flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='+2 research, +2 culture, education 5; needs Books and a University or Academy; never obsolete (capstone '
          'prerequisite)',
  pedia="From the sixteenth century on, learned societies set themselves up as guardians of their language. The "
        "Accademia della Crusca, founded in Florence in 1583, took its name from the bran that is sifted from flour "
        "and its task from the same image: to separate good Tuscan words from bad. Its Vocabolario of 1612 was one of "
        "the first great dictionaries of a modern European language. Cardinal Richelieu gave the Academie francaise "
        "its royal charter in 1635, the Real Academia Espanola was founded in Madrid in 1713 and the Swedish Academy "
        "in 1786. Such academies debated spelling and grammar, judged which words belonged to the language and "
        "published the dictionaries that printers, schools and courts followed. Many cities had smaller academies of "
        "their own, where scholars, poets and officials met to read and correct each other's writing.",
  strategy="A society of scholars adds research, culture and education where books are printed and a University or "
           "Academy teaches. Two of them are needed for the New English Dictionary, and Dragomans are trained only where "
           "one stands.",
  icon='A sieve full of golden grain over a sheet of written words, the bran falling away below. Gold, wheat brown '
       'and parchment cream.',
  splash=None)

B(key='HZ_HUNMINJEONGEUM', kind='WW', name='Hunminjeongeum', tech=STD, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LANGUAGE_ACADEMY']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 2, 5))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_LIBRARY', (0, 0, 1))]))],   # review: was (0,1,1) = 2.0 x median
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('CULTURE', 6), ('SCIENCE', 3)], nuke=True,
  summary='+1 happy, +2 research, +5 culture (doubles), every Library +1 culture, Great Scientist points, '
          'education 10, tourism 2; needs pop 6 and a Language Academy',
  pedia="In 1443 King Sejong of Joseon completed a new alphabet for the Korean language, and in 1446 he promulgated it "
        "in a document called Hunminjeongeum, the Proper Sounds for the Instruction of the People. Until then Koreans "
        "had written in Chinese characters, which few outside the educated class could master. The new script had "
        "twenty-eight letters. As the scholars of the Hall of Worthies explained in the Haerye commentary of the same "
        "year, the shapes of its consonants drew the mouth and tongue that make each sound, and they wrote that a "
        "wise man could learn it in a morning and even a slow one within ten days. Officials devoted to Chinese "
        "learning resisted it, but it lived on in songs, letters and the writing of women and commoners. A copy of the "
        "1446 Haerye, found in 1940, is kept at the Kansong Art Museum in Seoul and was entered in the UNESCO Memory of "
        "the World Register in 1997.",
  strategy="An alphabet for everyone makes the city happier and more cultured and trains Great Scientists, and every "
           "Library you own adds culture. It needs a Language Academy in the city.",
  icon='An old Korean book lying open, its pages printed with large simple Hangul letters in black, a red seal in one '
       'corner. Cream paper, black and vermilion.',
  splash='The courtyard of a Joseon palace in 1446: King Sejong in red royal robes stands on stone steps beneath a '
         'tiled roof with upturned eaves, while a scholar in blue holds up a large sheet bearing the bold new letters '
         'and ordinary townspeople in white clothes gather to look. Vermilion, jade green, white and soft gold.')

# ------------------------------------------------------------------ Sign Languages (Renaissance)
B(key='HZ_DEAF_SOCIETY', kind='REG', name='Deaf Society', tech=SGN, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 1, 2))],
  props=[('EDUCATION', 2)], flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+1 happy, +1 research, +2 culture, education 2',
  pedia="Wherever deaf people gathered, they built a community around their own language. In the 1830s Ferdinand "
        "Berthier, a deaf teacher at the Paris institute for the deaf, and his friends began to hold banquets in honour "
        "of the Abbe de l'Epee, with the speeches given in signs. The banquets became a yearly event, and in 1838 "
        "Berthier and his companions founded the Central Society of the Deaf-Mutes of Paris for mutual help and for "
        "the defence of sign language. Deaf clubs followed in cities across Europe and America, with reading rooms, sports and theatre, "
        "and in 1880 deaf Americans founded a national association of their own. Such societies kept sign languages "
        "alive in the decades when many schools forbade them, and passed them on from one generation to the next.",
  strategy="A club where the deaf meet in their own language adds happiness, research and culture to any city.",
  icon='A round banquet table seen from above with several pairs of hands raised in signs around it and a white cloth. '
       'Warm wood, white and wine red.',
  splash=None)

# ------------------------------------------------------------------ Decipherment (Renaissance in the final plan, column 75)
B(key='HZ_EPIGRAPHY_INSTITUTE', kind='REG', name='Epigraphy Institute', tech=DEC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_UNIVERSITY', 'BUILDING_MUSEUM']))],
  eff=[('CommerceChanges', commerce(0, 4, 2))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 5), ('CULTURE', 2)],
  summary='+4 research, +2 culture, education 6; needs a University or Museum',
  pedia="Epigraphy is the study of inscriptions, and decipherment turned it into a discipline with its own workshops. "
        "Scholars copied texts from stone with paper squeezes, wet sheets beaten into the carved letters and peeled "
        "off dry, and later with casts and photographs. From 1842 to 1845 a Prussian expedition led by Karl Richard "
        "Lepsius recorded the monuments of Egypt and Nubia, and its twelve volumes of plates set a new standard of "
        "accuracy. In Berlin the academy began the Corpus Inscriptionum Latinarum under Theodor Mommsen, which "
        "published its first volume in 1863 and set out to gather every Latin inscription. An epigraphy institute kept "
        "such archives of squeezes, drawings and photographs, trained the scholars who read them and published "
        "corrected texts that historians across the world could trust.",
  strategy="Reading the inscriptions of lost peoples adds research, culture and education to a city with a University "
           "or a Museum.",
  icon='A sheet of grey paper peeled from a carved stone, showing the letters of an inscription in raised relief, with '
       'a stiff brush beside it. Paper grey, stone ochre and black.',
  splash=None)

# review: display name was "Philological Society" - a LIVING learned society (philsoc.org.uk) and 0.87-near the live
# "Philosophical Society"; renamed after its work under the dictionary's historical title (used 1884-1928). Type unchanged.
B(key='HZ_CAPSTONE_TONGUE', kind='NW', name='New English Dictionary', tech=DEC, adv='ADVISOR_SCIENCE', capstone='TONGUE',
  sizes=(1, 0, 0, 2),
  # review r11-rev-t4: trimmed to the capstone rule EXACTLY (1.5 x own cost x Renaissance median 4.07 = 7.08 at cost_col
  # 60): two GlobalBuildingExtraCommerces lines of +1 culture = 7.2 (was 29.1 with own commerce, GP and education);
  # bForceNoPrereqScaling as round 8's CAPSTONE_BELL (CU) has it, so the count stays 2 + 2 on the player's Giant map.
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_HALL_OF_GLOSSES', 2), ('BUILDING_HZ_LANGUAGE_ACADEMY', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # integration r11 (DECISIONS_R11 23): investment = own 1160 + 2 x 280 + 2 x 495 = 2710; target 1.5 x 2710 x 4.07 /
  # 1000 = 16.5; both strengthening lines +1 -> +2 culture, education 12: value 16.6
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_HALL_OF_GLOSSES', (0, 0, 2)),
                                               ('BUILDING_HZ_LANGUAGE_ACADEMY', (0, 0, 2))]))],
  props=[('EDUCATION', 12)], flav=[('SCIENCE', 5), ('CULTURE', 4)], nuke=False,
  summary='capstone: every Hall of Glosses and every Language Academy +2 culture; education 12; Tradition of the Tongue for units '
          'trained here; needs 2 Halls of Glosses and 2 Language Academies (not scaled with the map)',
  pedia="The New English Dictionary on Historical Principles, known today as the Oxford English Dictionary, was the "
        "work of the Philological Society of London, a learned society founded in its present form in 1842. In "
        "November 1857 the churchman Richard Chenevix Trench read the Society two papers, On Some Deficiencies in Our English Dictionaries, which argued that a dictionary should record "
        "every word of the language with its history, and the Society resolved to make one. Its call for volunteers "
        "brought readers who copied quotations onto slips of paper by the hundreds of thousands. Herbert Coleridge and "
        "Frederick Furnivall led the first years; from 1879 the Scottish schoolmaster James Murray directed the work "
        "from an iron shed he called the Scriptorium. The first part appeared in 1884 and the last in 1928.",
  strategy="The great historical dictionary crowns the Tongue: every Hall of Glosses and "
           "Language Academy in your realm works better, and units trained here carry the Tradition of the Tongue. A "
           "National Wonder that never grows obsolete.",
  icon='A heraldic emblem of an open book with a quill crossed over it inside a laurel wreath. Deep red, gold and '
       'cream.',
  splash='Inside a corrugated-iron shed in Oxford around 1890: a bearded man in a black skullcap and gown stands at a '
         'high desk among walls of small pigeonholes stuffed with paper slips, sorting a handful of them, while two '
         'assistants work at a long table under a skylight. Iron grey, paper cream, wood brown and soft daylight.')

# ------------------------------------------------------------------ Constructed Languages (Industrial)
B(key='HZ_ESPERANTO_SOCIETY', kind='REG', name='Esperanto Society', tech=CON, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(1, 1, 2)), ('iForeignTradeRouteModifier', 10),
       ('SpecialistCounts', specialists([('SPECIALIST_HZ_ENVOY', 1)]))],
  props=[], flav=[('GOLD', 3), ('CULTURE', 3)],
  summary='+1 gold, +1 research, +2 culture, +10 percent foreign trade route yield, 1 Envoy slot',
  pedia="Esperanto spread through local clubs. The club founded in Nuremberg in 1888 is counted as the first, and "
        "within twenty years groups met in many countries of Europe and beyond. Members taught evening classes, kept libraries of translated classics, wrote to correspondents "
        "abroad and welcomed travelling speakers, who could find a host in any city with a group. In 1908 the "
        "Universal Esperanto Association was founded in Geneva to link them, with delegates in many cities who helped "
        "visitors with information and introductions. The clubs mixed ideals with practice: they promoted peace "
        "between nations, and their members used the language for letters, travel, trade and science.",
  strategy="A club of speakers of a neutral tongue earns gold and culture, makes trade with foreign cities more "
           "profitable and gives a place to an envoy.",
  icon='A small green flag with a white square and a green star, standing in a holder on a desk beside a pile of '
       'letters with foreign stamps. Green, white and postal red.',
  splash=None)

B(key='HZ_ESPERANTO_MUSEUM', kind='WW', name='Esperanto Museum', tech=CON, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ESPERANTO_SOCIETY']))],
  eff=[('CommerceChanges', commerce(0, 5, 5))] + culture_doubling(1) +
      [('iForeignTradeRouteModifier', 20),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ESPERANTO_SOCIETY', (2, 1, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('CULTURE', 5), ('GOLD', 3)], nuke=True,
  summary='+5 research, +5 culture (doubles), +20 percent foreign trade route yield, every Esperanto Society +2 gold '
          '+1 research +1 culture, Great Scientist points, education 10, tourism 3; needs pop 8 and an Esperanto Society',
  pedia="In 1927 Hugo Steiner, a Viennese Esperantist, founded an association to collect the documents of the "
        "Esperanto movement, and in 1928 his International Esperanto Museum was taken into the Austrian National "
        "Library. The Gestapo closed it after the annexation of Austria in 1938, when the Esperanto movement was "
        "persecuted, and it reopened in 1947 in a wing of the Hofburg, the old imperial palace of Vienna. Its collections grew to "
        "cover not only Esperanto but every planned language, from Volapuk to the projects of the twentieth century, "
        "and in 1990 they became the library's Department of Planned Languages, the largest collection of its kind in "
        "the world. Since 2005 the museum has shown them in the Palais Mollard in the Herrengasse.",
  strategy="The world's greatest collection of planned languages brings research, lasting culture and Great "
           "Scientists, makes foreign trade more profitable and strengthens every Esperanto Society you own. It needs "
           "an Esperanto Society in the city.",
  icon='A classical Viennese palace doorway with a green star banner hanging above it. Cream stone, green and gold.',
  splash='A grand Viennese palace hall with tall windows: glass cases hold old grammar books, typewriters and green '
         'star badges, a portrait of a bearded man with round spectacles hangs on the wall, and visitors in modern '
         'coats lean over the displays. Cream, gold, green and parquet brown.')

# ------------------------------------------------------------------ Machine Translation (Atomic)
B(key='HZ_TRANSLATION_BUREAU', kind='REG', name='Translation Bureau', tech=MT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(2, 4)), ('iForeignTradeRouteModifier', 15),
       ('SpecialistCounts', specialists([('SPECIALIST_HZ_ENVOY', 1)]))],
  props=[('EDUCATION', 4)], flav=[('GOLD', 4), ('SCIENCE', 3)],
  summary='+2 gold, +4 research, +15 percent foreign trade route yield, 1 Envoy slot, education 4; needs power',
  pedia="Governments and international bodies learned that translation needed an office of its own. Canada set up a "
        "federal Translation Bureau in 1934 to serve a parliament that worked in English and French, and the United "
        "Nations, founded in 1945, gave its official languages their own translation and interpretation services. "
        "Such bureaus kept glossaries of agreed terms, revised every document and, from the 1970s, began to use "
        "computers: first banks of terminology, then systems that translated routine texts such as weather bulletins "
        "and manuals, and from the 1990s translation memories that offered a translator every sentence the office had "
        "already translated. The translator became a reviser of machine drafts, and the amount of text that could be "
        "put into every language grew enormously.",
  strategy="An office of translators and their machines earns gold and research, makes trade with foreign cities more "
           "profitable and gives a place to an envoy. It needs power.",
  icon='A desk with a computer terminal showing two columns of text side by side, a stack of papers and a pair of '
       'headphones. Grey, green screen glow and paper white.',
  splash=None)

# ------------------------------------------------------------------ from Interspecies Communication (DROPPED) to Machine
# Translation (Atomic): hydrophone stations of the 1950s-70s and a reserve whose scientists apply machine learning to whale
# codas sit honestly on the Atomic technology; effects re-scaled from Nanotech to Atomic by the reviewer.
B(key='HZ_CETACEAN_LISTENING_STATION', kind='REG', name='Cetacean Listening Station', tech=MT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bWater', 1)],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 5, 2))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 5), ('CULTURE', 2)],
  summary='+1 happy, +5 research, +2 culture, education 6; coastal',
  pedia="Underwater microphones, called hydrophones, opened the sea to human ears. In the 1950s the United States Navy "
        "laid lines of hydrophones on the sea floor to listen for submarines, and their operators heard the calls of "
        "whales far across the ocean. A Navy engineer at a secret hydrophone station off Bermuda recorded the long "
        "sounds of humpback whales, recordings he later passed to the biologist Roger Payne. Modern listening stations moor hydrophones on the seabed or "
        "hang them from buoys, record around the clock and send the sound ashore by cable or radio, where software "
        "picks out the calls of each species and even of single animals. Such stations count whales, warn ships away "
        "from them and give researchers the long recordings that the study of whale communication needs.",
  strategy="Listening to the whales off the coast adds research, culture and a little happiness. It must be built by "
           "the sea, and the Dominica Sperm Whale Reserve rewards every station you own.",
  icon='A yellow buoy floating on blue waves with a cable running down to a small hydrophone, sound arcs spreading '
       'from a whale shape below. Yellow, ocean blue and white.',
  splash=None)

B(key='HZ_DOMINICA_SPERM_WHALE_RESERVE', kind='WW', name='Dominica Sperm Whale Reserve', tech=MT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('bWater', 1), ('iPrereqPopulation', 10),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_CETACEAN_LISTENING_STATION']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 15, 10))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CETACEAN_LISTENING_STATION', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 12), ('TOURISM', 6)], flav=[('SCIENCE', 7), ('CULTURE', 3)], nuke=True,
  summary='+2 happy, +15 research, +10 culture (doubles), every Cetacean Listening Station +2 research, Great Scientist '
          'points, education 12, tourism 6; coastal, needs pop 10 and a Cetacean Listening Station',
  pedia="The waters off the west coast of Dominica, in the eastern Caribbean, are home to families of sperm whales that "
        "stay there all year, and since 2005 the Dominica Sperm Whale Project has followed them family by family, "
        "recording the codas through which they call to one another. In November 2023 the government of Dominica "
        "announced the world's first marine reserve for sperm whales, nearly eight hundred square kilometres of its "
        "western waters. Inside it shipping, whale watching and fishing are to be kept from harming the whales, while "
        "scientists go on recording the clicks and trying to decode them. The reserve protects both a rare resident "
        "population of a great whale and the visitors who come to the island to see them.",
  strategy="The first reserve for sperm whales brings research, lasting culture, happiness and Great Scientists, and "
           "every Cetacean Listening Station you own hears more. It must stand on the coast beside a Cetacean "
           "Listening Station.",
  icon='A sperm whale mother and calf swimming side by side under a sunlit surface, a green island coast above. Deep '
       'blue, grey and jungle green.',
  splash='Calm blue Caribbean water off a steep green volcanic island at morning: a family of sperm whales rests at the '
         'surface in a loose line, their spouts slanting forward, while a small research boat with a hydrophone cable '
         'over the side drifts nearby and a frigatebird crosses the sky. Turquoise, deep blue, emerald and white.')

# ------------------------------------------------------------------ Colony Dialects (Stellar; space cities)
B(key='HZ_HABITAT_CREOLE_SOCIETY', kind='REG', name='Habitat Creole Society', tech=COL, adv='ADVISOR_CULTURE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(10, 0, 40))],
  props=[('TOURISM', 10)], flav=[('CULTURE', 6), ('GOLD', 1)],
  summary='space: +2 happy, +10 gold, +40 culture, tourism 10',
  pedia="Children raised together speak as their friends do, not as their parents did. Linguists call the new "
        "languages that children make from a mixture of tongues creoles, and on Earth they have arisen within a "
        "generation on islands and plantations. In a space city whose families came from many nations, and which hears "
        "Earth only after a delay of minutes or hours, a creole of its own is likely to emerge. A creole society "
        "records it, publishes its songs and stories and teaches newcomers to understand it, turning the habitat's new "
        "speech into a culture of its own.",
  strategy="A society for the habitat's own speech adds a great deal of culture, some gold and happiness to a space "
           "city.",
  icon='A cluster of colourful speech bubbles floating inside the curved window of a space habitat, the Earth small '
       'outside. Orange, violet, teal and black.',
  splash=None)

B(key='HZ_LINGUA_FRANCA_SCHOOL', kind='REG', name='Lingua Franca School', tech=COL, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 35, 15)), ('SpecialistCounts', specialists([('SPECIALIST_HZ_ENVOY', 1)]))],
  props=[('EDUCATION', 15)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='space: +35 research, +15 culture, 1 Envoy slot, education 15',
  pedia="From the Middle Ages to the nineteenth century, sailors and merchants of the Mediterranean used a simple trade "
        "language called the Lingua Franca, built mostly from Italian and other Romance tongues. Habitats drifting "
        "apart in speech will need such a bridge. A lingua franca school teaches every child and newcomer the common "
        "language of the Solar System beside the local speech, keeps a register of the new words of every habitat "
        "and trains the interpreters who carry messages between worlds that hear each other only after a delay.",
  strategy="A school of the common tongue adds research, culture and education to a space city and gives a place to "
           "an envoy.",
  icon='A classroom tablet showing one word in three scripts linked by arrows, floating against a starry window. '
       'White, cyan and night blue.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
REHOME = [
    ('BUILDING_HZ_SCHOOL_FOR_THE_DEAF', 'building', 'TECH_HZ_PSYCHIATRY', SGN,
     'The School for the Deaf (round 8, batch CN) IS the institution of Sign Languages (Epee, Hartford). FINAL PLAN '
     '(review r11-rev-t4): tools/rehome_check_r11.py --table: SAFE-SAME; Psychiatry new-grid column 74 -> Sign Languages '
     '75 (+1, same cost column 60); moves TOGETHER with BUILDING_HZ_JEUNES_SOURDS (DECISIONS_R11 10, RL). ACCEPTED.'),
    ('BUILDING_HZ_JEUNES_SOURDS', 'building', 'TECH_HZ_PSYCHIATRY', SGN,
     "The Institut National de Jeunes Sourds (round 8, batch CN) is the Abbe de l'Epee's school, the founding place of "
     'sign-language teaching. FINAL PLAN: rehome_check_r11.py SAFE-SAME; column 74 -> 75 (+1, a live wonder moves at '
     'most 9); moves together with the School for the Deaf. ACCEPTED. With it Sign Languages has its World Wonder, so '
     'this batch adds none there.'),
    ('BUILDING_ROSETTA_STONE', 'building', 'TECH_ARCHEOLOGY', DEC,
     'The Rosetta Stone (core World Wonder) is the emblem of decipherment (Champollion 1822). FINAL PLAN: '
     'rehome_check_r11.py SAFE-LATER (nothing stranded); Archeology new-grid column 71 -> Decipherment 75 (+4, within '
     'the 9-column limit for a live wonder); Decipherment requires Archeology (AND). ACCEPTED.'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Xu Shen', 'Chinese philologist, about AD 58-148; Shuowen Jiezi (postface dated AD 100)'),
    ('UNIT_SCIENTIST', 'Al-Khalil ibn Ahmad', 'Arab philologist of Basra, about 718-786 or 791; Kitab al-Ayn, the first Arabic dictionary'),
    ('UNIT_SCIENTIST', 'Antonio de Nebrija', 'Spanish humanist, 1444-1522; Gramatica de la lengua castellana (1492)'),
    ('UNIT_ARTIST', 'Samuel Johnson', 'English writer and lexicographer, 1709-1784; A Dictionary of the English Language (1755)'),
    ('UNIT_SCIENTIST', "Charles-Michel de l'Epee", 'French priest and teacher, 1712-1789; free school for the deaf in Paris (about 1760)'),
    ('UNIT_SCIENTIST', 'Thomas Hopkins Gallaudet', 'American teacher, 1787-1851; co-founded the school for the deaf at Hartford (1817)'),
    ('UNIT_SCIENTIST', 'Henry Rawlinson', 'British officer and orientalist, 1810-1895; copied the Behistun inscription, read cuneiform'),
    ('UNIT_SCIENTIST', 'Edward Hincks', 'Irish clergyman and Assyriologist, 1792-1866; one of the four of the 1857 cuneiform test'),
    ('UNIT_SCIENTIST', 'Michael Ventris', 'English architect, 1922-1956; deciphered Linear B (1952)'),
    ('UNIT_SCIENTIST', 'Alice Kober', 'American classicist, 1906-1950; the inflection studies that prepared the reading of Linear B'),
    ('UNIT_SCIENTIST', 'James Murray', 'Scottish lexicographer, 1837-1915; editor of the New English Dictionary (from 1879)'),
    ('UNIT_SCIENTIST', 'Warren Weaver', 'American mathematician, 1894-1978; memorandum "Translation" (1949)'),
]

HINTS = [
    "The New English Dictionary, the capstone of the Tongue, needs two Halls of Glosses and two Language Academies in "
    "your empire, and it makes every one of them stronger.",
    "Dragomans are trained only in a city with a Language Academy, and a trade mission of theirs in a foreign city earns "
    "far more gold than the merchants of their age.",
]

# ---------------------------------------------------------------- units (MC method: deep copy of a live unit + edits)
UTEXT = {
    'UNIT_HZ_DRAGOMANS': (
        'Dragomans',
        "A dragoman was an interpreter and guide in the lands of the Ottoman Empire, where trade and diplomacy passed "
        "through men who spoke Turkish, Arabic, Persian and the languages of Europe. The European embassies and "
        "consulates in Istanbul, Aleppo and Alexandria depended on them, and the Ottoman court had its own Grand "
        "Dragoman, an office held from the seventeenth century by Greek families of the Phanar quarter of Istanbul. "
        "Venice trained young men as giovani di lingua from 1551, and in 1669, on a report by Jean-Baptiste Colbert, "
        "France founded a school for the jeunes de langues, boys taught Turkish, and later Arabic and Persian, to serve "
        "as dragomans in the consulates of the Levant. Merchants relied on dragomans to negotiate prices, draw up contracts and plead their cases in the "
        "local courts.",
        "Interpreters for foreign trade: send them into a foreign city to make a trade mission, which earns far more "
        "gold than the merchants of their age. They are trained only in a city with a Language Academy and are "
        "replaced by the machines of Machine Translation."),
    'UNIT_HZ_EPIGRAPHIC_EXPEDITION': (
        'Epigraphic Expedition',
        "In the nineteenth century the decipherers needed exact copies of inscriptions that lay in deserts, tombs and "
        "cliffs far from any library. Henry Rawlinson worked on ropes and ladders high on the cliff of Behistun, with "
        "the help of a local boy who could climb where he could not, to copy the inscription of Darius, and in 1847 he "
        "sent a full copy to Europe. The Prussian expedition of Karl Richard Lepsius spent the years from 1842 to "
        "1845 drawing and measuring monuments along the Nile as far south as Meroe, and the expeditions of later "
        "decades carried cameras, plaster for casts and sheets of paper for squeezes. Such parties travelled light and "
        "far, mapping as they went and bringing home the texts and the knowledge of the country.",
        "A recon party of the age of decipherment: it ignores terrain costs, sees camouflaged units and finds no bad "
        "luck in goody huts. It upgrades to the motorcycle or the long-range patrol."),
}

UART_REQ = {
    'UNIT_HZ_DRAGOMANS': "An Ottoman-era interpreter in a long dark robe and tall fur-trimmed cap, holding a rolled document "
                         "and gesturing as he speaks, a European merchant in a tricorne beside him. Deep red, black and "
                         "gold; the two figures and the document are the main shapes.",
    'UNIT_HZ_EPIGRAPHIC_EXPEDITION': "A nineteenth-century explorer in a pith helmet and khaki coat hanging on a rope "
                                     "ladder against a sheer cliff of carved inscriptions, pressing a sheet of paper "
                                     "onto the stone. Rock ochre, khaki and paper white; strong vertical of the cliff.",
}


def ln_(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    """Type -> element, first FULL definition wins (zDepend partial patches are skipped)."""
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln_(e) == kind:
                t = [c for c in e if ln_(c) == 'Type']
                if t and t[0].text and t[0].text.strip() not in out:
                    out[t[0].text.strip()] = e
    return out


UNITS = load_live('UnitInfo')
ARTS = load_live('UnitArtInfo')


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln_(c) == tag:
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


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is None:
            raise KeyError('cannot drop <%s>: not present' % tag)
        el.remove(c)


def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


USPECS = []


def unit(t, src, tech, comment):
    u = strip_ns(copy.deepcopy(UNITS[src]))
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', tech)
    put(u, 'iCost', unit_cost(tech))
    d = dict(type=t, src=src, comment=comment, el=u, arts=[], merge=[], tech=tech)
    USPECS.append(d)
    return u


def art(t, src, scale=None):
    USPECS[-1]['arts'].append((t, src, scale))
    return t


def remesh_art(u, art_type):
    """point the clone's (single) mesh group at our art define"""
    for g in u.iter():
        if ln_(g) == 'EarlyArtDefineTag':
            g.text = art_type


# 1 Dragomans (Standard Languages) - clone of the foot merchant UNIT_EARLY_MERCHANT_C2C (a person, MOTILITY_FOOT)
u = unit('UNIT_HZ_DRAGOMANS', 'UNIT_EARLY_MERCHANT_C2C', STD,
         'clone of UNIT_EARLY_MERCHANT_C2C (foot merchant); trade mission, no hurry action, no upgrade')
put(u, 'Capture', 'UNIT_HZ_DRAGOMANS')
put(u, 'Advisor', 'ADVISOR_ECONOMY')
drop(u, 'BonusProductionModifiers', 'UnitUpgrades', 'Actions')
put(u, 'ObsoleteTech', MT)
put(u, 'PrereqOrBuildings', lst('PrereqOrBuildings', 'BuildingType', ['BUILDING_HZ_LANGUAGE_ACADEMY']), after='ObsoleteTech')
put(u, 'iMoves', 2)
put(u, 'iBaseTrade', 90)
put(u, 'iTradeMultiplier', 2)
put(u, 'iCombat', 4)
remesh_art(u, art('ART_DEF_UNIT_HZ_DRAGOMANS', 'ART_DEF_UNIT_EARLY_MERCHANT'))

# 2 Epigraphic Expedition (Decipherment) - clone of UNIT_HZ_SURVEY_PARTY (round 2 UA, recon foot party)
#   recon line: Adventurer (live col 54) / Survey Party (65) -> [this] -> Motorcycle (79) / Long-Range Patrol (90)
u = unit('UNIT_HZ_EPIGRAPHIC_EXPEDITION', 'UNIT_HZ_SURVEY_PARTY', DEC,
         'clone of UNIT_HZ_SURVEY_PARTY (recon party); stronger, upgrades to Motorcycle or Long-Range Patrol')
put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', ['UNIT_MOTORCYCLE', 'UNIT_HZ_LONG_RANGE_PATROL']))
put(u, 'iCombat', 14)
put(u, 'iWithdrawalProb', 70)
# review r11-rev-t4: the column-median rule gives 2320 at cost_col 60 (cost_levels_r8 median_unit there equals its
# max_unit - a skewed column); live recon neighbours cost Adventurer 285, Survey Party 400, Polar Party 450,
# Motorcycle 630. Priced as the clone + 10 percent for its +2 strength and +5 withdrawal.
UNIT_COST_OVERRIDE = {'UNIT_HZ_EPIGRAPHIC_EXPEDITION': 440}
put(u, 'iCost', UNIT_COST_OVERRIDE['UNIT_HZ_EPIGRAPHIC_EXPEDITION'])
remesh_art(u, art('ART_DEF_UNIT_HZ_EPIGRAPHIC_EXPEDITION', 'ART_DEF_UNIT_HZ_SURVEY_PARTY'))
USPECS[-1]['merge'] = ['UNIT_ADVENTURER', 'UNIT_HZ_SURVEY_PARTY']


# ====================================================================================== EMIT
BAD = re.compile(r'[<>&%]')


def esc(s):
    assert not BAD.search(s), s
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
    sp = is_space(e)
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
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if sp else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 20 if sp else 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if sp else 75))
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


def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln_(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln_(el), (el.text or '').strip(), ln_(el)))
        return
    out.append('%s<%s>' % (ind, ln_(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln_(el)))


HZM = os.path.join(RL, 'Modules', 'Horizons')
MERGE_RESTATE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RL (thread "the Tongue"): two units, each a copy of a live unit of the '
           'same role with a short list of edits (staging/RL/notes_RL.md); generated by _work/gen_rl.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for d in USPECS:
        out.append('\t\t<!-- %s: %s -->' % (UTEXT[d['type']][0], d['comment']))
        ser(d['el'], 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'Horizons_RL_CIV4UnitInfos.xml'), '\n'.join(out))


def write_merges():
    targets = {}
    for d in USPECS:
        for live in d['merge']:
            targets.setdefault(live, []).append(d['type'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RL: upgrade edges from live units INTO UNIT_HZ_EPIGRAPHIC_EXPEDITION. -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (lists are united) + FormationType restated as FORMATION_TYPE_DEFAULT '
           '+ any of CivilizationNames / ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier the live unit has '
           '(PRIMER_R11 4.0). Generated by _work/gen_rl.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for live in sorted(targets):
        src = UNITS[live]
        e = etree.Element('UnitInfo')
        put(e, 'Type', live)
        for tag in MERGE_RESTATE:
            c = child(src, tag)
            if c is not None:
                put(e, tag, strip_ns(copy.deepcopy(c)))
        put(e, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', targets[live]))
        put(e, 'FormationType', 'FORMATION_TYPE_DEFAULT')
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'zDepend_Horizons_RL_CIV4UnitInfos.xml'), '\n'.join(out))
    return targets


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RL: unit art defines. Every model, animation and shadow is a live one; new '
           'are the Type and the Button. Generated by _work/gen_rl.py -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for d in USPECS:
        for at, asrc, scale in d['arts']:
            a = strip_ns(copy.deepcopy(ARTS[asrc]))
            put(a, 'Type', at)
            put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % d['type'][len('UNIT_'):].lower())
            if scale:
                put(a, 'fScale', scale)
            out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (UTEXT[d['type']][0], asrc, (child(a, 'NIF').text or '').strip()))
            ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(HZM, 'Horizons_RL_CIV4ArtDefines_Unit.xml'), '\n'.join(out))


def leaf(u, tag):
    c = child(u, tag)
    return (c.text or '').strip() if c is not None and not [k for k in c if ln_(k)] else ''


def write_unit_summary():
    rows = ['type\tname\tclone\ttech\tobsolete\tcombat\tcost\tstrength\tmoves\tupgrades\tmerged_from\tarts']
    for d in USPECS:
        u = d['el']
        ups = [c.text for c in child(u, 'UnitUpgrades')] if child(u, 'UnitUpgrades') is not None else []
        rows.append('\t'.join([d['type'], UTEXT[d['type']][0], d['src'], leaf(u, 'PrereqTech'), leaf(u, 'ObsoleteTech'),
                               leaf(u, 'Combat'), leaf(u, 'iCost'), leaf(u, 'iCombat'), leaf(u, 'iMoves'),
                               ','.join(ups), ','.join(d['merge']), ','.join(a[0] for a in d['arts'])]))
    write(os.path.join(HERE, 'units_RL.tsv'), '\n'.join(rows) + '\n')


def text_entries():
    out = []
    for t in ORDER:
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for d in USPECS:
        name, pedia, helpt = UTEXT[d['type']]
        t = 'TXT_KEY_' + d['type']
        out += [(t, name), (t + '_PEDIA', pedia), (t + '_HELP', helpt)]
    return out


def main():
    # the plan is built while we write: a plan row is authoritative; a draft 'must' row the plan does not hold (yet) stays
    # PROVISIONAL. A placed spare (plan row without texts here) stops the run; a must row that has left the draft (or is
    # marked dropped there) and is not in the plan must have its content moved (DROPPED list below, empty today).
    DROPPED = list(DROPPED_TECHS)
    mine = (set(PLAN_ROWS) | set(t for t in MY_DRAFT if DRAFT_ROWS[t].get('priority') == 'must')) - set(DROPPED)
    missing = sorted(mine ^ set(TECHS))
    if missing:
        sys.exit('techs not matching the plan / draft: %s (move content of a dropped technology, give texts to a placed '
                 'spare)' % missing)
    nreg = sum(1 for e in SPEC if e['kind'] == 'REG')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RL (round 11 "Grandeur", thread "the Tongue"): language itself - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder; generated by _work/gen_rl.py -->' % (
               nreg, sum(1 for e in SPEC if e['kind'] == 'WW'), sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(HZM, 'Horizons_RL_CIV4BuildingInfos.xml'), '\n'.join(xml))

    write_units()
    targets = write_merges()
    write_arts()
    write_unit_summary()

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RL, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RL_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in ORDER:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RL, 'techs_RL.tsv'), '\n'.join(rows) + '\n')

    artrows = ['id\tkind\tsubject\tbrief']
    for t in ORDER:
        artrows.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                                  TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        artrows.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            artrows.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for d in USPECS:
        artrows.append('\t'.join((d['type'][len('UNIT_'):].lower(), 'icon', UTEXT[d['type']][0] + ' (unit)',
                                  UART_REQ[d['type']] + ' Unit button: readable at 64 px; no text.')))
    write(os.path.join(RL, 'art_RL.tsv'), '\n'.join(artrows) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RL, 'rehome_RL.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RL, 'gp_names_RL.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RL, 'hints_RL.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d units (%d merge entries), %d text entries, %d art rows, %d re-homes, %d gp names, %d hints'
          % (len(SPEC), len(USPECS), len(targets), len(text_entries()), len(artrows) - 1, len(REHOME), len(GP), len(HINTS)))
    for t in ORDER:
        print('  tech %-36s %-12s cost_col %3d  pedia %3d words  quote %3d chars' % (
            t, tech_era(t), cost_col(t), len(TECHS[t][4].split()), len(TECHS[t][5])))
    for e in SPEC:
        print('  %-3s %-36s %-34s %6d  pedia %3d  %s' % (e['kind'], e['key'], e['tech'], cost(e), len(e['pedia'].split()),
                                                       e['summary']))
    for d in USPECS:
        print('  UNIT %-34s %-34s %6s  pedia %3d' % (d['type'], d['tech'], leaf(d['el'], 'iCost'), len(UTEXT[d['type']][1].split())))
    print('USE_TRADITION: %s (%s %s)' % (USE_TRADITION, TRADITION, 'found' if USE_TRADITION else
                                         'not defined yet - FreePromoTypes left out; re-run once batch NA is staged'))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s' % t)


if __name__ == '__main__':
    main()
