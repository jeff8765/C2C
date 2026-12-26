# -*- coding: ascii -*-
"""Generator for Horizons batch FB (round 8 "Crescendo", family "Faith and firms"): three new religions -
Manichaeism (Classical, TGA 32), Spiritism (Industrial, TGA 33), Gaianism (Information, TGA 34).

    python gen_fb.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_FB_CIV4ReligionInfo.xml        3 religions
  Modules\\Horizons\\Horizons_FB_CIV4BuildingInfos.xml       18 buildings (per faith: temple, monastery, cathedral,
                                                             holy-city shrine, two buildings of its own)
  Modules\\Horizons\\Horizons_FB_CIV4UnitInfos.xml           3 missionaries
  Modules\\Horizons\\Horizons_FB_CIV4ArtDefines_Unit.xml     their art defines (live models cloned, new buttons)
  Modules\\Horizons\\zDepend_Horizons_FB_CIV4UnitInfos.xml   UNIT_PROPHET merge: spreads + builds the 3 shrines
  XML\\GameText\\Modules\\Horizons\\Horizons_FB_CIV4GameText.xml
  techs_FB.tsv, art_FB.tsv, hints_FB.json
Edit here and re-run; never hand-edit the generated files. notes_FB.md is written by hand.
The founding technologies themselves are emitted by the weave tool (batch TX) from techs_FB.tsv and the plan.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(FB))
MOD = os.path.dirname(HZ)
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
COSTCOLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']


def plan_rows():
    rows = {}
    if not os.path.isfile(PLAN):
        return rows
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        d = dict(zip(head, ln.split('\t')))
        if d.get('type', '').startswith('TECH_HZ_') and d.get('thread') == 'FB':
            rows[d['type']] = d
    return rows


def live_cost_cols():
    out = {}
    for ln in io.open(COSTCOLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


PLAN_FB = plan_rows()
LIVE_COLS = live_cost_cols()


def cost_col(tech):
    """cost_col of a founding tech from the plan once the architect has placed it, else our estimate (parent + 1)."""
    if tech in PLAN_FB and PLAN_FB[tech].get('cost_col'):
        return int(float(PLAN_FB[tech]['cost_col'])), 'plan'
    if tech in LIVE_COLS:
        return LIVE_COLS[tech], 'live'
    return REL_BY_TECH[tech]['col_est'], 'estimate'


# ------------------------------------------------------------------ XML value helpers (TK / QF pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def commerce3(g=0, r=0, c=0, tag='iCommerce'):   # religion entries: always the three values
    return ('list', tag, [g, r, c])


def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def relchange(rel, n):
    return ('raw', [('ReligionChange', [('ReligionType', rel), ('iReligionChange', n)])])


def heal_people(n):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', 'UNITCOMBAT_HEALS_AS_PEOPLE'), ('iHeal', n)])])


def bonus_happy(b, n):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', n)])])


COUNCIL = ['BUILDING_CITY_COUNCIL', 'BUILDING_METROPOLITAN_ADMINISTRATION']   # the live cathedrals' gate

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- religions (and their founding technologies)
MAN, SPI, GAI = 'RELIGION_HZ_MANICHAEISM', 'RELIGION_HZ_SPIRITISM', 'RELIGION_HZ_GAIANISM'
RELS = [
    dict(
        rel=MAN, tech='TECH_HZ_MANICHAEISM', name='Manichaeism', adj='Manichaean', tga=32, era='CLASSICAL',
        leaf_under='TECH_HZ_THE_CODEX TECH_DUALISM', col_est=37,
        tech_flavors='FLAVOR_RELIGION:10;FLAVOR_CULTURE:8;FLAVOR_GOLD:5',
        spread=40, free_units=1, glob=(1, 0, 1), holy=(0, 0, 3), state=(0, 0, 1),
        movie='Art/Cutscene/Zoro_Found.nif', movie_sound='AS2D_BUILD_ZORO_MOVIE', sound='AS2D_BUILD_ZORO',
        construct='AS2D_BUILD_BUDDHIST',
        rflav=[('RELIGION', 2), ('CULTURE', 3), ('GOLD', 2)],
        quote_source='Mani, Shabuhragan (third century), as quoted by al-Biruni, The Chronology of Ancient Nations (about '
                     '1000), trans. C. Edward Sachau (London, 1879), p. 190 (checked in the archive.org scan)',
        note='bGlobal leaf, FirstFreeProphet UNIT_PROPHET; a dualist faith of light and darkness (Dualism) famous for '
             'its illuminated books (The Codex)',
        pedia="Manichaeism was founded by Mani, born in 216 near Ctesiphon in Mesopotamia. From visions that began in "
              "his youth he taught that two principles without beginning or end, Light and Darkness, had become mixed "
              "in this world, and that every soul is a particle of light waiting to be set free. He saw himself as the "
              "last of the messengers of God after the Buddha, Zoroaster and Jesus, and he wrote his scriptures himself "
              "so that his teaching could not be corrupted, among them the Shabuhragan for the Persian king Shapur I. "
              "His church had two orders: the Elect, who lived in poverty, fasted and wandered to preach, and the "
              "Hearers, who supported them with alms. Mani died in prison under Bahram I about 276, but his faith "
              "reached Rome about 280, North Africa, where the young Augustine was a Hearer for nine years, and the "
              "oases of Central Asia; in 763 it became the state religion of the Uyghur Khaganate. Persecuted by "
              "Roman, Persian and Chinese rulers alike, it lived longest in southern China, where it was banned in "
              "1370 and slowly merged into Buddhism and Taoism.",
        quote='"Wisdom and deeds have always from time to time been brought to mankind by the messengers of God... '
              'through me, Mani, the messenger of the God of truth to Babylonia." - Mani, Shabuhragan (quoted by al-Biruni)',
        strategy="The first civilization to discover Manichaeism founds the Manichaean faith in one of its cities and "
                 "receives a Great Prophet; no one else can ever research it. A faith of scribes and merchants: its "
                 "temples bring a little gold, its scriptorium and its Book of Pictures much culture.",
        icon="A round disc split by a curved line into a bright golden half and a deep indigo half, a small white "
             "flame rising from the golden side. Gold, indigo and white.",
        rel_brief="Religion button: a sun-like golden disc whose lower part is swallowed by deep indigo darkness, with "
                  "a small bright point of light rising out of the dark half - Light and Darkness mixed. Gold, indigo, "
                  "white; no text.",
        glyph_brief="ONE shape: a small disc half gold, half indigo (diagonal split). Gold on dark. Second picture the "
                    "same with a small gold star at the top right (holy city).",
    ),
    dict(
        rel=SPI, tech='TECH_HZ_SPIRITISM', name='Spiritism', adj='Spiritist', tga=33, era='INDUSTRIAL',
        leaf_under='TECH_HZ_PEDAGOGY TECH_JOURNALISM', col_est=65,
        tech_flavors='FLAVOR_RELIGION:10;FLAVOR_GROWTH:8;FLAVOR_SCIENCE:5',
        spread=15, free_units=1, glob=(1, 0, 1), holy=(0, 1, 3), state=(0, 0, 1),
        movie='Art/Cutscene/Bahai_Generic_Found.nif', movie_sound='AS2D_BUILD_NORDIC_MOVIE', sound='AS2D_BUILD_JEWISH',
        construct='AS2D_BUILD_MORMON',
        rflav=[('RELIGION', 2), ('GROWTH', 3), ('SCIENCE', 1)],
        quote_source='Inscription on the frontispiece of the tomb of Allan Kardec, Pere-Lachaise cemetery, Paris '
                     '(French: "Naitre, mourir, renaitre encore et progresser sans cesse, telle est la Loi"; text per '
                     'French Wikipedia "Allan Kardec", section on the tomb); own translation',
        note='bGlobal leaf, FirstFreeProphet UNIT_PROPHET; Kardec was a teacher of the Pestalozzi school (Pedagogy) '
             'and spread the doctrine in print, above all the monthly Revue spirite from 1858 (Journalism)',
        pedia="Spiritism is the doctrine set out by the French educator Hippolyte Leon Denizard Rivail (1804-1869), a "
              "pupil of Pestalozzi, under the name Allan Kardec. In the 1850s, when table-turning seances were the "
              "fashion of Europe and America, Kardec put questions to spirits through several mediums, compared the "
              "answers and published them as The Spirits' Book on 18 April 1857. He called Spiritism the doctrine "
              "founded on the existence, manifestations and teachings of spirits, and gave it a scientific, a "
              "philosophical and a religious side. Its teaching: one God; the immortal spirit, which lives many lives "
              "on its way to perfection; communication between the living and the spirits through mediums; and "
              "charity as the one condition of salvation. Four more books followed by 1868 and with the first make up "
              "the Codification. The doctrine found its greatest home in Brazil, where the Brazilian Spiritist "
              "Federation was founded in Rio de Janeiro on 2 January 1884 and now unites about ten thousand centres "
              "and institutions. In the 2010 census 3.8 million Brazilians named Spiritism as their religion, and "
              "many more visit its centres.",
        quote='"To be born, to die, to be born again and to progress without ceasing: such is the Law." - Inscription '
              'on the tomb of Allan Kardec, Paris',
        strategy="The first civilization to discover Spiritism founds the Spiritist faith in one of its cities and "
                 "receives a Great Prophet; no one else can ever research it. A faith of study and charity: its "
                 "buildings bring health, education and research rather than gold.",
        icon="An open book lying flat with a small white five-pointed star of light hovering above its pages. Cream "
             "pages, deep blue ground, white light.",
        rel_brief="Religion button: an open book seen from the front, a soft white light rising from its pages like a "
                  "flame. Deep blue, cream and white; no text.",
        glyph_brief="ONE shape: a tiny open book with a white spark above it. White and pale blue on dark. Second "
                    "picture the same with a small gold star at the top right (holy city).",
    ),
    dict(
        rel=GAI, tech='TECH_HZ_GAIANISM', name='Gaianism', adj='Gaian', tga=34, era='INFORMATION',
        leaf_under='TECH_HZ_CONSERVATION_BIOLOGY TECH_ECOLOGY', col_est=88,
        tech_flavors='FLAVOR_RELIGION:10;FLAVOR_GROWTH:8;FLAVOR_CULTURE:5',
        spread=10, free_units=1, glob=(0, 1, 1), holy=(0, 1, 3), state=(0, 0, 1),
        movie='Art/Cutscene/Druid_Generic_Found.nif', movie_sound='AS2D_BUILD_DRUID_MOVIE', sound='AS2D_BUILD_DRUID',
        construct='AS2D_BUILD_DRUID',
        rflav=[('RELIGION', 1), ('GROWTH', 3), ('CULTURE', 1)],
        quote_source='James Lovelock, Gaia: A New Look at Life on Earth (Oxford University Press, 1979), "Introductory" '
                     'chapter (text checked on the marxists.org transcription); the sentence goes on "...capable of '
                     'manipulating the Earth\'s atmosphere..." - the quotation ends it at "entity"',
        note='bGlobal leaf, FirstFreeProphet UNIT_PROPHET; reverence for the Earth as one self-regulating living '
             'system, out of the Gaia hypothesis (Conservation Biology, Ecology); the first faith of the '
             'Information era; differs from the live Transhuman tech Gaia Ecology',
        pedia="Gaianism is reverence for the Earth as one living whole. Its root is a scientific idea. In the 1960s, "
              "while working on ways to detect life on Mars for the Jet Propulsion Laboratory, the British scientist "
              "James Lovelock (1919-2022) began to argue that life does not merely live on the Earth but keeps its "
              "air, oceans and climate fit for itself. He published the Gaia hypothesis in 1972 and, with the "
              "microbiologist Lynn Margulis, in 1974; his neighbour, the novelist William Golding, had suggested the "
              "name of the Greek goddess of the Earth. Lovelock's book Gaia (1979) reached far beyond science. "
              "Scientists argued about the idea for decades, and both its authors denied that the Earth's "
              "self-regulation has a purpose, but many readers made Gaia an object of reverence. Scholars of religion "
              "describe a range from Gaian naturalism, awe before the Earth system with nothing supernatural in it, to "
              "Gaian spirituality, which holds the Earth to be sacred. Gaians have no single church or creed; they "
              "try to honour the Earth, to tread lightly on it and to respect all life, and many hold their Gaian "
              "faith beside another.",
        quote='"The entire range of living matter on Earth, from whales to viruses, and from oaks to algae, could be '
              'regarded as constituting a single living entity." - James Lovelock, Gaia',
        strategy="The first civilization to discover Gaianism founds the Gaian faith in one of its cities and receives a "
                 "Great Prophet; no one else can ever research it. A faith of the living Earth: its buildings bring "
                 "health, food and happiness, and they can only be built on Earth.",
        icon="The whole Earth seen from space, a blue and white globe, held in two cupped green leaves. Blue, white, "
             "leaf green.",
        rel_brief="Religion button: the whole Earth as seen from space, blue oceans and white clouds, ringed by a thin "
                  "green circle of leaves. Blue, white and green; no text.",
        glyph_brief="ONE shape: a small blue globe with a green leaf curling round its lower half. Blue and green on "
                    "dark. Second picture the same with a small gold star at the top right (holy city).",
    ),
]
REL_BY_TECH = dict((r['tech'], r) for r in RELS)
REL = dict((r['rel'], r) for r in RELS)

# ---------------------------------------------------------------- missionaries
# key = Type without UNIT_; art = the live art define whose model is cloned
UNITS = [
    dict(key='HZ_MANICHAEAN_ELECT', rel=MAN, name='Manichaean Elect', monastery='BUILDING_HZ_MANICHAEAN_MONASTERY',
         art='ART_DEF_UNIT_MISSIONARY_ZOROASTRIANISM',
         pedia="The Elect were the inner order of Mani's church, men and women who renounced the world so that the "
               "light within them could be set free. The scholar al-Biruni, who read Mani's books about the year "
               "1000, wrote that Mani forbade them to own anything except food for one day and clothing for one year, "
               "commanded them to fast, to keep from marriage and to give alms, and ordered them continually to "
               "wander about in the world, preaching his doctrines. Their daily meal, prepared by the Hearers, was the "
               "centre of Manichaean worship. Wandering Elect and the merchants who sheltered them carried the faith "
               "from Egypt and Roman Africa across Persia and along the roads of Central Asia to the Uyghur steppe and "
               "to China.",
         strategy="Spreads Manichaeism to a city. Trained in a city with a Manichaean Monastery.",
         icon="A lean wandering preacher in a long pale robe and a tall pale cap, a bound book held to his chest, "
              "dust of the road at his feet. Pale cream, brown, a touch of gold."),
    dict(key='HZ_SPIRITIST_MEDIUM', rel=SPI, name='Spiritist Medium', monastery='BUILDING_HZ_SPIRITIST_STUDY_SOCIETY',
         art='ART_DEF_UNIT_MORMON_MISSIONARY',
         pedia="In Kardec's teaching a medium is any person through whom the spirits can make themselves known, by "
               "writing, by speech or by other signs, and The Mediums' Book (1861) is his manual for the study and "
               "careful use of the gift. Spiritism spread through the circles that formed around mediums, through "
               "public lectures and through books. Its most famous medium was the Brazilian Francisco Candido "
               "Xavier, Chico Xavier (1910-2002), a minor civil servant who published more than 400 books that he "
               "attributed to spirits, beginning a series with Nosso Lar (1944); he lived on his small salary and "
               "gave the royalties to publishers and charities. Spiritists hold that what was received freely must "
               "be given freely: mediums in the centres take no payment.",
         strategy="Spreads Spiritism to a city. Trained in a city with a Spiritist Study Society.",
         icon="A calm figure in a dark nineteenth-century suit seated at a small round table, pen resting on a sheet "
              "of paper, a faint white glow above the page. Black, cream and white."),
    dict(key='HZ_GAIAN_MISSIONARY', rel=GAI, name='Gaian Missionary', monastery='BUILDING_HZ_GAIAN_RETREAT',
         art='ART_DEF_UNIT_DRUID_MISSIONARY',
         pedia="Gaianism has no ordained clergy. It spread through books and lectures, through courses that taught the "
               "science of the Earth system together with practices of attention to nature, and through networks of "
               "communities and activists. In the game its missionaries are the teachers and organisers who carry "
               "that message from city to city: that the rocks, air, waters and living things of the Earth form one "
               "self-regulating system, that people are part of it, and that they owe it care. They work with "
               "slide-talks and seed-swaps rather than sermons, and they ask converts to change how they live more "
               "than what they profess.",
         strategy="Spreads Gaianism to a city on Earth. Trained in a city with a Gaian Retreat.",
         icon="A walker in plain outdoor clothes and a green scarf, a rolled map in one hand and a small seedling in a "
              "pot in the other. Green, earth brown, sky blue."),
]

# ---------------------------------------------------------------- buildings
# tier: TEMPLE / MONASTERY / CATHEDRAL / SHRINE (the live religious tiers) or REG / NW (buildings of the faith's own)
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Manichaeism
B(key='HZ_MANICHAEAN_TEMPLE', tier='TEMPLE', rel=MAN, name='Manichaean Temple',
  eff=[('iHappiness', 1), ('iStateReligionHappiness', 1), ('CommerceChanges', commerce(1, 0, 1))],
  props=[('EDUCATION', 1)],
  summary='+1 happy, +1 with state religion, +1 gold, +1 culture, 1 Priest, +1 education',
  pedia="The Hearers, the lay followers of Mani, met to sing hymns, to pray at fixed hours facing the sun or the moon, "
        "and to confess their faults. Their duties, as al-Biruni recorded them from Mani's own books, were to give a "
        "tenth of their property as alms, to fast one day in seven, to live with one spouse, and to befriend the Elect "
        "and keep them from all trouble. In the meeting place the Hearers brought the food that the Elect ate at their "
        "one daily meal, a rite believed to free the light held in it. Many Hearers were merchants, and their houses "
        "of prayer stood along the trade routes from Syria to China.",
  strategy="The basic Manichaean building: happiness, a Priest, and a little gold from the Hearers' alms.",
  icon="A modest whitewashed hall with a small dome, a golden sun disc painted above its arched door. White, gold, "
       "sky blue.")
B(key='HZ_MANICHAEAN_MONASTERY', tier='MONASTERY', rel=MAN, name='Manichaean Monastery',
  eff=[('HealUnitCombatTypes', heal_people(2)), ('CommerceChanges', commerce(0, 0, 2)), ('CommerceModifiers', commerce(0, 2))],
  props=[('EDUCATION', 2)],
  summary='+2 culture, +2 percent research, heals people, +2 education; trains the Manichaean Elect',
  pedia="Wandering was the rule of the Elect, but communities of them settled where the faith was strong: houses of "
        "the Elect are recorded in Rome by the early fourth century. The best known is the Manichaean monastery of "
        "Qocho near Turfan, capital of the West Uyghur kingdom, where the faith had the support of the Uyghur rulers "
        "from the late eighth century. A charter in Old Uyghur that regulated the administration of the monastery, "
        "its estates and its income survives, and the German Turfan expeditions of the early twentieth century found "
        "in the ruins of Qocho the painted books and banners of its community.",
  strategy="Trains the Manichaean Elect, the missionaries of the faith, and adds culture and some research.",
  icon="A mud-brick cloister with a vaulted gateway on a desert oasis, poplar trees behind, a painted banner hanging "
       "at the gate. Ochre, poplar green, red and gold.")
B(key='HZ_BEMA_HALL', tier='CATHEDRAL', rel=MAN, name='Bema Hall',
  eff=[('iHappiness', 1), ('iStateReligionHappiness', 2), ('CommerceModifiers', commerce(0, 0, 2)),
       ('BonusHappinessChanges', bonus_happy('BONUS_INCENSE', 1))],
  gates=[('PrereqOrBuildings', blist(COUNCIL)), ('PrereqInCityBuildings', blist(['BUILDING_HZ_MANICHAEAN_TEMPLE']))],
  props=[('EDUCATION', 4)],
  summary='+1 happy, +2 with state religion, +2 percent culture, 2 Priests, +1 happy with incense, +4 education',
  pedia="The great feast of the Manichaean year was the Bema, named after the raised throne, the bema, that was set "
        "up for it. It commemorated the death of Mani and celebrated him as saviour; the throne is thought to have "
        "stood empty, for Mani was believed to be present in spirit, and the feast seems to have included a general confession of sins. Hymns written "
        "for the feast survive in Coptic in the Manichaean Psalm-Book found in Egypt, and a painted leaf from Qocho "
        "shows the Elect gathered before the throne. A hall large enough for the whole community of a city to keep "
        "the feast together was the cathedral of the faith.",
  strategy="The great hall of a Manichaean city: happiness and culture. Needs a Manichaean Temple and a city "
           "council.",
  icon="A raised five-stepped throne draped in white and gold standing empty under a painted canopy, lamps on either "
       "side. White, gold and deep blue.")
B(key='HZ_CAOAN_TEMPLE', tier='SHRINE', rel=MAN, name="Cao'an Temple",
  eff=[('CommerceChanges', commerce(0, 0, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  props=[],
  summary='holy-city shrine: +4 culture (doubling over time), 3 Priests, gold from every Manichaean city in the world',
  pedia="Cao'an, the Thatched Nunnery, stands on the southern slope of Huabiao Hill near Jinjiang in Fujian, about 50 "
        "kilometres south of Quanzhou. It is said to have begun as a straw hut in the twelfth century and was rebuilt "
        "in stone in 1339, under the Yuan dynasty. In its hall sits a statue carved from the living rock and given by "
        "a local believer in the same year: Mani, whom Chinese Manichaeans called the Buddha of Light, with long "
        "straight hair, a beard and his hands resting palms up. A stone of 1445 urged the faithful to remember "
        "Purity, Light, Power and Wisdom. When the faith had been forgotten, the temple was taken for a Buddhist one. "
        "Long held to be the only Manichaean temple to survive, it is part of the World Heritage site of Quanzhou.",
  strategy="The holy shrine of Manichaeism, built by a Great Prophet in the holy city. Every city of the faith in the "
           "world adds to its owner's treasury.",
  icon="A small stone temple hall with a curved Chinese roof on a green hillside, a seated stone figure with long "
       "hair visible through the open door. Grey stone, roof-tile red, hillside green.",
  splash="A small granite hall with sweeping eaves on a green slope above the plain of Jinjiang. Through the open door "
         "the seated statue of Mani as the Buddha of Light, carved from the rock in greys and pale greens, hair over "
         "his shoulders, hands palms up. Warm southern light, incense smoke.")
B(key='HZ_MANICHAEAN_SCRIPTORIUM', tier='REG', rel=MAN, name='Manichaean Scriptorium',
  eff=[('CommerceChanges', commerce(0, 1, 3)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)]))],
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_MANICHAEAN_MONASTERY'])),
         ('PrereqBonuses', bonuses(['BONUS_SCROLLS', 'BONUS_PAPER', 'BONUS_BOOKS']))],
  props=[('EDUCATION', 3)],
  summary='+3 culture, +1 research, 1 Artist, +3 education; needs a Manichaean Monastery and scrolls, paper or books',
  pedia="Mani wrote his scriptures himself, and his church copied them with great care: Manichaean books were famous "
        "for their fine script and their paintings. The faith even had its own alphabet, the Manichaean script, in "
        "which its scribes wrote Middle Persian, Parthian, Sogdian and other languages. Leaves of illuminated books "
        "of the eighth and ninth centuries, painted on both sides with figures, flowers and gold, were found in the "
        "ruins of Qocho near Turfan by the German expeditions of the early twentieth century and are kept in Berlin. "
        "Later Persian writers honoured Mani above all as a painter, and a historian praised the miniature painter "
        "Behzad for his Mani-like brush.",
  strategy="A workshop of Manichaean books: culture, some research and an Artist. Needs a Manichaean Monastery and "
           "scrolls, paper or books.",
  icon="A single manuscript leaf with neat lines of script and a small painted scene of white-robed figures in a "
       "frame of red flowers and gold. Cream, red, gold, dark ink.")
B(key='HZ_ARZHANG', tier='NW', rel=MAN, name='Arzhang',
  eff=[('CommerceChanges', commerce(0, 0, 6)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_MANICHAEAN_SCRIPTORIUM', (0, 0, 1)),
                                              ('BUILDING_HZ_MANICHAEAN_TEMPLE', (0, 0, 1))]))],
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_MANICHAEAN_SCRIPTORIUM']))],
  gp=('UNIT_ARTIST', 2), props=[('EDUCATION', 3)],
  summary='National Wonder: +6 culture, +1 culture in every Manichaean Temple and Scriptorium, +2 Great Artist points',
  pedia="The Arzhang, the Book of Pictures, was one of the holy books of Manichaeism: Mani painted it himself so that "
        "the history of Light and Darkness could be seen as well as read, and its pictures were part of the "
        "scripture. Its Parthian name meant simply the Picture. The original is lost, but copies were made for "
        "centuries; one was recorded in the library of Ghazni in 1092. In Persian and Islamic tradition Mani became "
        "Mani the Painter, and a legend told that he had brought the book down from heaven. Painted leaves from Qocho "
        "and silk paintings of the Yuan dynasty in southern China, among them a Manichaean diagram of the universe, "
        "show how such pictures were used to teach the faith.",
  strategy="Keep the Book of Pictures in a city with a Manichaean Scriptorium: culture there, a little more culture "
           "in every Manichaean Temple and Scriptorium, and Great Artists.",
  icon="A large open book whose two pages are filled with a painted cosmos: a golden realm of light above, a dark "
       "realm below, small figures between. Gold, indigo, vermilion.",
  splash="A great book lying open on a reading stand in a lamp-lit hall, its double page painted with the Manichaean "
         "cosmos: the shining realm of Light in gold above, the dark realm in indigo below, ships of light sailing "
         "between them. Rich, jewel-like colours.")

# ------------------------------------------------------------------ Spiritism
B(key='HZ_SPIRITIST_CENTER', tier='TEMPLE', rel=SPI, name='Spiritist Center',
  eff=[('iHappiness', 1), ('iHealth', 1), ('iStateReligionHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('EDUCATION', 1)],
  summary='+1 happy, +1 health, +1 with state religion, +1 culture, 1 Priest, +1 education',
  pedia="The Spiritist center is the basic unit of the movement: a non-profit association of volunteers, often in a "
        "plain hall or an ordinary house. On its evenings people come to hear a public lecture on the Gospel as "
        "Kardec read it, to study his books in groups, to receive the pass, a laying-on of hands that Spiritists "
        "believe passes healing fluid, and to ask for spiritual help. "
        "Around many centers grew the charities for which Brazilian Spiritism is known: soup kitchens, daycare, "
        "schools, homes for the old and for orphans. Nothing is charged: Spiritists hold that what was received "
        "freely must be given freely.",
  strategy="The basic Spiritist building: happiness, health from the pass and from charity, and a Priest.",
  icon="A plain one-storey house with a covered porch and a simple sign-board, people entering, a warm light in the "
       "windows. White walls, blue shutters, warm yellow light.")
B(key='HZ_SPIRITIST_STUDY_SOCIETY', tier='MONASTERY', rel=SPI, name='Spiritist Study Society',
  eff=[('HealUnitCombatTypes', heal_people(2)), ('CommerceChanges', commerce(0, 1, 2)), ('CommerceModifiers', commerce(0, 2))],
  gates=[('PrereqBonuses', bonuses(['BONUS_PAPER', 'BONUS_BOOKS']))],
  props=[('EDUCATION', 3)],
  summary='+1 research, +2 culture, +2 percent research, heals people, +3 education; trains the Spiritist Medium',
  pedia="Kardec meant Spiritism to be studied, not merely believed. In April 1858 he founded in Paris the Parisian "
        "Society for Spiritist Studies, authorized by the police prefect, which met each week to hold sessions with "
        "mediums, to examine their messages critically and to discuss them; he printed its rules in The Mediums' "
        "Book. In January of the same year he had begun the monthly Revue spirite, which he edited until his death "
        "and which is still published today. Study groups of this kind, reading the Codification chapter by chapter, "
        "remain the school of the movement and the place where its mediums are trained.",
  strategy="Trains the Spiritist Medium, the missionary of the faith, and adds research and culture. Needs paper or "
           "books.",
  icon="A long table under a gaslight, open books and a notebook on it, a quill and an inkwell, empty chairs drawn "
       "up. Dark wood, cream paper, gaslight yellow.")
B(key='HZ_SPIRITIST_FEDERATION_HOUSE', tier='CATHEDRAL', rel=SPI, name='Spiritist Federation House',
  eff=[('iHappiness', 1), ('iStateReligionHappiness', 2), ('CommerceModifiers', commerce(0, 0, 2)),
       ('BonusHappinessChanges', bonus_happy('BONUS_INCENSE', 1))],
  gates=[('PrereqOrBuildings', blist(COUNCIL)), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SPIRITIST_CENTER']))],
  props=[('EDUCATION', 4)],
  summary='+1 happy, +2 with state religion, +2 percent culture, 2 Priests, +4 education',
  pedia="Spiritism has no clergy and no pope; its centers join together in federations. The Brazilian Spiritist "
        "Federation was founded in Rio de Janeiro on 2 January 1884 and today brings together about ten thousand "
        "Spiritist institutions; each Brazilian state has a federation of its own. The federations train lecturers "
        "and teachers, publish books, hold congresses and keep the teaching close to the Codification. Beyond "
        "Brazil, the International Spiritist Council was constituted in Madrid on 28 November 1992 and holds a World "
        "Spiritist Congress every three years. A federation house is the meeting hall, school and office of such a "
        "union.",
  strategy="The great Spiritist house of a city: happiness, culture and education. Needs a Spiritist Center and a "
           "city council.",
  icon="A broad three-storey building with a pillared entrance and wide steps, a banner with an open-book emblem "
       "over the door. White stone, blue, gold.")
B(key='HZ_TOMB_OF_ALLAN_KARDEC', tier='SHRINE', rel=SPI, name='Tomb of Allan Kardec',
  eff=[('CommerceChanges', commerce(0, 0, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  props=[],
  summary='holy-city shrine: +4 culture (doubling over time), 3 Priests, gold from every Spiritist city in the world',
  pedia="Allan Kardec died in Paris on 31 March 1869 and lies, with his wife Amelie Boudet, in the 44th division of "
        "the Pere-Lachaise cemetery. His tomb is a dolmen of rough granite slabs sheltering a bronze bust of him. "
        "Over it is carved the summary of his teaching: To be born, to die, to be born again and to progress without "
        "ceasing, such is the Law; under the bust a second inscription states that every intelligent effect has an "
        "intelligent cause. It is one of the most visited graves of the cemetery and the one most covered in "
        "flowers, brought by Spiritists from Brazil and the whole world. Many visitors lay a hand on the bust and "
        "make a wish, a custom the cemetery discourages.",
  strategy="The holy shrine of Spiritism, built by a Great Prophet in the holy city. Every city of the faith in the "
           "world adds to its owner's treasury.",
  icon="A dolmen of three rough grey granite slabs with a bronze bust beneath the capstone, heaped with fresh "
       "flowers. Granite grey, bronze, bright flower colours.",
  splash="A quiet autumn path in Pere-Lachaise: the granite dolmen of Allan Kardec with the bronze bust of a bearded "
         "man beneath its capstone, carved letters on the front, its base buried in bouquets of fresh flowers. Soft "
         "grey light, gold leaves.")
B(key='HZ_SPIRITIST_HOSPITAL', tier='REG', rel=SPI, name='Spiritist Hospital', tech='TECH_MEDICINE',
  eff=[('iHealth', 2), ('iHappiness', 1), ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SPIRITIST_CENTER']))],
  props=[],
  summary='+2 health, +1 happy, 1 Doctor; needs Medicine and a Spiritist Center',
  pedia="In the twentieth century Brazilian Spiritists founded dozens of psychiatric hospitals that joined ordinary "
        "medical treatment with voluntary spiritual care: lectures, prayer for the sick and the pass. The physician "
        "Adolfo Bezerra de Menezes, president of the Brazilian Spiritist Federation, had argued in his book A "
        "Loucura sob Novo Prisma that mental illness should be seen from a new angle, and many hospitals were built "
        "by Spiritist societies and staffed partly by volunteers. A study of six of the leading ones, published in "
        "2012, found doctors, nurses and psychologists working beside volunteers, and called for more research into "
        "what the spiritual part of the care achieves.",
  strategy="Health, happiness and a Doctor. Needs Medicine and a Spiritist Center in the city.",
  icon="A low white hospital pavilion among trees, a red cross on the gable and a small open-book emblem beside it. "
       "White, red, garden green.")
B(key='HZ_SPIRITIST_PUBLISHING_HOUSE', tier='NW', rel=SPI, name='Spiritist Publishing House',
  eff=[('CommerceChanges', commerce(0, 2, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SPIRITIST_CENTER', (0, 0, 1)),
                                              ('BUILDING_HZ_SPIRITIST_STUDY_SOCIETY', (0, 1))]))],
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SPIRITIST_STUDY_SOCIETY'])),
         ('PrereqBonuses', bonuses(['BONUS_PAPER', 'BONUS_BOOKS']))],
  gp=('UNIT_PROPHET', 2), props=[('EDUCATION', 3)],
  summary='National Wonder: +2 research, +4 culture; +1 culture in every Spiritist Center, +1 research in every Study '
          'Society; +2 Great Prophet points',
  pedia="Spiritism has always been a faith of the printed page. Kardec published his books himself, with the help of "
        "publishers in Paris, and carried the movement with his monthly Revue spirite. In Brazil the Spiritist "
        "federations became great publishers. Their best seller after Kardec's own works is Nosso Lar (1944), a "
        "book that the medium Chico Xavier attributed to the spirit of a doctor, which has sold nearly two million "
        "copies; Xavier gave the royalties of his more than 400 books away. Cheap editions of the Codification, "
        "children's books and magazines go out from such houses to the centers of a whole country.",
  strategy="The press of a Spiritist nation: research and culture here and in every Spiritist Center and Study "
           "Society, and Great Prophets. Needs a Spiritist Study Society and paper or books.",
  icon="A stack of freshly bound books beside a printing press, the top book open-book emblem in gold on blue cloth. "
       "Blue cloth, gold, iron black.",
  splash="A busy print hall: rotary presses running, stacks of blue-bound books on long tables, workers packing "
         "parcels addressed to towns across a country; a portrait of a bearded nineteenth-century scholar on the wall. "
         "Warm electric light.")

# ------------------------------------------------------------------ Gaianism
B(key='HZ_GAIAN_CIRCLE', tier='TEMPLE', rel=GAI, name='Gaian Circle',
  eff=[('iHappiness', 1), ('iHealth', 1), ('iStateReligionHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('EDUCATION', 1)],
  summary='+1 happy, +1 health, +1 with state religion, +1 culture, 1 Priest, +1 education',
  pedia="Gaians who share their reverence for the Earth meet in circles rather than in churches, often outdoors in a "
        "park, a wood or a garden. Their rituals are young and mostly home-made: silence and attention to the living "
        "things of a place, readings, seasonal festivals, and ceremonies such as the Council of All Beings, first "
        "held by rainforest activists in Australia in 1985, in which each participant speaks for another species "
        "or a part of the land. The scholar of religion Bron Taylor counts such rites, grown out of the radical "
        "environmental movement, among the forms of what he calls dark green religion. A Gaian circle is the "
        "gathering place of such a group in a city.",
  strategy="The basic Gaian building: happiness, health and a Priest. Earth only.",
  icon="A ring of standing logs as benches in a clearing among young trees, a small bowl of water and a stone in the "
       "middle. Leaf green, warm wood, blue water.")
B(key='HZ_GAIAN_RETREAT', tier='MONASTERY', rel=GAI, name='Gaian Retreat',
  eff=[('HealUnitCombatTypes', heal_people(2)), ('CommerceChanges', commerce(0, 1, 2)), ('CommerceModifiers', commerce(0, 2))],
  props=[('EDUCATION', 3)],
  summary='+1 research, +2 culture, +2 percent research, heals people, +3 education; trains the Gaian Missionary',
  pedia="Where Gaians wish to learn, they go on retreat: to residential colleges and centres in the countryside "
        "where the science of the Earth is taught together with practices of attention to nature, and where students "
        "grow and cook their own food. A model is Schumacher College on the Dartington estate in Devon, opened in "
        "1991; James Lovelock himself taught on its first course, and from 1998 it offered, with the University of "
        "Plymouth, a master's degree in holistic science that included Gaia theory. Such retreats train the teachers "
        "who carry the Gaian view of the Earth further.",
  strategy="Trains the Gaian Missionary and adds research and culture. Earth only.",
  icon="A long low timber house with a turf roof at the edge of a wood, vegetable beds in front. Timber brown, turf "
       "green, sky blue.")
B(key='HZ_GAIAN_ASSEMBLY', tier='CATHEDRAL', rel=GAI, name='Gaian Assembly',
  eff=[('iHappiness', 1), ('iStateReligionHappiness', 2), ('CommerceModifiers', commerce(0, 0, 2)), ('iHealth', 1)],
  gates=[('PrereqOrBuildings', blist(COUNCIL)), ('PrereqInCityBuildings', blist(['BUILDING_HZ_GAIAN_CIRCLE']))],
  props=[('EDUCATION', 4)],
  summary='+1 happy, +1 health, +2 with state religion, +2 percent culture, 2 Priests, +4 education',
  pedia="Where Gaianism grows large in a city, a single circle is no longer enough. Its followers can be expected to "
        "build what other young movements have built before them: a common hall for lectures, festivals and "
        "ceremonies, open to the sky where the climate allows, built of local and living materials, heated by the "
        "sun and fed by its own garden, with a library of the Earth sciences beside the meeting room. It is the "
        "cathedral of a faith that has no clergy, run by the assembly of its members.",
  strategy="The great Gaian hall of a city: happiness, health, culture and education. Needs a Gaian Circle and a city "
           "council. Earth only.",
  icon="A round hall with a living green roof and wide glass walls, solar panels along its southern edge, a large "
       "tree growing through an open courtyard at its centre. Green, glass blue, warm timber.")
B(key='HZ_SANCTUARY_OF_THE_LIVING_EARTH', tier='SHRINE', rel=GAI, name='Sanctuary of the Living Earth',
  eff=[('CommerceChanges', commerce(0, 0, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)), ('iAreaHealth', 1)],
  props=[],
  summary='holy-city shrine: +4 culture (doubling over time), +1 health in every city of the continent, 3 Priests, '
          'gold from every Gaian city in the world',
  pedia="The sacred image of Gaianism is a photograph: the whole Earth seen from space. Earthrise, taken from lunar "
        "orbit by the crew of Apollo 8 on 24 December 1968, and the Blue Marble, taken by the crew of Apollo 17 on 7 "
        "December 1972, showed the planet as one small, bright, living thing, and they became the emblems of the "
        "environmental movement. A holy place of the faith can be expected to be built around that sight: a "
        "sanctuary in the holy city where the living Earth is shown as the satellites see it, its clouds, currents, "
        "forests and ice changing hour by hour, surrounded by a garden of the region's own wild plants. Pilgrims come "
        "to sit in silence before the planet that holds them.",
  strategy="The holy shrine of Gaianism, built by a Great Prophet in the holy city: culture, health for the whole "
           "continent, and gold from every Gaian city in the world.",
  icon="A domed hall with a great glowing globe of the Earth hanging under its open oculus, wild grasses around its "
       "base. Deep blue, white cloud, meadow green.",
  splash="Inside a quiet circular sanctuary: a huge suspended globe of the living Earth glows in the half-dark, its "
         "clouds and oceans slowly moving, the curve of the planet's edge lit by the sun; visitors sit on low wooden "
         "benches around it, and through the open roof the evening sky shows. Blues, whites, warm wood.")
B(key='HZ_NATURAL_BURIAL_GROUND', tier='REG', rel=GAI, name='Natural Burial Ground',
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_GAIAN_CIRCLE']))],
  props=[],
  summary='+1 health, +1 happy, +1 culture; needs a Gaian Circle',
  pedia="Many who see themselves as part of the living Earth want to return to it plainly when they die. In a "
        "natural burial the body is not embalmed and is laid in a shroud or a coffin that rots away, without a vault, "
        "so that it can return to the soil; a tree or wild flowers often take the place of a headstone, and the land "
        "becomes woodland or meadow. The first woodland burial ground in Britain opened at Carlisle Cemetery in 1993, "
        "and a green burial site followed in South Carolina in 1998; there are now hundreds. Natural burial is not a "
        "Gaian invention, but it expresses Gaian belief as clearly as any rite.",
  strategy="A quiet meadow of graves: health, happiness and a little culture. Needs a Gaian Circle. Earth only.",
  icon="A sunny meadow of tall wild flowers with young trees, a mown path leading through it, no headstones, a "
       "simple wooden bench. Meadow green, flower yellow and purple.")
B(key='HZ_GAIAN_ECOVILLAGE', tier='REG', rel=GAI, name='Gaian Ecovillage',
  eff=[('YieldChanges', yields(1)), ('iHealth', 1), ('CommerceChanges', commerce(0, 0, 1))],
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_GAIAN_CIRCLE']))],
  props=[],
  summary='+1 food, +1 health, +1 culture; needs a Gaian Circle',
  pedia="An ecovillage is a community that tries to live within what its land can give, and to give back more than it "
        "takes. Such communities joined together in 1991, when a Danish charity named Gaia Trust brought their "
        "representatives together in Denmark; from that meeting grew the Global Ecovillage Network, which held its "
        "first international conference at Findhorn in Scotland in 1995 and has had consultative status at the "
        "United Nations since 2001. Gaians are among their founders and members: here the faith becomes a way of "
        "building houses, growing food and sharing land.",
  strategy="A community that lives on what its land gives: food, health and a little culture. Needs a Gaian Circle. "
           "Earth only.",
  icon="A cluster of round straw-bale houses with green roofs around a vegetable garden and a small wind turbine. "
       "Straw yellow, roof green, sky blue.")

# ---------------------------------------------------------------- hints
HINTS = [
    "Manichaeism, Spiritism and Gaianism are founded, like every religion, only by the first civilization to discover "
    "their technology - and nobody else can research it afterwards.",
    "The holy shrines of the three new faiths (Cao'an Temple, the Tomb of Allan Kardec and the Sanctuary of the "
    "Living Earth) can only be built by a Great Prophet in the faith's holy city.",
]

# ====================================================================================== EMIT
TIER = {
    'TEMPLE': dict(special='SPECIALBUILDING_TEMPLE', rc=2, priests=1, asset=4),
    'MONASTERY': dict(special='SPECIALBUILDING_MONASTERY', rc=1, priests=0, asset=3),
    'CATHEDRAL': dict(special='SPECIALBUILDING_CATHEDRAL', rc=3, priests=2, asset=6),
    'SHRINE': dict(special=None, rc=1, priests=3, asset=8),
    'REG': dict(special=None, rc=0, priests=0, asset=4),
    'NW': dict(special=None, rc=0, priests=0, asset=6),
}


def bcost(e):
    """Religious buildings cost the house table at the founding technology's cost column (as the live faiths:
    Jain 270 at 39, Baha'i 630 at 62, Cao Dai 950 at 72); x2 for the National Wonders; a building with its own
    PrereqTech is costed at that technology. Shrines have no iCost (built by the Great Prophet)."""
    if e['tier'] == 'SHRINE':
        return None
    if e.get('tech'):
        col = LIVE_COLS[e['tech']]
    else:
        col = cost_col(REL[e['rel']]['tech'])[0]
    return COST_BASE[col] * (2 if e['tier'] == 'NW' else 1)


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


def entry(kind, L):
    out = ['\t\t<%s>' % kind]
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</%s>' % kind)
    return out


def building_xml(e):
    t = 'BUILDING_' + e['key']
    tier = TIER[e['tier']]
    r = REL[e['rel']]
    L = [('Type', t)]
    if tier['special']:
        L.append(('SpecialBuildingType', tier['special']))
    if e['tier'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', 'ADVISOR_RELIGION'), ('ArtDefineTag', 'ART_DEF_' + t)]
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
    if e['tier'] in ('SHRINE', 'NW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    if e['tier'] == 'SHRINE':
        L += [('HolyCity', r['rel']), ('ReligionType', r['rel']), ('GlobalReligionCommerce', r['rel']),
              ('GreatPeopleUnitType', 'UNIT_PROPHET'), ('iGreatPeopleRateChange', 1), ('bNukeImmune', 1),
              ('iConquestProb', 100), ('iMaintenanceModifier', -10)]
    else:
        L += [('ReligionType', r['rel']), ('PrereqReligion', r['rel'])]
        if e.get('tech'):
            L.append(('PrereqTech', e['tech']))
        L += e.get('gates', [])
        L += [('bNeverCapture', 1), ('iCost', bcost(e)), ('iCostSizeModifier', 1), ('iCostCountModifier', 1),
              ('iCostMaterialsModifier', 1), ('iCostComplexityModifier', 1)]
    L.append(('fVisibilityPriority', 1))
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', tier['asset']))
    if tier['rc']:
        L.append(('ReligionChanges', relchange(r['rel'], tier['rc'])))
    sp = ([('SPECIALIST_PRIEST', tier['priests'])] if tier['priests'] else [])
    if sp:
        L.append(('SpecialistCounts', specialists(sp)))
    L.append(('ConstructSound', r['construct']))
    L.append(('Flavors', flavors([('RELIGION', 10)] if e['tier'] in ('TEMPLE', 'MONASTERY', 'CATHEDRAL', 'SHRINE')
                                 else [('RELIGION', 6), ('CULTURE', 4)])))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    # merge SpecialistCounts given in eff with the priests (one block only)
    merged, spec_extra = [], []
    for tag, v in L:
        if tag == 'SpecialistCounts':
            spec_extra += v[1]
            continue
        merged.append((tag, v))
    if spec_extra:
        idx = [i for i, (tg, _) in enumerate(merged) if tg == 'ConstructSound'][0]
        merged.insert(idx, ('SpecialistCounts', ('raw', spec_extra)))
    return entry('BuildingInfo', merged)


def religion_xml(r):
    t = r['tech']
    n = t[len('TECH_HZ_'):].lower()
    L = [('Type', r['rel']), ('Description', 'TXT_KEY_' + t), ('Adjective', 'TXT_KEY_' + t + '_ADJECTIVE'),
         ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('TechPrereq', t),
         ('FreeUnit', 'UNIT_' + [u for u in UNITS if u['rel'] == r['rel']][0]['key']),
         ('iFreeUnits', r['free_units']), ('iSpreadFactor', r['spread']), ('iTGAIndex', r['tga']),
         ('GlobalReligionCommerces', commerce3(*r['glob'], tag='iGlobalReligionCommerce')),
         ('HolyCityCommerces', commerce3(*r['holy'], tag='iHolyCityCommerce')),
         ('StateReligionCommerces', commerce3(*r['state'], tag='iStateReligionCommerce')),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_rel_%s.dds' % n),
         ('TechButton', 'Art/Interface/Buttons/Horizons/hz_tech_%s.dds' % n),
         ('GenericTechButton', 'Art/Interface/Buttons/Horizons/hz_rel_%s.dds' % n),
         ('MovieFile', r['movie']), ('MovieSound', r['movie_sound']), ('Sound', r['sound']),
         ('Flavors', flavors(r['rflav']))]
    return entry('ReligionInfo', L)


def unit_xml(u):
    t = 'UNIT_' + u['key']
    L = [('Type', t), ('Special', 'SPECIALUNIT_PEOPLE'), ('Capture', t), ('Combat', 'UNITCOMBAT_MISSIONARY'),
         ('SubCombatTypes', ('raw', [('SubCombatType', 'UNITCOMBAT_' + s) for s in (
             'PACIFIST', 'CIVILIAN', 'SPECIES_HUMAN', 'MOTILITY_FOOT', 'QUALITY_SUPERIOR', 'GROUP_PARTY', 'SIZE_MEDIUM',
             'HEALS_AS_PEOPLE')])),
         ('Domain', 'DOMAIN_LAND'), ('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]),
         ('DefaultUnitAI', 'UNITAI_MISSIONARY'),
         ('UnitAIs', ('raw', [('UnitAI', [('UnitAIType', 'UNITAI_MISSIONARY'), ('bUnitAI', 1)])])),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         ('Advisor', 'ADVISOR_RELIGION'),
         ('ReligionSpreads', ('raw', [('ReligionSpread', [('ReligionType', u['rel']), ('iReligionSpread', 80)])])),
         ('PrereqReligion', u['rel']), ('PrereqAndBuildings', blist([u['monastery']])),
         ('iCost', 110), ('iAdvancedStartCost', -1), ('iMoves', 2), ('iAsset', 1),
         ('UnitMeshGroups', [('iGroupSize', 1), ('fMaxSpeed', 1.75), ('fPadTime', 1), ('iMeleeWaveSize', 1),
                             ('iRangedWaveSize', 0),
                             ('UnitMeshGroup', [('iRequired', 1), ('EarlyArtDefineTag', 'ART_DEF_' + t)])]),
         ('FormationType', 'FORMATION_TYPE_DEFAULT')]
    return entry('UnitInfo', L)


def live_unit_art():
    p = os.path.join(MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Unit.xml')
    t = io.open(p, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)
    out = {}
    for m in re.finditer(r'(\t*)<UnitArtInfo>(.*?)</UnitArtInfo>', t, re.S):
        ty = re.search(r'<Type>(.*?)</Type>', m.group(2)).group(1)
        out[ty] = m.group(2)
    return out


def unit_art_xml(u, live):
    body = live[u['art']]
    t = 'ART_DEF_UNIT_' + u['key']
    body = re.sub(r'<Type>.*?</Type>', '<Type>%s</Type>' % t, body, count=1)
    body = re.sub(r'<Button>.*?</Button>', '<Button>Art/Interface/Buttons/Horizons/hz_%s.dds</Button>'
                  % u['key'][len('HZ_'):].lower(), body, count=1)
    body = re.sub(r'[ \t]+\n', '\n', body).rstrip()
    lines = [ln for ln in body.split('\n') if ln.strip()]
    return (['\t\t<!-- %s: clone of %s, new Type and Button only -->' % (u['name'], u['art']), '\t\t<UnitArtInfo>'] +
            ['\t\t\t' + ln.strip() if not ln.startswith('\t\t\t') else ln for ln in lines] + ['\t\t</UnitArtInfo>'])


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for r in RELS:
        b = 'TXT_KEY_' + r['tech']
        out += [(b, r['name']), (b + '_ADJECTIVE', r['adj']), (b + '_PEDIA', r['pedia']), (b + '_QUOTE', r['quote']),
                (b + '_STRATEGY', r['strategy'])]
    for u in UNITS:
        b = 'TXT_KEY_UNIT_' + u['key']
        out += [(b, u['name']), (b + '_PEDIA', u['pedia'])]   # live UnitInfos carry no <Strategy>
    for e in SPEC:
        b = 'TXT_KEY_BUILDING_' + e['key']
        out += [(b, e['name']), (b + '_PEDIA', e['pedia']), (b + '_STRATEGY', e['strategy'])]
    return out


HEAD = "<?xml version='1.0' encoding='UTF-8'?>"


def main():
    xml = [HEAD, '<!-- Horizons module, batch FB (round 8 "Crescendo"): three religions - Manichaeism (TGA 32), '
                 'Spiritism (TGA 33), Gaianism (TGA 34). Generated by _work/gen_fb.py -->',
           '<Civ4ReligionInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<ReligionInfos>']
    for r in RELS:
        xml += religion_xml(r)
    xml += ['\t</ReligionInfos>', '</Civ4ReligionInfo>', '']
    write(os.path.join(FB, 'Modules', 'Horizons', 'Horizons_FB_CIV4ReligionInfo.xml'), '\n'.join(xml))

    xml = [HEAD, '<!-- Horizons module, batch FB: the buildings of Manichaeism, Spiritism and Gaianism (temple, monastery, '
                 'cathedral, holy-city shrine, two of their own each). Generated by _work/gen_fb.py -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(FB, 'Modules', 'Horizons', 'Horizons_FB_CIV4BuildingInfos.xml'), '\n'.join(xml))

    xml = [HEAD, '<!-- Horizons module, batch FB: the missionaries of the three new religions. Generated by _work/gen_fb.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u in UNITS:
        xml += unit_xml(u)
    xml += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(FB, 'Modules', 'Horizons', 'Horizons_FB_CIV4UnitInfos.xml'), '\n'.join(xml))

    live = live_unit_art()
    xml = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch FB: missionary art defines. Every model, animation and shadow is an existing one; '
           'only the buttons are new. Generated by _work/gen_fb.py -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u in UNITS:
        xml += unit_art_xml(u, live)
    xml += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(FB, 'Modules', 'Horizons', 'Horizons_FB_CIV4ArtDefines_Unit.xml'), '\n'.join(xml))

    shrines = ['BUILDING_' + e['key'] for e in SPEC if e['tier'] == 'SHRINE']
    xml = [HEAD, '<!-- Horizons module, batch FB: the Great Prophet spreads the three new religions and builds their '
                 'holy-city shrines. Merge entry (Type + ReligionSpreads + Buildings + restated FormationType), the form '
                 'of ENGINE_FACTS_R8_FAITH 6.1 step 5; both lists are united with the live ones. Generated by '
                 '_work/gen_fb.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    xml += entry('UnitInfo', [
        ('Type', 'UNIT_PROPHET'),
        ('ReligionSpreads', ('raw', [('ReligionSpread', [('ReligionType', r['rel']), ('iReligionSpread', 100)])
                                     for r in RELS])),
        ('Buildings', blist(shrines)),
        ('FormationType', 'FORMATION_TYPE_DEFAULT')])
    xml += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(FB, 'Modules', 'Horizons', 'zDepend_Horizons_FB_CIV4UnitInfos.xml'), '\n'.join(xml))

    txt = [HEAD, '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                 'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(FB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FB_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tname\tera\tleaf_under\tadvisor\tflavors\teffects\tquote_source\tnote']   # effects empty (weave emit)
    for r in RELS:
        col, src = cost_col(r['tech'])
        rows.append('\t'.join((r['tech'], r['name'], r['era'], r['leaf_under'], 'ADVISOR_RELIGION', r['tech_flavors'], '',
                               r['quote_source'], '%s; founds %s (TGA %d); building costs use cost_col %d (%s)'
                               % (r['note'], r['rel'], r['tga'], col, src))))
    write(os.path.join(FB, 'techs_FB.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for r in RELS:
        n = r['tech'][len('TECH_HZ_'):].lower()
        art.append('\t'.join(('hz_tech_' + n, 'icon', r['name'] + ' (technology)',
                              r['icon'] + ' One bold object that reads at 48 pixels; no text.')))
        art.append('\t'.join(('hz_rel_' + n, 'icon', r['name'] + ' (religion button)',
                              r['rel_brief'] + ' Also needed as the greyed twin hz_rel_%s_D.dds (the religion advisor '
                              'shows it for an unfounded faith).' % n)))
        art.append('\t'.join(('hz_rel_' + n, 'glyph', r['name'] + ' (font glyph, TGA %d: cells %d and %d)'
                              % (r['tga'], 8550 + 2 * r['tga'], 8551 + 2 * r['tga']), r['glyph_brief'] +
                              ' Both textures (GameFont 20 px, GameFont_75 16 px); look at the live religion row first.')))
    for u in UNITS:
        art.append('\t'.join(('hz_' + u['key'][len('HZ_'):].lower(), 'icon', u['name'],
                              u['icon'] + ' Unit button: one figure, readable at 64 px; no text. Model reused: %s.' % u['art'])))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['tier'] in ('SHRINE', 'NW'):
            label = 'Holy-city shrine' if e['tier'] == 'SHRINE' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(FB, 'art_FB.tsv'), '\n'.join(art) + '\n')
    write(os.path.join(FB, 'hints_FB.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d religions, %d buildings, %d units, %d text entries, %d art rows'
          % (len(RELS), len(SPEC), len(UNITS), len(text_entries()), len(art) - 1))
    for r in RELS:
        print('  %-26s TGA %d  %-22s cost_col %s' % (r['rel'], r['tga'], r['tech'], cost_col(r['tech'])))
    for e in SPEC:
        print('  %-9s %-36s %6s  %s' % (e['tier'], e['key'], bcost(e), e['summary']))


if __name__ == '__main__':
    main()
