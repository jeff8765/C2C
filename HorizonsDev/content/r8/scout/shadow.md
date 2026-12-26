# Scout page - `shadow`, the Shadow: intelligence, policing and security (finale: the Great Filters)

Scout: `r8-scout-state`, 2026-11-14. Rows: `scout\candidates_r8-scout-state.tsv` (domain `shadow`, 10 rows).
Sources and helper scripts as on `seal.md` (live tech XML, round-7 plans, all GameText, all content files;
`content\r8\research\r8-scout-state\`). `xNN` = live column.

## 1. What exists

**C2C has NO espionage / intelligence tech.** "Espionage" is also unusable as a display name (it is the engine's
fourth commerce type, `TXT_KEY` in GameText). Spy content hangs on unrelated techs: Spy unit (Writing), Spy Hideout
(Monarchy), Assassin's Den (Code of Laws), Spymaster's Office (Parliaments), Spy Training Facility and Intelligencer
unit (Political Philosophy), Agent unit (Photography), Special Agent (Electronics), Intelligence Agency (Encryption
Machines), Security Bureau (Psychology), Homeland Security Agency (Fascism), Signals Intelligence Receivers (War
Simulations + Cyberwarfare), Nanite Spy (Smart Dust).

| era | techs of the domain (column) |
|---|---|
| Prehistoric | Deception (x3), Tracking (x8), Theft (x9), Signaling [r7] (x11) |
| Classical | Cryptography (x35; pedia: classical pen-and-paper ciphers), Law Enforcement (x36; Town Patrol, Patrols) |
| Medieval | Executions (x45), Torture (x50), Warrants and Decrees (x51; Guard unit, Guardhouse) |
| Industrial | Deputization (x67; frontier sheriffs), Criminology (x73; Police Station, Detective Agency, Scotland Yard, Alcatraz) |
| Atomic | Propaganda (x78), Encryption Machines (x79), Decryption Machines, Guerrilla Warfare (x80), Radar (x84), Satellites (x88), Public-Key Cryptography [r7] (x91) |
| Information | Forensics, Stealth (x95), Cyberwarfare (x98; Hacker, National Cybersecurity Center, Great Firewall), War Simulations (x99) |
| Nanotech | Biometric Warfare, Thought Scanning, Invisibility (x111), Mass Surveillance (x112; PreCrime Unit, civic Predictive Policing), Media Hivemind (x114), Cloaking (x121) |
| Transhuman | Smart Dust (x125), Molecular Scanning (x132) |

Searched: espionage, spy, intelligence, informer, agent, scout, secret, cipher, code, decipher, crypt, frequency,
police, constable, watch, patrol, guard, sheriff, detective, forensic, signal, intercept, listening, reconnaissance,
imagery, surveillance, tracking, debris, privacy, quantum.

## 2. Candidates in historical order

1. **Spycraft** (Classical, A) - Monarchy -> Law Enforcement; Diplomacy. Kadesh 1274 BC, Sun Tzu ch. 13, the
   Arthashastra's agents; envoys were spies and informers the first police.
2. **Watch and Ward** (Medieval, C) - Feudalism -> Warrants and Decrees. Paris royal watch 1254, Statute of
   Winchester 1285; the constable served the warrants. Thin distinctness from Law Enforcement.
3. **Cryptanalysis** (Medieval, A) - Algebra (+ Cryptography) -> Political Philosophy. Al-Kindi's frequency
   analysis (9th c.), Simonetta's rules (Milan 1474), Venice's cipher secretaries; statecraft read princes' letters.
4. **Modern Policing** (Industrial, A) - Industrial Lifestyle -> Criminology. Paris 1667, Thames River Police 1798,
   Metropolitan Police 1829; criminology was built on police records and laboratories (Bertillon 1882).
5. **Secret Services** (Industrial, B) - Foreign Policy -> Guerrilla Warfare. Evidenzbureau 1850, Deuxieme Bureau
   1871, Okhrana 1881, Secret Service Bureau 1909; SOE and OSS armed the resistance.
6. **Signals Intelligence** (Atomic, A) - Radio -> Decryption Machines. Room 40, the Zimmermann telegram, the
   Polish break of Enigma; intercept volume forced machine code-breaking.
7. **Strategic Reconnaissance** (Atomic, B) - Advanced Aviation -> Satellites. U-2 (1956), SR-71; WS-117L and
   CORONA (first film from orbit 1960) drove the early US satellite effort.
8. **Space Domain Awareness** (Information, A) - Satellite Navigation -> Commercial Spaceflight. Tracking all orbital
   objects (Space Track 1957, Iridium-Kosmos 2009); conjunction warnings for commercial traffic; Kessler risk.
9. **Privacy-Preserving Computation** (Information, B) - Cloud Computing -> Computational Sociology. MPC (1982),
   zero-knowledge (1985), differential privacy (2006; 2020 US census), homomorphic encryption (2009).
10. **Post-Quantum Cryptography** (Nanotech, B) - Advanced Computers (+ Public-Key Cryptography) -> Quantum
    Computing. NIST standards August 2024; secrets must move before large quantum computers exist.

## 3. The thread I would pick (8)

**Spycraft - Cryptanalysis - Modern Policing - Secret Services - Signals Intelligence - Strategic Reconnaissance -
Space Domain Awareness - Post-Quantum Cryptography.**
Why: two strands that twine - the watchers (spies, police, secret services, reconnaissance, orbital watch) and the
code war (code-breaking, SIGINT, quantum-safe ciphers) - from the Classical era to Nanotech. It finally gives the
mod's many spy buildings and units a tech home of their own (Spy Hideout, Intelligence Agency, Scotland Yard, Police
Station, Signals Intelligence Receivers can be re-homed). Watch and Ward and Privacy-Preserving Computation are the
spares (the latter is a good companion of Seal's Census line: differential privacy protects census data).

## 4. Into the Great Filters

Two filter crises fit this thread naturally:
- **The debris cascade** (Kessler syndrome: collisions breed debris until low orbit is unusable) - Space Domain
  Awareness is the watch that lets a civilisation avoid or survive it.
- **The cryptographic break / total surveillance lock-in** (a stable surveillance state is one of the existential
  risks named in the literature - Ord 2020, Bostrom 2019 "The Vulnerable World Hypothesis"): Post-Quantum
  Cryptography and Privacy-Preserving Computation are the defences.
The thread's last tech (Post-Quantum Cryptography) is Nanotech; if the finale needs a Transhuman or Stellar entry, the
natural target to add is an existing late tech such as Molecular Scanning (which carries Cislunar Omnisurveillance
and Deep Space Security System) rather than a new invented one.

## 5. Doubts

- **The one that matters: Modern Policing hangs from the Industrial Lifestyle gateway** (round 7 hung 12 techs from
  gateways, but the historical start, Paris 1667 and London 1829, lies in late Renaissance columns). If the weave
  prefers a real tech, Social Contract (x59) or Representative Democracy (x65) are the alternatives, with a longer arrow
  to Criminology.
- Post-Quantum Cryptography is real now (2024) but sits in Nanotech because Quantum Computing does; the pedia must say
  so plainly.
- Watch and Ward is close to Law Enforcement - keep only if the thread needs a Medieval stone.
- Strategic Reconnaissance -> Satellites: Satellites' existing prerequisites are Advanced Rocketry and Solar Power;
  the reconnaissance origin of satellites is a US story (the Soviet Zenit programme is the parallel).
- The Hittite-spies-at-Kadesh episode comes from Ramesses II's own account (the two Shasu "deserters").
