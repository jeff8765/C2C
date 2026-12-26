# Batch TI helper (read-only): tag paths ("shapes") the live civic file uses, with counts and one example each.
#   python live_shapes.py [out.txt]
import os, sys, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CIVICS = os.path.join(MOD, "Assets", "XML", "Civilizations", "CIV4CivicInfos.xml")


def strip_ns(tag):
    return tag.split("}", 1)[1] if "}" in tag else tag


def walk(el, path, acc):
    p = path + "/" + strip_ns(el.tag) if path else strip_ns(el.tag)
    acc.append((p, (el.text or "").strip(), len(list(el))))
    for k in el:
        walk(k, p, acc)


def main():
    root = ET.parse(CIVICS).getroot()
    paths = collections.Counter()
    civs_with = collections.defaultdict(set)
    example = {}
    n = 0
    for ci in root.iter():
        if strip_ns(ci.tag) != "CivicInfo":
            continue
        n += 1
        typ = [c.text.strip() for c in ci if strip_ns(c.tag) == "Type"][0]
        for ch in ci:
            acc = []
            walk(ch, "", acc)
            for p, t, nk in acc:
                paths[p] += 1
                civs_with[p].add(typ)
                if p not in example and (t or nk):
                    example[p] = (typ, t)
    out = ["civics: %d" % n, "path | occurrences | civics | example"]
    for p in sorted(paths):
        ex = example.get(p, ("", ""))
        out.append("%-90s %5d %4d  %s %s" % (p, paths[p], len(civs_with[p]), ex[0], ex[1][:40]))
    text = "\n".join(out)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w", encoding="utf-8").write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
