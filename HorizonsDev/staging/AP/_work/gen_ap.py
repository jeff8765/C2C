# -*- coding: utf-8 -*-
"""Generator for Horizons batch AP (round 6 "Atlas", Peoples I): 8 new civilizations, 9 leaders.

Adapted from batch LD (HZ/staging/LD/_work/gen_ld.py). Every new leader is a deep copy of a live LeaderHeadInfo (its AI
personality) with its identity, traits, favourite civic / religion, flavours, a handful of personality numbers and the
diplomacy music blocks of a kindred live leader replaced. New civilizations are full entries in LD's shape. No merge
entries this round. Texts in texts_ap.py, art briefs in art_ap.py; everything else is in the tables below.

    python gen_ap.py
"""
import os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AP = os.path.dirname(HERE)
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
CIVDIR = os.path.join(MOD, 'Assets', 'XML', 'Civilizations')
OUT_MOD = os.path.join(AP, 'Modules', 'Horizons')
OUT_TXT = os.path.join(AP, 'XML', 'GameText', 'Modules', 'Horizons')

P = etree.XMLParser(remove_comments=True)


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def child(e, n):
    for c in e:
        if ln(c) == n:
            return c
    return None


def load(fname, tag):
    root = etree.parse(os.path.join(CIVDIR, fname), P).getroot()
    return dict((child(e, 'Type').text.strip(), e) for e in root.iter() if ln(e) == tag)


LEADERS = load('CIV4LeaderHeadInfos.xml', 'LeaderHeadInfo')
CIVS = load('CIV4CivilizationInfos.xml', 'CivilizationInfo')
TRAITS = load('CIV4TraitInfos.xml', 'TraitInfo')
NEG = set(t for t, e in TRAITS.items() if (child(e, 'bNegativeTrait') is not None and child(e, 'bNegativeTrait').text.strip() == '1'))

