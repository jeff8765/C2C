// How long does each way of packing a save body take, with the game's own zlib1.dll doing the exe's part (level 6)?
// Build as x86.  Usage: lz_eval.exe <zlib1.dll> <raw save body>
#define NOMINMAX
#include <windows.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <algorithm>

#include "hzlz.inc"

typedef int (__cdecl *Compress2Fn)(unsigned char*, unsigned long*, const unsigned char*, unsigned long, int);

static double now()
{
	LARGE_INTEGER f, t;
	QueryPerformanceFrequency(&f);
	QueryPerformanceCounter(&t);
	return (double)t.QuadPart / f.QuadPart;
}

int main(int argc, char** argv)
{
	HMODULE h = LoadLibraryA(argv[1]);
	if (!h) { printf("cannot load zlib\n"); return 2; }
	Compress2Fn compress2 = (Compress2Fn)GetProcAddress(h, "compress2");
	FILE* f = fopen(argv[2], "rb");
	fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
	std::vector<uint8_t> body(n);
	fread(&body[0], 1, n, f); fclose(f);
	const size_t BLOCK = 1 << 20;
	std::vector<uint8_t> out(n + n / 100 + 4096), out2(n + n / 100 + 4096), back(BLOCK + 16);

	for (int round = 0; round < 2; round++)
	{
		// status quo: the exe deflates the raw body at level 6 (one stream; here in 1 MB pieces, close enough)
		double t0 = now();
		size_t total = 0;
		for (long at = 0; at < n; at += BLOCK)
		{
			unsigned long len = (unsigned long)(out.size());
			compress2(&out[0], &len, &body[at], (unsigned long)std::min<long>(BLOCK, n - at), 6);
			total += len;
		}
		double t1 = now();
		printf("raw -> zlib 6 (what the exe does today): %.3f s, %u bytes\n", t1 - t0, (unsigned)total);

		// A: zlib level 1 in the DLL, then the exe's level 6 over the result
		t0 = now();
		total = 0;
		for (long at = 0; at < n; at += BLOCK)
		{
			unsigned long len = (unsigned long)(out.size() - total);
			compress2(&out[total], &len, &body[at], (unsigned long)std::min<long>(BLOCK, n - at), 1);
			total += len;
		}
		t1 = now();
		unsigned long len2 = (unsigned long)out2.size();
		compress2(&out2[0], &len2, &out[0], (unsigned long)total, 6);
		double t2 = now();
		printf("A zlib 1: %.3f s -> %u bytes; exe's zlib 6 over it: %.3f s -> %u bytes; together %.3f s\n", t1 - t0, (unsigned)total, t2 - t1, (unsigned)len2, t2 - t0);

		// B: the LZ packer in the DLL, then the exe's level 6 over the result
		t0 = now();
		total = 0;
		std::vector<size_t> sizes;
		for (long at = 0; at < n; at += BLOCK)
		{
			size_t len = hzLzPack(&body[at], (size_t)std::min<long>(BLOCK, n - at), &out[total]);
			sizes.push_back(len);
			total += len;
		}
		t1 = now();
		len2 = (unsigned long)out2.size();
		compress2(&out2[0], &len2, &out[0], (unsigned long)total, 6);
		t2 = now();
		printf("B LZ    : %.3f s -> %u bytes; exe's zlib 6 over it: %.3f s -> %u bytes; together %.3f s\n", t1 - t0, (unsigned)total, t2 - t1, (unsigned)len2, t2 - t0);
		// C: LZ, then zlib level 1 over each LZ block (both in the DLL), then the exe's level 6
		{
			double c0 = now();
			size_t totalC = 0;
			std::vector<uint8_t> lz(BLOCK + BLOCK / 200 + 64), outC(n + n / 100 + 4096);
			for (long at = 0; at < n; at += BLOCK)
			{
				size_t len = hzLzPack(&body[at], (size_t)std::min<long>(BLOCK, n - at), &lz[0]);
				unsigned long zl = (unsigned long)(outC.size() - totalC);
				compress2(&outC[totalC], &zl, &lz[0], (unsigned long)len, 1);
				totalC += zl;
			}
			double c1 = now();
			unsigned long len3 = (unsigned long)out2.size();
			compress2(&out2[0], &len3, &outC[0], (unsigned long)totalC, 6);
			double c2 = now();
			printf("C LZ + zlib 1: %.3f s -> %u bytes; exe's zlib 6 over it: %.3f s -> %u bytes; together %.3f s\n", c1 - c0, (unsigned)totalC, c2 - c1, (unsigned)len3, c2 - c0);
		}
		// unpack check
		double t3 = now();
		size_t pos = 0;
		size_t k = 0;
		for (long at = 0; at < n; at += BLOCK, k++)
		{
			size_t raw = (size_t)std::min<long>(BLOCK, n - at);
			if (!hzLzUnpack(&out[pos], sizes[k], &back[0], raw) || memcmp(&back[0], &body[at], raw) != 0)
			{
				printf("FAIL: LZ block %u does not come back\n", (unsigned)k);
				return 1;
			}
			pos += sizes[k];
		}
		printf("  LZ unpack + compare ok, %.3f s\n", now() - t3);
	}
	// torture: random and edge inputs
	uint32_t seed = 99;
	for (int test = 0; test < 3000; test++)
	{
		seed = seed * 1664525u + 1013904223u;
		size_t len = (seed >> 8) % (test < 100 ? 40 : 70000);
		std::vector<uint8_t> a(len + 1), p(len + len / 200 + 64), b(len + 1);
		int mode = test % 4;
		for (size_t i = 0; i < len; i++)
		{
			seed = seed * 1664525u + 1013904223u;
			a[i] = mode == 0 ? (uint8_t)(seed >> 24) : mode == 1 ? (uint8_t)((seed >> 24) % 3) : mode == 2 ? 0 : (uint8_t)((i / 7) % 11);
		}
		size_t pl = hzLzPack(&a[0], len, &p[0]);
		if (pl > len + len / 255 + 16) { printf("FAIL: packed size over the bound (len %u -> %u)\n", (unsigned)len, (unsigned)pl); return 1; }
		if (!hzLzUnpack(&p[0], pl, &b[0], len) || (len && memcmp(&a[0], &b[0], len) != 0)) { printf("FAIL: torture test %d (len %u, mode %d)\n", test, (unsigned)len, mode); return 1; }
		// damaged input must be refused or at least not crash
		if (pl > 4)
		{
			p[(seed >> 8) % pl] ^= 0x55;
			hzLzUnpack(&p[0], pl, &b[0], len);
			hzLzUnpack(&p[0], pl - 1, &b[0], len);
		}
	}
	printf("torture ok\n");
	return 0;
}
