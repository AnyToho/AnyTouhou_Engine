#include <windows.h>
#include <stdio.h>
__declspec(dllexport) DWORD WINAPI GetFileVersionInfoSizeA(LPCSTR a,LPDWORD b){return 7;}
BOOL WINAPI DllMain(HINSTANCE h,DWORD r,LPVOID p){if(r==1){HANDLE f=CreateFileA("modloaded.txt",GENERIC_WRITE,0,0,CREATE_ALWAYS,0,0);DWORD n;if(f!=INVALID_HANDLE_VALUE){WriteFile(f,"MOD",3,&n,0);CloseHandle(f);}}return TRUE;}