# ------------------------------------------------------------------------------------------------ data
# id, name, civ key, female, clone personality, music from, traits (pos, pos, neg), favourite civic, favourite religion,
# flavours, personality overrides (field: value)
L = [
    ('TRUNG_TRAC', 'Trung Trac', 'VIETNAM', True, 'BOUDICA', 'SURYAVARMAN',
     ('CHARISMATIC', 'AGGRESSIVE', 'REVOLUTIONARY'), 'CIVIC_MATRIARCHY', 'RELIGION_SHAMANISM',
     [('MILITARY', 5), ('GROWTH', 2)],
     {'iMaxWarRand': 80, 'iBasePeaceWeight': 3, 'iRazeCityProb': 10, 'iWonderConstructRand': 15}),
    ('LE_LOI', 'Le Loi', 'VIETNAM', False, 'WILLEM_VAN_ORANJE', 'WANGKON',
     ('ORGANIZED', 'AGRICULTURAL', 'TEMPERAMENTAL'), 'CIVIC_MERITOCRACY', 'RELIGION_CONFUCIANISM',
     [('MILITARY', 4), ('GROWTH', 3)],
     {'iMaxWarRand': 150, 'iLimitedWarRand': 140, 'iBuildUnitProb': 32, 'iCloseBordersAttitudeChange': -3}),
    ('GAJAH_MADA', 'Gajah Mada', 'MAJAPAHIT', False, 'BISMARCK', 'SURYAVARMAN',
     ('IMPERIALIST', 'POLITICIAN', 'MEGALOMANIAC'), 'CIVIC_VASSALAGE', 'RELIGION_HINDUISM',
     [('MILITARY', 5), ('GOLD', 2)],
     {'iMaxWarRand': 120, 'iLimitedWarRand': 100, 'iConquestVictoryWeight': 40, 'iDominationVictoryWeight': 60}),
    ('RAJARAJA', 'Rajaraja I', 'CHOLA', False, 'SURYAVARMAN', 'ASOKA',
     ('INDUSTRIOUS', 'SEAFARING', 'EXCESSIVE'), 'CIVIC_BUREAUCRACY', 'RELIGION_HINDUISM',
     [('PRODUCTION', 5), ('MILITARY', 3)],
     {'iWonderConstructRand': 50, 'iCultureVictoryWeight': 45, 'iConquestVictoryWeight': 30}),
    ('AMANIRENAS', 'Amanirenas', 'NUBIA', True, 'HANNIBAL', 'RAMESSES',
     ('AGGRESSIVE', 'POLITICIAN', 'TEMPERAMENTAL'), 'CIVIC_DIVINE_RIGHT', 'RELIGION_KEMETISM',
     [('MILITARY', 5), ('RELIGION', 2)],
     {'iMaxWarRand': 120, 'iDiplomacyVictoryWeight': 35, 'iWonderConstructRand': 25}),
    ('AL_HASAN', 'Al-Hasan ibn Sulaiman', 'SWAHILI', False, 'MANSA_MUSA', 'SALADIN',
     ('FINANCIAL', 'CREATIVE', 'EXCESSIVE'), 'CIVIC_COINAGE', 'RELIGION_ISLAM',
     [('GOLD', 5), ('CULTURE', 2), ('RELIGION', 1)],
     {'iMaxWarRand': 250, 'iLimitedWarRand': 150, 'iWonderConstructRand': 30}),
    ('MVEMBA_A_NZINGA', 'Mvemba a Nzinga', 'KONGO', False, 'ZARA_YAQOB', 'SHAKA',
     ('SPIRITUAL', 'PHILOSOPHICAL', 'IDEALISTIC'), 'CIVIC_RELIGIOUS', 'RELIGION_CHRISTIANITY',
     [('RELIGION', 5), ('SCIENCE', 2)],
     {'iMaxWarRand': 250, 'iRazeCityProb': 0}),
    ('HIRAM', 'Hiram I', 'PHOENICIA', False, 'DIDO', 'HANNIBAL',
     ('SEAFARING', 'FINANCIAL', 'FOREIGN'), 'CIVIC_TRADE', 'RELIGION_CANAANISM',
     [('GOLD', 5), ('PRODUCTION', 2)],
     {'iMaxWarRand': 200, 'iLimitedWarRand': 160, 'iWonderConstructRand': 40,
      'OpenBordersRefuseAttitudeThreshold': 'ATTITUDE_ANNOYED'}),
    ('TIGRANES', 'Tigranes the Great', 'ARMENIA', False, 'CYRUS', None,
     ('AGGRESSIVE', 'IMPERIALIST', 'MEGALOMANIAC'), 'CIVIC_MONARCHY', 'RELIGION_ZOROASTRIANISM',
     [('MILITARY', 5), ('CULTURE', 2)],
     {'iMaxWarRand': 80, 'iLimitedWarRand': 100, 'iConquestVictoryWeight': 45, 'iCultureVictoryWeight': 35}),
]

