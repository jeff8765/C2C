# -*- coding: utf-8 -*-
"""weave_report5.py - section (vi) of TECH_WEAVE_REPORT.md: what step 5 (`techweave.py emit` / `verify`) wrote.

Called by weave_report.cmd_report; reads weave\\out\\emit_summary.json and weave\\verify_last.txt as they are on disk
(run emit and verify before report).
"""
from __future__ import print_function
import collections
import json
import os

import techweave as tw
import weave_emit as we


def step5_lines(plan):
    L = []
    w = L.append
    out = os.path.join(tw.HERE, 'out')
    summ = None
    p = os.path.join(out, we.SUMMARY)
    if os.path.isfile(p):
        try:
            summ = json.load(open(p, encoding='utf-8'))
        except Exception:
            summ = None
    w('## (vi) Step 5: the emitted files, the cost lever, verify')
    w('')
    if summ is None:
        w('`python techweave.py emit` has not been run yet (no `weave\\out\\emit_summary.json`).')
        w('')
        return L
    n_keys = 4 * len(plan)
    w('`python techweave.py emit` reads the plan, the snapshot, the live core tech file (read only) and the authors\' '
      'staging folders, and writes five files into `HorizonsDev\\content\\r7\\weave\\out\\` - nothing else, nothing '
      'under `Assets`. Last run: %s.' % summ.get('generated', '?'))
    w('')
    w('| file | what it is |')
    w('|---|---|')
    w('| `%s` | the module tech file: the %d new technologies in grid order (header and root as ENGINE_FACTS_R7_TECH (a), '
      'tags in the order the live file uses). Goes to `Assets\\Modules\\Horizons\\`. |' % (we.MODULE_XML, summ.get('n_techs', len(plan))))
    w('| `%s` | the stand-alone installer of the changes to EXISTING technologies (a byte copy of '
      '`weave\\%s`): `check` / `apply` / `revert`, each with `[--root <mod root>]` |' % (we.PATCH_SCRIPT, we.PATCH_SCRIPT))
    w('| `%s` | its data, one line per tech: old and new `iGridX`, OR list and AND list of every enabled tech that '
      'changes (%d techs move, %d prerequisite lists change), and the SHA-256 of the original core file |'
      % (we.PATCH_DATA, summ.get('n_existing_moved', 0), summ.get('n_existing_lists_changed', 0)))
    w('| `%s` | the text keys of new techs that no staged batch (`staging\\T?\\XML\\GameText\\...`) defines yet, in the '
      'validated shape of the game\'s text files: the name (= the plan\'s display name) and a short neutral placeholder '
      'for `_PEDIA`, `_QUOTE`, `_STRATEGY`. Now %d keys; %d of the %d keys are defined by staged batches. It never '
      'defines a key that a staged batch defines (emit must be re-run when texts arrive; verify fails on a stale file). |'
      % (we.PLACEHOLDER, summ.get('placeholder_keys', 0), summ.get('staged_tech_text_keys', 0), n_keys))
    w('| `%s` | what the run read and wrote: cost factor, author tables, techs on default data, rejected values, '
      'warnings, the SHA-256 of the four files above |' % we.SUMMARY)
    w('')
    w('* emit is deterministic: the same plan, author tables and staged texts give byte-identical files, and a file whose '
      'content did not change is not rewritten.')
    w('* emit stops without writing when `check` has a violation, or when the core tech file is no longer the snapshot the '
      'plan was made on (`tech_graph.tsv`: cell, cost, era, disabled flag and both lists of all 944 techs are compared). '
      'When the game\'s core file is already patched, its `CIV4TechInfos.xml.pre-horizons.bak` is taken as the original, '
      'so emit and verify keep working after an install.')
    w('* **The module file and the core patch are one unit** (ENGINE_FACTS_R7_TECH (a): a patched core file without the '
      'module file crashes the game at start, without a message). Install = module file first, then `apply`; removal = '
      '`revert` first, then delete the module file.')
    w('')
    # ------------------------------------------------------------------ entries
    w('### The new entries')
    w('')
    w('Per technology: `Type`; `Description`, `Civilopedia`, `Strategy`, `Quote` = `TXT_KEY_<Type>` plus nothing, '
      '`_PEDIA`, `_STRATEGY`, `_QUOTE`; `Advisor` and `Flavors` from the author; `iCost` = the plan\'s cost x '
      '`COST_FACTOR`; `Era`; `iAsset` by the live era convention of ENGINE_FACTS_R7_TECH (c) (Medieval 24, Renaissance '
      '32, Industrial 40, Atomic and later 48; where the live era uses several values - Prehistoric 2 / 4 / 8, Ancient '
      '8 / 16, Classical 16 / 24 - the one that the live techs of the tech\'s cost column use most); `bTrade` 1; '
      '`iGridX`, `iGridY`; `OrPreReqs` with exactly one entry, `AndPreReqs` only where the plan has one; `Sound` = '
      '`SoundMP` = `AS2D_TECH_GENERIC`; `Button` = `Art/Interface/Buttons/Horizons/hz_tech_<name in lower case>.dds`; and '
      'the author\'s optional effect at the place where the live file puts that tag. Nothing else: no `iAIWeight`, no '
      '`iAITradeModifier`, `iPower` only where an author asks for it.')
    w('')
    w('Author data: `HorizonsDev\\staging\\<thread>\\techs_<thread>.tsv` (header `type advisor flavors effects '
      'quote_source`). The advisor must be one of the six live ones, a flavour one of the eight live ones with a value '
      '1-10, an effect one of the white list of the contract (`iTradeRoutes:1`, `iHealth:1`, `iHappiness:1`, '
      '`iWorkerSpeedModifier:n`, `iFeatureProductionModifier:n`, `iGlobalTradeModifier:n`, '
      '`iGlobalForeignTradeModifier:n`, `iTradeMissionModifier:n`, `DomainExtraMoves:DOMAIN_SEA=1`, `bGoodyTech:1`, '
      '`iPower:n`). Anything else is **REJECTED**: it is not written (a rejected advisor or flavour list is replaced by '
      'the thread default), the line is printed, emit exits 1 and verify fails - the files are complete and loadable all '
      'the same. What only the guide forbids (more than one effect on a tech, a value outside the guide\'s range, '
      '`bGoodyTech` after the Classical era, fewer than two or more than four flavours, `FLAVOR_MILITARY` above 3, more '
      'than a third of a thread with an effect, a tech without a row) is written and printed as a **WARNING**. A thread '
      'without a table, and a tech without a row, runs on the neutral defaults of its thread (`THREAD_DEFAULTS` in '
      '`weave_emit.py`: an advisor and two flavours, no effect).')
    w('')
    tables = summ.get('author_tables', {})
    defaults = summ.get('techs_on_default_author_data', {})
    effects = summ.get('effects_written', {})
    by_thread = collections.OrderedDict()
    for n in plan:
        by_thread.setdefault(n.thread, []).append(n)
    w('State of the last run: %d of the %d threads have a table; **%d techs ran on thread defaults**; %d techs carry an '
      'effect; %d values rejected; %d warnings.' % (len(tables), len(by_thread), summ.get('n_on_defaults', 0), len(effects),
                                                   len(summ.get('rejected', [])), len(summ.get('warnings', []))))
    w('')
    w('| thread | techs | author data | on defaults | effects written |')
    w('|---|---|---|---|---|')
    for th, techs in by_thread.items():
        adv, fl = we.THREAD_DEFAULTS.get(th, we.FALLBACK_DEFAULT)
        dflt = defaults.get(th, [])
        eff = ['%s %s' % (n.name, ', '.join(effects[n.type])) for n in techs if n.type in effects]
        w('| %s | %d | %s | %s | %s |' % (
            th, len(techs), ('`%s`' % tables[th]) if th in tables else 'none yet',
            ('%d (%s; %s)' % (len(dflt), adv, ', '.join('%s %d' % f for f in fl))) if dflt else '-',
            '; '.join(eff) or '-'))
    w('')
    for label, key in (('Rejected', 'rejected'), ('Warnings', 'warnings')):
        if summ.get(key):
            w('%s:' % label)
            w('')
            for r in summ[key]:
                w('* %s' % r)
            w('')
    # ------------------------------------------------------------------ the lever
    w('### The cost lever')
    w('')
    w('`COST_FACTOR` in `weave\\weave_emit.py` (default 1.0; this run: **%g**) multiplies the `iCost` of the NEW techs '
      'only (rounded half up, never below 1); existing techs are never re-costed. At 1.0 a new tech costs what its '
      'column costs (in an inserted column: the rounded geometric mean of the two neighbouring columns). To make the '
      'woven techs cheaper set it below 1 (for example 0.8), or run `python techweave.py emit --cost-factor=0.8` for one '
      'run; then `python techweave.py verify`. The factor is written into the header comment of the module file and into '
      '`emit_summary.json`; verify reads it there and checks every new `iCost` against plan cost x factor. With a factor '
      'other than 1 a column holds two costs (the old techs\' and the new techs\'), which the engine does not mind '
      '(ENGINE_FACTS_R7_TECH D4: one cost per column is a convention of the live file). `cost_col` of the plan - the '
      'column the building cost table is read at - does not change with the lever.' % float(summ.get('cost_factor', 1.0)))
    w('')
    # ------------------------------------------------------------------ the patch script
    w('### The core patch script')
    w('')
    w('`python apply_core_patch_techs.py check | apply | revert [--root <mod root>]` (the command line of round 6\'s '
      '`apply_core_patch_ay.py`; without `--root` the mod is the one the script lies in). Its data is '
      '`core_patch_techs.json` beside it; the folder can be copied as it is.')
    w('')
    w('* **apply** makes `CIV4TechInfos.xml.pre-horizons.bak` once from the live file (never overwritten) and then '
      'always generates the live file from that backup, so it is idempotent and replaces an older version of the patch '
      'in place. It changes, inside ENABLED entries only: the number of the `<iGridX>` line, the type name inside an '
      'existing `<PrereqTech>` line, new `<PrereqTech>` lines before `</AndPreReqs>`, and a new `<AndPreReqs>` block '
      'behind `</OrPreReqs>` where a tech had none. Every other byte, all 137 comments and the 120 disabled entries stay. '
      'It refuses when the file is damaged, and while a technology the patch names is defined neither by the core file '
      'nor by a module tech file below `<root>\\Assets\\Modules` (`--no-module-check` for a copy no game will load).')
    w('* **revert** writes the backup\'s bytes back and deletes the backup. Without a backup it undoes its own edits '
      'and writes the result only if its SHA-256 is that of the original recorded in the data.')
    w('* **check** prints one line, `CIV4TechInfos.xml: <state> - <detail>`, and never writes:')
    w('')
    w('| state | exit | meaning |')
    w('|---|---|---|')
    w('| `unpatched` | 0 | the file holds the original values (no backup, or a backup identical to the file) |')
    w('| `patched and current` | 0 | the file is exactly what the script and its data make of the backup |')
    w('| `patched but stale` | 1 | the file differs from its backup only in lines the script may change, but not as the '
      'current data says (an older patch): run apply |')
    w('| `damaged` | 3 | anything else: edited by hand, backup missing or not the original, a stray `*_CIV4TechInfos.xml` '
      'in the folder, the data does not fit the file |')
    w('| `patched ...; BUT ... NO module tech file` | 4 | the crash state: core file patched, new techs not installed |')
    w('')
    w('* apply / revert exit 0 on success, 1 when they cannot do it, 2 when refused: they refuse to run while '
      '`Civ4BeyondSword.exe` is running if `<root>` is a mod folder the game can load (the script\'s own mod, or any '
      'folder whose parent is called `Mods`); a scratch copy elsewhere is not checked. The only files the script ever '
      'creates in `XML\\Technologies` are the backup, `CIV4TechInfos.xml.hz-tmp` while writing, and '
      '`CIV4TechInfos.xml.hz-damaged` (a copy of a damaged file that revert replaces) - none of them is a name the game '
      'loads.')
    w('')
    # ------------------------------------------------------------------ verify
    w('### verify')
    w('')
    w('`python techweave.py verify` (about 15 seconds; exit code 1 on any failed check) builds a scratch tree '
      '`weave\\_verify\\run_<pid>\\root` with a COPY of the original core tech file and the emitted module file, runs the '
      'emitted patch script on it with `--root`, reads the patched core file and the module file with an independent '
      'parser (`xml.etree`), and checks:')
    w('')
    w('* the emitted files are the ones emit wrote, from the current plan; the script in `out` is its source;')
    w('* the script: refuses without the module file; `unpatched` -> apply -> `patched and current` -> apply again changes '
      'nothing; the backup is the original; the crash state is named; a stale file is told from a damaged one and '
      'repaired; a damaged file and a stray core file are refused; revert gives the original bytes back and removes the '
      'backup; revert without a backup does the same;')
    w('* the diff: only `<iGridX>` lines, `<PrereqTech>` lines and `<AndPreReqs>` tags differ; comments, line ends and '
      'the missing final line break are as before; all disabled entries are byte-identical;')
    w('* the graph in the two files IS the planned graph (cell, cost, era, disabled flag, both lists of all 1,085 techs), '
      'and `check` - every rule of the weave - has 0 violations on the graph read from the files;')
    w('* test T0 of ENGINE_FACTS_R7_TECH: every prerequisite name exists and is enabled, no cycle, no Type twice, cells '
      'unique among enabled techs, `iGridY` odd 1..19, `iGridX` >= 1, every OR prerequisite strictly left, `iCost` >= 1, '
      'eras contiguous increasing column blocks, every tech forced through the gateway of its era and each gateway '
      'through the one before, the required tags present, the era / advisor / flavour / domain / sound names of the new '
      'techs are names the core file itself uses, all four text keys of every new tech defined exactly once (staged '
      'batch or placeholder file), no stray `*_CIV4TechInfos.xml` in the live `XML\\Technologies`;')
    w('* every new entry tag by tag against the plan and the authors\' tables as they are NOW (so a table or text that '
      'changed after emit makes verify fail: run emit again).')
    w('')
    log = os.path.join(tw.HERE, 'verify_last.txt')
    if os.path.isfile(log):
        lines = [l.rstrip() for l in open(log, encoding='utf-8').read().splitlines() if l.strip()]
        w('The last run (`weave\\verify_last.txt`):')
        w('')
        w('```')
        for l in lines:
            w(l if len(l) <= 230 else l[:227] + '...')
        w('```')
        w('')
    w('What verify cannot prove - it needs the running game (tests T1 to T8 of ENGINE_FACTS_R7_TECH (d)): that a module '
      'tech file loads at all (no `*_CIV4TechInfos.xml` module file has ever been loaded in this mod: UNVERIFIED there), '
      'the old save, the tree and pedia pictures, the AI. Two things a tester should know: the button files '
      '`hz_tech_*.dds` are named but must exist before a picture test; and a technology that unlocks nothing, has no '
      'direct effect and no `iAIWeight` is worth exactly 1 to the AI (ENGINE_FACTS_R7_TECH section 12: flavours alone '
      'give no value) - the new techs get their value from the buildings the thread batches hang on them, so in a probe '
      'with the tech file alone the AIs take them late (as the first step of a path to something better, or last among '
      'the open techs), which the same section calls safe.')
    w('')
    return L
