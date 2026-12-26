# -*- coding: utf-8 -*-
"""Batch LK of round 15 "The Long Voyages": the 48 stage markers BUILDING_HZ_LV_<STAR>_S1..S4 (tools agent, 2026-12-06).

    python -B gen_lk.py          writes, under content\\r15\\staging\\LK:
        Modules\\Horizons\\Horizons_LK_CIV4BuildingInfos.xml            48 markers (12 stars x 4 stages)
        Modules\\Horizons\\Horizons_LK_CIV4ArtDefines_Building.xml      48 art defines naming the 8 stage buttons
        XML\\GameText\\Modules\\Horizons\\Horizons_LK_CIV4GameText.xml   144 texts (name, Civilopedia, strategy)
        _work\\art_LK.tsv                                              8 button requests (2 kinds x 4 stages)

Inputs (read at run time): content\\r15\\plan\\ships_r15.tsv (the 12 stars: key, star, kind, ly, years, star class,
what is known today) and content\\r15\\plan\\items_r15.tsv (the 48 Types and names). Everything else is in the
tables below: VALUES (CONTENT_PLAN_R15 section B), SENTENCES (the 2 x 4 stage texts), STAR_TEXT (the star's line,
from ships_r15.tsv "known_today" except where noted in KNOWN_OVERRIDE). Never hand-edit the XML.

Shape: the tags of the live Departure Hall (HZ\\staging\\AX\\Modules\\Horizons\\Horizons_AX_CIV4BuildingInfos.xml,
BUILDING_HZ_DEPARTURE_*) and the round-8 marker The Fleet Is Away (HZ\\staging\\DV, the eight map categories):
CommerceChanges, GlobalCommerceModifiers, iGlobalHappiness, GreatPeopleUnitType + iGreatPeopleRateChange,
bNeverCapture, bNukeImmune, iCost -1, no PrereqTech. No "+N from every X" tag (GlobalBuildingExtraCommerces).
Own art defines: the round-13 DT form (HZ\\staging\\DT\\Modules\\Horizons\\Horizons_DT_CIV4ArtDefines_Building.xml);
HZ\\art\\build_art.py own_building_defines() then writes the buttons but no second define.
"""
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LK = os.path.dirname(HERE)
R15 = os.path.dirname(os.path.dirname(LK))
PLAN = os.path.join(R15, 'plan')
MOD_DIR = os.path.join(LK, 'Modules', 'Horizons')
TXT_DIR = os.path.join(LK, 'XML', 'GameText', 'Modules', 'Horizons')

STAGES = ('Landfall', 'Foothold', 'Settlement', 'Daughter World')
NAME_FORM = ('Landfall at %s', 'Foothold at %s', 'Settlement at %s', 'Daughter World of %s')   # = items_r15.tsv
YEARS_AFTER = (0, 80, 200, 350)       # colony years after arrival (CONTENT_PLAN_R15 A "Stages")

