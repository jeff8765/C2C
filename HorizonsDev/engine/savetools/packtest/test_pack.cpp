// Standalone test of HzPackStream (the code of apply_patches10pack.py) against the game's own zlib1.dll.
// Build as x86.  Usage: test_pack.exe <path to zlib1.dll> <raw save body>
#define NOMINMAX
#include <windows.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <algorithm>
#include <stdexcept>
#include <exception>

#include "FDataStreamBase.h"
#include "HzPackStream.h"
#include "impl.inc"

// the "real" stream of the test: a byte vector; only what HzPackStream uses on it is meaningful
class MemStream : public FDataStreamBase
{
public:
	std::vector<uint8_t> data;
	size_t pos;
	MemStream() : pos(0) {}
	void w(const void* p, size_t n) { const uint8_t* b = (const uint8_t*)p; data.insert(data.end(), b, b + n); }
	void r(void* p, size_t n) { if (pos + n > data.size()) { printf("FAIL: real stream read past end\n"); exit(2); } memcpy(p, &data[pos], n); pos += n; }
	static void no() { printf("FAIL: unexpected call on the real stream\n"); exit(2); }

	virtual void Rewind() { pos = 0; }
	virtual bool AtEnd() { return pos >= data.size(); }
	virtual void FastFwd() {}
	virtual uint32_t GetPosition() const { return (uint32_t)pos; }
	virtual void SetPosition(uint32_t p) { pos = p; }
	virtual void Truncate() {}
	virtual void Flush() {}
	virtual uint32_t GetEOF() const { return 0; }
	virtual uint32_t GetSizeLeft() const { return 0; }
	virtual void CopyToMem(void*) {}
	virtual uint32_t WriteString(const wchar_t*) { no(); return 0; }
	virtual uint32_t WriteString(const char*) { no(); return 0; }
	virtual uint32_t WriteString(const std::string&) { no(); return 0; }
	virtual uint32_t WriteString(const std::wstring&) { no(); return 0; }
	virtual uint32_t WriteString(int, std::string[]) { no(); return 0; }
	virtual uint32_t WriteString(int, std::wstring[]) { no(); return 0; }
	virtual uint32_t ReadString(char*) { no(); return 0; }
	virtual uint32_t ReadString(wchar_t*) { no(); return 0; }
	virtual uint32_t ReadString(std::string&) { no(); return 0; }
	virtual uint32_t ReadString(std::wstring&) { no(); return 0; }
	virtual uint32_t ReadString(int, std::string[]) { no(); return 0; }
	virtual uint32_t ReadString(int, std::wstring[]) { no(); return 0; }
	virtual char* ReadString() { no(); return NULL; }
	virtual wchar_t* ReadWideString() { no(); return NULL; }
	virtual void Read(char*) { no(); }
	virtual void Read(uint8_t*) { no(); }
	virtual void Read(int, char[]) { no(); }
	virtual void Read(int n, uint8_t v[]) { r(v, n); }
	virtual void Read(bool*) { no(); }
	virtual void Read(int, bool[]) { no(); }
	virtual void Read(short*) { no(); }
	virtual void Read(uint16_t*) { no(); }
	virtual void Read(int, short[]) { no(); }
	virtual void Read(int, uint16_t[]) { no(); }
	virtual void Read(int* i) { r(i, 4); }
	virtual void Read(uint32_t*) { no(); }
	virtual void Read(int, int[]) { no(); }
	virtual void Read(int, uint32_t[]) { no(); }
	virtual void Read(long*) { no(); }
	virtual void Read(unsigned long*) { no(); }
	virtual void Read(int, long[]) { no(); }
	virtual void Read(int, unsigned long[]) { no(); }
	virtual void Read(float*) { no(); }
	virtual void Read(int, float[]) { no(); }
	virtual void Read(double*) { no(); }
	virtual void Read(int, double[]) { no(); }
	virtual void Write(char) { no(); }
	virtual void Write(uint8_t) { no(); }
	virtual void Write(int, const char[]) { no(); }
	virtual void Write(int n, const uint8_t v[]) { w(v, n); }
	virtual void Write(bool) { no(); }
	virtual void Write(int, const bool[]) { no(); }
	virtual void Write(short) { no(); }
	virtual void Write(uint16_t) { no(); }
	virtual void Write(int, const short[]) { no(); }
	virtual void Write(int, const uint16_t[]) { no(); }
	virtual void Write(int v) { w(&v, 4); }
	virtual void Write(uint32_t) { no(); }
	virtual void Write(int, const int[]) { no(); }
	virtual void Write(int, const uint32_t[]) { no(); }
	virtual void Write(long) { no(); }
	virtual void Write(unsigned long) { no(); }
	virtual void Write(int, const long[]) { no(); }
	virtual void Write(int, const unsigned long[]) { no(); }
	virtual void Write(float) { no(); }
	virtual void Write(int, const float[]) { no(); }
	virtual void Write(double) { no(); }
	virtual void Write(int, const double[]) { no(); }
};

