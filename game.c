#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
static void bump(const char*p){int n=0;char t[64]="";FILE*f=fopen(p,"rb");if(f){fgets(t,60,f);fclose(f);char*c=strchr(t,':');if(c)n=atoi(c+1);}f=fopen(p,"wb");if(f){fprintf(f,NAME ":%d",n+1);fclose(f);}}
int main(void){char d[MAX_PATH],p[MAX_PATH];bump("score.dat");CreateDirectoryA("replay",0);bump("replay\\r1.rpy");
 GetEnvironmentVariableA("APPDATA",d,MAX_PATH);strcat(d,"\\ShanghaiAlice");CreateDirectoryA(d,0);strcat(d,"\\" NAME);CreateDirectoryA(d,0);sprintf(p,"%s\\score.dat",d);bump(p);printf("DONE " NAME " %s\n",p);fflush(stdout);Sleep(20000);return 0;}
