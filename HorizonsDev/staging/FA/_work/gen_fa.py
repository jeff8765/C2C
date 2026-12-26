# -*- coding: ascii -*-
"""Generator for Horizons batch FA (round 8 "Crescendo", family "Faith and firms"): three new religions -
the Dreaming (TGA 29), Bon (TGA 30), Mithraism (TGA 31).

    python gen_fa.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_FA_CIV4ReligionInfo.xml        3 religions
  Modules\\Horizons\\Horizons_FA_CIV4BuildingInfos.xml       18 buildings (per religion: 3 tiers, 1 own building,
                                                             1 World Wonder, 1 holy-city shrine)
  Modules\\Horizons\\Horizons_FA_CIV4UnitInfos.xml           3 missionaries
  Modules\\Horizons\\Horizons_FA_CIV4ArtDefines_Unit.xml     3 unit art defines (existing models, new buttons)
  Modules\\Horizons\\zDepend_Horizons_FA_CIV4UnitInfos.xml   UNIT_PROPHET merge: spreads + the 3 shrines
  XML\\GameText\\Modules\\Horizons\\Horizons_FA_CIV4GameText.xml
  techs_FA.tsv, art_FA.tsv
Edit here and re-run; never hand-edit the generated files. notes_FA.md is written by hand.
The founding technologies' XML is written by the weave tool from techs_FA.tsv and the plan, not here.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(FA))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
BTN = 'Art/Interface/Buttons/Horizons/%s.dds'

# cost column of the founding technologies until the architect's plan has them (leaf = one column after its
# latest parent's cost column: Animism 13, Astrology 30, Calendar 35)
FOUNDING_COL_DEFAULT = {'TECH_HZ_THE_DREAMING': 14, 'TECH_HZ_BON': 31, 'TECH_HZ_MITHRAISM': 36}
# technologies that gate the special-building classes (CIV4SpecialBuildingInfos.xml TechPrereq)
CLASS_TECH = {'TEMPLE': 'TECH_PRIESTHOOD', 'MONASTERY': 'TECH_MEDITATION', 'CATHEDRAL': 'TECH_MUSICAL_NOTATION',
              'MONASTERY_II': None, 'CATHEDRAL_II': None, None: None}


def read_tsv(path):
    if not os.path.exists(path):
        return []
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


LIVE_COL = dict((d['type'], int(d['cost_col'])) for d in read_tsv(COLS))
PLAN_FA = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('thread') == 'FA')


def tech_col(tech):
    if tech in PLAN_FA and PLAN_FA[tech].get('cost_col', '').strip():
        return int(PLAN_FA[tech]['cost_col'])
    if tech in FOUNDING_COL_DEFAULT:
        return FOUNDING_COL_DEFAULT[tech]
    return LIVE_COL[tech]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_specialists(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iFreeSpecialistCount', n)])
                    for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def static_props(pairs):
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', v)]) for p, v in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- religions (with their founding technology)
RELS = []


def REL(**k):
    RELS.append(k)


REL(key='DREAMING', tech='TECH_HZ_THE_DREAMING', tga=29, era='PREHISTORIC', name='The Dreaming', adj='Dreaming',
    leaf_under='TECH_ANIMISM', advisor='ADVISOR_RELIGION',
    tflav='FLAVOR_RELIGION:10;FLAVOR_CULTURE:8;FLAVOR_GROWTH:5',
    missionary='HZ_MESSAGE_STICK_CARRIER', free_units=1, spread=10,
    glob=(0, 0, 1), holy=(0, 0, 4), state=(0, 0, 2),
    rflav=[('MILITARY', 0), ('RELIGION', 1), ('PRODUCTION', 0), ('GOLD', 0), ('SCIENCE', 0), ('CULTURE', 4),
           ('GROWTH', 7), ('ESPIONAGE', 0)],
    movie='Art/Cutscene/Shaman_Generic_Found.nif', movie_sound='AS2D_BUILD_SHAMAN_MOVIE', sound='AS2D_BUILD_SHAMAN',
    quote_source='W. E. H. Stanner, "The Dreaming" (1953; printed in T. A. G. Hungerford (ed.), Australian Signpost, '
                 '1956; repr. in Stanner, White Man Got No Dreaming, 1979, and The Dreaming and Other Essays, 2009, p. 58)',
    note='founds RELIGION_HZ_DREAMING (TGA 29); bGlobal 1, FirstFreeProphet UNIT_PROPHET, leaf like TECH_SHAMANISM / '
         'TECH_DRUIDIC_TRADITIONS (both under Animism); Petroglyphs = the rock-art galleries (Murujuga, the shrine); '
         'placed by the plan under Animism alone (proposed: Animism + Petroglyphs), cost column 14',
    pedia="The Dreaming is the English name for the religious and legal order of Aboriginal Australia, one of the oldest "
          "continuous cultures on Earth. Each people has its own word for it: Tjukurpa in the Western Desert, Jukurrpa "
          "among the Warlpiri, Ngarrankarni among the Gija, Wongar in north-east Arnhem Land, Alcheringa among the "
          "Arrernte. In the Dreaming, ancestral beings travelled across the land, shaped its hills, waterholes and "
          "rivers, and laid down the Law: how people are related, whom they may marry, how country is cared for and "
          "how ceremonies are held. Their journeys are remembered as songlines, chains of song that follow the land "
          "and hold its knowledge of water, seasons and fire. The Dreaming is not a past that is over: the "
          "anthropologist W. E. H. Stanner, writing in 1953, called it everywhen. It lives in country, song, dance, "
          "painting and ceremony, and each part of it is in the keeping of particular people. The English word "
          "Dreamtime goes back to the ethnographer Francis Gillen in 1896 and his colleague Baldwin Spencer; Stanner "
          "preferred The Dreaming, the word many Aboriginal people themselves used in English, and many today use the "
          "words of their own languages.",
    quote='"One cannot \'fix\' The Dreaming in time: it was, and is, everywhen." - W. E. H. Stanner',
    strategy="The Dreaming founds a religion of the Prehistoric age, with the Bora Ground, the Corroboree Ground and the "
             "Painted Rock Shelter, Cultural Burning Grounds that keep country safe from fire, and Baiame's Ngunnhu on a "
             "river. Only the first civilization to discover it founds the faith.",
    tech_icon='A curved boomerang-shaped band of ochre dots circling a small concentric-circle waterhole symbol, in the '
              'manner of a dot-painted map. Red ochre, white and yellow ochre on a dark brown ground.',
    rel_icon='A concentric-circle waterhole of white, yellow and red ochre dots, joined by a dotted track to a second '
             'smaller circle. Ochre on a dark earth-brown round badge.',
    glyph='ONE shape: a small concentric circle (two rings and a centre dot), the waterhole sign of desert painting. '
          'ONE colour: red ochre on the badge, white outline.')

REL(key='BON', tech='TECH_HZ_BON', tga=30, era='ANCIENT', name='Bon', adj='Bonpo',
    leaf_under='TECH_ASTROLOGY', advisor='ADVISOR_RELIGION',
    tflav='FLAVOR_RELIGION:10;FLAVOR_CULTURE:8;FLAVOR_SCIENCE:3',
    missionary='HZ_BONPO_LAMA', free_units=1, spread=15,
    glob=(0, 1, 1), holy=(0, 0, 3), state=(0, 0, 1),
    rflav=[('MILITARY', 0), ('RELIGION', 1), ('PRODUCTION', 0), ('GOLD', 0), ('SCIENCE', 3), ('CULTURE', 3),
           ('GROWTH', 1), ('ESPIONAGE', 0)],
    movie='Art/Cutscene/Tengri_Generic_Found.nif', movie_sound='AS2D_BUILD_SIBERIAN_MOVIE', sound='AS2D_BUILD_SIBERIAN',
    quote_source='the great mantra (Ma Tri) of Yungdrung Bon, OM MA TRI MU YE SA LE DU, one of the three heart mantras '
                 'of Bon, which anyone may recite (Bon practitioner sources; Himalayan Art Resources item 54457 '
                 'spells it om ma tri mu ye sa la du)',
    note='founds RELIGION_HZ_BON (TGA 30); bGlobal 1, FirstFreeProphet UNIT_PROPHET, leaf; Tibet\'s indigenous '
         'religion, its first Way is the Way of Prediction (divination, astrology) - placed by the plan under Astrology alone (proposed: + Divination), cost column 31',
    pedia="Bon, or Yungdrung Bon, the Eternal Bon, is the indigenous religion of Tibet, and it is practised today. Its "
          "followers, the Bonpo, trace their teaching to Tonpa Shenrab Miwoche, the Supreme Holy Man, who attained "
          "Buddhahood in Olmo Lungring, also called Tazig, a land to the west of Tibet, and they hold that Bon came "
          "first to Zhangzhung, the old kingdom of western Tibet around Mount Kailash. Bon sources tell of two "
          "persecutions, under the kings Drigum Tsenpo and Trisong Detsen, the second in the eighth century, and of "
          "scriptures hidden and found again: from the early eleventh century revealers of treasure such as Shenchen "
          "Luga brought texts to light, and the Bon canon was gathered in its own Kanjur and Tenjur. Its teaching is "
          "set out in Nine Ways, from the Way of Prediction, with its divination, to Dzogchen, the Great Perfection. "
          "The Bonpo walk round holy places counterclockwise, and the sign of their faith is the left-turning "
          "yungdrung, emblem of what is indestructible and eternal. Since 1979 the Tibetan government in exile has "
          "recognised Bon with the same rights as the Buddhist schools, which the Dalai Lama restated in 1987; in 2019 scholars counted some 400,000 "
          "followers on the Tibetan plateau.",
    quote='"Om ma tri mu ye sa le du." - The great mantra of Yungdrung Bon',
    strategy="Bon founds a religion of the Ancient age, strong in learning: its temple, monastery and dialectic school "
             "add research as well as culture, and the holy city's Menri Monastery spreads its teaching. Only the "
             "first civilization to discover it founds the faith.",
    tech_icon='A white snow peak with a small golden sun and crescent moon above it and a thin blue prayer-flag line '
              'across its foot. White, gold and deep blue.',
    rel_icon='A white stepped mountain peak with a golden sun disc and silver crescent moon above it, on a deep blue '
             'round badge.',
    glyph='ONE shape: a white mountain peak with a small sun disc above it (the sacred mountain of Zhangzhung). '
          'ONE colour: white on deep blue. (The true emblem of Bon is the left-turning yungdrung; at 16 pixels it '
          'would read as a swastika to most players, so the mountain is proposed - the coordinator may decide.)')

REL(key='MITHRAISM', tech='TECH_HZ_MITHRAISM', tga=31, era='CLASSICAL', name='Mithraism', adj='Mithraic',
    leaf_under='TECH_GEOCENTRISM', advisor='ADVISOR_RELIGION',
    tflav='FLAVOR_RELIGION:10;FLAVOR_MILITARY:3;FLAVOR_GOLD:3',
    missionary='HZ_MITHRAIC_INITIATE', free_units=1, spread=30,
    glob=(1, 0, 1), holy=(0, 0, 3), state=(0, 0, 1),
    rflav=[('MILITARY', 6), ('RELIGION', 1), ('PRODUCTION', 1), ('GOLD', 3), ('SCIENCE', 0), ('CULTURE', 1),
           ('GROWTH', 0), ('ESPIONAGE', 0)],
    movie='Art/Cutscene/Greek_found.nif', movie_sound='AS2D_BUILD_OLYMP_MOVIE', sound='AS2D_BUILD_OLYMP',
    quote_source='altar of the imperial conference at Carnuntum, AD 308 (Kunsthistorisches Museum Vienna, inv. AS III '
                 '123): D(eo) S(oli) I(nvicto) M(ithrae) / fautori imperii sui / Iovii et Herculii / religiosissimi / '
                 'Augusti et Caesares / sacrarium / restituerunt (text as given by the Roemerstadt Carnuntum magazine '
                 '"Mithras in Carnuntum"); translation ours',
    note='founds RELIGION_HZ_MITHRAISM (TGA 31); bGlobal 1, FirstFreeProphet UNIT_PROPHET, leaf; Roman mystery cult '
         'of soldiers, merchants and officials with seven planetary grades - placed by the plan under Geocentrism (proposed: Calendar + Military Training), '
         'cost column 40',
    pedia="The mysteries of Mithras were a secret cult of the Roman Empire into which men were initiated one by one. "
          "Their temples appear suddenly in the last quarter of the first century AD, and the cult spread along the "
          "frontiers of the army and through the ports and cities, from Syria to Hadrian's Wall, until it was "
          "suppressed at the end of the fourth century. Soldiers were strongly represented among the initiates, with "
          "merchants, customs officers and minor officials, and many freedmen and slaves. They met in groups of "
          "fifteen to thirty, rarely more than forty, in an artificial cave, the mithraeum, to share a ritual meal "
          "before the image of Mithras slaying the bull, and each rose through seven grades, from Raven to Father, "
          "each under the protection of a planet. The name is that of the Iranian god Mithra, and Franz Cumont once "
          "called the cult the Roman form of Persian religion; since the 1970s most scholars have rejected that view, "
          "though how much the cult owed to Iran is still debated. No Mithraic scripture survives: what is known comes "
          "from the temples, their images and inscriptions, and from outsiders.",
    quote='"To the Unconquered Sun God Mithras, patron of their empire, the most devout Jovian and Herculian Augusti and '
          'Caesars restored this sanctuary." - Imperial altar at Carnuntum, AD 308',
    strategy="Mithraism founds a religion of the Classical age for soldiers and traders: Frontier Mithraea give new "
             "land units experience, and the Carnuntum Mithraeum drills a whole army. Only the first civilization to "
             "discover it founds the faith.",
    tech_icon='A dagger crossed over a small rayed sun inside the arch of a cave mouth, seven tiny stars along the arch. '
              'Deep red, gold and night blue.',
    rel_icon='A red Phrygian cap under a golden seven-rayed sun, on a night-blue round badge sprinkled with small stars.',
    glyph='ONE shape: a red Phrygian cap (the soft cap with the forward-curled top that Mithras wears). ONE colour: red '
          'on the badge, white outline.')

# ---------------------------------------------------------------- buildings
# kind: REG (religious building, PrereqReligion), WW (World Wonder of the faith), SHRINE (holy city, built by the
# Great Prophet: no iCost); cls: special building class or None
SPEC = []


def B(**k):
    SPEC.append(k)


# ================= The Dreaming (Prehistoric; tiers as the live Prehistoric faiths: plain base, MONASTERY_II, CATHEDRAL_II)
B(key='HZ_BORA_GROUND', rel='DREAMING', kind='REG', cls=None, name='Bora Ground', adv='ADVISOR_RELIGION',
  tech=None, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iStateReligionHappiness', 1), ('CommerceChanges', commerce(0, 0, 1)),
       ('SpecialistCounts', specialists([('PRIEST', 1)]))],
  relchange=2, props=[('EDUCATION', 1)], flav=[('RELIGION', 10), ('CULTURE', 3)],
  summary='+1 happy (state religion), +1 culture, 1 priest, +1 education; needed for the Corroboree Ground',
  pedia="A bora is an initiation ceremony of the Aboriginal peoples of eastern Australia, and the bora ground is the "
        "place where it is held. In south-eastern Queensland and eastern New South Wales the ground was often laid out "
        "as two circles joined by a path: the larger circle was open to the whole gathering, the smaller was sacred "
        "and kept for the elders and the young men being made men. There boys at the edge of manhood were taught the "
        "sacred songs, dances and Law of their people. In the south-east the bora is often linked to the creator "
        "Baiame, and the path between the circles may follow a pattern in the Milky Way. Many bora grounds were "
        "ploughed out or built over after colonisation; others are protected today as places that still matter to "
        "their communities.",
  strategy="The first place of the Dreaming in a city: a little culture and education, a priest, and happiness where the "
           "Dreaming is the state religion. The Corroboree Ground needs it.",
  icon='Two low rings of raised red earth joined by a narrow path on open grassland under gum trees, seen from a little '
       'above. Red earth, pale grass, grey-green leaves.')

B(key='HZ_CORROBOREE_GROUND', rel='DREAMING', kind='REG', cls='MONASTERY_II', name='Corroboree Ground',
  adv='ADVISOR_RELIGION', tech=None, sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_BORA_GROUND']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))],
  relchange=1, props=[('EDUCATION', 2)], flav=[('RELIGION', 10), ('CULTURE', 5)],
  summary='trains Message Stick Carriers; +1 happy, +2 culture, +2 education; needs a Bora Ground',
  pedia="Corroboree is the word English took, soon after 1788, from garaabara, a style of dance of the Dharug people "
        "of the Sydney region, and it came to mean any gathering of Aboriginal people for dance, song and ceremony. A "
        "corroboree may be sacred, festive or warlike; dancers paint their bodies and singers keep time. Neighbouring "
        "peoples were summoned to the great gatherings with message sticks, and there songs, dances, alliances and "
        "goods passed between them. Some corroborees were public: in 1885 about a hundred Aboriginal men and women "
        "danced a Grand Corroboree at the Adelaide Oval before some twenty thousand people, and the profits went to "
        "the performers.",
  strategy="Trains the Message Stick Carriers who carry the Dreaming to other cities, and adds happiness, culture and "
           "education. Needs a Bora Ground.",
  icon='Dancers with white-painted bodies in a ring of firelight at dusk, a singer with clapsticks at the side. Fire '
       'orange, white body paint, deep blue night.')

B(key='HZ_PAINTED_ROCK_SHELTER', rel='DREAMING', kind='REG', cls='CATHEDRAL_II', name='Painted Rock Shelter',
  adv='ADVISOR_RELIGION', tech='TECH_MYSTICISM', sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_CORROBOREE_GROUND']))],
  eff=[('iStateReligionHappiness', 1), ('CommerceChanges', commerce(0, 0, 3)), ('CommerceModifiers', commerce(0, 0, 2)),
       ('SpecialistCounts', specialists([('PRIEST', 2)]))],
  relchange=3, props=[('EDUCATION', 2), ('TOURISM', 1)], flav=[('RELIGION', 10), ('CULTURE', 8)],
  summary='Mysticism; +1 happy (state religion), +3 culture, +2 percent culture, 2 priests, +2 education, +1 tourism',
  pedia="Across Australia, rock shelters hold paintings and engravings made and renewed over tens of thousands of years. "
        "At Ubirr in Kakadu the rock faces have been painted and repainted for millennia, and its main gallery is "
        "crowded with fish, turtles and wallabies in the X-ray style that shows their bones and organs; in the "
        "Kimberley the cloud-headed Wandjina look down from the shelter walls. These are not only pictures. Many record "
        "the deeds of ancestral beings at the very place where they happened, and the right to paint them belongs to "
        "particular people. The people of the Mowanjum community repaint the Wandjina images to keep the Wandjina "
        "present, and they hold that the repainting brings the monsoon rains. A painted shelter is sanctuary, record "
        "and school at once, where the Law is taught at the place it speaks of.",
  strategy="The greatest house of the Dreaming in a city: culture, happiness under the state religion, two priests and "
           "a few visitors. Needs Mysticism and a Corroboree Ground.",
  icon='An overhanging sandstone shelter whose back wall is covered in red and white paintings of a barramundi in X-ray '
       'style and a tall cloud-headed figure. Sandstone orange, red ochre, white.')

B(key='HZ_CULTURAL_BURNING_GROUNDS', rel='DREAMING', kind='REG', cls=None, name='Cultural Burning Grounds',
  adv='ADVISOR_GROWTH', tech=None, sizes=(1, 1, 1, 0), gates=[],
  eff=[('YieldChanges', yields(1))], static=[('FLAMMABILITY', -5)],
  relchange=0, props=[], flav=[('GROWTH', 6), ('RELIGION', 3)],
  summary='+1 food, -5 flammability',
  pedia="Aboriginal people have shaped the Australian land with fire for many thousands of years. Small, cool fires, lit "
        "in the right season and the right place, burn the grass and litter in patches, leave the trees alive and "
        "bring new growth that draws game, and the patchwork of burnt and unburnt ground keeps great wildfires from "
        "running. The archaeologist Rhys Jones called it fire-stick farming in 1969; its keepers speak of cultural "
        "burning, or cool burning. The knowledge belongs to country and is taught on country. Where colonisation broke "
        "it, custodians from places where it never stopped, such as the Noongar with their cold fire, are teaching it "
        "again, and a 2019 study by the Darwin Centre for Bushfire Research found that bringing traditional burning "
        "back on a large scale had greatly reduced the land destroyed by wildfire.",
  strategy="Cool fires on the city's country: a little more food and less danger of fire. Cities of the Dreaming only.",
  icon='A low line of small flames creeping through dry grass under standing trees, a person with a burning stick '
       'walking behind it, thin pale smoke. Flame orange, straw yellow, eucalyptus green.')

B(key='HZ_BAIAMES_NGUNNHU', rel='DREAMING', kind='WW', cls=None, name="Baiame's Ngunnhu", adv='ADVISOR_GROWTH',
  tech='TECH_FISHING', sizes=(2, 0, 1, 1), gates=[('bRiver', 1)],
  eff=[('YieldChanges', yields(3)), ('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_PROPHET', 2), relchange=2, props=[('TOURISM', 2)], flav=[('GROWTH', 8), ('RELIGION', 6), ('CULTURE', 4)],
  summary='Fishing, river; +3 food, +1 health, +1 happy, +3 culture, 2 Great Prophet points, +2 tourism',
  pedia="On the Barwon River at Brewarrina in north-western New South Wales, a rock bar about 400 metres long holds a "
        "maze of stone walls and ponds: Baiame's Ngunnhu, the largest system of traditional fish traps recorded in "
        "Australia. The Ngemba Wayilwan people, its custodians, say that the ancestral being Baiame designed the traps "
        "by casting his net across the river, that his two sons built them in stone, and that Baiame laid down that "
        "their use and care be shared with the neighbouring peoples; particular traps were given to each family group. "
        "Reworked by river and people over a span no one can measure, the traps may be among the oldest human "
        "constructions in the world. They were placed on the New South Wales State Heritage Register in 2000 and on "
        "the National Heritage List in 2005.",
  strategy="A wonder of the Dreaming for a river city: food, health and happiness, culture, Great Prophet points and "
           "visitors. Needs the Dreaming in the city and Fishing.",
  icon='Curving low stone walls forming a maze of ponds across a shallow brown river, water spilling between them. River '
       'brown, grey stone, white foam.',
  splash='A wide river in low summer flow at Brewarrina: a 400-metre bar of grey stones laid in curved walls and '
         'heart-shaped ponds, a family wading among them with nets, river red gums on the banks, a hot pale sky.')

B(key='HZ_MURUJUGA', rel='DREAMING', kind='SHRINE', cls=None, name='Murujuga', adv='ADVISOR_RELIGION',
  tech=None, sizes=None, gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_PROPHET', 1), relchange=1, props=[('TOURISM', 3)], flav=[('RELIGION', 10), ('CULTURE', 5)],
  summary='holy city shrine (Great Prophet): +4 culture, +1 culture per city of the faith worldwide, +3 tourism',
  pedia="Murujuga, the Burrup Peninsula and the islands of the Dampier Archipelago in the Pilbara of Western Australia, "
        "holds one of the largest collections of rock engravings in the world: more than a million petroglyphs pecked "
        "into its dark red rock, some of them thought to be more than 45,000 years old. They show animals, tracks, "
        "people and the figures of the Law. Its traditional owners are the Yaburara, who were killed in great "
        "numbers in the Flying Foam Massacre of 1868; since then five peoples, the Yaburara, Ngarluma, Mardudhunera, "
        "Yindjibarndi and Wong-Goo-Tt-Oo, have cared for it together. In 2022 one of its custodians told the United Nations in Geneva that the rock art archives their lore. Murujuga was placed "
        "on the Australian National Heritage List in 2007, and in July 2025 the Murujuga Cultural Landscape was "
        "inscribed on the World Heritage List.",
  strategy="The holy shrine of the Dreaming, raised by a Great Prophet in its holy city: culture, Great Prophet points, "
           "visitors and culture from every city of the faith in the world.",
  icon='A heap of dark red boulders with pale engraved figures of a kangaroo, an emu track and a human figure on their '
       'faces. Rust red, pale cream engravings, blue sky.',
  splash='A rocky red hill of tumbled boulders above a turquoise sea in the Pilbara, the boulders covered in pale pecked '
         'engravings of animals, tracks and people, spinifex in the gaps, low evening sun.')

# ================= Bon (Ancient; temple, monastery, cathedral as Shinto has them)
B(key='HZ_BON_TEMPLE', rel='BON', kind='REG', cls='TEMPLE', name='Bon Temple', adv='ADVISOR_RELIGION',
  tech=None, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iMaintenanceModifier', -5), ('iStateReligionHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)),
       ('SpecialistCounts', specialists([('PRIEST', 1)]))],
  relchange=2, props=[('EDUCATION', 1)], flav=[('RELIGION', 10)],
  summary='+1 happy (state religion), +2 culture, 1 priest, +1 education',
  pedia="To a visitor a Bon temple, a lhakhang or house of the deities, looks much like the other temples of Tibet: "
        "whitewashed walls, a gilded roof, prayer flags, rows of butter lamps before painted images. The difference is "
        "in what the Bonpo see. The images are of Tonpa Shenrab and the enlightened beings of Bon, the yungdrung on the "
        "doors turns to the left, the prayer wheels carry Bon mantras and turn to the left, and worshippers walk round "
        "the temple keeping it on their left hand, counterclockwise. The temple is where the village makes its daily "
        "offerings of water, light and incense and holds the rituals that protect the household, the herds and the "
        "harvest.",
  strategy="The first house of Bon in a city: culture, a priest, happiness where Bon is the state religion.",
  icon='A small whitewashed Tibetan temple with a gilded roof and strings of prayer flags, a blue door with a golden '
       'sun disc above it. White, gold, deep red and blue.')

B(key='HZ_BON_MONASTERY', rel='BON', kind='REG', cls='MONASTERY', name='Bon Monastery', adv='ADVISOR_RELIGION',
  tech=None, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iWarWearinessModifier', -10), ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_PEOPLE', 2)])),
       ('iHealth', 1), ('CommerceChanges', commerce(0, 1, 2))],
  relchange=1, props=[('EDUCATION', 2)], flav=[('RELIGION', 10), ('SCIENCE', 3)],
  summary='trains Bonpo Lamas; +1 research, +2 culture, +1 health, +2 education, -10 percent war weariness',
  pedia="More than three hundred Bon monasteries had been founded in Tibet before the Chinese occupation. The first "
        "great one, Yeru Wensakha in Tsang, was founded in 1072; after a flood ruined it in 1386, Menri took its place in "
        "1405. In a monastery the young monks learn to read and chant the scriptures, to make offerings and play the "
        "ritual drum and cymbals, and to keep the vows of the order; the ablest go on to years of study. A monastery was "
        "also its valley's school and library, and a refuge for travellers, the sick and the old. Since 1959 Bonpo "
        "monks in exile have built new monasteries in India and Nepal.",
  strategy="Trains the Bonpo Lamas who carry Bon to other cities; adds research, culture and health and heals people "
           "on the march.",
  icon='A cluster of white and red monastery buildings climbing a steep brown hillside, a golden roof at the top. '
       'White, maroon, gold on brown.')

B(key='HZ_BON_DIALECTIC_SCHOOL', rel='BON', kind='REG', cls='CATHEDRAL', name='Bon Dialectic School',
  adv='ADVISOR_SCIENCE', tech=None, sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_BON_TEMPLE', 'BUILDING_HZ_BON_MONASTERY']))],
  eff=[('iMaintenanceModifier', -8), ('iHappiness', 1), ('iStateReligionHappiness', 1),
       ('CommerceChanges', commerce(0, 2, 0)), ('CommerceModifiers', commerce(0, 5, 2)),
       ('SpecialistCounts', specialists([('PRIEST', 1), ('SCIENTIST', 1)]))],
  relchange=3, props=[('EDUCATION', 5)], flav=[('RELIGION', 10), ('SCIENCE', 6)],
  summary='+2 research, +5 percent research, +2 percent culture, +1 happy, +1 happy (state religion), priest and '
          'scientist, +5 education; needs Bon Temple and Bon Monastery',
  pedia="In the courtyard of a Tibetan monastery the questioner stands, claps the hands and stamps a foot to drive a "
        "point home, and the defender, seated, must answer in the strict forms of logic. Debate is the road of the "
        "higher studies of Bon as of Tibetan Buddhism. Menri Monastery opened a debating college in 1947 for the study "
        "of the sutra teachings. In exile the refounded Menri at Dolanji in India and Triten Norbutse in Nepal rebuilt "
        "the long course of study that leads to the degree of geshe, the highest degree of Bon learning, and they are "
        "today the two monasteries in exile where it can be earned.",
  strategy="The greatest house of Bon in a city, and a school: research, culture, happiness, a priest and a scientist. "
           "Needs a Bon Temple and a Bon Monastery in the city.",
  icon='Two young monks in maroon robes in a sunny stone courtyard, one standing with hands raised mid-clap, the other '
       'seated answering. Maroon, saffron yellow, warm grey stone.')

B(key='HZ_MATRI_MANTRA_WALL', rel='BON', kind='REG', cls=None, name='Ma Tri Mantra Wall', adv='ADVISOR_CULTURE',
  tech=None, sizes=(1, 1, 1, 0), gates=[],
  eff=[('iHappiness', 1), ('iWarWearinessModifier', -10), ('CommerceChanges', commerce(0, 0, 2))],
  relchange=0, props=[], flav=[('RELIGION', 5), ('CULTURE', 5)],
  summary='+1 happy, +2 culture, -10 percent war weariness',
  pedia="Along the paths of Bon country lie walls and cairns of flat stones carved with mantras, and pilgrims add to "
        "them stone by stone. The most common carving is the great mantra of Bon, Om ma tri mu ye sa le du, one of the "
        "three heart mantras of the faith and the essence of the teaching of Tonpa Shenrab; unlike many mantras, it "
        "may be recited by anyone. A Bonpo walking past such a wall keeps it on the left hand, the opposite way to a "
        "Buddhist neighbour. To carve the mantra, to recite it and to walk round it are all ways of gathering merit "
        "for every living being.",
  strategy="Stones carved with the great mantra of Bon: happiness, culture and a calmer people in time of war. Cities "
           "of Bon only.",
  icon='A long low wall of flat grey stones, each carved with lines of Tibetan letters painted white, red and yellow, '
       'prayer flags behind it. Grey stone, white, red, yellow.')

B(key='HZ_YERU_WENSAKHA', rel='BON', kind='WW', cls=None, name='Yeru Wensakha', adv='ADVISOR_SCIENCE',
  tech='TECH_PHILOSOPHY', sizes=(2, 0, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_BON_MONASTERY']))],
  eff=[('CommerceChanges', commerce(0, 4, 3)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('FreeSpecialistCounts', free_specialists([('PRIEST', 1)])), ('iStateReligionHappiness', 1)],
  gp=('UNIT_PROPHET', 2), relchange=2, props=[('EDUCATION', 6)], flav=[('RELIGION', 8), ('SCIENCE', 6), ('CULTURE', 4)],
  summary='Philosophy; +4 research, +3 culture, free priest, +1 happy (state religion), 2 Great Prophet points, '
          '+6 education; needs a Bon Monastery',
  pedia="Yeru Wensakha, in the Tsang region of central Tibet, was the first great monastery of Bon. It was founded in "
        "1072 by Druje Yungdrung Lama of the Dru, a family of Bon teachers, and for three centuries it was the chief "
        "seat of Bon learning, where the scriptures brought to light in the eleventh century were studied and "
        "taught. In 1386 floods ruined it. The news moved Nyamme Sherab Gyaltsen to found Menri in 1405 to carry on "
        "its teaching, and its lineages live on there. Sources spell the name in several ways: Yeru Wensakha, Yeru "
        "Ensaka, Wensaka.",
  strategy="A wonder of Bon learning: research, culture, a free priest, Great Prophet points and education. Needs Bon "
           "in the city, a Bon Monastery and Philosophy.",
  icon='A walled Tibetan monastery on a river plain under bare mountains, white walls and a red assembly hall. White, '
       'maroon, ochre plain, blue sky.',
  splash='A great walled monastery of white and red buildings on the plain of the Tsangpo in the eleventh century, '
         'monks crossing the courtyard with books wrapped in cloth, bare brown mountains and a hard blue sky behind.')

B(key='HZ_MENRI_MONASTERY', rel='BON', kind='SHRINE', cls=None, name='Menri Monastery', adv='ADVISOR_RELIGION',
  tech=None, sizes=None, gates=[],
  eff=[('CommerceChanges', commerce(0, 2, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_PROPHET', 1), relchange=1, props=[('EDUCATION', 3)], flav=[('RELIGION', 10), ('SCIENCE', 3)],
  summary='holy city shrine (Great Prophet): +2 research, +4 culture, +1 research and +1 culture per city of the faith worldwide, +3 education',
  pedia="Tashi Menri, in the Tobgyal valley of Tsang, has been the mother monastery of Bon since 1405, when Nyamme "
        "Sherab Gyaltsen founded it on the slope of Mount Shari Phowa after the flood that ruined Yeru Wensakha. Its "
        "abbot is recognised as the spiritual leader of the Bon religion. Menri grew to four colleges and some 250 "
        "branch monasteries, and in 1959 it had between four and five hundred monks. In 1967 the exiled teachers "
        "Lungtok Tenpai Nyima and Lopon Tenzin Namdak refounded it at Dolanji in Himachal Pradesh, India, where its "
        "monks keep the geshe course and the lineage of Bon alive.",
  strategy="The holy shrine of Bon, raised by a Great Prophet in its holy city: research, culture, education, Great "
           "Prophet points and research and culture from every city of the faith in the world.",
  icon='A large white monastery with red upper walls and golden roof ornaments set against a green mountain slope. '
       'White, red, gold, green.',
  splash='Menri Monastery on a steep slope above a river valley in Tsang: tiers of white and red buildings with golden '
         'roof finials, prayer flags strung to the hillside, monks in maroon on the steps, snow peaks far away.')

# ================= Mithraism (Classical; temple, monastery, cathedral)
B(key='HZ_MITHRAEUM', rel='MITHRAISM', kind='REG', cls='TEMPLE', name='Mithraeum', adv='ADVISOR_RELIGION',
  tech=None, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iMaintenanceModifier', -5), ('iStateReligionHappiness', 1), ('CommerceChanges', commerce(1, 0, 1)),
       ('SpecialistCounts', specialists([('PRIEST', 1)]))],
  relchange=2, props=[('EDUCATION', 1)], flav=[('RELIGION', 10), ('MILITARY', 2)],
  summary='+1 happy (state religion), +1 gold, +1 culture, 1 priest, +1 education',
  pedia="A mithraeum was a cave, or a room made to look like one, most often underground or inside another building. "
        "A narrow hall ran between two raised benches where the initiates reclined for the ritual meal, and at its far "
        "end stood the cult image: Mithras in a Phrygian cap, kneeling on a bull and plunging a dagger into its neck, "
        "while a dog and a snake reach for the blood and a scorpion seizes the bull, between the torch-bearers Cautes "
        "and Cautopates. Some had openings in the roof that let in the light. Mithraea stayed small, and a great city might "
        "hold many of them.",
  strategy="The meeting place of the initiates: a little gold and culture, a priest, happiness where Mithraism is the "
           "state religion.",
  icon='A low vaulted underground hall with benches on both sides, lamplight falling on a relief of Mithras slaying the '
       'bull at the far end. Lamp gold, stone grey, red cloak.')

B(key='HZ_MITHRAIC_BROTHERHOOD', rel='MITHRAISM', kind='REG', cls='MONASTERY', name='Mithraic Brotherhood',
  adv='ADVISOR_RELIGION', tech=None, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iMilitaryProductionModifier', 10), ('CommerceChanges', commerce(1, 0, 1))],
  relchange=1, props=[('EDUCATION', 2)], flav=[('RELIGION', 10), ('MILITARY', 4)],
  summary='trains Mithraic Initiates; +10 percent military production, +1 gold, +1 culture, +2 education',
  pedia="An initiate of Mithras was received into the community with a handshake from the Father who led it, and the "
        "members called themselves syndexioi, those united by the handshake. Each community was a small society of "
        "its own, with its patrons and its roll of members by grade; at Dura-Europos on the Euphrates the members "
        "scratched their names and grades on the walls of the mithraeum. Seven grades marked the way up: Raven, "
        "Bridegroom, Soldier, Lion, Persian, Sun-Runner and Father, under Mercury, Venus, Mars, Jupiter, the Moon, the "
        "Sun and Saturn. The mosaic floor of the Mithraeum of Felicissimus at Ostia shows the symbols of all seven "
        "grades.",
  strategy="The brotherhood that receives and trains new initiates: they carry the cult to other cities. Adds military "
           "production, a little gold and culture.",
  icon='Two forearms clasped in a firm handshake in front of a small seven-rung ladder. Bronze, deep red, cream.')

B(key='HZ_PAINTED_MITHRAEUM', rel='MITHRAISM', kind='REG', cls='CATHEDRAL', name='Painted Mithraeum',
  adv='ADVISOR_RELIGION', tech=None, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_MITHRAEUM']))],
  eff=[('iMaintenanceModifier', -8), ('iWarWearinessModifier', -15), ('iHappiness', 1), ('iStateReligionHappiness', 2),
       ('CommerceChanges', commerce(0, 0, 2)), ('CommerceModifiers', commerce(0, 0, 2)),
       ('SpecialistCounts', specialists([('PRIEST', 2)]))],
  relchange=3, props=[('EDUCATION', 3)], flav=[('RELIGION', 10), ('CULTURE', 4)],
  summary='+1 happy, +2 happy (state religion), +2 culture, +2 percent culture, 2 priests, +3 education, -15 percent '
          'war weariness; needs a Mithraeum',
  pedia="The richest mithraea were painted from end to end. In the mithraeum of Santa Maria Capua Vetere, the Roman "
        "Capua, the bull-slaying fills the end wall and scenes of initiation are painted along the benches; at "
        "Dura-Europos on the Euphrates, Mithras rides out to hunt as a mounted archer and two seated prophets "
        "hold their scrolls; "
        "elsewhere the vault became a night sky of stars. The Dura-Europos mithraeum was taken down and rebuilt in "
        "the Yale University Art Gallery. These paintings are among the best evidence of what the cult taught, for "
        "its initiates wrote little down, and what they did write was kept from outsiders.",
  strategy="The greatest house of Mithras in a city: culture, happiness, two priests and less war weariness. Needs a "
           "Mithraeum in the city.",
  icon='A vaulted ceiling painted deep blue with gold stars above a red-and-white fresco of Mithras slaying the bull. '
       'Night blue, gold, red.')

B(key='HZ_FRONTIER_MITHRAEUM', rel='MITHRAISM', kind='REG', cls=None, name='Frontier Mithraeum',
  adv='ADVISOR_MILITARY', tech=None, sizes=(1, 1, 1, 0),
  gates=[('PrereqOrBuildings', blist(['BUILDING_BARRACKS']))],
  eff=[('DomainFreeExperiences', domain_xp([('DOMAIN_LAND', 2)])), ('iWarWearinessModifier', -10)],
  relchange=0, props=[], flav=[('MILITARY', 8), ('RELIGION', 3)],
  summary='+2 experience for new land units, -10 percent war weariness; needs a Barracks',
  pedia="Wherever the legions stood, Mithras had a temple. On Hadrian's Wall the forts of Carrawburgh, Housesteads and "
        "Rudchester each had a mithraeum, and the soldiers of the legions on the Danube built five at Carnuntum. The "
        "mithraeum of Carrawburgh, outside the fort of Brocolitia, had in the early third century a pit that is "
        "thought to have served the ordeals of initiation, and its altars were set up by commanders of the garrison. "
        "A cult of an unconquered god, with its grades, its discipline and its oaths, suited men under arms, and "
        "soldiers carried it from one frontier of the Empire to another.",
  strategy="A soldiers' temple beside the barracks: new land units start with more experience. Cities of Mithraism "
           "only.",
  icon='A small stone temple built against the wall of a Roman frontier fort, a legionary in a red cloak at its door. '
       'Stone grey, red, green turf.')

B(key='HZ_CARNUNTUM_MITHRAEUM', rel='MITHRAISM', kind='WW', cls=None, name='Carnuntum Mithraeum',
  adv='ADVISOR_MILITARY', tech='TECH_PAVED_ROADS', sizes=(2, 0, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_MITHRAEUM']))],
  eff=[('DomainFreeExperiences', domain_xp([('DOMAIN_LAND', 3)])), ('iMilitaryProductionModifier', 15),
       ('iStateReligionHappiness', 1), ('CommerceChanges', commerce(0, 0, 3)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_PROPHET', 2), relchange=2, props=[], flav=[('MILITARY', 8), ('RELIGION', 6)],
  summary='Paved Roads; +3 experience for land units, +15 percent military production, +1 happy (state religion), '
          '+3 culture, 2 Great Prophet points; needs a Mithraeum',
  pedia="Carnuntum, the legionary fortress and provincial capital on the Danube east of present-day Vienna, had at least "
        "five mithraea, served by the soldiers of the Fifteenth Legion and later the Fourteenth. In November 308 AD "
        "the emperors met there in conference to save the Tetrarchy, the rule of four emperors, and made Licinius "
        "emperor of the West. Before they parted they restored a sanctuary of Mithras and dedicated an altar to the "
        "Unconquered Sun God Mithras, patron of their empire; it is now in the Kunsthistorisches Museum in Vienna. Four "
        "years later Constantine, one of the Caesars of that settlement, won the battle of the Milvian Bridge and "
        "turned to Christ, and after the bans on pagan worship of 391 and 392 the cult faded there.",
  strategy="A wonder of the soldiers' god: new land units start with more experience, and military production rises. "
           "Needs a Mithraeum in the city and Paved Roads, on which the legions marched.",
  icon='A Roman stone altar with an inscription and a carved rayed sun on its top, in front of a cave-like temple door. '
       'Pale limestone, gold, red.',
  splash='A cold November day at the legionary fortress of Carnuntum on the Danube, AD 308: emperors in purple cloaks '
         'before a stone altar at the door of a sunken temple, standards of the legion behind, the grey river beyond.')

B(key='HZ_SAN_CLEMENTE_MITHRAEUM', rel='MITHRAISM', kind='SHRINE', cls=None, name='Mithraeum of San Clemente',
  adv='ADVISOR_RELIGION', tech=None, sizes=None, gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_PROPHET', 1), relchange=1, props=[('TOURISM', 3)], flav=[('RELIGION', 10), ('GOLD', 3)],
  summary='holy city shrine (Great Prophet): +2 gold, +4 culture, +1 gold and +1 culture per city of the faith worldwide, +3 tourism',
  pedia="Beneath the Basilica of San Clemente in Rome, built just before 1100, lie two older layers: a church of the "
        "fourth century, and below it a Roman house and a block of apartments raised over buildings burnt in the "
        "Great Fire of 64. Around 200 AD a mithraeum was made in the courtyard of the block, a room about ten metres "
        "long whose apse was lined with pumice to make it look like a cave. At its centre stands an altar carved with "
        "Mithras slaying the bull, the torch-bearers on its sides, and a dedication names the Father who gave it, "
        "Cnaeus Arrius Claudianus. Found in 1867, it could not be explored until drains were dug in 1914; today "
        "visitors reach it by going down through the two churches above.",
  strategy="The holy shrine of Mithraism, raised by a Great Prophet in its holy city: gold, culture, visitors, Great "
           "Prophet points and gold and culture from every city of the faith in the world.",
  icon='A small vaulted chamber with a stone altar carved with the bull-slaying scene, rough cave-like walls. Grey '
       'stone, warm lamp light, a touch of red.',
  splash='The underground mithraeum of San Clemente in Rome by lamplight: a narrow vaulted room with stone benches on '
         'both sides, rough pumice walls at the far end, and at the centre a white marble altar carved with Mithras '
         'slaying the bull.')

# ---------------------------------------------------------------- missionaries (copy UNIT_TENGRI_MISSIONARY; art reused)
UNITS = {
    'DREAMING': dict(key='HZ_MESSAGE_STICK_CARRIER', name='Message Stick Carrier', prereq='BUILDING_HZ_CORROBOREE_GROUND',
                     art_from='ART_DEF_UNIT_SHAMAN_MISSIONARY',
                     pedia="Message sticks are carved pieces of wood, most of them about a hand long, that Aboriginal "
                           "Australians sent between peoples. A designated messenger carried the stick openly, on the "
                           "tip of a spear, in a net bag or tucked into a headband, and the stick showed the bearer to be "
                           "an envoy with the right to cross another people's country. On arrival the messenger handed "
                           "it over and spoke the message, pointing to the marks that recalled it. Message sticks "
                           "summoned neighbours to ceremonies, initiations, mourning rites and corroborees; in the game "
                           "the carrier brings the ceremonies of the Dreaming to a new city.",
                     icon='A messenger walking through red desert country holding up a short carved and notched wooden '
                          'stick. Red earth, ochre, white body paint.'),
    'BON': dict(key='HZ_BONPO_LAMA', name='Bonpo Lama', prereq='BUILDING_HZ_BON_MONASTERY',
                art_from='ART_DEF_UNIT_MISSIONARY_BUDDHIST',
                pedia="In Bon, as in Tibetan Buddhism, a lama is a teacher. Bonpo lamas travelled between the villages "
                      "and the nomad camps of the plateau, performing the rituals for health, harvest and the dead, "
                      "teaching the mantras and the Nine Ways, and consecrating new temples. Since 1959 teachers of Bon in "
                      "exile have founded monasteries and centres in India and Nepal and then in Europe and the "
                      "Americas.",
                icon='A lama in maroon robes and a tall yellow hat walking with a prayer wheel in one hand. Maroon, '
                     'saffron, gold.'),
    'MITHRAISM': dict(key='HZ_MITHRAIC_INITIATE', name='Mithraic Initiate', prereq='BUILDING_HZ_MITHRAIC_BROTHERHOOD',
                      art_from='ART_DEF_UNIT_MISSIONARY_HELLENISM',
                      pedia="Mithras had no preachers. His cult travelled with its initiates: legionaries posted from "
                            "the East to the Rhine and the Danube, merchants and customs officers on the roads and "
                            "rivers, slaves and freedmen in the households of the great. Wherever a handful of "
                            "initiates gathered under a Father, a new mithraeum could be dug. In the game the initiate "
                            "founds the cult in a new city.",
                      icon='A Roman soldier in a red cloak and Phrygian cap holding a small lamp. Red, bronze, warm '
                           'lamp light.'),
}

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


RELBY = dict((r['key'], r) for r in RELS)


def cost_col(e):
    cols = [tech_col(RELBY[e['rel']]['tech'])]
    if CLASS_TECH.get(e['cls']):
        cols.append(tech_col(CLASS_TECH[e['cls']]))
    if e.get('tech'):
        cols.append(tech_col(e['tech']))
    return max(cols)


def cost(e):
    return COST_BASE[cost_col(e)] * MULT[e['kind']]


def rtype(key):
    return 'RELIGION_HZ_' + key


def building_xml(e):
    t = 'BUILDING_' + e['key']
    rel = rtype(e['rel'])
    L = [('Type', t)]
    if e['cls']:
        L.append(('SpecialBuildingType', 'SPECIALBUILDING_' + e['cls']))
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] in ('WW', 'SHRINE'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    if e['kind'] == 'SHRINE':
        L += [('HolyCity', rel), ('ReligionType', rel), ('GlobalReligionCommerce', rel)]
    else:
        L += [('ReligionType', rel), ('PrereqReligion', rel)]
    L.append(('fVisibilityPriority', 1))
    if e.get('tech'):
        L.append(('PrereqTech', e['tech']))
    L += e['gates']
    if e['kind'] != 'SHRINE':
        s = e['sizes']
        L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
              ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3])]
        if e['kind'] == 'WW':
            L.append(('iHurryCostModifier', 100))
    L += e['eff']
    if e['relchange']:
        L.append(('ReligionChanges', ('raw', [('ReligionChange', [('ReligionType', rel), ('iReligionChange', e['relchange'])])])))
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'SHRINE': 8, 'REG': 4}[e['kind']]))
    L.append(('ConstructSound', RELBY[e['rel']]['sound']))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] in ('WW', 'SHRINE'):
        L += [('iConquestProb', 100), ('bNukeImmune', 1)]
    else:
        L.append(('bNeverCapture', 1))
    if e.get('static'):
        L.append(('Properties', static_props(e['static'])))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def religion_xml(r):
    tk = 'TXT_KEY_' + r['tech']
    nm = r['key'].lower()
    L = [('Type', rtype(r['key'])), ('Description', tk), ('Adjective', tk + '_ADJECTIVE'), ('Civilopedia', tk + '_PEDIA'),
         ('TechPrereq', r['tech']), ('FreeUnit', 'UNIT_' + r['missionary']), ('iFreeUnits', r['free_units']),
         ('iSpreadFactor', r['spread']), ('iTGAIndex', r['tga']),
         ('GlobalReligionCommerces', ('list', 'iGlobalReligionCommerce', list(r['glob']))),
         ('HolyCityCommerces', ('list', 'iHolyCityCommerce', list(r['holy']))),
         ('StateReligionCommerces', ('list', 'iStateReligionCommerce', list(r['state']))),
         ('Button', BTN % ('hz_rel_' + nm)),
         ('TechButton', BTN % ('hz_tech_' + r['tech'][len('TECH_HZ_'):].lower())),
         ('GenericTechButton', BTN % ('hz_tech_' + r['tech'][len('TECH_HZ_'):].lower())),
         ('MovieFile', r['movie']), ('MovieSound', r['movie_sound']), ('Sound', r['sound']),
         ('Flavors', flavors(r['rflav']))]
    out = ['\t\t<ReligionInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</ReligionInfo>')
    return out


SUBCOMBATS = ['UNITCOMBAT_PACIFIST', 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_SPECIES_HUMAN', 'UNITCOMBAT_MOTILITY_FOOT',
              'UNITCOMBAT_QUALITY_MEDIOCRE', 'UNITCOMBAT_GROUP_PARTY', 'UNITCOMBAT_SIZE_MEDIUM',
              'UNITCOMBAT_HEALS_AS_PEOPLE']


def unit_xml(rkey, u):
    t = 'UNIT_' + u['key']
    rel = rtype(rkey)
    L = [('Type', t), ('Special', 'SPECIALUNIT_PEOPLE'), ('Capture', t), ('Combat', 'UNITCOMBAT_MISSIONARY'),
         ('SubCombatTypes', [('SubCombatType', s) for s in SUBCOMBATS]), ('Domain', 'DOMAIN_LAND'),
         ('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]), ('DefaultUnitAI', 'UNITAI_MISSIONARY'),
         ('UnitAIs', [('UnitAI', [('UnitAIType', 'UNITAI_MISSIONARY'), ('bUnitAI', 1)])]),
         ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Advisor', 'ADVISOR_RELIGION'),
         ('ReligionSpreads', [('ReligionSpread', [('ReligionType', rel), ('iReligionSpread', 80)])]),
         ('PrereqReligion', rel), ('PrereqAndBuildings', blist([u['prereq']])), ('iCost', 110),
         ('iAdvancedStartCost', -1), ('iMoves', 2), ('iAsset', 1),
         ('UnitMeshGroups', [('iGroupSize', 1), ('fMaxSpeed', '1.75'), ('fPadTime', 1), ('iMeleeWaveSize', 1),
                             ('iRangedWaveSize', 0),
                             ('UnitMeshGroup', [('iRequired', 1), ('EarlyArtDefineTag', 'ART_DEF_' + t)])]),
         ('FormationType', 'FORMATION_TYPE_DEFAULT')]
    out = ['\t\t<UnitInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</UnitInfo>')
    return out


def live_art_define(art_type):
    p = os.path.join(os.path.dirname(HZ), 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Unit.xml')
    txt = io.open(p, encoding='utf-8', errors='replace').read()
    i = txt.index('<Type>%s</Type>' % art_type)
    s = txt.rindex('<UnitArtInfo>', 0, i)
    e = txt.index('</UnitArtInfo>', i) + len('</UnitArtInfo>')
    return txt[s:e]


def unit_art_xml(u):
    import re
    block = live_art_define(u['art_from'])
    block = re.sub(r'<Type>[^<]*</Type>', '<Type>ART_DEF_UNIT_%s</Type>' % u['key'], block, count=1)
    block = re.sub(r'<Button>[^<]*</Button>', '<Button>%s</Button>' % (BTN % ('hz_' + u['key'][3:].lower())), block, count=1)
    lines = [ln.strip() for ln in block.splitlines()]
    out = ['\t\t<!-- clone of %s (model reused), new Type and Button only -->' % u['art_from']]
    depth = 2
    for ln in lines:
        if not ln:
            continue
        if ln.startswith('</'):
            depth -= 1
        out.append('\t' * depth + ln)
        if ln.startswith('<') and not ln.startswith('</') and not ln.endswith('/>') and '</' not in ln:
            depth += 1
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for r in RELS:
        base = 'TXT_KEY_' + r['tech']
        out += [(base, r['name']), (base + '_ADJECTIVE', r['adj']), (base + '_PEDIA', r['pedia']),
                (base + '_QUOTE', r['quote']), (base + '_STRATEGY', r['strategy'])]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for rk, u in UNITS.items():
        t = 'TXT_KEY_UNIT_' + u['key']
        out += [(t, u['name']), (t + '_PEDIA', u['pedia'])]
    return out


HEAD = "<?xml version='1.0' encoding='UTF-8'?>"


def main():
    mod = os.path.join(FA, 'Modules', 'Horizons')
    # religions
    xml = [HEAD, '<!-- Horizons module, batch FA (round 8 "Crescendo"): three religions - the Dreaming (TGA 29), Bon '
                 '(TGA 30), Mithraism (TGA 31). Generated by _work/gen_fa.py -->',
           '<Civ4ReligionInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<ReligionInfos>']
    for r in RELS:
        xml += religion_xml(r)
    xml += ['\t</ReligionInfos>', '</Civ4ReligionInfo>', '']
    write(os.path.join(mod, 'Horizons_FA_CIV4ReligionInfo.xml'), '\n'.join(xml))
    # buildings
    xml = [HEAD, '<!-- Horizons module, batch FA: the buildings of three religions (%d). Generated by _work/gen_fa.py -->'
           % len(SPEC), '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(mod, 'Horizons_FA_CIV4BuildingInfos.xml'), '\n'.join(xml))
    # units
    xml = [HEAD, '<!-- Horizons module, batch FA: the missionaries of three religions. Generated by _work/gen_fa.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r in RELS:
        xml += unit_xml(r['key'], UNITS[r['key']])
    xml += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(mod, 'Horizons_FA_CIV4UnitInfos.xml'), '\n'.join(xml))
    # unit art defines
    xml = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch FA: unit art defines. Every model is an existing missionary model; only the '
           'buttons are new. Generated by _work/gen_fa.py -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for r in RELS:
        xml += unit_art_xml(UNITS[r['key']])
    xml += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(mod, 'Horizons_FA_CIV4ArtDefines_Unit.xml'), '\n'.join(xml))
    # prophet merge
    xml = [HEAD, '<!-- Horizons module, batch FA: merge entry for UNIT_PROPHET - the Great Prophet may spread the three '
                 'new religions and build their holy-city shrines (lists are united with the live ones,\n'
                 '     CvUnitInfo::copyNonDefaults). FormationType restated: a merge entry loses it otherwise '
                 '(as zDepend_Horizons_PJ_CIV4UnitInfos.xml). Generated by _work/gen_fa.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    L = [('Type', 'UNIT_PROPHET'),
         ('ReligionSpreads', [('ReligionSpread', [('ReligionType', rtype(r['key'])), ('iReligionSpread', 100)]) for r in RELS]),
         ('Buildings', [('BuildingType', 'BUILDING_' + e['key']) for e in SPEC if e['kind'] == 'SHRINE']),
         ('FormationType', 'FORMATION_TYPE_DEFAULT')]
    out = ['\t\t<UnitInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    xml += out + ['\t\t</UnitInfo>', '\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(mod, 'zDepend_Horizons_FA_CIV4UnitInfos.xml'), '\n'.join(xml))
    # texts
    txt = [HEAD, '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                 'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(FA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FA_CIV4GameText.xml'), '\n'.join(txt))
    # techs
    rows = ['type\tname\tera\tleaf_under\tadvisor\tflavors\teffects\tquote_source\tnote']
    for r in RELS:
        rows.append('\t'.join((r['tech'], r['name'], r['era'], r['leaf_under'], r['advisor'], r['tflav'], '',
                               r['quote_source'], r['note'])))
    write(os.path.join(FA, 'techs_FA.tsv'), '\n'.join(rows) + '\n')
    # art
    art = ['id\tkind\tsubject\tbrief']
    for r in RELS:
        nm = r['key'].lower()
        art.append('\t'.join(('hz_tech_' + r['tech'][len('TECH_HZ_'):].lower(), 'icon', r['name'] + ' (technology)',
                              r['tech_icon'] + ' One bold emblem that reads at 48 pixels; no text.')))
        art.append('\t'.join(('hz_rel_' + nm, 'icon', r['name'] + ' (religion button)',
                              r['rel_icon'] + ' Religion button; ALSO deliver the disabled twin hz_rel_%s_D.dds '
                              '(same picture, greyed and darkened), which the religion advisor shows while the '
                              'religion is unfounded.' % nm)))
        art.append('\t'.join(('hz_rel_' + nm, 'glyph', r['name'] + ' (font glyph, TGA %d)' % r['tga'],
                              r['glyph'] + ' Two cells per font size: the sign (code %d) and the sign with a small gold '
                              'star at top right for the holy city (code %d), in GameFont.tga (20 px) and '
                              'GameFont_75.tga (16 px), on a round badge like the live religion row.'
                              % (8550 + 2 * r['tga'], 8551 + 2 * r['tga']))))
        u = UNITS[r['key']]
        art.append('\t'.join(('hz_' + u['key'][3:].lower(), 'icon', u['name'],
                              u['icon'] + ' Unit button: one bold figure, readable at 64 px; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] in ('WW', 'SHRINE'):
            label = 'World Wonder' if e['kind'] == 'WW' else 'holy-city shrine'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(FA, 'art_FA.tsv'), '\n'.join(art) + '\n')

    print('written: %d religions, %d buildings, %d units, %d text entries, %d art rows'
          % (len(RELS), len(SPEC), len(UNITS), len(text_entries()), len(art) - 1))
    print('founding cost columns: %s' % ', '.join('%s=%d%s' % (r['tech'], tech_col(r['tech']),
                                                                '' if r['tech'] in PLAN_FA else ' (default)') for r in RELS))
    for e in SPEC:
        c = '-' if e['kind'] == 'SHRINE' else '%d@%d' % (cost(e), cost_col(e))
        print('  %-6s %-30s %-10s %-9s %s' % (e['kind'], e['key'], e['rel'], c, e['summary']))


if __name__ == '__main__':
    main()
