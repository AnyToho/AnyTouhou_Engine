#include <windows.h>
#include <stdio.h>
int main(void){const char*n[]={"d3d8.dll","d3d9.dll","d3d11.dll","dxgi.dll","ddraw.dll","dinput.dll","dinput8.dll","dsound.dll","opengl32.dll","winmm.dll","version.dll","xinput1_3.dll","xinput9_1_0.dll","d3dx9_43.dll","msvcrt.dll","mymod.dll",0};FILE*f=fopen("score.dat","wb");fprintf(f,NAME ": ");for(int i=0;n[i];i++){HMODULE h=LoadLibraryA(n[i]);fprintf(f,"%s=%s ",n[i],!h?"none":GetProcAddress(h,"AnyModMark")?"MOD":"wine");fflush(f);}fprintf(f,"END");fclose(f);Sleep(20000);return 0;}
