# -*- coding: utf-8 -*-
"""Generator for Horizons batch AQ (Peoples II: eight new civilizations, eight leaders).

Adapted from batch LD (staging\\LD\\_work\\gen_ld.py). Every new leader is a deep copy of a live LeaderHeadInfo (its AI
personality) with identity, traits, favourite civic / religion, flavours, a few personality numbers and the
diplomacy music blocks of a second live leader replaced. Civilizations are full new entries (no merge entries this
round). ONE table below holds every name, number and text reference; texts are in texts_aq.py.

    python gen_aq.py
"""
import copy, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AQ = os.path.dirname(HERE)
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
CIVDIR = os.path.join(MOD, 'Assets', 'XML', 'Civilizations')
OUT_MOD = os.path.join(AQ, 'Modules', 'Horizons')
OUT_TXT = os.path.join(AQ, 'XML', 'GameText', 'Modules', 'Horizons')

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
# id, display name, civ key, personality cloned from, music from, traits (pos, pos, neg), favourite civic,
# favourite religion, flavours, personality overrides (field: value)
L = [
    ('TAMAR', 'Tamar', 'GEORGIA', 'CATHERINE', 'JUSTINIAN',
     ('CREATIVE', 'IMPERIALIST', 'IDEALISTIC'), 'CIVIC_MONARCHY', 'RELIGION_CHRISTIANITY',
     [('CULTURE', 5), ('RELIGION', 2), ('MILITARY', 1)],
     {'iMaxWarRand': 150, 'iLimitedWarRand': 100, 'iBasePeaceWeight': 5, 'iWonderConstructRand': 40,
      'iCultureVictoryWeight': 40,
      # review B: Catherine's rare refusal thresholds back to the live mode
      'DeclareWarThemRefuseAttitudeThreshold': 'ATTITUDE_PLEASED', 'AdoptCivicRefuseAttitudeThreshold': 'ATTITUDE_CAUTIOUS',
      'VassalRefuseAttitudeThreshold': 'ATTITUDE_PLEASED'}),
    ('MATTHIAS', 'Matthias Corvinus', 'HUNGARY', 'CHARLES_V', 'CHARLEMAGNE',
     ('ORGANIZED', 'PHILOSOPHICAL', 'EXCESSIVE'), 'CIVIC_MERCENARIES', 'RELIGION_CHRISTIANITY',
     [('MILITARY', 5), ('SCIENCE', 2), ('CULTURE', 2)],
     {'iMaxWarRand': 120, 'iLimitedWarRand': 80, 'iWonderConstructRand': 35, 'iBuildUnitProb': 35}),
    ('DANDOLO', 'Enrico Dandolo', 'VENICE', 'WILLEM_VAN_ORANJE', 'JULIUS_CAESAR',
     ('SEAFARING', 'POLITICIAN', 'FOREIGN'), 'CIVIC_REPUBLIC', 'RELIGION_CHRISTIANITY',
     [('GOLD', 5), ('MILITARY', 2), ('ESPIONAGE', 1)],
     {'iLimitedWarRand': 80, 'iWonderConstructRand': 30,
      # review B: Willem's "embargo for anyone" threshold back to the live mode
      'StopTradingThemRefuseAttitudeThreshold': 'ATTITUDE_CAUTIOUS'}),
    ('ATTILA', 'Attila', 'HUNS', 'GENGHIS_KHAN', 'KUBLAI_KHAN',
     ('NOMAD', 'AGGRESSIVE', 'MEGALOMANIAC'), 'CIVIC_VASSALAGE', 'RELIGION_TENGRIISM',
     [('MILITARY', 8), ('GOLD', 2)],
     {'iRazeCityProb': 50}),
    ('LAUTARO', 'Lautaro', 'MAPUCHE', 'CUNHAMBEBE', 'PACHACUTI',
     ('AGGRESSIVE', 'PROGRESSIST', 'TEMPERAMENTAL'), 'CIVIC_CHIEFDOM', 'RELIGION_SHAMANISM',
     [('MILITARY', 5), ('GROWTH', 2)],
     {'iMaxWarRand': 100, 'iBuildUnitProb': 35, 'iRazeCityProb': 20, 'iWonderConstructRand': 10,
      'iTechTradeKnownPercent': 40,
      # review B: Cunhambebe's refusals (never trades maps, never a permanent alliance ...) back to the live mode -
      # Lautaro built coalitions among the Mapuche
      'TechRefuseAttitudeThreshold': 'ATTITUDE_ANNOYED', 'StrategicBonusRefuseAttitudeThreshold': 'ATTITUDE_CAUTIOUS',
      'HappinessBonusRefuseAttitudeThreshold': 'ATTITUDE_FURIOUS', 'HealthBonusRefuseAttitudeThreshold': 'ATTITUDE_FURIOUS',
      'MapRefuseAttitudeThreshold': 'ATTITUDE_ANNOYED', 'StopTradingThemRefuseAttitudeThreshold': 'ATTITUDE_CAUTIOUS',
      'OpenBordersRefuseAttitudeThreshold': 'ATTITUDE_ANNOYED', 'PermanentAllianceRefuseAttitudeThreshold': 'ATTITUDE_PLEASED'}),
    ('TECUMSEH', 'Tecumseh', 'SHAWNEE', 'SITTING_BULL', 'LOGAN',
     ('CHARISMATIC', 'POLITICIAN', 'IDEALISTIC'), 'CIVIC_CONFEDERACY', 'RELIGION_SHAMANISM',
     [('MILITARY', 5), ('CULTURE', 2), ('RELIGION', 1)],
     {'iRazeCityProb': 10, 'iBasePeaceWeight': 6,
      # review B: Sitting Bull's live-maximum peace delay and war-talk refusal brought towards the median - Tecumseh
      # fought long but also negotiated; he would not become anyone's vassal
      'iMakePeaceRand': 50, 'iRefuseToTalkWarThreshold': 8, 'iVassalPowerModifier': 0,
      'MapRefuseAttitudeThreshold': 'ATTITUDE_ANNOYED'}),
    ('TOUSSAINT', 'Toussaint Louverture', 'HAITI', 'WASHINGTON', 'SELASSIE',
     ('ORGANIZED', 'CHARISMATIC', 'REVOLUTIONARY'), 'CIVIC_EGALITARIAN', 'RELIGION_CHRISTIANITY',
     [('MILITARY', 5), ('PRODUCTION', 2), ('GROWTH', 1)],
     {'iBuildUnitProb': 32,
      # review B: Washington's unique 100 (always plans a sneak attack after a rebuked demand) to the live median
      'iDemandRebukedSneakProb': 40}),
    ('BOLIVAR', 'Bolivar', 'GRAN_COLOMBIA', 'NAPOLEON', 'ISABELLA',
     ('CHARISMATIC', 'IMPERIALIST', 'REVOLUTIONARY'), 'CIVIC_REPUBLIC', 'NONE',
     [('MILITARY', 5), ('CULTURE', 2)],
     {'iMaxWarRand': 150, 'iLimitedWarRand': 80, 'iBuildUnitProb': 35}),
]

