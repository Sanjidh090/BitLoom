#include "zip.h"
int level=6,use_descriptors=1;
uzoff_t isize;
unsigned read_buf(char*buf,unsigned n){unsigned k=fread(buf,1,n,stdin);isize+=k;return k;}
void flush_outbuf(char*buf,unsigned *n){fwrite(buf,1,*n,stdout);*n=0;}
int main(){char out[65536];ush flags=0,attr=UNKNOWN;int method=8;
bi_init(out,sizeof(out),1);ct_init(&attr,&method);lm_init(6,&flags);deflate();return 0;}
