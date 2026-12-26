"""Grep the candidate themes / wonders against the live game (names_live_r14.tsv, gametext_live_r14.tsv; core + modules + r13 staged)."""
import csv
import os
import re
import sys

OUT = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cand_data as C  # noqa: E402

N = list(csv.DictReader(open(os.path.join(OUT, 'names_live_r14.tsv'), encoding='utf-8'), delimiter='\t'))
ITEM = [(r['cls'], r['type'], r['name'], r['src'], (r['type'] + ' ' + r['name'].upper().replace(' ', '_').replace('-', '_').replace("'", ''))) for r in N]
TXT = []
for line in open(os.path.join(OUT, 'gametext_live_r14.tsv'), encoding='utf-8'):
    k, _, v = line.rstrip('\n').partition('\t')
    TXT.append((k, v.upper().replace(' ', '_').replace('-', '_').replace("'", '')))
TECH = {}
for r in csv.DictReader(open(os.path.join(OUT, 'techs_live_r14.tsv'), encoding='utf-8'), delimiter='\t'):
    TECH[r['type']] = (int(r['col']), r['name'], r['era'])
KIND = ('building', 'project', 'tech', 'unit', 'civic', 'improvement', 'bonus', 'feature', 'corporation', 'religion', 'promotion', 'specialist')


def items(rx):
    r = re.compile(rx)
    return ['%s %s "%s" [%s]' % (c, t, n, s) for c, t, n, s, hay in ITEM if c in KIND and r.search(hay)]


def texts(rx):
    r = re.compile(rx)
    return [k for k, v in TXT if r.search(v)]


def short(lst, n=4):
    return ' | '.join(lst[:n]) + (' (+%d)' % (len(lst) - n) if len(lst) > n else '')


# ---- themes: hand verdict after reading the hits (2026-12-05). fresh = no live item on the subject;
# partial = 1-3 live items, a thread still has room (say which item to build around or avoid); covered = drop.
VERDICT = {
    'the Rostrum': 'covered (core Oratory tech, School of Rhetoric)', 'the Toll': 'covered (Customs Office, Tax Office, Ancient Customs)',
    'the Hoist': 'covered (Pulley tech, 4 crane buildings)', 'the Quarry': 'covered (core quarries)', 'the Shelf': 'covered (40 library/archive items)',
    'the Herbal': 'covered (Apothecary, Pharmacy, Factory Pharma)', 'the Hide': 'covered (Tannery, Factory Leather)', 'the Beam': 'covered (Carpentry tech, carpenters)',
    'the Caravan': 'covered (pack Caravanserai, Fondaco, Kontor)', 'the Scriptorium': 'covered (core Scriptorium + pack)', 'the Key': 'covered (Locksmith, Gold Vault)',
    'the Lather': 'covered (Soap Making tech, Soap Maker, Laundry Hut)', 'the Policy': 'covered (Insurance tech, Insurance Office, Underwriters Room)',
    'the Dance': 'covered (21 dance items)', 'the Spark': 'covered (Fireworks Shop)', 'the Chisel': 'covered (Sculpture tech, workshops)',
    'the Cabinet': 'covered (Furniture Making tech, 3 buildings)', 'the Club': 'covered (23 clubs)', 'the Spoke': 'covered (Bicycles tech, Bicycle Shop)',
    'the Needle': 'covered (Sewing tech, Fashion House)', 'the Trowel': 'covered (Archeology tech, Archaeology Lab)', 'the Echo': 'covered (Acoustics tech)',
    'the Salt': 'covered (Salt Processing etc.)', 'the Camp': 'covered (Hostel, Youth Center)', 'the Clod': 'covered (pack Soil Mechanics, Soil Genesis)',
    'the Ropeway': 'covered (core Cable Cars, Aerial Basket Ropeways)', 'the Signpost': 'covered (pack Wayfinding tech, Golden Milestone)',
    'the Toybox': 'covered (Toy Maker, Toy Store, pack Adventure Playground)', 'the Piste': 'covered (Ice Rink, Ski Resort, Ski Patrol)',
    'the Ramp': 'covered (pack Braille Press, School for the Deaf, Deaf Society)', 'the Ring Vaccination': 'covered (pack smallpox, polio, rinderpest projects)',
    'the Mainframe': 'covered (core supercomputers)', 'the Raft': 'covered (core Seastead, floating cities)',
    'the Vessel': 'partial (core Cannery only)', 'the Mill-race': 'partial (pack Fulling Mill, Tide Mill)', 'the Instrument': 'fresh (hits are MUSICAL instrument makers)',
    'the Patent': 'partial (core Patent Office)', 'the Quill': 'partial (Factory Pencils)', 'the Palette': 'partial (prehistoric Natural Pigments tech only)',
    'the Proof': 'fresh (hit is a hyperspace building named after Poincare)', 'the Desk': 'fresh (hits are "profiling" substrings)',
    'the Field Note': 'fresh (only Astroanthropology)', 'the Survey': 'partial (Applied Sociology Lab, Computational Sociology, Settlement House)',
    'the Lamp-bearer': 'fresh (hits are Wet Nurse / Tree Nursery)', 'the Bore': 'partial (tunnel wonders exist: Transatlantic, Channel; no tunnelling thread)',
    'the Mend': 'partial (restoration items are ecological, not heritage)', 'the Index': 'partial (pack Mundaneum)', 'the Panel': 'partial (Modular Construction Firm)',
    'the Lifeline': 'partial (pack Marshall Plan)', 'the Ambulance': 'partial (future trauma wards only)', 'the Veil': 'partial (pack Data Protection Office)',
    'the Blueprint': 'partial (core Bauhaus School)', 'the Orbit Studio': 'partial (zero-g arenas exist; zero-g arts do not)', 'the Reef': 'partial (coral items are not restoration)',
    'the Brine': 'partial (core Desalination Plant)', 'the Biome': 'partial (phage clinic, microbiome vats)', 'the Fieldwork': 'partial (pack Mars Sample Return)',
    'the Passport': 'partial (pack Climate Passport civic)', 'the Signal Box': 'fresh', 'the Measure': 'partial (core Metric System building)',
    'the Pension': 'partial (pack National Insurance civic, Social Security Office)', 'the Patron': 'partial (core Art Patronage)',
    'the Windcatcher': 'partial (pack Air Conditioning tech)',
    'the Ballot': 'partial (core Womens Suffrage, Digital Voting; pack Universal Suffrage civic; no ballot or election items)',
    'the Tile': 'fresh (hits are Fireproofing / Vale Roofing substrings)', 'the Leprosarium': 'fresh (core Disease (Leprosy) is the illness, no care)',
    'the Spa': 'partial (core Health Spa)', 'the Stamp': 'partial (pack UPU Monument)', 'the Dew': 'partial (core Atmospheric Water Generator)',
}


