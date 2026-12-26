# -*- coding: ascii -*-
"""Generator for Horizons batch RT (round 11 "Grandeur"): the thread "the Tomb" - death, burial and remembrance.

    python gen_rt.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RT_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_RT_CIV4GameText.xml   buildings and the four texts of each technology
  techs_RT.tsv, art_RT.tsv, rehome_RT.tsv, gp_names_RT.tsv, hints_RT.json
Edit here and re-run; never hand-edit the generated files. notes_RT.md is written by hand.
No units (notes_RT.md says why).

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread RT) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it. (Machinery copied from staging\\RD\\_work\\gen_rd.py.)

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_TOMB (batch NA writes the promotion).
"""
import io, json, os, re, statistics, sys

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
RT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RT))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'TOMB'
BATCH = 'RT'


def read_tsv(p):
    if not os.path.isfile(p):
        return []
    lines = io.open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def era_key(e):
    e = (e or '').strip().upper()
    return 'C2C_ERA_GALACTIC' if e == 'STELLAR' else (e if e.startswith('C2C_ERA_') else 'C2C_ERA_' + e)


def provisional_cols():
    """era -> middle cost_col of the era's live enabled technologies (cost_columns.tsv for core / r7, the r8 plan)."""
    cc = dict((r['type'], int(r['cost_col'])) for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')))
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')):
        cc.setdefault(r['type'], int(r['cost_col']))
    by = {}
    for r in read_tsv(os.path.join(R11, 'research', 'save_techs.tsv')):
        if r.get('enabled') == '1' and r['Type'] in cc:
            by.setdefault(r['era'], []).append(cc[r['Type']])
    return dict((e, int(statistics.median_low(sorted(v)))) for e, v in by.items())


def plan_rows():
    """Type -> {name, era, cost_col, x, state, or, and, required_by} for the thread's `must` technologies (plan first,
    else the draft with a PROVISIONAL cost_col; a placed `spare` row of the thread joins the list)."""
    plan = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('round') == '11' and r.get('thread') == BATCH)
    rows, provisional = {}, []
    prov = provisional_cols()
    final = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))   # after the marker only the plan counts
    for r in read_tsv(DRAFT):
        if r.get('batch') != BATCH:
            continue
        t = r['type']
        if final and t not in plan:
            continue                                                     # dropped by the plan (DECISIONS_R11 18)
        if t in plan:
            q = plan[t]
            rows[t] = dict(name=q['name'], era=era_key(q['era']), cost_col=int(q['cost_col']), x=float(q['x_new']),
                           state='plan', orp=q.get('or', ''), andp=q.get('and', ''), req=q.get('required_by', ''))
        elif r.get('priority') == 'must':
            e = era_key(r['era'])
            rows[t] = dict(name=r['name'], era=e, cost_col=prov[e], x=float(prov[e]), state='draft',
                           orp=r.get('from', ''), andp=r.get('also', ''), req=r.get('to', ''))
            provisional.append(t)
    src = 'plan' if not provisional else ('draft' if len(provisional) == len(rows) else 'plan + draft')
    return rows, provisional, src


PLAN_RT, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    want = '<Type>PROMOTION_HZ_TRADITION_%s</Type>' % THREAD
    for root in (os.path.join(HZ, 'staging', 'NA'), os.path.join(MOD, 'Assets', 'Modules', 'Horizons')):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.endswith('PromotionInfos.xml') and want in io.open(os.path.join(d, f), encoding='utf-8',
                                                                         errors='replace').read():
                    return True
    return False


TRADITION_KNOWN = tradition_known()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col, x1 / x2 / x6 (house rule)."""
    return COST_BASE[PLAN_RT[tech]['cost_col']] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (CO / RD pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_gate(n):
    """the ONE-TIME big-city gate: population greater than n (PRIMER 4.1)"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# TECH_HZ_REMEMBRANCE was dropped by the final plan (DECISIONS_R11 18): its texts went, its War Memorial, Soldiers'
# National Cemetery and capstone moved to Garden Cemeteries (review r11-rev-t3)
MA, CB, PR, GC, AD, DA = ('TECH_HZ_MAUSOLEA', 'TECH_HZ_CATACOMB_BURIAL', 'TECH_HZ_PARISH_REGISTERS',
                          'TECH_HZ_GARDEN_CEMETERIES', 'TECH_HZ_ANCIENT_DNA', 'TECH_HZ_DIGITAL_AFTERLIFE')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[MA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_RELIGION:2;FLAVOR_PRODUCTION:1', '',
    'Arrian, Anabasis of Alexander 6.29, after Aristobulus, transl. E. J. Chinnock (1884): the inscription on the tomb of '
    'Cyrus at Pasargadae (Wikisource "The Anabasis of Alexander/Book VI/Chapter XXIX" and Wikipedia "Tomb of Cyrus", '
    'checked by the reviewer 2026-11-28, factfetch report 069)',
    "The tomb of a ruler grew into an architecture of its own. Cyrus the Great was laid to rest about 530 BC in a gabled "
    "stone chamber on a stepped plinth at Pasargadae, which Alexander found plundered two centuries later and ordered "
    "repaired. About 350 BC the tomb of Mausolus, ruler of Caria, was completed at Halicarnassus: a temple-like building "
    "on a high base under a stepped pyramid, crowned by a chariot group. The ancient lists counted it among the Seven "
    "Wonders, and its name became the word for every great tomb. The First Emperor of China, who died in 210 BC, was "
    "buried under a vast earthen mound guarded by thousands of soldiers modelled in clay. In Rome Augustus began his "
    "great round tomb on the Campus Martius in 28 BC, and the mausoleum of Hadrian, finished in AD 139, still stands "
    "as the Castel Sant'Angelo. Builders of such tombs learned to raise great drums, vaults and domes and to set them "
    "on an axis in a walled garden, a plan that was still followed in the Mughal tombs of India.",
    '"O man, I am Cyrus, son of Cambyses, who founded the empire of the Persians, and was king of Asia. Do not '
    'therefore grudge me this monument." - Arrian, Anabasis of Alexander',
    "Mausolea brings the Necropolis and the Mausoleum of Augustus, which turn the graves of the great into lasting "
    "culture for a city.",
    'A tall marble tomb on a stepped base under a small stepped pyramid with a four-horse chariot on top. White marble, '
    'warm gold and sky blue.')