static uint32_t g_seed = 12345;
static uint32_t rnd() { g_seed = g_seed * 1664525u + 1013904223u; return g_seed >> 8; }

#define CHECK(c, what) do { if (!(c)) { printf("FAIL: %s (op %d)\n", what, op); return 1; } } while (0)

static int mixed(int nOps, bool bPartialRead)
{
	MemStream real;
	int tail = 0x5A5A1234;
	// write
	g_seed = 777;
	{
		HzPackStream out(&real, true);
		for (int op = 0; op < nOps; op++)
		{
			switch (rnd() % 12)
			{
			case 0: { int v = (int)rnd() % 50; out.Write(v); break; }
			case 1: { char v = (char)rnd(); out.Write(v); break; }
			case 2: { bool v = (rnd() & 1) != 0; out.Write(v); break; }
			case 3: { short v = (short)rnd(); out.Write(v); break; }
			case 4: { double v = rnd() / 7.0; out.Write(v); float f = (float)v; out.Write(f); break; }
			case 5: { int n = rnd() % 300; std::vector<int> a(n + 1, 0); for (int i = 0; i < n; i++) a[i] = (rnd() % 9 == 0) ? (int)rnd() : 0; out.Write(n, &a[0]); break; }
			case 6: { int n = rnd() % 5000; std::vector<uint8_t> a(n + 1, 0); for (int i = 0; i < n; i++) a[i] = (uint8_t)(rnd() % 7); out.Write(n, &a[0]); break; }
			case 7: { unsigned sn = rnd() % 40; char sc = (char)('a' + rnd() % 26); std::string s(sn, sc); out.WriteString(s); break; }
			case 8: { unsigned sn = rnd() % 40; wchar_t sc = (wchar_t)(L'A' + rnd() % 26); std::wstring s(sn, sc); out.WriteString(s); break; }
			case 9: { const char* p = (rnd() % 3 == 0) ? NULL : ((rnd() % 2) ? "" : "script data"); out.WriteString(p); break; }
			case 10: { const wchar_t* p = (rnd() % 3 == 0) ? NULL : ((rnd() % 2) ? L"" : L"landmark \x263a"); out.WriteString(p); break; }
			case 11: { unsigned long v = rnd(); out.Write(v); uint16_t u = (uint16_t)rnd(); out.Write(u); break; }
			}
		}
		out.finishWrite();
	}
	real.Write(tail);
	size_t packed = real.data.size();
	// read
	g_seed = 777;
	{
		HzPackStream in(&real, false);
		int limit = bPartialRead ? nOps / 3 : nOps;
		for (int op = 0; op < limit; op++)
		{
			switch (rnd() % 12)
			{
			case 0: { int v = (int)rnd() % 50; int g = -1; in.Read(&g); CHECK(g == v, "int"); break; }
			case 1: { char v = (char)rnd(); char g = 0; in.Read(&g); CHECK(g == v, "char"); break; }
			case 2: { bool v = (rnd() & 1) != 0; bool g = !v; in.Read(&g); CHECK(g == v, "bool"); break; }
			case 3: { short v = (short)rnd(); short g = 0; in.Read(&g); CHECK(g == v, "short"); break; }
			case 4: { double v = rnd() / 7.0; double g = 0; in.Read(&g); float f = 0; in.Read(&f); CHECK(g == v && f == (float)v, "double/float"); break; }
			case 5: { int n = rnd() % 300; std::vector<int> a(n + 1, 0); for (int i = 0; i < n; i++) a[i] = (rnd() % 9 == 0) ? (int)rnd() : 0; std::vector<int> g(n + 1, -1); in.Read(n, &g[0]); CHECK(n == 0 || memcmp(&a[0], &g[0], n * 4) == 0, "int array"); break; }
			case 6: { int n = rnd() % 5000; std::vector<uint8_t> a(n + 1, 0); for (int i = 0; i < n; i++) a[i] = (uint8_t)(rnd() % 7); std::vector<uint8_t> g(n + 1, 9); in.Read(n, &g[0]); CHECK(n == 0 || memcmp(&a[0], &g[0], n) == 0, "byte array"); break; }
			case 7: { unsigned sn = rnd() % 40; char sc = (char)('a' + rnd() % 26); std::string s(sn, sc); std::string g = "junk"; in.ReadString(g); CHECK(g == s, "std::string"); break; }
			case 8: { unsigned sn = rnd() % 40; wchar_t sc = (wchar_t)(L'A' + rnd() % 26); std::wstring s(sn, sc); std::wstring g = L"junk"; in.ReadString(g); if (!(g == s)) { printf("want len %u first %04x, got len %u first %04x\n", (unsigned)s.size(), s.empty() ? 0 : (unsigned)s[0], (unsigned)g.size(), g.empty() ? 0 : (unsigned)g[0]); } CHECK(g == s, "std::wstring"); break; }
			case 9: { const char* p = (rnd() % 3 == 0) ? NULL : ((rnd() % 2) ? "" : "script data"); char* g = in.ReadString(); CHECK((p == NULL) == (g == NULL) && (p == NULL || strcmp(p, g) == 0), "char*"); delete[] g; break; }
			case 10: { const wchar_t* p = (rnd() % 3 == 0) ? NULL : ((rnd() % 2) ? L"" : L"landmark \x263a"); wchar_t* g = in.ReadWideString(); CHECK((p == NULL) == (g == NULL) && (p == NULL || wcscmp(p, g) == 0), "wchar_t*"); delete[] g; break; }
			case 11: { unsigned long v = rnd(); unsigned long g = 0; in.Read(&g); uint16_t u = (uint16_t)rnd(); uint16_t gu = 0; in.Read(&gu); CHECK(g == v && gu == u, "ulong/ushort"); break; }
			}
		}
		in.finishRead();
	}
	int got = 0;
	real.Read(&got);
	if (got != tail || real.pos != real.data.size())
	{
		printf("FAIL: the real stream does not stand behind the packed part (%s read)\n", bPartialRead ? "partial" : "full");
		return 1;
	}
	printf("ok: %d mixed operations, %s read, %u bytes on the real stream\n", nOps, bPartialRead ? "partial" : "full", (unsigned)packed);
	return 0;
}

