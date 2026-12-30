#include <windows.h>
#include <stdio.h>
static unsigned char b[1<<20];
int main(void){unsigned long long n=0;unsigned a=1,c=0;FILE*g=fopen("thbgm.dat","rb");size_t r;while(g&&(r=fread(b,1,sizeof b,g))>0){for(size_t i=0;i<r;i+=4096){a=(a+b[i])%65521;c=(c+a)%65521;}n+=r;}FILE*f=fopen("score.dat","wb");fprintf(f,"%llu %u %u",n,a,c);fclose(f);Sleep(20000);return 0;}
