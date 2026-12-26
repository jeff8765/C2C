# -*- coding: utf-8 -*-
"""Generator of batch LG (round 11 "Grandeur"): THE one table of the batch and everything written from it.

    python staging/LG/_work/gen_lg.py            write the files below and print / log the report
    python staging/LG/_work/gen_lg.py --check    write nothing; exit 1 if a written file would change
    Any PROBLEM (a row that would be left out of a table) makes a normal run REFUSE: nothing is written but the log,
    exit 2 (review LG 2026-11-28 - a dropped story would never fire, a silently short table is worse than none).

Writes (under staging/LG):
  Python/Contrib/HzGrandeurData.py                       CAPSTONES, STORIES, PROSPECT (read by HzGrandeur.py)
  Modules/Horizons/Horizons_LG_CIV4EventTriggerInfos.xml EVENTTRIGGER_HZ_LG_PULSE (iWeight -1, PythonCanDo hzGrandeurPulse,
                                                         OrPreReqs = the live column-25 technologies)
                                                         + EVENTTRIGGER_HZ_LG_SURVEYORS (the one question, round 9's
                                                         form: bGlobal, not recurring, iWeight -1, PythonCanDo
                                                         hzGrandeurCanAsk, the same OrPreReqs)
  Modules/Horizons/Horizons_LG_CIV4EventInfos.xml        EVENT_HZ_LG_PULSE_1 (inert: the trigger never fires),
                                                         EVENT_HZ_LG_SURVEYORS_1 / _2 (send / not now)
  XML/GameText/Modules/Horizons/Horizons_LG_CIV4GameText.xml   the proclamation, the prospectors' lines, one name per thread
  _work/gen_lg.log                                       the report

Reads (read-only):
  CAPSTONES  round 7: <mod>/Assets/Python/Contrib/HzCrescendoData.py CAPSTONES_R7 (batch, Type) + the thread names of
             content/ROUND7_GUIDE.md; round 8: CAPSTONES_R8 + content/ROUND8_GUIDE.md; round 11: every staged thread batch
             of content/r11/BATCHES_R11.tsv (group "thread") with its BUILDING_HZ_CAPSTONE_<WORD> in
             staging/<B>/Modules/Horizons/Horizons_<B>_CIV4BuildingInfos.xml, the name from the registry's title.
             Rounds 7 / 8: every Type must stand in the installed module XML (<mod>/Assets/Modules/Horizons).
  STORIES    staging/EA|EB|EC/stories_<B>.tsv (header: trigger era rank thread tech) - zero to three files; each row is
             checked against the batch's staged trigger XML when it exists (PythonCanDo hzGrandeurStoryTurn, iWeight -1).
             Ranks: EA 0 1, EB 2 3, EC 4 5 (DECISIONS_R11 11); a batch that writes 0 / 1 is moved to its own pair.
  PROSPECT   staging/WM/prospect_WM.tsv (header with at least "type"; the guarantee from WM's column
             "first_copy_guarantee" - "yes ..." = rule human, else none - or from a column "first" = human | none, default
             none; WM's "spread" rule is the module's own, for every row) - absent: an empty table (the prospectors then
             do nothing). Checked against staging/WM's bonus XML when it is staged.
  OrPreReqs  content/r11/research/save_techs.tsv: the enabled technologies of live column 25 (DECISIONS_R11 3).
"""
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
LG = os.path.dirname(HERE)
STAGING = os.path.dirname(LG)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
R11 = os.path.join(HZ, 'content', 'r11')

