# -*- coding: utf-8 -*-
"""Round 9 "Firmament": the slot plan - which batch puts an ordinary building or National Wonder on which technology.

    python slots_r9.py      reads ..\\..\\TECH_DEPTH_R9.tsv, writes ..\\..\\SLOTS_R9.tsv and prints the totals

One slot = one ordinary building or National Wonder of an orbital city on that technology. Every enabled technology
of the Nanotech, Transhuman and Stellar eras gets one slot (the five "punk" technologies none: they are content-free
by design); Nanotech technologies on which an Earth city gets three or more buildings more than a cislunar city get
a second slot. Slots are dealt to the nine building batches by subject words in the technology's name, inside fixed
quotas per batch and era, in a fixed pseudo-random order so that every batch gets technologies of every column.
World Wonders (batches BX, BY, BQ) are not in this plan: they choose their technology freely (guide 6).
"""
import collections
import csv
import io
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
R9 = os.path.normpath(os.path.join(HERE, '..', '..'))

BATCHES = ['BS', 'BL', 'BM', 'BI', 'BE', 'BH', 'BC', 'BG', 'BZ']
QUOTA = {  # era -> batch -> slots (BG = charters: 8 charters + 32 line buildings)
    'Nanotech': dict(BS=15, BL=15, BM=15, BI=15, BE=15, BH=15, BC=15, BG=16, BZ=15),
    'Transhuman': dict(BS=10, BL=11, BM=10, BI=10, BE=10, BH=10, BC=11, BG=12, BZ=10),
    'Stellar': dict(BS=8, BL=8, BM=8, BI=8, BE=8, BH=8, BC=8, BG=12, BZ=8),
}
PUNK = ('Nanopunk', 'Biopunk', 'Crystalpunk', 'Cyberpunk', 'Spacepunk')
RULES = [
    ('BM', r'weapon|warmachine|ordnance|shield|cloak|invisib|defens|troid|ion beams|frost beams|disintegr|pathogen|'
           r'surveillance|cryptograph|verification|existential security|biometric|smart dust|thermal negation|'
           r'deflection|debris|replicator safeguards|nano-disassembly|acoustic'),
    ('BS', r'imaging|lensing|pulsar|kuiper|precursor|exploration|scouting|planet scanning|photonic|wavelength|'
           r'astrogation|laser links|interplanetary internet|deceleration|cosmic perspective|unification|hypermagnet|'
           r'thermodynamic|crystallograph|optronic|molecular scanning|paleontolog|astroanthropology|amplified'),
    ('BL', r'comput|quantum|helix|nucleosynth|chemistry|biochem|picotech|connectom|neuron|brain|emulation|sentien|'
           r'evolution|artificial life|microbiolog|cloning|gene enh|bionic|cryonic|ontological|singularity|mind upload|'
           r'subconscious|psychokinesis|transmutation|physiology|molecular machines|nanorobot|acoustophoresis|'
           r'biomimetic|exocortex|memory prosthes|value alignment|simulated reality|animamaterial|de-extinction|'
           r'bestiary|uplift|thought scanning|nanomorphics'),
    ('BH', r'medicine|aging|drug|recuperation|immun|nutraceut|farming|agricultur|germination|consumable|lifestyle|'
           r'sports|leagues|tourism|photosynth|ecosystem|biosecurity|homo superior|botanical|carbon capture|'
           r'environmental systems|gaia|astroecology|ecosynthesis|adaptive radiation|guided succession|'
           r'assisted migration|weather'),
    ('BI', r'manufactur|alloy|metals|extraction|mining|assembly|robotics|droid|android|personal robots|replicating|'
           r'^fusion$|electric|solar power|nanogener|wireless|programmable matter|mercury disassembly|cracking|lifting|'
           r'antimatter production|power beaming|electronics|helium|in-situ|comet harvest|volatile|atomic scale|'
           r'atomization|gossamer|levitation|voltage|liquid|mass driver|megastrong|novus'),
    ('BE', r'trade|economic|megacorp|mercantil|commons|rails|skyroads|traffic|flight|sails|tether|cycler|propulsion|'
           r'rocket|spacecraft|launch|translator|teleport|mesh network|closed economies|anti-gravity|gravity control|'
           r'phasing'),
    ('BC', r'govern|legislat|jurisprud|ethic|personhood|represent|federal|peace|heritage|archiv|semiotic|cultur|'
           r'posthuman|transhumanism|gerontocr|utopia|hivemind|holograph|synesthes|interactive glass|institution|'
           r'ancestral|social|worldship|generation ship|embryo|calculus'),
    ('BG', r'colon|megastructure|arcolog|spin gravity|architecture|urbaniz|organic cities|construction|'
           r'orbital engineering|astroengineering|artificial planets|closed ecosystems|refuges|kardashev|swarm|'
           r'stellar husbandry|synergetics'),
    ('BZ', r'terraform|lunar|planetary|planet |statite|sunshade|magnetosphere|climate|restoration|ecopoiesis|'
           r'geosculpt|artificial stars|stellar engine|jovian|abyss|subterranean|geoengineering|rover|sentient earth|'
           r'ocean world'),
]
ADV = {'SCI': ['BL', 'BS'], 'ECO': ['BI', 'BE'], 'MIL': ['BM'], 'CUL': ['BC'], 'GRO': ['BH']}


