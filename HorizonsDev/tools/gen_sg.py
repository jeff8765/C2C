# -*- coding: utf-8 -*-
"""Generates batch SG: the in-game guide to round 5 "Epics" (Civilopedia, Concepts, "Epics 1" to "Epics 4"), its
loading-screen hints and the great-people names of the round.

    python tools/gen_sg.py

Reads the staged round-5 batches (SR world races, SA and SB sagas) and writes
    staging/SG/Modules/Horizons/Horizons_SG_CIV4NewConceptInfos.xml
    staging/SG/Modules/Horizons/Horizons_SG_CIV4Hints.xml
    staging/SG/Modules/Horizons/zDepend_Horizons_SG_CIV4UnitInfos.xml   (great-person names, merge entries)
    staging/SG/XML/GameText/Modules/Horizons/Horizons_SG_CIV4GameText.xml
The chains (opening trigger -> quest -> the trigger that completes it -> the next quest ...) are rebuilt from the
staged XML, so the pages follow the content. Hints: staging/SG/_work/hints_SG.json; names: staging/SG/_work/gp_names_SG.tsv.
"""
import csv, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
STAGING = os.path.join(S, 'staging')
MOD = os.path.dirname(S)
OUT_M = os.path.join(STAGING, 'SG', 'Modules', 'Horizons')
OUT_T = os.path.join(STAGING, 'SG', 'XML', 'GameText', 'Modules', 'Horizons')
WORK = os.path.join(STAGING, 'SG', '_work')
R = json.load(open(os.path.join(HERE, 'hz_refs.json'), encoding='utf-8'))
import hz_r7_techs; hz_r7_techs.extend(R)     # round 7: the woven-in TECH_HZ_* (re-homed older buildings name them)
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
ERAS = R['eras']
BATCHES = ('SR', 'SA', 'SB')
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_DOCTOR', 'UNIT_ARTIST')


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kidtxt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def vals(el, name, prefix):
    c = kid(el, name)
    if c is None:
        return []
    return [(x.text or '').strip() for x in c.iter() if ln(x) is not None and len(x) == 0 and (x.text or '').strip().startswith(prefix)]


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


def tech_name(t):
    k = 'TXT_KEY_' + t
    return LIVE.get(k) or t.replace('TECH_', '').replace('_', ' ').title()


def era_idx(tech):
    t = R['techs'].get(tech)
    return ERAS.index(t['era']) if t else -1


def era_name(i):
    return ERA_NAME.get(ERAS[i], ERAS[i]) if 0 <= i < len(ERAS) else '?'


def L(target, label):
    return '[LINK=%s]%s[\\LINK]' % (target, label)


def LT(tech):
    return L(tech, tech_name(tech))


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


P = '[PARAGRAPH:2]'
NL = '[NEWLINE]'
BU = '[ICON_BULLET]'


# ------------------------------------------------------------------------------------------------ chains
class Chain(object):
    pass


BLD = {}
for b in BATCHES:
    for e in infos(b, '_CIV4BuildingInfos.xml', 'BuildingInfo'):
        BLD[kidtxt(e, 'Type')] = e


def bname(t):
    e = BLD.get(t)
    if e is not None:
        return TEXT.get(kidtxt(e, 'Description')) or t
    return LIVE.get('TXT_KEY_' + t) or t


def LB(t):
    return L(t, bname(t))


def quest_parts(ev):
    s = TEXT.get(kidtxt(ev, 'Description'), '')
    if '[PARAGRAPH:1]' in s:
        title, goal = s.split('[PARAGRAPH:1]', 1)
    else:
        title, goal = s, ''
    return title.strip(), goal.strip()


