# -*- coding: utf-8 -*-
"""Batch LT of round 15 "The Long Voyages": the texts and author data of the nine technologies.
Frame by the tools agent (2026-12-06); the author (r15-xml) fills the table TECHS below and nothing else.

    python -B gen_lt.py          writes, under content\\r15\\staging\\LT:
        techs_LT.tsv                                          the weave's author table: type advisor flavors effects
                                                              quote_source (round 14's form; weave_emit.py reads it)
        XML\\GameText\\Modules\\Horizons\\Horizons_LT_CIV4GameText.xml   4 texts per technology: TXT_KEY_TECH_HZ_<X>
                                                              (name), _PEDIA, _QUOTE, _STRATEGY
        _work\\art_LT.tsv                                      one button request per technology (hz_tech_<x>, icon)
    and prints what is still to fill (the generator runs at every moment; an empty field is simply not written).

NO TechInfo is written here: the technologies' XML (iGridX, prerequisites, cost, the AND edges into the live tree)
is the weave's (generation r15, Stage B, from plan\\techs_r15.tsv), exactly as in round 14. Types, names' plan rows,
cells, prerequisites and weave edges come from content\\r15\\plan\\techs_r15.tsv and are never changed here.

What the author fills, per technology (all ASCII; no percent sign; no ':' in the name; no raw markup):
  name        the display name (prefilled with the plan's; a change needs names_r15.py --mine LT and a dated line in
              content\\r15\\INTERFACE_CHANGES_R15.md - other batches' texts name the technology)
  advisor     one of ADVISORS
  flavors     2-4 of FLAVORS as 'FLAVOR_X:n;FLAVOR_Y:m' (weave guide: FLAVOR_MILITARY at most 3)
  effects     '' (none) or ONE effect of EFFECTS as 'tag:value' (the weave's white list)
  quote       the quotation as it will show: '"...words..." - Author, Work' (genuine wording, or an honest epigraph
              from a primary document)
  quote_src   where the wording is from: author, work, year, translation, edition / URL and the fetch date
  pedia       the Civilopedia text (PRIMER 5: technologies 90-160 words; real history, sources in notes_LT.md)
  strategy    1-2 sentences in words, no digits: what it brings (the plan's "unlocks" column is in PLAN_UNLOCKS)
  icon        the art brief: what the button LOOKS like (shape, material, colour), one line, no text in the picture
"""
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LT = os.path.dirname(HERE)
R15 = os.path.dirname(os.path.dirname(LT))
PLAN = os.path.join(R15, 'plan', 'techs_r15.tsv')
TXT_DIR = os.path.join(LT, 'XML', 'GameText', 'Modules', 'Horizons')

# the weave's white lists (content\r14\weave\weave_emit.py ADVISORS / FLAVORS / EFFECTS; generation r15 copies them)
ADVISORS = ('ADVISOR_ECONOMY', 'ADVISOR_MILITARY', 'ADVISOR_SCIENCE', 'ADVISOR_CULTURE', 'ADVISOR_GROWTH', 'ADVISOR_RELIGION')
FLAVORS = ('FLAVOR_MILITARY', 'FLAVOR_SCIENCE', 'FLAVOR_GROWTH', 'FLAVOR_PRODUCTION', 'FLAVOR_CULTURE', 'FLAVOR_GOLD',
           'FLAVOR_RELIGION', 'FLAVOR_ESPIONAGE')
EFFECTS = {'iFeatureProductionModifier': 'pos', 'iWorkerSpeedModifier': 'pos', 'iTradeRoutes': 'one', 'iHealth': 'one',
           'iHappiness': 'one', 'iPower': 'pos', 'bGoodyTech': 'one', 'iGlobalTradeModifier': 'pos',
           'iGlobalForeignTradeModifier': 'pos', 'iTradeMissionModifier': 'pos', 'DomainExtraMoves': 'sea'}
FIELDS = ('name', 'advisor', 'flavors', 'effects', 'quote', 'quote_src', 'pedia', 'strategy', 'icon')

