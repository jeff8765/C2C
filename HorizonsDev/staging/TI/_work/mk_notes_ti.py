# -*- coding: ascii -*-
"""Batch TI helper: writes staging\\TI\\notes_TI.md = _work\\notes_body.md (hand-written) with its {{...}} blocks filled
from the generator's table, the checker's output and the comparison tables, so the notes cannot drift from the files.

    python gen_ti.py && python compare_ti.py && python mk_notes_ti.py
"""
import os, sys, io, contextlib, collections

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)


def design_table():
    rows = [l.split("\t") for l in open(os.path.join(HERE, "civics_TI.tsv"), encoding="ascii").read().splitlines()]
    head, rows = rows[0], rows[1:]
    o = []
    last = None
    for r in rows:
        d = dict(zip(head, r))
        opt = d["option"].replace("CIVICOPTION_HZ_FOREIGN", "Foreign Affairs (new)").replace("CIVICOPTION_", "").title()
        if opt != last:
            o += ["", "**%s**" % opt, "", "| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |",
                  "|---|---|---|---|---|---|"]
            last = opt
        o.append("| %s (%s, %s) | %s, %s | %s | %s | %s | %s |" % (
            d["name"], d["era"].title(), d["tech"].replace("TECH_", ""), d["upkeep"], d["anarchy"], d["effects"] or "(none)",
            d["flavors"] or "-", d["between"], d["why"]))
    return "\n".join(o)


def verify_output():
    import verify_ti
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = verify_ti.main(STAGE)
    lines = buf.getvalue().splitlines()
    warn = [l for l in lines if l.startswith("WARN")]
    tail = [l for l in lines if l.startswith("verify_ti:")]
    info = [l for l in lines if l.startswith("INFO")]
    return code, warn, tail, info


def main():
    body = open(os.path.join(HERE, "notes_body.md"), encoding="ascii").read()
    code, warn, tail, info = verify_output()
    comp = open(os.path.join(HERE, "compare_TI.md"), encoding="ascii").read()
    comp = comp.split("\n", 1)[1] if comp.startswith("# ") else comp          # drop its own title line
    comp = comp.replace("\n## ", "\n### ")
    fill = collections.OrderedDict([
        ("{{SOURCES}}", open(os.path.join(HERE, "notes_sources.md"), encoding="ascii").read().strip()),
        ("{{DESIGN_TABLE}}", design_table()),
        ("{{VERIFY_TAIL}}", "\n".join(tail)),
        ("{{VERIFY_WARNINGS}}", "\n".join(warn)),
        ("{{VERIFY_INFO}}", "\n".join(info)),
        ("{{COMPARE}}", comp.strip()),
    ])
    for k, v in fill.items():
        assert k in body, k
        body = body.replace(k, v)
    assert "{{" not in body, body[body.index("{{"):][:60]
    body.encode("ascii")
    p = os.path.join(STAGE, "notes_TI.md")
    with open(p, "w", encoding="ascii", newline="\n") as f:
        f.write(body)
    print("wrote", p, "(%d lines; checker exit %d, %d warnings)" % (body.count("\n") + 1, code, len(warn)))


if __name__ == "__main__":
    main()
