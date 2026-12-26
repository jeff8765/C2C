# -*- coding: utf-8 -*-
"""Generates batch QG: the in-game guide to round 4 "Curiosities" (Civilopedia, Concepts, "Curiosities 1" to
"Curiosities 4"), its loading-screen hints and the great-people names of the round.

    python tools/gen_qg.py

Reads the staged round-4 batches (QF, QC, QP, QA, QH, QZ) and writes
    staging/QG/Modules/Horizons/Horizons_QG_CIV4NewConceptInfos.xml
    staging/QG/Modules/Horizons/Horizons_QG_CIV4Hints.xml
    staging/QG/Modules/Horizons/zDepend_Horizons_QG_CIV4UnitInfos.xml   (great-person names, merge entries)
    staging/QG/XML/GameText/Modules/Horizons/Horizons_QG_CIV4GameText.xml
Names, technologies and strategy lines on the pages are read from the staged files, so the pages follow the content.
"""
import csv, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
STAGING = os.path.join(S, 'staging')
MOD = os.path.dirname(S)
OUT_M = os.path.join(STAGING, 'QG', 'Modules', 'Horizons')
OUT_T = os.path.join(STAGING, 'QG', 'XML', 'GameText', 'Modules', 'Horizons')
R = json.load(open(os.path.join(HERE, 'hz_refs.json'), encoding='utf-8'))
import hz_r7_techs; hz_r7_techs.extend(R)     # round 7: the woven-in TECH_HZ_* (re-homed older buildings name them)
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
ERAS = R['eras']
BATCHES = ('QF', 'QC', 'QP', 'QA', 'QH', 'QZ')


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kids(el, name=None):
    return [c for c in el if ln(c) is not None and (name is None or ln(c) == name)]


def kidtxt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


def infos(batch, suffix, node):
    d = os.path.join(STAGING, batch, 'Modules', 'Horizons')
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().endswith(suffix.lower()) and not f.lower().startswith('zdepend'):
                out += [e for e in parse(os.path.join(d, f)).iter() if ln(e) == node]
    return out


def load_text(root):
    text = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                doc = parse(os.path.join(base, f))
                for t in doc.iter():
                    if ln(t) == 'TEXT':
                        tag, en = kidtxt(t, 'Tag'), kid(t, 'English')
                        if tag and en is not None:
                            text[tag] = (en.text or '').strip()
    return text


TEXT = {}
for b in BATCHES:
    TEXT.update(load_text(os.path.join(STAGING, b)))
LIVE = load_text(os.path.join(MOD, 'Assets', 'XML', 'GameText'))


def name_of(el):
    k = kidtxt(el, 'Description')
    return TEXT.get(k) or LIVE.get(k) or k


def tech_name(t):
    k = 'TXT_KEY_' + t
    return LIVE.get(k) or t.replace('TECH_', '').replace('_', ' ').title()


def era_idx(tech):
    t = R['techs'].get(tech)
    return ERAS.index(t['era']) if t else -1


def era_name(i):
    return ERA_NAME.get(ERAS[i], ERAS[i]) if 0 <= i < len(ERAS) else '?'


def tx(tech):
    t = R['techs'].get(tech)
    return t['x'] if t else 0


def L(target, label):
    return '[LINK=%s]%s[\\LINK]' % (target, label)


def LB(el):
    return L(kidtxt(el, 'Type'), name_of(el))


def LT(tech):
    return L(tech, tech_name(tech))


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


P = '[PARAGRAPH:2]'
NL = '[NEWLINE]'
BU = '[ICON_BULLET]'


def strat(el):
    return TEXT.get(kidtxt(el, 'Strategy'), '') or TEXT.get('TXT_KEY_%s_STRATEGY' % kidtxt(el, 'Type'), '')


def cls_of(el):
    if kidtxt(el, 'iMaxGlobalInstances') == '1':
        return 'World Wonder'
    if kidtxt(el, 'iMaxPlayerInstances') == '1':
        return 'National Wonder'
    return 'building'


def first_sentence(s):
    m = re.match(r'(.+?[.!?])(\s|$)', s)
    return m.group(1) if m else s


# ------------------------------------------------------------------------------------------------ data
FOLLIES = sorted(infos('QF', '_CIV4BuildingInfos.xml', 'BuildingInfo'), key=lambda e: (tx(kidtxt(e, 'PrereqTech')), name_of(e)))
CABINETS = sorted(infos('QC', '_CIV4BuildingInfos.xml', 'BuildingInfo'), key=lambda e: (tx(kidtxt(e, 'PrereqTech')), name_of(e)))
MEMORIALS = infos('QZ', '_CIV4BuildingInfos.xml', 'BuildingInfo')
PLAYERS = sorted(infos('QP', '_CIV4UnitInfos.xml', 'UnitInfo'), key=lambda e: tx(kidtxt(e, 'PrereqTech')))
TRIG = {}
for b in ('QA', 'QH', 'QZ'):
    TRIG[b] = infos(b, '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')


