# -*- coding: utf-8 -*-
"""
Raw-text index of <BuildingInfo> entries so XML can be quoted VERBATIM (lxml drops comments / re-serialises).
Commented-out entries are skipped by tracking <!-- --> state.
"""
import re
import io

_TOK = re.compile(r'<!--|-->|<BuildingInfo\b[^>]*>|</BuildingInfo>')
_TYPE = re.compile(r'<Type>\s*([^<\s]+)\s*</Type>')
_COMMENT = re.compile(r'<!--.*?-->', re.S)


def read_text(path):
    with io.open(path, 'rb') as f:
        raw = f.read()
    m = re.match(br'<\?xml[^>]*encoding=["\']([^"\']+)["\']', raw)
    enc = m.group(1).decode('ascii') if m else 'utf-8'
    try:
        return raw.decode(enc)
    except UnicodeDecodeError:
        return raw.decode('latin-1')


def index_file(path):
    """Returns list of dicts: type, start, end (char offsets), line1, line2 (1-based), text (verbatim)."""
    text = read_text(path)
    out = []
    in_comment = False
    start = None
    for mt in _TOK.finditer(text):
        tok = mt.group(0)
        if in_comment:
            if tok == '-->':
                in_comment = False
            continue
        if tok == '<!--':
            in_comment = True
        elif tok.startswith('<BuildingInfo'):
            start = mt.start()
        elif tok == '</BuildingInfo>':
            if start is None:
                continue
            end = mt.end()
            # extend start back to the beginning of its line (keep indentation) if only whitespace precedes it
            ls = text.rfind('\n', 0, start) + 1
            if text[ls:start].strip() == '':
                s2 = ls
            else:
                s2 = start
            body = text[s2:end]
            nocomment = _COMMENT.sub('', body)
            tm = _TYPE.search(nocomment)
            out.append({
                'type': tm.group(1) if tm else None,
                'start': s2, 'end': end,
                'line1': text.count('\n', 0, start) + 1,
                'line2': text.count('\n', 0, end) + 1,
                'text': body,
            })
            start = None
    return out


_cache = {}
_by_type = {}


def entries(path):
    if path not in _cache:
        _cache[path] = index_file(path)
        d = {}
        for e in _cache[path]:
            d.setdefault(e['type'], e)      # first occurrence
        _by_type[path] = d
    return _cache[path]


def find_entry(path, type_):
    entries(path)
    return _by_type[path].get(type_)


def sub_block(entry_text, tag):
    """Verbatim <tag>...</tag> block (first, top-most occurrence) from an entry's raw text, with its indentation."""
    m = re.search(r'[ \t]*<%s>.*?</%s>' % (tag, tag), entry_text, re.S)
    return m.group(0) if m else None
