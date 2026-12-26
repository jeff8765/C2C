# -*- coding: utf-8 -*-
"""Generator of batch AY (round 6 "Atlas"): the Great Survey - one global, non-recurring decision trigger with two
choices, its texts and its one picture request. The Python it calls is Python/Contrib/HzAtlas.py (hand-written) and the
wrappers that apply_core_patch_ay.py appends to CvRandomEventInterface.py.

    python gen_ay.py        writes Modules/Horizons/Horizons_AY_CIV4EventTriggerInfos.xml, ..._CIV4EventInfos.xml,
                            XML/GameText/Modules/Horizons/Horizons_AY_CIV4GameText.xml and art_AY.tsv
"""
import os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
AY = os.path.dirname(HERE)

# ------------------------------------------------------------------------------------------------ the one table
TRIGGER = 'EVENTTRIGGER_HZ_GREAT_SURVEY'
ART_ID = 'hz_great_survey'
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
# names of the Python functions in CvRandomEventInterface.py (wrappers added by apply_core_patch_ay.py)
PY_CANDO_TRIGGER = 'hzAtlasCanDoSurvey'
PY_CANDO_COMMISSION = 'hzAtlasCanCommission'
PY_CALLBACK = 'hzAtlasDoSurvey'
PY_HELP = 'hzAtlasSurveyHelp'

EVENTS = [
    # (Type, text, python tags in schema order) - in the order the popup shows them: 1, 3, 2
    ('EVENT_HZ_GREAT_SURVEY_1',
     'Commission the survey: new natural wonders appear on wild, unimproved plots of this world, some in lands not '
     'yet explored.',
     [('PythonCallback', PY_CALLBACK), ('PythonCanDo', PY_CANDO_COMMISSION), ('PythonHelp', PY_HELP)]),
    # the same three Python entry points; HzAtlas tells the choices apart by the event id (argsList[0])
    ('EVENT_HZ_GREAT_SURVEY_3',
     'Commission the Great Survey, and set worked land aside as reserves.',
     [('PythonCallback', PY_CALLBACK), ('PythonCanDo', PY_CANDO_COMMISSION), ('PythonHelp', PY_HELP)]),
    ('EVENT_HZ_GREAT_SURVEY_2',
     'Leave the maps as they are.',
     []),
]

TEXTS = [
    # popup body: era-neutral (a tribe of the first age and a spacefaring empire both read it naturally)
    ('TXT_KEY_EVENT_TRIGGER_HZ_GREAT_SURVEY_1',
     'Travellers come home with tales of marvels in the wild places: stone that stands like towers above the plain, '
     'water that thunders over a cliff, ground that steams and smokes, colours no painter has mixed. No two tellers '
     'agree on where these places lie, and some are said to be in lands none of our people has ever seen. Shall our '
     'chroniclers gather every account and set these wonders on the maps? Whatever we decide holds for the whole '
     'world: no other nation will be asked.'),
] + [('TXT_KEY_' + t[0], t[1]) for t in EVENTS] + [
    # PythonHelp of choice 1 (HzAtlas.getSurveyHelp): %d1 = how many could be placed now (an upper bound)
    ('TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP',
     'Natural wonders the survey can chart: up to %d1, each on a wild plot with no resource, city, road or '
     'improvement and no other natural wonder within two plots. Those in lands we have not explored show themselves '
     'when our explorers find them.'),
    # PythonHelp of choice 3: %d1 = open plots and reserves together (an upper bound)
    ('TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP',
     'Natural wonders the survey can chart: up to %d1. Where no open land is left, a worked or wooded plot - in our '
     'land or another nation\'s - becomes a reserve: its improvement is removed and its woods are cleared; roads stay. '
     'Never a resource, a city or an occupied plot.'),
    # messages of HzAtlas.doSurvey
    ('TXT_KEY_HZ_ATLAS_SURVEY_DONE_RESERVES',
     'The Great Survey is complete. New natural wonders on the maps: %d1 (%d2 in lands we know). Set aside as reserves: '
     '%d3 plots of worked land and %d4 of woodland. The others wait for our explorers.'),
    ('TXT_KEY_HZ_ATLAS_SURVEY_DONE',
     'The Great Survey is complete. New natural wonders on the maps: %d1 (%d2 in lands we know); the others wait '
     'for our explorers.'),
    ('TXT_KEY_HZ_ATLAS_SURVEY_NONE',
     'The Great Survey is complete, but the surveyors found no wild place left to chart.'),
    ('TXT_KEY_HZ_ATLAS_CHARTED',
     'Set on our maps by the Great Survey: %s1.'),
]