# ==================================================================================================== THE AUTHOR'S TABLE
# One dict per technology of plan\techs_r15.tsv (Type = key; the plan's order). Fill the empty strings.
TECHS = {
    'TECH_HZ_MISSION_AUTONOMY': dict(
        name='Mission Autonomy', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:2', effects='',
        quote='"We can only see a short distance ahead, but we can see plenty there that needs to be done." '
              '- Alan Turing, Computing Machinery and Intelligence, 1950',
        quote_src='Alan Turing, Computing Machinery and Intelligence, Mind 59 (1950), p. 460; wording as on Wikiquote '
                  '"Alan Turing" (raw page fetched 2026-12-06, LT\\_work\\src\\wq_turing.txt)',
        pedia="A spacecraft hours of light from home cannot wait for orders. In 1999 the probe Deep Space 1 handed "
              "control to Remote Agent, software built by NASA's Ames Research Center and the Jet Propulsion "
              "Laboratory: a planner that turned goals into a schedule, an executive that carried the schedule out, "
              "and a diagnosis system that watched for faults. It was the first artificial-intelligence system to "
              "command a spacecraft without human supervision, and when it was given three simulated failures it "
              "handled each of them correctly. In February 2021 the rover Perseverance steered its own last descent "
              "into Jezero crater, matching the ground below with maps it carried, a method called Terrain Relative "
              "Navigation. A ship bound for another star will be years from any advice; it must plan, act and mend "
              "on its own, and every craft of the Voyage is built on that skill.",
        strategy="Opens the Flight Autonomy Testbed and the World Wonder Project Lyra, and starts the road to the "
                 "Delay-Tolerant Networking of the Voyages.",
        icon='A small spacecraft with a glowing circuit-like brain pattern inside its body, steering itself past a '
             'grey rock. Gold foil, blue circuit light, black space.'),
    'TECH_HZ_DELAY_TOLERANT_NETWORKING': dict(
        name='Delay-Tolerant Networking', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:2',
        effects='',
        quote='"Use storage within the network to support store-and-forward operation over multiple paths, and over '
              'potentially long timescales." - RFC 4838, Delay-Tolerant Networking Architecture, 2007',
        quote_src='RFC 4838, Delay-Tolerant Networking Architecture (IRTF, April 2007), section 2 design principles; '
                  'text fetched from rfc-editor.org 2026-12-06 (LT\\_work\\src\\rfc4838.txt); the RFC is quoted as a '
                  'primary document, its living authors are not named',
        pedia="The Internet assumes that a path runs from end to end while a message crosses it. Between planets that "
              "is false: links open and close as worlds turn and craft pass behind them, and an answer may take "
              "hours. Work on an Interplanetary Internet led to an architecture for delay-tolerant networking, "
              "published as RFC 4838 in April 2007, and to the Bundle Protocol of RFC 5050 in November of that year. "
              "Each node stores a message, a bundle, until the next link opens, and with custody transfer a node that "
              "accepts a bundle takes over the duty of delivering it, so the sender may forget it. The protocol was "
              "first tried in space in 2008, on the UK-DMC satellite in low orbit and, that October, on the Deep "
              "Impact spacecraft in deep space. Across light years the same idea keeps a colony's message safe "
              "through years of silence.",
        strategy="Opens the Custody Relay Node and the National Wonder Long Watch Receiver, which makes every message "
                 "from your colonies worth more research.",
        icon='Three small relay stations in a curved chain, a glowing sealed envelope of light passing from one to '
             'the next across dark space. Silver, amber light, deep blue.'),
    'TECH_HZ_LOCAL_INTERSTELLAR_MEDIUM': dict(
        name='Local Interstellar Medium', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:2',
        effects='',
        quote='"Now that we have new, key data, we believe this is mankind\'s historic leap into interstellar space." '
              '- Edward Stone, Voyager project scientist, 2013',
        quote_src='Edward Stone (1935-2024) in the NASA news release "NASA Spacecraft Embarks on Historic Journey into '
                  'Interstellar Space", 12 September 2013; nasa.gov page fetched 2026-12-06 '
                  '(LT\\_work\\src\\nasa_v1_2013.txt)',
        pedia="The Sun blows a bubble, the heliosphere, into the thin gas between the stars. On 25 August 2012 Voyager "
              "1 crossed its edge, the heliopause, about 121 times as far from the Sun as the Earth. The proof came in "
              "April 2013, when the shock of an outburst from the Sun a year before set the plasma around the probe "
              "oscillating at a pitch that showed an eighty-fold rise in the density of electrons. Voyager 2 followed on 5 November 2018. From "
              "near the Earth the IBEX satellite mapped the boundary by the neutral atoms it sends back and found a "
              "bright ribbon no model had predicted. Beyond lies the Local Interstellar Cloud, and beside it the G "
              "cloud; whether the Sun is still inside the first or already in the border between them is not known. "
              "This gas is what a magnetic sail brakes against, and what every ship to the near stars must cross.",
        strategy="Opens the Heliopause Observatory for space cities and the World Wonder Interstellar Mapping and "
                 "Acceleration Probe; Interstellar Deceleration needs it.",
        icon='A glowing bubble around a small yellow sun with a tiny probe just outside its rim, faint violet gas '
             'beyond. Yellow, violet and black.'),
    'TECH_HZ_INTERSTELLAR_DUST_SHIELDING': dict(
        name='Interstellar Dust Shielding', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:3',
        effects='',
        quote='"The drippings from the eaves will scoop the stone ... But just what motes depart at any time, The '
              'envious nature of vision bars our sight." - Lucretius, On the Nature of Things (tr. W. E. Leonard)',
        quote_src='Lucretius, De rerum natura book I, metrical translation by William Ellery Leonard (1916), Project '
                  'Gutenberg eBook 785, fetched 2026-12-06 (LT\\_work\\src\\gut_lucretius.txt); seven lines left out '
                  'at the ellipsis',
        pedia="At a tenth of the speed of light a grain of dust strikes with far more energy, gram for gram, than any "
              "explosive. From 1973 to 1978 the British Interplanetary Society designed Project Daedalus, an "
              "uncrewed probe to a nearby star, and gave its payload a shield against the interstellar medium: a "
              "beryllium disc up to seven millimetres thick and weighing up to fifty tonnes, chosen for its lightness "
              "and its high heat of vaporisation. Larger grains near the target were to be broken up by a cloud of "
              "particles thrown ahead by small craft called dust bugs, and robot wardens would repair damage on the "
              "way. Laboratories now fire real dust at such speeds: accelerators at Heidelberg and Boulder throw "
              "grains at tens of kilometres a second to test the instruments of spacecraft. The shields of the "
              "worldships begin there.",
        strategy="Opens the Hypervelocity Dust Range and the World Wonder Project Hyperion; Generation Ships needs it.",
        icon='A thick curved metal disc at the bow of a ship, pitted with tiny glowing impact craters from streaks of '
             'dust. Steel grey, orange sparks, black.'),
    'TECH_HZ_ATMOSPHERIC_BIOSIGNATURES': dict(
        name='Atmospheric Biosignatures', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3',
        effects='',
        quote='"Life has to be a planetary phenomenon. You could no more have a partially occupied planet than you '
              'could half a cat or half a dog." - James Lovelock, The Man Who Named the World, 1990',
        quote_src='James Lovelock (1919-2022), "The Man Who Named the World" (1990), wording as on Wikiquote "James '
                  'Lovelock" (raw page fetched 2026-12-06 by the reviewer r15-rev-xml); replaces the Sagan 1993 '
                  'abstract (decision 10: one of two Sagan quotes replaced)',
        pedia="How could life be found on a world no one can visit? In 1965 James Lovelock, who had worked for NASA on "
              "instruments for Mars, argued that life betrays itself through the air: living things keep a planet's "
              "atmosphere far from chemical balance, while Mars, its carbon dioxide close to equilibrium, looked "
              "lifeless. In December 1990 the Galileo spacecraft flew past the Earth on its way to Jupiter, and a team "
              "led by Carl Sagan used it as a test: it found abundant oxygen, methane in extreme disequilibrium and a "
              "surface pigment that absorbs sharply in the red, and judged them strongly suggestive of life. In 2002 "
              "two studies of earthshine, sunlight reflected from the Earth onto the dark part of the Moon, looked "
              "for the same red edge in the light of the whole planet. No biosignature has yet been confirmed on any "
              "other world.",
        strategy="Opens the Earthshine Observatory and the space World Wonder Large Interferometer for Exoplanets; "
                 "Planet Scanning needs it.",
        icon='The small blue and white Earth seen through a spectrum band with dark absorption lines, a green leaf '
             'shape glowing in one line. Blue, green and white.'),   # reviewer: the Earth, so no life is found elsewhere
    'TECH_HZ_EXOCARTOGRAPHY': dict(
        name='Exocartography', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:3', effects='',
        quote='"Consider again that dot. That\'s here. That\'s home. That\'s us." - Carl Sagan, Pale Blue Dot, 1994',
        quote_src='Carl Sagan, Pale Blue Dot (Random House, 1994); the BOOK\'s wording as Wikiquote "Carl Sagan" lists '
                  'it under the book (raw page fetched 2026-12-06); "Look again at that dot" is the spoken version '
                  '(review r15-rev-xml)',
        pedia="A distant planet is a single point of light, yet its light changes as it turns. In 2007 the Spitzer "
              "Space Telescope followed the hot giant HD 189733 b around its orbit and drew from its infrared glow the "
              "first map of a planet of another star, a map of its warmth. Then the method was turned on the Earth "
              "itself: in 2008 the EPOXI spacecraft watched the whole planet as one point in seven colours for a day "
              "at a time, and from the changing colours alone the analysis recovered maps with continents and "
              "oceans. Later work showed how a planet's tilt and its yearly path could turn such light curves into "
              "rough maps of a whole surface. Exocartography turns these methods on the worlds the ships are bound "
              "for, and charts each one long before anyone arrives.",
        strategy="Opens the Light Curve Works, the space World Wonder Exo-Earth Imager and the team project Atlas of "
                 "the Daughter Worlds; Jovian Terraforming needs it.",
        icon='A single bright dot unfolding into a small round map of a planet with pale continents and blue oceans. '
             'Blue, cream and black.'),
    'TECH_HZ_WAIT_CALCULATION': dict(
        name='Wait Calculation', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2',
        effects='',
        quote='"More haste, less speed" ... "That is done quickly enough which is done well enough." - sayings of '
              'Augustus, in Suetonius, Life of Augustus (tr. J. C. Rolfe)',
        quote_src='Suetonius, The Lives of the Caesars, The Deified Augustus 25, Loeb translation by J. C. Rolfe (1913), '
                  'LacusCurtius (penelope.uchicago.edu) fetched 2026-12-06 (LT\\_work\\src\\suet_aug.txt); the middle '
                  'saying left out at the ellipsis',
        pedia="If ships grow faster each decade, a ship launched today may be overtaken by one launched later. In 2006 "
              "the Journal of the British Interplanetary Society published a precise form of the wait calculation: for any destination "
              "there is a best moment to leave, after which no later launch arrives first, and before which waiting "
              "pays. If speeds grow with wealth at about 1.4 percent a year, a journey of six light years would best "
              "begin some six centuries from now. The same paper warned of an incentive trap of progress, in which "
              "the promise of a better ship can keep a launch waiting without end. The calculation turns a dream "
              "into a schedule: it asks what a society can build now, what it will build later, and whether it will "
              "start a work its builders will not see finished.",
        strategy="Opens the Wait Calculation Bureau, a National Wonder of research and Great Engineers; Stellar "
                 "Husbandry needs it.",
        icon='Two ships on parallel paths, the later and faster one overtaking the first, with an hourglass behind. '
             'Bronze, white and deep blue.'),
    'TECH_HZ_DEEP_SPACE_PARALLAX': dict(
        name='Deep-Space Parallax', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:6;FLAVOR_CULTURE:2', effects='',
        quote='"All these phenomena proceed from the same cause, which is the earth\'s motion. Yet none of these '
              'phenomena appears in the fixed stars." - Nicolaus Copernicus, On the Revolutions, 1543',
        quote_src='Copernicus, De revolutionibus book I chapter 10 (1543); English as on Wikiquote "Nicolaus '
                  'Copernicus" (raw page fetched 2026-12-06, LT\\_work\\src\\wq_copernicus.txt), the section quotes the '
                  'translation of Edward Rosen (1978)',
        pedia="A near star shifts against the far ones when it is seen from two places. Copernicus explained why no "
              "such shift was seen as the Earth moved: the stars were immensely far away. Only in 1838 did Friedrich "
              "Bessel publish the parallax of 61 Cygni, measured from opposite sides of the Earth's orbit. On 23 "
              "April 2020 the New Horizons spacecraft, 47 times as far from the Sun as the Earth, photographed "
              "Proxima Centauri and Wolf 359 while telescopes on the Earth did the same. Seen from the two places at "
              "once the stars stood visibly apart, by about 32 and 16 seconds of arc, a shift between two observers "
              "rather than two seasons. Every fact about a star, its brightness, its size, the zone where its planets "
              "could hold water, depends on its distance, and a ship far from home gives the longest baseline of all.",
        strategy="Opens the Parallax Baseline Station for space cities; Artificial Stars needs it.",
        icon='Two eyes of light far apart, one at a small blue planet and one at a distant probe, their sight lines '
             'meeting at a red star. White, red and black.'),
    'TECH_HZ_RED_DWARF_HABITABILITY': dict(
        name='Red Dwarf Habitability', advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:4;FLAVOR_SCIENCE:4', effects='',
        quote='"Proxima Centauri\'s high stellar activity however casts doubt on the habitability of Proxima b." - '
              'The First Naked-Eye Superflare Detected from Proxima Centauri, 2018',
        quote_src='arXiv 1804.02001 (2018, published in The Astrophysical Journal Letters), abstract, fetched '
                  '2026-12-06 (LH\\_work\\src); quoted as a primary document, its living authors are not named',
        pedia="Red dwarfs are the most common stars near the Sun, and the smallest burn so slowly that they will shine "
              "for trillions of years. Their habitable zones lie so close that a planet there will probably keep one "
              "face to its star, and it was long feared that its air would freeze out on the dark side. In 1997 "
              "studies at NASA's Ames Research Center showed that an atmosphere of only a tenth of a bar can carry "
              "enough heat to the night side to prevent that. Flares are the harder question: in March 2016 Proxima "
              "Centauri brightened about sixty-eight times in a superflare bright enough to be seen with the naked "
              "eye. Since 2020 the THAI project has compared four climate models of one such world, TRAPPIST-1 e. "
              "Most of the near stars a ship can reach are red dwarfs; to settle them is to learn to live in their "
              "light.",
        strategy="Opens the Terminator Climate Laboratory; Stellar Husbandry needs it.",
        icon='A dim red star with a planet half in light and half in darkness, a bright band along the line between. '
             'Deep red, orange and black.'),
}
# ==================================================================================================== end of the table


