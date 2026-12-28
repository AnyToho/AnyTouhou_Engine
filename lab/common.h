typedef unsigned int u32; typedef int s32; typedef unsigned char u8; typedef unsigned long long u64;
#define WINAPI __stdcall
typedef void* HANDLE;
__declspec(dllimport) HANDLE WINAPI GetStdHandle(u32);
__declspec(dllimport) int WINAPI WriteFile(HANDLE, const void*, u32, u32*, void*);
__declspec(dllimport) void WINAPI ExitProcess(u32);
__declspec(dllimport) u32 WINAPI GetTickCount(void);
__declspec(dllimport) int WINAPI QueryPerformanceCounter(u64*);
__declspec(dllimport) int WINAPI QueryPerformanceFrequency(u64*);
__declspec(dllimport) void WINAPI Sleep(u32);
__declspec(dllimport) HANDLE WINAPI GetModuleHandleA(const char*);
int _fltused = 0;
void* memset(void* d, int c, u32 n) { u8* p = d; while (n--) *p++ = (u8)c; return d; }
void* memcpy(void* d, const void* s, u32 n) { u8* p = d; const u8* q = s; while (n--) *p++ = *q++; return d; }
static char obuf[512]; static u32 olen;
static void flush(void) { u32 w; if (olen) WriteFile(GetStdHandle((u32)-11), obuf, olen, &w, 0); olen = 0; }
static void ps(const char* s) { while (*s) { if (olen == sizeof obuf) flush(); obuf[olen++] = *s++; } }
static void pu(u32 v) { char t[12]; int i = 11; t[i] = 0; if (!v) t[--i] = '0'; while (v) { t[--i] = (char)('0' + v % 10); v /= 10; } ps(t + i); }
static void pf(double v, int dec) { if (v < 0) { ps("-"); v = -v; } u32 m = 1; for (int i = 0; i < dec; i++) m *= 10; u32 x = (u32)(v * m + 0.5); pu(x / m); if (dec) { ps("."); u32 f = x % m, d = m / 10; while (d) { char c[2] = { (char)('0' + f / d % 10), 0 }; ps(c); d /= 10; } } }
static void nl(void) { ps("\n"); flush(); }
static double qpf;
static double nowMs(void) { u64 c; QueryPerformanceCounter(&c); return (double)c * 1000.0 / qpf; }
static void initClock(void) { u64 f; QueryPerformanceFrequency(&f); qpf = (double)f; }