TECHS[CB] = (
    'ADVISOR_RELIGION', 'FLAVOR_RELIGION:4;FLAVOR_CULTURE:3;FLAVOR_GROWTH:1', 'iHealth:1',
    'Greek inscription on the tomb of Pope Fabian (died 20 January 250) in the Crypt of the Popes, Catacomb of '
    'Callixtus, as translated in Wikipedia "Pope Fabian" (read by the reviewer 2026-11-28) - an honest epigraph from '
    'a primary document; it replaces the shortened translation by the author of Jerome, which no published '
    'translation could confirm',
    "Where land was dear and the soft volcanic rock easy to cut, communities buried their dead underground together. "
    "Around Rome, from the late second century AD, Christian and Jewish groups dug galleries beside the roads leading "
    "out of the city and lined their walls with shelf graves closed by tiles or marble slabs, marked with names and "
    "simple signs of hope. Roman law protected every grave as a sacred place, and burial clubs guaranteed their "
    "members, many of them poor, a decent funeral. Early in the third century Pope Zephyrinus put the deacon Callixtus in "
    "charge of the community's cemetery on the Appian Way. Catacombs were also cut at Naples, Syracuse, Malta and Alexandria. The "
    "graves of the martyrs drew the living: their anniversaries were kept with meals and prayers at the tomb, from the "
    "fourth century pilgrims came from far away, and churches rose over the most honoured graves. Burial moved back "
    "above ground, and the catacombs of Rome were forgotten until one was found again by chance in 1578.",
    '"Fabian, Bishop, Martyr." - inscription on the tomb of Pope Fabian in the Crypt of the Popes, Catacomb of '
    'Callixtus, 250',
    "Catacomb Burial brings the Columbarium and the Catacomb of Callixtus: shared graves that keep a crowded city "
    "healthy, content and devout.",
    'A narrow underground gallery cut in brown rock, its walls lined with stacked shelf graves, a single oil lamp '
    'burning in a niche. Tufa brown, lamp gold and deep shadow.')
TECHS[PR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_RELIGION:2;FLAVOR_CULTURE:2', '',
    'John Graunt, Natural and Political Observations Made upon the Bills of Mortality (London; 1662 Old Style, 1663 '
    'New Style), on how the parish searchers learned of each death, as quoted in Wikipedia "John Graunt" (read by the '
    'reviewer 2026-11-28); it replaces the wording of the 1538 injunction of Thomas Cromwell, which no page could '
    'confirm',
    "For most of history the ordinary dead left no written trace. That changed when churches began to record every "
    "baptism, marriage and burial in their parishes. Some Italian towns kept registers of baptisms from the fourteenth "
    "century. On 5 September 1538 Thomas Cromwell, as Henry VIII's vicar general, ordered every parson in England to keep "
    "a book of the weddings, christenings and burials of the parish and to lock it in a coffer, and in 1563 the Council "
    "of Trent required Catholic parishes to keep registers of baptisms and marriages. In London the parish clerks "
    "counted the burials and their causes in weekly Bills of Mortality, printed without a break from 1603 to follow "
    "the plague, and in the 1660s the haberdasher John Graunt drew from them the first table of how many people live "
    "to each age. When states took over the counting, civil registration, in France from 1792 and in England and Wales "
    "from 1837, rested on the same idea: every person recorded by name. Genealogists still work from the parish books.",
    '"When anyone dies, then either by tolling, or by ringing of a Bell, or by bespeaking of a Grave of the Sexton, '
    'the same is known to the Searchers." - John Graunt, Natural and Political Observations',
    "Parish Registers bring the Parish Chest, which adds research and culture and keeps crime down.",
    'A thick leather-bound register lying open on an iron-bound oak chest, a quill beside it. Dark oak, iron grey and '
    'parchment cream.')