# key, description, short, adjective, colour (rgb), secondary colour, art style, unit art style, culture region,
# sounds, capital (lat, lon), cities (capital first)
C = [
    ('VIETNAM', 'Empire of Dai Viet', 'Vietnam', 'Vietnamese', (0.08, 0.55, 0.43), 'COLOR_PLAYER_DARK_YELLOW',
     'ARTSTYLE_ASIA', 'UNIT_ARTSTYLE_ASIAN', 'ASIAN', 'KHMER', (21.033, 105.850),
     ['Thang Long', 'Me Linh', 'Co Loa', 'Luy Lau', 'Hoa Lu', 'Lam Kinh', 'Tay Do', 'Thien Truong', 'Van Don',
      'Pho Hien', 'Phu Xuan', 'Hoi An', 'Gia Dinh', 'Nghe An', 'Thanh Hoa', 'Hai Duong', 'Kinh Bac', 'Son Tay',
      'Lang Son', 'Cao Bang', 'Tuyen Quang', 'Hung Hoa', 'Phong Chau', 'Long Bien', 'Thai Nguyen', 'Dien Chau',
      'Hoan Chau', 'Dong Hoi', 'Thuan Hoa', 'Quang Ngai', 'Quy Nhon', 'Phu Yen', 'Bien Hoa', 'My Tho']),
    ('MAJAPAHIT', 'Majapahit Empire', 'Majapahit', 'Majapahit', (0.62, 0.27, 0.20), 'COLOR_PLAYER_WHITE',
     'ARTSTYLE_SOUTH_EAST_ASIA', 'UNIT_ARTSTYLE_KHMER', 'OCEANIAN', 'KHMER', (-7.558, 112.383),
     ['Trowulan', 'Daha', 'Kahuripan', 'Singhasari', 'Tuban', 'Canggu', 'Bubat', 'Surabaya', 'Gresik',
      'Pasuruan', 'Lumajang', 'Sadeng', 'Wengker', 'Matahun', 'Pajang', 'Lasem', 'Paguhan', 'Kabalan',
      'Pamotan', 'Sumenep', 'Gelgel', 'Palembang', 'Dharmasraya', 'Jambi', 'Pasai', 'Tumasik', 'Pahang',
      'Tanjungpura', 'Kutai', 'Bima', 'Dompu', 'Makassar', 'Buton', 'Solor']),
    ('CHOLA', 'Chola Empire', 'Chola', 'Chola', (0.55, 0.65, 0.25), 'COLOR_PLAYER_ORANGE',
     'ARTSTYLE_INDIA', 'UNIT_ARTSTYLE_INDIA', 'ASIAN', 'INDIA', (10.787, 79.138),
     ['Thanjavur', 'Gangaikonda Cholapuram', 'Pazhaiyarai', 'Uraiyur', 'Kaveripattinam', 'Kumbakonam',
      'Tiruvarur', 'Chidambaram', 'Srirangam', 'Tiruvaiyaru', 'Darasuram', 'Sirkazhi', 'Mayiladuthurai',
      'Thiruvidaimarudur', 'Vedaranyam', 'Kodumbalur', 'Tirukkoyilur', 'Tiruvannamalai', 'Vriddhachalam', 'Melpadi',
      'Tiruvottiyur', 'Mylapore', 'Karur', 'Talakad', 'Kolar', 'Polonnaruwa', 'Mantai', 'Kandalur', 'Vizhinjam',
      'Kanyakumari', 'Tirukkadaiyur', 'Tiruvalangadu']),
    ('NUBIA', 'Kingdom of Kush', 'Nubia', 'Nubian', (0.47, 0.32, 0.22), 'COLOR_GOLDENROD_1',
     'ARTSTYLE_EGYPT', 'UNIT_ARTSTYLE_NUBIA', 'AFRICAN', 'ETHIOPIA', (16.938, 33.749),
     ['Meroe', 'Napata', 'Kerma', 'Kawa', 'Sanam', 'Naqa', 'Musawwarat es-Sufra', 'Wad ban Naqa', 'Hamadab',
      'Dangeil', 'El-Hassa', 'Muweis', 'Basa', 'Soba', 'Old Dongola', 'Faras', 'Qasr Ibrim', 'Karanog', 'Gebel Adda',
      'Qustul', 'Ballana', 'Sai', 'Sedeinga', 'Abu Erteila', 'Tombos', 'Buhen', 'Amara East', 'Tabo', 'El-Kurru', 'Nuri',
      'Gebel Moya', 'Meinarti', 'Dakka', 'Arminna']),
    ('SWAHILI', 'Swahili City-States', 'Swahili Coast', 'Swahili', (0.00, 0.35, 0.40), 'COLOR_PLAYER_WHITE',
     'ARTSTYLE_ARABIA', 'UNIT_ARTSTYLE_MALI', 'AFRICAN', 'ETHIOPIA', (-8.958, 39.513),
     ['Kilwa', 'Mombasa', 'Malindi', 'Zanzibar', 'Lamu', 'Pate', 'Manda', 'Shanga', 'Siyu', 'Faza', 'Gedi',
      'Ungwana', 'Mtwapa', 'Vumba Kuu', 'Tongoni', 'Pangani', 'Kaole', 'Ozi', 'Kunduchi', 'Kizimkazi',
      'Unguja Ukuu', 'Tumbatu', 'Chwaka', 'Pujini', 'Ras Mkumbuu', 'Kisimani Mafia', 'Kua', 'Songo Mnara',
      'Sofala', 'Angoche', 'Mozambique', 'Quelimane', 'Domoni', 'Mutsamudu', 'Barawa']),
    ('KONGO', 'Kingdom of Kongo', 'Kongo', 'Kongo', (0.68, 0.30, 0.00), 'COLOR_PLAYER_WHITE',
     'ARTSTYLE_AFRICA', 'UNIT_ARTSTYLE_AFRICAN', 'AFRICAN', 'ZULU', (-6.267, 14.243),
     ['Mbanza Kongo', 'Mbanza Soyo', 'Mpinda', 'Mbanza Nsundi', 'Mbanza Mbamba', 'Mbanza Mpemba', 'Mbanza Mbata',
      'Mbanza Mpangu', 'Mbanza Wandu', 'Mbanza Nkusu', 'Mpemba Kasi', 'Vunda', 'Kibangu', 'Luanda Island', 'Mbwila',
      'Nkondo', 'Okanga', 'Mbamba Lovata', 'Ambriz', 'Ngongo Mbata', 'Nsonso', 'Kiowa', 'Wembo', 'Lemba',
      'Mbanza Zombo', 'Mbanza Nsuku', 'Kabunga', 'Mpangala', 'Vungu', 'Nambu a Ngongo', 'Mbumbi', 'Kitombo']),
    ('PHOENICIA', 'Phoenician City-States', 'Phoenicia', 'Phoenician', (0.50, 0.12, 0.37), 'COLOR_GOLDENROD_1',
     'ARTSTYLE_EGYPT', 'UNIT_ARTSTYLE_CARTHAGE', 'MIDDLE_EASTERN', 'CARTHAGE', (33.271, 35.196),
     ['Tyre', 'Sidon', 'Byblos', 'Arwad', 'Berytus', 'Sarepta', 'Ushu', 'Akko', 'Achziv', 'Dor', 'Amrit', 'Sumur',
      'Tripolis', 'Batroun', 'Umm el-Amed', 'Irqata', 'Shuksu', 'Joppa', 'Shiqmona', 'Mahalliba', 'Ardata',
      'Lapethos', 'Idalion', 'Tamassos', 'Tharros', 'Sulcis', 'Karalis', 'Panormus', 'Soloeis', 'Melite', 'Gaulos',
      'Mogador']),
    ('ARMENIA', 'Kingdom of Armenia', 'Armenia', 'Armenian', (0.97, 0.85, 0.68), 'COLOR_PLAYER_DARK_RED',
     'ARTSTYLE_CRESCENT', 'UNIT_ARTSTYLE_MIDDLE_EAST', 'MIDDLE_EASTERN', 'PERSIA', (37.974, 41.385),
     ['Tigranakert', 'Artashat', 'Armavir', 'Yervandashat', 'Vagharshapat', 'Dvin', 'Ani', 'Vostan', 'Erevan',
      'Garni', 'Bagaran', 'Ashtishat', 'Zarehavan', 'Karin', 'Arshamashat', 'Mtsurk', 'Nakhchavan', 'Kars',
      'Manazkert', 'Arjesh', 'Khlat', 'Daroynk', 'Mush', 'Yerznka', 'Kharberd', 'Bagavan', 'Shahapivan', 'Lori',
      'Kapan', 'Tatev', 'Goghtn', 'Sis']),
]

