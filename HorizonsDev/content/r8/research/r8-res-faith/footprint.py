# -*- coding: utf-8 -*-
"""Footprint of one religion / corporation across the live mod (comment-blanked; .bak and other non-live files skipped).

    python footprint.py <token regex> [<token regex> ...]
For XML: every entry (innermost element that directly holds a <Type>) that mentions a token, with the tags that hold it.
For Python: every line that mentions a token."""
import os, re, sys
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets"
toks = [re.compile(t) for t in sys.argv[1:]]


def blank(t):
    return re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), t, flags=re.S)


def live(fn):
    return fn.endswith(".xml") or fn.endswith(".py")


for root, dirs, files in os.walk(MOD):
    for fn in files:
        if not live(fn):
            continue
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, MOD)
        try:
            t = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if fn.endswith(".py"):
            for i, line in enumerate(t.splitlines(), 1):
                s = line.split("#")[0]
                if any(k.search(s) for k in toks):
                    print("PY  %s:%d  %s" % (rel, i, line.strip()[:160]))
            continue
        b = blank(t)
        if not any(k.search(b) for k in toks):
            continue
        # gametext: just keys
        if "GameText" in rel:
            for m in re.finditer(r"<Tag>([^<]*)</Tag>", b):
                if any(k.search(m.group(1)) for k in toks):
                    print("TXT %s  %s" % (rel, m.group(1)))
            continue
        # find all <Type> positions; for each match, report nearest preceding Type
        types = [(m.start(), m.group(1)) for m in re.finditer(r"<Type>([^<]*)</Type>", b)]
        seen = {}
        for k in toks:
            for m in k.finditer(b):
                pre = [ty for pos, ty in types if pos <= m.start()]
                ty = pre[-1] if pre else "?"
                # tag holding it
                ls = b.rfind("<", 0, m.start())
                tag = re.match(r"</?(\w+)", b[ls:]).group(1) if ls >= 0 and re.match(r"</?(\w+)", b[ls:]) else "?"
                seen.setdefault(ty, set()).add(tag)
        for ty, tags in seen.items():
            print("XML %s  %s  [%s]" % (rel, ty, ",".join(sorted(tags))))
