# Python 3 host for civstub.py / driver.py.
#
# The map script and the copy of the game's CvMapGeneratorUtil.py are Python 2 sources.  To run them here
# with Python 2 meaning:
#   * a source that does not parse as Python 3 (CvMapGeneratorUtil.py: print statements, xrange ...) goes
#     through lib2to3 first; the map script itself is in the common subset and is NOT rewritten;
#   * every "/" is compiled as a call of py2div(), which floors when both operands are ints - Python 2's rule.
# Whether that really reproduces Python 2.4 is not assumed but measured: the same jobs run inside the
# game's python24.dll (run_py24.ps1) and the two result files are compared byte for byte (compare_runs.py).
import ast
import builtins
import os
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
SCRIPT_V2 = os.path.join(V2, "C2C_Sol.py")
MGU_COPY = os.path.join(HERE, "mgu_copy", "CvMapGeneratorUtil.py")


INT_DIVISIONS = {}      # source file -> how often "/" ran with two ints (where Python 2 and 3 differ)


def py2div(a, b, tag):
    if isinstance(a, int) and isinstance(b, int):
        INT_DIVISIONS[tag] = INT_DIVISIONS.get(tag, 0) + 1
        return a // b
    return a / b


class DivFix(ast.NodeTransformer):
    def __init__(self, tag):
        self.tag = tag

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if isinstance(node.op, ast.Div):
            call = ast.Call(func=ast.Name(id="__py2div__", ctx=ast.Load()), args=[node.left, node.right, ast.Constant(self.tag)], keywords=[])
            return ast.copy_location(call, node)
        return node

    def visit_AugAssign(self, node):
        self.generic_visit(node)
        if isinstance(node.op, ast.Div):
            load = ast.parse(ast.unparse(node.target), mode="eval").body
            call = ast.Call(func=ast.Name(id="__py2div__", ctx=ast.Load()), args=[load, node.value, ast.Constant(self.tag)], keywords=[])
            return ast.copy_location(ast.Assign(targets=[node.target], value=call), node)
        return node


_refactor = None
CONVERTED = {}


def to_py3_source(src, name):
    global _refactor
    if _refactor is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from lib2to3 import refactor
            _refactor = refactor.RefactoringTool(refactor.get_fixers_from_package("lib2to3.fixes"))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return str(_refactor.refactor_string(src, name))


_code_cache = {}


def load(path, d):
    """execute a Python 2 source file in dict d with Python 2 division"""
    key = os.path.abspath(path)
    code = _code_cache.get(key)
    if code is None:
        with open(path, "r", encoding="latin-1", newline="") as f:
            src = f.read().replace("\r\n", "\n")
        if not src.endswith("\n"):
            src += "\n"
        try:
            tree = ast.parse(src, path)
            CONVERTED[key] = False
        except SyntaxError:
            tree = ast.parse(to_py3_source(src, path), path)
            CONVERTED[key] = True
        tree = DivFix(os.path.basename(path)).visit(tree)
        INT_DIVISIONS.setdefault(os.path.basename(path), 0)
        ast.fix_missing_locations(tree)
        code = compile(tree, path, "exec")
        _code_cache[key] = code
    d["__py2div__"] = py2div
    exec(code, d)


def literals(path):
    d = {}
    with open(path, "r") as f:
        exec(compile(f.read(), path, "exec"), d)
    return d


def namespace(data="stubdata.py"):
    """a fresh namespace with the engine emulator loaded"""
    if not hasattr(builtins, "unicode"):
        builtins.unicode = str
    ns = {"STUBDATA": literals(os.path.join(HERE, data)), "APIDATA": literals(os.path.join(HERE, "apidata.py")),
          "__name__": "civstub_ns"}
    with open(os.path.join(HERE, "civstub.py"), "r") as f:
        exec(compile(f.read(), os.path.join(HERE, "civstub.py"), "exec"), ns)
    ns["LOAD"] = load
    return ns


def run_jobs(script, jobs, out, data="stubdata.py", mgu=MGU_COPY):
    ns = namespace(data)
    ns.update({"SCRIPT": script, "MGU": mgu, "JOBS": jobs, "OUT": out,
               "PYTAG": "Python %d.%d.%d" % sys.version_info[:3]})
    with open(os.path.join(HERE, "driver.py"), "r") as f:
        exec(compile(f.read(), os.path.join(HERE, "driver.py"), "exec"), ns)
    return ns


def parse_runs(path):
    """result file -> list of dicts (one per RUN block); 'MAP' holds the ASCII picture if present"""
    runs = []
    cur = None
    in_map = False
    with open(path, "r") as f:
        for line in f.read().split("\n"):
            if line.startswith("RUN "):
                cur = {"MAP": [], "EXCEPTION": None}
                for kv in line[4:].split(" "):
                    k, v = kv.split("=")
                    cur["job." + k] = v
            elif cur is None:
                continue
            elif line == "MAP":
                in_map = True
            elif line == "ENDMAP":
                in_map = False
            elif in_map:
                cur["MAP"].append(line)
            elif line.startswith("EXCEPTION"):
                cur["EXCEPTION"] = line
            elif line == "END":
                runs.append(cur)
                cur = None
            elif "=" in line:
                k, v = line.split("=", 1)
                cur[k] = v
            elif cur.get("EXCEPTION"):
                cur["EXCEPTION"] += "\n" + line
    return runs
