# -*- coding: utf-8 -*-
"""Round 7: make the older guide-page generators (gen_xx, gen_xy, gen_og, gen_qg, gen_sg, gen_ag) know the 141
technologies woven into the tree by round 7.

Why: `hz_refs.json` describes the game WITHOUT the pack, so it has no TECH_HZ_* technology. Since round 7,
`tools/rehome_apply.py` moves some of the pack's own older buildings onto those technologies (marked lines
`<!-- hz-rehome r7: was TECH_... -->` in the staged batches), and a generator that looks such a building's technology up
in `hz_refs.json` stopped ("unknown tech TECH_HZ_COMMON_LAW", 2026-11-15 00:09). The first assembly of round 7 passed
only because those generators ran before the re-home step.

    import hz_r7_techs; hz_r7_techs.extend(R)

adds every technology of `content/r7/TECH_PLAN_R7.tsv` to R['techs'] in the reference file's own shape: `era` (the
engine's era Type; the plan's STELLAR is the engine's C2C_ERA_GALACTIC), `x` = the plan's `cost_col` (the column in
the OLD numbering, the same scale as `x` of the live entries, so sorting stays right), `y`, `enabled`, `desc` (display
name), `gx` = the new grid column, `pos`. Existing entries are never changed. Read-only; writes nothing.
"""
import csv, io, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(os.path.dirname(HERE), 'content', 'r7', 'TECH_PLAN_R7.tsv')
# Round 8 (2026-11-15): rehome_apply_r8.py moves more of the pack's older buildings onto ROUND-8 technologies, so the
# helper reads round 8's plan when it exists: it holds round 7's 141 rows unchanged and the round-8 rows after them.
_PLAN_R8 = os.path.join(os.path.dirname(HERE), 'content', 'r8', 'TECH_PLAN_R8.tsv')
if os.path.isfile(_PLAN_R8):
    PLAN = _PLAN_R8
ERAS = {'PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN'}


def extend(R, plan=PLAN):
    if not os.path.isfile(plan):
        return 0
    n = 0
    with io.open(plan, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            t = (row.get('type') or '').strip()
            if not t or t in R['techs']:
                continue
            era = (row.get('era') or '').strip().upper()
            if era == 'STELLAR':
                era_type = 'C2C_ERA_GALACTIC'
            elif era in ERAS:
                era_type = 'C2C_ERA_' + era
            else:
                raise SystemExit('hz_r7_techs: %s has an unknown era %r in %s' % (t, era, plan))
            x = int(float(row['cost_col']))
            R['techs'][t] = {'era': era_type, 'x': x, 'y': int(row.get('y') or 0), 'enabled': True,
                             'desc': row['name'].strip(), 'gx': int(row['x_new']), 'pos': float(x)}
            n += 1
    # Round 11 (tools-B, 2026-11-28): rehome_apply_r11.py may move older buildings onto ROUND-11 technologies - the
    # placed technologies of content/r11/TECH_PLAN_R11.tsv (hz_r11.cost_rows: a plan row with a cost column; a draft-only
    # one has no column and is not added) join the same way. Only Types the reference lacks are added, so a generator
    # whose content names no round-11 technology writes exactly what it wrote before. Not with HZ_NO_R11=1 / --no-r11.
    if plan == PLAN:
        import sys
        sys.path.insert(0, HERE)
        import hz_r11
        if not hz_r11.no_r11():
            for t, cc, pos, name, era, gx in hz_r11.cost_rows():
                if t in R['techs']:
                    continue
                e = (era or '').strip().upper().replace('C2C_ERA_', '')
                era_type = 'C2C_ERA_GALACTIC' if e in ('STELLAR', 'GALACTIC') else 'C2C_ERA_' + e
                R['techs'][t] = {'era': era_type, 'x': cc, 'y': 0, 'enabled': True, 'desc': name,
                                 'gx': gx if gx is not None else cc, 'pos': pos}
                n += 1
    return n