sys.path.insert(0, HERE)
from texts_ap import LEADER_PEDIA, CIV_PEDIA  # noqa: E402
from art_ap import PORTRAIT, FLAG  # noqa: E402

# ------------------------------------------------------------------------------------------------ helpers


def serialize(el, depth):
    pad = '\t' * depth
    name = ln(el)
    kids = [c for c in el if ln(c) is not None]
    text = (el.text or '').strip()
    if not kids:
        return '%s<%s>%s</%s>\n' % (pad, name, text, name) if text else '%s<%s/>\n' % (pad, name)
    s = '%s<%s>\n' % (pad, name)
    for c in kids:
        s += serialize(c, depth + 1)
    return s + '%s</%s>\n' % (pad, name)


def E(name, text=None, kids=()):
    e = etree.Element(name)
    if text is not None:
        e.text = str(text)
    for k in kids:
        e.append(k)
    return e


def plain(el):
    """Deep copy without namespaces."""
    n = E(ln(el), (el.text or '').strip() or None)
    for c in el:
        if ln(c) is not None:
            n.append(plain(c))
    return n


def set_child(el, name, value):
    c = child(el, name)
    if c is None:
        raise KeyError('%s has no <%s>' % (child(el, 'Type').text, name))
    c.text = str(value)


def replace_block(el, name, new):
    c = child(el, name)
    if c is None:
        raise KeyError('no <%s>' % name)
    el.replace(c, new)


