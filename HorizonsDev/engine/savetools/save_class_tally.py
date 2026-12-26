"""Byte tally per element name inside all objects of one class (direct elements only).  Read only.

    python -I save_class_tally.py <save> <class, e.g. CvPlot::write> [top]
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2csave  # noqa: E402
import save_rows  # noqa: E402


def main(path, cls, top=45):
    raw = c2csave.raw_body(path)
    names = save_rows.all_names(path, raw)
    objs = save_rows.objects(raw, cls)
    size = collections.Counter()
    count = collections.Counter()
    zero = collections.Counter()
    span = 0
    for start, end in objs:
        span += end - start
        for name, t, off, n in save_rows.elements(raw, start, end, names):
            size[name] += n + 4
            count[name] += 1
            if raw.count(b'\0', off, off + n) == n:
                zero[name] += 1
    direct = sum(size.values())
    print('%s: %d objects, %d bytes in all (%.0f per object), direct elements %d bytes, %d elements (%.0f per object)' % (
        cls, len(objs), span, span / max(1, len(objs)), direct, sum(count.values()), sum(count.values()) / max(1, len(objs))))
    print('%-48s %9s %12s %7s %8s' % ('element', 'count', 'bytes', 'share', 'all-zero'))
    for name, b in size.most_common(top):
        print('%-48s %9d %12d %6.1f%% %7.0f%%' % (name[:48], count[name], b, 100.0 * b / span, 100.0 * zero[name] / count[name]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 45)