def plan_rows():
    with io.open(PLAN, encoding='utf-8-sig', newline='') as f:
        rows = [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]
    return [r for r in rows if r.get('type', '').startswith('TECH_') and r.get('thread') == 'LT']


PLAN_UNLOCKS = dict((r['type'], r.get('unlocks', '')) for r in plan_rows()) if os.path.isfile(PLAN) else {}


def check(t, d):
    """[problems] of one filled row (empty fields are 'to fill', not problems)"""
    p = []
    for k in FIELDS:
        v = d.get(k, '')
        if any(ord(c) > 127 for c in v):
            p.append('%s: non-ASCII character' % k)
        if '%' in v or '&' in v or '<' in v or '>' in v:
            p.append('%s: a percent sign or raw markup' % k)
    if ':' in d.get('name', ''):
        p.append('name: a colon (the game cuts the name there)')
    if d.get('advisor') and d['advisor'] not in ADVISORS:
        p.append('advisor %r is not one of %s' % (d['advisor'], ', '.join(ADVISORS)))
    if d.get('flavors'):
        fl = [x.strip() for x in d['flavors'].split(';') if x.strip()]
        if not 2 <= len(fl) <= 4:
            p.append('flavors: %d given, the weave wants 2-4' % len(fl))
        for x in fl:
            k, _s, n = x.partition(':')
            if k not in FLAVORS or not n.isdigit():
                p.append('flavor %r: FLAVOR_X:n with X of %s' % (x, ', '.join(FLAVORS)))
            elif k == 'FLAVOR_MILITARY' and int(n) > 3:
                p.append('FLAVOR_MILITARY above 3')
    if d.get('effects'):
        parts = [x.strip() for x in d['effects'].split(';') if x.strip()]
        if len(parts) > 1:
            p.append('effects: one effect at most')
        for x in parts:
            k, _s, v = x.partition(':')
            kind = EFFECTS.get(k.strip())
            v = v.strip()
            if kind is None:
                p.append('effect %r is not on the weave\'s white list (%s)' % (k, ', '.join(sorted(EFFECTS))))
            elif (kind == 'one' and v != '1') or (kind == 'pos' and not (v.isdigit() and int(v) >= 1)) or \
                    (kind == 'sea' and v.replace(' ', '') != 'DOMAIN_SEA=1'):
                p.append('effect %s: value %r not allowed (%s)' % (k, v, kind))
    if d.get('strategy') and any(c.isdigit() for c in d['strategy']):
        p.append('strategy: digits (PRIMER 5: in words)')
    return p


