# -*- coding: utf-8 -*-
"""Generator of batch BA (round 9 "Firmament"): the Lodes survey.

    python staging/BA/_work/gen_ba.py

Reads the 14 resources of open space from batch BR's staged XML (staging/BR/Modules/Horizons/
Horizons_BR_CIV4BonusInfos.xml, file order = the engine's index order inside placement order 9) and writes:
  Python/Contrib/HzFirmament.py               the LODES block between its two "# ---- LODES" marker lines (the rest of
                                              the module is hand-written)
  Modules/Horizons/Horizons_BA_CIV4EventTriggerInfos.xml   EVENTTRIGGER_HZ_LODES_SURVEY
  Modules/Horizons/Horizons_BA_CIV4EventInfos.xml          EVENT_HZ_LODES_SURVEY_1 / _2
  XML/GameText/Modules/Horizons/Horizons_BA_CIV4GameText.xml
  art_BA.tsv                                  one event picture request
  _work/py_check/fixture_ba.py                the BR data the offline test builds its fake bonuses from
Everything here is written from the tables below; never hand-edit the outputs.
"""
import os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BA = os.path.dirname(HERE)
STAGING = os.path.dirname(BA)
BR_BONUS = os.path.join(STAGING, 'BR', 'Modules', 'Horizons', 'Horizons_BR_CIV4BonusInfos.xml')
PY = os.path.join(BA, 'Python', 'Contrib', 'HzFirmament.py')
MODS = os.path.join(BA, 'Modules', 'Horizons')
TEXTS_DIR = os.path.join(BA, 'XML', 'GameText', 'Modules', 'Horizons')
FIXTURE = os.path.join(HERE, 'py_check', 'fixture_ba.py')

TRIGGER = 'EVENTTRIGGER_HZ_LODES_SURVEY'
EVENTS = ('EVENT_HZ_LODES_SURVEY_1', 'EVENT_HZ_LODES_SURVEY_2')
ART_ID = 'hz_ba_lodes_survey'
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WRAPPERS = {'trigger': 'hzFirmamentCanSurvey', 'cansend': 'hzFirmamentCanSend', 'callback': 'hzFirmamentDoSurvey',
            'help': 'hzFirmamentSurveyHelp'}

# key -> English (prospectors_BR.md 3.4; ASCII, no percent sign beyond the engine's %d1 / %s1 placeholders)
TEXTS = [
    ('TXT_KEY_EVENTTRIGGER_HZ_LODES_SURVEY',
     'Survey craft working the open space between the planets report places and small bodies worth claiming: '
     'stable points, captured rocks, crossings of the low-energy paths, icy wanderers. Shall the habitats send '
     'prospectors? Whatever we decide holds for every nation: no other will be asked.'),
    ('TXT_KEY_EVENT_HZ_LODES_SURVEY_1', 'Send the prospectors.'),
    ('TXT_KEY_EVENT_HZ_LODES_SURVEY_1_HELP',
     '%d1 kinds of resource will appear in open space, the first of each near an existing habitat where there is '
     'room:'),
    ('TXT_KEY_EVENT_HZ_LODES_SURVEY_1_HELP_NONE', 'Open space on this map holds no place for them.'),
    ('TXT_KEY_EVENT_HZ_LODES_SURVEY_2', 'Not now.'),
    ('TXT_KEY_EVENT_HZ_LODES_SURVEY_2_HELP',
     'The question will not come again. Worked plots of open space can still turn up such finds over the years.'),
    ('TXT_KEY_HZ_LODES_DONE', 'Prospectors in open space report %d1 finds of %d2 kinds.'),
    ('TXT_KEY_HZ_LODES_NONE', 'The prospectors found nothing new in open space.'),
    ('TXT_KEY_HZ_LODES_FOUND', '%s1: %d2 found'),
    ('TXT_KEY_HZ_LODES_NEAR', '%s1 found near %s2'),
]

ART = ('id\tkind\tsubject\tbrief\n'
       '%s\tevent\tThe Lodes survey: prospectors of open space (%s)\tA small prospecting craft with a folded '
       'survey boom drifts beside a dark, lumpy rock a few hundred metres across, lit hard from one side by a '
       'distant Sun; behind it, far off, the ring of a rotating habitat and a thin bright line of a cargo tether '
       'catch the light, and a faint dotted arc of a transfer path is drawn across the black like a chart overlay. '
       'Charcoal and rust-brown rock, cold white sunlight, one teal accent on the craft. Event picture; documentary '
       'and calm; no readable text. File: Art/Event_Images/Horizons/%s.dds (256x256).\n' % (ART_ID, TRIGGER, ART_ID))


def blank_comments(text):
    return re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)