TECHS[GC] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GROWTH:3;FLAVOR_SCIENCE:1', 'iHealth:1',
    'Title page of John Claudius Loudon, On the Laying Out, Planting, and Managing of Cemeteries; and on the Improvement '
    'of Churchyards (London, 1843) - an epigraph from a primary document (title as Wikipedia "John Claudius Loudon" '
    'prints it)',
    "By 1800 the churchyards of the growing cities were full; coffins were stacked in shallow graves, and the air and "
    "water around them were blamed for disease. In 1804 Paris opened a new cemetery of the east on a hillside, "
    "Pere Lachaise, laid out by the architect Alexandre-Theodore Brongniart as a landscape of winding paths and trees, "
    "and a decree of the same year forbade burial inside French towns. Mount Auburn near Boston, dedicated in 1831, "
    "was the first of the American rural cemeteries, and Kensal Green, the Glasgow Necropolis and Highgate opened in "
    "Britain in the 1830s. Edwin Chadwick's report on interment in towns of 1843 and the Burial Acts of the 1850s "
    "closed the old city churchyards. The new cemeteries were also the first public gardens many townspeople knew, "
    "and crowds came to walk in them on Sundays. The same ideal of a named and tended grave in landscaped ground "
    "shaped the national cemeteries of the American Civil War, among them Gettysburg in 1863, and the war cemeteries "
    "and village memorials that named every one of the fallen after 1918.",
    '"On the Laying Out, Planting, and Managing of Cemeteries; and on the Improvement of Churchyards." - John Claudius '
    'Loudon, 1843',
    "Garden Cemeteries bring the Rural Cemetery, the War Memorial, Mount Auburn Cemetery, the Soldiers' National "
    "Cemetery and the Imperial War Graves Commission, the National Wonder of the Tomb: healthier cities, lasting "
    "culture and less weariness in long wars.",
    'A curving gravel path between tall trees and white marble monuments, an obelisk and a weeping willow by a small '
    'pond. Fresh green, white marble and soft blue.')
TECHS[AD] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:2', '',
    'Title of R. Higuchi, B. Bowman, M. Freiberger, O. A. Ryder and A. C. Wilson, Nature 312 (1984), pages 282-284, '
    'the first DNA recovered from an extinct animal - an epigraph from a primary document',
    "In 1984 a team at the University of California, Berkeley, recovered DNA from a museum specimen of "
    "the quagga, a South African zebra hunted to extinction in the nineteenth century, dead for more than 150 years, "
    "and showed for the first time "
    "that genes survive in the remains of the dead. The polymerase chain reaction soon let researchers copy the faint, "
    "broken traces, but every sample was flooded with modern contamination, and many early claims of DNA millions of "
    "years old were later disproved. Clean rooms, strict controls and the fast sequencing machines of the 2000s made "
    "the field reliable. In 2010 a draft genome of the Neanderthals showed that living people outside Africa carry a "
    "little of their DNA, and a finger bone from Denisova Cave in Siberia revealed a human group known from almost no "
    "bones at all. Ancient genomes now trace the migrations of the first farmers and herders, the plagues of the past "
    "and the kinship of people buried side by side, and in 2013 DNA confirmed that a skeleton found under a car park "
    "in Leicester was King Richard III of England.",
    '"DNA sequences from the quagga, an extinct member of the horse family." - title of the first study of ancient DNA, '
    'Nature, 1984',
    "Ancient DNA brings the Forensic Identification Laboratory, which adds research and makes a city safer and "
    "happier.",
    'A small fragment of old brown bone beside a glowing blue double helix in a clean white laboratory dish. Bone '
    'brown, clean white and bright blue.')
TECHS[DA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_SCIENCE:3', '',
    'Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April 2016 (General Data Protection '
    'Regulation), Recital 27 (text: EUR-Lex) - an epigraph from a primary document',
    "Every person now leaves behind accounts, messages, photographs and recordings of their voice, and the law and the "
    "bereaved have had to decide what becomes of them. Most data protection law stops at death: the European Union's "
    "General Data Protection Regulation of 2016 says outright that it does not apply to the data of the dead and leaves "
    "the matter to each state. In July 2018 Germany's Federal Court of Justice ruled that the contract for an account "
    "on a social network passes to the heirs of the account holder, as other property does. Archivists ask who "
    "should keep the growing record of the lives of the dead. Programs that imitate a dead person "
    "from their writings, so-called griefbots, raised harder questions of consent and of mourning. Memorial "
    "institutions for the data of the dead, with rules on who may see what, for how long, and whether a voice may be "
    "made to speak again, are the extrapolation behind this technology.",
    '"This Regulation does not apply to the personal data of deceased persons." - General Data Protection Regulation, '
    'Recital 27, 2016',
    "Digital Afterlife brings the Habitat Memorial Archive and the Recomposition Hall, the ways of a city in space to "
    "keep its dead in memory and return them to the living.",
    'A softly glowing archive cube of light inside a dark curved habitat wall, a single white flower laid before it. '
    'Deep blue, soft white light and a touch of green.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Mausolea (Classical)
B(key='HZ_NECROPOLIS', kind='REG', name='Necropolis', tech=MA, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))], props=[('TOURISM', 2)],
  flav=[('CULTURE', 4), ('RELIGION', 1)],
  summary='+1 happiness, +2 culture, +2 tourism per turn',
  pedia="Necropolis is Greek for city of the dead. Ancient towns buried their dead outside the walls, and along the "
        "roads leading out of them grew whole districts of tombs: the Kerameikos outside the Dipylon gate of Athens, "
        "Saqqara above Memphis, the Banditaccia of the Etruscans at Cerveteri with its streets of round tumuli and "
        "chambers carved like houses in the rock, and the miles of tombs along the Appian Way outside Rome, where the "
        "law of the Twelve Tables forbade burial inside the city. Families built their tombs to be seen by travellers, "
        "with names and offices inscribed for every passer-by to read, and came back on feast days to share a meal "
        "with their dead. Excavated, the cities of the dead tell more about how ordinary people of the ancient world "
        "lived than any other kind of site.",
  strategy="A city of the dead outside the walls keeps the memory of a town's families alive, makes it happier and "
           "adds culture and visitors. Several are needed for the Imperial War Graves Commission.",
  icon='A row of round earth-covered stone tombs with dark doorways along a paved road outside a town wall. Ochre '
       'stone, grass green and evening gold.',
  splash=None)

