# -*- coding: utf-8 -*-
"""gen_su.py - batch SU (round 16 "Sunward"): the texts of the Swarm tab.

Writes ONLY inside content\\r16\\staging\\SU:
  XML\\GameText\\Modules\\Horizons\\Horizons_SU_CIV4GameText.xml   every TXT_KEY_HZ_SU_* of HzSunwardScreen.py
All texts are ASCII and carry no percent sign (numbers with "%" are built in Python and passed as %s arguments).

    python gen_su.py            write
    python gen_su.py --check    write nothing; exit 1 if the file would change or a key the screen names is missing
Python 3.11.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SU = os.path.normpath(os.path.join(HERE, '..'))
SCREEN = os.path.join(SU, 'Python', 'Contrib', 'HzSunwardScreen.py')
TXT = os.path.join(SU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SU_CIV4GameText.xml')

TEXTS = [
    ('TXT_KEY_HZ_SU_ABSENT', 'The ledger of the swarm (HzSunward) is not available: there is nothing to show.'),
    ('TXT_KEY_HZ_SU_BROKEN', 'This page could not be drawn. The error was written to PythonErr.log.'),
    ('TXT_KEY_HZ_SU_NONE', 'No empire has begun to build around the Sun yet. The swarm opens with Mercury Disassembly '
     '(the quarries) and Swarm Orchestration (the collector fields and the beam).'),
    ('TXT_KEY_HZ_SU_SCANNING', 'The stations around the Sun are still being surveyed: the places for collector fields '
     'will be known in a few turns.'),
    ('TXT_KEY_HZ_SU_DORMANT', 'This map has no Sun with room for a swarm around it. Here the Dyson Swarm victory needs '
     'only the Dyson Swarm Coordinator, as it did before.'),
    # review r16-rev-py: a game without random events has no pulse, so no record (SW decision 16.1)
    ('TXT_KEY_HZ_SU_NO_EVENTS', 'Random events are switched off in this game, so no swarm can be built around the Sun. '
     'The Dyson Swarm Coordinator carries the Swarm Keystone by itself.'),
    ('TXT_KEY_HZ_SU_CAPTION', 'The Sun and the places around it, north up. A grey dot is an open berth, a coloured '
     'square a collector field in its builder\'s colour (light grey: an empire we have not met, or one that has '
     'fallen), a white frame a city, a dark cross a place that is not free.'),
    ('TXT_KEY_HZ_SU_STAGE', 'Stage %d1 of 5: %s2'),
    ('TXT_KEY_HZ_SU_STAGE_NONE', 'No collector field yet'),
    ('TXT_KEY_HZ_SU_THRESHOLDS', 'Fields for each stage: %s1.'),
    ('TXT_KEY_HZ_SU_FIELDS', '%d1 collector fields of %d2 places; %d3 berths open.'),
    ('TXT_KEY_HZ_SU_FORECAST', 'At the pace of the last %d1 turns: %s2 in about %d3 turns.'),
    ('TXT_KEY_HZ_SU_FORECAST_NONE', 'No field was laid in the last %d1 turns: no forecast.'),
    ('TXT_KEY_HZ_SU_ENTIRE', 'The swarm is entire.'),
    ('TXT_KEY_HZ_SU_KEY_OWN', 'The Swarm Keystone is set in our capital.'),
    ('TXT_KEY_HZ_SU_KEY_OTHER', 'The Swarm Keystone is held by %s1.'),
    ('TXT_KEY_HZ_SU_KEY_UNKNOWN', 'The Swarm Keystone is held by an unknown power.'),
    ('TXT_KEY_HZ_SU_KEY_WAIT', 'The Swarm Keystone waits for an empire that holds a quarter of the places, or for the '
     'last berth.'),
    ('TXT_KEY_HZ_SU_MASS_HEAD', 'Our mass'),
    ('TXT_KEY_HZ_SU_MASS', 'Stock %d1 of %d2, %s3 a turn. Quarries: %d4 new, %d5 deep, %d6 hollowed. Enough for %d7 '
     'Cohorts (%d8 mass each).'),
    ('TXT_KEY_HZ_SU_NO_PART', 'Our empire has no part in the swarm yet: Mercury Disassembly opens the quarries, Swarm '
     'Orchestration the fields and the beam.'),
    ('TXT_KEY_HZ_SU_DIAL_HEAD', 'The beam: %d1 points from our share of the swarm, set in eighths'),
    # patch 16.1 (decision 28.4): beam points follow the share of the places
    ('TXT_KEY_HZ_SU_SHARE_RULE', 'Beam points follow the share of the places that an empire holds: the whole swarm '
     'would send %d1 points at this stage, around a Sun of any size.'),
    ('TXT_KEY_HZ_SU_GIVES_RESEARCH', '+%s1 research in the capital, +%s2 in every city'),
    ('TXT_KEY_HZ_SU_GIVES_INDUSTRY', '+%s1 hammers and +%s2 production in every space city'),
    ('TXT_KEY_HZ_SU_GIVES_SAILS', 'each of our flights gains %s1 of a turn every turn'),
    ('TXT_KEY_HZ_SU_GIVES_MIRRORS', '+%s1 on the stages of Mars and Venus'),
    ('TXT_KEY_HZ_SU_GIVES_NOTHING', 'nothing yet'),
    ('TXT_KEY_HZ_SU_DIAL_HINT', '[-] and [+] move one eighth. A plus takes it from the largest other use, a minus gives '
     'it to research (from research: to industry). The markers change at once.'),
    ('TXT_KEY_HZ_SU_OWNERS_HEAD', 'Empires at the Sun'),
    ('TXT_KEY_HZ_SU_COL_EMPIRE', 'Empire'),
    ('TXT_KEY_HZ_SU_COL_FIELDS', 'Fields'),
    ('TXT_KEY_HZ_SU_COL_SHARE', 'Share'),
    ('TXT_KEY_HZ_SU_COL_BEAM', 'Beam'),
    ('TXT_KEY_HZ_SU_US', '%s1 (us)'),
    ('TXT_KEY_HZ_SU_UNKNOWN', 'unknown powers'),
    ('TXT_KEY_HZ_SU_NOBODY', 'fallen empires'),
    ('TXT_KEY_HZ_SU_NO_FIELDS', 'No collector field has been laid yet.'),
    ('TXT_KEY_HZ_SU_MORE', 'and %d1 more'),
]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text_xml():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch SU (round 16 Sunward): the texts of Contrib/HzSunwardScreen.py (the Swarm tab). '
           'Generated by HorizonsDev/content/r16/staging/SU/_work/gen_su.py. -->',
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in TEXTS:
        out.append('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>' % (k, esc(v)))
    out.append('</Civ4GameText>')
    return '\n'.join(out) + '\n'


def main():
    check = '--check' in sys.argv
    bad = [k for k, v in TEXTS if '%' in v.replace('%d', '').replace('%s', '') or not v.isascii()]
    have = set(k for k, v in TEXTS)
    missing = []
    if os.path.exists(SCREEN):
        for k in sorted(set(re.findall(r'TXT_KEY_HZ_SU_\w+', open(SCREEN, encoding='utf-8').read()))):
            if k not in have:
                missing.append(k)
    text = text_xml()
    cur = open(TXT, encoding='utf-8').read() if os.path.exists(TXT) else None
    changed = cur != text
    if changed and not check:
        os.makedirs(os.path.dirname(TXT), exist_ok=True)
        with open(TXT, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    print('gen_su: %s; text keys %d, missing %s, bad %s' % (
        (changed and (check and 'would change' or 'written')) or 'unchanged', len(TEXTS), missing or 'none', bad or 'none'))
    if missing or bad or (check and changed):
        sys.exit(1)


if __name__ == '__main__':
    main()
