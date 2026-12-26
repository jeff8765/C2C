# Swarm (late) - industry on a stellar scale (scout r8-scout-stellar, 2026-11-14)

Rows: `scout\candidates_r8-scout-stellar.tsv`, domain `swarm_late`. Columns below are suggestions (`x`); every
from / also / to was checked by `research\r8-scout-stellar\rows.py` against `tech_tree_r8.tsv` (from and also in an
earlier column, every `to` later, at least one column of room).

## What exists (enabled; x = column)

| tech | era | x | what it covers |
|---|---|---|---|
| Megastructure Engineering | TH | 125 | structures over 1,000 km |
| Orbital Megastructures | TH | 127 | orbital factories, laser-sail lasers, power stations |
| Photonic Satellites | TH | 129 | laser communication satellites (Energy Beam Network, Lightsail Film Works, Dyson-Harrop satellite) |
| Beamed Propulsion (r7) | TH | 130 | laser / microwave sails |
| Self-Replicating Machines (r7) | TH | 133 | von Neumann's constructor (Seed Factory) |
| Statites (r7) | ST | 137 | sails that hover on light (Statite Power Constellation, Polesitter Relay) |
| Atomic Scale Engineering | ST | 138 | atom-precise thin structures |
| Molecular Assembly | ST | 141 | Drexler's assemblers (Swarm Fabrication Commons, Mercurian Assembler Solar Fields) |
| Star Lifting | ST | 144 | "solar mining" (Star-Lift Volatiles Terminal) |
| Astroengineering | ST | 145 | Dyson sphere / swarm (Solar Dyson Sphere, Swarm Collector Station) |
| Artificial Stars | ST | 146 | (Solar Core Probe) |
| Stellar Computing | ST | 146 | Matrioshka brain (Swarm Computation Relay, Solar Matrioshka Brain, Computronium Titan, The Noosphere) |
| Stellar Engine | ST | 147 | moving stars (no Sol building) |
| Kardashev Ascension | ST | 149 | capstone; Dyson Swarm Coordinator wins VICTORY_DYSON_SWARM |

Also near: Orbital Solar Power (r7, Nanotech x115: Glaser's satellite, power beamed to the ground), Nanoelectronics
(x115: names reversible computing in one sentence), Thermal Negation (x130). Scouted by others: Mercury Disassembly
(matter, TH -> Planet Cracking), Molecular Machines (matter, Nanotech). Searched: swarm, dyson, beam, power, laser,
rectenna, gossamer, membrane, film, sail, reversib, landauer, thermodyn, heat, radiat, infrared, foundr, furnace,
husband, orchestr, traffic.

## Candidates in historical order

1. **Gossamer Structures** (TH, x131; Photonic Satellites -> Statites, Atomic Scale Engineering; A). Films and
   inflatables too thin to launch: Echo 1 (1960), Drexler's space-made sails (1979), IKAROS (2010). The swarm's material.
2. **Reversible Computing** (TH, x130; Terra Computer -> Stellar Computing; B). Landauer's limit (1961), Bennett (1973),
   Fredkin-Toffoli (1982), measured 2012. A star-sized computer is bounded by heat, so it must compute reversibly.
3. **Interplanetary Power Beaming** (ST, x138; Beamed Propulsion + Statites -> Star Lifting; A). Landis's laser power for a
   lunar base (1992), Lubin's phased arrays (2013-16), MAPLE (2023), SOLARIS (2022-). The swarm delivers energy, and
   star lifting runs on it.
4. **Swarm Orchestration** (ST, x140; Statites -> Astroengineering; A). Dyson's "loose collection" (1960) is a traffic
   problem; JPL swarm craft (2016), Starlink's automatic avoidance. No swarm without it.
5. **Solar Foundries** (ST, x142; Molecular Assembly + Statites + Mercury Disassembly (R8) -> Astroengineering; B).
   O'Neill's solar furnaces (1976), Odeillo (1970), Armstrong and Sandberg's Mercury plan (2013). The swarm is built in
   place, near the Sun.
6. **Waste-Heat Engineering** (ST, x143; Thermal Negation + Reversible Computing (R8) -> Stellar Computing; C). Dyson's
   infrared signature, the searches (Carrigan 2009, G-HAT 2014-15, Hephaistos 2024). Radiators for a Matrioshka brain.
7. **Stellar Husbandry** (ST, x145; Star Lifting -> Stellar Engine, Kardashev Ascension; A). Criswell's term (1985):
   lift mass off the Sun so it lives longer; Badescu-Cathcart (2000), Caplan's thruster (2019) runs on lifted mass.

## The thread I would pick (6)

Gossamer Structures -> Interplanetary Power Beaming -> Swarm Orchestration -> Solar Foundries -> Stellar Husbandry, plus
Reversible Computing as the computing branch into Stellar Computing. That gives material, energy delivery, control,
production and the stewardship of the star - the five things every serious swarm study (Dyson, Criswell,
Armstrong-Sandberg) needs. Waste-Heat Engineering is spare (it can be folded into Reversible Computing's text).

## Into the finale

The natural LAST technology is **Stellar Husbandry** (x145-146). It feeds Stellar Engine (x147), the capstone's OR
prerequisite, and I propose it as one of the two allowed AND prerequisites of Kardashev Ascension: a civilization that
takes its star's whole output must first take the star into its keeping. The Swarm finale stays the existing Dyson
Swarm victory; Stellar Husbandry can carry a "Solar Steward" wonder that counts toward it.

## Doubts

- Astroengineering would get three new prerequisites if all of Swarm Orchestration, Solar Foundries and the Concord's
  Stellar Commons are taken. Pick two, or move Solar Foundries' `to` onto Star Lifting.
- Reversible Computing is being prototyped today; it sits in Transhuman only because the tree's computing line runs
  late (Terra Computer x129). Era is defensible but not obvious.
- The Criswell star-lifting mechanism is quoted from secondary summaries (Finney and Jones 1985 not read in full); the
  pedia should say "energy collected from the Sun" and not name a specific heating method.
