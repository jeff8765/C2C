# -*- coding: utf-8 -*-
"""What happens if an EXISTING building or unit only arrives at a new technology (round 7 "re-homes").

    python tools\\rehome_check.py <existing Type> <new tech Type>      e.g.  BUILDING_WATERCLOCK TECH_HZ_WATER_CLOCKS
    python tools\\rehome_check.py <BONUS Type> <new tech Type>         both technologies of a bonus (TechReveal and
                                                                     TechCityTrade); one only: --kind bonus-reveal | bonus-trade
    python tools\\rehome_check.py --table staging\\TK\\rehome_TK.tsv     every row of a table (type kind old_tech new_tech why)
    options:  --brief   only the verdict line(s)        --rebuild   re-read the game (the model is cached)

Kinds of a table row: building, unit (PrereqTech), bonus-reveal (TechReveal), bonus-trade (TechCityTrade).  The two
bonus rows of one bonus are judged together.  For a bonus the tool prints both technologies, from which column the
bonus "can be had" today and after the move, and every building and unit that needs the bonus and would wait longer
(STRANDED) or shorter (helped).  What the engine does with the two tags (engine\\c2c\\Sources):
  TechCityTrade  CvCity::getNumBonuses answers 0 without it (CvCity.cpp 13160-13169): no city "has" the bonus, whoever
                 provides it - Bonus / PrereqBonuses / VicinityBonus requirements, health, happiness, trade all wait
  TechReveal     CvPlot::getBonusType(team) answers "none" without it (CvPlot.cpp 7136-7146): a MAP resource is not
                 seen and not worked for; for a manufactured bonus it is the pedia / tech-tree line and the AI's tech value
  RawVicinityBonus / PrereqRawVicinityBonuses look at the plot or at a provider building and at no technology
  (CvCity::hasRawVicinityBonus, CvCity.cpp 20918-20985): never affected by a bonus row.

For a building or unit it prints the item's present technology and cost column, the new technology's cost column, and everything that would
be STRANDED if the item only arrived at the new technology: live or staged buildings, units, projects and
technologies that need the item (PrereqInCityBuildings, PrereqOrBuildings, PrereqAmountBuildings; a unit's
PrereqAndBuildings / PrereqOrBuildings; a technology's PrereqOrBuildings) or need a bonus that the item provides
(ExtraFreeBonuses) through Bonus / PrereqBonuses / the vicinity tags, and whose own technology is EARLIER than the
item's new one.  "Earlier / later" is measured in the frozen columns of content\\r7\\cost_columns.tsv (old-column units;
a column the weave inserts after old column 25 is 25.5), never in the live grid.

A dependant counts as stranded when the move makes it wait longer than it waits today: it becomes usable at
max(its own column, what it needs); if that is later after the move, it is listed with the columns it waits.  A need
with alternatives (one of several buildings, a bonus that other buildings or the map also give) is only as late as
its earliest alternative.

Every row is judged ALONE, against the game as it is today.  A table (--table, and tools\\rehome_apply.py) is also
judged TOGETHER, all rows at once: a row that is RISKY alone because a dependant waits for the moved item is harmless
when that dependant moves with it, and two moves that are each safe can strand something when they are the two
alternatives of one requirement.  The TOGETHER line names what would really wait longer with all rows applied.

Warnings: the item is religious, a palace / capital / government-centre building or a civilization's free building,
sits on TECH_DUMMY, is named in the mod's Python, has an ObsoleteTech that would no longer be later, or stands in a
replacement / upgrade chain that the move would turn round.

The last line is always one of
    VERDICT: SAFE-EARLIER | SAFE-SAME | SAFE-LATER (nothing stranded) | RISKY (list) | FORBIDDEN (reason)
Exit code: 0 safe, 1 RISKY, 2 FORBIDDEN, 3 the question cannot be answered (unknown Type, technology not in the plan).
Read-only: nothing is changed anywhere.
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7           # noqa: E402
import rehome_model    # noqa: E402

INF = 10 ** 6
fx = hz_r7.fmt_pos
# Python files that are developer tools or generic lists: naming a Type there does not make it special
PY_HARMLESS = ('Screens/Debug/',)
NEED_PATHS = {      # kind -> [(path, how)]   how: 'and' every listed one is needed, 'or' any one of the list
    'BuildingInfo': [('PrereqInCityBuildings/BuildingType', 'and'), ('PrereqOrBuildings/BuildingType', 'or'),
                     ('PrereqAmountBuildings/PrereqBuilding/BuildingType', 'and')],
    'UnitInfo': [('PrereqAndBuildings/BuildingType', 'and'), ('PrereqOrBuildings/BuildingType', 'or')],
    'TechInfo': [('PrereqOrBuildings/PrereqOrBuilding/BuildingType', 'or'), ('PrereqBuildings/PrereqBuilding/BuildingType', 'and')],
    'ProjectInfo': [],
}
# (path, 'and' | 'or', how the requirement is met):
#   ''          the bonus in the city's trade network (CvCity::hasBonus: needs the bonus's TechCityTrade)
#   'vicinity'  hasBonus AND (on the city plot | on an owned, improved, connected radius plot whose reveal technology is
#               known | an active building of the city provides it)   - CvCity::hasVicinityBonus, CvCity.cpp 20836-20908
#   'raw'       on the city plot | on an owned radius plot | an active building of the city provides it; NO technology
#               - CvCity::hasRawVicinityBonus, CvCity.cpp 20918-20985
BONUS_PATHS = {
    'BuildingInfo': [('Bonus', 'and', ''), ('PrereqBonuses/Bonus', 'or', ''), ('PrereqBonuses/BonusType', 'or', ''),
                     ('VicinityBonus', 'and', 'vicinity'), ('RawVicinityBonus', 'and', 'raw'),
                     ('PrereqVicinityBonuses/VicinityBonus', 'or', 'vicinity'),
                     ('PrereqRawVicinityBonuses/VicinityBonus', 'or', 'raw')],
    'UnitInfo': [('BonusType', 'and', ''), ('PrereqBonuses/BonusType', 'or', '')],
    'ProjectInfo': [],
}
# kind of a bonus row -> the tag that carries the technology
BONUS_KINDS = collections.OrderedDict([('bonus-reveal', 'TechReveal'), ('bonus-trade', 'TechCityTrade')])
PROVIDE_PATH = 'ExtraFreeBonuses/ExtraFreeBonus/FreeBonus'
TECH_KINDS = ('BuildingInfo', 'UnitInfo', 'ProjectInfo', 'TechInfo')
RELIGIOUS_TAGS = ('ReligionType', 'PrereqReligion', 'StateReligion', 'HolyCity', 'GlobalReligionCommerce', 'PrereqStateReligion',
                  'ReligionChanges', 'FoundsReligion', 'ReligionSpreads', 'NotStateReligion', 'ForbiddenStateReligion')


class _Judge(object):
    """Collects the dependants of a move: stranded (wait longer than today) and relieved (wait shorter)."""

    def __init__(self, chk):
        self.c, self.stranded, self.relieved, self.seen = chk, [], [], set()

    def __call__(self, dep, need_before, need_after, how):
        c = self.c
        d = c.avail(dep)
        if d >= INF:
            return
        use_before, use_after = max(d, need_before), max(d, need_after)
        key = (dep['kind'], dep['type'], how)
        if key in self.seen:
            return
        self.seen.add(key)
        line = '%s  %s (%s, column %s) %s' % (c.name(dep['type']), dep['kind'][:-4].lower(), c.where(dep), fx(d), how)
        if use_after > use_before:
            self.stranded.append((use_after - use_before, '%s - usable from column %s instead of %s (waits %s more)'
                                  % (line, c.col(use_after), c.col(use_before), fx(use_after - use_before))))
        elif use_after < use_before:
            self.relieved.append('%s - usable from column %s instead of %s' % (line, c.col(use_after), c.col(use_before)))


class Check(object):
    def __init__(self, model, techs, vicinity=True):
        """vicinity=False: judge as the tool did before 2026-11-14, when the vicinity requirements (VicinityBonus,
        RawVicinityBonus and their OR lists) were left out - only for comparing old verdicts with today's."""
        self.m = model
        self.T = techs
        self.vicinity = vicinity
        self.by_type = collections.defaultdict(list)
        for (kind, t), e in model.entries.items():
            self.by_type[t].append(e)
        self._users = None
        self._providers = None
        self.bonus_over = {}        # bonus -> {TechReveal / TechCityTrade: technology} (the move under test)
        self.tech_over = {}         # (kind, Type) -> PrereqTech (the moves of a whole table: joint())
        self.last_stranded = []     # Types the last run() found stranded

    # ---------------------------------------------------------------- basics
    def entry_techs(self, e):
        """All technologies an entry needs itself: PrereqTech / TechPrereq and its AND list."""
        v = e['vals']
        out = []
        for p in ('PrereqTech', 'TechPrereq'):
            out += v.get(p, [])
        if e['kind'] in ('BuildingInfo', 'UnitInfo'):
            out += v.get('TechTypes/PrereqTech', []) + v.get('PrereqAndTechs/PrereqTech', [])
        elif e['kind'] == 'ProjectInfo':
            out += v.get('TechTypes/PrereqTech', [])
        return [t for t in out if t and t != 'NONE']

    def avail(self, e, override=None):
        """The column at which an entry can first exist: the latest of its technologies (INF if one is disabled, on
        TECH_DUMMY or unknown).  override = {tech: tech} replaces the PrereqTech (the move under test)."""
        if e['kind'] == 'TechInfo':
            p = self.T.pos(e['type'])
            return INF if (p is None or self.T.disabled(e['type'])) else p
        best = 0.0
        # the moves of a whole table at once (joint): (kind, Type) -> the PrereqTech the entry has in that state
        own = self.tech_over.get((e['kind'], e['type'])) if self.tech_over else None
        live = (e['vals'].get('PrereqTech') or [None])[0] if own is not None else None
        for t in self.entry_techs(e):
            if override and t in override:
                t = override[t]
            elif own is not None and t == live:
                t = own
            p = self.T.pos(t)
            if p is None or self.T.disabled(t):
                return INF
            best = max(best, p)
        return best

    def needs_col(self, x):
        """(column, what): from which column everything an entry needs (buildings, bonuses) can be there, and the need
        that comes last - under the moves in force (tech_over, bonus_over)."""
        best, what = 0.0, ''
        for path, how in NEED_PATHS.get(x['kind'], []):
            names = x['vals'].get(path, [])
            if not names:
                continue
            av = []
            for b in names:
                be = self.m.entries.get(('BuildingInfo', b))
                av.append((self.avail(be) if be else INF, b))
            col, b = min(av) if how == 'or' else max(av)
            if col > best:
                best, what = col, '%s (%s)' % (b, path.split('/')[0])
        for path, how, vk in BONUS_PATHS.get(x['kind'], []):
            names = x['vals'].get(path, [])
            if not names:
                continue
            av = [(self.need_avail(b, vk, None, INF), b) for b in names]
            col, b = min(av) if how == 'or' else max(av)
            if col > best:
                best, what = col, '%s (%s)' % (b, path.split('/')[0])
        return best, what

    def joint(self, moves, bonus_moves):
        """All the moves of a table at once.  moves = {(kind, Type): new PrereqTech}, bonus_moves = {bonus: {tag: tech}}.
        Returns (stranded, n_earlier): stranded = [(columns waited, Type, line)] of every building, unit, project and
        technology that would be usable LATER than today and later than its own technology allows - something it needs
        holds it back more than today; n_earlier = how many things become usable earlier than today.
        A row judged alone is RISKY when a dependant waits for the moved item; when that dependant moves with it (or
        another row brings what it needs), the two together strand nothing - this is the view that shows it.
        One level deep, like the single-row judgement: a need counts from the column of its own technologies."""
        before_tech = dict((k, e['pre_rehome']) for k, e in self.m.entries.items() if e.get('pre_rehome'))
        before_bonus = dict((k[1], dict((tag, v or None) for tag, v in e['pre_tags'].items()))
                            for k, e in self.m.entries.items() if k[0] == 'BonusInfo' and e.get('pre_tags'))
        after_tech = dict(before_tech)
        after_tech.update(moves)
        after_bonus = dict((b, dict(v)) for b, v in before_bonus.items())
        for b, tags in bonus_moves.items():
            after_bonus.setdefault(b, {}).update(tags)
        cols, stranded, n_earlier = {}, [], 0
        try:
            self.tech_over, self.bonus_over = before_tech, before_bonus
            for key, x in self.m.entries.items():
                if x['kind'] not in TECH_KINDS:
                    continue
                own = self.avail(x)
                if own < INF:
                    cols[key] = max(own, self.needs_col(x)[0])
            self.tech_over, self.bonus_over = after_tech, after_bonus
            for key, use0 in cols.items():
                x = self.m.entries[key]
                own1 = self.avail(x)
                if own1 >= INF:
                    continue
                need1, what = self.needs_col(x)
                use1 = max(own1, need1)
                if use1 < use0:
                    n_earlier += 1
                elif use1 > use0 and use1 > own1:
                    stranded.append((use1 - max(use0, own1), x['type'],
                                     '%s  %s (%s, its own technology: column %s) - usable from column %s instead of %s: it waits for %s'
                                     % (self.name(x['type']), x['kind'][:-4].lower(), self.where(x), fx(own1), self.col(use1),
                                        self.col(max(use0, own1)), what)))
        finally:
            self.tech_over, self.bonus_over = {}, {}
        stranded.sort(key=lambda s: (-s[0], s[1]))
        return stranded, n_earlier

    def name(self, t):
        n = self.m.names.get(t)
        return '%s "%s"' % (t, n) if n else t

    def where(self, e):
        if e['src'] == 'staged':
            return 'staged, batch %s' % e['batch']
        return 'live' + (', Horizons batch %s' % e['batch'] if e['batch'] else '')

    def col(self, p):
        return 'never' if p >= INF else fx(p)

    # ---------------------------------------------------------------- indexes
    def users(self):
        """value -> [(entry, path)] for every identifier any entry names."""
        if self._users is None:
            u = collections.defaultdict(list)
            for e in self.m.entries.values():
                for path, vals in e['vals'].items():
                    for v in vals:
                        u[v].append((e, path))
            self._users = u
        return self._users

    def providers(self, bonus):
        """Buildings that give a bonus (ExtraFreeBonuses)."""
        if self._providers is None:
            pr = collections.defaultdict(list)
            for e in self.m.entries.values():
                # a World Wonder gives its bonus to one civilization only: it is no alternative source for the others
                if e['kind'] == 'BuildingInfo' and e['num'].get('iMaxGlobalInstances') != '1':
                    for b in e['vals'].get(PROVIDE_PATH, []):
                        pr[b].append(e)
            self._providers = pr
        return self._providers.get(bonus, [])

    def bonus_info(self, bonus):
        return self.m.entries.get(('BonusInfo', bonus))

    def on_map(self, bonus):
        b = self.bonus_info(bonus)
        if b is None:
            return False
        try:
            return int(b['num'].get('iPlacementOrder', '-1') or -1) >= 0
        except ValueError:
            return False

    def bonus_tech(self, bonus, tag):
        """TechReveal / TechCityTrade of a bonus (the move under test, if one is set for it)."""
        o = self.bonus_over.get(bonus)
        if o is not None and tag in o:
            return o[tag]
        b = self.bonus_info(bonus)
        return (b['vals'].get(tag) or [None])[0] if b is not None else None

    def bonus_gate(self, bonus):
        """Column of the bonus's own TechCityTrade (a bonus does nothing before it)."""
        if self.bonus_info(bonus) is None:
            return 0.0
        t = self.bonus_tech(bonus, 'TechCityTrade')
        p = self.T.pos(t) if t else 0.0
        return 0.0 if p is None else p

    def bonus_avail(self, bonus, item, item_avail):
        """Column at which a bonus can first be had when `item` exists from item_avail on."""
        best = INF
        if self.on_map(bonus):
            t = self.bonus_tech(bonus, 'TechReveal')
            p = self.T.pos(t) if t else 0.0
            best = 0.0 if p is None else p
        for e in self.providers(bonus):
            best = min(best, item_avail if e is item else self.avail(e))
        return max(best, self.bonus_gate(bonus))

    def need_avail(self, bonus, vk, item, item_avail):
        """Column from which a requirement of the given kind (BONUS_PATHS) can be met."""
        if vk != 'raw':
            return self.bonus_avail(bonus, item, item_avail)
        if self.on_map(bonus):
            return 0.0              # a plot of the city's radius: no technology is asked
        best = INF
        for e in self.providers(bonus):
            best = min(best, item_avail if e is item else self.avail(e))
        return best

    # ---------------------------------------------------------------- the question, for a bonus
    def run_bonus(self, type_name, new_tech, out, kind=None, moves=None):
        """kind: 'bonus-reveal' | 'bonus-trade' | None (both tags move to new_tech).  moves = {tag: technology} of all
        the rows a table holds for this bonus: they are judged together."""
        T = self.T
        b = self.bonus_info(type_name)
        if b is None:
            other = self.by_type.get(type_name, [])
            out.append('%s is %s' % (type_name, ('a %s, not a bonus' % other[0]['kind']) if other else
                                     'not a Type of the installed game or of a staged round-7 batch'))
            return 'UNKNOWN', 'unknown Type %s' % type_name, 3
        if moves:
            moves = collections.OrderedDict((tag, moves[tag]) for tag in BONUS_KINDS.values() if moves.get(tag))
        else:
            moves = collections.OrderedDict((tag, new_tech) for k, tag in BONUS_KINDS.items() if kind in (None, 'bonus', k))
        for tag, nt in moves.items():
            if not T.known(nt):
                out.append('%s is not a technology of the game or of the round-7 plan' % nt)
                return 'UNKNOWN', 'unknown technology %s' % nt, 3
        pre = b.get('pre_tags') or {}
        live = dict((tag, (b['vals'].get(tag) or [None])[0]) for tag in BONUS_KINDS.values())
        # once the round-7 re-home entry is installed the game already shows the new technology: judge the move from
        # the technology the bonus had before it
        old = dict((tag, (pre[tag] or None) if tag in pre else live[tag]) for tag in live)
        on_map = self.on_map(type_name)
        out.append('%s  (bonus, %s; %s; %s)' % (self.name(type_name), 'a map resource' if on_map else 'manufactured: not on the map',
                                              self.where(b), b['file']))
        row_tag = BONUS_KINDS.get(kind)
        if row_tag and len(moves) > 1:
            other_kind = [k for k, tag in BONUS_KINDS.items() if tag != row_tag][0]
            out.append('  (row %s, judged together with the %s row of the same bonus)' % (kind, other_kind))
        forbidden, risky, notes = [], [], []
        if b['src'] == 'staged':
            forbidden.append('it is staged round-7 content: give it the right technology in its own batch')
        deltas = []
        for tag in BONUS_KINDS.values():
            o = old[tag]
            if tag not in moves:
                out.append('  %-13s: %s (stays)' % (tag, T.label(o)))
                continue
            n = moves[tag]
            if T.pos(n) is None:
                out.append('  %s is only in the draft plan: it has no column yet, so nothing can be compared.' % n)
                return 'UNKNOWN', '%s has no column yet (not in the final plan)' % n, 3
            p_old = T.pos(o) if o and T.pos(o) is not None else 0.0
            delta = T.pos(n) - p_old
            same_cc = o is not None and T.cc(o) == T.cc(n)
            deltas.append((delta, same_cc))
            out.append('  %-13s: %s' % (tag, T.label(o)))
            out.append('  %-13s-> %s: %s' % ('', T.label(n), 'the present technology' if n == o else
                                             ('EARLIER by %s' % fx(-delta)) if delta < 0 else 'the SAME column' if delta == 0 else
                                             ('within one column (%s later)' % fx(delta)) if (delta < 1 or same_cc) else 'LATER by %s' % fx(delta)))
            if tag in pre and live[tag] != o:
                out.append('                 (the installed pack has already re-homed it to %s; judged from the technology before that)' % live[tag])
            if not o:
                forbidden.append('it has no <%s> today (%s): there is nothing to re-home' % (
                    tag, 'it is seen from the start' if tag == 'TechReveal' else 'it counts from the start'))
            elif o == 'TECH_DUMMY':
                forbidden.append('its %s is TECH_DUMMY (switched off on purpose)' % tag)
            elif T.disabled(o):
                forbidden.append('its present %s %s is disabled (dead content)' % (tag, o))
            if T.disabled(n):
                forbidden.append('the new technology %s is disabled' % n)
            if T.plan.get(n) is None:
                notes.append('%s is not a round-7 technology (re-homes move things onto TECH_HZ_* of the plan)' % n)
        for n in sorted(set(moves.values())):
            plan = T.plan.get(n)
            if plan is not None:
                out.append('                 %s: thread %s (%s), plan: %s' % (n, plan['thread'], hz_r7.THREADS.get(plan['thread'], '?'), plan['state']))
        # ---- from which column the bonus can be had, today and after the move
        try:
            self.bonus_over = {type_name: dict(old)}
            a0, g0 = self.bonus_avail(type_name, None, INF), self.bonus_gate(type_name)
            after_tags = dict(old)
            after_tags.update(moves)
            self.bonus_over = {type_name: after_tags}
            a1, g1 = self.bonus_avail(type_name, None, INF), self.bonus_gate(type_name)
        finally:
            self.bonus_over = {}
        provs = sorted(self.providers(type_name), key=lambda p: (self.avail(p), p['type']))
        if provs:
            out.append('  given by     : %d building%s (World Wonders not counted): %s%s' % (
                len(provs), '' if len(provs) == 1 else 's',
                ', '.join('%s (column %s)' % (p['type'], self.col(self.avail(p))) for p in provs[:4]), ' ...' if len(provs) > 4 else ''))
        elif not on_map:
            out.append('  given by     : no building of the game (events, units or a World Wonder only)')
        out.append('  can be had   : from column %s today, from column %s after the move' % (self.col(a0), self.col(a1)))
        if a1 > g1 and a1 < INF and any(dl < 0 for dl, sc in deltas):
            notes.append('after the move its technologies no longer hold it back: %s' % (
                ('the earliest building that gives it, %s, exists from column %s' % (provs[0]['type'], self.col(self.avail(provs[0]))))
                if provs and not on_map else 'it is first seen at column %s (TechReveal)' % self.col(a1)))
        # ---- obsolescence
        obs = (b['vals'].get('TechObsolete') or [None])[0]
        if obs and T.pos(obs) is not None and not T.disabled(obs) and T.pos(obs) <= max(T.pos(n) for n in moves.values()):
            risky.append('its TechObsolete %s (column %s) would not be later than the new technology: obsolete on arrival' % (obs, fx(T.pos(obs))))
        # ---- what a merge entry does (tools\rehome_apply.py)
        if b.get('module') == 'Horizons':
            notes.append('a bonus of the pack: tools\\rehome_apply.py changes the line in its own staged XML, never a merge entry')
        else:
            notes.append('merge entry: Type and the moved tag%s only; nothing of the live bonus is lost and nothing has to be '
                         'restated (CvBonusInfo::copyNonDefaults carries every tag)' % ('s' if len(moves) > 1 else ''))
        after_tags = dict(old)
        after_tags.update(moves)
        if not on_map and after_tags['TechReveal'] != after_tags['TechCityTrade']:
            notes.append('after the move TechReveal (%s) and TechCityTrade (%s) differ: every manufactured bonus of the mod keeps '
                         'them equal - re-home both' % (after_tags['TechReveal'] or 'none', after_tags['TechCityTrade'] or 'none'))
        for path_file, tags in self.m.patches.get(('BonusInfo', type_name), []):
            notes.append('a staged merge entry already changes it: %s sets %s' % (path_file, ', '.join('%s=%s' % kv for kv in sorted(tags.items()))))
        if b.get('merged_by'):
            notes.append('the live entry is already patched by %s' % ', '.join(sorted(set(os.path.basename(f) for f in b['merged_by']))))
        # ---- who needs the bonus
        judge = _Judge(self)
        other = collections.defaultdict(list)
        for x, path in self.users().get(type_name, []):
            if x is b or path == PROVIDE_PATH:
                continue
            hit = [(p, how, vk) for p, how, vk in BONUS_PATHS.get(x['kind'], []) if p == path]
            tagname = path.split('/')[0]
            if hit and hit[0][2] == 'raw':
                other['%s <%s> (looks at the plot or a provider building, at no technology: not affected)' % (x['kind'][:-4].lower(), tagname)].append(x['type'])
            elif hit:
                if hit[0][1] == 'and':
                    judge(x, a0, a1, 'needs it (%s)' % tagname)
                else:
                    alts = [o for o in x['vals'].get(path, []) if o != type_name]
                    best = min([self.bonus_avail(o, None, INF) for o in alts]) if alts else INF
                    judge(x, min(a0, best), min(a1, best),
                          ('needs it or one of %d other bonuses (%s)' % (len(alts), tagname)) if alts else 'needs it (%s)' % tagname)
            elif 'Condition' in path:
                other['named in a %s expression (check by hand)' % tagname].append(x['type'])
            else:
                other['%s <%s>' % (x['kind'][:-4].lower(), tagname)].append(x['type'])
        stranded, relieved = judge.stranded, judge.relieved
        self.last_stranded = [l.split(' ')[0] for w, l in stranded]
        out.append('  needed by    : %d building%s and unit%s that can exist (Bonus, PrereqBonuses, VicinityBonus, a unit\'s BonusType)'
                   % (len(judge.seen), '' if len(judge.seen) == 1 else 's', '' if len(judge.seen) == 1 else 's'))
        if stranded:
            out.append('  STRANDED by the move (%d):' % len(stranded))
            for wait, line in sorted(stranded, key=lambda x: (-x[0], x[1])):
                out.append('    ' + line)
        else:
            out.append('  stranded     : nothing%s' % (' (the bonus cannot be had later than today)' if a1 <= a0 else ''))
        if relieved:
            out.append('  helped by the move (%d things that need it wait for it today):' % len(relieved))
            for line in relieved[:8]:
                out.append('    ' + line)
            if len(relieved) > 8:
                out.append('    ... and %d more' % (len(relieved) - 8))
        infos = []
        for what, names in sorted(other.items()):
            names = sorted(set(names))
            infos.append('%s: %d (%s%s)' % (what, len(names), ', '.join(names[:5]), ' ...' if len(names) > 5 else ''))
        if infos:
            out.append('  other references (not judged; for your information):')
            for line in infos:
                out.append('    ' + line)
        for n in notes:
            out.append('  note         : ' + n)
        for r in risky:
            out.append('  WARNING      : ' + r)
        for f in forbidden:
            out.append('  WARNING      : ' + f)
        if forbidden:
            return 'FORBIDDEN', '; '.join(forbidden), 2
        d = max(x[0] for x in deltas) if deltas else 0.0
        if d < 0:
            direction = 'EARLIER'
        elif d < 1 or all(sc for dl, sc in deltas if dl == d):
            direction = 'SAME'
        else:
            direction = 'LATER'
        if risky or stranded:
            what = []
            if stranded:
                names = [l.split(' ')[0] for w, l in sorted(stranded, key=lambda x: (-x[0], x[1]))]
                what.append('%d stranded: %s%s' % (len(names), ', '.join(names[:6]), ' ...' if len(names) > 6 else ''))
            what += risky
            if direction == 'SAME' and not risky and all(w < 1 for w, l in stranded):
                return 'SAFE-SAME', 'within one column; %s wait%s less than one column' % (
                    ('%d dependants' % len(stranded)) if len(stranded) != 1 else '1 dependant', '' if len(stranded) != 1 else 's'), 0
            return 'RISKY', '; '.join(what), 1
        return 'SAFE-' + direction, 'nothing stranded' if direction == 'LATER' else '', 0

    # ---------------------------------------------------------------- the question
    def run(self, type_name, new_tech, out, kind=None, moves=None):
        T = self.T
        self.last_stranded = []
        cands = [e for e in self.by_type.get(type_name, []) if e['kind'] in ('BuildingInfo', 'UnitInfo')]
        if kind in BONUS_KINDS or kind == 'bonus' or (kind is None and not cands and self.bonus_info(type_name) is not None):
            return self.run_bonus(type_name, new_tech, out, kind, moves)
        if not cands:
            other = self.by_type.get(type_name, [])
            out.append('%s is %s' % (type_name, ('a %s, not a building or unit' % other[0]['kind']) if other else
                                     'not a Type of the installed game or of a staged round-7 batch'))
            return 'UNKNOWN', 'unknown Type %s' % type_name, 3
        e = cands[0]
        kind = 'building' if e['kind'] == 'BuildingInfo' else 'unit'
        if not T.known(new_tech):
            out.append('%s is not a technology of the game or of the round-7 plan' % new_tech)
            return 'UNKNOWN', 'unknown technology %s' % new_tech, 3
        live_tech = (e['vals'].get('PrereqTech') or [None])[0]
        # once the round-7 re-home entry is installed the game already shows the new technology: judge the move from
        # the technology the item had before it
        old_tech = e.get('pre_rehome') or live_tech
        and_techs = [t for t in self.entry_techs(e) if t != live_tech]
        out.append('%s  (%s; %s; %s)' % (self.name(type_name), kind, self.where(e), e['file']))
        out.append('  present tech : %s%s' % (T.label(old_tech), (', cost column %d' % T.cc(old_tech)) if old_tech and T.cc(old_tech) is not None else ''))
        if e.get('pre_rehome') and live_tech != old_tech:
            out.append('                 (the installed pack has already re-homed it to %s; judged from the technology before that)' % live_tech)
        if and_techs:
            out.append('  also needs   : %s' % '; '.join(T.label(t) for t in and_techs))
        out.append('  new tech     : %s%s' % (T.label(new_tech), (', cost column %d' % T.cc(new_tech)) if T.cc(new_tech) is not None else ''))
        plan = T.plan.get(new_tech)
        if plan is not None:
            out.append('                 thread %s (%s), plan: %s' % (plan['thread'], hz_r7.THREADS.get(plan['thread'], '?'), plan['state']))
        forbidden, risky, notes = [], [], []
        if e['src'] == 'staged':
            forbidden.append('it is staged round-7 content: give it the right PrereqTech in its own batch')
        if not old_tech:
            forbidden.append('it has no PrereqTech today (it does not arrive with a technology)')
        elif old_tech == 'TECH_DUMMY':
            forbidden.append('it sits on TECH_DUMMY (switched off on purpose)')
        elif T.disabled(old_tech):
            forbidden.append('its present technology %s is disabled (dead content)' % old_tech)
        if T.pos(new_tech) is None:
            out.append('  %s is only in the draft plan: it has no column yet, so nothing can be compared.' % new_tech)
            return 'UNKNOWN', '%s has no column yet (not in the final plan)' % new_tech, 3
        if T.disabled(new_tech):
            forbidden.append('the new technology %s is disabled' % new_tech)
        if new_tech == old_tech:
            out.append('  the new technology is the present one.')
        if plan is None:
            notes.append('%s is not a round-7 technology (re-homes move things onto TECH_HZ_* of the plan)' % new_tech)
        before = self.avail(e, {live_tech: old_tech}) if live_tech and live_tech != old_tech else self.avail(e)
        after = self.avail(e, {live_tech: new_tech}) if live_tech else before
        # what a merge entry must restate for this item (tools\rehome_apply.py does it)
        if e.get('restate') and e.get('module') != 'Horizons':
            keep = [x for x in e['restate'] if not (kind == 'unit' and x == 'FormationType')]
            if keep or kind == 'unit':
                notes.append('a merge entry would lose its %s%s: tools\\rehome_apply.py restates %s'
                             % (', '.join(keep) if keep else 'FormationType', ' and FormationType' if keep and kind == 'unit' else '',
                                'them' if len(keep) + (kind == 'unit') > 1 else 'it'))
        for x, lines, f in e.get('lost_live', []):
            notes.append('the mod\'s own merge entry in %s has already dropped its <%s> (%s)' % (os.path.basename(f), x, ' '.join(l.strip() for l in lines)[:80]))
        p_old = T.pos(old_tech) if old_tech and T.pos(old_tech) is not None else 0.0
        p_new = T.pos(new_tech)
        delta = p_new - p_old
        cc_old, cc_new = (T.cc(old_tech) if old_tech else None), T.cc(new_tech)
        if delta < 0:
            direction = 'EARLIER'
        elif delta < 1 or cc_old == cc_new:
            direction = 'SAME'
        else:
            direction = 'LATER'
        out.append('  move         : column %s -> %s: %s%s' % (fx(p_old), fx(p_new),
                   {'EARLIER': 'EARLIER by %s' % fx(-delta), 'LATER': 'LATER by %s' % fx(delta),
                    'SAME': 'the SAME column' if delta == 0 else 'within one column (%s later)' % fx(delta)}[direction],
                   '' if (before == p_old and after == p_new) else
                   '; with its other technologies it can exist from column %s today and from %s after the move' % (self.col(before), self.col(after))))
        # ---- cost
        if kind == 'building' and e['num'].get('iCost') and cc_old is not None:
            notes.append('iCost %s stays as it is (a re-home changes PrereqTech only); it was set for cost column %d, the '
                         'new technology has cost column %d' % (e['num']['iCost'], max([cc_old] + [T.cc(t) for t in and_techs if T.cc(t) is not None]), cc_new))
        # ---- the item's own needs (matter when it moves EARLIER)
        own = self.own_needs(e, after)
        for line in own:
            notes.append(line)
        # ---- obsolescence
        obs = (e['vals'].get('ObsoleteTech') or [None])[0]
        if obs and T.pos(obs) is not None and not T.disabled(obs) and T.pos(obs) <= after:
            risky.append('its ObsoleteTech %s (column %s) would not be later than the new technology (column %s): obsolete on arrival'
                         % (obs, fx(T.pos(obs)), fx(after)))
        # ---- special kinds
        rel = [t for t in e['tags'] if t in RELIGIOUS_TAGS and (e['vals'].get(t) or t in ('HolyCity',))]
        rel = [t for t in rel if not (t in ('ReligionType', 'PrereqReligion', 'StateReligion') and e['vals'].get(t, ['NONE'])[0] == 'NONE')]
        sb = (e['vals'].get('SpecialBuildingType') or [''])[0]
        if rel or sb in ('SPECIALBUILDING_TEMPLE', 'SPECIALBUILDING_MONASTERY', 'SPECIALBUILDING_CATHEDRAL', 'SPECIALBUILDING_SHRINE') \
                or any(v.startswith('RELIGION_') for vs in e['vals'].values() for v in vs):
            forbidden.append('it is religious (%s)' % ', '.join(sorted(set(rel + ([sb] if sb else []) + [v for vs in e['vals'].values() for v in vs if v.startswith('RELIGION_')])))[:160])
        if e['num'].get('bCapital') == '1' or e['num'].get('bGovernmentCenter') == '1':
            forbidden.append('it is a palace / capital / government-centre building')
        free = [x for x, path in self.users().get(type_name, []) if x['kind'] == 'CivilizationInfo' and path.startswith('FreeBuildings')]
        if free:
            forbidden.append('it is a free starting building of %d civilization%s' % (len(free), '' if len(free) == 1 else 's'))
        py = [f for f in self.m.python.get(type_name, [])]
        py_real = [f for f in py if not f.startswith(PY_HARMLESS)]
        if py_real:
            forbidden.append('the mod\'s Python names it (%s)' % ', '.join(py_real[:5]))
        elif py:
            notes.append('named only in developer Python (%s): no game logic depends on it' % ', '.join(py[:3]))
        for path_file, tags in self.m.patches.get((e['kind'], type_name), []):
            notes.append('a staged merge entry already changes it: %s sets %s' % (path_file, ', '.join('%s=%s' % kv for kv in sorted(tags.items()))))
        if e.get('merged_by'):
            notes.append('the live entry is already patched by %s' % ', '.join(sorted(set(os.path.basename(f) for f in e['merged_by']))))
        # ---- chains
        risky += self.chains(e, kind, before, after)
        # ---- dependants
        stranded, relieved, infos = self.dependants(e, kind, before, after)
        self.last_stranded = [l.split(' ')[0] for w, l in stranded]
        if stranded:
            out.append('  STRANDED if it only arrives at %s (%d):' % (new_tech, len(stranded)))
            for wait, line in sorted(stranded, key=lambda x: (-x[0], x[1])):
                out.append('    ' + line)
        else:
            out.append('  stranded     : nothing%s' % (' (the item does not arrive later)' if after <= before else ''))
        if relieved:
            out.append('  helped by the move (%d things that need it sit EARLIER than its present technology and wait for it today):' % len(relieved))
            for line in relieved[:8]:
                out.append('    ' + line)
            if len(relieved) > 8:
                out.append('    ... and %d more' % (len(relieved) - 8))
        if infos:
            out.append('  other references (not stranded; for your information):')
            for line in infos:
                out.append('    ' + line)
        for n in notes:
            out.append('  note         : ' + n)
        for r in risky:
            out.append('  WARNING      : ' + r)
        for f in forbidden:
            out.append('  WARNING      : ' + f)
        if forbidden:
            return 'FORBIDDEN', '; '.join(forbidden), 2
        if risky or stranded:
            what = []
            if stranded:
                names = [l.split(' ')[0] for w, l in sorted(stranded, key=lambda x: (-x[0], x[1]))]
                what.append('%d stranded: %s%s' % (len(names), ', '.join(names[:6]), ' ...' if len(names) > 6 else ''))
            what += risky
            if direction == 'SAME' and not risky and all(w < 1 for w, l in stranded):
                return 'SAFE-SAME', 'within one column; %s wait%s less than one column' % (
                    ('%d dependants' % len(stranded)) if len(stranded) != 1 else '1 dependant', '' if len(stranded) != 1 else 's'), 0
            return 'RISKY', '; '.join(what), 1
        return 'SAFE-' + direction, 'nothing stranded' if direction == 'LATER' else '', 0

    # ---------------------------------------------------------------- parts
    def own_needs(self, e, after):
        """What the item itself needs that is later than its new column (it would wait for it)."""
        out = []
        for path, how in NEED_PATHS.get(e['kind'], []):
            names = e['vals'].get(path, [])
            if not names:
                continue
            av = []
            for b in names:
                be = self.m.entries.get(('BuildingInfo', b))
                av.append((self.avail(be) if be else INF, b))
            if how == 'or':
                a, b = min(av)
                if a > after:
                    out.append('the item itself needs one of %d buildings (%s); the earliest, %s, exists from column %s - later than its '
                               'new technology: the item waits for it' % (len(names), path.split('/')[0], b, self.col(a)))
            else:
                for a, b in av:
                    if a > after:
                        out.append('the item itself needs %s (%s), which exists from column %s - later than its new technology: the item waits for it'
                                   % (b, path.split('/')[0], self.col(a)))
        for path, how, vk in BONUS_PATHS.get(e['kind'], []):
            names = e['vals'].get(path, [])
            if not names or (vk and not self.vicinity):
                continue
            av = [(self.need_avail(b, vk, None, INF), b) for b in names]
            late = [x for x in av if x[0] > after]
            if how == 'or':
                if len(late) == len(av):
                    a, b = min(av)
                    out.append('the item itself needs one of the bonuses %s; the earliest, %s, can be had from column %s - later than its new technology'
                               % (', '.join(names), b, self.col(a)))
            else:
                for a, b in late:
                    out.append('the item itself needs %s, which can be had from column %s - later than its new technology' % (b, self.col(a)))
        return out

    def chains(self, e, kind, before, after):
        out = []
        t = e['type']
        if kind == 'building':
            for r in e['vals'].get('ReplacementBuildings/BuildingType', []):
                re_ = self.m.entries.get(('BuildingInfo', r))
                if re_ is None:
                    continue
                a = self.avail(re_)
                if a < after and not a < before:
                    out.append('it is replaced by %s, which exists from column %s - EARLIER than the item\'s new column %s: the item '
                               'would arrive after its own replacement' % (self.name(r), self.col(a), fx(after)))
            for x, path in self.users().get(t, []):
                if x['kind'] == 'BuildingInfo' and path == 'ReplacementBuildings/BuildingType' and x['type'] != t:
                    a = self.avail(x)
                    if after < a and not before < a:
                        out.append('it replaces %s, which exists from column %s - LATER than the item\'s new column %s: the '
                                   'replacement would arrive before the thing it replaces' % (self.name(x['type']), self.col(a), fx(after)))
        else:
            for r in e['vals'].get('UnitUpgrades/UnitType', []):
                re_ = self.m.entries.get(('UnitInfo', r))
                if re_ is None:
                    continue
                a = self.avail(re_)
                if a < after and not a < before:
                    out.append('it upgrades to %s, which exists from column %s - EARLIER than the unit\'s new column %s' % (self.name(r), self.col(a), fx(after)))
            for x, path in self.users().get(t, []):
                if x['kind'] == 'UnitInfo' and path == 'UnitUpgrades/UnitType' and x['type'] != t:
                    a = self.avail(x)
                    if after < a and not before < a:
                        out.append('%s upgrades to it and exists from column %s - LATER than the unit\'s new column %s: the upgrade '
                                   'would arrive before its predecessor' % (self.name(x['type']), self.col(a), fx(after)))
        return out

    def dependants(self, e, kind, before, after):
        """(stranded [(columns waited, line)], relieved [line], infos [line])."""
        t = e['type']
        judge = _Judge(self)
        stranded, relieved = judge.stranded, judge.relieved
        other = collections.defaultdict(list)

        if kind == 'building':
            for x, path in self.users().get(t, []):
                if x is e:
                    continue
                hit = [(p, how) for p, how in NEED_PATHS.get(x['kind'], []) if p == path]
                if hit:
                    how = hit[0][1]
                    if how == 'and':
                        judge(x, before, after, 'needs it (%s)' % path.split('/')[0])
                    else:
                        alts = [b for b in x['vals'].get(path, []) if b != t]
                        alt_av = [self.avail(self.m.entries[('BuildingInfo', b)]) for b in alts if ('BuildingInfo', b) in self.m.entries]
                        best = min(alt_av) if alt_av else INF
                        judge(x, min(before, best), min(after, best),
                              'needs it or one of %d others (%s)' % (len(alts), path.split('/')[0]) if alts else 'needs it (%s, the only entry)' % path.split('/')[0])
                elif 'Condition' in path:
                    other['named in a %s expression (check by hand)' % path.split('/')[0]].append(x['type'])
                else:
                    other['%s <%s>' % (x['kind'][:-4].lower(), path.split('/')[0])].append(x['type'])
            # bonuses the item provides
            for bonus in e['vals'].get(PROVIDE_PATH, []):
                others_p = [p for p in self.providers(bonus) if p is not e]
                b_before = self.bonus_avail(bonus, e, before)
                b_after = self.bonus_avail(bonus, e, after)
                if self.on_map(bonus):
                    src = 'also a map resource'
                elif others_p:
                    ea = min(others_p, key=lambda p: self.avail(p))
                    src = 'also given by %d other building%s, earliest %s at column %s' % (len(others_p), '' if len(others_p) == 1 else 's',
                                                                                         ea['type'], self.col(self.avail(ea)))
                else:
                    src = 'ONLY this item gives it'
                gate = self.bonus_gate(bonus)
                n0 = len(stranded)
                for x, path in self.users().get(bonus, []):
                    if x is e:
                        continue
                    hit = [(p, how, k) for p, how, k in BONUS_PATHS.get(x['kind'], []) if p == path]
                    if not hit:
                        continue
                    p, how, vk = hit[0]
                    if vk and not self.vicinity:
                        continue
                    # a vicinity requirement is also met by an active provider building in the city (CvCity.cpp
                    # 20886-20898, 20964-20976), so the item's move reaches it like a plain requirement; the raw
                    # kind asks no technology of the bonus (need_avail)
                    n_before, n_after = self.need_avail(bonus, vk, e, before), self.need_avail(bonus, vk, e, after)
                    if how == 'and':
                        judge(x, n_before, n_after, 'needs %s (%s)' % (bonus, path.split('/')[0]))
                    else:
                        alts = [b for b in x['vals'].get(path, []) if b != bonus]
                        best = min([self.need_avail(b, vk, e, INF) for b in alts]) if alts else INF
                        judge(x, min(n_before, best), min(n_after, best),
                              'needs %s or one of %d other bonuses (%s)' % (bonus, len(alts), path.split('/')[0]) if alts else 'needs %s (%s)' % (bonus, path.split('/')[0]))
                other['gives %s (%s; the bonus works from column %s; can be had from column %s today, %s after the move; %d newly stranded)'
                      % (bonus, src, fx(gate), self.col(b_before), self.col(b_after), len(stranded) - n0)] = []
        else:
            for x, path in self.users().get(t, []):
                if x is e:
                    continue
                if 'Condition' in path:
                    other['named in a %s expression (check by hand)' % path.split('/')[0]].append(x['type'])
                else:
                    other['%s <%s>' % (x['kind'][:-4].lower(), path.split('/')[0])].append(x['type'])
        infos = []
        for what, names in sorted(other.items()):
            if names:
                names = sorted(set(names))
                infos.append('%s: %d (%s%s)' % (what, len(names), ', '.join(names[:5]), ' ...' if len(names) > 5 else ''))
            else:
                infos.append(what)
        return stranded, relieved, infos