B(key='HZ_MAUSOLEUM_OF_AUGUSTUS', kind='WW', name='Mausoleum of Augustus', tech=MA, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(5), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_NECROPOLIS']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_NECROPOLIS', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('RELIGION', 2)], nuke=True,
  summary='+4 culture (doubles), +2 happiness, every Necropolis +1 happiness (player-wide), Great Artist points; needs '
          'pop 6, a river and a Necropolis',
  pedia="In 28 BC, the year after his triumph over Antony and Cleopatra, the future Augustus began a tomb for himself and "
        "his family on the Campus Martius beside the Tiber in Rome. It was a vast round drum of concrete faced with "
        "stone, nearly ninety metres across, planted with trees and crowned with his statue in bronze. His young "
        "nephew and heir Marcellus was the first laid in it, in 23 BC; Augustus himself followed in AD 14, and two "
        "bronze pillars at the entrance carried his own account of his deeds, the Res Gestae. In the Middle Ages the "
        "tomb became a fortress of the Colonna family, and later a garden, an open-air arena for shows and a concert hall. "
        "Cleared and restored, it opened again to visitors in 2021.",
  strategy="The family tomb of the first Roman emperor brings lasting culture and Great Artists, makes this city happier "
           "and makes every Necropolis you own a source of happiness. It needs a river and a Necropolis.",
  icon='A huge round drum tomb of pale stone ringed with tall cypress trees, a bronze statue on its top. Travertine '
       'cream, cypress green and bronze.',
  splash='Rome in AD 14: the great round mausoleum on the green Campus Martius by the Tiber, its pale stone drum ringed '
         'by dark cypresses and crowned by a gilded bronze statue; a funeral procession of senators in white togas '
         'approaches between two bronze pillars at the entrance. Travertine cream, cypress green, river blue and gold.')

# ------------------------------------------------------------------ Catacomb Burial (Classical)
B(key='HZ_COLUMBARIUM', kind='REG', name='Columbarium', tech=CB, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))], props=[('DISEASE', -5)],
  flav=[('GROWTH', 2), ('CULTURE', 2)],
  summary='+1 happiness, +1 culture, -5 disease per turn',
  pedia="A columbarium, Latin for a dovecote, was a burial chamber lined with rows of small arched niches, each holding "
        "the urns of a few cremated dead. While cremation was the custom in Rome, from the late Republic into the "
        "second century AD, great households and burial clubs built such chambers near the city gates, partly "
        "underground, with places for hundreds of freedmen, slaves and poor citizens who could never have afforded a "
        "tomb of their own. A small marble plaque under each niche gave a name, sometimes a trade, and the name of the "
        "one who set it up. Many chambers belonged to burial clubs, which guaranteed their members a decent funeral. The columbarium of Pomponius Hylas in Rome, of the first "
        "century AD, still keeps the mosaic panel with griffins at its entrance.",
  strategy="Shared graves within reach of the poor keep a crowded city healthier and more content. Several are needed "
           "for the Catacomb of Callixtus.",
  icon='A vaulted brick chamber whose walls are filled with rows of small arched niches holding round urns. Brick red, '
       'white marble and soft shadow.',
  splash=None)

B(key='HZ_CATACOMB_OF_CALLIXTUS', kind='WW', name='Catacomb of Callixtus', tech=CB, adv='ADVISOR_RELIGION',
  sizes=(2, 0, 1, 2), gates=[pop_gate(5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COLUMBARIUM']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_COLUMBARIUM', 1)]))],
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 4), ('DISEASE', -5)], flav=[('RELIGION', 5), ('CULTURE', 3)], nuke=True,
  summary='+4 culture (doubles), +2 happiness, -5 disease, every Columbarium +1 happiness (player-wide), Great Prophet '
          'points; needs pop 6 and a Columbarium',
  pedia="On the Appian Way south of Rome lies the first cemetery owned by the Roman church as a community. Early in the "
        "third century Pope Zephyrinus put his deacon Callixtus, a former slave who later became pope himself, in charge of "
        "it, and it grew into a maze of galleries on several levels holding the graves of about half a million "
        "people. In one chamber, the Crypt of the Popes, bishops of Rome of the third century were buried, their names "
        "cut in Greek on the slabs; nearby was the tomb honoured as that of the martyr Cecilia. Pilgrims scratched "
        "prayers on its walls in the fourth century. Forgotten in the Middle Ages, the cemetery was identified by the "
        "archaeologist Giovanni Battista de Rossi, who found the Crypt of the Popes in 1854. Its galleries are still "
        "visited today.",
  strategy="The great underground cemetery of the Appian Way brings lasting culture and Great Prophets, makes this city "
           "happier and healthier and makes every Columbarium you own a source of happiness. It needs a Columbarium.",
  icon='A small underground chamber with an arched niche, marble slabs with carved names and a burning oil lamp. Tufa '
       'brown, marble white and lamp gold.',
  splash='The Appian Way about AD 250: through a plain brick doorway among umbrella pines, steps lead down into lamp-lit '
         'galleries of tufa; inside, a small chamber with marble slabs carved with names in Greek, where a few '
         'mourners in tunics and veils set down oil lamps and flowers. Warm lamp gold, tufa brown, marble white and the '
         'green of the pines above.')

