#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
typedef unsigned char uch;
typedef unsigned short ush;
typedef unsigned long ulg;
typedef unsigned long long uzoff_t;
#define MIN_MATCH 3
#define MAX_MATCH 258
#define MIN_LOOKAHEAD 262
#define WSIZE 32768
#define MAX_DIST (WSIZE-MIN_LOOKAHEAD)
#define UNKNOWN (-1)
#define BINARY 0
#define ASCII 1
#define STORE 0
#define DEFLATE 8
#define near
#define far
#define local static
#define OF(a) a
#define ZCONST const
#define Assert(a,b)
#define Trace(a)
#define Tracev(a)
#define Tracevv(a)
#define Tracec(a,b)
#define Tracecv(a,b)
#define ziperr(a,b) abort()
#define error(a) abort()
#define seekable() 0
extern int level,use_descriptors;
unsigned read_buf(char*,unsigned);
void flush_outbuf(char*,unsigned*);
void lm_init(int,ush*);
uzoff_t deflate(void);
void ct_init(ush*,int*);
int ct_tally(int,int);
uzoff_t flush_block(char*,ulg,int);
void bi_init(char*,unsigned,int);

static int dot_size,display_globaldots,noisy,dot_count,verbose,mesg_line_started;
#define mesg stderr
#define key NULL
