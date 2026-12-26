# -*- coding: utf-8 -*-
"""Replacement chains for our buildings (2026-11-18), step 2: the plan and its application.
Read content/balance/replace/README.md first.

    python tools/replace_apply.py plan            mapping.tsv -> plan.json (our buildings' edits) + the XR file
                                                  staging/XR/Modules/Horizons/zDepend_Horizons_XR_CIV4BuildingInfos.xml
                                                  (complete bForceOverwrite definitions of the buffed replacement
                                                  buildings) + targets_report.tsv
    python tools/replace_apply.py apply <roots>   write our buildings' edits (ObsoleteTech, ObsoletesToBuilding,
                                                  ReplacementBuildings) into the building files under the roots; idempotent
    python tools/replace_apply.py check <roots>

Engine facts used (DLL source): a building whose ObsoleteTech the team learns is taken from every city and the city
gets its ObsoletesToBuilding free (CvTeam.cpp 4677); ReplacementBuildings switch a building off in a city that has
the replacement (CvCity.cpp 22319). Core replacement buildings carry ~1.32 x the sum of what they absorb, so ours are
added one to one. A module entry with bForceOverwrite replaces the whole core object (CvXMLLoadUtilitySet.cpp 1583,
precedent Pepper2000), so no merge semantics apply; the definition is built from the core entry plus the module merge
entries that load before zDepend_Horizons_XR (FutureBuildings, Bad_Karma, Horizons DA / TX).
"""
import copy
import glob
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wonder_rebalance as W  # noqa: E402

HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
RD = os.path.join(HZ, "content", "balance", "replace")
XR_FILE = os.path.join(HZ, "staging", "XR", "Modules", "Horizons", "zDepend_Horizons_XR_CIV4BuildingInfos.xml")

# tags that are never folded into a replacement building (identity, cost, prerequisites, art, AI, limits, flags)
SKIP = re.compile(r"^(Type|Description|Civilopedia|Strategy|Help|Advisor|ArtDefineTag|MovieDefineTag|Button|ConstructSound|"
                  r"iCost.*|iHurry.*|PrereqTech|TechTypes|Prereq.*|Obsolete.*|Replacement.*|ConstructCondition|"
                  r"MapCategoryTypes|Flavors|iAsset|iPower|iConquestProb|fVisibilityPriority|iAIWeight|Categories|"
                  r"SpecialBuildingType|iMinAreaSize|iMax.*|iExtraPlayerInstances|ExtendsBuilding|CommerceChangeDoubleTimes|"
                  r"GreatPeopleUnitType|b[A-Z].*|NotGameOption|PrereqGameOption|FreeStartEra|MaxStartEra|iLevelPrereq|"
                  r"iCitiesPrereq|iTeamsPrereq|iMinLatitude|iMaxLatitude|VicinityBonus|RawVicinityBonus|HolyCity|"
                  r"ReligionType|StateReligion|FoundsCorporation|GlobalReligionCommerce|GlobalCorporationCommerce|"
                  r"VictoryPrereq|VictoryThresholds|DiploVoteType|FreeBuilding|FreeAreaBuilding|CivicOption|iVictory.*|"
                  r"ImprovementFreeSpecialists|PowerBonus|Properties|PrereqMinProperties|PrereqMaxProperties)$")
MAX_TAGS = ("iLineOfSight",)                  # the best of, not the sum


def local(t):
    return t.split("}")[-1]


def ns_copy(el):
    """a deep copy with the schema namespace taken off every tag (ElementTree would write ns0: prefixes)"""
    c = copy.deepcopy(el)
    for x in c.iter():
        x.tag = local(x.tag)
    return c


def is_int(s):
    s = (s or "").strip()
    return s.lstrip("-").isdigit()


def key_of(item):
    """the identity of a list item: the text of its non-numeric leaf children"""
    k = []
    for c in item.iter():
        if c is item:
            continue
        if len(c) == 0 and not is_int(c.text) and (c.text or "").strip():
            k.append("%s=%s" % (local(c.tag), c.text.strip()))
    return "|".join(k)