# ------------------------------------------------------------------ Parish Registers (Renaissance)
B(key='HZ_PARISH_CHEST', kind='REG', name='Parish Chest', tech=PR, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 2, 1))], props=[('CRIME', -5), ('EDUCATION', 3)],
  flav=[('SCIENCE', 3), ('CULTURE', 1)],
  summary='+2 research, +1 culture, -5 crime and +3 education per turn',
  pedia="The order of 1538 that made English parishes keep registers also told them how to keep them safe: the book "
        "was to be locked in a sure coffer with two locks, one key held by the parson and the other by the "
        "churchwardens. The parish chest, hollowed from a tree trunk or bound with iron, became the archive of the "
        "village. Besides the register it held the churchwardens' accounts, the papers of poor relief, settlement "
        "certificates and the indentures of apprentices. In 1597 the registers were ordered copied onto parchment. An "
        "entry in the book was proof of age, marriage and descent before any court, and many chests kept their "
        "contents for four centuries before these passed to county record offices, where historians and family "
        "researchers read them today.",
  strategy="Every baptism, marriage and burial written down and locked away adds research and culture, settles "
           "disputes and keeps crime down.",
  icon='A heavy oak chest bound with iron straps and closed with two large padlocks. Dark oak brown, black iron and '
       'warm candlelight.',
  splash=None)

# ------------------------------------------------------------------ Garden Cemeteries (Renaissance in the final plan)
B(key='HZ_RURAL_CEMETERY', kind='REG', name='Rural Cemetery', tech=GC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('iHealth', 1), ('CommerceChanges', commerce(0, 0, 2))], props=[('DISEASE', -8), ('TOURISM', 2)],
  flav=[('GROWTH', 3), ('CULTURE', 3)],
  summary='+1 happiness, +1 health, +2 culture, -8 disease and +2 tourism per turn',
  pedia="The rural cemetery, or garden cemetery, was laid out beyond the edge of the town on rolling ground, with "
        "curving drives, ponds, trees and shrubs, so that grief might be eased by nature and graves visited at "
        "leisure. Families bought plots for ever, raised monuments carved with urns, obelisks and weeping figures, and "
        "planted the ground themselves. Cemetery companies built them across the United States and Britain, often "
        "with a chapel and a gatehouse at the entrance and a superintendent to keep the grounds. On holidays "
        "townspeople came by the thousand to walk and picnic among the trees, so that the cemeteries served as the "
        "first public parks. They also took burial away from crowded churchyards in the heart of the town, where "
        "shallow graves had fouled the water and the air.",
  strategy="Burial moved out of the crowded churchyards into a landscaped park makes this city happier and healthier, "
           "keeps disease down and adds culture. Several are needed for the Imperial War Graves Commission.",
  icon='A wrought-iron cemetery gate between two stone piers, a winding path and tall trees behind. Black iron, grey '
       'stone and fresh green.',
  splash=None)

B(key='HZ_MOUNT_AUBURN_CEMETERY', kind='WW', name='Mount Auburn Cemetery', tech=GC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_RURAL_CEMETERY']))],
  # review r11-rev-t3: the player-wide "every Rural Cemetery +1 happiness" line went (value 2.6 x the Renaissance
  # median on the final plan, ceiling about 1.6 x); now 1.48 x
  eff=[('iHappiness', 2), ('iHealth', 2), ('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(),
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5), ('DISEASE', -10)], flav=[('CULTURE', 5), ('GROWTH', 3)], nuke=True,
  summary='+5 culture (doubles), +2 happiness, +2 health, -10 disease, Great Artist points; needs pop 9 and a Rural '
          'Cemetery',
  pedia="In 1831 the Massachusetts Horticultural Society bought a wooded tract of about seventy acres on the edge of "
        "Cambridge and Watertown, near Boston, to make a cemetery and an experimental garden in one. The physician "
        "Jacob Bigelow had called for a burial ground outside the city since 1825, and Henry A. S. Dearborn laid out "
        "its winding avenues, paths and ponds. Mount Auburn was dedicated on 24 September 1831, and its monuments "
        "among the trees soon drew visitors from far away, guidebook in hand. It became the model for rural cemeteries "
        "across the United States, from Laurel Hill in Philadelphia to Green-Wood in Brooklyn, and their crowds of "
        "visitors helped to win the case for public parks. It remains a working cemetery and an arboretum.",
  strategy="The first American garden cemetery makes this city much happier and healthier and brings lasting culture "
           "and Great Artists. It needs a Rural Cemetery.",
  icon='A slender granite tower on a wooded hilltop above white monuments among autumn trees. Granite grey, autumn '
       'red and gold, white marble.',
  splash='Mount Auburn in the 1840s: families in bonnets and top hats stroll along a curving avenue between white '
         'marble monuments and tall autumn trees, a small pond reflects the sky, and on the hilltop above stands a '
         'slender granite observation tower. Autumn red and gold, white marble, grey granite and soft blue sky.')