OUT_DATA = os.path.join(LG, 'Python', 'Contrib', 'HzGrandeurData.py')
OUT_TRIG = os.path.join(LG, 'Modules', 'Horizons', 'Horizons_LG_CIV4EventTriggerInfos.xml')
OUT_EVT = os.path.join(LG, 'Modules', 'Horizons', 'Horizons_LG_CIV4EventInfos.xml')
OUT_TXT = os.path.join(LG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LG_CIV4GameText.xml')
OUT_LOG = os.path.join(HERE, 'gen_lg.log')

STORY_BATCHES = (('EA', 0), ('EB', 2), ('EC', 4))
STORY_HOOK = 'hzGrandeurStoryTurn'
PULSE_HOOK = 'hzGrandeurPulse'
FIRST_RULES = ('human', 'none')
ASK_ART = 'Art/Event_Images/Horizons/hz_lg_surveyors.dds'   # requested in art_LG.tsv
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

REPORT = []
PROBLEMS = []


def say(line):
    REPORT.append(line)


def problem(line):
    PROBLEMS.append(line)
    REPORT.append('PROBLEM: ' + line)


def tsv_rows(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def xml_entries(path, kind):
    """[(Type, element)] of the <kind> entries of an XML file (comments ignored by the parser)."""
    out = []
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as e:
        problem('%s: cannot be read (%s)' % (os.path.relpath(path, HZ), e))
        return out
    for el in root.iter():
        if el.tag.rsplit('}', 1)[-1] == kind:
            for c in el:
                if c.tag.rsplit('}', 1)[-1] == 'Type' and (c.text or '').strip():
                    out.append(((c.text or '').strip(), el))
                    break
    return out


def child_text(el, name):
    for c in el:
        if c.tag.rsplit('}', 1)[-1] == name:
            return (c.text or '').strip()
    return None


def installed_buildings():
    """{Type} of every BuildingInfo in the installed Horizons module."""
    out = set()
    d = os.path.join(ASSETS, 'Modules', 'Horizons')
    for f in sorted(os.listdir(d)):
        if f.lower().endswith('buildinginfos.xml') and not f.lower().startswith('zdepend'):
            for t, el in xml_entries(os.path.join(d, f), 'BuildingInfo'):
                out.add(t)
    return out


def guide_names(path, codes):
    """{batch code: thread name ("the Loom")} from the thread table of a round guide."""
    out = {}
    for line in open(path, encoding='utf-8'):
        m = re.match(r'^\| ([A-Z]{2}) \| (the [A-Za-z ]+?) \|', line)
        if m and m.group(1) in codes:
            out[m.group(1)] = m.group(2)
    return out


def word_of(name):
    """'the Loom' -> 'LOOM' (the key word of a thread's text)."""
    return re.sub(r'[^A-Z]', '_', name[4:].upper())


# ------------------------------------------------------------------------------------------------ the tables
def capstones():
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.join(ASSETS, 'Python', 'Contrib'))
    try:
        import HzCrescendoData as CD
    finally:
        sys.path.pop(0)
    live = installed_buildings()
    rows = []
    # round 7
    codes7 = [b for b, t in CD.CAPSTONES_R7]
    names7 = guide_names(os.path.join(HZ, 'content', 'ROUND7_GUIDE.md'), codes7)
    for b, t in CD.CAPSTONES_R7:
        if b not in names7:
            problem('round 7: no thread name for batch %s in ROUND7_GUIDE.md' % b)
            continue
        if t not in live:
            problem('round 7: %s is not in the installed module' % t)
        rows.append((t, names7[b], 7, b))
    # round 8: BUILDING_HZ_CAPSTONE_<WORD>, the name from the guide table whose word matches
    allr8 = guide_names(os.path.join(HZ, 'content', 'ROUND8_GUIDE.md'),
                        set(re.findall(r'^\| (C[A-Z]) \|', open(os.path.join(HZ, 'content', 'ROUND8_GUIDE.md'),
                                                                  encoding='utf-8').read(), re.M)))
    byword8 = dict((word_of(n), (b, n)) for b, n in allr8.items())
    for t in CD.CAPSTONES_R8:
        w = t[len('BUILDING_HZ_CAPSTONE_'):]
        if w not in byword8:
            problem('round 8: no thread of ROUND8_GUIDE.md is called "the %s"' % w.title())
            continue
        if t not in live:
            problem('round 8: %s is not in the installed module' % t)
        rows.append((t, byword8[w][1], 8, byword8[w][0]))
    # round 11: the staged thread batches
    reg = tsv_rows(os.path.join(R11, 'BATCHES_R11.tsv'))
    n11 = 0
    for r in reg:
        b = (r.get('code') or '').strip()
        if (r.get('group') or '').strip() != 'thread' or (r.get('status') or '').strip().lower() == 'dropped':
            continue
        name = (r.get('title') or '').strip()
        if not name.startswith('the '):
            problem('round 11: batch %s has no thread title "the ..." in BATCHES_R11.tsv' % b)
            continue
        t = 'BUILDING_HZ_CAPSTONE_' + word_of(name)
        f = os.path.join(STAGING, b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
        if not os.path.isfile(f):
            say('round 11: batch %s (%s) has no staged building file yet - %s listed anyway (skipped in a game '
                'without it)' % (b, name, t))
        else:
            types = [x for x, el in xml_entries(f, 'BuildingInfo')]
            if t not in types:
                caps = [x for x in types if x.startswith('BUILDING_HZ_CAPSTONE_')]
                problem('round 11: batch %s stages no %s (its capstones: %s)' % (b, t, ', '.join(caps) or 'none'))
                continue
        rows.append((t, name, 11, b))
        n11 += 1
    words = {}
    for t, name, rnd, b in rows:
        w = word_of(name)
        if w in words:
            problem('thread word %s used twice (%s, %s)' % (w, words[w], t))
        words[w] = t
    say('capstones: %d of round 7, %d of round 8, %d of round 11 (%d in all)' % (
        len([r for r in rows if r[2] == 7]), len([r for r in rows if r[2] == 8]), n11, len(rows)))
    return rows


def era_of(cell, trigger):
    s = (cell or '').strip().upper()
    m = re.match(r'^E?(\d{1,2})$', s)
    if m:
        return int(m.group(1))
    m = re.search(r'_E(\d\d)_', trigger)
    if m:
        return int(m.group(1))
    return None


def stories():
    table = {}
    seen = {}
    found = []
    for b, base in STORY_BATCHES:
        p = os.path.join(STAGING, b, 'stories_%s.tsv' % b)
        trig = {}
        tf = os.path.join(STAGING, b, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % b)
        if os.path.isfile(tf):
            for t, el in xml_entries(tf, 'EventTriggerInfo'):
                trig[t] = el
        hooked = sorted(t for t, el in trig.items() if child_text(el, 'PythonCanDo') == STORY_HOOK)
        if not os.path.isfile(p):
            say('stories: %s - no stories_%s.tsv yet' % (b, b))
            # review LG: a staged story that calls the pacer but has no row is never fired by the pacer - say so loudly
            for t in hooked:
                problem('stories %s: %s calls %s but %s has no stories_%s.tsv - it would never fire'
                        % (b, t, STORY_HOOK, b, b))
            continue
        found.append(b)
        if not trig:
            say('stories: %s has no staged trigger file yet - its rows are not checked against XML' % b)
        rows = tsv_rows(p)
        listed = set()
        n = 0
        for r in rows:
            t = (r.get('trigger') or '').strip()
            if not t:
                continue
            listed.add(t)
            era = era_of(r.get('era'), t)
            try:
                rank = int((r.get('rank') or '').strip())
            except ValueError:
                problem('stories %s: %s has no rank' % (b, t))
                continue
            if rank in (0, 1) and base > 0:
                rank += base
            if rank not in (base, base + 1):
                problem('stories %s: %s has rank %d - batch %s owns ranks %d and %d' % (b, t, rank, b, base, base + 1))
                continue
            if era is None or not 1 <= era <= 10:
                problem('stories %s: %s has no era 1-10' % (b, t))
                continue
            if t in table:
                problem('stories %s: %s listed twice' % (b, t))
                continue
            if (era, rank) in seen:
                problem('stories %s: era %d rank %d taken by %s and %s' % (b, era, rank, seen[(era, rank)], t))
                continue
            if trig:
                el = trig.get(t)
                if el is None:
                    problem('stories %s: %s is not in %s' % (b, t, os.path.basename(tf)))
                else:
                    if child_text(el, 'PythonCanDo') != STORY_HOOK:
                        problem('stories %s: %s has PythonCanDo %r, not %s' % (b, t, child_text(el, 'PythonCanDo'),
                                                                               STORY_HOOK))
                    if child_text(el, 'iWeight') != '-1':
                        problem('stories %s: %s has iWeight %r, not -1' % (b, t, child_text(el, 'iWeight')))
            seen[(era, rank)] = t
            table[t] = (era, rank)
            n += 1
        for t in hooked:
            if t not in listed:
                problem('stories %s: %s calls %s but has no row in stories_%s.tsv - it would never fire'
                        % (b, t, STORY_HOOK, b))
        per_era = {}
        for t, (e, rk) in table.items():
            if rk in (base, base + 1):
                per_era[e] = per_era.get(e, 0) + 1
        short = [e for e in range(1, 11) if per_era.get(e, 0) != 2]
        say('stories: %s - %d rows%s' % (b, n, (short and '; eras without exactly two: %s' % short) or
                                         '; two per era in all ten eras'))
    say('stories: %d of the three files present (%s), %d stories in the table' % (len(found), ' '.join(found) or
                                                                                 'none', len(table)))
    return table


def prospect():
    p = os.path.join(STAGING, 'WM', 'prospect_WM.tsv')
    if not os.path.isfile(p):
        say('prospect: staging/WM/prospect_WM.tsv not there yet - empty table (the prospectors do nothing)')
        return []
    bon = {}
    d = os.path.join(STAGING, 'WM', 'Modules', 'Horizons')
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().endswith('_civ4bonusinfos.xml') and not f.lower().startswith('zdepend'):
                for t, el in xml_entries(os.path.join(d, f), 'BonusInfo'):
                    bon[t] = el
    out = []
    for r in tsv_rows(p):
        keys = dict((k.strip().lower(), v) for k, v in r.items() if k)
        t = (keys.get('type') or '').strip()
        if not t or t.startswith('#'):
            continue
        if 'first_copy_guarantee' in keys:
            # WM's column: "yes, where honest: ..." -> the human player's extra copy; anything else -> none
            rule = 'none'
            if (keys.get('first_copy_guarantee') or '').strip().lower().startswith('yes'):
                rule = 'human'
        else:
            rule = (keys.get('first') or 'none').strip().lower() or 'none'
        if rule not in FIRST_RULES:
            problem('prospect: %s has guarantee rule %r (allowed: %s)' % (t, rule, ', '.join(FIRST_RULES)))
            continue
        if bon:
            el = bon.get(t)
            if el is None:
                problem('prospect: %s is not a BonusInfo of staging/WM' % t)
                continue
            po = child_text(el, 'iPlacementOrder')
            if po is None or int(po) < 0:
                problem('prospect: %s has iPlacementOrder %r - not a map resource, the prospectors would skip it'
                        % (t, po))
        if t in [x for x, y in out]:
            problem('prospect: %s listed twice' % t)
            continue
        out.append((t, rule))
    say('prospect: %d resources from prospect_WM.tsv%s' % (len(out), (not bon and ' (no staged WM bonus XML to check '
                                                                       'them against)') or ''))
    return out


def col25_techs():
    rows = tsv_rows(os.path.join(R11, 'research', 'save_techs.tsv'))
    out = [r['Type'] for r in rows if r.get('iGridX') == '25' and r.get('enabled') == '1']
    if not out:
        problem('no enabled technology of column 25 in save_techs.tsv')
    say('pulse trigger: OrPreReqs = the %d enabled technologies of live column 25 (%s)' % (len(out), ', '.join(out)))
    return out


# ------------------------------------------------------------------------------------------------ writers
def data_py(caps, stor, pros):
    L = []
    L.append('## HzGrandeurData.py - GENERATED by HorizonsDev/staging/LG/_work/gen_lg.py - do not edit by hand.')
    L.append('## The tables of HzGrandeur.py (round 11 "Grandeur", batch LG). Plain Python 2.4.')
    L.append('')
    L.append('# (capstone building Type, text key of its thread name, round) - the order in which a player\'s capstones')
    L.append('# are proclaimed when several wait (rounds 7, 8, 11; inside a round the order of its threads)')
    L.append('CAPSTONES = (')
    for t, name, rnd, b in caps:
        L.append('\t("%s", "TXT_KEY_HZ_LG_THREAD_%s", %d),\t\t# %s %s' % (t, word_of(name), rnd, b, name))
    L.append(')')
    L.append('')
    L.append('# story trigger Type -> (era 1-10, rank 0-5): slot = (8 x rank + STORY_SHIFT) % 48 (DECISIONS_R11 11)')
    L.append('STORIES = {')
    for t in sorted(stor, key=lambda k: (stor[k][0], stor[k][1])):
        L.append('\t"%s": (%d, %d),' % (t, stor[t][0], stor[t][1]))
    L.append('}')
    L.append('')
    L.append('# (map resource Type, guarantee rule "human" / "none") - batch WM\'s prospect_WM.tsv, in its order')
    L.append('PROSPECT = (')
    for t, rule in pros:
        L.append('\t("%s", "%s"),' % (t, rule))
    L.append(')')
    L.append('')
    return '\n'.join(L)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def trig_xml(techs):
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch LG (round 11 Grandeur). THE PULSE: tested every turn for every player that is no '
         'NPC and knows a technology of live column 25 (iWeight -1, OrPreReqs); its PythonCanDo proclaims the Ages of '
         'Glory (a thread capstone: a golden age and a proclamation, messages only) and paces the prospectors of round '
         '11, and always answers False, so it never fires and never opens a popup. THE SURVEYORS\' QUESTION: asked once '
         'per game, to a human player, before any of batch WM\'s resources is placed on a map made before round 11 '
         '(global and not recurring, as round 9\'s EVENTTRIGGER_HZ_LODES_SURVEY; it leaves the turn to round 7\'s and '
         'round 9\'s questions while those may still come). Python: Contrib/HzGrandeur.py through the hzGrandeur* '
         'wrappers in CvRandomEventInterface.py. Generated by '
         'HorizonsDev/staging/LG/_work/gen_lg.py. -->',
         '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
         '\t<EventTriggerInfos>',
         '\t\t<EventTriggerInfo>',
         '\t\t\t<Type>EVENTTRIGGER_HZ_LG_PULSE</Type>',
         '\t\t\t<TriggerTexts>',
         '\t\t\t\t<TriggerText>',
         '\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_HZ_LG_PULSE</Text>',
         '\t\t\t\t\t<Era>NONE</Era>',
         '\t\t\t\t</TriggerText>',
         '\t\t\t</TriggerTexts>',
         '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>',
         '\t\t\t<iWeight>-1</iWeight>',
         '\t\t\t<Events>',
         '\t\t\t\t<Event>EVENT_HZ_LG_PULSE_1</Event>',
         '\t\t\t</Events>',
         '\t\t\t<OrPreReqs>']
    for t in techs:
        L.append('\t\t\t\t<PrereqTech>%s</PrereqTech>' % t)
    L += ['\t\t\t</OrPreReqs>',
          '\t\t\t<bRecurring>0</bRecurring>',
          '\t\t\t<bShowPlot>0</bShowPlot>',
          '\t\t\t<PythonCanDo>%s</PythonCanDo>' % PULSE_HOOK,
          '\t\t</EventTriggerInfo>',
          '\t\t<EventTriggerInfo>',
          '\t\t\t<Type>EVENTTRIGGER_HZ_LG_SURVEYORS</Type>',
          '\t\t\t<TriggerTexts>',
          '\t\t\t\t<TriggerText>',
          '\t\t\t\t\t<Text>TXT_KEY_EVENTTRIGGER_HZ_LG_SURVEYORS</Text>',
          '\t\t\t\t\t<Era>NONE</Era>',
          '\t\t\t\t</TriggerText>',
          '\t\t\t</TriggerTexts>',
          '\t\t\t<EventArt>%s</EventArt>' % ASK_ART,
          '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>',
          '\t\t\t<iWeight>-1</iWeight>',
          '\t\t\t<Events>',
          '\t\t\t\t<Event>EVENT_HZ_LG_SURVEYORS_1</Event>',
          '\t\t\t\t<Event>EVENT_HZ_LG_SURVEYORS_2</Event>',
          '\t\t\t</Events>',
          '\t\t\t<OrPreReqs>']
    for t in techs:
        L.append('\t\t\t\t<PrereqTech>%s</PrereqTech>' % t)
    L += ['\t\t\t</OrPreReqs>',
          '\t\t\t<bRecurring>0</bRecurring>',
          '\t\t\t<bGlobal>1</bGlobal>',
          '\t\t\t<bShowPlot>0</bShowPlot>',
          '\t\t\t<PythonCanDo>hzGrandeurCanAsk</PythonCanDo>',
          '\t\t</EventTriggerInfo>',
          '\t</EventTriggerInfos>',
          '</Civ4EventTriggerInfos>', '']
    return '\n'.join(L)


def evt_xml():
    return '\n'.join([
        "<?xml version='1.0' encoding='UTF-8'?>",
        '<!-- Horizons module, batch LG (round 11 Grandeur): the event of the pulse - never applied, its trigger never '
        'fires - and the two choices of the surveyors\' question (global: the answer holds for every civilization). '
        'Choice 1 records "yes" in Python and the pulse then places WM\'s resources, one a turn; it is greyed when the '
        'map has no ground for any of them. Choice 2 records "no": nothing is placed, the question does not come again. '
        'Generated by HorizonsDev/staging/LG/_work/gen_lg.py. -->',
        '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
        '\t<EventInfos>',
        '\t\t<EventInfo>',
        '\t\t\t<Type>EVENT_HZ_LG_PULSE_1</Type>',
        '\t\t\t<Description>TXT_KEY_EVENT_HZ_LG_PULSE_1</Description>',
        '\t\t\t<Button>%s</Button>' % BUTTON,
        '\t\t\t<iAIValue>1</iAIValue>',
        '\t\t</EventInfo>',
        '\t\t<EventInfo>',
        '\t\t\t<Type>EVENT_HZ_LG_SURVEYORS_1</Type>',
        '\t\t\t<Description>TXT_KEY_EVENT_HZ_LG_SURVEYORS_1</Description>',
        '\t\t\t<bGlobal>1</bGlobal>',
        '\t\t\t<PythonCallback>hzGrandeurDoSend</PythonCallback>',
        '\t\t\t<PythonCanDo>hzGrandeurCanSend</PythonCanDo>',
        '\t\t\t<PythonHelp>hzGrandeurAskHelp</PythonHelp>',
        '\t\t\t<Button>%s</Button>' % BUTTON,
        '\t\t\t<iAIValue>1</iAIValue>',
        '\t\t</EventInfo>',
        '\t\t<EventInfo>',
        '\t\t\t<Type>EVENT_HZ_LG_SURVEYORS_2</Type>',
        '\t\t\t<Description>TXT_KEY_EVENT_HZ_LG_SURVEYORS_2</Description>',
        '\t\t\t<bGlobal>1</bGlobal>',
        '\t\t\t<PythonCallback>hzGrandeurDecline</PythonCallback>',
        '\t\t\t<PythonHelp>hzGrandeurAskHelp</PythonHelp>',
        '\t\t\t<Button>%s</Button>' % BUTTON,
        '\t\t\t<iAIValue>1</iAIValue>',
        '\t\t</EventInfo>',
        '\t</EventInfos>',
        '</Civ4EventInfos>', ''])


TEXTS = [
    ('TXT_KEY_EVENT_TRIGGER_HZ_LG_PULSE', 'The heralds of the ages keep watch over the crafts of the world.'),
    ('TXT_KEY_EVENT_HZ_LG_PULSE_1', 'Let it be proclaimed.'),
    ('TXT_KEY_HZ_LG_AGE_PROCLAIMED', 'The Age of %s1 has begun in %s2.'),
    ('TXT_KEY_HZ_LG_AGE_GOLDEN', 'A golden age of %d1 turns begins.'),
    ('TXT_KEY_HZ_LG_AGE_EXTENDED', 'Our golden age is lengthened by %d1 turns.'),
    ('TXT_KEY_HZ_LG_PROSPECT_NEAR', 'Surveyors report a new source of %s1 near %s2.'),
    ('TXT_KEY_HZ_LG_PROSPECT_LAND', 'Surveyors report a new source of %s1 in our lands.'),
    # the question (WM's recommended wording, notes_WM.md "The running game" 1; round 9's form)
    ('TXT_KEY_EVENTTRIGGER_HZ_LG_SURVEYORS', 'Surveyors and traders bring word of riches no one has marked on our maps: '
     'groves, seeps, shoals and sands. Shall we send them out? Whatever we decide holds for every nation: no other '
     'will be asked.'),
    ('TXT_KEY_EVENT_HZ_LG_SURVEYORS_1', 'Send the surveyors out.'),
    ('TXT_KEY_EVENT_HZ_LG_SURVEYORS_1_HELP', '%d1 kinds of resource will be placed on the map over the coming turns, '
     'never under a city, a farm or a mine; each stays hidden until its revealing technology is known.'),
    ('TXT_KEY_EVENT_HZ_LG_SURVEYORS_1_HELP_NONE', 'This map holds no place for them.'),
    ('TXT_KEY_EVENT_HZ_LG_SURVEYORS_2', 'Not now.'),
    ('TXT_KEY_EVENT_HZ_LG_SURVEYORS_2_HELP', 'The question will not come again, and these resources will not be '
     'placed. Worked land can still turn some of them up over the years.'),
    ('TXT_KEY_HZ_LG_SURVEYORS_SENT', 'The surveyors set out: %d1 kinds of resource will be marked on the map over the '
     'coming turns.'),
]


def txt_xml(caps):
    rows = list(TEXTS)
    for t, name, rnd, b in caps:
        rows.append(('TXT_KEY_HZ_LG_THREAD_%s' % word_of(name), name))
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in rows:
        L += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    L += ['</Civ4GameText>', '']
    return '\n'.join(L)


def main(argv):
    check = '--check' in argv
    caps = capstones()
    stor = stories()
    pros = prospect()
    techs = col25_techs()
    outs = [(OUT_DATA, data_py(caps, stor, pros)), (OUT_TRIG, trig_xml(techs)), (OUT_EVT, evt_xml()),
            (OUT_TXT, txt_xml(caps))]
    for s in [v for k, v in outs]:
        bad = [c for c in s if ord(c) > 127]
        if bad:
            problem('non-ASCII text in an output: %r' % bad[:5])
    # review LG (2026-11-28): a PROBLEM means a row was left out of a table (a story the pacer would then never fire, a
    # capstone that would proclaim no Age, a resource never placed). Nothing is written then - the staged files stay as
    # they were and the run fails loudly, the rows named above - instead of writing a table with silent gaps.
    refuse = bool(PROBLEMS) and not check
    changed = []
    for path, text in outs:
        data = text.encode('ascii', 'replace')
        old = open(path, 'rb').read() if os.path.isfile(path) else None
        if old != data:
            changed.append(os.path.relpath(path, LG))
            if not check and not refuse:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'wb') as f:
                    f.write(data)
    if refuse:
        say('REFUSED: %d PROBLEM(S) above - nothing written (would change: %s); fix the rows named and run again'
            % (len(PROBLEMS), ', '.join(changed) or 'nothing'))
    else:
        say('%s: %s' % ('would change' if check else 'written', ', '.join(changed) or 'nothing (all up to date)'))
    say('PROBLEMS: %d' % len(PROBLEMS))
    text = '\n'.join(REPORT) + '\n'
    sys.stdout.write(text)
    if not check:
        with open(OUT_LOG, 'w', encoding='ascii', errors='replace') as f:
            f.write(text)
    if refuse:
        return 2
    if check and changed:
        return 1
    return 1 if PROBLEMS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
