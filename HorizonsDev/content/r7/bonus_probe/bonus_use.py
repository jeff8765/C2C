# -*- coding: utf-8 -*-
"""Round 7 engine research: how live buildings / units / civics use a bonus.

    python bonus_use.py BONUS_INDIGO BONUS_COTTON BONUS_SALT        details for these bonuses
    python bonus_use.py --stats                                     tag-path statistics over all MAP bonuses

For every live *_CIV4BuildingInfos.xml / UnitInfos / CivicInfos / ImprovementInfos / BuildInfos / CorporationInfo /
EventInfos entry that mentions the bonus: the entry Type, the path of tags from the entry down to the mention, and the
sibling values (e.g. the iHealth next to a BonusType).  Read-only."""
import os, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bonus_tables import files_for, parse, txt, ASSETS, HERE

KINDS = [("building", r"CIV4BuildingInfos\.xml$", "BuildingInfo"), ("unit", r"CIV4UnitInfos\.xml$", "UnitInfo"),
         ("civic", r"CIV4CivicInfos\.xml$", "CivicInfo"), ("improvement", r"CIV4ImprovementInfos\.xml$", "ImprovementInfo"),
         ("corporation", r"CIV4CorporationInfo\.xml$", "CorporationInfo"), ("event", r"CIV4EventInfos\.xml$", "EventInfo"),
         ("trigger", r"CIV4EventTriggerInfos\.xml$", "EventTriggerInfo"), ("trait", r"CIV4TraitInfos\.xml$", "TraitInfo"),
         ("tech", r"CIV4TechInfos\.xml$", "TechInfo"), ("religion", r"CIV4ReligionInfo\.xml$", "ReligionInfo"),
         ("project", r"CIV4ProjectInfo\.xml$", "ProjectInfo"), ("promotion", r"CIV4PromotionInfos\.xml$", "PromotionInfo"),
         ("spawn", r"CIV4SpawnInfos\.xml$", "SpawnInfo"), ("outcome", r"CIV4OutcomeInfos\.xml$", "OutcomeInfo")]


def walk(el, path, out, entry):
    for ch in el:
        p = path + [ch.tag]
        if ch.text and ch.text.strip().startswith("BONUS_") and len(ch) == 0:
            sib = []
            for s in el:
                if s is not ch and len(s) == 0 and s.text and s.text.strip():
                    sib.append("%s=%s" % (s.tag, s.text.strip()))
            out.append((ch.text.strip(), "/".join(p), ";".join(sib)[:120], entry))
        walk(ch, p, out, entry)


def collect():
    rows = []
    for kind, rx, tag in KINDS:
        for f in files_for(rx):
            root = parse(f)
            if root is None:
                continue
            for e in root.iter(tag):
                t = txt(e, "Type")
                out = []
                walk(e, [], out, t)
                for bonus, path, sib, entry in out:
                    rows.append((kind, entry, bonus, path, sib, os.path.relpath(f, ASSETS)))
    return rows


def main():
    rows = collect()
    if sys.argv[1] == "--stats":
        mapb = set(r["Type"] for r in csv.DictReader(open(os.path.join(HERE, "bonuses.tsv"), encoding="utf-8"), delimiter="\t") if int(r["order"]) > -1)
        c = collections.Counter()
        ents = collections.defaultdict(set)
        for kind, entry, bonus, path, sib, f in rows:
            if bonus in mapb:
                c[(kind, path)] += 1
                ents[(kind, path)].add(entry)
        print("tag paths that mention a MAP bonus (mentions, distinct entries):")
        for (kind, path), n in sorted(c.items(), key=lambda kv: -kv[1]):
            print("  %-12s %-78s %5d %5d" % (kind, path, n, len(ents[(kind, path)])))
        with open(os.path.join(HERE, "bonus_use_all.tsv"), "w", encoding="utf-8", newline="\n") as fo:
            fo.write("kind\tentry\tbonus\tpath\tsiblings\tfile\n")
            for r in rows:
                fo.write("\t".join(r) + "\n")
        print("wrote bonus_use_all.tsv (%d mentions)" % len(rows))
        return
    for b in sys.argv[1:]:
        print("=" * 30, b)
        for kind, entry, bonus, path, sib, f in rows:
            if bonus == b:
                print("  %-11s %-44s %-58s %s" % (kind, entry, path, sib))


if __name__ == "__main__":
    main()