# ------------------------------------------------------------------ Garden Cemeteries, continued (the content of the dropped Remembrance, DECISIONS_R11 18)
B(key='HZ_WAR_MEMORIAL', kind='REG', name='War Memorial', tech=GC, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)), ('iWarWearinessModifier', -15)], props=[],
  flav=[('CULTURE', 3), ('MILITARY', 2)],
  summary='+1 happiness, +2 culture, war weariness -15 percent in this city',
  pedia="After the First World War nearly every town and village in the countries that had fought raised a memorial to "
        "its dead: a cross, an obelisk, a statue of a soldier, or a plain tablet in the church or the town hall. "
        "What was new was the list of names. The dead of every rank were recorded alike, carved in stone by the "
        "community that had sent them and often paid for by public subscription. Ceremonies were held at the "
        "memorials on the anniversary of the Armistice, with a silence of two minutes first kept in 1919. Later "
        "wars added names and dates to the same stones. A war memorial is where a community keeps the memory of the "
        "cost of war, and where the bereaved, who often had no grave to visit, came to mourn.",
  strategy="A memorial that names the fallen makes this city happier, adds culture and eases its war weariness. "
           "Several are needed for the Imperial War Graves Commission.",
  icon='A tall plain stone obelisk on a stepped base carved with columns of names, a wreath at its foot. Pale grey '
       'stone, red wreath and green grass.',
  splash=None)

B(key='HZ_SOLDIERS_NATIONAL_CEMETERY', kind='WW', name="Soldiers' National Cemetery", tech=GC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_WAR_MEMORIAL']))],
  # review r11-rev-t3: moved with Remembrance to Garden Cemeteries (Renaissance price); culture 5 -> 3 and Great
  # Statesman points 3 -> 2 keep it under about 1.6 x the Renaissance median (1.59 x). Global war weariness -20:
  # live precedent of the era, the Chappe Telegraph Line (-25, Semaphore Lines).
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling() +
      [('iGlobalWarWearinessModifier', -20)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('MILITARY', 2)], nuke=True,
  summary='+3 culture (doubles), +2 happiness, war weariness -20 percent in all your cities, Great Statesman points; '
          'needs pop 9 and a War Memorial',
  pedia="After the Battle of Gettysburg in July 1863 thousands of Union dead lay in shallow graves across the fields. "
        "Pennsylvania bought ground on Cemetery Hill, and the landscape gardener William Saunders laid out the graves "
        "in curved rows grouped by state around a central point, so that the dead of no state stood above another's. "
        "At the dedication on 19 November 1863 Edward Everett spoke for two hours; President Abraham Lincoln then "
        "spoke for about two minutes and asked the living to take up the unfinished work for which the dead had given "
        "the last full measure of devotion. The reburials were still going on as he spoke. The cemetery passed to the "
        "federal government in 1872 and holds the dead of later wars as well.",
  strategy="The cemetery where Lincoln spoke brings lasting culture and Great Statesmen and eases war weariness in all "
           "your cities. It needs a War Memorial.",
  icon='Curved rows of small white headstones on green grass around a tall white column topped by a statue. White '
       'marble, deep green and grey sky.',
  splash='Gettysburg on 19 November 1863: a crowd in dark coats and bonnets stands on a grey autumn hillside before a '
         'wooden platform hung with flags; a tall, bearded man in a black suit stands to speak, and around them fresh '
         'graves are laid out in curving rows. Grey sky, faded green and brown, black coats and touches of red, white '
         'and blue.')

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_TOMB; the display name is ours
B(key='HZ_CAPSTONE_TOMB', kind='NW', name='Imperial War Graves Commission', tech=GC, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  # review r11-rev-t3: moved with Remembrance to Garden Cemeteries; trimmed to the capstone rule exactly (value
  # 26.9 against 1.5 x Renaissance median 4.07 x investment 4,320 = 26.4; the author's version was 62.6 there);
  # bForceNoPrereqScaling as the installed round-8 capstone of the Bell (CU): 3 / 2 / 2 on every map size.
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_NECROPOLIS', 3), ('BUILDING_HZ_RURAL_CEMETERY', 2),
                                           ('BUILDING_HZ_WAR_MEMORIAL', 2)])),
         ('bForceNoPrereqScaling', 1)],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)), ('iGlobalWarWearinessModifier', -15),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_NECROPOLIS', (0, 0, 1)),
                                               ('BUILDING_HZ_RURAL_CEMETERY', (0, 0, 1)),
                                               ('BUILDING_HZ_WAR_MEMORIAL', (0, 0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('MILITARY', 2)], nuke=False,
  tradition=True,
  summary='capstone: every War Memorial, Necropolis and Rural Cemetery +1 culture; war weariness -15 percent in all '
          'cities; +2 culture, +1 happiness, Great Statesman points, the Tomb\'s tradition for units trained here; '
          'needs 3 Necropoleis, 2 Rural Cemeteries and 2 War Memorials (not scaled by map size)',
  pedia="Fabian Ware, a former newspaper editor who led a Red Cross mobile unit in France in 1914, began to record the "
        "graves of the fallen when nobody else did. His work became the Imperial War Graves Commission, founded by "
        "royal charter on 21 May 1917. Its principles, set out in 1918, were that the dead should lie where they fell "
        "and not be brought home, and that every one of them, whatever his rank, race or creed, should have the same "
        "headstone bearing his name. The architects Edwin Lutyens, Herbert Baker and Reginald Blomfield designed its "
        "cemeteries, Rudyard Kipling proposed the words Their Name Liveth for Evermore for the Stone of Remembrance, "
        "and memorials such as the Menin Gate at Ypres, unveiled in 1927, carried the names of the missing. The Commission took a new name in 1960.",
  strategy="The National Wonder of the Tomb: every War Memorial, Necropolis and Rural Cemetery you own adds culture, war "
           "weariness eases in all your cities, and units trained here carry the Tomb's tradition. It needs several "
           "Necropoleis, Rural Cemeteries and War Memorials.",
  icon='A plain rounded white headstone with a carved cross, standing in a row of identical stones on green grass. '
       'Portland stone white, grass green and soft grey.',
  splash='A war cemetery in Flanders in the 1920s: long straight rows of identical white headstones on clipped green '
         'lawns lead up to a great white stone block and a tall cross; a few visitors in dark coats lay poppies, and '
         'poplars line the field beyond. White Portland stone, fresh green, poppy red and a pale sky.')