# key, description, short, adjective, primary colour (rgb), secondary colour (existing ColorVal), art style,
# unit art style, culture regions (C_N_ + C_AC_ pairs), sounds, cities (capital first)
C = [
    ('GEORGIA', 'Kingdom of Georgia', 'Georgia', 'Georgian', (0.60, 0.30, 0.35), 'COLOR_PLAYER_WHITE',
     'ARTSTYLE_GRECO_ROMAN', 'UNIT_ARTSTYLE_BYZANTIUM', ['MIDDLE_EASTERN'], 'BYZANTIUM',
     ['Tbilisi', 'Kutaisi', 'Mtskheta', 'Gori', 'Akhaltsikhe', 'Telavi', 'Ujarma', 'Batumi', 'Tskhumi', 'Poti',
      'Rustavi', 'Dmanisi', 'Samshvilde', 'Vardzia', 'Uplistsikhe', 'Artanuji', 'Zugdidi', 'Nokalakevi', 'Vani',
      'Bichvinta', 'Anakopia', 'Akhalkalaki', 'Tmogvi', 'Khertvisi', 'Ananuri', 'Dusheti', 'Mestia', 'Oni',
      'Surami', 'Gremi', 'Bodbe', 'Kvareli', 'Ateni', 'Gelati', 'Oshki', 'Tsebelda', 'Bolnisi']),
    ('HUNGARY', 'Kingdom of Hungary', 'Hungary', 'Hungarian', (0.36, 0.70, 0.45), 'COLOR_PLAYER_WHITE',
     'ARTSTYLE_EUROPE', 'UNIT_ARTSTYLE_GERMAN', ['EUROPEAN'], 'HOLY_ROMAN',
     ['Buda', 'Szekesfehervar', 'Esztergom', 'Visegrad', 'Pest', 'Pozsony', 'Kassa', 'Kolozsvar', 'Nagyvarad',
      'Pecs', 'Gyor', 'Sopron', 'Eger', 'Szeged', 'Temesvar', 'Debrecen', 'Veszprem', 'Kalocsa', 'Vac', 'Tata',
      'Nagyszombat', 'Kormocbanya', 'Selmecbanya', 'Besztercebanya', 'Brasso', 'Nagyszeben', 'Segesvar',
      'Gyulafehervar', 'Nandorfehervar', 'Komarom', 'Nyitra', 'Bartfa', 'Locse', 'Munkacs', 'Csanad',
      'Sarospatak', 'Miskolc']),
    ('VENICE', 'Republic of Venice', 'Venice', 'Venetian', (0.85, 0.30, 0.45), 'COLOR_GOLDENROD_1',
     'ARTSTYLE_EUROPE', 'UNIT_ARTSTYLE_SPANISH', ['EUROPEAN'], 'ROME',
     ['Venice', 'Padova', 'Candia', 'Zara', 'Treviso', 'Vicenza', 'Brescia', 'Bergamo', 'Corfu', 'Negroponte',
      'Famagusta', 'Nicosia', 'Spalato', 'Chioggia', 'Modon', 'Coron', 'Udine', 'Cattaro', 'Sebenico', 'Trau',
      'Capodistria', 'Pola', 'Parenzo', 'Canea', 'Retimo', 'Zante', 'Cefalonia', 'Durazzo', 'Rovigo', 'Belluno',
      'Crema', 'Torcello', 'Murano', 'Grado', 'Cerigo']),
    ('HUNS', 'Hunnic Empire', 'Huns', 'Hunnic', (0.65, 0.60, 0.40), 'COLOR_PLAYER_BLACK',
     'ARTSTYLE_MONGOLIA', 'UNIT_ARTSTYLE_MONGOL', ['EUROPEAN'], 'MONGOL',
     ['Nagyszeksos', 'Aquincum', 'Sopianae', 'Savaria', 'Scarbantia', 'Mursa', 'Cibalae', 'Bassianae', 'Gorsium',
      'Intercisa', 'Brigetio', 'Arrabona', 'Lugio', 'Matrica', 'Campona', 'Solva', 'Lussonium', 'Annamatia',
      'Vetus Salina', 'Ulcisia Castra', 'Tiszagyenda', 'Tortel', 'Varpalota', 'Hogyesz', 'Gyorkony', 'Bakodpuszta',
      'Balatonlelle', 'Ionesti', 'Concesti', 'Jedrzychowice']),
    ('MAPUCHE', 'Mapuche Nation', 'Mapuche', 'Mapuche', (0.00, 0.45, 0.80), 'COLOR_PLAYER_WHITE',
     'ARTSTYLE_SOUTH_AMERICA', 'UNIT_ARTSTYLE_SOUTH_AMERICA', ['SOUTH_AMERICAN'], 'INCA',
     ['Puren', 'Lumaco', 'Curalaba', 'Tucapel', 'Arauco', 'Angol', 'Temuco', 'Traiguen', 'Collipulli', 'Pucon',
      'Panguipulli', 'Loncoche', 'Tolten', 'Cholchol', 'Carahue', 'Quilin', 'Tapihue', 'Marihuenu', 'Peteroa',
      'Elicura', 'Catiray', 'Millapoa', 'Andalien', 'Penco', 'Nahuelbuta', 'Lleulleu', 'Tirua', 'Boroa',
      'Maquehue', 'Repocura', 'Mariquina', 'Conaripe', 'Malleco']),
    ('SHAWNEE', 'Shawnee Nation', 'Shawnee', 'Shawnee', (0.30, 0.45, 0.30), 'COLOR_PLAYER_PALE_ORANGE',
     'ARTSTYLE_NATIVE_AMERICA', 'UNIT_ARTSTYLE_IROQUOIS', ['NORTH_AMERICAN'], 'NATIVE_AMERICA',
     ['Chillicothe', 'Prophetstown', 'Piqua', 'Wapakoneta', 'Wyoming', 'Mackachack', 'Kispoko Town',
      'Lower Shawnee Town', 'Wakatomika', 'Old Chillicothe', 'Upper Piqua', "Blue Jacket's Town", "Cornstalk's Town",
      'Pigeon Town', 'Eskippakithiki', 'Chalakagay', 'Shawneetown', 'Suwanee', 'Sawanogi', 'Savano Town', 'Pequea',
      "Opessa's Town", 'Pechoquealin', 'Otstonwakin', 'Logstown', 'Sewickley', "Chartier's Town", 'Hog Creek',
      'Lewistown', 'Apple Creek', 'Greenville']),
    ('HAITI', 'Republic of Haiti', 'Haiti', 'Haitian', (0.45, 0.25, 0.75), 'COLOR_PLAYER_RED',
     'ARTSTYLE_IBERIA', 'UNIT_ARTSTYLE_FRANCE', ['NORTH_AMERICAN'], 'FRANCE',
     ['Port-au-Prince', 'Cap-Haitien', 'Gonaives', 'Les Cayes', 'Jacmel', 'Saint-Marc', 'Jeremie', 'Port-de-Paix',
      'Fort-Liberte', 'Leogane', 'Petit-Goave', 'Mirebalais', 'Hinche', 'Ennery', 'Marmelade', 'Dondon', 'Limbe',
      'Plaisance', 'Gros-Morne', 'Ouanaminthe', 'Milot', 'Arcahaie', 'Croix-des-Bouquets', 'Aquin', 'Miragoane',
      'Anse-a-Veau', 'Jean-Rabel', 'Mole-Saint-Nicolas', 'Verrettes', 'Port-Salut', 'Tiburon',
      'Grande-Riviere-du-Nord', 'Trou-du-Nord', 'Limonade', 'Dessalines']),
    ('GRAN_COLOMBIA', 'Gran Colombia', 'Gran Colombia', 'Gran Colombian', (0.88, 0.80, 0.44), 'COLOR_PLAYER_DARK_BLUE',
     'ARTSTYLE_IBERIA', 'UNIT_ARTSTYLE_SOUTH_AMERICA', ['SOUTH_AMERICAN'], 'SPAIN',
     ['Bogota', 'Caracas', 'Quito', 'Panama', 'Cartagena de Indias', 'Guayaquil', 'Maracaibo', 'Popayan', 'Cucuta',
      'Angostura', 'Medellin', 'Cali', 'Pasto', 'Tunja', 'Santa Marta', 'Cumana', 'Barquisimeto', 'Coro',
      'Portobelo', 'Barinas', 'Maturin', 'La Guaira', 'Riohacha', 'Mompox', 'Honda', 'Neiva', 'Socorro', 'Loja',
      'Riobamba', 'Ibarra', 'Latacunga', 'Guanare', 'San Cristobal', 'Puerto Cabello', 'Calabozo', 'Ocana',
      'Merida']),
]

