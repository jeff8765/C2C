# -*- coding: utf-8 -*-
"""Generates batch XY: the in-game guide to round 2 of the pack (Civilopedia, Concepts, "Horizons 8" to "Horizons 11").

    python tools/gen_xy.py

Reads the staged round-2 batches (FW, UA, PJ, LD, EE, EL) and writes
    staging/XY/Modules/Horizons/Horizons_XY_CIV4NewConceptInfos.xml
    staging/XY/XML/GameText/Modules/Horizons/Horizons_XY_CIV4GameText.xml
Everything listed on the pages is read from the staged files, so the pages follow the content.
"""
import io, json, os, re, sys
from xml.sax.saxutils import escape
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
STAGING = os.path.join(S, 'staging')
MOD = os.path.dirname(S)
OUT_M = os.path.join(STAGING, 'XY', 'Modules', 'Horizons')
OUT_T = os.path.join(STAGING, 'XY', 'XML', 'GameText', 'Modules', 'Horizons')
R = json.load(open(os.path.join(HERE, 'hz_refs.json'), encoding='utf-8'))
import hz_r7_techs; hz_r7_techs.extend(R)     # round 7: the woven-in TECH_HZ_* (re-homed older buildings name them)
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
ERA_ORDER = list(ERA_NAME)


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


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


def infos(batch, suffix, node):
    d = os.path.join(STAGING, batch, 'Modules', 'Horizons')
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().endswith(suffix.lower()):
                out += [e for e in parse(os.path.join(d, f)).iter() if ln(e) == node]
    return out


def load_text(root):
    text = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                try:
                    doc = parse(os.path.join(base, f))
                except Exception:
                    continue
                for t in doc.iter():
                    if ln(t) == 'TEXT':
                        tag, en = kidtxt(t, 'Tag'), kid(t, 'English')
                        if tag and en is not None:
                            inner = kid(en, 'Text')
                            text[tag] = ((inner.text if inner is not None else en.text) or '').strip()
    return text


TEXT = {}
for b in ('FW', 'UA', 'PJ', 'LD', 'EE', 'EL'):
    TEXT.update(load_text(os.path.join(STAGING, b)))
LIVE = load_text(os.path.join(MOD, 'Assets', 'XML', 'GameText'))     # names of existing civilizations and leaders


def name_of(el):
    k = kidtxt(el, 'Description')
    return TEXT.get(k) or LIVE.get(k) or k


def era_of(tech):
    t = R['techs'].get(tech)
    return ERA_NAME.get(t['era'], t['era']) if t else '?'


def L(target, label):
    return '[LINK=%s]%s[\\LINK]' % (target, label)


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


def P():
    return '[PARAGRAPH:2]'


def by_era(items):
    """items: (era name, text) -> list of 'Era: a, b, c' lines in era order."""
    out = []
    for e in ERA_ORDER:
        names = [x for era, x in items if era == ERA_NAME[e]]
        if names:
            out.append('%s: %s.' % (ERA_NAME[e], ', '.join(names)))
    return out


# ------------------------------------------------------------------------------------------------ content
WONDERS = []
for el in infos('FW', '_CIV4BuildingInfos.xml', 'BuildingInfo'):
    cls = 'WW' if kidtxt(el, 'iMaxGlobalInstances') == '1' else ('NW' if kidtxt(el, 'iMaxPlayerInstances') == '1' else 'B')
    WONDERS.append((kidtxt(el, 'Type'), name_of(el), cls, era_of(kidtxt(el, 'PrereqTech'))))
UNITS = [(kidtxt(el, 'Type'), name_of(el), era_of(kidtxt(el, 'PrereqTech')))
         for el in infos('UA', '_CIV4UnitInfos.xml', 'UnitInfo') if '_HZ_' in kidtxt(el, 'Type')]
PROJECTS = [(kidtxt(el, 'Type'), name_of(el), era_of(kidtxt(el, 'TechPrereq')))
            for el in infos('PJ', '_CIV4ProjectInfo.xml', 'ProjectInfo')]
