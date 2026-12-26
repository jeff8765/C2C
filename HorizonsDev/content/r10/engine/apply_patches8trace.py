# -*- coding: ascii -*-
"""Round 10 diagnostic: random-draw trace (2026-11-17, agent r10-eng-core1, decision 30).  NEVER installed for play.

Every draw of the game's two synchronised generators (CvGame::m_sorenRand "S" and CvGame::m_mapRand "M"), including
direct callers of getSorenRand().get(...) / getMapRand().get(...), is appended to a text file, one line each:

    n <TAB> gen <TAB> range <TAB> result <TAB> seed_after <TAB> turn <TAB> player <TAB> caller_rva <TAB> label

  n           running number of traced draws (both generators together)
  gen         S = Soren (CvGame::getSorenRandNum and direct callers), M = map (CvGame::getMapRandNum and direct callers)
  range       the usNum passed to CvRandom::get; result = what it returned; seed_after = the generator state after it
  turn        CvGame::getGameTurn(); player = the first player whose isTurnActive() is true (-1 = none)
  caller_rva  return address of the CALLER of getSorenRandNum / getMapRandNum (or of CvRandom::get for direct
              callers) as an offset from the DLL's load address: look it up in the PDB (symaddr / dbghelp)
  label       the pszLog text, "-" if none

The async generator, the units' own generators and any other CvRandom are not traced: get() compares the generator's
address with the two generators of the ARMED game and does nothing else while not armed.  CvGame::reset disarms.  The file is written through a 64 KB static buffer, flushed whenever the game turn
changes, every 8192 lines, and at process exit.

SWITCH (version 2, after Trace 1: checked once per DLL load, at the first draw through CvGame::getSorenRandNum /
getMapRandNum after the game is final-initialised - never during start-up or the XML load):
  1. environment variable HZ_RNG_TRACE = output file path, else
  2. the file <folder of the loaded DLL>\\..\\HorizonsDev\\bench\\rng_trace_on.txt, whose FIRST LINE is the output file
     path (for the installed mod: <mod>\\Assets\\CvGameCoreDLL.dll -> <mod>\\HorizonsDev\\bench\\rng_trace_on.txt).
  Neither present: the hook only compares one static int per draw; nothing else happens.
The first line of the output names the DLL path and its load address.

Apply after the build's other scripts (it patches CvRandom.h / .cpp and the two CvGame wrappers only):
    python apply_patches8trace.py --src=<copy>\\Sources
"""
import io, os, sys

CHECK = '--check' in sys.argv
TAG = 'Horizons round 10 diagnostic (RNG trace)'

H_BEFORE = '''protected:

	unsigned long m_ulRandomSeed;
};
'''
H_AFTER = '''protected:

	unsigned long m_ulRandomSeed;

	// ''' + TAG + ''': see CvRandom.cpp
	void hzRngTrace(uint16_t usNum, uint16_t usResult, const char* pszLog, void* pCaller);
};

// ''' + TAG + ''': the caller of CvGame::getSorenRandNum / getMapRandNum, set by them before they draw
extern void* g_pHzRngCaller;
extern int g_iHzRngTrace;	// 0 not armed, 1 tracing, -1 switched off (no switch file)
extern CvRandom* g_pHzRngSoren;	// the armed game's two generators (NULL when not armed)
extern CvRandom* g_pHzRngMap;
class CvGame;
void hzRngTraceArm(CvGame* pGame);	// from CvGame's draw wrappers, only once the game is final-initialised
void hzRngTraceDisarm();			// from CvGame::reset: the game's state goes away
extern "C" void* _ReturnAddress(void);
#pragma intrinsic(_ReturnAddress)
'''

