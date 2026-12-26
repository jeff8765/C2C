# -*- coding: utf-8 -*-
"""show.py <regex> [...]  - print matching core triggers with their events and English text (compact)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    return [l.rstrip('\n') for l in open(os.path.join(HERE, name), encoding='utf-8')]


trig = load('core_triggers.txt')
ev = {}
for l in load('core_events.txt'):
    m = re.match(r'Type=(\w+)', l)
    ev[m.group(1)] = l
text = {}
for l in load('core_event_text.txt'):
    k, _, v = l.partition('\t')
    text[k] = v


def strip(l):
    l = re.sub(r' \| Button=[^|]*', '', l)
    return l


def keys(l):
    return re.findall(r'TXT_KEY_\w+', l)


def show_event(e, indent='    '):
    l = ev.get(e)
    if not l:
        print(indent + e + '  (NOT FOUND)')
        return
    print(indent + strip(l))
    for k in keys(l):
        print(indent + '    "%s" = %s' % (k, text.get(k, '(missing)')))
    for a in re.findall(r'EventChance=\{Event=(\w+) iEventChance=(\d+)\}', l):
        if a[0] != e and 'AdditionalEvents' in l:
            print(indent + '  -> follow-up %s%% :' % a[1])
            show_event(a[0], indent + '      ')


for pat in sys.argv[1:]:
    rx = re.compile(pat)
    for l in trig:
        m = re.match(r'Type=(\w+)', l)
        if not rx.search(m.group(1)):
            continue
        print('=' * 100)
        print(l)
        for k in keys(l):
            print('    "%s" = %s' % (k, text.get(k, '(missing)')))
        em = re.search(r'\| Events=\{([^}]*)\}', l)
        if em:
            for e in re.findall(r'Event=(\w+)', em.group(1)):
                show_event(e)
