#include <windows.h>
__declspec(dllexport) int AnyModMark(void){return 1;}
BOOL WINAPI DllMain(HINSTANCE h,DWORD r,LPVOID p){return TRUE;}
