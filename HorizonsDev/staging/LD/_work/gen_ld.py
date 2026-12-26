# -*- coding: utf-8 -*-
"""Generator for Horizons batch LD (leaders and civilizations).

Every new leader is a deep copy of a live LeaderHeadInfo (its AI personality), with the identity, traits, favourite
civic / religion, flavours, a handful of personality numbers and (optionally) the diplomacy music blocks of a second
live leader replaced. New civilizations copy the structure of live ones. Existing civilizations get their new leader
through a module merge entry (Type + InitialCivics copied verbatim from the core + Leaders); see notes_LD.md.

    python gen_ld.py
"""
import copy, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
LD = os.path.dirname(HERE)
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
CIVDIR = os.path.join(MOD, 'Assets', 'XML', 'Civilizations')
OUT_MOD = os.path.join(LD, 'Modules', 'Horizons')
OUT_TXT = os.path.join(LD, 'XML', 'GameText', 'Modules', 'Horizons')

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
# id, name, civ (existing CIVILIZATION_ or new HZ key), clone personality, music from, traits (pos, pos, neg),
# favourite civic, favourite religion, flavours, personality overrides
L = [
    ('SUNDIATA', 'Sundiata Keita', 'CIVILIZATION_MALI', 'HANNIBAL', 'MANSA_MUSA',
     ('CHARISMATIC', 'ORGANIZED', 'POPULIST'), 'CIVIC_CONFEDERACY', 'RELIGION_ISLAM',
     [('MILITARY', 5), ('GOLD', 2)],
     {'iMaxWarRand': 150, 'iBasePeaceWeight': 4, 'iWonderConstructRand': 20, 'iCultureVictoryWeight': 30, 'iSpaceVictoryWeight': 25}),
    ('UR_NAMMU', 'Ur-Nammu', 'CIVILIZATION_SUMERIA', 'HAMMURABI', 'GILGAMESH',
     ('ORGANIZED', 'INDUSTRIOUS', 'MEGALOMANIAC'), 'CIVIC_MAGISTRATES', 'RELIGION_MESOPOTAMISM',
     [('PRODUCTION', 5), ('CULTURE', 2)],
     {'iWonderConstructRand': 50, 'iDominationVictoryWeight': 15}),
    ('PUDUHEPA', 'Puduhepa', 'CIVILIZATION_HITTITES', 'HATSHEPSUT', 'SUPPI',
     ('SPIRITUAL', 'POLITICIAN', 'IDEALISTIC'), 'CIVIC_DIVINE_CULT', 'RELIGION_MESOPOTAMISM',
     [('RELIGION', 5), ('CULTURE', 2)],
     {'iMaxWarRand': 300, 'iDiplomacyVictoryWeight': 45, 'iCultureVictoryWeight': 45}),
    ('GUSTAVUS_ADOLPHUS', 'Gustavus Adolphus', 'CIVILIZATION_SCANDINAVIA', 'FREDERICK', 'RAGNAR',
     ('AGGRESSIVE', 'PROGRESSIST', 'FANATICAL'), 'CIVIC_CONSCRIPTION', 'RELIGION_CHRISTIANITY',
     [('MILITARY', 5), ('PRODUCTION', 2)],
     {'iMaxWarRand': 100, 'iLimitedWarRand': 100, 'iBuildUnitProb': 35, 'iConquestVictoryWeight': 35, 'iSpaceVictoryWeight': 30}),
    ('AKBAR', 'Akbar', 'CIVILIZATION_INDIA', 'SULEIMAN', 'ASOKA',
     ('IMPERIALIST', 'CREATIVE', 'ANTI_CLERICAL'), 'CIVIC_FREE_CHURCH', 'NONE',
     [('CULTURE', 5), ('MILITARY', 2)],
     {'iMaxWarRand': 150, 'iRazeCityProb': 0, 'iWonderConstructRand': 40}),
    ('ABBAS', 'Abbas the Great', 'CIVILIZATION_PERSIA', 'DARIUS', None,
     ('FINANCIAL', 'INDUSTRIOUS', 'TEMPERAMENTAL'), 'CIVIC_MERCANTILISM', 'RELIGION_ISLAM',
     [('GOLD', 5), ('PRODUCTION', 2), ('ESPIONAGE', 1)],
     {'iMaxWarRand': 150, 'iLimitedWarRand': 120}),
    ('LADY_SIX_SKY', 'Lady Six Sky', 'CIVILIZATION_MAYA', 'SMOKE_JAGUAR', None,
     ('AGGRESSIVE', 'SPIRITUAL', 'MEGALOMANIAC'), 'CIVIC_CITY_STATES', 'RELIGION_NAGHUALISM',
     [('MILITARY', 5), ('RELIGION', 2)],
     {'iWonderConstructRand': 30}),
    ('ISABEL', 'Princess Isabel', 'CIVILIZATION_BRAZIL', 'LINCOLN', 'PEDRO_II',
     ('HUMANITARIAN', 'PROGRESSIST', 'IDEALISTIC'), 'CIVIC_EGALITARIAN', 'RELIGION_CHRISTIANITY',
     [('GROWTH', 5), ('CULTURE', 2)],
     {'iMaxWarRand': 400, 'iBuildUnitProb': 25}),
    ('TOMYRIS', 'Tomyris', 'SCYTHIA', 'BOUDICA', 'GENGHIS_KHAN',
     ('NOMAD', 'PROTECTIVE', 'TEMPERAMENTAL'), 'CIVIC_MATRIARCHY', 'RELIGION_TENGRIISM',
     [('MILITARY', 5), ('GROWTH', 2)],
     {'iMaxWarRand': 100, 'iLimitedWarRand': 100, 'iBasePeaceWeight': 3}),
    ('SONGTSEN_GAMPO', 'Songtsen Gampo', 'TIBET', 'CHARLEMAGNE', 'KUBLAI_KHAN',
     ('PHILOSOPHICAL', 'IMPERIALIST', 'ISOLATIONIST'), 'CIVIC_WRITTEN_TRADITION', 'RELIGION_BUDDHISM',
     [('SCIENCE', 5), ('RELIGION', 2)],
     {'iWonderConstructRand': 30, 'iCultureVictoryWeight': 50}),
    ('CASIMIR', 'Casimir the Great', 'POLAND', 'PERICLES', 'CATHERINE',
     ('INDUSTRIOUS', 'PHILOSOPHICAL', 'EXCESSIVE'), 'CIVIC_PUBLIC_WORKS', 'RELIGION_CHRISTIANITY',
     [('PRODUCTION', 5), ('SCIENCE', 2)],
     {'iMaxWarRand': 300, 'iBuildUnitProb': 27, 'iWonderConstructRand': 50}),
    ('EWUARE', 'Ewuare', 'BENIN', 'ZARA_YAQOB', 'MANSA_MUSA',
     ('CREATIVE', 'PROTECTIVE', 'REVOLUTIONARY'), 'CIVIC_GUILDS', 'RELIGION_YORUBA',
     [('CULTURE', 5), ('PRODUCTION', 2)],
     {'iMaxWarRand': 150, 'iWonderConstructRand': 35}),
]

