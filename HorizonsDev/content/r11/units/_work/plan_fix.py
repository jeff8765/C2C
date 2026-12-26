# -*- coding: utf-8 -*-
"""One-off edit of plan_rows.py after the duplicate-subject search (dupcheck.txt): drop / replace rows."""
import io, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, 'plan_rows.py')
s = io.open(p, encoding='utf-8').read()
DROP = ['AUTONOMOUS_SENTRY_GUNS', 'ORION_BATTLESHIP', 'CAMEL_CORPS', 'CUSTOMS_CUTTER', 'MEDEVAC_SHUTTLE']
for d in DROP:
    s, n = re.subn(r"\('U[A-Z]', '%s',.*?\),\n" % d, '', s, flags=re.S)
    assert n == 1, d
old_k = re.search(r"\('UE', 'KINETIC_BOMBARDMENT_TEAM',.*?\),\n", s, re.S).group(0)
new_k = ("('UE', 'FREE_ELECTRON_LASER_BATTERY', 'Free-Electron Laser Battery', 'siege', 'TECH_HZ_INTERPLANETARY_POWER_BEAMING', "
         "'UNIT_LEVITATION_ARTILLERY', 240, 9000, 'UNIT_HZ_COILGUN_BATTERY', '-', 'E', 'UNIT_LEVITATION_ARTILLERY',\n"
         " 'Stellar siege step (siege ends at x133); megawatt-class free-electron lasers, tunable beams from an electron "
         "accelerator (Madey 1971, US Navy FEL programme 2009-2016); column 152 has no unit. Kinetic rods from orbit are "
         "already the Siege Monitor (Project Thor)'),\n")
s = s.replace(old_k, new_k)
s = s.replace("'UNIT_HZ_COILGUN_BATTERY', 190, 5600, 'UNIT_WALKER_ARTILLERY UNIT_LEVITATION_ARTILLERY', 'UNIT_HZ_KINETIC_BOMBARDMENT_TEAM'",
              "'UNIT_HZ_COILGUN_BATTERY', 190, 5600, 'UNIT_WALKER_ARTILLERY UNIT_LEVITATION_ARTILLERY', 'UNIT_HZ_FREE_ELECTRON_LASER_BATTERY'")
s = s.replace("'COILGUN_BATTERY', 'Coilgun Battery', 'siege', 'TECH_HYPERMAGNETICS', 'UNIT_LEVITATION_ARTILLERY', 190, 5600, 'UNIT_WALKER_ARTILLERY UNIT_LEVITATION_ARTILLERY', 'UNIT_HZ_KINETIC_BOMBARDMENT_TEAM'",
              "'COILGUN_BATTERY', 'Coilgun Battery', 'siege', 'TECH_HYPERMAGNETICS', 'UNIT_LEVITATION_ARTILLERY', 190, 5600, 'UNIT_WALKER_ARTILLERY UNIT_LEVITATION_ARTILLERY', 'UNIT_HZ_FREE_ELECTRON_LASER_BATTERY'")
old_c = re.search(r"\('UD', 'COUNTER_TERRORIST_TEAM',.*?\),\n", s, re.S).group(0)
new_c = ("('UD', 'COMBAT_CONTROLLERS', 'Combat Controllers', 'skirmisher / special forces', 'TECH_HZ_SATELLITE_NAVIGATION', "
         "'UNIT_SPECIAL_FORCES', 95, 2100, 'UNIT_SPECIAL_FORCES', 'UNIT_SPECIAL_INFANTRY', 'E', 'UNIT_SPECIAL_FORCES',\n"
         " 'special forces Special Forces x96 -> Special Infantry x124 (28 columns); ground teams that guide air strikes with "
         "laser designators and satellite positions (USAF combat control teams from 1953; northern Afghanistan, autumn 2001)'),\n")
s = s.replace(old_c, new_c)
s = s.replace("'EXPEDITIONARY_MARINES', 'Expeditionary Marines', 'marine infantry', 'TECH_HZ_SATELLITE_NAVIGATION'",
              "'EXPEDITIONARY_MARINES', 'Expeditionary Marines', 'marine infantry', 'TECH_COMMUNICATION_NETWORKS'")
pol = ("('UD', 'POLICE_AIR_SUPPORT_UNIT', 'Police Air Support Unit', 'law enforcement', 'TECH_HZ_E_GOVERNMENT', "
       "'UNIT_POLICE_HELICOPTER', 70, 2000, 'UNIT_POLICE_HELICOPTER', 'UNIT_POLICE_MECH', 'E', 'UNIT_POLICE_HELICOPTER',\n"
       " 'law line Police Helicopter x94 -> Police Mech x120 (26 columns); police aviation units flying helicopters with "
       "thermal cameras and, from the 2010s, drones, under one control room'),\n")
s = s.replace("# ---------------------------------------------------------------- UE:", pol + "# ---------------------------------------------------------------- UE:")
s = s.replace("CRUISE_MISSILE', 'Cruise Missile', 'air missile', 'TECH_HZ_SATELLITE_NAVIGATION'", "CRUISE_MISSILE', 'Cruise Missile', 'air missile', 'TECH_HZ_SATELLITE_NAVIGATION'")
s = s.replace("hypersonic glide vehicles (Silbervogel concept 1944, HTV-2 tests 2010-2011)", "hypersonic glide vehicles on rocket boosters (HTV-2 tests 2010-2011, in service from 2019)")
s = s.replace("aircraft that fly to orbit and back, X-20 Dyna-Soar (1957-63), the National Aerospace Plane (1986-93)",
              "single-stage-to-orbit spaceplanes with air-breathing engines, the National Aerospace Plane X-30 (1986-93), Skylon and SABRE (from 1989)")
s = s.replace("hypersonic unmanned reconnaissance (X-43A Mach 9.6 in 2004, SR-72 proposal 2013)", "hypersonic unmanned reconnaissance, the SR-72 proposal (2013)")
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