def bonus_moves_of(rows):
    """Type -> {TechReveal / TechCityTrade: new technology} for the bonus rows of a table (judged together)."""
    out = collections.defaultdict(dict)
    for r in rows:
        tag = BONUS_KINDS.get(r.get('kind', ''))
        if tag and r.get('type') and r.get('new_tech'):
            out[r['type']][tag] = r['new_tech']
    return out


KIND_INFO = {'building': 'BuildingInfo', 'unit': 'UnitInfo'}


def joint_of(chk, rows):
    """The joint view of a table's rows (dicts with type, kind, new_tech): (stranded, n_earlier) of Check.joint.
    Rows the model does not know or whose technology has no column are left out (the single-row judgement names them)."""
    moves = {}
    for r in rows:
        k = KIND_INFO.get(r.get('kind', ''))
        if k and (k, r.get('type', '')) in chk.m.entries and chk.T.pos(r.get('new_tech', '')) is not None:
            moves[(k, r['type'])] = r['new_tech']
    bm = dict((b, dict((tag, t) for tag, t in tags.items() if chk.T.pos(t) is not None))
              for b, tags in bonus_moves_of(rows).items() if chk.bonus_info(b) is not None)
    return chk.joint(moves, bm)


def print_joint(stranded, n_earlier, n_rows, indent=''):
    """A wait of less than one column is the SAFE-SAME case of the single-row judgement (a technology of an inserted
    column right after the old one): listed, but not counted as stranded."""
    real = [s for s in stranded if s[0] >= 1]
    small = [s for s in stranded if s[0] < 1]
    print('%sTOGETHER (the %d rows at once): %s; %d thing%s wait%s less than one column longer; %d thing%s become%s usable '
          'earlier than today' % (
              indent, n_rows, ('%d thing%s would be usable a column or more LATER than today and later than %s own technology allows'
                               % (len(real), '' if len(real) == 1 else 's', 'its' if len(real) == 1 else 'their'))
              if real else 'nothing waits a column or more longer than today',
              len(small), '' if len(small) == 1 else 's', 's' if len(small) == 1 else '',
              n_earlier, '' if n_earlier == 1 else 's', 's' if n_earlier == 1 else ''))
    for wait, t, line in real:
        print('%s    STRANDED  %s (waits %s more)' % (indent, line, fx(wait)))
    for wait, t, line in small:
        print('%s    within one column  %s (waits %s more)' % (indent, line, fx(wait)))