# key, description, short, adjective, colour (rgb), secondary colour, template civ, art style, unit art style,
# culture region, sounds, cities
C = [
    ('SCYTHIA', 'Scythian Kingdom', 'Scythia', 'Scythian', (0.80, 0.58, 0.16), 'COLOR_PLAYER_MIDDLE_CYAN', 'MONGOL',
     'ARTSTYLE_MONGOLIA', 'UNIT_ARTSTYLE_MONGOL', 'MIDDLE_EASTERN', 'MONGOL',
     ['Neapolis', 'Gelonus', 'Kamenskoe', 'Gerrhos', 'Elizavetovskoe', 'Nemirov', 'Motronino', 'Trakhtemirov',
      'Zhabotin', 'Pastyrske', 'Lyubotyn', 'Kerkinitis', 'Kalos Limen', 'Ust-Alma', 'Bulganak', 'Kermen-Kyr',
      'Kelermes', 'Kostromskaya', 'Chertomlyk', 'Solokha', 'Kul-Oba', 'Tovsta Mohyla', 'Arzhan', 'Pazyryk',
      'Chilikty', 'Issyk', 'Besshatyr', 'Tagisken', 'Uygarak', 'Chirik-Rabat', 'Babish-Mulla']),
    ('TIBET', 'Tibetan Empire', 'Tibet', 'Tibetan', (0.95, 0.55, 0.08), 'COLOR_PLAYER_MAROON', 'CHINA',
     'ARTSTYLE_ASIA', 'UNIT_ARTSTYLE_ASIAN', 'ASIAN', 'CHINA',
     ['Lhasa', 'Yarlung', 'Chongye', 'Tsetang', 'Taktse', 'Samye', 'Gyantse', 'Shigatse', 'Sakya', 'Lhatse',
      'Tingri', 'Nyalam', 'Kyirong', 'Purang', 'Tsaparang', 'Tholing', 'Gartok', 'Rutog', 'Leh', 'Nagqu',
      'Damxung', 'Reting', 'Ralung', 'Phari', 'Yadong', 'Lhodrak', 'Tsona', 'Nyingchi', 'Chamdo', 'Derge',
      'Litang', 'Batang', 'Jyekundo', 'Gyalthang']),
    ('POLAND', 'Kingdom of Poland', 'Poland', 'Polish', (0.80, 0.08, 0.24), 'COLOR_PLAYER_WHITE', 'RUSSIA',
     'ARTSTYLE_EUROPE', 'UNIT_ARTSTYLE_RUSSIA', 'EUROPEAN', 'RUSSIA',
     ['Krakow', 'Gniezno', 'Poznan', 'Plock', 'Sandomierz', 'Wroclaw', 'Kalisz', 'Lublin', 'Warszawa', 'Gdansk',
      'Torun', 'Wislica', 'Leczyca', 'Sieradz', 'Kazimierz', 'Lwow', 'Przemysl', 'Tarnow', 'Nowy Sacz', 'Bochnia',
      'Wieliczka', 'Czestochowa', 'Lodz', 'Kielce', 'Radom', 'Opole', 'Bydgoszcz', 'Szczecin', 'Elblag', 'Malbork',
      'Zamosc', 'Rzeszow', 'Bialystok', 'Olsztyn', 'Kolobrzeg', 'Piotrkow']),
    ('BENIN', 'Kingdom of Benin', 'Benin', 'Benin', (0.85, 0.33, 0.25), 'COLOR_GOLDENROD_1', 'MALI',
     'ARTSTYLE_AFRICA', 'UNIT_ARTSTYLE_MALI', 'AFRICAN', 'MALI',
     ['Edo', 'Udo', 'Ughoton', 'Uromi', 'Ekpoma', 'Irrua', 'Ubiaja', 'Ewohimi', 'Igueben', 'Ewu', 'Opoji', 'Afuze',
      'Auchi', 'Agenebode', 'Fugar', 'Igarra', 'Ososo', 'Sabongida-Ora', 'Agbor', 'Owa', 'Issele-Uku',
      'Ogwashi-Uku', 'Eko', 'Ologbo', 'Abudu', 'Ehor', 'Iguobazuwa', 'Usen', 'Uzebba', 'Owo', 'Akure', 'Onitsha']),
]

