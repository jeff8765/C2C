import io
p = 'content/assignments.tsv'
s = open(p, encoding='utf-8').read()
a = "HN\tWW\tBUILDING_HZ_ITER\tITER\tTECH_CONTROLLED_PLASMA\tcutaway of a giant tokamak torus with glowing violet plasma ring"
b = "HN\tWW\tBUILDING_HZ_NATIONAL_IGNITION_FACILITY\tNational Ignition Facility\tTECH_CONTROLLED_PLASMA\tspherical target chamber studded with ports, many laser beams converging on a tiny glowing fuel capsule at its centre"
assert a in s; s = s.replace(a, b)
a = "HT\tWW\tBUILDING_HZ_APOLLO_PROGRAM\tApollo Program\tTECH_LUNAR_EXPLORATION\tSaturn V on the pad with red gantry at dawn, Moon in the sky"
b = "HT\tWW\tBUILDING_HZ_VEHICLE_ASSEMBLY_BUILDING\tVehicle Assembly Building\tTECH_LUNAR_EXPLORATION\tcolossal box-shaped assembly hall with tall doors, a Moon rocket on its crawler rolling out toward the launch pad at dawn, Moon in the sky"
assert a in s; s = s.replace(a, b)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
