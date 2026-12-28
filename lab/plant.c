// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (c) 2026 ToFo (GitHub: AnyToho)
#include "common.h"
#ifndef G
#define G 5
#endif
#ifndef N3
#define N3 50
#endif
#ifndef N2
#define N2 16
#endif
#ifndef OV
#define OV 0
#endif

typedef struct { u32 style; void* proc; s32 a, b; HANDLE inst, icon, cursor, brush; const char* menu; const char* cls; } WNDCLASSA;
typedef struct { HANDLE hwnd; u32 msg, w, l, time; s32 x, y; } MSG;
__declspec(dllimport) u32 WINAPI RegisterClassA(const WNDCLASSA*);
__declspec(dllimport) HANDLE WINAPI CreateWindowExA(u32, const char*, const char*, u32, s32, s32, s32, s32, HANDLE, HANDLE, HANDLE, void*);
__declspec(dllimport) int WINAPI ShowWindow(HANDLE, s32);
__declspec(dllimport) int WINAPI PeekMessageA(MSG*, HANDLE, u32, u32, u32);
__declspec(dllimport) int WINAPI TranslateMessage(const MSG*);
__declspec(dllimport) s32 WINAPI DispatchMessageA(const MSG*);
__declspec(dllimport) s32 WINAPI DefWindowProcA(HANDLE, u32, u32, s32);
__declspec(dllimport) void* WINAPI Direct3DCreate8(u32);

typedef s32 HR;
#define V(o, i) ((*(void***)(o))[i])
typedef HR (WINAPI *F1)(void*); typedef HR (WINAPI *F2)(void*, u32); typedef HR (WINAPI *F3)(void*, u32, u32);
typedef HR (WINAPI *F4)(void*, u32, u32, u32); typedef HR (WINAPI *F5)(void*, u32, u32, u32, u32);
typedef HR (WINAPI *F6)(void*, u32, u32, u32, u32, u32); typedef HR (WINAPI *F7)(void*, u32, u32, u32, u32, u32, u32);
typedef HR (WINAPI *F8)(void*, u32, u32, u32, u32, u32, u32, u32);

static s32 WINAPI wndProc(HANDLE h, u32 m, u32 w, s32 l) { return DefWindowProcA(h, m, w, l); }
static void fail(const char* what, HR hr) { ps("[bench] FAILED "); ps(what); ps(" hr="); pu((u32)hr); nl(); Sleep(3000); ExitProcess(1); }
static u32 bitsf(float f) { union { u32 u; float f; } x; x.f = f; return x.u; }
static void ident(float* m) { for (int k = 0; k < 16; k++) m[k] = (k % 5 == 0) ? 1.0f : 0.0f; }


