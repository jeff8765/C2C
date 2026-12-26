# -*- coding: utf-8 -*-
"""Replacement chains for our buildings (2026-11-18, user: "make sure our buildings are similarly replaced [by Ancient
Customs and similar buildings] ... buff Ancient Customs and the other replacement buildings to incorporate their
bonuses and effects").  Step 1: the input tables in content/balance/replace/.

    python tools/replace_prep.py

  targets.tsv     every core replacement building (ObsoletesToBuilding target with >= 2 core members): its tech /
                  column, the obsolete tech its core members use (majority) and that tech's column, members
  candidates.tsv  our Earth regular buildings with a tech: era, column, effects, prerequisites, flags, and the target
                  a prerequisite ("parent") or grandparent building already folds into
"""
import collections
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wonder_rebalance as W  # noqa: E402

HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
OUT = os.path.join(HZ, "content", "balance", "replace")


def texts():
    d = {}
    for p in glob.glob(os.path.join(MOD, "Assets", "XML", "GameText", "**", "*.xml"), recursive=True):
        s = io.open(p, encoding="utf-8", errors="replace").read()
        for m in re.finditer(r"<Tag>(TXT_KEY_[A-Z0-9_]+)</Tag>\s*<English>(.*?)</English>", s, re.S):
            d.setdefault(m.group(1), re.sub(r"\s+", " ", m.group(2)).strip())
    return d