# Culturally Linked Starts coordinates (decimal degrees) of the historical capital or heartland - core_patch_AQ.tsv
COORDS = {
    'GEORGIA': (41.693, 44.801, 'Tbilisi'),
    'HUNGARY': (47.496, 19.039, 'Buda castle hill'),
    'VENICE': (45.434, 12.339, 'Venice, Piazza San Marco'),
    'HUNS': (46.900, 20.400, 'Hungarian plain between the Tisza and the Koros, where Priscus\'s route suggests Attila\'s seat'),
    'MAPUCHE': (-38.739, -72.598, 'Temuco, the centre of the Araucania'),
    'SHAWNEE': (39.333, -82.982, 'Chillicothe, Ohio'),
    'HAITI': (18.594, -72.307, 'Port-au-Prince'),
    'GRAN_COLOMBIA': (4.598, -74.076, 'Bogota, Plaza de Bolivar'),
}
FEMALE = ['TAMAR']

sys.path.insert(0, HERE)
from texts_aq import LEADER_PEDIA, CIV_PEDIA  # noqa: E402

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


def xml_text(v):
    # apostrophes are the only special character the texts use; the GameText files of the pack keep them literal
    assert '%' not in v and '<' not in v and '>' not in v and '&' not in v, v
    return v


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
    report.append('%-14s %-22s words=%d' % (lid, name, words(ped)))