def key_city(civ, name):
    return 'TXT_KEY_CITY_NAME_HZ_%s_%s' % (civ, re.sub(r'[^A-Z0-9]+', '_', name.upper()).strip('_'))


def words(s):
    return len(s.split())


texts = []      # (key, english)
report = []
civ_keys = [c[0] for c in C]

# ------------------------------------------------------------------------------------------------ leaders
leader_out = []
for (lid, name, civ, female, src, music, traits, civic, religion, flavors, over) in L:
    assert civ in civ_keys, civ
    base = plain(LEADERS['LEADER_' + src])
    t = 'LEADER_HZ_' + lid
    set_child(base, 'Type', t)
    set_child(base, 'Description', 'TXT_KEY_' + t)
    set_child(base, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    set_child(base, 'ArtDefineTag', 'ART_DEF_LEADER_HZ_' + lid)
    for k, v in over.items():
        set_child(base, k, v)
    set_child(base, 'FavoriteCivic', civic)
    set_child(base, 'FavoriteReligion', religion)
    # traits: two positive and one negative, each with its developing-leaders twin (iLinePriority 1)
    assert ('TRAIT_' + traits[2]) in NEG, (lid, traits)
    assert ('TRAIT_' + traits[0]) not in NEG and ('TRAIT_' + traits[1]) not in NEG, (lid, traits)
    tl = ['TRAIT_' + x for x in traits] + ['TRAIT_' + x + '1' for x in traits]
    for x in tl:
        assert x in TRAITS, x
    replace_block(base, 'Traits', E('Traits', kids=[E('Trait', kids=[E('TraitType', x), E('bTrait', 1)]) for x in tl]))
    replace_block(base, 'Flavors', E('Flavors', kids=[E('Flavor', kids=[E('FlavorType', 'FLAVOR_' + f), E('iFlavor', v)]) for f, v in flavors]))
    if music:
        m = LEADERS['LEADER_' + music]
        for blk in ('DiplomacyIntroMusicPeace', 'DiplomacyMusicPeace', 'DiplomacyIntroMusicWar', 'DiplomacyMusicWar'):
            replace_block(base, blk, plain(child(m, blk)))
    leader_out.append(base)
    texts.append(('TXT_KEY_' + t, name))
    ped = LEADER_PEDIA[lid]
    texts.append(('TXT_KEY_%s_PEDIA' % t, ped))
    report.append('%-16s %-24s words=%d' % (lid, name, words(ped)))

# ------------------------------------------------------------------------------------------------ civilizations
common = None
for tc in CIVS.values():          # the common 15 InitialCivics (identical for every playable live civilization)
    if child(tc, 'bPlayable') is not None and child(tc, 'bPlayable').text.strip() == '1':
        common = [c.text.strip() for c in child(tc, 'InitialCivics')]
        break
civ_out = []
for (key, desc, short, adj, rgb, sec, art, uart, region, snd, coord, cities) in C:
    t = 'CIVILIZATION_HZ_' + key
    e = E('CivilizationInfo', kids=[
        E('Type', t),
        E('Description', 'TXT_KEY_' + t),
        E('ShortDescription', 'TXT_KEY_%s_SHORT' % t),
        E('Adjective', 'TXT_KEY_%s_ADJECTIVE' % t),
        E('Civilopedia', 'TXT_KEY_%s_PEDIA' % t),
        E('DefaultPlayerColor', 'PLAYERCOLOR_HZ_' + key),
        E('ArtDefineTag', 'ART_DEF_CIVILIZATION_HZ_' + key),
        E('ArtStyleType', art),
        E('UnitArtStyleType', uart),
        E('bPlayable', 1),
        E('bAIPlayable', 1),
        E('Cities', kids=[E('City', key_city(key, c)) for c in cities]),
        E('FreeBuildings', kids=[E('BuildingType', b) for b in ('BUILDING_PALACE', 'BUILDING_C_N_' + region, 'BUILDING_C_AC_' + region)]),
        E('InitialCivics', kids=[E('CivicType', c) for c in common]),
        E('Leaders', kids=[E('Leader', kids=[E('LeaderName', 'LEADER_HZ_' + l[0]), E('bLeaderAvailability', 1)]) for l in L if l[2] == key]),
        E('CivilizationSelectionSound', 'AS3D_%s_SELECT' % snd),
        E('CivilizationActionSound', 'AS3D_%s_ORDER' % snd),
    ])
    civ_out.append(e)
    assert len(set(cities)) == len(cities) and len(cities) >= 30, key
    texts += [('TXT_KEY_' + t, desc), ('TXT_KEY_%s_SHORT' % t, short), ('TXT_KEY_%s_ADJECTIVE' % t, adj),
              ('TXT_KEY_%s_PEDIA' % t, CIV_PEDIA[key])]
    texts += [(key_city(key, c), c) for c in cities]
    report.append('%-16s %-24s words=%d cities=%d' % (key, desc, words(CIV_PEDIA[key]), len(cities)))

# ------------------------------------------------------------------------------------------------ write
os.makedirs(OUT_MOD, exist_ok=True)
os.makedirs(OUT_TXT, exist_ok=True)


def write(path, text):
    text.encode('ascii')
    with open(path, 'w', newline='\r\n') as f:
        f.write(text)


SCH = 'x-schema:../../XML/Schema/C2C_CIV4CivilizationsSchema.xml'
s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<!-- Horizons module, batch AP (round 6, Peoples I): nine new leaders. Each one is a copy of a live leader\'s AI personality (named in\n'
s += '     notes_AP.md) with its own traits, favourite civic and religion, flavours, a few personality numbers and the diplomacy music of a kindred leader -->\n'
s += '<Civ4LeaderHeadInfos xmlns="%s">\n\t<LeaderHeadInfos>\n' % SCH
for e in leader_out:
    s += serialize(e, 2)
s += '\t</LeaderHeadInfos>\n</Civ4LeaderHeadInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_AP_CIV4LeaderHeadInfos.xml'), s)