sys.path.insert(0, HERE)
from texts_ld import LEADER_PEDIA, CIV_PEDIA  # noqa: E402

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

# ------------------------------------------------------------------------------------------------ leaders
leader_out = []
for (lid, name, civ, src, music, traits, civic, religion, flavors, over) in L:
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
    report.append('%-20s %-24s words=%d' % (lid, name, words(ped)))

# ------------------------------------------------------------------------------------------------ civilizations
COMMON_CIVICS = None
civ_out = []
for (key, desc, short, adj, rgb, sec, tmpl, art, uart, region, snd, cities) in C:
    tc = CIVS['CIVILIZATION_' + tmpl]
    ic = [c.text.strip() for c in child(tc, 'InitialCivics')]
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
        E('InitialCivics', kids=[E('CivicType', c) for c in ic]),
        E('Leaders', kids=[E('Leader', kids=[E('LeaderName', 'LEADER_HZ_' + l[0]), E('bLeaderAvailability', 1)]) for l in L if l[2] == key]),
        E('CivilizationSelectionSound', 'AS3D_%s_SELECT' % snd),
        E('CivilizationActionSound', 'AS3D_%s_ORDER' % snd),
    ])
    civ_out.append(e)
    assert len(set(cities)) == len(cities) and len(cities) >= 30, key
    texts += [('TXT_KEY_' + t, desc), ('TXT_KEY_%s_SHORT' % t, short), ('TXT_KEY_%s_ADJECTIVE' % t, adj),
              ('TXT_KEY_%s_PEDIA' % t, CIV_PEDIA[key])]
    texts += [(key_city(key, c), c) for c in cities]
    report.append('%-20s %-24s words=%d cities=%d' % (key, desc, words(CIV_PEDIA[key]), len(cities)))