# ------------------------------------------------------------------------------------------------ civilizations
# the 15 InitialCivics every live civilization uses (one per civic option), copied from America as LD copied its templates
COMMON_CIVICS = [x.text.strip() for x in child(CIVS['CIVILIZATION_AMERICA'], 'InitialCivics')]

civ_out = []
for (key, desc, short, adj, rgb, sec, art, uart, regions, snd, cities) in C:
    t = 'CIVILIZATION_HZ_' + key
    fb = ['BUILDING_PALACE']
    for r in regions:
        fb += ['BUILDING_C_N_' + r, 'BUILDING_C_AC_' + r]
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
        E('FreeBuildings', kids=[E('BuildingType', b) for b in fb]),
        E('InitialCivics', kids=[E('CivicType', c) for c in COMMON_CIVICS]),
        E('Leaders', kids=[E('Leader', kids=[E('LeaderName', 'LEADER_HZ_' + l[0]), E('bLeaderAvailability', 1)]) for l in L if l[2] == key]),
        E('CivilizationSelectionSound', 'AS3D_%s_SELECT' % snd),
        E('CivilizationActionSound', 'AS3D_%s_ORDER' % snd),
    ])
    civ_out.append(e)
    keys = [key_city(key, c) for c in cities]
    assert len(set(cities)) == len(cities) and len(set(keys)) == len(keys) and len(cities) >= 30, key
    texts += [('TXT_KEY_' + t, desc), ('TXT_KEY_%s_SHORT' % t, short), ('TXT_KEY_%s_ADJECTIVE' % t, adj),
              ('TXT_KEY_%s_PEDIA' % t, CIV_PEDIA[key])]
    texts += [(key_city(key, c), c) for c in cities]
    report.append('%-14s %-22s words=%d cities=%d' % (key, desc, words(CIV_PEDIA[key]), len(cities)))