LEADERS = dict((kidtxt(el, 'Type'), name_of(el)) for el in infos('LD', '_CIV4LeaderHeadInfos.xml', 'LeaderHeadInfo'))
CIVS = []          # (civ type, civ name, is new, [leader types])
CORE_CIV_NAME = {}
for el in parse(os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivilizationInfos.xml')).iter():
    if ln(el) == 'CivilizationInfo':
        CORE_CIV_NAME[kidtxt(el, 'Type')] = LIVE.get(kidtxt(el, 'ShortDescription')) or LIVE.get(kidtxt(el, 'Description'))
for el in infos('LD', '_CIV4CivilizationInfos.xml', 'CivilizationInfo'):
    t = kidtxt(el, 'Type')
    ls = []
    lead = kid(el, 'Leaders')
    if lead is not None:
        for x in lead:
            ls.append(kidtxt(x, 'LeaderName'))
    new = '_HZ_' in t
    nm = (TEXT.get(kidtxt(el, 'ShortDescription')) or TEXT.get(kidtxt(el, 'Description'))) if new else CORE_CIV_NAME.get(t)
    CIVS.append((t, nm or t, new, [l for l in ls if l in LEADERS]))
HINTS = len(infos('PJ', '_CIV4Hints.xml', 'HintInfo'))
NAMES = 0
for el in infos('PJ', '_CIV4UnitInfos.xml', 'UnitInfo'):
    u = kid(el, 'UniqueNames')
    NAMES += len(u) if u is not None else 0
TRIG = {'EE': len(infos('EE', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')),
        'EL': len(infos('EL', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'))}
CHOICES = len(infos('EE', '_CIV4EventInfos.xml', 'EventInfo')) + len(infos('EL', '_CIV4EventInfos.xml', 'EventInfo'))


def themes(batch):
    out = []
    p = os.path.join(STAGING, batch, 'art_requests_%s.tsv' % batch)
    if os.path.exists(p):
        for line in io.open(p, encoding='utf-8-sig'):
            parts = line.rstrip('\n').split('\t')
            if len(parts) >= 3 and parts[0].strip().lower() != 'id':
                out.append(parts[2].strip().lower())
    return out


def clean(s):
    s = s.replace('%', ' percent')
    return re.sub(r'[^\x20-\x7e]', '', s)


# ------------------------------------------------------------------------------------------------ pages
def page_overview():
    nw = sum(1 for w in WONDERS if w[2] == 'WW')
    nn = sum(1 for w in WONDERS if w[2] == 'NW')
    new_civs = [c for c in CIVS if c[2]]
    t = []
    t.append('The second part of %s widens the pack across the ages and across the game: new people to play and to meet, '
             'the works of the far future on Earth, new units, projects and events for every era. These pages list it.' % B('Horizons'))
    t.append(B('New leaders and civilizations') + '[NEWLINE]%d new leaders, each with a portrait painted in the art of his or her own '
             'culture, and %d new civilizations: %s. See %s.' % (
                 len(LEADERS), len(new_civs), ', '.join(c[1] for c in new_civs), L('CONCEPT_HZ_PACK2_LEADERS', 'Horizons 9')))
    t.append(B('Works of a grown-up planet') + '[NEWLINE]%d World Wonders and %d National Wonders for the Nanotech, Transhuman and '
             'Stellar eras on Earth, each grounded in a real proposal or line of research, and %d projects - great undertakings that a '
             'whole civilization completes once. See %s.' % (nw, nn, len(PROJECTS), L('CONCEPT_HZ_PACK2_WONDERS', 'Horizons 10')))
    t.append(B('Units, events and great people') + '[NEWLINE]%d units, two for each era from the Prehistoric to the Information era; '
             '%d events with %d choices for the same eras; %d more names for great people; %d more hints on the loading screen. '
             'See %s.' % (len(UNITS), TRIG['EE'] + TRIG['EL'], CHOICES, NAMES, HINTS, L('CONCEPT_HZ_PACK2_AGES', 'Horizons 11')))
    t.append('The first part of the pack is described from %s on.' % L('CONCEPT_HZ_PACK_OVERVIEW', 'Horizons 1'))
    return P().join(t)


def page_leaders():
    t = ['Every new leader can be chosen when a game is set up and can appear as a rival. Their pictures are painted in the '
         'manner of their own time and place - a mosaic, a relief, a miniature, a bronze plaque - instead of imitating a photograph.']
    new = [c for c in CIVS if c[2]]
    old = [c for c in CIVS if not c[2]]
    lines = []
    for ct, cn, isnew, ls in new:
        lines.append('[ICON_BULLET]%s, led by %s' % (L(ct, cn), ', '.join(L(l, LEADERS[l]) for l in ls) or '-'))
    t.append(B('New civilizations') + '[NEWLINE]' + '[NEWLINE]'.join(lines))
    lines = []
    for ct, cn, isnew, ls in old:
        for l in ls:
            lines.append('[ICON_BULLET]%s for %s' % (L(l, LEADERS[l]), L(ct, cn)))
    t.append(B('New leaders for existing civilizations') + '[NEWLINE]' + '[NEWLINE]'.join(lines))
    t.append('The new civilizations take part in Culturally Linked Starts like every other, each from its own homeland.')
    return P().join(t)


def page_wonders():
    t = ['Round one of the pack ended with the Information era. These wonders carry on from there, on Earth: the home world '
         'of a civilization that is learning to live in the whole Solar System. Each is built on a real proposal, a real line of '
         'research or a real engineering idea, carried to completion. Each has a painted picture that is shown when it is completed.']
    for cls, title in (('WW', 'World Wonders'), ('NW', 'National Wonders')):
        items = [(w[3], L(w[0], w[1])) for w in WONDERS if w[2] == cls]
        t.append(B(title) + '[NEWLINE]' + '[NEWLINE]'.join(by_era(items)))
    items = [(p[2], L(p[0], p[1])) for p in PROJECTS]
    t.append(B('Projects') + '[NEWLINE]A project is built like a wonder, but its reward goes to the whole civilization at once. '
             'These are great collaborative undertakings of science and survey.[NEWLINE]' + '[NEWLINE]'.join(by_era(items)))
    return P().join(t)


def page_ages():
    t = []
    items = [(u[2], L(u[0], u[1])) for u in UNITS]
    t.append(B('Units') + '[NEWLINE]Two for each era: one fills a step in a line of fighting units, the other is a specialist '
             'with a job of its own. Some can only be trained where a particular building stands.[NEWLINE]' + '[NEWLINE]'.join(by_era(items)))
    th_e, th_l = themes('EE'), themes('EL')
    ev = ('%d events, seven for each era from the Prehistoric to the Information era, with %d choices between them. '
          'They need random events to be switched on. Each fires in a city that fits its story - a city with the right building, '
          'resource or coast - and offers a real choice.' % (TRIG['EE'] + TRIG['EL'], CHOICES))
    if th_e:
        ev += '[NEWLINE]Early ages: %s.' % ', '.join(clean(x) for x in th_e)
    if th_l:
        ev += '[NEWLINE]Later ages: %s.' % ', '.join(clean(x) for x in th_l)
    t.append(B('Events of the ages') + '[NEWLINE]' + ev)
    t.append(B('Great people') + '[NEWLINE]%d more historical names for great people of every kind, chosen from regions, ages and '
             'professions that were thinly represented.' % NAMES)
    return P().join(t)


PAGES = [
    ('CONCEPT_HZ_PACK2_OVERVIEW', 'Horizons 8 - The Second Expansion', page_overview),
    ('CONCEPT_HZ_PACK2_LEADERS', 'Horizons 9 - New Leaders and Civilizations', page_leaders),
    ('CONCEPT_HZ_PACK2_WONDERS', 'Horizons 10 - Works of a Grown-up Planet', page_wonders),
    ('CONCEPT_HZ_PACK2_AGES', 'Horizons 11 - Units, Events and Great People', page_ages),
]


def main():
    os.makedirs(OUT_M, exist_ok=True)
    os.makedirs(OUT_T, exist_ok=True)
    c = ['<?xml version="1.0"?>\n<!-- Horizons module, batch XY: guide to round 2 of the pack (Civilopedia, Concepts). Generated by tools/gen_xy.py -->\n'
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n\t<NewConceptInfos>\n']
    tx = ["<?xml version='1.0' encoding='UTF-8'?>\n<Civ4GameText xmlns=\"http://www.firaxis.com\" xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" "
          "xsi:schemaLocation=\"http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd\">\n"]
    for ctype, title, fn in PAGES:
        body = clean(fn())
        c.append('\t\t<NewConceptInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_%s</Description>\n\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n\t\t</NewConceptInfo>\n'
                 % (ctype, ctype, ctype))
        tx.append('\t<TEXT>\n\t\t<Tag>TXT_KEY_%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (ctype, escape(title)))
        tx.append('\t<TEXT>\n\t\t<Tag>TXT_KEY_%s_PEDIA</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (ctype, escape(body)))
        print('%-28s %5d chars' % (ctype, len(body)))
    c.append('\t</NewConceptInfos>\n</Civ4NewConceptInfos>\n')
    tx.append('</Civ4GameText>\n')
    io.open(os.path.join(OUT_M, 'Horizons_XY_CIV4NewConceptInfos.xml'), 'w', encoding='ascii', newline='\n').write(''.join(c))
    io.open(os.path.join(OUT_T, 'Horizons_XY_CIV4GameText.xml'), 'w', encoding='ascii', newline='\n').write(''.join(tx))
    print('round 2: %d wonders, %d projects, %d units, %d leaders, %d civ entries, %d triggers / %d choices, %d names, %d hints'
          % (len(WONDERS), len(PROJECTS), len(UNITS), len(LEADERS), len(CIVS), TRIG['EE'] + TRIG['EL'], CHOICES, NAMES, HINTS))


if __name__ == '__main__':
    main()
