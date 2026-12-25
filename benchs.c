// TH06-shaped Direct3D 8 load: each frame draws 400 "bullets" (world transform, texture transform when the
// sprite changes, texture factor colour, one 2-triangle strip from a 4-vertex buffer) plus 100 pre-transformed
// UI sprites with DrawPrimitiveUP, then Present. Prints fps and guest ms per frame every 2 s. Runs 75 s.
#include "common.h"
// stage-3-like scene (numbers from the iPad rstats/radapt logs): per frame N3 3D draws (WORLD + texture matrix + TFACTOR churn)
// in G groups, N2 pre-transformed 2D sprites in G runs between the groups, texture changes about 7 per frame, an additive texture,
// OV percent of the 2D runs inside the play field (they overlap the 3D draws, so they cannot be moved past them).
#ifndef G
#define G 5
#endif
#ifndef N3
#define N3 240
#endif
#ifndef N2
#define N2 45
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

  double startT = nowMs(), lastT = startT, workSum = 0, workMax = 0; u32 frames = 0, total = 0;
  ps("[bench] d3d frames start (stage3-like G="); pu(G); ps(" N3="); pu(N3); ps(" N2="); pu(N2); ps(" OV="); pu(OV); ps(")"); nl();
  u32 rng = 12345;
  for (u32 f = 0;; f++) {
    MSG msg; while (PeekMessageA(&msg, 0, 0, 0, 1)) { TranslateMessage(&msg); DispatchMessageA(&msg); }
    double w0 = nowMs();
    ((F7)V(dev, 36))(dev, 0, 0, 1, 0xFF101830u, bitsf(1.0f), 0);
    ((F1)V(dev, 34))(dev);
    u32 curTf = 1, curTex = 99, curSprite = 99; u32 i3 = 0, i2 = 0;
    for (u32 h = 0; h < 2 * G; h++) {
      u32 tid = ((h * 15) / (4 * G)) & 3;
      if (tid != curTex) { ((F3)V(dev, 61))(dev, 0, (u32)tex[tid]); SRS(dev, 20, tid == 3 ? 2 : 6); curTex = tid; }
      if (!(h & 1)) {
        ((F2)V(dev, 76))(dev, 0x102); ((F4)V(dev, 83))(dev, 0, (u32)vb, 20);
        u32 n = (h / 2 + 1) * N3 / G - (h / 2) * N3 / G;
        for (u32 k = 0; k < n; k++, i3++) {
          ident(W); W[0] = W[5] = 12.0f + (float)(i3 % 4) * 3; W[12] = 40.0f + (float)((i3 * 37 + f * 3) % 440); W[13] = (float)((i3 * 53 + f * 2) % 440) + 20.5f; W[14] = 0.5f;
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
          float x = infield ? 40.0f + (float)((i2 * 61 + f) % 420) : 520.0f + (float)((i2 * 17) % 100), y = infield ? 20.0f + (float)((i2 * 97 + f * 2) % 420) : 20.0f + (float)((i2 * 29) % 420), s = 20.0f;
          for (int kk = 0; kk < 4; kk++) { up[kk * 6] = x + (float)(kk & 1) * s; up[kk * 6 + 1] = y + (float)(kk >> 1) * s; up[kk * 6 + 2] = 0.5f; up[kk * 6 + 3] = 1.0f; up[kk * 6 + 4] = (float)(kk & 1) * 0.5f; up[kk * 6 + 5] = (float)(kk >> 1) * 0.5f; }
          ((F5)V(dev, 72))(dev, 5, 2, (u32)up, 24);
        }
      }
    }
    ((F1)V(dev, 35))(dev);
    ((F5)V(dev, 15))(dev, 0, 0, 0, 0);
    double w1 = nowMs(), work = w1 - w0; workSum += work; if (work > workMax) workMax = work; frames++; total++;
    if (w1 - lastT >= 2000) {
      ps("[bench] t="); pf((w1 - startT) / 1000, 0); ps("s fps="); pf(frames * 1000.0 / (w1 - lastT), 1);
      ps(" frame_ms_avg="); pf(workSum / frames, 2); ps(" frame_ms_max="); pf(workMax, 1); nl();
      frames = 0; workSum = 0; workMax = 0; lastT = w1;
    }
    if (w1 - startT > 260000) break;
  }
  ps("[bench] d3d done, frames="); pu(total); nl();
  Sleep(2000);
  ExitProcess(0);
}