# ------------------------------------------------------------------------------------------------ write
os.makedirs(OUT_MOD, exist_ok=True)
os.makedirs(OUT_TXT, exist_ok=True)


def write(path, text):
    text.encode('ascii')
    with open(path, 'w', newline='\r\n') as f:
        f.write(text)


SCH = 'x-schema:../../XML/Schema/C2C_CIV4CivilizationsSchema.xml'
s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<!-- Horizons module, batch AQ (round 6 "Atlas", Peoples II): eight new leaders. Each one is a copy of a live leader\'s AI personality\n'
s += '     (named in notes_AQ.md) with its own traits, favourite civic and religion, flavours, a few personality numbers and the diplomacy music of a kindred leader -->\n'
s += '<Civ4LeaderHeadInfos xmlns="%s">\n\t<LeaderHeadInfos>\n' % SCH
for e in leader_out:
    s += serialize(e, 2)
s += '\t</LeaderHeadInfos>\n</Civ4LeaderHeadInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_AQ_CIV4LeaderHeadInfos.xml'), s)

s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<!-- Horizons module, batch AQ (round 6 "Atlas", Peoples II): eight new civilizations, full entries (no merge entries).\n'
s += '     FreeBuildings = Palace + the Cultures-module region buildings (C_N_ + C_AC_) that let each people build its own culture -->\n'
s += '<Civ4CivilizationInfos xmlns="%s">\n\t<CivilizationInfos>\n' % SCH
for e in civ_out:
    s += serialize(e, 2)
s += '\t</CivilizationInfos>\n</Civ4CivilizationInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_AQ_CIV4CivilizationInfos.xml'), s)

ART = '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'
s = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Horizons module, batch AQ: leader pictures (352x452 DXT1) and buttons (64x64), painted by the art step -->\n' + ART
s += '\t<LeaderheadArtInfos>\n'
for l in L:
    i = 'hz_' + l[0].lower()
    s += serialize(E('LeaderheadArtInfo', kids=[E('Type', 'ART_DEF_LEADER_HZ_' + l[0]),
                                              E('Button', 'art/LeaderHeads/Horizons/%s_btn.dds' % i),
                                              E('NIF', 'art/LeaderHeads/Horizons/%s.dds' % i),
                                              E('KFM'), E('NoShaderNIF'), E('BackgroundKFM')]), 2)
