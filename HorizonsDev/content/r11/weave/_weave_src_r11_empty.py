# -*- coding: utf-8 -*-
"""weave_src_r11.py - the decisions of ROUND 11 ("Grandeur") in the tech weave (authoring source; the architect's).

Rounds 7 and 8 are installed and FROZEN: `python techweave.py build` carries their 316 rows from
r8_frozen\\TECH_PLAN_R8.tsv (only x_new may change) and adds the entries below; it writes ONE plan,
content\\r11\\TECH_PLAN_R11.tsv (column `round` = 7, 8 or 11).

COLUMNS  round-11 inserted grid columns: (OLD column after which it is inserted, note).  OLD numbering = the columns of
         the UNWOVEN core tree (inputs\\tech_graph.tsv; live = old for columns 1-25).  Rules (check):
           * only at an ERA END: right of an era's LAST old column (rule `column`, conf.R11_COLUMNS_AT_ERA_ENDS);
             the era ends are OLD 31 Ancient, 40 Classical, 49 Medieval, 60 Renaissance, 70 Industrial, 85 Atomic,
             98 Information, 109 Nanotech, 122 Transhuman (survey_r11.txt part B); a column there belongs to the era
             on its LEFT
           * never at or before live column 24 (rule `cutoff`; old 18, the Prehistoric end, is therefore closed)
           * at least 3 techs per column (MIN_PER_NEW_COLUMN)
         In a gap where rounds 7 / 8 already inserted columns, round 11's stand RIGHT of them: after old 31 round 8 has
         '31+', so round 11's first column there is '31+2' (the earlier columns keep their slot names and costs).
NEW      one entry per round-11 tech:
           N(type, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None, thread=None, name=None, note='')
           type  TECH_HZ_<NAME> - new, unique (not a core / round-7 / round-8 Type)
           slot  old-column style: '40' = existing column 40, '31+2' = the 2nd inserted column after old 31 (a
                 round-11 tech MAY sit in a free cell of an earlier round's column: '31+' is round 8's)
           row   iGridY (odd, 1..19), one tech per cell
           or_   display name (or TECH_ Type) of the ONE OR prerequisite (the arrow), strictly LEFT, at most
                 MAX_ARROW_R11 = 8 columns away; a core, round-7, round-8 or round-11 tech (column <= 24 is fine)
           and_  display names of the AND prerequisites (0-3 icons); core, round-7, round-8 or round-11 techs
           to    CORE techs that shall require it: (name, form[, replaced]) - form 'a' = it replaces the dependent's OR
                 prerequisite `replaced` (default: our OR), 'b' = it replaces the AND `replaced`, 'c' = it is added as
                 an AND.  NOT a round-7 / round-8 tech (their rows are frozen), NOT form a / b with a round-7 / round-8
                 tech as `replaced`, and NOT a tech at live column <= 24 (rule `cutoff`: no new prerequisite there).
                 Round-11 techs that require it are found automatically (form n).
           dev   the reason, when the entry differs from TECH_DRAFT_R11.tsv (only if that draft file exists)
           leaf  True = a religion founding tech (nothing may require it; not on the path to the capstone)
           era   the era (PREHISTORIC .. STELLAR) - required unless the draft gives it; must be the column's era
           thread, name, note   the thread code (BATCHES_R11.tsv), display name and one-line note - required when
                 there is no TECH_DRAFT_R11.tsv (then each entry is its own draft row)
         Every non-leaf tech needs a dependent (`to` or a round-11 tech that requires it) and must lie on the mandatory
         path to TECH_KARDASHEV_ASCENSION; its era gateway must be among its necessary prerequisites.
Example (not live):
    COLUMNS = [(31, 'ANCIENT: room at the end of the era')]
    N('TECH_HZ_EXAMPLE', '31+2', 5, 'Trade', ['Writing'], [('Philosophy', 'c')],
      era='ANCIENT', thread='RB', name='Example', note='one line')
"""

COLUMNS = []

PRUNE_IMPLIED_ANDS = True

NEW = []


def N(type_, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None, thread=None, name=None, note=''):
    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,
                'thread': thread, 'name': name, 'note': note})


# --------------------------------------------------------------------------------------------------------------
# round 11 entries go here (none yet)
# --------------------------------------------------------------------------------------------------------------
