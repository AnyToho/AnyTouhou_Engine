#include <windows.h>
#include <stdio.h>
int main(void){LoadLibraryA("d3d8.dll");FILE*f=fopen("score.dat","ab");if(f){fprintf(f,NAME ";");fclose(f);}Sleep(20000);return 0;}
