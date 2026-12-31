#include <bits/stdc++.h>
using namespace std;
using U=uint32_t; using B=unsigned char;using F=float;
const int N=30, D=64;
struct Entry{B k,s[15];};
static Entry tab[1<<26];
struct alignas(64) W{F a[D];};
W weights[52000];
static float top[1024][12];
struct Prob {int p,n;};
Prob pt[N][256],cal[8192][33];
int sqt[8193];F stretch[4096];B nx[256][2];F bias[256];
U hash2(U h){h^=h>>16;h*=0x7feb352d;h^=h>>15;h*=0x846ca68b;return h^(h>>16);}
inline void update(Prob &p,int y,int lim){p.n+=p.n<lim;p.p+=((y<<20)-p.p)/(p.n+2);}
inline int lg(U a){return 31-__builtin_clz(a|1);}
inline int sig(int d){return sqt[4096+clamp(d,-4096,4096)];}
int main(int argc,char**argv){
 bool enc=argv[1][0]=='e';int mode=atoi(argv[2]);U size=0;
 if(enc){fseek(stdin,0,SEEK_END);size=ftell(stdin);rewind(stdin);fwrite(&size,4,1,stdout);}else if(!fread(&size,4,1,stdin))return 1;
 for(int i=-4096;i<=4096;i++)sqt[i+4096]=clamp(int(round(4096/(1+exp(-i/320.)))),1,4095);
 for(int i=1;i<4096;i++)stretch[i]=log(i/(4096.-i));
 for(int s=0;s<256;s++){
 int x=s>>4,y=s&15;
 auto dec=[](int x){return x<5?x:(x>>1)+2;};
 nx[s][0]=16*min(x+1,15)+dec(y);nx[s][1]=16*dec(x)+min(y+1,15);
 bias[s]=log((y+.18)/(x+.18));
 for(int j=0;j<N;j++)pt[j][s]={int((y+.25)*1048576/(x+y+.5)),0};
 }
 for(auto &a:cal)for(int i=0;i<=32;i++)a[i]={sig((i-16)*180)*256,8};
 vector<B> bytes(size+128);B *p=bytes.data()+128;
 static U match[1<<23];U mp=0,ml=0;
 U l=0,h=~0u,m=0,w=0,w1=0,w2=0,w3=0,cl=0,pc=0,cc=0,caps=0,line=0,tag=0,gap=0,last=0;
 if(!enc)for(int i=0;i<4;i++)m=m*256+(getchar()&255);
 for(U i=0;i<size;i++,p++){
 U c=p[-1],b=p[-2],a=p[-3],d=p[-4];
 U cx[N],idx=0;
 auto put=[&](U v){cx[idx]=hash2(v+idx*0x9e3779b9);idx++;};
 U hh=0;
 for(int j=0;j<=16;j++){
 if(j<=6||j==8||j==12||j==16)put(hh);
 hh=hh*263+p[-1-j];
 }
 U mh=cx[5]&((1<<23)-1);
 if(ml==0){U x=match[mh];ml=0;if(x>0){while(ml<48&&p[-1-int(ml)]==bytes[128+x-1-ml])ml++;if(ml>=4)mp=x;else ml=0;}}
 match[mh]=i;
 U v=ml?bytes[128+mp]:0;
 U order=ml?min(12,lg(ml)):0;
 put(b);put(a*256+c);put(d*256+c);put((d*256+a)*256+c);
 put(cl&0xffff);put(cl);put((cl<<8)+c);put((cl<<16)+b*256+c);
 if(mode==2){
 U q=i%4;
 put(q*256+c);put(q*65536+b*256+c);put(q*16777216+a*65536+b*256+c);
 put(q*256+d);put(q*65536+d*256+c);put(q*65536+d*256+p[-8]);
 put(q*65536+d*256+p[-3]);put(q*65536+p[-8]*256+c);
 put(q*65536+p[-5]*256+c);put(q*65536+p[-4]*256+p[-12]);put(q*65536+p[-4]*256+p[-16]);
 }else if(mode==1){
 put(w);put(w*113+w1);put(w*2137+w2);put((w1*347+w2)*347+w);
 put(w1*267+c);put(w*113+tag);put(pc);put(pc*257+cc);
 put(w*277+last);put((pc&0xffff)*256+c);put(w*173+w3);
 }else{
 put(d);put(d*256+p[-8]);put((d*256+a)*256+b);put(p[-8]*256+c);
 put(U(p[-5])*65536+b*256+c);put((cl&0xffff)*256+c);put(p[-6]*256+b);
 put((d*256+c)*256+p[-5]);put((c*256+a)*256+p[-5]);put((p[-1]-p[-2])&255);put(p[-8]);}
 put((order*256+v)*4+i%4);
 assert(idx==N);
 U val=enc?getchar():0,pre=1;
 B* refs[N];
 for(int bit=7;bit>=0;bit--){
 if(bit==7||bit==3){
 for(int j=0;j<N;j++){
 U z=cx[j]^(pre*0x9e3779b9u);z=(z^(z>>16))*0x1e35a7bd;
 Entry &q=tab[z>>6];B k=z;
 if(q.k!=k){q={};q.k=k;}
 refs[j]=q.s;
 }
 }
 int t=bit>=4?int(pre-1):((1<<(3-bit))|(pre&((1<<(3-bit))-1)))-1;
 alignas(64) F in[D]={};Prob* model[N];int best=0;
 for(int j=0;j<N;j++){
  B s=refs[j][t];if(j<10&&s)best=j;
  Prob &u=pt[j][s];model[j]=&u;
  in[2*j]=s?stretch[clamp(u.p>>8,1,4095)]:0;in[2*j+1]=bias[s];
 }
 int ok=ml&&((v+256)>>(bit+1))==pre;
 in[60]=ok?((v>>bit&1)?1:-1)*(int)order:0;
 in[61]=ok?((v>>bit&1)?2:-2):0;in[62]=1;in[63]=in[60]*(order>5);
 W *ws[]={weights+c,weights+256+pre,weights+512+(cl&1023),weights+1536+bit*128+best*12+min(11u,ok?order:0),weights+2560+((c>>4)*256+pre),weights+6656+((b>>2)*64+(c>>2)),
 weights+11000+(mode==2?((i%4)*256+pre):((cl&255)*8+bit)),
 weights+14000+(mode==2?((i%4)*256+d):((c<<3)+bit)),
 weights+17000+best*128+bit*16+min(15u,order),weights+19000+(mode==2?(i%4)*256+c:pre+256*best),weights+23000+bit*1024+((cl^(cl>>10))&1023),weights+34000+(mode==2?((i%4)*256+p[-(int(i%4)+1)]):((w^w1)&4095))};
 F preds[12],sum=0;
 int group=best*64+bit*8+min(7u,ok?order:0);
 auto &meta=top[group];
 for(int k=0;k<12;k++){
  alignas(64) F dot[D];
  for(int j=0;j<D;j++)dot[j]=in[j]*ws[k]->a[j];
  F v0=0;for(int j=0;j<D;j+=8)v0+=((dot[j]+dot[j+1])+(dot[j+2]+dot[j+3]))+((dot[j+4]+dot[j+5])+(dot[j+6]+dot[j+7]));
  preds[k]=clamp(v0,-11.f,11.f);
  sum+=preds[k]*(meta[k]+0.08333333f);
 }
 int raw=int(sum*320);int pr=sig(raw);
 int si=clamp(raw+2880,0,5759);
 Prob *q=&cal[(best*256)+pre][si/180];
 int pcorr=((int64_t)q[0].p*(180-si%180)+(int64_t)q[1].p*(si%180))/(180*256);
 int prob=clamp((pr*3+pcorr+2)/4,1,4095);
 U mid=l+(((uint64_t)(h-l)*prob)>>12);
 int y=enc?(val>>bit)&1:m<=mid;
 if(y)h=mid;else l=mid+1;
 while((l^h)<(1u<<24)){
 if(enc)putchar(l>>24);else m=m*256+(getchar()&255);
 l<<=8;h=(h<<8)+255;
 }
 update(q[si%180>=90],y,700);
 for(int k=0;k<12;k++){
  meta[k]+=(4096*y-pr)*0.00000018f*preds[k];
  F err=(4096*y-sig(int(preds[k]*320)))*0.0000020f;
  for(int j=0;j<D;j++)ws[k]->a[j]+=in[j]*err;
 }
 for(int j=0;j<N;j++){
 B &s=refs[j][t];if(s)update(*model[j],y,500);s=nx[s][y];
 }
 pre=pre*2+y;
 }
 U u=*p=pre&255;if(!enc)putchar(u);
 if(u==v&&ml)mp++,ml++;else ml=0;
 int let=(u|32)>='a'&&(u|32)<='z';
 int type=let?1+(u<97):u==32?3:u==10?4:u>=48&&u<=57?5:u<32?0:u>=128?8+(u>>5):6+(u=='<'||u=='>');
 cl=cl*16+(mode==1?type:u>>4);
 if(let){w=w*263+(u|32);if(c=='<')tag=w;}else if(w){w3=w2;w2=w1;w1=w;w=0;}
 if(!let&&u!=32)last=u;
 pc=pc*61+(u|32);cc=cc*8+type;
 }
 if(enc)for(int i=3;i>=0;i--)putchar(l>>(i*8));
}