def add_numeric(dst, src):
    """add src's numbers into dst (same structure); arrays of ints are added element-wise and extended"""
    dk = list(dst)
    sk = list(src)
    if not dk and not sk:
        if is_int(dst.text) and is_int(src.text):
            dst.text = str(int(dst.text) + int(src.text))
        return
    if all(len(c) == 0 and is_int(c.text) for c in dk + sk) and dk and sk and len(set(local(c.tag) for c in dk + sk)) == 1:
        tag = local(dk[0].tag)
        for i, c in enumerate(sk):
            if i < len(dk):
                dk[i].text = str(int(dk[i].text) + int(c.text))
            else:
                e = ET.SubElement(dst, tag)
                e.text = c.text
        return
    used = set()
    for c in sk:
        match = None
        for j, d in enumerate(dk):
            if j not in used and local(d.tag) == local(c.tag) and (len(c) > 0 or is_int(c.text)) and key_of(d) == key_of(c):
                match = j
                break
        if match is None:
            if len(c) == 0 and not is_int(c.text):
                continue        # a key leaf (same key already matched by the caller)
            dst.append(ns_copy(c))
        else:
            used.add(match)
            add_numeric(dk[match], c)


def merge_list(dst, src):
    """keyed list: items with the same key are added, new keys appended"""
    for item in src:
        k = key_of(item)
        found = None
        for d in dst:
            if local(d.tag) == local(item.tag) and key_of(d) == k:
                found = d
                break
        if found is None:
            dst.append(ns_copy(item))
        else:
            add_numeric(found, item)


def merge_props(dst, src):
    """PropertyManipulators: constant sources of the same property are added, any other source appended"""
    for s in src:
        sk = {local(x.tag): x for x in s.iter()}
        if local(s.tag) == "PropertySource" and W.text(sk.get("PropertySourceType")) == "PROPERTYSOURCE_CONSTANT" and len(list(s)) <= 3:
            hit = None
            for d in dst:
                dk = {local(x.tag): x for x in d.iter()}
                if local(d.tag) == "PropertySource" and W.text(dk.get("PropertySourceType")) == "PROPERTYSOURCE_CONSTANT" \
                        and W.text(dk.get("PropertyType")) == W.text(sk.get("PropertyType")) and len(list(d)) <= 3:
                    hit = dk
                    break
            if hit is not None and is_int(hit["iAmountPerTurn"].text):
                hit["iAmountPerTurn"].text = str(int(hit["iAmountPerTurn"].text) + int(sk["iAmountPerTurn"].text))
                continue
        dst.append(ns_copy(s))


def insert_child(parent, el, order):
    names = [local(c.tag) for c in parent]
    tag = local(el.tag)
    if tag not in order:      # defined but not in the BuildingInfo sequence (the loader does not enforce it): at the end
        parent.append(el)
        return
    before = set(order[:order.index(tag)])
    pos = 0
    for i, n in enumerate(names):
        if n in before:
            pos = i + 1
    parent.insert(pos, el)


LOWER_IS_BETTER = re.compile(r"^i(Global|Enemy)?(Maintenance|WarWeariness|HurryAnger|Anarchy|UnitUpgradePrice|"
                             r"OccupationTime|RevIdx\w*)\w*$")
BAD_PROPS = ("CRIME", "DISEASE", "POLLUTION", "FLAMMAB")


def benefits_only(src_k):
    """copies of a building's tags without its drawbacks: core replacement buildings are the modernised form and keep
    the benefits of what they absorb, not its unhealthiness, pollution or negative yields"""
    out = {}
    for tag, c in src_k.items():
        c = ns_copy(c)
        if tag == "PropertyManipulators":
            for srcx in list(c):
                sk = {local(x.tag): x for x in srcx.iter()}
                pt = W.text(sk.get("PropertyType"))
                amt = W.text(sk.get("iAmountPerTurn"))
                if is_int(amt):
                    good = (int(amt) < 0) if any(b in pt for b in BAD_PROPS) else (int(amt) > 0)
                    if not good:
                        c.remove(srcx)
            out[tag] = c
            continue
        lower = bool(LOWER_IS_BETTER.match(tag))
        for x in c.iter():
            if len(x) == 0 and is_int(x.text):
                v = int(x.text)
                if (v > 0 and lower) or (v < 0 and not lower):
                    x.text = "0"
        out[tag] = c
    return out