def main():
    plan = plan_rows()
    want = [r['type'] for r in plan]
    problems, todo = [], []
    if sorted(want) != sorted(TECHS):
        problems.append('TECHS keys differ from the plan: missing %s, extra %s'
                        % (sorted(set(want) - set(TECHS)), sorted(set(TECHS) - set(want))))
    for t in want:
        d = TECHS.get(t, {})
        problems += ['%s %s' % (t, x) for x in check(t, d)]
        empty = [k for k in FIELDS if not d.get(k)]
        if empty:
            todo.append('%-38s to fill: %s' % (t, ' '.join(empty)))
    if problems:
        raise SystemExit('LT: NOT WRITTEN\n  ' + '\n  '.join(problems))
    tsv = ['type\tadvisor\tflavors\teffects\tquote_source\n']
    texts, art = [], ['id\tkind\tsubject\tbrief\n']
    for t in want:
        d = TECHS[t]
        tsv.append('\t'.join((t, d['advisor'], d['flavors'], d['effects'], d['quote_src'])) + '\n')
        key = 'TXT_KEY_' + t
        for suf, field in (('', 'name'), ('_PEDIA', 'pedia'), ('_QUOTE', 'quote'), ('_STRATEGY', 'strategy')):
            if d.get(field):
                texts.append((key + suf, d[field]))
        if d.get('icon'):
            art.append('hz_tech_%s\ticon\t%s (technology)\t%s\n' % (t[len('TECH_HZ_'):].lower(), d['name'], d['icon']))
    out = {
        os.path.join(LT, 'techs_LT.tsv'): ''.join(tsv),
        os.path.join(TXT_DIR, 'Horizons_LT_CIV4GameText.xml'):
            "<?xml version='1.0' encoding='UTF-8'?>\n<!-- Horizons batch LT (round 15 \"The Long Voyages\"): texts of the "
            "nine technologies; generated by content/r15/staging/LT/_work/gen_lt.py -->\n<Civ4GameText "
            "xmlns=\"http://www.firaxis.com\" xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" "
            "xsi:schemaLocation=\"http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd\">\n" +
            ''.join('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % kv for kv in texts) +
            '</Civ4GameText>\n',
        os.path.join(HERE, 'art_LT.tsv'): ''.join(art),
    }
    os.makedirs(TXT_DIR, exist_ok=True)
    n = 0
    for p, s in out.items():
        if not os.path.isfile(p) or io.open(p, encoding='utf-8').read() != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
            n += 1
    print('LT: %d technologies, %d texts, %d button requests; %d file(s) written' % (len(want), len(texts), len(art) - 1, n))
    for line in todo:
        print('  ' + line)
    if todo:
        print('  (%d technologies not complete; the plan\'s unlocks are in PLAN_UNLOCKS for the strategy texts)' % len(todo))
    return 0


if __name__ == '__main__':
    sys.exit(main())
