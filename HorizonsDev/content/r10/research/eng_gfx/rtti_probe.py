"""List MSVC RTTI class names (".?AV...@@") and source-file / assert strings that mention plots or
improvements in a DLL read as DATA, for two DLLs, and print what only the first has.

Usage: python -I rtti_probe.py <modmod dll> <our dll>
"""
import sys, re


def names(path):
    d = open(path, 'rb').read()
    rtti = set(m.group().decode('latin-1') for m in re.finditer(rb'\.\?A[VU][A-Za-z0-9_@?$]{3,120}', d))
    other = set(m.group().decode('latin-1') for m in re.finditer(rb'[\x20-\x7e]{8,}', d)
                 if re.search(rb'(?i)(plot|improvement|proxy|builder)', m.group()))
    return rtti, other


def main():
    rm, om = names(sys.argv[1])
    ro, oo = names(sys.argv[2])
    print('RTTI only in modmod:')
    for n in sorted(rm - ro):
        print('  ', n)
    print('\nplot / improvement strings only in modmod:')
    for n in sorted(om - oo):
        print('  ', n[:220])


if __name__ == '__main__':
    main()