def check_one(chk, type_name, new_tech, brief=False, kind=None, moves=None):
    out = []
    verdict, detail, rc = chk.run(type_name, new_tech, out, kind, moves)
    if kind in BONUS_KINDS:
        type_name = '%s [%s]' % (type_name, kind)
    if verdict == 'UNKNOWN':
        line = 'VERDICT: cannot be answered (%s)' % detail
    elif verdict == 'RISKY':
        line = 'VERDICT: RISKY (%s)' % detail
    elif verdict == 'FORBIDDEN':
        line = 'VERDICT: FORBIDDEN (%s)' % detail
    else:
        line = 'VERDICT: %s%s' % (verdict, (' (%s)' % detail) if detail else '')
    if brief:
        print('%s -> %s  %s' % (type_name, new_tech, line))
    else:
        print('\n'.join(out))
        print(line)
    return rc


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    brief = '--brief' in argv
    table = None
    if '--table' in argv:
        i = argv.index('--table')
        table = argv[i + 1] if i + 1 < len(argv) else None
        args = [a for a in args if a != table]
    kind = None
    if '--kind' in argv:
        i = argv.index('--kind')
        kind = argv[i + 1] if i + 1 < len(argv) else None
        args = [a for a in args if a != kind]
        if kind not in BONUS_KINDS:
            print('--kind takes bonus-reveal or bonus-trade (a building or unit needs no kind)')
            return 3
    if (not table and len(args) != 2) or '--help' in argv or '-h' in argv:
        print(__doc__)
        return 3
    model = rehome_model.load(use_cache='--rebuild' not in argv, quiet=brief)
    techs = rehome_model.Techs()
    for n in techs.notes:
        print('note: ' + n)
    chk = Check(model, techs)
    if table:
        head, rows = hz_r7.read_tsv(table)
        moves = bonus_moves_of(rows)
        worst = 0
        for r in rows:
            if not brief:
                print('=' * 100)
            k = r.get('kind', '') if r.get('kind', '') in BONUS_KINDS else None
            rc = check_one(chk, r.get('type', ''), r.get('new_tech', ''), brief, k, moves.get(r.get('type', '')) if k else None)
            worst = max(worst, rc)
        # every row was judged alone, against the game as it is; now all of them at once
        if not brief:
            print('=' * 100)
        stranded, n_earlier = joint_of(chk, rows)
        print_joint(stranded, n_earlier, len(rows))
        return worst
    return check_one(chk, args[0], args[1], brief, kind)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
