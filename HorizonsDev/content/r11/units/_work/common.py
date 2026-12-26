# -*- coding: utf-8 -*-
"""Shared helpers for the round-11 units plan (read-only)."""
import os, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
D = pickle.load(open(os.path.join(HERE, 'live_units.pkl'), 'rb'))
U, T, ART = D['units'], D['techs'], D['arts']


def num(v, d=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        try:
            return float(v)
        except (TypeError, ValueError):
            return d


def L(r, k):
    v = r.get(k) or []
    return v if isinstance(v, list) else v.split()


def is_unique(r):
    req = L(r, 'PrereqAndBuildings') + L(r, 'PrereqOrBuildings') + L(r, 'PrereqBonuses') + [r.get('BonusType') or '']
    if any(x.startswith(('BUILDING_CULTURE_', 'BONUS_CULTURE_', 'BUILDING_C_AC_', 'BUILDING_C_L_')) for x in req):
        return True
    if r.get('EnabledCivilizationTypes'):
        return True
    if r['_origin'] == 'Cultures':
        return True
    b = r.get('BonusType') or ''
    return False


CULT_BONUS = None


def culture_bonus(r):
    """culture-gated by a bonus of class CULTURE (Cultures module bonuses are BONUS_<PEOPLE>)."""
    return r['_origin'] == 'Cultures'


def generic(r):
    c = r.get('Combat') or ''
    if r['_status'] != 'ok':
        return False
    if num(r.get('iCost'), -1) <= 0:
        return False
    if c in ('UNITCOMBAT_HERO',) or 'ANIMAL' in c or c == 'UNITCOMBAT_SUBDUED':
        return False
    if is_unique(r):
        return False
    return True


def col(t):
    if t in U:
        return U[t]['_col']
    return None


def strength(r):
    a = num(r.get('iAirCombat'))
    return num(r.get('iCombat')) if not a else a