def local(tag):
    return tag.split('}', 1)[-1]


def child(el, name):
    for c in el:
        if local(c.tag) == name:
            return c
    return None


def text_of(el, name, default=None):
    c = child(el, name)
    if c is None or c.text is None:
        return default
    return c.text.strip()


def read_br():
    """[dict] of BR's bonuses in file order."""
    root = ET.fromstring(blank_comments(open(BR_BONUS, encoding='utf-8').read()))
    out = []
    for el in root.iter():
        if local(el.tag) != 'BonusInfo':
            continue
        terrains, features, fterrains = [], [], []
        for tb in el.iter():
            if local(tb.tag) == 'TerrainBoolean' and text_of(tb, 'bTerrain') == '1':
                terrains.append(text_of(tb, 'TerrainType'))
            elif local(tb.tag) == 'FeatureBoolean' and text_of(tb, 'bFeature') == '1':
                features.append(text_of(tb, 'FeatureType'))
            elif local(tb.tag) == 'FeatureTerrainBoolean' and text_of(tb, 'bFeatureTerrain') == '1':
                fterrains.append(text_of(tb, 'TerrainType'))
        d = {
            'type': text_of(el, 'Type'),
            'class': text_of(el, 'BonusClassType'),
            'reveal': text_of(el, 'TechReveal', 'NONE'),
            'order': int(text_of(el, 'iPlacementOrder', '-1')),
            'const': int(text_of(el, 'iConstAppearance', '0')),
            'tiles': int(text_of(el, 'iTilesPer', '0')),
            'unique': int(text_of(el, 'iUniqueRange', '0')),
            'group_range': int(text_of(el, 'iGroupRange', '0')),
            'group_rand': int(text_of(el, 'iGroupRand', '0')),
            'min_land': int(text_of(el, 'iMinLandPercent', '0')),
            'min_lat': int(text_of(el, 'iMinLatitude', '0')),
            'max_lat': int(text_of(el, 'iMaxLatitude', '90')),
            'percent_per_player': int(text_of(el, 'iPlayer', '0')),
            'flat': text_of(el, 'bFlatlands', '0') == '1',
            'terrains': terrains, 'features': features, 'feature_terrains': fterrains,
        }
        rands = child(el, 'Rands')
        d['rands'] = [int(c.text) for c in rands if c.text and c.text.strip().isdigit()] if rands is not None else []
        out.append(d)
    return out


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def gen_python(lodes):
    src = open(PY, encoding='utf-8').read()
    begin = '# ---- LODES: generated by HorizonsDev\\staging\\BA\\_work\\gen_ba.py from staging\\BR (do not edit by hand) - begin\n'
    end = '# ---- LODES - end\n'
    i, j = src.index(begin), src.index(end)
    block = 'LODES = (\n' + ''.join('\t"%s",\n' % t for t in lodes) + ')\n'
    new = src[:i + len(begin)] + block + src[j:]
    if new != src:
        write(PY, new)
    return new != src


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def gen_xml():
    trig = """<?xml version='1.0' encoding='UTF-8'?>
<!-- Horizons module, batch BA (round 9 "Firmament"): THE LODES SURVEY - asked once per game, to a human player, while most of round 9's map resources of open space (batch BR) have no copy on the map: a game begun before round 9. Global and not recurring, as round 7's Prospectors (EVENTTRIGGER_HZ_PROSPECTORS); it leaves the turn to round 7's question while that may still come. The tests are Python: Contrib/HzFirmament.py via the hzFirmament* wrappers in CvRandomEventInterface.py (HorizonsDev/staging/BA/_work/apply_core_patch_ba.py). Generated by HorizonsDev/staging/BA/_work/gen_ba.py. -->
<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">
	<EventTriggerInfos>
		<EventTriggerInfo>
			<Type>%(trigger)s</Type>
			<TriggerTexts>
				<TriggerText>
					<Text>TXT_KEY_%(trigger)s</Text>
					<Era>NONE</Era>
				</TriggerText>
			</TriggerTexts>
			<EventArt>Art/Event_Images/Horizons/%(art)s.dds</EventArt>
			<iPercentGamesActive>100</iPercentGamesActive>
			<iWeight>-1</iWeight>
			<Events>
				<Event>%(e1)s</Event>
				<Event>%(e2)s</Event>
			</Events>
			<bRecurring>0</bRecurring>
			<bGlobal>1</bGlobal>
			<bShowPlot>0</bShowPlot>
			<PythonCanDo>%(canDo)s</PythonCanDo>
		</EventTriggerInfo>
	</EventTriggerInfos>
</Civ4EventTriggerInfos>
""" % {'trigger': TRIGGER, 'art': ART_ID, 'e1': EVENTS[0], 'e2': EVENTS[1], 'canDo': WRAPPERS['trigger']}
    ev = """<?xml version='1.0' encoding='UTF-8'?>
<!-- Horizons module, batch BA (round 9 "Firmament"): the two choices of the Lodes survey (global: the answer holds for every civilization). Choice 1 places the missing resources of open space in Python - the first copy of each near an existing orbital city - and is greyed when this map has no ground for any of them; choice 2 has no condition and no effect (always possible), its help says that the question does not come again. Python: Contrib/HzFirmament.py via the hzFirmament* wrappers in CvRandomEventInterface.py. Generated by HorizonsDev/staging/BA/_work/gen_ba.py. -->
<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">
	<EventInfos>
		<EventInfo>
			<Type>%(e1)s</Type>
			<Description>TXT_KEY_%(e1)s</Description>
			<bGlobal>1</bGlobal>
			<PythonCallback>%(callback)s</PythonCallback>
			<PythonCanDo>%(cansend)s</PythonCanDo>
			<PythonHelp>%(help)s</PythonHelp>
			<Button>%(button)s</Button>
			<iAIValue>1</iAIValue>
		</EventInfo>
		<EventInfo>
			<Type>%(e2)s</Type>
			<Description>TXT_KEY_%(e2)s</Description>
			<bGlobal>1</bGlobal>
			<PythonHelp>%(help)s</PythonHelp>
			<Button>%(button)s</Button>
			<iAIValue>1</iAIValue>
		</EventInfo>
	</EventInfos>
</Civ4EventInfos>
""" % {'e1': EVENTS[0], 'e2': EVENTS[1], 'callback': WRAPPERS['callback'], 'cansend': WRAPPERS['cansend'],
       'help': WRAPPERS['help'], 'button': BUTTON}
    gt = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch BA (round 9 "Firmament"): the texts of the Lodes survey. Generated by '
          'HorizonsDev/staging/BA/_work/gen_ba.py. -->',
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in TEXTS:
        gt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    gt.append('</Civ4GameText>')
    write(os.path.join(MODS, 'Horizons_BA_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(MODS, 'Horizons_BA_CIV4EventInfos.xml'), ev)
    write(os.path.join(TEXTS_DIR, 'Horizons_BA_CIV4GameText.xml'), '\n'.join(gt) + '\n')
    write(os.path.join(BA, 'art_BA.tsv'), ART)


def gen_fixture(br):
    lines = ['# Generated by staging/BA/_work/gen_ba.py from staging/BR/Modules/Horizons/Horizons_BR_CIV4BonusInfos.xml',
             '# (file order). Read by test_ba.py under Python 2.4 and 3: plain literals only.',
             'BR = [']
    for d in br:
        lines.append('    (%r, %r, %r, %d, %d, %d, %d, %d, %d, %d, %d, %d, %r, %r, %r, %r),' % (
            str(d['type']), str(d['class']), [str(t) for t in d['terrains']], d['order'], d['tiles'], d['unique'],
            d['group_range'], d['group_rand'], d['min_land'], d['min_lat'], d['max_lat'], d['const'],
            str(d['reveal']), [str(f) for f in d['features']], [str(t) for t in d['feature_terrains']], d['rands']))
    lines.append(']')
    lines.append('FIELDS = ("type", "class", "terrains", "order", "tiles", "unique", "group_range", "group_rand", '
                 '"min_land", "min_lat", "max_lat", "const", "reveal", "features", "feature_terrains", "rands")')
    write(FIXTURE, '\n'.join(lines) + '\n')


def main():
    br = read_br()
    lodes = [d['type'] for d in br]
    problems = []
    if len(lodes) != 14 or len(set(lodes)) != 14:
        problems.append('BR holds %d bonuses (%d distinct), not 14' % (len(lodes), len(set(lodes))))
    for d in br:
        if not d['type'].startswith('BONUS_HZ_'):
            problems.append('%s: Type does not begin with BONUS_HZ_ (round 7\'s set would not hold it)' % d['type'])
        if d['order'] < 0:
            problems.append('%s: iPlacementOrder %d - not a map resource' % (d['type'], d['order']))
    if problems:
        for p in problems:
            print('PROBLEM: ' + p)
        return 1
    changed = gen_python(lodes)
    gen_xml()
    gen_fixture(br)
    print('gen_ba: %d resources read from BR (%s ... %s); HzFirmament.LODES %s; XML, GameText (%d keys), art_BA.tsv, '
          'fixture written' % (len(lodes), lodes[0], lodes[-1], 'rewritten' if changed else 'unchanged', len(TEXTS)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
