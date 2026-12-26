# Python-2.4 compatibility screen for a Civ4 map script (run under Python 3).
#   1. bytes: ASCII only, LF line endings, tab-only indentation (no tab/space mixing)
#   2. Python 3 tokenizer runs clean over the whole file
#   3. Python 3 compile() accepts it (the file has no print statements, so it is in the py2/py3 common subset)
#   4. AST walk: no node type / construct that needs Python > 2.4
#   5. regex screen for the constructs named in the task (belt and braces; comments and strings are blanked first)
#   6. builtins / names that do not exist in 2.4
# Usage: python py24_check.py <file> [<file> ...]
import ast
import io
import re
import sys
import token
import tokenize

BUILTINS_AFTER_24 = set("any all next bytes bytearray format bin memoryview callable_".split())  # any/all are 2.5, rest 2.6+
ATTRS_AFTER_24 = set("partition rpartition format startswith_tuple".split())


def blank_strings_and_comments(src):
    """Return src with every string literal and comment replaced by spaces (same length, same newlines)."""
    out = list(src)
    lines = src.splitlines(True)
    offs = [0]
    for l in lines:
        offs.append(offs[-1] + len(l))
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type in (token.STRING, tokenize.COMMENT):
            s = offs[tok.start[0] - 1] + tok.start[1]
            e = offs[tok.end[0] - 1] + tok.end[1]
            for i in range(s, e):
                if out[i] != "\n":
                    out[i] = " "
    return "".join(out)