# ------------------------------------------------------------------ Ancient DNA (Information)
B(key='HZ_FORENSIC_IDENTIFICATION_LAB', kind='REG', name='Forensic Identification Laboratory', tech=AD,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 5))], props=[('CRIME', -10)],
  flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+1 happiness, +5 research, -10 crime per turn',
  pedia="Bones that have lain for decades in a battlefield or a mass grave can still be given back their names. From "
        "the 1990s laboratories learned to draw DNA from old bone and teeth and to match it with samples given by the "
        "families of the missing. Thousands of the people who disappeared in the wars in the former Yugoslavia, most "
        "of the dead of Srebrenica among them, were identified this way. The same methods name soldiers of the First "
        "World War found in the fields of France and Flanders and the victims of air crashes and natural disasters. "
        "Such a laboratory works with clean rooms, sequencers and large collections of family samples, and every "
        "identification ends in a burial under the person's own name.",
  strategy="Naming the unknown dead adds research, settles old wrongs and makes this city safer and happier.",
  icon='A gloved hand holding a small vial in front of a laboratory bench with a bone fragment under a lamp. Clean '
       'white, steel grey and blue.',
  splash=None)

# ------------------------------------------------------------------ Digital Afterlife (Nanotech, orbital)
B(key='HZ_HABITAT_MEMORIAL_ARCHIVE', kind='REG', name='Habitat Memorial Archive', tech=DA, adv='ADVISOR_CULTURE',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 2, 10))], props=[],
  flav=[('CULTURE', 5), ('SCIENCE', 1)],
  summary='orbital cities: +2 happiness, +10 culture, +2 research',
  pedia="A habitat has no room for graveyards, but it can keep the memory of its people. A memorial archive would hold "
        "the letters, recordings, images and data that every resident leaves behind, under rules each person sets "
        "while alive: who may read what, for how long, and whether anything may ever be shown in a new form. Writers "
        "on digital remains have asked for exactly such institutions, with the dignity of a library and the duties of "
        "an executor. It is an extrapolation; no such archive yet exists.",
  strategy="Keeping the memory of everyone who lived in an orbital city adds culture and a little research and makes "
           "the city happier. Space buildings cannot be bought with gold.",
  icon='A quiet curved hall of softly glowing glass panels inside a habitat ring, a bench and a white flower before '
       'them. Deep blue, soft white and silver.',
  splash=None)

B(key='HZ_RECOMPOSITION_HALL', kind='REG', name='Recomposition Hall', tech=DA, adv='ADVISOR_GROWTH',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 2), ('iHappiness', 1), ('CommerceChanges', commerce(3))], props=[('DISEASE', -10)],
  flav=[('GROWTH', 4), ('CULTURE', 1)],
  summary='orbital cities: +2 health, +1 happiness, +3 gold, -10 disease per turn',
  pedia="In a sealed habitat nothing may be wasted, the dead included. Recomposition, allowed in Washington State since "
        "2020, lays a body in a closed vessel with wood chips, straw and air, where microbes turn it into soil in one "
        "or two months. A habitat's recomposition hall would return that soil to the gardens, with a quiet room where families "
        "say farewell. Designers of space settlements have treated death as one more stream that the life-support loop "
        "must close. It is an extrapolation of a practice now in use on Earth.",
  strategy="Returning the dead to the soil of the habitat's gardens keeps an orbital city healthy and calm. Space "
           "buildings cannot be bought with gold.",
  icon='A row of smooth white vessels in a quiet green-lit hall, a garden of plants growing beyond a window. White, '
       'leaf green and warm wood.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# (type, kind, old_tech, new_tech, why) - in priority order; verdicts: tools\rehome_check_r11.py (see notes_RT.md)