def main():
    tech_era, entries = W.load_game()
    tech_col = {}
    for p in glob.glob(os.path.join(MOD, "Assets", "**", "*TechInfos*.xml"), recursive=True):
        if not p.endswith(".xml"):
            continue
        s = io.open(p, encoding="utf-8", errors="replace").read()
        for b in re.findall(r"<TechInfo>(.*?)</TechInfo>", s, re.S):
            t = re.search(r"<Type>(.*?)</Type>", b)
            x = re.search(r"<iGridX>(-?\d+)</iGridX>", b)
            if t and x:
                tech_col[t.group(1)] = int(x.group(1))
    tx = texts()
    info = {}
    for t, L in entries.items():
        (rel, k), tech = W.effective(L)
        info[t] = (rel, k, tech, W.era_index(tech_era.get(tech, "")))

    def name(t):
        k = info[t][1]
        return tx.get(W.text(k.get("Description")), t)

    def ours(t):
        r = info[t][0]
        return "Modules/Horizons/" in r or "Modules/FutureBuildings/" in r

    def kind(k):
        if W.text(k.get("iMaxGlobalInstances")) == "1":
            return "WW"
        if W.text(k.get("iMaxPlayerInstances")) == "1" or W.text(k.get("iMaxTeamInstances")) == "1":
            return "NW"
        return "REG"

    def prereqs(k):
        out = []
        for tag in ("PrereqInCityBuildings", "PrereqOrBuildings"):
            c = k.get(tag)
            if c is not None:
                out += [W.text(x) for x in c if W.text(x)]
        c = k.get("PrereqAmountBuildings")
        if c is not None:
            out += [W.text(x) for x in c.iter() if W.local(x.tag) == "BuildingType"]
        return out

    members = collections.defaultdict(list)
    for t, (rel, k, tech, e) in info.items():
        o = W.text(k.get("ObsoletesToBuilding"))
        if o and not ours(t):
            members[o].append(t)
    os.makedirs(OUT, exist_ok=True)
    tl = ["target\tname\ttech\ttech_col\tera\tstd_obsolete_tech\tobsolete_col\tcore_members\tsample_members\ttarget_effects"]
    std = {}
    for tgt, L in sorted(members.items()):
        if tgt not in info or len(L) < 2:
            continue
        rel, k, tech, e = info[tgt]
        ot = collections.Counter(W.text(info[x][1].get("ObsoleteTech")) for x in L).most_common(1)[0][0]
        std[tgt] = ot
        v, parts = W.value(k, max(e, 0))
        eff = ", ".join("%s %.0f" % kv for kv in sorted(parts.items(), key=lambda kv: -abs(kv[1]))[:5])
        tl.append("%s\t%s\t%s\t%s\t%s\t%s\t%s\t%d\t%s\t%s" % (tgt, name(tgt), tech, tech_col.get(tech, "?"), W.ERAS[e][8:] if e >= 0 else "?", ot,
                                                       tech_col.get(ot, "?"), len(L), "; ".join(name(x) for x in sorted(L)[:10]), eff))
    io.open(os.path.join(OUT, "targets.tsv"), "w", encoding="utf-8").write("\n".join(tl) + "\n")

    py = set()
    for p in glob.glob(os.path.join(MOD, "Assets", "Python", "**", "*.py"), recursive=True):
        py |= set(re.findall(r"BUILDING_[A-Z0-9_]+", io.open(p, encoding="utf-8", errors="replace").read()))
    ev = set()
    for p in glob.glob(os.path.join(MOD, "Assets", "**", "*Event*Infos*.xml"), recursive=True):
        ev |= set(re.findall(r"BUILDING_[A-Z0-9_]+", io.open(p, encoding="utf-8", errors="replace").read()))
    vic = set()
    for p in glob.glob(os.path.join(MOD, "Assets", "**", "*VictoryInfo*.xml"), recursive=True):
        vic |= set(re.findall(r"BUILDING_[A-Z0-9_]+", io.open(p, encoding="utf-8", errors="replace").read()))
    for t, (rel, k, tech, e) in info.items():
        if k.get("VictoryThresholds") is not None:
            vic.add(t)

    def parent_target(k, depth=2):
        for p in prereqs(k):
            if p in info:
                pk = info[p][1]
                o = W.text(pk.get("ObsoletesToBuilding"))
                if o:
                    return p, o, W.text(pk.get("ObsoleteTech"))
        if depth > 1:
            for p in prereqs(k):
                if p in info:
                    r = parent_target(info[p][1], depth - 1)
                    if r[0]:
                        return r
        return "", "", ""

    cl = ["type\tname\tera\ttech\ttech_col\tadvisor\teffects\tprereq_buildings\tprereq_bonuses\tcur_obsolete_tech\tcur_obsoletes_to\tflags\tparent\tparent_target\tparent_obsolete_tech\tparent_obsolete_col"]
    n = 0
    for t, (rel, k, tech, e) in sorted(info.items()):
        if not ours(t) or "iCost" not in k or kind(k) != "REG" or W.is_space(k) or e < 0 or W.num(k, "iCost") <= 0:
            continue
        flags = []
        if t in py:
            flags.append("python")
        if t in ev:
            flags.append("event")
        if t in vic:
            flags.append("victory")
        if k.get("ReligionType") is not None or k.get("PrereqReligion") is not None:
            flags.append("religion")
        if k.get("FreeBonus") is not None or k.get("ExtraFreeBonuses") is not None:
            flags.append("makes_resource")
        v, parts = W.value(k, e)
        eff = ", ".join("%s %.1f" % kv for kv in sorted(parts.items(), key=lambda kv: -abs(kv[1]))[:5])
        pb = []
        for tag in ("PrereqBonuses",):
            c = k.get(tag)
            if c is not None:
                pb += [W.text(x) for x in c.iter() if W.text(x).startswith("BONUS_")]
        if W.text(k.get("Bonus")):
            pb.append(W.text(k.get("Bonus")))
        par, ptgt, pot = parent_target(k)
        cl.append("\t".join([t, name(t), W.ERAS[e][8:], tech, str(tech_col.get(tech, "?")), W.text(k.get("Advisor"))[8:], eff,
                             ",".join(prereqs(k)), ",".join(pb), W.text(k.get("ObsoleteTech")), W.text(k.get("ObsoletesToBuilding")),
                             ",".join(flags), par, ptgt, pot, str(tech_col.get(pot, ""))]))
        n += 1
    io.open(os.path.join(OUT, "candidates.tsv"), "w", encoding="utf-8").write("\n".join(cl) + "\n")
    print("targets %d, candidates %d -> %s" % (len(tl) - 1, n, OUT))


if __name__ == "__main__":
    main()
