# -*- coding: utf-8 -*-
"""Batch ST of round 16 "sunward": the 33 marker and effect buildings BUILDING_HZ_SW_* (tools agent, 2026-12-07).

    python -B gen_st.py          writes, under content\\r16\\staging\\ST:
        Modules\\Horizons\\Horizons_ST_CIV4BuildingInfos.xml            33 buildings (27 markers, 6+1 effect buildings)
        Modules\\Horizons\\Horizons_ST_CIV4ArtDefines_Building.xml      33 own art defines naming 7 buttons
        XML\\GameText\\Modules\\Horizons\\Horizons_ST_CIV4GameText.xml   99 texts (name, Civilopedia, strategy)
        _work\\art_ST.tsv                                              7 button requests (6 shared + First Field)

Input (read at run time): content\\r16\\plan\\items_r16.tsv, the 33 ST rows (Type, name, effect). Values come from
CONTENT_PLAN_R16 section D and the rows' effect column; every number is in the tables below. Never hand-edit the XML.

Shape: round 15's LK markers (content\\r15\\staging\\LK\\_work\\gen_lk.py): iCost -1, no PrereqTech, bNeverCapture 1,
bNukeImmune 1, fVisibilityPriority 1, own art defines (round 13 DT form; HZ\\art\\build_art.py own_building_defines()
then writes the buttons but no second define). Markers sit in the capital wherever it is (LK's eight map categories,
EARTH included); the two effect buildings (Beam Receiver, Collector Feedstock) name EXACTLY the seven space map
categories of the Swarm Rigger, so CvCity::setFreeBuilding never gives them to an Earth city. No "+N from every X"
tag (GlobalBuildingExtraCommerces). Positional lists: Commerce = gold, research, culture, espionage; Yield = food,
production, commerce.

Name change against the plan: the five stage names carry a colon in items_r16.tsv ("The Sun's Swarm: Glitter"); the
game cuts a building name at a colon (R13-COLON), so they are written with a dash (NAME_FIX). Noted in
content\\r16\\INTERFACE_CHANGES_R16.md 2026-12-07.
"""
import csv
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.dirname(HERE)
R16 = os.path.dirname(os.path.dirname(ST))
PLAN = os.path.join(R16, 'plan', 'items_r16.tsv')
MOD_DIR = os.path.join(ST, 'Modules', 'Horizons')
TXT_DIR = os.path.join(ST, 'XML', 'GameText', 'Modules', 'Horizons')
P = 'BUILDING_HZ_SW_'