def fold(target_el, src_k, order, report):
    """fold the effects (benefits only) of one building (dict of top-level children) into the target element"""
    src_k = benefits_only(src_k)
    tk = {local(c.tag): c for c in target_el}
    for tag, c in src_k.items():
        if SKIP.match(tag):
            continue
        if tag == "PropertyManipulators":
            if tag not in tk:
                e = ET.Element(tag)
                insert_child(target_el, e, order)
                tk[tag] = e
            merge_props(tk[tag], c)
            continue
        if len(c) == 0:
            if not is_int(c.text) or int(c.text) == 0:
                continue
            if tag in tk:
                if tag in MAX_TAGS:
                    tk[tag].text = str(max(int(tk[tag].text), int(c.text)))
                else:
                    tk[tag].text = str(int(tk[tag].text) + int(c.text))
            else:
                e = ET.Element(tag)
                e.text = c.text.strip()
                insert_child(target_el, e, order)
                tk[tag] = e
            continue
        kids = list(c)
        if all(len(x) == 0 and is_int(x.text) for x in kids):            # an array
            if tag in tk:
                add_numeric(tk[tag], c)
            else:
                insert_child(target_el, ns_copy(c), order)
                tk[tag] = target_el.find(tag)
            continue
        if all(len(x) == 0 for x in kids):                                 # a list of type names (FreePromoTypes ...)
            if tag in tk:
                have = set(W.text(x) for x in tk[tag])
                for x in kids:
                    if W.text(x) not in have:
                        tk[tag].append(ns_copy(x))
            else:
                insert_child(target_el, ns_copy(c), order)
                tk[tag] = target_el.find(tag)
            continue
        if tag in tk:                                                      # a keyed list
            merge_list(tk[tag], c)
        else:
            insert_child(target_el, ns_copy(c), order)
            tk[tag] = target_el.find(tag)
        report.add(tag)


def indent(el, level=2):
    pad = "\n" + "\t" * level
    if len(el):
        if not (el.text or "").strip():
            el.text = pad + "\t"
        for i, c in enumerate(el):
            indent(c, level + 1)
            c.tail = pad + ("\t" if i < len(el) - 1 else "")
    return el


# ------------------------------------------------------------------------------------------------------------- plan
def core_block(t):
    """(element of the core entry, [module merge entries in load order before XR]) of building t"""
    core = None
    merges = []
    files = W.building_files(os.path.join(MOD, "Assets"))
    files.sort(key=lambda p: (1 if "/Modules/" in p.replace("\\", "/") else 0, "zDepend_" in os.path.basename(p), p))
    for p in files:
        rel = p.replace("\\", "/").split("/Assets/")[1]
        if "zDepend_Horizons_XR_" in rel:
            continue
        s = io.open(p, encoding="utf-8", errors="replace").read()
        if ("<Type>%s</Type>" % t) not in s:
            continue
        for b in ET.fromstring(s.encode("utf-8")).iter():
            if local(b.tag) == "BuildingInfo" and W.text(next((c for c in b if local(c.tag) == "Type"), None)) == t:
                if core is None and "/Modules/" not in "/" + rel:
                    core = b
                elif core is not None:
                    merges.append((rel, b))
    return core, merges


def overlay(core, merge, order):
    """apply a sparse module merge entry the way copyNonDefaults would for the tags it carries"""
    ck = {local(c.tag): c for c in core}
    for c in merge:
        tag = local(c.tag)
        if tag == "Type":
            continue
        if tag == "PropertyManipulators" and tag in ck:
            for s in c:
                ck[tag].append(ns_copy(s))
            continue
        if tag in ck:
            core.remove(ck[tag])
        insert_child(core, ns_copy(c), order)
        ck = {local(x.tag): x for x in core}