s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<!-- Horizons module, batch AP (round 6, Peoples I): eight new civilizations (full entries in the shape of batch LD; no merge entries) -->\n'
s += '<Civ4CivilizationInfos xmlns="%s">\n\t<CivilizationInfos>\n' % SCH
for e in civ_out:
    s += serialize(e, 2)
s += '\t</CivilizationInfos>\n</Civ4CivilizationInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_AP_CIV4CivilizationInfos.xml'), s)

ART = '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'
s = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Horizons module, batch AP: leader pictures (352x452 DXT1) and buttons (64x64), painted by the art step -->\n' + ART
s += '\t<LeaderheadArtInfos>\n'
for l in L:
    i = 'hz_' + l[0].lower()
    s += serialize(E('LeaderheadArtInfo', kids=[E('Type', 'ART_DEF_LEADER_HZ_' + l[0]),
                                              E('Button', 'art/LeaderHeads/Horizons/%s_btn.dds' % i),
                                              E('NIF', 'art/LeaderHeads/Horizons/%s.dds' % i),
                                              E('KFM'), E('NoShaderNIF'), E('BackgroundKFM')]), 2)
s += '\t</LeaderheadArtInfos>\n</Civ4ArtDefines>\n'
write(os.path.join(OUT_MOD, 'Horizons_AP_CIV4ArtDefines_Leaderhead.xml'), s)

s = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Horizons module, batch AP: civilization flags (128x128 DXT3 white emblem on transparent) and buttons (64x64 DXT3) -->\n' + ART
s += '\t<CivilizationArtInfos>\n'
for c in C:
    i = 'hz_' + c[0].lower()
    s += serialize(E('CivilizationArtInfo', kids=[E('Type', 'ART_DEF_CIVILIZATION_HZ_' + c[0]),
                                                E('Button', 'art/Interface/TeamColor/Horizons/%s_btn.dds' % i),
                                                E('Path', 'art/Interface/TeamColor/Horizons/%s_flag.dds' % i),
                                                E('bWhiteFlag', 0)]), 2)
s += '\t</CivilizationArtInfos>\n</Civ4ArtDefines>\n'
write(os.path.join(OUT_MOD, 'Horizons_AP_CIV4ArtDefines_Civilization.xml'), s)

ISCH = 'x-schema:../../XML/Schema/C2C_CIV4InterfaceSchema.xml'
s = '<?xml version="1.0"?>\n<!-- Horizons module, batch AP: one new primary colour per new civilization (appended; the core list order is untouched) -->\n'
s += '<Civ4ColorVals xmlns="%s">\n\t<ColorVals>\n' % ISCH
for c in C:
    r, g, b = c[4]
    s += serialize(E('ColorVal', kids=[E('Type', 'COLOR_HZ_' + c[0]), E('fRed', '%.2f' % r), E('fGreen', '%.2f' % g),
                                       E('fBlue', '%.2f' % b), E('fAlpha', '1')]), 2)
s += '\t</ColorVals>\n</Civ4ColorVals>\n'
write(os.path.join(OUT_MOD, 'Horizons_AP_CIV4ColorVals.xml'), s)

s = '<?xml version="1.0"?>\n<!-- Horizons module, batch AP: player colours of the eight new civilizations -->\n'
s += '<Civ4PlayerColorInfos xmlns="%s">\n\t<PlayerColorInfos>\n' % ISCH
for c in C:
    s += serialize(E('PlayerColorInfo', kids=[E('Type', 'PLAYERCOLOR_HZ_' + c[0]), E('ColorTypePrimary', 'COLOR_HZ_' + c[0]),
                                              E('ColorTypeSecondary', c[5]), E('TextColorType', 'COLOR_HZ_' + c[0])]), 2)
s += '\t</PlayerColorInfos>\n</Civ4PlayerColorInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_AP_CIV4PlayerColorInfos.xml'), s)

s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n'
for k, v in texts:
    assert '%' not in v and '<' not in v and '>' not in v and '&' not in v, k
    s += '\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (k, v)
s += '</Civ4GameText>\n'
write(os.path.join(OUT_TXT, 'Horizons_AP_CIV4GameText.xml'), s)

# core patch rows (applied by the tools): culture-link coordinates of the historical capitals, female leaders
s = ''   # tab-separated rows only: coord <CIVILIZATION Type> <lat> <lon> / female <LEADER Type> (notes_AP.md section 5)
for c in C:
    s += 'coord\tCIVILIZATION_HZ_%s\t%.3f\t%.3f\n' % (c[0], c[10][0], c[10][1])
for l in L:
    if l[3]:
        s += 'female\tLEADER_HZ_%s\n' % l[0]
write(os.path.join(AP, 'core_patch_AP.tsv'), s)

# art requests
s = 'id\tkind\tsubject\tbrief\n'
for l in L:
    sub, brief = PORTRAIT[l[0]]
    s += 'hz_%s\tportrait\t%s\t%s\n' % (l[0].lower(), sub, brief)
for c in C:
    sub, brief = FLAG[c[0]]
    s += 'hz_%s\tflag\t%s\t%s\n' % (c[0].lower(), sub, brief)
assert '\t\t' not in s
write(os.path.join(AP, 'art_AP.tsv'), s)

print('\n'.join(report))
print('text keys: %d' % len(texts))