MARKER_CATS = ('EARTH', 'CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'SOLAR_SYSTEM', 'JOVIAN', 'TITANIC')   # LK / DV
SPACE_CATS = ('CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'SOLAR_SYSTEM', 'TITANIC')   # the Swarm Rigger

# ---- numbers (CONTENT_PLAN_R16 section D; items_r16.tsv effect column) ---------------------------------------------
FIRST_FIELD_CULTURE = 50          # +50 culture in the capital
RESEARCH_FLAT = 600               # research in the capital per point
RESEARCH_PCT_PER = 4              # +1 percent research in every city per 4 points
INDUSTRY_FLAT = 80                # hammers per unit in every space city (1 unit = 4 points)
INDUSTRY_PCT = 1                  # percent production per unit
MIRROR_PCT = 5                    # percent on round 12's M1 M2 V1 V2 per unit (1 unit = 8 points); Python reads it
R_BITS = (1, 2, 4, 8, 16, 32, 64, 128)
I_BITS = (1, 2, 4, 8, 16, 32)
M_BITS = (1, 2, 4, 8, 16)
STAGES = ('Glitter', 'Arcs', 'Rings', 'The Veil', 'The Swarm Entire')
NAME_FIX = dict((P + 'STAGE_%d' % (i + 1), ("The Sun's Swarm: %s" % s, "The Sun's Swarm - %s" % s))
                for i, s in enumerate(STAGES))

BUTTON = {'first': 'hz_sw_first_field', 'stage': 'hz_sw_stage', 'beam_r': 'hz_sw_beam_research',
          'beam_i': 'hz_sw_beam_industry', 'receiver': 'hz_sw_receiver', 'beam_m': 'hz_sw_beam_mirror',
          'feed': 'hz_sw_feedstock'}
ADVISOR = {'first': 'ADVISOR_CULTURE', 'stage': 'ADVISOR_SCIENCE', 'beam_r': 'ADVISOR_SCIENCE',
           'beam_i': 'ADVISOR_ECONOMY', 'receiver': 'ADVISOR_ECONOMY', 'beam_m': 'ADVISOR_GROWTH',
           'feed': 'ADVISOR_ECONOMY'}

# ---- texts (truth rule: no FTL, no aliens, no living private person or brand; ASCII; no percent sign) --------------
WORD = {1: 'one', 2: 'two', 4: 'four', 8: 'eight', 16: 'sixteen', 32: 'thirty-two', 64: 'sixty-four',
        128: 'one hundred and twenty-eight'}

PEDIA_FIRST = (
    'The first collector field of your people now rides its own orbit about the Sun: a loose film of thin reflecting '
    'sheets, each held where it is by the balance of sunlight and gravity, each turning light into power and sending '
    'it on. The idea goes back to the physicist Freeman Dyson, who asked in 1960 how a civilization that used the '
    'whole light of its star would look from far away. One field is a small thing against the Sun, yet it is the '
    'first step on that path, and your people took it.')

PEDIA_STAGE = (
    'Between Mercury and the Sun the first collector fields have unfolded, and astronomers everywhere can pick them '
    'out as a faint glint close to the solar disc. This is the swarm\'s first stage, Glitter. Every people that knows '
    'how to direct such fields draws on the same young swarm, whoever launched it, and the beams the fields send on '
    'run at their plain strength. The places round the Sun are few and shared, and the first of them are taken.',

    'About one place in seven around the Sun now holds a collector field, and the fields have begun to line up into '
    'arcs along their shared orbits. Seen from Earth through a solar filter, the arcs cross the disc as thin dark '
    'threads. In this second stage every beam runs a tenth stronger than at the first, for neighbouring fields pass '
    'power to one another and fewer sheets stand idle in a neighbour\'s shadow.',

    'Two places in five are filled, and the arcs have closed into rings of fields round the Sun, each ring tilted to '
    'its own plane so that none shades the next. In this third stage every beam runs a quarter stronger than at the '
    'first. Engineers on every world that shares the swarm now plan their work around the rings\' timetable, as '
    'farmers once planned theirs around the seasons.',

    'Seven places in ten are filled. Seen from another star, the Sun would now look a little fainter in visible light '
    'and a little brighter in the infrared, the very sign Freeman Dyson proposed in 1960 as the mark of a civilization '
    'that uses its star. In this fourth stage every beam runs two fifths stronger than at the first. From Earth the '
    'change is far too small for the eye; only instruments record it.',

    'Nine places in ten are filled, and the swarm is as whole as its builders can make it. A large share of the '
    'Sun\'s light now passes through collector fields before it goes on into space, and their power flows wherever '
    'the beams are aimed. In this last stage every beam runs half again as strong as at the first. The question '
    'Freeman Dyson asked in 1960 now has an answer in your own sky.',
)
# every stage text ends with the same sentence: the stage is the world's, not one people's (markers are cumulative,
# INTERFACE_CHANGES_R16 2026-12-07 r16-py)
STAGE_CLOSE = (' The stage belongs to the whole world, not to one people: whoever fills the places, every people that '
               'knows Swarm Orchestration receives this marker and keeps it.')
PEDIA_STAGE = tuple(x + STAGE_CLOSE for x in PEDIA_STAGE)

PEDIA_BEAM_R = (
    'Power beamed from the swarm reaches the laboratories and computing halls of your capital, where it runs '
    'experiments and machines that no grid on a planet could feed. The beam is counted in points, and the share of '
    'points your dial sends to research is written into a row of markers, one for each power of two. This marker '
    'holds the digit worth %d point%s. It is never built: it appears when the swarm and the dial give it and goes '
    'again when they change, and it moves with the capital.')

PEDIA_BEAM_I = (
    'Power beamed from the swarm to the receiving fields of your space cities, where it drives smelters, presses and '
    'assembly yards. The beam is counted in units of four points, and the units your dial sends to industry are '
    'written into a row of markers in the capital, one for each power of two. This marker holds the digit worth %d '
    'unit%s; while it stands, every space city holds a Beam Receiver of the same size. Space cities use the power to '
    'make what Earth would have to lift out of its deep gravity well. It is never built and moves with the capital.')

PEDIA_RECEIVER = (
    'A field of receiving antennas, spread over a flat stretch of the city\'s ground or a frame beside it, that turns '
    'the swarm\'s microwave beam back into electric power for the city\'s industry. The method is old: in 1975 '
    'engineers at the Goldstone tracking station in California sent microwave power across about one and a half '
    'kilometres to such a rectenna and recovered some thirty kilowatts. This receiver is sized for %d unit%s of the '
    'industry beam and is withdrawn when the beam is turned elsewhere. Earth cities never receive one.')

PEDIA_BEAM_M = (
    'Part of the swarm\'s light, turned by mirror fields onto Mars and Venus, where it warms or shades the ground for '
    'the terraforming works. Hermann Oberth proposed great mirrors in orbit in 1923, and in 1993 the Russian '
    'experiment Znamya 2 unfolded a mirror twenty metres across from a supply ship and swept a spot of reflected '
    'sunlight across Europe at night. This marker holds the digit worth %d unit%s of eight points each; the stages of '
    'the Mars and Venus works read it. It is never built and moves with the capital.')

PEDIA_LEDGER = (
    'The capital\'s ledger of quarried mass: rock cut from Mercury and the small bodies near the Sun, refined into '
    'film, frames and fittings and waiting to be shaped into collector fields. While the stock covers one more '
    'Collector Cohort and a place round the Sun is still open, this marker stands and every space city holds '
    'Collector Feedstock. When the mass runs short or the places are all taken, it goes, and the Cohort cannot be '
    'trained until it returns. The ledger is checked every turn, so the marker follows the stock without any order '
    'from you.')

PEDIA_FEED = (
    'Rolls of reflecting film, folded frames and control units made from quarried mass, staged in the city\'s yards '
    'for the next Collector Cohort. Each sheet is thinner than a hair and must ride the light like a sail: in 2010 '
    'the Japanese probe IKAROS unfolded a square of such film fourteen metres on a side and was pushed by sunlight '
    'alone on its way past Venus. A Cohort can only be trained where feedstock waits. It comes and goes with your '
    'capital\'s ledger; Earth cities never hold it.')

STRATEGY = {
    'first': 'Given in your capital with your first collector field; it brings culture and opens the later stories of '
             'the swarm.',
    'stage': 'Given to every people that knows Swarm Orchestration when the swarm round the Sun reaches this stage; it '
             'has no effect of its own, the stage makes every beam stronger.',
    'beam_r': 'Set by the beam dial, never built. With the other research markers it carries the research your share '
              'of the swarm sends to the capital and to every city.',
    'beam_i': 'Set by the beam dial, never built. While it stands, every space city holds the matching Beam Receiver.',
    'receiver': 'Given free to every space city while the matching Industry Beam stands in your capital; it adds '
                'hammers and a production bonus. Never on Earth.',
    'beam_m': 'Set by the beam dial, never built. It strengthens the mirror and shade stages of the Mars and Venus '
              'terraforming works.',
    'feed': 'A Collector Cohort can only be trained in a city that holds it; it comes and goes with Feedstock on Hand '
            'in your capital.',
}
STRATEGY['ledger'] = ('Held in your capital while your quarried mass covers one more Collector Cohort and a place is '
                      'open; it puts Collector Feedstock into every space city.')

ART_BRIEF = {
    'first': ('First Collector Field (own button)', 'A single square of thin golden reflecting film with a fine frame '
              'grid, tilted towards a large bright Sun at one edge, black space. Gold and white on black; one bold '
              'shape at 48 pixels; no text.'),
    'stage': ('stage marker, shared by the five stages of the swarm', 'The Sun as a bright disc ringed by several thin '
              'glittering arcs of tiny gold flecks at different tilts. Gold and white on deep blue-black; no text.'),
    'beam_r': ('research beam marker, shared by its eight digits', 'A thin straight beam of pale blue light coming in '
               'from the top corner and striking a stylised atom or circuit symbol. Blue and white on dark blue; no '
               'text.'),
    'beam_i': ('industry beam marker, shared by its six digits', 'A thin straight beam of orange light coming in from '
               'the top corner and striking a cog wheel. Orange and steel on dark blue; no text.'),
    'receiver': ('Beam Receiver, shared by its six sizes (space cities only)', 'A grid of many small antenna dipoles '
                 'on a flat rectangular frame seen at an angle, a faint beam arriving from above. Steel grey and pale '
                 'orange on black; no text.'),
    'beam_m': ('mirror beam marker, shared by its five digits', 'A round thin mirror in space reflecting a cone of '
               'sunlight down onto a small red planet. Silver, warm yellow and rust red on black; no text.'),
    'feed': ('Collector Feedstock and Feedstock on Hand, shared', 'A stack of rolled golden film and folded frame '
             'struts in a small open crate, a pale glow behind. Gold and steel on dark blue; no text.'),
}


def tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def plural(n):
    return '' if n == 1 else 's'


def rows():
    """[(Type, name, group, bit, pedia)] in the plan's order of groups."""
    out = [(P + 'FIRST_FIELD', 'First Collector Field', 'first', 0, PEDIA_FIRST)]
    for i, s in enumerate(STAGES):
        out.append((P + 'STAGE_%d' % (i + 1), "The Sun's Swarm - %s" % s, 'stage', i + 1, PEDIA_STAGE[i]))
    for b in R_BITS:
        out.append((P + 'BEAM_R_B%d' % b, 'Research Beam (%d)' % b, 'beam_r', b, PEDIA_BEAM_R % (b, plural(b))))
    for b in I_BITS:
        out.append((P + 'BEAM_I_B%d' % b, 'Industry Beam (%d)' % b, 'beam_i', b, PEDIA_BEAM_I % (b, plural(b))))
        out.append((P + 'RECTENNA_B%d' % b, 'Beam Receiver (%d)' % b, 'receiver', b, PEDIA_RECEIVER % (b, plural(b))))
    for b in M_BITS:
        out.append((P + 'BEAM_M_B%d' % b, 'Mirror Beam (%d)' % b, 'beam_m', b, PEDIA_BEAM_M % (b, plural(b))))
    out.append((P + 'FEED_LEDGER', 'Feedstock on Hand', 'ledger', 0, PEDIA_LEDGER))
    out.append((P + 'FEEDSTOCK', 'Collector Feedstock', 'feed', 0, PEDIA_FEED))
    return out


def button_of(group):
    return BUTTON['feed'] if group == 'ledger' else BUTTON[group]


def commerce(tag, research=0, culture=0):
    return ['\t\t\t<%s>' % tag, '\t\t\t\t<iCommerce>0</iCommerce>', '\t\t\t\t<iCommerce>%d</iCommerce>' % research,
            '\t\t\t\t<iCommerce>%d</iCommerce>' % culture, '\t\t\t\t<iCommerce>0</iCommerce>', '\t\t\t</%s>' % tag]


def yields(tag, production):
    return ['\t\t\t<%s>' % tag, '\t\t\t\t<iYield>0</iYield>', '\t\t\t\t<iYield>%d</iYield>' % production,
            '\t\t\t\t<iYield>0</iYield>', '\t\t\t</%s>' % tag]


def building(t, group, b):
    effect = group in ('receiver', 'feed')
    adv = ADVISOR['feed'] if group == 'ledger' else ADVISOR[group]
    L = ['\t\t<BuildingInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
         '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t, '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t,
         '\t\t\t<Advisor>%s</Advisor>' % adv, '\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t]
    if group == 'beam_i':
        L.append('\t\t\t<FreeBuilding>%sRECTENNA_B%d</FreeBuilding>' % (P, b))
    elif group == 'ledger':
        L.append('\t\t\t<FreeBuilding>%sFEEDSTOCK</FreeBuilding>' % P)
    L += ['\t\t\t<bNeverCapture>1</bNeverCapture>', '\t\t\t<bNukeImmune>1</bNukeImmune>', '\t\t\t<iCost>-1</iCost>',
          '\t\t\t<MapCategoryTypes>']
    L += ['\t\t\t\t<MapCategoryType>MAPCATEGORY_%s</MapCategoryType>' % c for c in (SPACE_CATS if effect else MARKER_CATS)]
    L += ['\t\t\t</MapCategoryTypes>', '\t\t\t<fVisibilityPriority>1</fVisibilityPriority>']
    if group == 'first':
        L += commerce('CommerceChanges', culture=FIRST_FIELD_CULTURE)
    elif group == 'beam_r':
        L += commerce('CommerceChanges', research=RESEARCH_FLAT * b)
        if b // RESEARCH_PCT_PER:
            L += commerce('GlobalCommerceModifiers', research=b // RESEARCH_PCT_PER)
    elif group == 'receiver':
        L += yields('YieldChanges', INDUSTRY_FLAT * b) + yields('YieldModifiers', INDUSTRY_PCT * b)
    L.append('\t\t</BuildingInfo>')
    return '\n'.join(L) + '\n'


def art_define(t, group):
    return ('\t\t<BuildingArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t<LSystem/>\n\t\t\t<bAnimated>0</bAnimated>\n'
            '\t\t\t<fScale>0</fScale>\n\t\t\t<fInterfaceScale>0</fInterfaceScale>\n\t\t\t<NIF/>\n\t\t\t<KFM/>\n'
            '\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>\n\t\t</BuildingArtInfo>\n'
            % (t, button_of(group)))


# what the plan's effect column must say for each row (a cheap guard against the plan changing under the generator)
def effect_words(group, b):
    if group == 'beam_r':
        w = ['CommerceChanges research +%d' % (RESEARCH_FLAT * b)]
        if b // RESEARCH_PCT_PER:
            w.append('GlobalCommerceModifiers research +%d percent' % (b // RESEARCH_PCT_PER))
        return w
    if group == 'beam_i':
        return ['FreeBuilding %sRECTENNA_B%d' % (P, b)]
    if group == 'receiver':
        return ['YieldChanges production +%d' % (INDUSTRY_FLAT * b), 'YieldModifiers production +%d percent' % (INDUSTRY_PCT * b)]
    if group == 'beam_m':
        return ['+%d percent' % (MIRROR_PCT * b)]
    if group == 'first':
        return ['+%d culture in the capital' % FIRST_FIELD_CULTURE]
    if group == 'ledger':
        return ['FreeBuilding %sFEEDSTOCK' % P]
    return []


def main():
    items = dict((r['type'], r) for r in tsv(PLAN) if r.get('batch') == 'ST')
    blds, arts, texts, problems = [], [], [], []
    made = rows()
    for t, name, group, b, pedia in made:
        r = items.get(t)
        if r is None:
            problems.append('%s is not an ST row of items_r16.tsv' % t)
            continue
        plan_name = r['name']
        if t in NAME_FIX:
            if plan_name != NAME_FIX[t][0] or name != NAME_FIX[t][1]:
                problems.append('%s: name fix %r -> %r no longer matches the plan %r' % (t, NAME_FIX[t][0], name, plan_name))
        elif plan_name != name:
            problems.append('%s: name %r, the plan says %r' % (t, name, plan_name))
        for w in effect_words(group, b):
            if w not in r['effect']:
                problems.append('%s: the plan\'s effect column lacks %r' % (t, w))
        if group == 'receiver' and 'CISLUNAR LUNAR MARTIAN VENUSIAN JOVIAN SOLAR_SYSTEM TITANIC' not in r['gate']:
            problems.append('%s: the plan no longer names the seven space categories' % t)
        blds.append(building(t, group, b))
        arts.append(art_define(t, group))
        texts += [('TXT_KEY_' + t, name), ('TXT_KEY_%s_PEDIA' % t, pedia),
                  ('TXT_KEY_%s_STRATEGY' % t, STRATEGY[group])]
    missing = sorted(set(items) - set(m[0] for m in made))
    problems += ['%s: a plan row this generator does not write' % t for t in missing]
    if problems:
        raise SystemExit('PLAN MISMATCH:\n  ' + '\n  '.join(problems))
    words = {}
    for k, v in texts:
        bad = [c for c in v if ord(c) > 127 or c in '%<>&']
        assert not bad, 'unsafe characters %r in %r' % (bad, v[:60])
        if k.endswith('_STRATEGY'):
            assert not re.search(r'\d', v), 'a digit in a strategy text: %r' % v[:60]
        if k.endswith('_PEDIA'):
            words[k] = len(v.split())
    os.makedirs(MOD_DIR, exist_ok=True)
    os.makedirs(TXT_DIR, exist_ok=True)
    head = ("<?xml version='1.0' encoding='UTF-8'?>\n<!-- Horizons module, batch ST (round 16 \"sunward\") - %s; "
            "generated by content/r16/staging/ST/_work/gen_st.py -->\n")
    out = {
        os.path.join(MOD_DIR, 'Horizons_ST_CIV4BuildingInfos.xml'):
            head % '33 marker and effect buildings, given and taken by HzSunward.py' +
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n' +
            ''.join(blds) + '\t</BuildingInfos>\n</Civ4BuildingInfos>\n',
        os.path.join(MOD_DIR, 'Horizons_ST_CIV4ArtDefines_Building.xml'):
            '<?xml version="1.0"?>\n<!-- Horizons module, batch ST: buttons of the 33 marker and effect buildings (7 '
            'pictures, request table _work/art_ST.tsv). Generated by _work/gen_st.py. -->\n'
            '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n\t<BuildingArtInfos>\n' +
            ''.join(arts) + '\t</BuildingArtInfos>\n</Civ4ArtDefines>\n',
        os.path.join(TXT_DIR, 'Horizons_ST_CIV4GameText.xml'):
            "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4GameText xmlns=\"http://www.firaxis.com\" "
            "xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" xsi:schemaLocation=\"http://www.firaxis.com "
            "../../../Schema/Civ4Gametext.xsd\">\n" +
            ''.join('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % kv for kv in texts) +
            '</Civ4GameText>\n',
    }
    count = {}
    for _t, _n, g, _b, _p in made:
        count[button_of(g)] = count.get(button_of(g), 0) + 1
    art = ['id\tkind\tsubject\tbrief\n']
    for g in ('first', 'stage', 'beam_r', 'beam_i', 'receiver', 'beam_m', 'feed'):
        subject, brief = ART_BRIEF[g]
        art.append('%s\ticon\t%s (button of %d art define(s) of ST)\t%s\n' % (BUTTON[g], subject, count[BUTTON[g]], brief))
    out[os.path.join(HERE, 'art_ST.tsv')] = ''.join(art)
    changed = 0
    for p, s in out.items():
        old = io.open(p, encoding='utf-8').read() if os.path.isfile(p) else None
        if old != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
            changed += 1
    print('ST: %d buildings, %d art defines, %d texts, %d button requests; %d file(s) written'
          % (len(blds), len(arts), len(texts), len(art) - 1, changed))
    print('pedia words: min %d, max %d' % (min(words.values()), max(words.values())))
    for k in sorted(words, key=lambda k: words[k])[:3] + sorted(words, key=lambda k: -words[k])[:3]:
        print('    %3d  %s' % (words[k], k))
    return 0


if __name__ == '__main__':
    sys.exit(main())
