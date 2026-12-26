# -*- coding: ascii -*-
"""Read-only lookup helper for batch CA (not part of the output).

    python look_ca.py b TYPE [TYPE ...]     print the live BuildingInfo entries (comments blanked)
    python look_ca.py t KEY [KEY ...]       print live GameText entries (English) for text keys
    python look_ca.py g REGEX               grep building Types whose entry text matches REGEX (first 60)
"""
import io, os, re, sys, glob

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def files(pat):
    out = []
    for root, dirs, fs in os.walk(os.path.join(MOD, 'Assets')):
        for f in fs:
            if re.search(pat, f, re.I):
                out.append(os.path.join(root, f))
    return out


def entries(tag, pat):
    for f in files(pat):
        try:
            s = blank(io.open(f, encoding='utf-8', errors='replace').read())
        except Exception:
            continue
        for m in re.finditer(r'<%s>(.*?)</%s>' % (tag, tag), s, flags=re.S):
            body = m.group(1)
            t = re.search(r'<Type>\s*([^<\s]+)\s*</Type>', body)
            if t:
                yield t.group(1), body, f


def main():
    mode = sys.argv[1]
    if mode == 'b':
        want = set(sys.argv[2:])
        for t, body, f in entries('BuildingInfo', r'BuildingInfos\.xml$'):
            if t in want:
                print('=== %s  (%s)' % (t, os.path.relpath(f, MOD)))
                print(re.sub(r'\n\s*\n', '\n', body))
    elif mode == 'g':
        rx = re.compile(sys.argv[2], re.I)
        n = 0
        for t, body, f in entries('BuildingInfo', r'BuildingInfos\.xml$'):
            if rx.search(body):
                print(t, os.path.basename(f))
                n += 1
                if n >= 60:
                    break
    elif mode == 't':
        want = set(sys.argv[2:])
        for f in files(r'GameText.*\.xml$|CIV4GameText.*\.xml$'):
            try:
                s = blank(io.open(f, encoding='utf-8', errors='replace').read())
            except Exception:
                continue
            for m in re.finditer(r'<TEXT>(.*?)</TEXT>', s, flags=re.S):
                k = re.search(r'<Tag>\s*([^<\s]+)\s*</Tag>', m.group(1))
                if k and k.group(1) in want:
                    e = re.search(r'<English>(.*?)</English>', m.group(1), flags=re.S)
                    print('=== %s (%s)\n%s' % (k.group(1), os.path.basename(f), e.group(1).strip() if e else m.group(1)[:600]))


if __name__ == '__main__':
    main()