# CONTENT_PLAN_R15 section B, cumulative per colony (a stage REPLACES the one before: these are totals, not steps).
# capital: (culture, research) in CommerceChanges; empire: (culture %, research %) in GlobalCommerceModifiers;
# happy: iGlobalHappiness (+1 in every city); gp: iGreatPeopleRateChange in the capital.
# gp of Foothold and Settlement: the plan names 1 point at Landfall and 4 at Daughter World and nothing between;
# read here as "the point stays" (1, 1, 1, 4) - a stage never takes an effect away. One number each to change.
VALUES = {
    'worldship': [dict(cap=(60, 40), emp=(0, 0), happy=0, gp=1), dict(cap=(120, 80), emp=(1, 0), happy=0, gp=1),
                  dict(cap=(240, 160), emp=(2, 1), happy=1, gp=1), dict(cap=(400, 250), emp=(3, 2), happy=1, gp=4)],
    'seedship': [dict(cap=(40, 60), emp=(0, 0), happy=0, gp=1), dict(cap=(80, 120), emp=(0, 1), happy=0, gp=1),
                 dict(cap=(160, 240), emp=(1, 2), happy=1, gp=1), dict(cap=(250, 400), emp=(2, 3), happy=1, gp=4)],
}
GP_UNIT = {'worldship': 'UNIT_ARTIST', 'seedship': 'UNIT_SCIENTIST'}
GP_WORD = {'worldship': 'Great Artist', 'seedship': 'Great Scientist'}
ADVISOR = {'worldship': 'ADVISOR_CULTURE', 'seedship': 'ADVISOR_SCIENCE'}
BUTTON = {'worldship': 'hz_lv_world_s%d', 'seedship': 'hz_lv_seed_s%d'}
MAP_CATS = ('EARTH', 'CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'SOLAR_SYSTEM', 'JOVIAN', 'TITANIC')   # as DV's marker

# The 2 x 4 table of stage sentences. Truth rule: what the colonists do; no discovery, no life, no planet named
# (where they live is "the system's own material" - true for every star of the table, planets or not).
SENTENCES = {
    'worldship': (
        'Word has come home that the worldship has ended its crossing. Its people, born on board many generations '
        'after those who sailed, are mooring the ship, surveying the system with their own instruments and choosing where to build. '
        'For now the hull that carried them is still their home.',
        'About eighty years after landfall the colony has outgrown its ship. Habitats built from the system\'s own '
        'material hold most of its people, and the old hull has become a workshop and an archive. Its reports now '
        'come home on a steady schedule.',
        'Two centuries after landfall the colony is a society with its own schools, courts and calendar. Its '
        'astronomers watch their star at close range and send home what they measure, and its artists send music '
        'and stories made under another sun.',
        'Three and a half centuries after landfall no one alive there remembers the crossing. The daughter world '
        'speaks in its own voice: it writes its own history, keeps its own archive of Earth, and answers home as a '
        'peer, years late and in its own words.'),
    'seedship': (
        'Word has come home that the seedship has arrived. Its machines have begun the work its builders planned: '
        'shelter first, then air, water and food made from what the system offers, and only then the first frozen '
        'embryos woken in the nursery.',
        'About eighty years after landfall the first children raised by the seedship\'s machines are adults. They '
        'run the nursery themselves now, learn the languages of Earth from the ship\'s library and send home their '
        'first reports in their own words.',
        'Two centuries after landfall the seedship\'s colony has grown into a society of several generations, with '
        'schools, councils and a calendar of its own. It sends home what its instruments measure and what its '
        'people make.',
        'Three and a half centuries after landfall the daughter world has a history no machine planned. Its people '
        'write in their own voice, keep their own archive of Earth, and answer home as a peer, years late and in '
        'their own words.'),
}
# the star's descriptor (default: "a <star_class>" of ships_r15.tsv)
DESCRIPTOR = {'ALPHA_CENTAURI': 'the nearest star system, a pair of Sun-like stars (G2 and K1) with the red dwarf Proxima'}
# where the plan's "known_today" says more than the fetched page supports (sources: content\\r15\\staging\\LS\\_work\\web,
# Wikipedia revisions of November 2026, fetched by the LS author; content\\r14\\research\\anchors_interstellar.tsv)
KNOWN_OVERRIDE = {
    # the plan adds "not seen again in 2025"; the page (Alpha Centauri.txt) and the anchors say only "candidate"
    'ALPHA_CENTAURI': 'around A and B no planet is confirmed (a point source seen by JWST near A in August 2024 is a '
                      'candidate only); Proxima b is confirmed (2016) and Proxima d (2025), Proxima c is disputed',
    # TRAPPIST-1b.txt: JWST "suggest that it is either airless or has a hazy CO2-rich atmosphere"; TRAPPIST-1 page
    # (rev 2026-12-05, fetched by r15-rev-xml): "There is no evidence of an atmosphere on any of the planets"
    'TRAPPIST_1': 'seven planets of about Earth\'s size are confirmed (2016-17); the first JWST measurements found '
                  'no clear sign of an atmosphere on the inner ones (2023-24)',
    # the rest: the plan's facts reworded so the line reads as a sentence (a planet letter cannot start it)
    'EPSILON_ERIDANI': 'one giant planet of about Jupiter\'s mass, Epsilon Eridani b, which most astronomers regard as '
                       'confirmed, and belts of debris',
    # Ross 128 b.txt: "at least 1.35 times the mass of Earth", "a year (orbital period) lasting about 9.9 days"
    'ROSS_128': 'one planet, Ross 128 b, confirmed in 2017, at least 1.35 times the mass of Earth, with a year of '
                'about 9.9 days',
    # Tau Ceti.txt: "more than ten times as much dust surrounding Tau Ceti as is present in the Solar System"
    'TAU_CETI': 'no planet beyond doubt, only candidates, and more than ten times as much dust around the star as in '
                'the Solar System',
    # Teegarden's Star.txt: b and c (2019) Earth-mass, in or at the edge of the habitable zone; d (2024) farther out
    'TEEGARDENS_STAR': 'at least three planets (2019, 2024), two of them of about Earth\'s mass in or near the '
                       'temperate zone',
    # Luyten's Star.txt: "two confirmed planets and two candidate planets, of which Luyten b is in the ... habitable zone";
    # "The outer planet, GJ 273b ... on the innermost edge of the star's conservative habitable zone" (review r15-rev-xml:
    # the OUTER planet, not the inner one)
    'LUYTENS_STAR': 'two planets confirmed (2017), the outer of them on the inner edge of the temperate zone, and two '
                    'candidates',
    # Wikipedia "Wolf 1061" (rev 2026-08-23, fetched by r15-rev-xml): December 2015, "two definite planets ... and a
    # very likely third"; "Wolf 1061 c, is a super-Earth located near the inner edge of the star's habitable zone"
    'WOLF_1061': 'three planets reported (2015), one of them, Wolf 1061 c, near the inner edge of the temperate zone',
    # Lalande 21185: the plan's line stands - Wikipedia "Lalande 21185" (rev 2026-11-24, fetched by r15-rev-xml):
    # "two known exoplanets and one candidate exoplanet" (b 2017/2020, c 2021, d suspected)
    'GLIESE_1061': 'three planets confirmed (2019), one of them in the temperate zone',
}


def tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def a_an(s):
    return ('an ' if s[:1].lower() in 'aeiou' else 'a ') + s


def num(s):
    return ('%.2f' % float(s)).rstrip('0').rstrip('.')


def star_line(r):
    k = r['key']
    desc = DESCRIPTOR.get(k) or a_an(r['star_class'])
    known = KNOWN_OVERRIDE.get(k) or r['known_today']
    return ('%s, %s, lies %s light years from the Sun. The ship\'s crossing was planned at about %s years, and every '
            'message from there is %s years old when it reaches home, for news between the stars travels no faster '
            'than light. Known on Earth in 2026: %s.'
            % (r['star'], desc, num(r['ly']), r['years_published'], num(r['ly']), known.rstrip('.')))


# strategy texts: PRIMER 5 asks 1-2 sentences in words, no digits (the game lists the numbers itself)
EFFECT_WORDS = {
    'worldship': ('A worldship colony sends culture first and research second, and Great Artist points.',
                  'More culture and research than at landfall, and a little more culture in every city.',
                  'Culture and research grow again, every city gains culture and research and is a little happier.',
                  'The colony\'s largest gift: culture and research in every city, happiness, and four Great Artist '
                  'points a turn.'),
    'seedship': ('A seedship colony sends research first and culture second, and Great Scientist points.',
                 'More research and culture than at landfall, and a little more research in every city.',
                 'Research and culture grow again, every city gains research and culture and is a little happier.',
                 'The colony\'s largest gift: research and culture in every city, happiness, and four Great Scientist '
                 'points a turn.'),
}


def strategy(kind, s, star):
    # no star name here: several carry digits (Ross 128, Wolf 1061), and the name is the building's own
    return ('Raised in your capital when word of this colony\'s %s reaches home%s; never built, it moves with the '
            'capital. %s' % (STAGES[s].lower(), ', in place of the stage before' if s else '', EFFECT_WORDS[kind][s]))


def building(t, kind, s):
    v = VALUES[kind][s]
    L = ['\t\t<BuildingInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
         '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t, '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t,
         '\t\t\t<Advisor>%s</Advisor>' % ADVISOR[kind], '\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t,
         '\t\t\t<GreatPeopleUnitType>%s</GreatPeopleUnitType>' % GP_UNIT[kind],
         '\t\t\t<iGreatPeopleRateChange>%d</iGreatPeopleRateChange>' % v['gp'],
         '\t\t\t<bNeverCapture>1</bNeverCapture>', '\t\t\t<bNukeImmune>1</bNukeImmune>', '\t\t\t<iCost>-1</iCost>',
         '\t\t\t<MapCategoryTypes>'] + ['\t\t\t\t<MapCategoryType>MAPCATEGORY_%s</MapCategoryType>' % c for c in MAP_CATS] + \
        ['\t\t\t</MapCategoryTypes>']
    if v['happy']:
        L.append('\t\t\t<iGlobalHappiness>%d</iGlobalHappiness>' % v['happy'])
    L += ['\t\t\t<fVisibilityPriority>1</fVisibilityPriority>', '\t\t\t<CommerceChanges>',
          '\t\t\t\t<iCommerce>0</iCommerce>', '\t\t\t\t<iCommerce>%d</iCommerce>' % v['cap'][1],
          '\t\t\t\t<iCommerce>%d</iCommerce>' % v['cap'][0], '\t\t\t\t<iCommerce>0</iCommerce>', '\t\t\t</CommerceChanges>']
    if any(v['emp']):
        L += ['\t\t\t<GlobalCommerceModifiers>', '\t\t\t\t<iCommerce>0</iCommerce>',
              '\t\t\t\t<iCommerce>%d</iCommerce>' % v['emp'][1], '\t\t\t\t<iCommerce>%d</iCommerce>' % v['emp'][0],
              '\t\t\t\t<iCommerce>0</iCommerce>', '\t\t\t</GlobalCommerceModifiers>']
    L.append('\t\t</BuildingInfo>')
    return '\n'.join(L) + '\n'


def art_define(t, kind, s):
    return ('\t\t<BuildingArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t<LSystem/>\n\t\t\t<bAnimated>0</bAnimated>\n'
            '\t\t\t<fScale>0</fScale>\n\t\t\t<fInterfaceScale>0</fInterfaceScale>\n\t\t\t<NIF/>\n\t\t\t<KFM/>\n'
            '\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>\n\t\t</BuildingArtInfo>\n'
            % (t, BUTTON[kind] % (s + 1)))


ART_BRIEF = {
    ('worldship', 0): 'A long cylindrical worldship hull at rest beside a small dark rock, one light burning at its bow. '
                      'Bronze hull, deep blue space. One bold shape at 48 pixels; no text.',
    ('worldship', 1): 'Three small domed habitats clustered round the end of the old cylinder hull, tethers between them. '
                      'Bronze and warm white lights on deep blue; no text.',
    ('worldship', 2): 'A wide ring-shaped habitat with a band of lit windows, the old hull a small dark bar at its hub. '
                      'Silver, amber lights, deep blue; no text.',
    ('worldship', 3): 'Looking along the inside of a habitat ring: a curved strip of green land and blue water rising '
                      'up both sides, a bright star in the gap above. Green, blue and gold; no text.',
    # seedship briefs revised by the reviewer (r15-rev-xml, decision 14): no invented air - a BLACK star sky over bare
    # ground (no glowing red sky), living things only under glass, people outside only in pressure suits
    ('seedship', 0): 'A squat cone-shaped seedship lander on bare grey ground, robotic arms folded, one glowing cradle '
                     'pod at its foot, black starry sky with a large dim red sun low on the horizon. Grey, steel, red '
                     'sun on black; no text.',
    ('seedship', 1): 'A young person\'s hand and a slender robot gripper holding one seedling in a small clear glass '
                     'dome, a lit habitat interior behind. Warm white light, green, steel; no text.',
    ('seedship', 2): 'A cluster of low white domes with lit windows and a mast on bare grey ground, black starry sky, a '
                     'large dim red sun low on the horizon. White, grey, red sun on black; no text.',
    ('seedship', 3): 'Two figures in pressure suits on a bare ridge seen from behind, a large radio dish beside them '
                     'pointed at a black starry sky, a big dim red sun at the horizon. Silhouette on black; no text.',
}


def main():
    ships = [r for r in tsv(os.path.join(PLAN, 'ships_r15.tsv')) if r.get('key')]
    items = dict((r['type'], r) for r in tsv(os.path.join(PLAN, 'items_r15.tsv')) if r.get('batch') == 'LK')
    assert len(ships) == 12, 'ships_r15.tsv: %d stars' % len(ships)
    blds, arts, texts, problems = [], [], [], []
    for r in ships:
        kind = r['kind']
        assert kind in VALUES, '%s: kind %r' % (r['key'], kind)
        line = star_line(r)
        for s in range(4):
            t = 'BUILDING_HZ_LV_%s_S%d' % (r['key'], s + 1)
            name = NAME_FORM[s] % r['star']
            if t not in items:
                problems.append('%s is not an LK row of items_r15.tsv' % t)
            elif items[t]['name'] != name:
                problems.append('%s: name %r, the plan says %r' % (t, name, items[t]['name']))
            blds.append(building(t, kind, s))
            arts.append(art_define(t, kind, s))
            texts += [('TXT_KEY_' + t, name), ('TXT_KEY_%s_PEDIA' % t, SENTENCES[kind][s] + ' ' + line),
                      ('TXT_KEY_%s_STRATEGY' % t, strategy(kind, s, r['star']))]
    missing = sorted(set(items) - set('BUILDING_HZ_LV_%s_S%d' % (r['key'], s + 1) for r in ships for s in range(4)))
    problems += ['%s: a plan row this generator does not write' % t for t in missing]
    if problems:
        raise SystemExit('PLAN MISMATCH:\n  ' + '\n  '.join(problems))
    for _k, v in texts:
        bad = [c for c in v if ord(c) > 127 or c in '%<>&']
        assert not bad, 'unsafe characters %r in %r' % (bad, v[:60])
    os.makedirs(MOD_DIR, exist_ok=True)
    os.makedirs(TXT_DIR, exist_ok=True)
    head = "<?xml version='1.0' encoding='UTF-8'?>\n<!-- Horizons module, batch LK (round 15 \"The Long Voyages\") - %s; generated by content/r15/staging/LK/_work/gen_lk.py -->\n"
    out = {
        os.path.join(MOD_DIR, 'Horizons_LK_CIV4BuildingInfos.xml'):
            head % '48 stage markers, given and replaced by HzVoyages.py' +
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n' +
            ''.join(blds) + '\t</BuildingInfos>\n</Civ4BuildingInfos>\n',
        os.path.join(MOD_DIR, 'Horizons_LK_CIV4ArtDefines_Building.xml'):
            '<?xml version="1.0"?>\n<!-- Horizons module, batch LK: buttons of the 48 stage markers (8 pictures, request '
            'table _work/art_LK.tsv). Generated by _work/gen_lk.py. -->\n'
            '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n\t<BuildingArtInfos>\n' +
            ''.join(arts) + '\t</BuildingArtInfos>\n</Civ4ArtDefines>\n',
        os.path.join(TXT_DIR, 'Horizons_LK_CIV4GameText.xml'):
            "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4GameText xmlns=\"http://www.firaxis.com\" "
            "xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" xsi:schemaLocation=\"http://www.firaxis.com "
            "../../../Schema/Civ4Gametext.xsd\">\n" +
            ''.join('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % kv for kv in texts) +
            '</Civ4GameText>\n',
    }
    art = ['id\tkind\tsubject\tbrief\n']
    for kind in ('worldship', 'seedship'):
        n = sum(1 for r in ships if r['kind'] == kind)
        for s in range(4):
            art.append('%s\ticon\t%s stage marker: %s of a %s colony (button of the %d BUILDING_HZ_LV_<STAR>_S%d '
                       'art defines of LK for the %ss)\t%s\n' % (BUTTON[kind] % (s + 1), STAGES[s], STAGES[s], kind, n,
                                                                  s + 1, kind, ART_BRIEF[(kind, s)]))
    out[os.path.join(HERE, 'art_LK.tsv')] = ''.join(art)
    changed = 0
    for p, s in out.items():
        old = io.open(p, encoding='utf-8').read() if os.path.isfile(p) else None
        if old != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
            changed += 1
    print('LK: %d markers, %d art defines, %d texts, %d button requests; %d file(s) written'
          % (len(blds), len(arts), len(texts), len(art) - 1, changed))
    return 0


if __name__ == '__main__':
    sys.exit(main())