def chains(batch):
    trig = infos(batch, '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
    evs = dict((kidtxt(e, 'Type'), e) for e in infos(batch, '_CIV4EventInfos.xml', 'EventInfo'))
    by_pre = {}
    for t in trig:
        pre = vals(t, 'PrereqEvents', 'EVENT_')
        if len(pre) == 1:
            by_pre.setdefault(pre[0], []).append(t)
    out = []
    for t in trig:
        if vals(t, 'PrereqEvents', 'EVENT_'):
            continue
        es = vals(t, 'Events', 'EVENT_')
        if not es or es[0] not in evs:
            continue
        q = None
        if kidtxt(evs[es[0]], 'bQuest') == '1':
            q = es[0]
        else:
            # world races: the opener's choice is a lasting OPEN event that opens the quest through AdditionalEvents
            for a in vals(evs[es[0]], 'AdditionalEvents', 'EVENT_'):
                if a in evs and kidtxt(evs[a], 'bQuest') == '1':
                    q = a
        if q is None:
            continue
        c = Chain()
        c.opener = t
        c.race = kidtxt(t, 'bGlobal') == '1'
        c.steps = []
        seen = set()
        while q and q not in seen:
            seen.add(q)
            done = by_pre.get(q, [])
            if len(done) != 1:
                raise SystemExit('%s: quest %s is completed by %d triggers' % (kidtxt(t, 'Type'), q, len(done)))
            d = done[0]
            granted = []
            nxt = None
            for e in vals(d, 'Events', 'EVENT_'):
                ev = evs.get(e)
                if ev is None:
                    continue
                # a building granted by the choice itself or by a follow-up it applies (batch SB grants its crowns
                # through EVENT_HZ_SB_<SAGA>_CROWN)
                for g in [ev] + [evs[a] for a in vals(ev, 'AdditionalEvents', 'EVENT_') if a in evs and kidtxt(evs[a], 'bQuest') != '1']:
                    if kidtxt(g, 'Building') and kidtxt(g, 'iBuildingChange') not in ('', '0') and kidtxt(g, 'Building') not in granted:
                        granted.append(kidtxt(g, 'Building'))
                for a in vals(ev, 'AdditionalEvents', 'EVENT_'):
                    if a in evs and kidtxt(evs[a], 'bQuest') == '1':
                        nxt = a
            techs = vals(d, 'AndPreReqs', 'TECH_') + vals(d, 'OrPreReqs', 'TECH_')[:1]
            title, goal = quest_parts(evs[q])
            c.steps.append(dict(quest=q, done=d, title=title, goal=goal, techs=techs, granted=granted))
            q = nxt
        c.techs = vals(t, 'AndPreReqs', 'TECH_') + vals(t, 'OrPreReqs', 'TECH_')[:1]
        c.era = max([era_idx(x) for x in c.techs] or [0])
        c.type = kidtxt(t, 'Type')
        out.append(c)
    return out


RACES = sorted(chains('SR'), key=lambda c: (c.era, c.type))
# the invented races of the Sol age are the ones whose opening asks for a space colony (an empire building count)
N_FUTURE = len([c for c in RACES if vals(c.opener, 'BuildingsRequired', 'BUILDING_')])
SAGAS = {'SA': chains('SA'), 'SB': chains('SB')}


SAGA_NAMES = {'LIBRARY': 'The Library', 'STARS': 'The Stars', 'FLIGHT': 'Flight', 'SILK': 'The Silk Road', 'MAP': 'The Map',
              'HEAL': 'Healing'}


def saga_name(c):
    # EVENTTRIGGER_HZ_SA_LIBRARY_START -> "The Library"
    m = re.match(r'EVENTTRIGGER_HZ_S[AB]_(.+?)_START$', c.type)
    key = m.group(1) if m else c.type
    if key not in SAGA_NAMES:
        raise SystemExit('no display name for saga %s (add it to SAGA_NAMES)' % key)
    return SAGA_NAMES[key]


def chapter_title(t):
    # batch SB writes "The Silk Road (1 of 6): The Envoy to the West" - the page already names the saga and the chapter
    # (decision 35, tools/colon_fix.py: from round 13 on "The Silk Road (1 of 6) - The Envoy to the West")
    return re.sub(r'^.*?\(\d+ of \d+\)(?::| -)\s*', '', t)


PAGES = []


def page(key, title, parts):
    PAGES.append((key, title, ''.join(parts)))


n_sagas = sum(len(v) for v in SAGAS.values())
all_sagas = SAGAS['SA'] + SAGAS['SB']
n_chapters = sum(len(c.steps) for c in all_sagas)

# ---------------------------------------------------------------- Epics 1
parts = ['Some undertakings take a lifetime; some take the whole history of a people. The fifth part of the Horizons pack '
         'adds two kinds of them.', P,
         B('World races'), NL,
         '%d "firsts", from the Ancient world to the Sol age: %d real firsts of history and %d still to come. A civilization '
         'joins a race when it learns the race\'s technology, and its story is told. The first civilization to reach the goal '
         'wins a trophy that exists only once in the whole world, the race closes for everybody else, and every civilization '
         'that knows the winner hears of it. See Epics 2.' % (len(RACES), len(RACES) - N_FUTURE, N_FUTURE), P,
         B('Sagas'), NL,
         '%d storylines that run through the whole game: %s. Each saga is a chain of chapters (%d in all), and each chapter is a quest '
         'with a goal of its own. When you reach it you choose a reward, and the next chapter opens at once - often it waits for '
         'a technology of a later age. The last chapter crowns the saga with a legendary building. Relics change hands with '
         'their city; a crown cannot be captured - it is lost with its city. See Epics 3 and 4.' % (
             n_sagas, ', '.join(saga_name(c) for c in all_sagas), n_chapters), P,
         B('Where to look'), NL,
         'Open quests are listed in the Turn Log (Ctrl+Tab) with their goals, and stay there until they are reached or lost. '
         'Races and sagas are events: they need random events switched on (the game option No Events turns them off). '
         'Computer players run the same races and sagas - they will not wait for you.']
page('EPICS_OVERVIEW', 'Epics 1 - The Age of Epics', parts)

# ---------------------------------------------------------------- Epics 2
parts = ['A civilization joins a race when it learns the race\'s technology: the race\'s story is told and the goal appears '
         'in its quest list. Only one civilization can win it: the first to reach the goal chooses its reward, the trophy goes '
         'to one of its cities, and the race closes for everybody else. A trophy is a building no city can construct; if its '
         'city changes hands, the trophy goes with it.', P, B('The races'), NL]
for c in RACES:
    st = c.steps[0]
    tro = ' Trophy: ' + ', '.join(LB(b) for b in st['granted']) + '.' if st['granted'] else ''
    parts += [BU, B(st['title'] or c.type), ' (%s; join with %s). ' % (era_name(c.era), ' and '.join(LT(t) for t in c.techs) or '-'),
              st['goal'], tro, NL]
page('EPICS_RACES', 'Epics 2 - World Races', parts)


# ---------------------------------------------------------------- Epics 3, 4
def saga_page(key, title, intro, sagas):
    parts = [intro]
    for c in sagas:
        parts += [P, B(saga_name(c)), ' (opens with %s)' % (' and '.join(LT(t) for t in c.techs) or 'the first ages'), NL]
        for i, st in enumerate(c.steps, 1):
            tech = ', '.join(LT(t) for t in st['techs'])
            got = ''
            if st['granted']:
                got = ' - ' + ', '.join(LB(b) for b in st['granted'])
            parts += [BU, 'Chapter %d: %s%s%s' % (i, chapter_title(st['title']), ' (%s)' % tech if tech else '', got), NL]
    page(key, title, parts)


saga_page('EPICS_SAGAS_SKY', 'Epics 3 - Sagas of Knowledge and the Sky',
          'Three sagas of what people have learned and where they have flown. The goal of each chapter is written in its quest '
          'line in the Turn Log; the Civilopedia entry of each relic and crown tells its history.', SAGAS['SA'])
saga_page('EPICS_SAGAS_WORLD', 'Epics 4 - Sagas of the Wide World',
          'Three sagas of roads, maps and healing. The goal of each chapter is written in its quest line in the Turn Log; the '
          'Civilopedia entry of each relic and crown tells its history.', SAGAS['SB'])

# ---------------------------------------------------------------- hints, names
HINTS = json.load(io.open(os.path.join(WORK, 'hints_SG.json'), encoding='utf-8')) if os.path.exists(os.path.join(WORK, 'hints_SG.json')) else []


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
         '<!-- Horizons module, batch SG: player guide to round 5 "Epics" (Civilopedia, Concepts). Generated by tools/gen_sg.py -->',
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
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch SG: loading-screen hints of round 5 "Epics". Generated by tools/gen_sg.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, s in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_EPICS_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_EPICS_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    t += ['</Civ4GameText>', '']
    gp_path = os.path.join(WORK, 'gp_names_SG.tsv')
    gp = list(csv.DictReader(io.open(gp_path, encoding='utf-8'), delimiter='\t')) if os.path.exists(gp_path) else []
    by_unit = {}
    for r in gp:
        key = 'TXT_KEY_GREAT_PERSON_HZ_' + re.sub(r'[^A-Z0-9]+', '_', r['name'].upper()).strip('_')
        by_unit.setdefault(r['unit_type'], []).append(key)
        t[-2:-2] = ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(r['name']), '\t</TEXT>']
    assert set(by_unit) <= set(GP_UNITS), by_unit.keys()
    if gp:
        u = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch SG: great-person names of explorers, scholars, travellers, mapmakers, aviators and healers.',
             '     Merge entries (Type + UniqueNames + restated FormationType) exactly as zDepend_Horizons_PJ_CIV4UnitInfos.xml. Generated by tools/gen_sg.py -->',
             '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
        for unit in GP_UNITS:
            if unit in by_unit:
                u += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % unit, '\t\t\t<UniqueNames>']
                u += ['\t\t\t\t<UniqueName>%s</UniqueName>' % k for k in by_unit[unit]]
                u += ['\t\t\t</UniqueNames>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
        u += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
        io.open(os.path.join(OUT_M, 'zDepend_Horizons_SG_CIV4UnitInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(u))
        print('wrote zDepend_Horizons_SG_CIV4UnitInfos.xml: %d great-person names' % len(gp))
    for path, lines in ((os.path.join(OUT_M, 'Horizons_SG_CIV4NewConceptInfos.xml'), c), (os.path.join(OUT_M, 'Horizons_SG_CIV4Hints.xml'), h),
                        (os.path.join(OUT_T, 'Horizons_SG_CIV4GameText.xml'), t)):
        io.open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))
        print('wrote', os.path.relpath(path, S))
    print('%d pages, %d hints, %d names; races %d, sagas %d (%d chapters)' % (len(PAGES), len(HINTS), len(gp), len(RACES), n_sagas, n_chapters))


if __name__ == '__main__':
    main()