CPP_GET_BEFORE = '''	m_ulRandomSeed = ((RANDOM_A * m_ulRandomSeed) + RANDOM_C);

	uint16_t us = (uint16_t)((((m_ulRandomSeed >> RANDOM_SHIFT) & MAX_UNSIGNED_SHORT) * ((unsigned long)usNum)) / (MAX_UNSIGNED_SHORT + 1));

	return us;
}
'''
CPP_GET_AFTER = '''	m_ulRandomSeed = ((RANDOM_A * m_ulRandomSeed) + RANDOM_C);

	uint16_t us = (uint16_t)((((m_ulRandomSeed >> RANDOM_SHIFT) & MAX_UNSIGNED_SHORT) * ((unsigned long)usNum)) / (MAX_UNSIGNED_SHORT + 1));

	if (g_iHzRngTrace > 0 && (this == g_pHzRngSoren || this == g_pHzRngMap)) // ''' + TAG + '''
	{
		void* pCaller = g_pHzRngCaller != NULL ? g_pHzRngCaller : _ReturnAddress();
		g_pHzRngCaller = NULL;
		hzRngTrace(usNum, us, pszLog, pCaller);
	}
	return us;
}

// ---------------------------------------------------------------------------------------------------------------
// ''' + TAG + ''': HorizonsDev\\content\\r10\\engine\\apply_patches8trace.py
// ---------------------------------------------------------------------------------------------------------------
void* g_pHzRngCaller = NULL;
int g_iHzRngTrace = 0;
CvRandom* g_pHzRngSoren = NULL;
CvRandom* g_pHzRngMap = NULL;

namespace
{
	FILE* s_pHzRngTraceFile = NULL;
	CvGame* s_pHzRngGame = NULL;
	bool s_bHzRngAtExit = false;
	unsigned long s_ulHzRngTraceN = 0;
	int s_iHzRngTraceTurn = -99;
	unsigned long s_ulHzRngTraceBase = 0;
	char s_acHzRngTraceBuf[1 << 16];

	void hzRngTraceClose()
	{
		if (s_pHzRngTraceFile != NULL)
		{
			fprintf(s_pHzRngTraceFile, "# end, %lu draws traced\\n", s_ulHzRngTraceN);
			fflush(s_pHzRngTraceFile);
			fclose(s_pHzRngTraceFile);
			s_pHzRngTraceFile = NULL;
		}
		g_iHzRngTrace = -1;
		g_pHzRngSoren = NULL;
		g_pHzRngMap = NULL;
		s_pHzRngGame = NULL;
	}

	void hzStripLine(char* sz)
	{
		for (char* p = sz; *p; p++)
		{
			if (*p == '\\r' || *p == '\\n')
			{
				*p = 0;
				break;
			}
		}
	}

	// returns 1 when the trace file is open, else -1
	int hzRngTraceOpen()
	{
		char szOut[MAX_PATH];
		szOut[0] = 0;
		char szDll[MAX_PATH];
		szDll[0] = 0;
		MEMORY_BASIC_INFORMATION mbi;
		if (VirtualQuery((const void*)&hzRngTraceOpen, &mbi, sizeof(mbi)) != 0)
		{
			s_ulHzRngTraceBase = (unsigned long)mbi.AllocationBase;
			if (GetModuleFileNameA((HMODULE)mbi.AllocationBase, szDll, MAX_PATH) == 0)
			{
				szDll[0] = 0;
			}
		}
		const char* szEnv = getenv("HZ_RNG_TRACE");
		if (szEnv != NULL && szEnv[0] != 0)
		{
			strncpy(szOut, szEnv, MAX_PATH - 1);
			szOut[MAX_PATH - 1] = 0;
		}
		else if (szDll[0] != 0)
		{
			char szSwitch[MAX_PATH];
			strncpy(szSwitch, szDll, MAX_PATH - 1);
			szSwitch[MAX_PATH - 1] = 0;
			char* pSlash = strrchr(szSwitch, '\\\\');
			if (pSlash == NULL)
			{
				return -1;
			}
			*pSlash = 0;
			if (strlen(szSwitch) + 48 >= MAX_PATH)
			{
				return -1;
			}
			strcat(szSwitch, "\\\\..\\\\HorizonsDev\\\\bench\\\\rng_trace_on.txt");
			FILE* pSwitch = fopen(szSwitch, "r");
			if (pSwitch == NULL)
			{
				return -1;
			}
			if (fgets(szOut, MAX_PATH, pSwitch) == NULL)
			{
				szOut[0] = 0;
			}
			fclose(pSwitch);
			hzStripLine(szOut);
		}
		if (szOut[0] == 0)
		{
			return -1;
		}
		s_pHzRngTraceFile = fopen(szOut, "w");
		if (s_pHzRngTraceFile == NULL)
		{
			return -1;
		}
		setvbuf(s_pHzRngTraceFile, s_acHzRngTraceBuf, _IOFBF, sizeof(s_acHzRngTraceBuf));
		fprintf(s_pHzRngTraceFile, "# Horizons RNG trace; dll %s loaded at %08lx\\n", szDll, s_ulHzRngTraceBase);
		fprintf(s_pHzRngTraceFile, "# n\\tgen\\trange\\tresult\\tseed_after\\tturn\\tplayer\\tcaller_rva\\tlabel\\n");
		if (!s_bHzRngAtExit)
		{
			s_bHzRngAtExit = true;
			atexit(hzRngTraceClose);
		}
		return 1;
	}
}

// Called by CvGame::getSorenRandNum / getMapRandNum when nothing is armed yet and the game is final-initialised, so
// GC, the game, its generators and the player statics all exist.  The switch is looked for once per DLL load.
void hzRngTraceArm(CvGame* pGame)
{
	if (g_iHzRngTrace != 0 || pGame == NULL)
	{
		return;
	}
	if (s_pHzRngTraceFile == NULL && hzRngTraceOpen() < 0)
	{
		g_iHzRngTrace = -1;
		return;
	}
	s_pHzRngGame = pGame;
	g_pHzRngSoren = &pGame->getSorenRand();
	g_pHzRngMap = &pGame->getMapRand();
	fprintf(s_pHzRngTraceFile, "# armed at game turn %d (Soren seed %08lx, map seed %08lx)\\n", pGame->getGameTurn(),
		g_pHzRngSoren->getSeed(), g_pHzRngMap->getSeed());
	fflush(s_pHzRngTraceFile);
	g_iHzRngTrace = 1;
}

// CvGame::reset: the armed game is torn down (exit to the menu, a new game, a load).  The file stays open; the next
// final-initialised game arms again and appends.
void hzRngTraceDisarm()
{
	if (g_iHzRngTrace > 0 && s_pHzRngTraceFile != NULL)
	{
		fprintf(s_pHzRngTraceFile, "# disarmed after %lu draws (game reset)\\n", s_ulHzRngTraceN);
		fflush(s_pHzRngTraceFile);
		g_iHzRngTrace = 0;
	}
	g_pHzRngSoren = NULL;
	g_pHzRngMap = NULL;
	s_pHzRngGame = NULL;
}

void CvRandom::hzRngTrace(uint16_t usNum, uint16_t usResult, const char* pszLog, void* pCaller)
{
	// reached only while armed and only for the armed game's two generators (see get()): no GC, no file opening here
	if (s_pHzRngTraceFile == NULL || s_pHzRngGame == NULL)
	{
		return;
	}
	const char cGen = this == g_pHzRngSoren ? 'S' : 'M';
	const int iTurn = s_pHzRngGame->getGameTurn();
	if (iTurn != s_iHzRngTraceTurn)
	{
		fflush(s_pHzRngTraceFile);
		s_iHzRngTraceTurn = iTurn;
	}
	int iPlayer = -1;
	if (CvPlayerAI::areStaticsInitialized())
	{
		for (int iI = 0; iI < MAX_PLAYERS; iI++)
		{
			if (GET_PLAYER((PlayerTypes)iI).isTurnActive())
			{
				iPlayer = iI;
				break;
			}
		}
	}
	fprintf(s_pHzRngTraceFile, "%lu\\t%c\\t%u\\t%u\\t%08lx\\t%d\\t%d\\t%08lx\\t%s\\n", ++s_ulHzRngTraceN, cGen, (unsigned int)usNum,
		(unsigned int)usResult, m_ulRandomSeed, iTurn, iPlayer, (unsigned long)pCaller - s_ulHzRngTraceBase, pszLog != NULL ? pszLog : "-");
	if ((s_ulHzRngTraceN & 8191) == 0)
	{
		fflush(s_pHzRngTraceFile);
	}
}
'''

