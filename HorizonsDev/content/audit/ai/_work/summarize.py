# Headline numbers for AI_AUDIT.md from ai_tag_coverage.tsv, mechanics_inventory.tsv and visibility_summary.tsv.
import os, csv, collections
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H)
def rd(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))
tags = [r for r in rd(os.path.join(A, 'ai_tag_coverage.tsv')) if not r['tag'].startswith('[')]
print('tags', len(tags), collections.Counter(r['status'] for r in tags))
print('in_1649', collections.Counter(r['in_1649'] for r in tags))
NONEFFECT = {'iAsset', 'iPower', 'iConquestProb', 'bNukeImmune', 'bNeverCapture', 'iHurryCostModifier', 'ObsoleteTech', 'ObsoletesToBuilding', 'bTeamShare', 'Flavors', 'iAIWeight'}
print('\nblind spots (IGNORED/PARTIAL, effect tags) ranked by Horizons+FB buildings:')
bl = [r for r in tags if r['status'] in ('IGNORED', 'PARTIAL') and r['tag'] not in NONEFFECT]
bl.sort(key=lambda r: -(int(r['n_horizons']) + int(r['n_futurebuildings'])))
for r in bl[:30]:
    print('%-34s %-8s hz %5s fb %4s core %5s' % (r['tag'], r['status'], r['n_horizons'], r['n_futurebuildings'], r['n_core']))
print('\nAI-side markers (non-effect tags):')
for r in tags:
    if r['tag'] in NONEFFECT:
        print('%-22s %-8s hz %5s fb %4s core %5s' % (r['tag'], r['status'], r['n_horizons'], r['n_futurebuildings'], r['n_core']))
m = rd(os.path.join(A, 'mechanics_inventory.tsv'))
print('\nmechanics', len(m), collections.Counter(r['ai_status'] for r in m))
print('impact x status', collections.Counter((r['impact'], r['ai_status']) for r in m))
