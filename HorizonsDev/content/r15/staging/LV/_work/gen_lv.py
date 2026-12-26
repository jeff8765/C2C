# -*- coding: utf-8 -*-
"""gen_lv.py - batch LV (round 15 "The Long Voyages"): the generated parts of the Python batch.

Writes ONLY inside content\\r15\\staging\\LV:
  Python\\Contrib\\HzVoyagesData.py      the block between "# generated ships begin" / "# generated ships end"
  Modules\\Horizons\\Horizons_LV_CIV4EventTriggerInfos.xml   EVENTTRIGGER_HZ_LV_PULSE (iWeight -1, never fires)
  Modules\\Horizons\\Horizons_LV_CIV4EventInfos.xml          EVENT_HZ_LV_PULSE_1 (inert, never applied)
  XML\\GameText\\Modules\\Horizons\\Horizons_LV_CIV4GameText.xml   the message texts of HzVoyages.py
Reads (never writes): plan\\ships_r15.tsv; the LIVE unit XML of batches AX and DV (<mod>\\Assets\\Modules\\Horizons).
Every ship's citizens, culture, cost, news key and technology are taken from the live Depart outcome and checked
against ships_r15.tsv; a mismatch stops the run.

    python gen_lv.py            write
    python gen_lv.py --check    write nothing; exit 1 if a generated file would change or a text key is missing
Python 3.11.
"""
import csv, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
LV = os.path.normpath(os.path.join(HERE, '..'))
R15 = os.path.normpath(os.path.join(LV, '..', '..'))
MOD = os.path.normpath(os.path.join(R15, '..', '..', '..'))
LIVE = os.path.join(MOD, 'Assets', 'Modules', 'Horizons')
DATA = os.path.join(LV, 'Python', 'Contrib', 'HzVoyagesData.py')
MODULE = os.path.join(LV, 'Python', 'Contrib', 'HzVoyages.py')
TRIG = os.path.join(LV, 'Modules', 'Horizons', 'Horizons_LV_CIV4EventTriggerInfos.xml')
EVT = os.path.join(LV, 'Modules', 'Horizons', 'Horizons_LV_CIV4EventInfos.xml')
TXT = os.path.join(LV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LV_CIV4GameText.xml')

PULSE_TECH = 'TECH_HZ_GENERATION_SHIPS'   # PYTHON_SPEC_R15 section 3: nothing is asked before Generation Ships

TEXTS = [
    ('TXT_KEY_EVENT_TRIGGER_HZ_LV_PULSE', 'The ledger of the long voyages is kept.'),
    ('TXT_KEY_EVENT_HZ_LV_PULSE_1', 'Let the ledger be kept.'),
    ('TXT_KEY_HZ_LV_STAGE_1', 'landfall'),
    ('TXT_KEY_HZ_LV_STAGE_2', 'foothold'),
    ('TXT_KEY_HZ_LV_STAGE_3', 'settlement'),
    ('TXT_KEY_HZ_LV_STAGE_4', 'daughter world'),
    ('TXT_KEY_HZ_LV_KIND_WORLDSHIP', 'worldship'),
    ('TXT_KEY_HZ_LV_KIND_SEEDSHIP', 'seedship'),
    ('TXT_KEY_HZ_LV_NEWS_OWN_1', 'Word from %s1: our ship has arrived and its people have made landfall. The message '
     'crossed %s2 light years to reach us.'),
    ('TXT_KEY_HZ_LV_NEWS_OWN_2', 'Word from %s1: our colony has gained a foothold. The message crossed %s2 light years.'),
    ('TXT_KEY_HZ_LV_NEWS_OWN_3', 'Word from %s1: our colony has grown into a settlement. The message crossed %s2 '
     'light years.'),
    ('TXT_KEY_HZ_LV_NEWS_OWN_4', 'Word from %s1: our colony has become a daughter world, a society of its own. The '
     'message crossed %s2 light years.'),
    ('TXT_KEY_HZ_LV_NEWS_WORLD_1', 'Word from %s1: the %s2 ship has arrived and its people have made landfall.'),
    ('TXT_KEY_HZ_LV_NEWS_WORLD_2', 'Word from %s1: the %s2 colony there has gained a foothold.'),
    ('TXT_KEY_HZ_LV_NEWS_WORLD_3', 'Word from %s1: the %s2 colony there has grown into a settlement.'),
    ('TXT_KEY_HZ_LV_NEWS_WORLD_4', 'Word from %s1: the %s2 colony there has become a daughter world.'),
    ('TXT_KEY_HZ_LV_BURST', 'The news from the colonies brings %d1 research towards %s2.'),
    ('TXT_KEY_HZ_LV_CATCHUP', 'While no one kept the ledger, word came home: %s1.'),
    ('TXT_KEY_HZ_LV_UNKNOWN_POWER', 'an unknown power'),
]


def fail(msg):
    print('gen_lv: STOP - ' + msg)
    sys.exit(2)


def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def live_units():
    """{unit Type: dict} of the 12 ships from the live AX and DV unit files (parsed by a real XML parser)."""
    out = {}
    for fn in ('Horizons_AX_CIV4UnitInfos.xml', 'Horizons_DV_CIV4UnitInfos.xml'):
        path = os.path.join(LIVE, fn)
        root = ET.parse(path).getroot()
        for el in root.iter():
            if el.tag.split('}')[-1] != 'UnitInfo':
                continue
            d = {}
            for ch in el:
                tag = ch.tag.split('}')[-1]
                if tag in ('Type', 'PrereqTech', 'iCost', 'Description'):
                    d[tag] = (ch.text or '').strip()
            py = ''
            const = None
            for sub in el.iter():
                t = sub.tag.split('}')[-1]
                if t == 'Python':
                    py = sub.text or ''
                if t == 'Constant' and const is None:
                    const = int(sub.text)
            m = re.search(r"city\.changePopulation\(-(\d+)\)", py)
            n = re.search(r"tr\.getText\('(TXT_KEY_HZ_\w+_DEPARTURE_NEWS)', \(gc\.getPlayer\(iOwner\)\.getCivilizationAdjective\(0\), "
                          r"tr\.getText\('(TXT_KEY_UNIT_\w+)', \(\)\), city\.getName\(\), (\d+), u\"([^\"]+)\", u\"([^\"]+)\", (\d+)\)\)", py)
            h = re.search(r"getInfoTypeForString\('(BUILDING_HZ_DEPARTURE_\w+)'\)", py)
            if not (m and n and h and const):
                fail('cannot read the Depart outcome of ' + d.get('Type', '?') + ' in ' + fn)
            d.update({'cit': int(m.group(1)), 'news': n.group(1), 'ukey': n.group(2), 'cit2': int(n.group(3)),
                      'star': n.group(4), 'lytext': n.group(5), 'years': int(n.group(6)), 'hall': h.group(1),
                      'culture': const, 'file': fn})
            out[d['Type']] = d
    return out


def ships():
    units = live_units()
    rows = []
    with open(os.path.join(R15, 'plan', 'ships_r15.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            u = units.get(r['unit'])
            if u is None:
                fail('unit %s of ships_r15.tsv is not in the live AX / DV files' % r['unit'])
            ly100 = int(round(float(r['ly']) * 100))
            checks = [
                (u['PrereqTech'], r['tech'], 'technology'), (u['hall'], r['departure_hall'], 'hall'),
                (u['cit'], int(r['citizens']), 'citizens'), (u['cit2'], u['cit'], 'citizens in the news'),
                (u['star'], r['star'], 'star'), (u['years'], int(r['years_published']), 'years'),
                (int(round(float(u['lytext']) * 100)), ly100, 'light years'),
            ]
            for a, b, what in checks:
                if a != b:
                    fail('%s: %s differs: live %r, plan %r' % (r['key'], what, a, b))
            red = 1 if 'red dwarf' in r['star_class'] else 0
            rows.append((r['key'], r['star'], r['kind'], r['unit'], r['departure_hall'], r['tech'], ly100,
                         int(r['years_published']), u['cit'], u['culture'], int(u['iCost']), u['news'], u['ukey'],
                         u['lytext'], red))
    if len(rows) != 12:
        fail('expected 12 ships, found %d' % len(rows))
    return rows


def data_text(old, rows):
    lines = ['# generated ships begin', 'SHIPS = (']
    for r in rows:
        lines.append('\t(' + ', '.join(repr(x) if not isinstance(x, str) else '"%s"' % x for x in r) + '),')
    lines.append(')')
    lines.append('# generated ships end')
    block = '\n'.join(lines)
    a = old.index('# generated ships begin')
    b = old.index('# generated ships end') + len('# generated ships end')
    return old[:a] + block + old[b:]


def trigger_xml():
    return ("<?xml version='1.0' encoding='UTF-8'?>\n"
            '<!-- Horizons module, batch LV (round 15 The Long Voyages). THE PULSE: tested every turn for every player '
            'that is no NPC and knows ' + PULSE_TECH + ' (iWeight -1, OrPreReqs; CvPlayer::doEvents tests the technology in '
            'C++ before Python is called); its PythonCanDo keeps the ledger of the departed ships (Contrib/HzVoyages.py '
            'through the hzVoyagesPulse wrapper in CvRandomEventInterface.py) and ALWAYS answers False, so it never fires '
            'and never opens a popup. A trigger that never fires is never marked fired, so it stays possible without '
            'bRecurring (the proven route of EVENTTRIGGER_HZ_DA_PULSE and EVENTTRIGGER_HZ_LG_PULSE). Generated by '
            'HorizonsDev/content/r15/staging/LV/_work/gen_lv.py. -->\n'
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n'
            '\t<EventTriggerInfos>\n'
            '\t\t<EventTriggerInfo>\n'
            '\t\t\t<Type>EVENTTRIGGER_HZ_LV_PULSE</Type>\n'
            '\t\t\t<TriggerTexts>\n'
            '\t\t\t\t<TriggerText>\n'
            '\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_HZ_LV_PULSE</Text>\n'
            '\t\t\t\t\t<Era>NONE</Era>\n'
            '\t\t\t\t</TriggerText>\n'
            '\t\t\t</TriggerTexts>\n'
            '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>\n'
            '\t\t\t<iWeight>-1</iWeight>\n'
            '\t\t\t<Events>\n'
            '\t\t\t\t<Event>EVENT_HZ_LV_PULSE_1</Event>\n'
            '\t\t\t</Events>\n'
            '\t\t\t<OrPreReqs>\n'
            '\t\t\t\t<PrereqTech>' + PULSE_TECH + '</PrereqTech>\n'
            '\t\t\t</OrPreReqs>\n'
            '\t\t\t<bRecurring>0</bRecurring>\n'
            '\t\t\t<bShowPlot>0</bShowPlot>\n'
            '\t\t\t<PythonCanDo>hzVoyagesPulse</PythonCanDo>\n'
            '\t\t</EventTriggerInfo>\n'
            '\t</EventTriggerInfos>\n'
            '</Civ4EventTriggerInfos>\n')


def event_xml():
    return ("<?xml version='1.0' encoding='UTF-8'?>\n"
            '<!-- Horizons module, batch LV (round 15 The Long Voyages): the event of the pulse - never applied, its '
            'trigger never fires. Generated by HorizonsDev/content/r15/staging/LV/_work/gen_lv.py. -->\n'
            '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n'
            '\t<EventInfos>\n'
            '\t\t<EventInfo>\n'
            '\t\t\t<Type>EVENT_HZ_LV_PULSE_1</Type>\n'
            '\t\t\t<Description>TXT_KEY_EVENT_HZ_LV_PULSE_1</Description>\n'
            '\t\t\t<Button>,Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5</Button>\n'
            '\t\t\t<iAIValue>1</iAIValue>\n'
            '\t\t</EventInfo>\n'
            '\t</EventInfos>\n'
            '</Civ4EventInfos>\n')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text_xml():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LV (round 15 The Long Voyages): the texts of Contrib/HzVoyages.py. Generated by '
           'HorizonsDev/content/r15/staging/LV/_work/gen_lv.py. -->',
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in TEXTS:
        out.append('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>' % (k, esc(v)))
    out.append('</Civ4GameText>')
    return '\n'.join(out) + '\n'


def key_check():
    """Every TXT_KEY_HZ_LV_* the module or the data file names must be in TEXTS."""
    have = set(k for k, v in TEXTS)
    missing = []
    for path in (MODULE, DATA):
        if not os.path.exists(path):
            continue
        s = open(path, encoding='utf-8').read()
        for k in sorted(set(re.findall(r'TXT_KEY_HZ_LV_\w+', s))):
            if k not in have and not k.endswith('_'):
                missing.append(k)
    return missing


def main():
    check = '--check' in sys.argv
    rows = ships()
    old = open(DATA, encoding='utf-8').read()
    want = {DATA: data_text(old, rows), TRIG: trigger_xml(), EVT: event_xml(), TXT: text_xml()}
    changed = []
    for path, text in want.items():
        cur = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if cur != text:
            changed.append(os.path.relpath(path, LV))
            if not check:
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(text)
    missing = key_check()
    print('gen_lv: %d ships; %s %s; text keys %d, missing %s' % (
        len(rows), 'would change' if check else 'written', changed or 'nothing', len(TEXTS), missing or 'none'))
    if missing or (check and changed):
        sys.exit(1)


if __name__ == '__main__':
    main()