REHOME = [
    ('BUILDING_MAUSOLEUM_OF_MAUSSOLLOS', 'building', 'TECH_CALENDAR', MA,
     'The tomb that gave its name to every mausoleum: the subject of Mausolea itself. Core World Wonder: merge entry '
     '(Type + PrereqTech). rehome_check_r11: SAFE-LATER (nothing stranded) on the final plan (review 2026-11-28); d = +6 (Calendar new 38 -> '
     'Mausolea new 44). Not named by the mod\'s Python. Player and AIs own neither technology.'),
    ('BUILDING_ROYAL_TOMB', 'building', 'TECH_CALENDAR', MA,
     'The ruler\'s own tomb (National Wonder): Mausolea is its home. Core: merge entry. rehome_check_r11: SAFE-LATER, '
     'final plan; d = +6. Its civic gates (Despotism ... Sovereignty) and marble bonus stay. Not named by Python.'),
    # BUILDING_TERRACOTTA_ARMY withdrawn: DECISIONS_R11 10 (it would move 12 columns later while the player is near it)
    ('BUILDING_PERE_LACHAISE_CEMETERY', 'building', 'TECH_MEDICINE', GC,
     'The first garden cemetery (Paris, 1804), named in the technology\'s own text. Core World Wonder: merge entry. '
     'rehome_check_r11 on the final plan: SAFE-EARLIER; d = -8 (Medicine new 84 -> Garden Cemeteries new 76), inside '
     '-15..+9. Its iCost stays (set for cost column 67). Not named by Python.'),
    ('BUILDING_GENEALOGY_CENTER', 'building', 'TECH_ARCHEOLOGY', PR,
     'Genealogy rests on parish registers (the technology\'s text says so). Core ordinary building: merge entry. '
     'rehome_check_r11: SAFE-EARLIER on the final plan; d = -6 (Archeology new 71 -> Parish Registers new 65). It keeps '
     'its University gate and its obsolete link to High Cultural Enrichment (not an XR target). Not named by Python.'),
]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_SCIENTIST', 'Antonio Bosio', 'Maltese-Italian scholar, about 1575-1629; explored the catacombs of Rome, Roma Sotterranea (1632)'),
    ('UNIT_SCIENTIST', 'Giovanni Battista de Rossi', 'Italian archaeologist, 1822-1894; found the Crypt of the Popes in the Catacomb of Callixtus (1854)'),
    ('UNIT_GREAT_STATESMAN', 'Nicolas Frochot', 'French prefect of the Seine, 1761-1828; founded the cemetery of Pere Lachaise (1804)'),
    ('UNIT_DOCTOR', 'Jacob Bigelow', 'American physician and botanist, 1787-1879; a founder of Mount Auburn Cemetery (1831)'),
    ('UNIT_GREAT_ENGINEER', 'Henry A. S. Dearborn', 'American soldier and politician, 1783-1851; laid out Mount Auburn Cemetery'),
    ('UNIT_GREAT_ENGINEER', 'William Saunders', 'Scottish-American landscape gardener, 1822-1900; laid out the Soldiers\' National Cemetery at Gettysburg (1863)'),
    ('UNIT_ARTIST', 'Alexander Gardner', 'Scottish-American photographer, 1821-1882; photographed the dead at Antietam (1862)'),
    ('UNIT_GREAT_STATESMAN', 'Fabian Ware', 'British administrator, 1869-1949; founder of the Imperial War Graves Commission (1917)'),
    ('UNIT_ARTIST', 'Edwin Lutyens', 'British architect, 1869-1944; the Cenotaph in Whitehall and the Stone of Remembrance'),
    ('UNIT_ARTIST', 'Reginald Blomfield', 'British architect, 1856-1942; the Menin Gate at Ypres (1927) and the Cross of Sacrifice'),
    ('UNIT_SCIENTIST', 'Allan Wilson', 'New Zealand biochemist, 1934-1991; led the first study of DNA from an extinct animal, the quagga (1984)'),
]

HINTS = [
    "The Imperial War Graves Commission, the Tomb's capstone, needs Necropoleis, Rural Cemeteries and War Memorials in "
    "your realm and makes every one of them pay off; units trained in its city carry the Tomb's tradition.",
    "War Memorials, the Soldiers' National Cemetery and the Imperial War Graves Commission all ease war weariness: "
    "build them before a long war.",
]


# ====================================================================================== EMIT
def esc(s):
    assert not re.search(r'[<>%]', s), s
    s.encode('ascii')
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
    return e.get('cats', EARTH) != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = is_space(e)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if USE_TRADITION and TRADITION_KNOWN and e.get('tradition'):
        # schema order: FreePromoTypes immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + THREAD)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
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
        L.append(('iConquestProb', 66 if space else 75))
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


def tech_order():
    return sorted(PLAN_RT, key=lambda x: PLAN_RT[x]['x'])


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_RT[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_RT if t not in TECHS] + [t for t in TECHS if t not in PLAN_RT]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_RT[t]['cost_col'],
                                                                                    PLAN_RT[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RT (round 11 "Grandeur", thread "the Tomb"): death, burial and remembrance - '
           '%d ordinary buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/RT/_work/gen_rt.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RT, 'Modules', 'Horizons', 'Horizons_RT_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RT_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RT, 'techs_RT.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_RT[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(RT, 'art_RT.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RT, 'rehome_RT.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RT, 'gp_names_RT.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RT, 'hints_RT.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people '
          'names, %d hints; USE_TRADITION=%s (known %s)'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION, TRADITION_KNOWN))
    for e in SPEC:
        print('  %-3s %-34s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