ART = [
    (ART_ID, 'event', 'Chronicler charting distant marvels',
     'A chronicler\'s table seen from above at a slight angle: a large hand-drawn map, half finished, with small '
     'sketches of marvels in its margins - a tall rock pillar, a waterfall, a steaming spring, a striped red '
     'mountain. A traveller\'s staff and dusty sandals beside it, an oil lamp, ink and a brush; warm lamplight, no '
     'writing that can be read, nothing that dates it to one age.'),
]

HEAD = "<?xml version='1.0' encoding='UTF-8'?>\n"
NOTE = ('<!-- Horizons module, batch AY (round 6 Atlas): the Great Survey - a once-per-game decision that puts the '
        'Horizons natural wonders into a game or scenario map that has none. Python: Contrib/HzAtlas.py via the '
        'hzAtlas* wrappers in CvRandomEventInterface.py. Generated by HorizonsDev/staging/AY/_work/gen_ay.py. -->\n')


def trigger_xml():
    o = [HEAD, NOTE, '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n',
         '\t<EventTriggerInfos>\n', '\t\t<EventTriggerInfo>\n']
    a = o.append
    a('\t\t\t<Type>%s</Type>\n' % TRIGGER)
    a('\t\t\t<TriggerTexts>\n\t\t\t\t<TriggerText>\n')
    a('\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_HZ_GREAT_SURVEY_1</Text>\n\t\t\t\t\t<Era>NONE</Era>\n')
    a('\t\t\t\t</TriggerText>\n\t\t\t</TriggerTexts>\n')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>\n' % ART_ID)
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>\n')
    a('\t\t\t<iWeight>-1</iWeight>\n')
    a('\t\t\t<Events>\n')
    for t, _, _ in EVENTS:
        a('\t\t\t\t<Event>%s</Event>\n' % t)
    a('\t\t\t</Events>\n')
    a('\t\t\t<bRecurring>0</bRecurring>\n')
    a('\t\t\t<bGlobal>1</bGlobal>\n')
    a('\t\t\t<bShowPlot>0</bShowPlot>\n')
    a('\t\t\t<PythonCanDo>%s</PythonCanDo>\n' % PY_CANDO_TRIGGER)
    a('\t\t</EventTriggerInfo>\n\t</EventTriggerInfos>\n</Civ4EventTriggerInfos>\n')
    return ''.join(o)


def events_xml():
    o = [HEAD, NOTE, '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n',
         '\t<EventInfos>\n']
    a = o.append
    for t, _, py in EVENTS:
        a('\t\t<EventInfo>\n')
        a('\t\t\t<Type>%s</Type>\n' % t)
        a('\t\t\t<Description>TXT_KEY_%s</Description>\n' % t)
        # bGlobal on the event too: every civilization then holds the occurred event, so a civilization that enters
        # the game later (Revolution) also finds the trigger fired (CvPlayer::initInGame) even if the chooser is gone
        a('\t\t\t<bGlobal>1</bGlobal>\n')
        for tag, val in py:
            a('\t\t\t<%s>%s</%s>\n' % (tag, val, tag))
        a('\t\t\t<Button>%s</Button>\n' % BUTTON)
        a('\t\t\t<iAIValue>1</iAIValue>\n')
        a('\t\t</EventInfo>\n')
    a('\t</EventInfos>\n</Civ4EventInfos>\n')
    return ''.join(o)


def text_xml():
    o = [HEAD, '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
               'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n']
    for k, v in TEXTS:
        o.append('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (k, escape(v)))
    o.append('</Civ4GameText>\n')
    return ''.join(o)


def art_tsv():
    rows = ['id\tkind\tsubject\tbrief']
    for r in ART:
        rows.append('\t'.join(r))
    return '\n'.join(rows) + '\n'


def write(rel, text):
    path = os.path.join(AY, rel.replace('/', os.sep))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)
    print('wrote %s' % rel)


def main():
    for k, v in TEXTS:
        assert all(ord(c) < 128 for c in v), k
        for bad in '<>&':
            assert bad not in v, (k, bad)
        assert '%' not in v.replace('%d1', '').replace('%d2', '').replace('%d3', '').replace('%d4', '').replace('%s1', ''), k
    write('Modules/Horizons/Horizons_AY_CIV4EventTriggerInfos.xml', trigger_xml())
    write('Modules/Horizons/Horizons_AY_CIV4EventInfos.xml', events_xml())
    write('XML/GameText/Modules/Horizons/Horizons_AY_CIV4GameText.xml', text_xml())
    write('art_AY.tsv', art_tsv())


if __name__ == '__main__':
    main()