def read_tsv(p):
    with io.open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def prefs(r, second):
    name = r['name'].lower()
    out = []
    if second:      # the second slot follows what Earth builds on this technology
        for a in re.findall(r'([A-Z]{3})\d+', r['earth_adv']):
            out += ADV.get(a, [])
    for b, rx in RULES:
        if re.search(rx, name):
            out.append(b)
    seen, res = set(), []
    for b in out:
        if b not in seen:
            seen.add(b)
            res.append(b)
    return res


def main():
    techs = read_tsv(os.path.join(R9, 'TECH_DEPTH_R9.tsv'))
    left = dict((e, dict(q)) for e, q in QUOTA.items())
    assign = collections.defaultdict(list)      # type -> [batch]
    how = {}
    for era in ('Nanotech', 'Transhuman', 'Stellar'):
        rows = [r for r in techs if r['era'] == era and r['name'] not in PUNK]
        slots = [(r, False) for r in rows]
        total = sum(left[era].values())
        extra = [r for r in rows if int(r['earth_n']) - int(r['cis_n']) >= 3]
        extra.sort(key=lambda r: -(int(r['earth_n']) - int(r['cis_n'])))
        slots += [(r, True) for r in extra[:max(0, total - len(rows))]]
        rnd = random.Random(9000 + len(era))
        rnd.shuffle(slots)
        # pass 1: slots with a subject preference, pass 2: the rest go where room is left
        rest = []
        for r, second in slots:
            done = False
            for b in prefs(r, second):
                if left[era][b] > 0 and b not in assign[r['type']]:
                    assign[r['type']].append(b)
                    left[era][b] -= 1
                    how[(r['type'], b)] = 'subject'
                    done = True
                    break
            if not done:
                rest.append((r, second))
        for r, second in rest:
            cands = sorted((b for b in BATCHES if left[era][b] > 0 and b not in assign[r['type']]),
                           key=lambda b: (-left[era][b], BATCHES.index(b)))
            if not cands:
                continue        # more technologies than quota: the technology stays without a slot
            b = cands[0]
            assign[r['type']].append(b)
            left[era][b] -= 1
            how[(r['type'], b)] = 'fill'
    out = os.path.join(R9, 'SLOTS_R9.tsv')
    with io.open(out, 'w', encoding='utf-8', newline='') as f:
        f.write(u'type\tname\tera\tx\tcost_col\tslots\thow\tearth_n\tcis_n\tdeep_n\torbital_now\tearth_now\n')
        for r in techs:
            bl = assign.get(r['type'], [])
            f.write(u'\t'.join([r['type'], r['name'], r['era'], r['x'], r['cost_col'], ' '.join(bl),
                                ' '.join(how[(r['type'], b)] for b in bl), r['earth_n'], r['cis_n'], r['deep_n'],
                                r['orbital_now'], r['earth_now']]) + u'\n')
    per = collections.Counter()
    fills = collections.Counter()
    for t, bl in assign.items():
        era = [r['era'] for r in techs if r['type'] == t][0]
        for b in bl:
            per[(era, b)] += 1
            if how[(t, b)] == 'fill':
                fills[b] += 1
    print('batch  ' + '  '.join('%-10s' % e for e in QUOTA) + ' total  by-fill')
    for b in BATCHES:
        print('%-6s ' % b + '  '.join('%-10d' % per[(e, b)] for e in QUOTA) +
              ' %5d  %5d' % (sum(per[(e, b)] for e in QUOTA), fills[b]))
    print('slots', sum(per.values()), ' technologies with a slot', sum(1 for v in assign.values() if v),
          ' without', sum(1 for r in techs if not assign.get(r['type'])), ' quota left', left)


if __name__ == '__main__':
    main()
