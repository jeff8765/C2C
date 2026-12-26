# -*- coding: utf-8 -*-
"""ownpid.py - the bench's OWN game pid, READ-ONLY (r11-bench, 2026-11-29).

bench.running() / own_game() WRITE state.json when they claim a new game process; called from the watchers beside a
run (memwatch11, bgguard) that raced with bench.py's own read of state.json and killed the driver of run r11b3_sy
(JSONDecodeError, 21:24:43).  This module only reads state.json (retrying a half-written file) and applies the same
rule as bench.own_game(): the recorded pid while its creation time matches, else - while a run is open - a
Civ4BeyondSword.exe created after the launch time.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
import bench  # noqa: E402  (proc_ctime, all_games: read-only helpers)


def _state():
    for _ in range(5):
        try:
            return json.load(open(os.path.join(BENCH, 'state.json')))
        except (ValueError, OSError):
            time.sleep(0.2)
    return {}


def own_pid():
    st = _state()
    pid, ct = st.get('game_pid'), st.get('game_ctime')
    if pid and ct and bench.proc_ctime(pid) == ct:
        return pid
    if not st.get('dirty') or not st.get('launch_ft'):
        return None
    for p in bench.all_games():
        c = bench.proc_ctime(p)
        if c is not None and c >= st['launch_ft']:
            return p
    return None