# merge entries for existing civilizations: Type + InitialCivics (verbatim from the core; see notes) + the new Leaders
patch_out = []
for civ in sorted(set(l[2] for l in L if l[2].startswith('CIVILIZATION_'))):
    core = CIVS[civ]
    ic = [c.text.strip() for c in child(core, 'InitialCivics')]
    have = [child(x, 'LeaderName').text.strip() for x in child(core, 'Leaders')]
    new = ['LEADER_HZ_' + l[0] for l in L if l[2] == civ]
    assert not set(new) & set(have)
    patch_out.append(E('CivilizationInfo', kids=[
        E('Type', civ),
        E('InitialCivics', kids=[E('CivicType', c) for c in ic]),
        E('Leaders', kids=[E('Leader', kids=[E('LeaderName', x), E('bLeaderAvailability', 1)]) for x in new]),
    ]))

# ------------------------------------------------------------------------------------------------ write
os.makedirs(OUT_MOD, exist_ok=True)
os.makedirs(OUT_TXT, exist_ok=True)


def write(path, text):
    text.encode('ascii')
    with open(path, 'w', newline='\r\n') as f:
        f.write(text)


SCH = 'x-schema:../../XML/Schema/C2C_CIV4CivilizationsSchema.xml'
s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<!-- Horizons module, batch LD: twelve new leaders. Each one is a copy of a live leader\'s AI personality (named in notes_LD.md)\n'
s += '     with its own traits, favourite civic and religion, flavours, a few personality numbers and the diplomacy music of a kindred leader -->\n'
s += '<Civ4LeaderHeadInfos xmlns="%s">\n\t<LeaderHeadInfos>\n' % SCH
for e in leader_out:
    s += serialize(e, 2)
s += '\t</LeaderHeadInfos>\n</Civ4LeaderHeadInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_LD_CIV4LeaderHeadInfos.xml'), s)

s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<!-- Horizons module, batch LD: four new civilizations, then MERGE entries that add one new leader to eight existing civilizations.\n'
s += '     A merge entry repeats only the Type, the core InitialCivics list (verbatim - required, see notes_LD.md) and the added Leaders;\n'
s += '     CvCivilizationInfo::copyNonDefaults keeps every other field and ORs the leader lists together. -->\n'
s += '<Civ4CivilizationInfos xmlns="%s">\n\t<CivilizationInfos>\n' % SCH
for e in civ_out + patch_out:
    s += serialize(e, 2)