def verdict(name, n_items):
    key = name.split(':')[0]
    if key in VERDICT:
        return VERDICT[key]
    return 'fresh' if n_items == 0 else 'CHECK'


rows = []
for era, name, span, subj, anchors, trx in C.THEMES:
    ti = items(trx)
    an = []
    nfree = 0
    for kind, aname, arx in anchors:
        ai = items(arx)
        nfree += 0 if ai else 1
        an.append('%s: %s [%s]' % (kind, aname, 'free' if not ai else 'TAKEN ' + short(ai, 2)))
    rows.append([era, name, verdict(name, len(ti)), span, subj, ' ; '.join(an), '%d/%d' % (nfree, len(anchors)), trx, str(len(ti)), short(ti, 5), str(len(texts(trx)))])
with open(os.path.join(OUT, 'theme_candidates_r14.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(['era_focus', 'theme', 'verdict', 'era_span', 'subject', 'anchors (check)', 'anchors_free', 'theme_regex', 'live_items_matching_theme',
                       'live_items_examples', 'text_keys_matching_theme']) + '\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')

# ---- wonders
ERA = [(-800, 500, 36, 46), (500, 1450, 48, 60), (1450, 1750, 62, 77), (1750, 1900, 79, 95), (1900, 1970, 97, 119), (1970, 2030, 121, 137)]


def colfor(year):
    for a, b, c0, c1 in ERA:
        if a <= year < b:
            return int(round(c0 + (c1 - c0) * (year - a) / float(b - a)))
    return None


OVERRIDE = {  # regex hits that are NOT this monument (read by hand 2026-12-05)
    'Church of the Intercession on the Nerl': 'hit = "Containerless" (substring)',
    'United States Capitol': 'hits = Capitol Records Tower, Intergalactic Capitol (other things)',
    'Spirit of St. Louis transatlantic flight': 'hit = "Spirit of Steam" (substring)',
    'Kariba Dam': 'hit = unit Abu Kariba (a person)',
    'Parkes radio telescope': 'hit = unit Henry Parkes (a person)',
    'The Night Watch': 'hit = Night Watch Fire (another thing)',
    'Schoenbrunn Palace': 'hit = Tiergarten Schoenbrunn (the zoo, not the palace)',
    'Ulugh Beg Observatory': 'hit = unit Ulugh Beg (great person), no observatory',
    'Vijayanagara (Hampi)': 'hits = Culture (Vijayanagara) + a unit; no Hampi monument',
    'Chavin de Huantar': 'hit = Culture (Chavin) only; no temple',
    'Huaca del Sol': 'hits = Teotihuacan pedia / Huaca Guardians unit; no Huaca del Sol',
    'Stone Town of Zanzibar': '',
}
wr = []
for name, rx, place, year, hint, kind in C.W:
    it = items(rx)
    if name in OVERRIDE and it:
        it_note = OVERRIDE[name]
        it = []
    else:
        it_note = ''
    tk = texts(rx)
    t = ''
    if hint:
        t = 'TECH_' + (hint[1:].upper() if hint.startswith('~') else hint.upper())
        if hint.startswith('~'):
            t = 'TECH_HZ_' + hint[1:].upper()
    col = TECH[t][0] if t in TECH else ''
    wr.append(dict(name=name, place=place, date=year, kind=kind, tech=t if t in TECH else ('?' + t if t else ''), col=col, date_col=colfor(year) or '',
                   era=TECH[t][2] if t in TECH else '', regex=rx, status='IN GAME' if it else 'free', items=short(it, 3) or it_note, n_text=len(tk),
                   text_keys=short(tk, 3)))
wr.sort(key=lambda r: (r['status'] != 'free', r['col'] if r['col'] != '' else 999))
with open(os.path.join(OUT, 'wonder_candidates_r14.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(wr[0].keys()) + '\n')
    for r in wr:
        f.write('\t'.join(str(v) for v in r.values()) + '\n')
free = [r for r in wr if r['status'] == 'free']
print('themes', len(rows), 'wonders', len(wr), 'free', len(free), 'in game', len(wr) - len(free))
print('bad hints', [r['tech'] for r in wr if r['tech'].startswith('?')])
from collections import Counter  # noqa: E402
print('verdicts', Counter(r[2].split(' ')[0] for r in rows))
print('usable (fresh+partial) per era', Counter(r[0] for r in rows if not r[2].startswith('covered')))
for r in rows:
    if r[2] in ('CHECK',) or r[2] == 'fresh':
        print(r[0], r[1][:40], r[2], r[6], 'theme items', r[8], '|', r[9][:160])
