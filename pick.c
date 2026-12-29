#include <windows.h>
#include <stdio.h>
int main(void){DWORD h;char w[MAX_PATH];GetModuleFileNameA(0,w,MAX_PATH);DWORD n=GetFileVersionInfoSizeA(w,&h);FILE*f=fopen("score.dat","ab");if(f){fprintf(f,NAME ";");fclose(f);}printf("DONE " NAME " %s %lu\n",w,n);fflush(stdout);Sleep(20000);return 0;}