def trig_era(el):
    """the era a story belongs to: its technologies, or the era of the earliest building it needs"""
    techs = []
    for blk in ('AndPreReqs', 'OrPreReqs'):
        c = kid(el, blk)
        if c is not None:
            techs += [(x.text or '').strip() for x in c.iter() if ln(x) is not None and (x.text or '').strip().startswith('TECH_')]
    eras = [era_idx(t) for t in techs]
    c = kid(el, 'BuildingsRequired')
    if c is not None:
        b = [(x.text or '').strip() for x in c.iter() if ln(x) is not None and (x.text or '').strip().startswith('BUILDING_')]
        be = [era_idx(R['buildings'][x]['tech']) for x in b if x in R['buildings'] and R['buildings'][x].get('tech')]
        if be:
            eras.append(min(be))
    return max(eras or [0])


def era_counts(trigs):
    n = {}
    for el in trigs:
        e = trig_era(el)
        n[e] = n.get(e, 0) + 1
    return ', '.join('%s %d' % (era_name(e), n[e]) for e in sorted(n))


PAGES = []


def page(key, title, parts):
    PAGES.append((key, title, ''.join(parts)))


# ---------------------------------------------------------------- Curiosities 1
n_ev = sum(len(v) for v in TRIG.values())
parts = ['History is not only kings and battles. It is also a postman who spent thirty-three years building a palace out of '
         'the stones he picked up on his round, a horse that seemed to count, and a war in which, the story goes, the only shot '
         'fired hit a soup kettle. The fourth part of the Horizons pack collects that side of history.',
         P, B('What there is'), NL,
         BU, 'Follies: %d wonders built mainly for delight (Civilopedia: Curiosities 2).' % len(FOLLIES), NL,
         BU, 'Cabinets of curiosity: %d collections, puzzles and museums, among them a set wonder for the collector (Curiosities 2).' % len(CABINETS), NL,
         BU, 'Travelling players: %d touring troupes and a new action, Perform (Curiosities 3).' % len(PLAYERS), NL,
         BU, '%d true stories that may happen to you: happy accidents, hoaxes and bloodless wars, famous animals (Curiosities 4).' % n_ev, NL,
         P, 'Everything in this part of the pack is real history, or a famous legend told as one. If something sounds too silly to be true, '
         'read its Civilopedia entry.']
page('CURIOSITIES_OVERVIEW', 'Curiosities 1 - A Cabinet of Curiosities', parts)

# ---------------------------------------------------------------- Curiosities 2
parts = ['A folly is a building whose purpose is mainly delight. A cabinet of curiosity is a room full of wonders, some of them real. '
         'Each of these has one modest, fitting effect; the Civilopedia explains the joke.', P, B('Follies'), NL]
for el in FOLLIES:
    parts += [BU, LB(el), ' (', cls_of(el), ', ', LT(kidtxt(el, 'PrereqTech')), '): ', first_sentence(strat(el)), NL]
parts += [P, B('Cabinets of curiosity'), NL]
for el in CABINETS:
    parts += [BU, LB(el), ' (', cls_of(el), ', ', LT(kidtxt(el, 'PrereqTech')), '): ', first_sentence(strat(el)), NL]
page('CURIOSITIES_FOLLIES', 'Curiosities 2 - Follies and Cabinets', parts)

# ---------------------------------------------------------------- Curiosities 3
parts = ['Troupes of players have toured the world since actors first stepped out of the chorus. Train a troupe, take it on '
         'tour, and let it Perform in a city: see the help text of each troupe for what a performance does.', P, B('The troupes'), NL]
for el in PLAYERS:
    help_ = TEXT.get(kidtxt(el, 'Help'), '')
    home = re.search(r'own (?:orbital )?cities[^:]*: (\d+) \[ICON_CULTURE\]', help_)
    tour = re.search(r'(\d+) \[ICON_GOLD\] in ticket money', help_)
    blds = [L(b, LIVE.get('TXT_KEY_' + b) or b) for b in [(x.text or '').strip() for x in kid(el, 'PrereqOrBuildings').iter()
            if ln(x) == 'BuildingType']] if kid(el, 'PrereqOrBuildings') is not None else []
    parts += [BU, LB(el), ' (', LT(kidtxt(el, 'PrereqTech')), '): a show at home brings ', home.group(1) if home else '?',
              ' culture, a show on tour ', tour.group(1) if tour else '?', ' gold in ticket money; trained with ',
              ' or '.join(blds) or 'a fitting building', '.', NL]
parts += [P, B('How a show works'), NL,
          'In one of your own cities the troupe gives a burst of culture and a festival (one happy face for ten turns). The first '
          'three troupes then move on; from the Troubadours onwards the players settle there as a free resident Artist or '
          'Celebrity - at most three resident troupes in a city. In a city of a civilization you are at peace with you are paid '
          'in ticket money (half of what the troupe cost), the host city gets the culture and the festival, and its ruler thinks '
          'a little better of you, once per civilization. One show at a time: a city in disorder, or one that is already celebrating, '
          'cannot host a show. The troupe is used up either way. Amounts are for Normal game speed and scale with it.']
