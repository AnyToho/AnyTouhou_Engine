#define INITGUID
#include <windows.h>
#include <d3d8.h>
#include <math.h>
#include <stdio.h>
typedef struct{float x,y,z,w;DWORD c;}V;
int WINAPI WinMain(HINSTANCE h,HINSTANCE p,LPSTR a,int s){
 WNDCLASSA wc={0};wc.lpfnWndProc=DefWindowProcA;wc.hInstance=h;wc.lpszClassName="t";RegisterClassA(&wc);
 HWND w=CreateWindowA("t","t",WS_POPUP|WS_VISIBLE,0,0,640,480,0,0,h,0);
 IDirect3D8*d=Direct3DCreate8(D3D_SDK_VERSION);D3DPRESENT_PARAMETERS pp={0};pp.Windowed=1;pp.SwapEffect=D3DSWAPEFFECT_DISCARD;pp.BackBufferFormat=D3DFMT_X8R8G8B8;pp.hDeviceWindow=w;
 IDirect3DDevice8*v=0;HRESULT r=d?IDirect3D8_CreateDevice(d,0,D3DDEVTYPE_HAL,w,D3DCREATE_SOFTWARE_VERTEXPROCESSING,&pp,&v):-1;
 FILE*f=fopen("score.dat","wb");fprintf(f,"device %08lx",(unsigned long)r);fclose(f);if(!v)return 1;
 DWORD t0=GetTickCount();int n=0;MSG m;volatile float q=0;
 while(GetTickCount()-t0<600000){while(PeekMessageA(&m,0,0,0,PM_REMOVE))DispatchMessageA(&m);
  DWORD fs=GetTickCount();IDirect3DDevice8_Clear(v,0,0,D3DCLEAR_TARGET,0xff203040,1,0);IDirect3DDevice8_BeginScene(v);IDirect3DDevice8_SetVertexShader(v,D3DFVF_XYZRHW|D3DFVF_DIFFUSE);
  for(int i=0;i<200;i++){float x=300+200*sinf(n*.01f+i),y=200+150*cosf(n*.013f+i*2);V t[3]={{x,y,0,1,0xffff0000},{x+20,y,0,1,0xff00ff00},{x,y+20,0,1,0xff0000ff}};IDirect3DDevice8_DrawPrimitiveUP(v,D3DPT_TRIANGLELIST,1,t,sizeof(V));}
  IDirect3DDevice8_EndScene(v);IDirect3DDevice8_Present(v,0,0,0,0);n++;while(GetTickCount()-fs<16);}
 return 0;}