s += '\t</LeaderheadArtInfos>\n</Civ4ArtDefines>\n'
write(os.path.join(OUT_MOD, 'Horizons_AQ_CIV4ArtDefines_Leaderhead.xml'), s)

s = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Horizons module, batch AQ: civilization flags (128x128 DXT3 white emblem on transparent) and buttons (64x64 DXT3) -->\n' + ART
s += '\t<CivilizationArtInfos>\n'
for c in C:
    i = 'hz_' + c[0].lower()
    s += serialize(E('CivilizationArtInfo', kids=[E('Type', 'ART_DEF_CIVILIZATION_HZ_' + c[0]),
                                                E('Button', 'art/Interface/TeamColor/Horizons/%s_btn.dds' % i),
                                                E('Path', 'art/Interface/TeamColor/Horizons/%s_flag.dds' % i),
                                                E('bWhiteFlag', 0)]), 2)
s += '\t</CivilizationArtInfos>\n</Civ4ArtDefines>\n'
write(os.path.join(OUT_MOD, 'Horizons_AQ_CIV4ArtDefines_Civilization.xml'), s)

ISCH = 'x-schema:../../XML/Schema/C2C_CIV4InterfaceSchema.xml'
s = '<?xml version="1.0"?>\n<!-- Horizons module, batch AQ: one new primary colour per new civilization (appended; the core list order is untouched) -->\n'
s += '<Civ4ColorVals xmlns="%s">\n\t<ColorVals>\n' % ISCH
for c in C:
    r, g, b = c[4]
    s += serialize(E('ColorVal', kids=[E('Type', 'COLOR_HZ_' + c[0]), E('fRed', '%.2f' % r), E('fGreen', '%.2f' % g),
                                       E('fBlue', '%.2f' % b), E('fAlpha', '1')]), 2)
s += '\t</ColorVals>\n</Civ4ColorVals>\n'
write(os.path.join(OUT_MOD, 'Horizons_AQ_CIV4ColorVals.xml'), s)

s = '<?xml version="1.0"?>\n<!-- Horizons module, batch AQ: player colours of the eight new civilizations -->\n'
s += '<Civ4PlayerColorInfos xmlns="%s">\n\t<PlayerColorInfos>\n' % ISCH
for c in C:
    s += serialize(E('PlayerColorInfo', kids=[E('Type', 'PLAYERCOLOR_HZ_' + c[0]), E('ColorTypePrimary', 'COLOR_HZ_' + c[0]),
                                              E('ColorTypeSecondary', c[5]), E('TextColorType', 'COLOR_HZ_' + c[0])]), 2)
s += '\t</PlayerColorInfos>\n</Civ4PlayerColorInfos>\n'
write(os.path.join(OUT_MOD, 'Horizons_AQ_CIV4PlayerColorInfos.xml'), s)

s = "<?xml version='1.0' encoding='UTF-8'?>\n"
s += '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n'
for k, v in texts:
    s += '\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (k, xml_text(v))
s += '</Civ4GameText>\n'
write(os.path.join(OUT_TXT, 'Horizons_AQ_CIV4GameText.xml'), s)

# core patch rows (applied by the pack's tools, not by this batch)
rows = ['coord\tCIVILIZATION_HZ_%s\t%.3f\t%.3f' % (k, v[0], v[1]) for k, v in COORDS.items()]
rows += ['female\tLEADER_HZ_%s' % x for x in FEMALE]
assert sorted(COORDS) == sorted(c[0] for c in C)
write(os.path.join(AQ, 'core_patch_AQ.tsv'), '\n'.join(rows) + '\n')

# art requests (round-6 format: id, kind, subject, brief)
from art_aq import ART  # noqa: E402
for r in ART:
    assert len(r) == 4 and not any('\t' in x or '\n' in x for x in r), r[0]
write(os.path.join(AQ, 'art_AQ.tsv'), '\n'.join(['id\tkind\tsubject\tbrief'] + ['\t'.join(r) for r in ART]) + '\n')

print('\n'.join(report))
print('text keys: %d' % len(texts))