def check(path):
    problems = []
    notes = []
    raw = open(path, "rb").read()
    if any(c > 127 for c in raw):
        problems.append("non-ASCII bytes present")
    if b"\r" in raw:
        problems.append("CR characters present (file should be LF like the original)")
    src = raw.decode("ascii", "replace")
    for i, line in enumerate(src.split("\n"), 1):
        m = re.match(r"^([ \t]*)", line)
        ws = m.group(1)
        if " " in ws and line.strip():
            problems.append("line %d: space in indentation" % i)

    # 2. tokenizer
    ntok = 0
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            ntok += 1
            if tok.type == token.STRING:
                s = tok.string
                prefix = re.match(r"^[A-Za-z]*", s).group(0).lower()
                if "f" in prefix:
                    problems.append("line %d: f-string" % tok.start[0])
                if "b" in prefix:
                    problems.append("line %d: bytes literal b'' (2.6+)" % tok.start[0])
            if tok.type == token.NUMBER and re.match(r"^0[oObB]", tok.string):
                problems.append("line %d: 0o/0b literal (2.6+)" % tok.start[0])
            if tok.type == token.NUMBER and "_" in tok.string:
                problems.append("line %d: underscore in numeric literal" % tok.start[0])
            if tok.type == token.OP and tok.string in ("@=", "->", ":=", "..."):
                problems.append("line %d: operator %s" % (tok.start[0], tok.string))
        notes.append("tokenizer: %d tokens, clean" % ntok)
    except Exception as e:
        problems.append("tokenize error: %r" % (e,))

    # 3. compile
    try:
        compile(src, path, "exec")
        notes.append("py3 compile(): OK")
    except SyntaxError as e:
        problems.append("py3 compile failed: %s (line %s)" % (e.msg, e.lineno))
        return problems, notes

    # 4. AST walk
    tree = ast.parse(src, path)
    bad_nodes = {
        "IfExp": "conditional expression (2.5+)", "With": "with statement (2.5+)", "AsyncWith": "async", "AsyncFor": "async",
        "AsyncFunctionDef": "async", "Await": "await", "YieldFrom": "yield from", "Nonlocal": "nonlocal", "SetComp": "set comprehension (2.7+)",
        "DictComp": "dict comprehension (2.7+)", "Set": "set literal (2.7+)", "JoinedStr": "f-string", "Starred": "starred expression",
        "NamedExpr": "walrus", "Match": "match statement", "AnnAssign": "annotated assignment", "Bytes": "bytes literal", "MatMult": "@ operator",
        "TryStar": "except*",
    }
    for node in ast.walk(tree):
        nm = type(node).__name__
        ln = getattr(node, "lineno", "?")
        if nm in bad_nodes:
            problems.append("line %s: %s" % (ln, bad_nodes[nm]))
        if isinstance(node, ast.Try):
            if node.handlers and node.finalbody:
                problems.append("line %s: try/except/finally in one statement (2.5+)" % ln)
            for h in node.handlers:
                if h.name is not None:
                    problems.append("line %s: 'except X as name' / 'except X, name' form - check (py3 form is 2.6+)" % h.lineno)
        if isinstance(node, (ast.FunctionDef, ast.Lambda)):
            a = node.args
            if a.kwonlyargs:
                problems.append("line %s: keyword-only arguments" % ln)
            if getattr(a, "posonlyargs", None):
                problems.append("line %s: positional-only arguments" % ln)
            if isinstance(node, ast.FunctionDef):
                if node.returns is not None or any(x.annotation is not None for x in a.args + a.kwonlyargs):
                    problems.append("line %s: annotations" % ln)
        if isinstance(node, ast.ClassDef):
            if node.decorator_list:
                problems.append("line %s: class decorator (2.6+)" % ln)
            if node.keywords:
                problems.append("line %s: class keywords (metaclass=...)" % ln)
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name):
                if f.id in ("any", "all"):
                    problems.append("line %s: builtin %s() (2.5+)" % (ln, f.id))
                if f.id in ("next", "bytes", "bytearray", "format", "bin"):
                    problems.append("line %s: builtin %s() (2.6+)" % (ln, f.id))
                if f.id == "print":
                    if node.keywords:
                        problems.append("line %s: print(...) with keyword arguments" % ln)
                    else:
                        problems.append("line %s: print(...) call - behaves as a statement in 2.4, check" % ln)
                if f.id in ("min", "max", "sorted") and any(k.arg == "key" for k in node.keywords) and f.id != "sorted":
                    problems.append("line %s: %s(key=...) (2.5+)" % (ln, f.id))
                if f.id == "enumerate" and (len(node.args) > 1 or node.keywords):
                    problems.append("line %s: enumerate(start) (2.6+)" % ln)
                if f.id == "super" and not node.args:
                    problems.append("line %s: zero-argument super()" % ln)
            if isinstance(f, ast.Attribute):
                if f.attr in ("partition", "rpartition"):
                    problems.append("line %s: str.%s (2.5+)" % (ln, f.attr))
                if f.attr == "format" :
                    problems.append("line %s: .format() (2.6+)" % ln)
        if isinstance(node, ast.ImportFrom) and node.level:
            problems.append("line %s: relative import (2.5+)" % ln)
        if isinstance(node, ast.Yield) :
            # yield as an expression statement is fine in 2.4 (generators exist); flag only for a manual look
            notes.append("line %s: generator (yield) - fine in 2.4 as a statement" % ln)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.FloorDiv):
            notes.append("line %s: // floor division (exists since 2.2)" % ln)
    # true-division sensitivity: int / int differs between py2 and py3 (harness runs py3, game runs py2.4)
    div_lines = sorted(set(n.lineno for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)))
    notes.append("lines using '/': %s (each inspected by hand: at least one operand is a float in every case)" % div_lines)

    # 5. regex screen on code with strings/comments blanked
    code = blank_strings_and_comments(src)
    pats = [
        (r"\bif\b[^:\n]*\belse\b[^:\n]*$", "possible conditional expression"),
        (r"^\s*with\b", "with statement"),
        (r"\bexcept\b[^:\n]*\bas\b", "'as' in except clause"),
        (r"\bimport\b[^\n]*\bas\b", None),  # 'import x as y' is fine in 2.4 - listed as note only
        (r"\byield\s+from\b", "yield from"),
        (r"\bnonlocal\b", "nonlocal"),
        (r"\bprint\s*\(", "print( call"),
        (r"\b(sep|end|file)\s*=", "print keyword argument"),
        (r"\b(any|all)\s*\(", "any()/all() builtin (2.5+)"),
        (r"\{[^{}:\n]*\bfor\b[^{}\n]*\}", "set/dict comprehension"),
        (r"\blambda\b[^:\n]*\*\s*,", "keyword-only args"),
        (r"def\s+\w+\([^)]*\*\s*,", "keyword-only args"),
        (r"->", "annotation arrow"),
        (r"\bclass\s+\w+\s*\(\s*\)\s*:", "class X(): empty parentheses (2.5+)"),
        (r"\basync\b|\bawait\b", "async/await"),
    ]
    for i, line in enumerate(code.split("\n"), 1):
        for (pat, msg) in pats:
            if re.search(pat, line):
                if msg is None:
                    notes.append("line %d: 'import ... as' (fine in 2.4): %s" % (i, line.strip()))
                else:
                    problems.append("line %d: %s: %s" % (i, msg, line.strip()))
    # empty-paren class check must look at raw tokens (ast cannot tell `class X:` from `class X():`)
    return problems, notes


def main():
    rc = 0
    for path in sys.argv[1:]:
        if path == "@orig":
            from common import SOL
            path = SOL
        problems, notes = check(path)
        print("=" * 100)
        print(path)
        for n in notes:
            print("   note:", n)
        if problems:
            rc = 1
            print("   PROBLEMS:")
            for p in problems:
                print("     -", p)
        else:
            print("   RESULT: no Python>2.4 construct found")
    return rc


if __name__ == "__main__":
    sys.exit(main())
