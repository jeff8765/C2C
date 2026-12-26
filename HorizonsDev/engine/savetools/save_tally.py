"""Byte tally of a C2C save by element name and by object class (uses c2csave.py).  Read only.

    python -I save_tally.py <save or .raw> [top]
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2csave  # noqa: E402


def main(path, top=40):
    raw = c2csave.raw_body(path)
    p = c2csave.Parser(raw, c2csave.shell_names(path))
    by_name = collections.Counter()
    n_name = collections.Counter()
    by_class = collections.Counter()
    n_class = collections.Counter()
    stack = []
    elems = 0
    last_prev = None
    for ev in p.events():
        if ev[0] == 'start':
            stack.append(ev[1])
            n_class[ev[1]] += 1
        elif ev[0] == 'end':
            if stack:
                stack.pop()
        else:
            _, name, t, pos, size, _ = ev
            elems += 1
            by_name[name] += size
            n_name[name] += 1
            by_class[stack[-1] if stack else '(none)'] += size
    total = len(raw)
    print('raw %d bytes (%.1f MB); untagged head %d; unparsed %d; elements %d; names %d' % (
        total, total / 1048576.0, p.head, p.unparsed, elems, len(p.names)))
    for pos, ident, nm in p.first_bad[:8]:
        print('  unparsed at %d: id %d %s  bytes %s' % (pos, ident, nm, raw[pos:pos + 40].hex()))
    print('%-34s %9s %14s %7s' % ('class', 'objects', 'elem bytes', '%'))
    for name, b in by_class.most_common(14):
        print('%-34s %9d %14d %6.1f%%' % (name[:34], n_class[name], b, 100.0 * b / total))
    print('%-62s %10s %13s %6s' % ('element', 'count', 'bytes', '%'))
    for name, b in by_name.most_common(top):
        print('%-62s %10d %13d %5.1f%%' % (name[:62], n_name[name], b, 100.0 * b / total))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 40)