s += '\t</CivilizationInfos>\n</Civ4CivilizationInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_LD_CIV4CivilizationInfos.xml'), s)

ART = '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'
s = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Horizons module, batch LD: leader pictures (352x452 DXT1) and buttons (64x64), painted by the art step -->\n' + ART
s += '\t<LeaderheadArtInfos>\n'
for l in L:
    i = 'hz_' + l[0].lower()
    s += serialize(E('LeaderheadArtInfo', kids=[E('Type', 'ART_DEF_LEADER_HZ_' + l[0]),
                                              E('Button', 'art/LeaderHeads/Horizons/%s_btn.dds' % i),
                                              E('NIF', 'art/LeaderHeads/Horizons/%s.dds' % i),
                                              E('KFM'), E('NoShaderNIF'), E('BackgroundKFM')]), 2)
s += '\t</LeaderheadArtInfos>\n</Civ4ArtDefines>\n'
write(os.path.join(OUT_MOD, 'Horizons_LD_CIV4ArtDefines_Leaderhead.xml'), s)

s = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Horizons module, batch LD: civilization flags (128x128 DXT3 white emblem on transparent) and buttons (64x64 DXT3) -->\n' + ART
s += '\t<CivilizationArtInfos>\n'
for c in C:
    i = 'hz_' + c[0].lower()
    s += serialize(E('CivilizationArtInfo', kids=[E('Type', 'ART_DEF_CIVILIZATION_HZ_' + c[0]),
                                                E('Button', 'art/Interface/TeamColor/Horizons/%s_btn.dds' % i),
                                                E('Path', 'art/Interface/TeamColor/Horizons/%s_flag.dds' % i),
                                                E('bWhiteFlag', 0)]), 2)
s += '\t</CivilizationArtInfos>\n</Civ4ArtDefines>\n'
write(os.path.join(OUT_MOD, 'Horizons_LD_CIV4ArtDefines_Civilization.xml'), s)

ISCH = 'x-schema:../../XML/Schema/C2C_CIV4InterfaceSchema.xml'
s = '<?xml version="1.0"?>\n<!-- Horizons module, batch LD: one new primary colour per new civilization (appended; the core list order is untouched) -->\n'
s += '<Civ4ColorVals xmlns="%s">\n\t<ColorVals>\n' % ISCH
for c in C:
    r, g, b = c[4]
    s += serialize(E('ColorVal', kids=[E('Type', 'COLOR_HZ_' + c[0]), E('fRed', '%.2f' % r), E('fGreen', '%.2f' % g),
                                       E('fBlue', '%.2f' % b), E('fAlpha', '1')]), 2)
s += '\t</ColorVals>\n</Civ4ColorVals>\n'
write(os.path.join(OUT_MOD, 'Horizons_LD_CIV4ColorVals.xml'), s)

s = '<?xml version="1.0"?>\n<!-- Horizons module, batch LD: player colours of the four new civilizations -->\n'
s += '<Civ4PlayerColorInfos xmlns="%s">\n\t<PlayerColorInfos>\n' % ISCH
for c in C:
    s += serialize(E('PlayerColorInfo', kids=[E('Type', 'PLAYERCOLOR_HZ_' + c[0]), E('ColorTypePrimary', 'COLOR_HZ_' + c[0]),
                                              E('ColorTypeSecondary', c[5]), E('TextColorType', 'COLOR_HZ_' + c[0])]), 2)
s += '\t</PlayerColorInfos>\n</Civ4PlayerColorInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_LD_CIV4PlayerColorInfos.xml'), s)

s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n'
for k, v in texts:
    assert '%' not in v and '<' not in v and '>' not in v and '&' not in v, k
    s += '\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (k, v)
s += '</Civ4GameText>\n'
write(os.path.join(OUT_TXT, 'Horizons_LD_CIV4GameText.xml'), s)

print('\n'.join(report))
print('text keys: %d' % len(texts))
