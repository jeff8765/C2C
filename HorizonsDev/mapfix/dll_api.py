# Is a Python-binding name present in the INSTALLED CvGameCoreDLL.dll as a stand-alone, NUL-delimited string?
# (boost.python .def("name", ...) stores the name as a C string literal; substrings of longer symbols do not count.)
import os, sys
from common import MOD
DATA = open(os.path.join(MOD, "Assets", "CvGameCoreDLL.dll"), "rb").read()
def has(name):
    b = name.encode("ascii")
    return DATA.count(b"\x00" + b + b"\x00")
if __name__ == "__main__":
    for n in sys.argv[1:]:
        print("%-34s %d" % (n, has(n)))