PATCHES = [
    ('T0 CvRandom.cpp: players for the trace', 'CvRandom.cpp',
     '''#include "CvGameAI.h"
#include "CvGlobals.h"
#include "CvRandom.h"
''', '''#include "CvGameAI.h"
#include "CvGlobals.h"
#include "CvPlayerAI.h" // ''' + TAG + '''
#include "CvRandom.h"
'''),
    ('T1 CvRandom.h: trace member and globals', 'CvRandom.h', H_BEFORE, H_AFTER),
    ('T2 CvRandom.cpp: the hook in get() and the trace writer', 'CvRandom.cpp', CPP_GET_BEFORE, CPP_GET_AFTER),
    ('T3 CvGame::getMapRandNum: name its caller', 'CvGame.cpp',
     '''int CvGame::getMapRandNum(int iNum, const char* pszLog)
{
	return m_mapRand.get(iNum, pszLog);
}''', '''int CvGame::getMapRandNum(int iNum, const char* pszLog)
{
	if (g_iHzRngTrace == 0 && isFinalInitialized()) hzRngTraceArm(this); // ''' + TAG + '''
	g_pHzRngCaller = _ReturnAddress(); // ''' + TAG + '''
	return m_mapRand.get(iNum, pszLog);
}'''),
    ('T4 CvGame::getSorenRandNum: name its caller', 'CvGame.cpp',
     '''	int Result = m_sorenRand.get(iNum, pszLog);

	while(iScale-- > 0)''', '''	if (g_iHzRngTrace == 0 && isFinalInitialized()) hzRngTraceArm(this); // ''' + TAG + '''
	g_pHzRngCaller = _ReturnAddress(); // ''' + TAG + '''
	int Result = m_sorenRand.get(iNum, pszLog);

	while(iScale-- > 0)'''),
    ('T5 CvGame::reset: disarm the trace before the game state goes', 'CvGame.cpp',
     '''void CvGame::reset(HandicapTypes eHandicap, bool bConstructorCall)
{
	PROFILE_EXTRA_FUNC();
''', '''void CvGame::reset(HandicapTypes eHandicap, bool bConstructorCall)
{
	PROFILE_EXTRA_FUNC();
	hzRngTraceDisarm(); // ''' + TAG + '''
'''),
    ('T6 CvGame::uninit: disarm as well (the destructor path)', 'CvGame.cpp',
     '''void CvGame::uninit()
{
	PROFILE_EXTRA_FUNC();
''', '''void CvGame::uninit()
{
	PROFILE_EXTRA_FUNC();
	hzRngTraceDisarm(); // ''' + TAG + '''
'''),
]


def run(patches, src, check):
    bad = 0
    texts = {}
    for name, path, before, after in patches:
        if path not in texts:
            raw = io.open(os.path.join(src, path), encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
        b, a = before.replace('\n', nl), after.replace('\n', nl)
        if a in t:
            print('applied already : %s (%s)' % (name, path))
            continue
        n = t.count(b)
        if n != 1:
            print('!!! NOT APPLICABLE: %s (%s): before-text found %d times' % (name, path, n))
            bad += 1
            continue
        if not check:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
        print('%s: %s (%s)' % ('applicable      ' if check else 'applied         ', name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not check:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(src, path), 'w', encoding='latin-1', newline='').write(t)


def main():
    src = None
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    if not src:
        raise SystemExit('--src=<copy>\\Sources is required (never the canonical tree)')
    run(PATCHES, src, CHECK)


if __name__ == '__main__':
    main()