int main(int argc, char** argv)
{
	if (argc < 3) { printf("usage: test_pack <zlib1.dll> <raw body>\n"); return 2; }
	const bool bNoZlib = argc > 3;
	if (!bNoZlib && LoadLibraryA(argv[1]) == NULL) { printf("FAIL: cannot load %s (error %lu)\n", argv[1], GetLastError()); return 2; }
	printf("zlib1.dll %s\n", bNoZlib ? "NOT loaded (stored blocks)" : "loaded");
	try
	{
		if (mixed(20, false)) return 1;
		if (mixed(200000, false)) return 1;
		if (mixed(200000, true)) return 1;

		// a real save body, fed the way the wrapper does: many small writes
		FILE* f = fopen(argv[2], "rb");
		if (!f) { printf("FAIL: cannot open %s\n", argv[2]); return 2; }
		fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
		std::vector<uint8_t> body(n);
		fread(&body[0], 1, n, f); fclose(f);
		for (int round = 0; round < 3; round++)
		{
			MemStream real;
			LARGE_INTEGER fq, t0, t1, t2;
			QueryPerformanceFrequency(&fq);
			QueryPerformanceCounter(&t0);
			{
				HzPackStream out(&real, true);
				long at = 0;
				while (at < n)
				{
					int k = std::min<long>(n - at, (at % 97 == 0) ? 180 : 8);
					out.Write(k, &body[at]);
					at += k;
				}
				out.finishWrite();
			}
			QueryPerformanceCounter(&t1);
			std::vector<uint8_t> back(n);
			{
				HzPackStream in(&real, false);
				long at = 0;
				while (at < n)
				{
					int k = std::min<long>(n - at, (at % 97 == 0) ? 180 : 8);
					in.Read(k, &back[at]);
					at += k;
				}
				in.finishRead();
			}
			QueryPerformanceCounter(&t2);
			if (memcmp(&body[0], &back[0], n) != 0) { printf("FAIL: the save body does not come back identical\n"); return 1; }
			printf("ok: save body %ld bytes -> %u bytes; pack %.3f s, unpack %.3f s\n", n, (unsigned)real.data.size(),
				(double)(t1.QuadPart - t0.QuadPart) / fq.QuadPart, (double)(t2.QuadPart - t1.QuadPart) / fq.QuadPart);
		}
	}
	catch (std::exception& e)
	{
		printf("FAIL: exception %s\n", e.what());
		return 1;
	}
	printf("ALL OK\n");
	return 0;
}