def plan():
    order = W.schema_order()
    rows = [l.split("\t") for l in io.open(os.path.join(RD, "mapping.tsv"), encoding="utf-8").read().splitlines()[1:] if l.strip()]
    tech_era, entries = W.load_game()
    cand = {l.split("\t")[0]: l.split("\t") for l in io.open(os.path.join(RD, "candidates.tsv"), encoding="utf-8").read().splitlines()[1:]}
    def chain(tgt):
        """the target and every building it later obsoletes into (core chains such as Lyceum -> Elementary School)"""
        out = []
        while tgt and tgt in entries and tgt not in out:
            out.append(tgt)
            (rel_, k_), tech_ = W.effective(entries[tgt])
            tgt = W.text(k_.get("ObsoletesToBuilding"))
        return out

    plans = []
    by_target = {}
    for r in rows:
        t, dec, tgt, otech = r[0], r[1], r[2], r[3]
        if dec != "REPLACE":
            continue
        if t not in entries or tgt not in entries:
            print("unknown type in mapping:", t, tgt)
            continue
        (rel, k), tech = W.effective(entries[t])
        edits = []
        cur_ot = W.text(k.get("ObsoleteTech"))
        if cur_ot != otech:
            edits.append(dict(tag="ObsoleteTech", old=cur_ot, new=otech))
        cur_o2 = W.text(k.get("ObsoletesToBuilding"))
        if cur_o2 != tgt:
            edits.append(dict(tag="ObsoletesToBuilding", old=cur_o2, new=tgt))
        rep = k.get("ReplacementBuildings")
        cur_rep = [W.text(x) for x in rep] if rep is not None else []
        ch = chain(tgt)
        new_rep = cur_rep + [x for x in ch if x not in cur_rep]
        if new_rep != cur_rep:
            edits.append(dict(tag="ReplacementBuildings", old=cur_rep, new=new_rep))
        plans.append(dict(type=t, target=tgt, chain=ch, edits=edits))
        for x in ch:           # our effects travel along the whole chain, or they would vanish at its next step
            by_target.setdefault(x, []).append((t, k))
    json.dump(plans, io.open(os.path.join(RD, "plan.json"), "w", encoding="utf-8"), indent=1)
    # the replacement buildings
    out = []
    rep_lines = ["target\tabsorbs\tvalue_before\tvalue_after\tfolded_lists\tbuildings"]
    for tgt in sorted(by_target):
        core, merges = core_block(tgt)
        if core is None:
            print("no core entry for", tgt)
            continue
        el = ns_copy(core)
        for rel, m in merges:
            overlay(el, m, order)
        (trel, tkk), ttech = W.effective(entries[tgt])
        e = W.era_index(tech_era.get(ttech, ""))
        v0 = W.value({local(c.tag): c for c in el}, max(e, 0))[0]
        rep = set()
        for t, k in by_target[tgt]:
            fold(el, k, order, rep)
        # a target that now has great-people points but no great-person type takes the first contributor's type
        if el.find("iGreatPeopleRateChange") is not None and el.find("GreatPeopleUnitType") is None:
            for t, k in by_target[tgt]:
                if W.text(k.get("GreatPeopleUnitType")):
                    g = ET.Element("GreatPeopleUnitType")
                    g.text = W.text(k.get("GreatPeopleUnitType"))
                    insert_child(el, g, order)
                    break
        fo = el.find("bForceOverwrite")
        if fo is None:
            fo = ET.Element("bForceOverwrite")
            insert_child(el, fo, order)
        fo.text = "1"
        v1 = W.value({local(c.tag): c for c in el}, max(e, 0))[0]
        rep_lines.append("%s\t%d\t%.1f\t%.1f\t%s\t%s" % (tgt, len(by_target[tgt]), v0, v1, ",".join(sorted(rep)), ",".join(t for t, k in by_target[tgt])))
        el.tail = None
        indent(el, 2)
        out.append("\t\t" + ET.tostring(el, encoding="unicode").rstrip())
    head = ('<?xml version="1.0"?>\n<!-- Horizons batch XR (2026-11-18, tools/replace_apply.py - generated, do not edit): complete\n'
            '     definitions (bForceOverwrite) of the core replacement buildings that absorb our obsolete buildings. Each is\n'
            '     its core entry, the module merge entries that load before this file, plus the effects of every building of\n'
            '     ours that now obsoletes into it (content/balance/replace/plan.json). -->\n'
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n')
    os.makedirs(os.path.dirname(XR_FILE), exist_ok=True)
    io.open(XR_FILE, "w", encoding="utf-8", newline="\r\n").write(head + "\n".join(out) + "\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n")
    io.open(os.path.join(RD, "targets_report.tsv"), "w", encoding="utf-8").write("\n".join(rep_lines) + "\n")
    print("our buildings to edit: %d; replacement buildings rewritten: %d -> %s" % (len(plans), len(out), XR_FILE))


# ------------------------------------------------------------------------------------------------------------ apply
def apply_file(path, by, order, mode):
    s = io.open(path, encoding="utf-8", newline="").read()
    out = []
    pos = 0
    changed = 0
    probs = []
    for m in re.finditer(r"<BuildingInfo>(.*?)</BuildingInfo>", s, re.S):
        blk_s, blk_e = m.start(1), m.end(1)
        tm = re.search(r"<Type>(.*?)</Type>", m.group(1))
        t = tm.group(1).strip() if tm else ""
        p = by.get(t)
        if p is None or "<iCost>" not in m.group(1):
            continue
        block = s[blk_s:blk_e]
        ind = re.search(r"\n([ \t]*)<", block)
        indent_ = ind.group(1) if ind else "\t\t\t"
        for ed in p["edits"]:
            ch = W.top_children(block, 0, len(block))
            names = [c[0] for c in ch]
            tag = ed["tag"]
            if tag == "ReplacementBuildings":
                new = "<ReplacementBuildings>" + "".join("\n%s\t<BuildingType>%s</BuildingType>" % (indent_, x) for x in ed["new"]) + "\n%s</ReplacementBuildings>" % indent_
                cur = re.findall(r"<BuildingType>(.*?)</BuildingType>", block[ch[names.index(tag)][3]:ch[names.index(tag)][4]]) if tag in names else []
            else:
                new = "<%s>%s</%s>" % (tag, ed["new"], tag)
                cur = block[ch[names.index(tag)][3]:ch[names.index(tag)][4]].strip() if tag in names else ""
            if cur == ed["new"]:
                continue
            if cur != ed["old"]:
                probs.append("%s %s: found %s, plan expects %s" % (t, tag, cur, ed["old"]))
                continue
            if mode != "apply":
                probs.append("%s %s: %s (plan %s)" % (t, tag, cur, ed["new"]))
                continue
            if tag in names:
                c = ch[names.index(tag)]
                block = block[:c[1]] + new + block[c[2]:]
            else:
                before = set(order[:order.index(tag)])
                at = None
                for c in ch:
                    if c[0] in before:
                        at = c[2]
                block = block[:at] + "\n" + indent_ + new + block[at:]
            changed += 1
        out.append(s[pos:blk_s])
        out.append(block)
        pos = blk_e
    out.append(s[pos:])
    if mode == "apply" and changed:
        io.open(path, "w", encoding="utf-8", newline="").write("".join(out))
    return changed, probs


def run_apply(roots, mode):
    plans = json.load(io.open(os.path.join(RD, "plan.json"), encoding="utf-8"))
    by = {p["type"]: p for p in plans}
    order = W.schema_order()
    total = 0
    probs = []
    seen = set()
    for root in roots:
        for f in W.building_files(root):
            if "zDepend_Horizons_XR_" in f:
                continue
            s = io.open(f, encoding="utf-8", errors="replace").read()
            hit = [t for t in by if ("<Type>%s</Type>" % t) in s]
            if not hit:
                continue
            n, pr = apply_file(f, by, order, mode)
            total += n
            probs += ["%s: %s" % (os.path.relpath(f, root), x) for x in pr]
            seen |= set(hit)
    print("%s: %d values written; %d of %d planned buildings found" % (mode, total, len(seen), len(by)))
    for x in probs[:60]:
        print("  " + x)
    return 1 if probs else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "plan":
        plan()
    elif cmd in ("apply", "check"):
        sys.exit(run_apply(sys.argv[2:], cmd))
    else:
        print(__doc__)