parts += [P, 'Computer players do not use the Perform action; troupes are a pleasure for human players.']
page('CURIOSITIES_PLAYERS', 'Curiosities 3 - Travelling Players', parts)

# ---------------------------------------------------------------- Curiosities 4
parts = ['Some of the strangest things in history really happened. When random events are switched on, any of these stories may '
         'come to your civilization once in a game, each when its time has come. Every story offers a choice, and one choice is always free.',
         P, B('Happy accidents'), ' (%d, by era: %s)' % (len(TRIG['QA']), era_counts(TRIG['QA'])), NL,
         'Discoveries nobody was looking for. Look closer, and a melted chocolate bar or a pair of dancing goats may change your fortunes.',
         P, B('Hoaxes, manias and bloodless wars'), ' (%d, by era: %s)' % (len(TRIG['QH']), era_counts(TRIG['QH'])), NL,
         'People being gloriously silly. How you answer a complaint about bad copper or a rival civilization\'s pig is up to you.',
         P, B('Famous animals'), ' (%d, by era: %s)' % (len(TRIG['QZ']), era_counts(TRIG['QZ'])), NL,
         'Dogs who waited, a bear who carried shells, a cat who was mayor.']
if MEMORIALS:
    parts += [' Some of these stories can leave a memorial in your city: ', ', '.join(LB(e) for e in MEMORIALS), '.']
page('CURIOSITIES_STORIES', 'Curiosities 4 - Happy Accidents, Hoaxes and Famous Animals', parts)

# ---------------------------------------------------------------- hints (filled in by the coordinator once the content is final)
HINTS = json.load(io.open(os.path.join(STAGING, 'QG', '_work', 'hints_QG.json'), encoding='utf-8')) if os.path.exists(
    os.path.join(STAGING, 'QG', '_work', 'hints_QG.json')) else []


def clean(s):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as e:
        raise SystemExit('non-ASCII text: %r' % s[max(0, e.start - 30):e.start + 30])
    if '%' in s:
        raise SystemExit('percent sign in guide text: %r' % s[max(0, s.index('%') - 40):s.index('%') + 20])
    return s.replace('&', 'and').replace('<', '(').replace('>', ')')


def main():
    os.makedirs(OUT_M, exist_ok=True)
    os.makedirs(OUT_T, exist_ok=True)
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch QG: player guide to round 4 "Curiosities" (Civilopedia, Concepts). Generated by tools/gen_qg.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % key, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % key,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % key, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % key, '\t\t<English>%s</English>' % clean(title), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % key, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch QG: loading-screen hints of round 4 "Curiosities". Generated by tools/gen_qg.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, s in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_CURIOSITIES_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_CURIOSITIES_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    t += ['</Civ4GameText>', '']
    # ---- great-person names of the round: performers and showmen (Great Artist), discoverers by accident (Great
    #      Scientist), makers of follies and automata (Great Engineer). Merge entries exactly as batches PJ and OG.
    gp = list(csv.DictReader(io.open(os.path.join(STAGING, 'QG', '_work', 'gp_names_QG.tsv'), encoding='utf-8'), delimiter='\t'))
    by_unit = {}
    for r in gp:
        key = 'TXT_KEY_GREAT_PERSON_HZ_' + re.sub(r'[^A-Z0-9]+', '_', r['name'].upper()).strip('_')
        by_unit.setdefault(r['unit_type'], []).append(key)
        t[-2:-2] = ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(r['name']), '\t</TEXT>']
    u = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch QG: great-person names of performers, showmen, discoverers by accident and builders of follies.',
         '     Merge entries (Type + UniqueNames + restated FormationType) exactly as zDepend_Horizons_PJ_CIV4UnitInfos.xml. Generated by tools/gen_qg.py -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for unit in ('UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST'):
        if unit in by_unit:
            u += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % unit, '\t\t\t<UniqueNames>']
            u += ['\t\t\t\t<UniqueName>%s</UniqueName>' % k for k in by_unit[unit]]
            u += ['\t\t\t</UniqueNames>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    assert set(by_unit) <= set(('UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST')), by_unit.keys()
    u += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    io.open(os.path.join(OUT_M, 'zDepend_Horizons_QG_CIV4UnitInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(u))
    print('wrote zDepend_Horizons_QG_CIV4UnitInfos.xml: %d great-person names' % len(gp))
    for path, lines in ((os.path.join(OUT_M, 'Horizons_QG_CIV4NewConceptInfos.xml'), c), (os.path.join(OUT_M, 'Horizons_QG_CIV4Hints.xml'), h),
                        (os.path.join(OUT_T, 'Horizons_QG_CIV4GameText.xml'), t)):
        io.open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))
        print('wrote', os.path.relpath(path, S))
    print('%d pages, %d hints; follies %d, cabinets %d, memorials %d, troupes %d, triggers %s' % (
        len(PAGES), len(HINTS), len(FOLLIES), len(CABINETS), len(MEMORIALS), len(PLAYERS),
        ', '.join('%s %d' % (b, len(v)) for b, v in sorted(TRIG.items()))))


if __name__ == '__main__':
    main()