__declspec(dllimport) HANDLE WINAPI CreateFileA(const char*, u32, u32, void*, u32, u32, HANDLE);
__declspec(dllimport) void* WINAPI VirtualAlloc(void*, u32, u32, u32);
__declspec(dllimport) u32 WINAPI SetFilePointer(HANDLE, s32, s32*, u32);
#define FN __declspec(dllexport) __declspec(noinline)
static volatile u32 sink; static volatile double fsink; static u8 bufA[65536], bufB[65536]; static u32* far_; 
static HANDLE file; static u8* codeMem; static u32 codePos; static void* gdev; static void* gtex; static u32 theTex;
FN void calcScore(u32 n) { u32 a = sink; for (u32 i = 0; i < n * 64; i++) { a = a * 1664525u + 1013904223u; a ^= a >> 13; } sink = a; }
FN void moveShots(u32 n) { double x = 1.5, y = 0.25; for (u32 i = 0; i < n * 32; i++) { x = x * 0.999 + y; y = y * 1.0001 - x * 0.001; } fsink = x + y; }
FN void checkHits(u32 n) { double x = 2.0, s = 0; for (u32 i = 0; i < n * 16; i++) { double r; __asm__ volatile ("fsqrt" : "=t"(r) : "0"(x)); s += 1.0 / (r + 1.0); x += 1.25; } fsink = s; }
FN void sortItems(u32 n) { static u32 v[64]; for (u32 k = 0; k < n; k++) { u32 r = sink + k; for (int i = 0; i < 24; i++) { r = r * 69069 + 1; v[i] = r >> 8; } for (int i = 1; i < 24; i++) { u32 t = v[i]; int j = i; while (j > 0 && v[j - 1] > t) { v[j] = v[j - 1]; j--; } v[j] = t; } } sink = v[3]; }
FN void copyRows(u32 n) { for (u32 k = 0; k < n; k++) { u32* d = (u32*)(bufA + (k & 15) * 1024); const u32* s = (u32*)(bufB + ((k * 7) & 15) * 1024); for (int i = 0; i < 256; i++) d[i] = s[i]; __asm__ volatile ("" :: "r"(d), "r"(s) : "memory"); } }
FN u32 findText(u32 n) { u32 c = 0; for (u32 k = 0; k < n; k++) { const u8* p = bufB + (k & 7) * 512; for (int i = 0; i < 512; i++) if (p[i] == 'x') { c++; break; } } sink = c; return c; }
FN void walkList(u32 n, u32 stride) { u32 p = sink & 63, m = (8u << 20) / 4 - 1, a = 0; for (u32 i = 0; i < n * 32; i++) { a += far_[p]; p = (p + stride) & m; } sink = a; }
FN u32 leafAdd(u32 a, u32 b) { return (a ^ b) + (a >> 3); }
FN void tinyCalls(u32 n) { u32 a = 1; for (u32 i = 0; i < n * 16; i++) a = leafAdd(a, i); sink = a; }
FN void askTime(u32 n) { u64 c; while (n--) QueryPerformanceCounter(&c); }
FN void pollKeys(HANDLE h, u32 n) { MSG m; while (n--) PeekMessageA(&m, h, 0x100, 0x100, 0); }
FN void drawMore(u32 n) { static float u[24]; for (int k = 0; k < 4; k++) { u[k * 6] = 600.0f + (k & 1) * 4; u[k * 6 + 1] = 400.0f + (k >> 1) * 4; u[k * 6 + 2] = 0.5f; u[k * 6 + 3] = 1; } while (n--) { ((F3)V(gdev, 50))(gdev, 60, 0xC0000000u | n); ((F2)V(gdev, 76))(gdev, 0x104); ((F5)V(gdev, 72))(gdev, 5, 2, (u32)u, 24); } }
FN void lockTex(u32 n) { while (n--) { u32 lr[2]; if (((F5)V(gtex, 16))(gtex, 0, (u32)lr, 0, 0)) return; *(u32*)lr[1] ^= 0x01010101; ((F2)V(gtex, 17))(gtex, 0); ((F3)V(gdev, 61))(gdev, 0, (u32)gtex); drawMore(1); } }
FN void saveBits(u32 n) { u32 w; while (n--) { SetFilePointer(file, 0, 0, 0); WriteFile(file, bufB, 4096, &w, 0); } }
// writes n small functions nobody has run before and runs each often enough to be translated
FN void makeCode(u32 n) { while (n--) { u8* p = codeMem + codePos; codePos += 256; if (codePos > (8u << 20) - 512) codePos = 0; u8* q = p; *q++ = 0x31; *q++ = 0xC0; for (int i = 0; i < 30; i++) { *q++ = 0x05; *(u32*)q = codePos * 977 + i * 31; q += 4; } *q = 0xC3; for (int i = 0; i < 260; i++) sink = ((u32(*)(void))p)(); } }
typedef struct { u32 slot, kind, us, every; } BUG; // kind; us per hit; every so many pictures
#include "table.h"
enum { K = 15 };
static double unit[K];
static void doKind(u32 k, u32 n, HANDLE h) { switch (k) { case 0: calcScore(n); break; case 1: moveShots(n); break; case 2: checkHits(n); break; case 3: sortItems(n); break; case 4: copyRows(n); break; case 5: findText(n); break; case 6: walkList(n, 1); break; case 7: tinyCalls(n); break; case 8: askTime(n); break; case 9: pollKeys(h, n); break; case 10: drawMore(n); break; case 11: lockTex(n); break; case 12: saveBits(n); break; case 13: makeCode(n); break; } }
void start(void) {
  initClock();
  WNDCLASSA wc; memset(&wc, 0, sizeof wc); wc.proc = (void*)wndProc; wc.inst = GetModuleHandleA(0); wc.cls = "benchd3d";
  RegisterClassA(&wc);
  HANDLE hwnd = CreateWindowExA(0, "benchd3d", "benchd3d", 0x10CF0000u, 0, 0, 640, 480, 0, 0, wc.inst, 0);
  if (!hwnd) fail("CreateWindowExA", 0);
  ShowWindow(hwnd, 5);
  void* d3d = Direct3DCreate8(220);
  if (!d3d) fail("Direct3DCreate8", 0);
  u32 mode[4] = { 0 }; HR hr = ((F3)V(d3d, 8))(d3d, 0, (u32)mode);
  if (hr) fail("GetAdapterDisplayMode", hr);
  u32 pp[13]; memset(pp, 0, sizeof pp);
  pp[0] = 640; pp[1] = 480; pp[2] = mode[3]; pp[3] = 1; pp[5] = 1; pp[6] = (u32)hwnd; pp[7] = 1;
  void* dev = 0;
  hr = ((F7)V(d3d, 15))(d3d, 0, 1, (u32)hwnd, 0x40, (u32)pp, (u32)&dev);
  if (hr) hr = ((F7)V(d3d, 15))(d3d, 0, 1, (u32)hwnd, 0x20, (u32)pp, (u32)&dev);
  if (hr) fail("CreateDevice", hr);
  ps("[bench] d3d8 device created, backbuffer format "); pu(mode[3]); nl();

  void* tex[4]; for (int t = 0; t < 4; t++) {
    hr = ((F8)V(dev, 20))(dev, 64, 64, 1, 0, 21, 1, (u32)&tex[t]); if (hr) fail("CreateTexture", hr);
    u32 lr[2]; hr = ((F5)V(tex[t], 16))(tex[t], 0, (u32)lr, 0, 0); if (hr) fail("LockRect", hr);
    for (u32 y = 0; y < 64; y++) { u32* row = (u32*)((u8*)lr[1] + y * lr[0]); for (u32 x = 0; x < 64; x++) { s32 dx = (s32)(x & 31) - 16, dy = (s32)(y & 31) - 16; row[x] = (dx * dx + dy * dy < 200 + (s32)t * 40) ? 0xFFFFFFFFu : 0x00000000u; } }
    ((F2)V(tex[t], 17))(tex[t], 0);
  }
  void* vb = 0; hr = ((F6)V(dev, 23))(dev, 80, 8, 0x102, 1, (u32)&vb); if (hr) fail("CreateVertexBuffer", hr);
  float* q = 0; hr = ((F5)V(vb, 11))(vb, 0, 0, (u32)&q, 0); if (hr) fail("VB Lock", hr);
  const float cx[4] = { -0.5f, 0.5f, -0.5f, 0.5f }, cy[4] = { 0.5f, 0.5f, -0.5f, -0.5f };
  for (int k = 0; k < 4; k++) { q[k * 5] = cx[k]; q[k * 5 + 1] = cy[k]; q[k * 5 + 2] = 0; q[k * 5 + 3] = (float)(k & 1); q[k * 5 + 4] = (float)(k >> 1); }
  ((F1)V(vb, 12))(vb);

  F3 SRS = (F3)V(dev, 50); F4 TSS = (F4)V(dev, 63); F3 SXF = (F3)V(dev, 37);
  SRS(dev, 137, 0); SRS(dev, 22, 1); SRS(dev, 7, 0); SRS(dev, 27, 1); SRS(dev, 19, 5); SRS(dev, 20, 6);
  TSS(dev, 0, 1, 4); TSS(dev, 0, 2, 2); TSS(dev, 0, 3, 3); TSS(dev, 0, 4, 4); TSS(dev, 0, 5, 2); TSS(dev, 0, 6, 3); TSS(dev, 0, 24, 2);
  ((F3)V(dev, 61))(dev, 0, (u32)tex[0]);
  float P[16], I[16], W[16], T[16]; ident(I); ident(P);
  P[0] = 2.0f / 640; P[5] = -2.0f / 480; P[12] = -1.0f; P[13] = 1.0f;
  SXF(dev, 2, (u32)I); SXF(dev, 3, (u32)P);
  { u32 vpd[6] = { 0, 0, 640, 480, bitsf(0.0f), bitsf(1.0f) }; ((F2)V(dev, 40))(dev, (u32)vpd); }
  static float up[4 * 6];


  gdev = dev; hr = ((F8)V(dev, 20))(dev, 64, 64, 1, 0, 21, 1, (u32)&gtex); if (hr) fail("CreateTexture2", hr);
  far_ = VirtualAlloc(0, 8u << 20, 0x3000, 4); codeMem = VirtualAlloc(0, 8u << 20, 0x3000, 0x40);
  for (u32 i = 0; i < (8u << 20) / 4; i += 256) far_[i] = i;
  file = CreateFileA("C:\\plant.tmp", 0xC0000000u, 0, 0, 2, 0x80, 0);
  const u32 guess[K] = { 3000, 1500, 600, 200, 1000, 150, 3000, 300, 25, 3, 3, 1, 2, 1, 0 };
  double t0 = 0, sum = 0; u32 hits = 0, cur = 0, f = 0, rng = 12345, nBugs = sizeof bugs / sizeof *bugs, cal = 0; double calMs[K]; u32 calN[K], kindsRun[K];
  memset(calMs, 0, sizeof calMs); memset(calN, 0, sizeof calN); memset(unit, 0, sizeof unit);
  double next = nowMs(), warmMs = 0; u32 warmN = 0;
  static double truth[64]; static u32 truthN[64]; memset(truth, 0, sizeof truth); memset(truthN, 0, sizeof truthN);
  for (;; f++) {
    MSG msg; while (PeekMessageA(&msg, 0, 0, 0, 1)) { TranslateMessage(&msg); DispatchMessageA(&msg); }
    ((F7)V(dev, 36))(dev, 0, 0, 1, 0xFF101830u, bitsf(1.0f), 0);
    ((F1)V(dev, 34))(dev);
    rng = 12345; u32 curTf = 1, curTex = 99, curSprite = 99; u32 i3 = 0, i2 = 0;
    for (u32 h = 0; h < 2 * G; h++) {
      u32 tid = ((h * 15) / (4 * G)) & 3;
      if (tid != curTex) { ((F3)V(dev, 61))(dev, 0, (u32)tex[tid]); SRS(dev, 20, tid == 3 ? 2 : 6); curTex = tid; }
      if (!(h & 1)) {
        ((F2)V(dev, 76))(dev, 0x102); ((F4)V(dev, 83))(dev, 0, (u32)vb, 20);
        u32 n = (h / 2 + 1) * N3 / G - (h / 2) * N3 / G;
        for (u32 k = 0; k < n; k++, i3++) {
          ident(W); W[0] = W[5] = 12.0f + (float)(i3 % 4) * 3; W[12] = 40.0f + (float)((i3 * 37) % 440); W[13] = (float)((i3 * 53) % 440) + 20.5f; W[14] = 0.5f;
          SXF(dev, 256, (u32)W);
          u32 sp = (i3 / 7) % 4;
          if (sp != curSprite) { ident(T); T[0] = T[5] = 0.5f; T[8] = (float)(sp & 1) * 0.5f; T[9] = (float)(sp >> 1) * 0.5f; SXF(dev, 16, (u32)T); curSprite = sp; }
          rng = rng * 1664525u + 1013904223u;
          if (((rng >> 16) % 100) < 20) { u32 tf = (0x70u + ((rng >> 8) & 0x7F)) << 24 | (rng & 0xFFFFFFu); if (tf != curTf) { SRS(dev, 60, tf); curTf = tf; } }
          ((F4)V(dev, 70))(dev, 5, 0, 2);
        }
      } else {
        ((F2)V(dev, 76))(dev, 0x104);
        u32 n = (h / 2 + 1) * N2 / G - (h / 2) * N2 / G;
        rng = rng * 1664525u + 1013904223u; int infield = ((rng >> 16) % 100) < OV;
        for (u32 k = 0; k < n; k++, i2++) {
          rng = rng * 1664525u + 1013904223u;
          if (((rng >> 16) % 100) < 12) { u32 tf2 = 0xC0000000u | ((rng >> 8) & 0xFF) << 16 | 0x8080u; if (tf2 != curTf) { SRS(dev, 60, tf2); curTf = tf2; } }
          float x = infield ? 40.0f + (float)((i2 * 61) % 420) : 520.0f + (float)((i2 * 17) % 100), y = infield ? 20.0f + (float)((i2 * 97) % 420) : 20.0f + (float)((i2 * 29) % 420), s = 20.0f;
          for (int kk = 0; kk < 4; kk++) { up[kk * 6] = x + (float)(kk & 1) * s; up[kk * 6 + 1] = y + (float)(kk >> 1) * s; up[kk * 6 + 2] = 0.5f; up[kk * 6 + 3] = 1.0f; up[kk * 6 + 4] = (float)(kk & 1) * 0.5f; up[kk * 6 + 5] = (float)(kk >> 1) * 0.5f; }
          ((F5)V(dev, 72))(dev, 5, 2, (u32)up, 24);
        }
      }
    }

    double now = nowMs(), age = t0 ? now - t0 : 0;
    // everything runs a little in every picture, so a function being there is no hint
    for (u32 k = 0; k < 8; k++) doKind(k, guess[k] / 30 + 1, hwnd);
    // the first seconds measure what one unit of each kind costs here
    if (age > 3000 && age < 20000) { u32 k = f % 13; double a = nowMs(); doKind(k, guess[k], hwnd); calMs[k] += nowMs() - a; calN[k] += guess[k]; }
    if (age > 3000 && age < 20000 && f % 400 == 0) makeCode(1);
    if (age >= 20000 && !cal) { cal = 1; for (u32 k = 0; k < K; k++) unit[k] = calN[k] ? calMs[k] / calN[k] : 0; }
    u32 slot = age >= START ? (u32)((age - START) / LEN) : 999; double in = slot < 999 ? age - START - slot * (double)LEN : 1e9;
    int cold = 0; u32 coldBug = 0;
    if (in > 250 && in < LEN - 750) for (u32 b = 0; b < nBugs; b++) if (bugs[b].slot == slot && f % bugs[b].every == 0) {
      double c0 = nowMs(); const BUG* g = &bugs[b];
      if (g->kind == 14) { Sleep(g->us / 1000); next = nowMs() + 1000.0 / 60; }
      else if (g->kind == 13) doKind(13, g->us, hwnd);
      else if (g->kind == 15) { cold = 1; coldBug = b; continue; }
      else doKind(g->kind, (u32)(g->us / 1000.0 / unit[g->kind] + 0.5), hwnd);
      truth[b] += nowMs() - c0; truthN[b]++;
    }
    // the same number of steps through memory every picture; as a bug the steps are far apart, so only each one's cost changes
    { double c0 = nowMs(); walkList(400, cold ? 4096 + 64 : 1); double d = nowMs() - c0; if (cold) { truth[coldBug] += d; truthN[coldBug]++; } else if (cal) { warmMs += d; warmN++; } }
    ((F1)V(dev, 35))(dev);
    double w1 = nowMs(); next += 1000.0 / 60; if (next < w1 - 20) next = w1; if (next - w1 >= 2) Sleep((u32)(next - w1)); 
    ((F5)V(dev, 15))(dev, 0, 0, 0, 0);
    if (!t0) t0 = nowMs();
    if (age > START + SLOTS * (double)LEN + 500) break;
  }
  for (u32 b = 0; b < nBugs; b++) if (bugs[b].kind == 15) truth[b] -= warmMs / warmN * truthN[b];
  for (u32 b = 0; b < nBugs; b++) { ps("[truth] "); pu(b); ps(" "); pf(truth[b], 3); ps(" "); pu(truthN[b]); nl(); }
  for (u32 k = 0; k < K; k++) { ps("[unit] "); pu(k); ps(" "); pf(unit[k] * 1000, 3); nl(); }
  ps("[bench] done, frames="); pu(f); nl();
  for (;;) Sleep(1000);
}
