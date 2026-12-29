#version 300 es
precision highp float; precision highp int; out vec4 ra;
uniform vec2 uCo; uniform vec2 uLech; uniform int uChiDo, uLoai, uMat, uMieng, uDeo, uVo, uMon; uniform float uHa, uRong, uTai, uMay, uMayCao, uMa;
uniform vec3 uTayT, uTayP, uDau; uniform vec2 uNhin; uniform vec3 cA, cB, cC, cVo, cVo2, cMat;
#define PI 3.14159265
mat2 q(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
float cau(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float nang(vec3 p,vec3 a,vec3 b,float r1,float r2){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-mix(r1,r2,h);}
float bam(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float nhieu(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(bam(i),bam(i+vec3(1,0,0)),f.x),mix(bam(i+vec3(0,1,0)),bam(i+vec3(1,1,0)),f.x),f.y),mix(mix(bam(i+vec3(0,0,1)),bam(i+vec3(1,0,1)),f.x),mix(bam(i+vec3(0,1,1)),bam(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 trongDau(vec3 p){p-=vec3(0,-.12,0);p/=1.13;p.xy*=q(uDau.z);p.yz*=q(uDau.x);p.xz*=q(uDau.y);return p-vec3(0,.42,0);} // toạ độ của cái đầu
const vec3 MATO=vec3(.355,.03,.715);
float hop(vec3 p,vec3 b,float r){vec3 k=abs(p)-b+r;return length(max(k,0.))+min(max(k.x,max(k.y,k.z)),0.)-r;}
float tru(vec3 p,float r,float h,float b){vec2 k=abs(vec2(length(p.xz),p.y))-vec2(r,h)+b;return min(max(k.x,k.y),0.)+length(max(k,0.))-b;}
float yMieng(){return uLoai==3?-.33:uLoai==2||uLoai==15||uLoai==14?-.29:uLoai==6?-.27:uLoai==9?-.40:uLoai==12?-.42:uLoai==13?-.36:uLoai==16?-.38:uLoai==8?-.30:-.275;}
float dauKhoi(vec3 p){ // sọ và má phính
  float d=cau(p-vec3(0,.13,-.01),vec3(.90,.79,.77));
  vec3 a=vec3(abs(p.x),p.yz);
  d=smin(d,cau(a-vec3(.42,-.20,.22),vec3(.47,.37,.46)),.24);
  if(uLoai==1)d=smin(d,cau(a-vec3(.13,-.25,.70),vec3(.17,.125,.15)),.07);
  if(uLoai==2)d=smin(d,cau(p-vec3(0,-.23,.66),vec3(.30,.215,.24)),.07);
  if(uLoai==3){d=smin(d,cau(p-vec3(0,-.22,.72),vec3(.20,.15,.34)),.16);d=smin(d,cau(a-vec3(.66,-.24,.12),vec3(.26,.2,.2)),.14);}
  if(uLoai==4)d=smin(d,cau(a-vec3(.11,-.24,.69),vec3(.155,.12,.15)),.07);
  if(uLoai==5)d=smin(d,length(vec2(length(a.xy-vec2(.34,.03))-.30,a.z-.56))-.07,.09);
  if(uLoai==6)d=smin(d,cau(p-vec3(0,-.2,.66),vec3(.42,.23,.32)),.14);
  if(uLoai==8)d=smin(d,cau(p-vec3(0,-.21,.70),vec3(.21,.16,.28)),.16);
  if(uLoai==9)d=smin(d,cau(p-vec3(0,-.29,.66),vec3(.47,.27,.33)),.10);
  if(uLoai==10){d=smin(d,cau(a-vec3(.14,-.25,.70),vec3(.18,.135,.16)),.07);d=smin(d,cau(a-vec3(.74,-.22,.05),vec3(.22,.24,.2)),.12);}
  if(uLoai==11)d=smin(d,cau(p-vec3(0,-.19,.52),vec3(.60,.29,.46)),.18);
  if(uLoai==12)d=smin(d,cau(p-vec3(0,-.30,.72),vec3(.37,.29,.40)),.14);
  if(uLoai==13)d=smin(d,cau(p-vec3(0,-.26,.70),vec3(.28,.23,.33)),.13);
  if(uLoai==14)d=smin(d,cau(p-vec3(0,-.25,.64),vec3(.40,.25,.27)),.09);
  if(uLoai==15)d=smin(d,cau(p-vec3(0,-.23,.68),vec3(.29,.21,.27)),.08);
  if(uLoai==16){d=smin(d,cau(p-vec3(0,-.17,.80),vec3(.235,.17,.15)),.05);d=smax(d,-cau(a-vec3(.085,-.165,.96),vec3(.040,.062,.06)),.02);}
  return d;
}
float taiKhoi(vec3 p){
  vec3 a=vec3(abs(p.x),p.yz);float d=9.;
  if(uLoai==0){ // chỏm lông
    d=nang(p,vec3(0,.72,0),vec3(-.06,1.16,-.06),.12,.05);d=smin(d,nang(p,vec3(.06,.72,0),vec3(.27,1.05,-.03),.10,.045),.06);d=smin(d,nang(p,vec3(-.08,.72,.02),vec3(-.28,.99,.0),.10,.04),.06);}
  if(uLoai==1||uLoai==3){vec3 t=a-vec3(.53,.60,-.02);t.xy*=q(.30+uTai);float h=uLoai==3?.70:.54,w=uLoai==3?.36:.36;
    float k=clamp(t.y/h,0.,1.);d=cau(vec3(t.x/(1.-.80*k),t.y-h*.36,t.z/(1.-.6*k)),vec3(w,h*.70,.19))*.55;
    d=smax(d,-cau(t-vec3(0.,h*.30,.17),vec3(w*.60,h*.52,.13)),.05);}
  if(uLoai==2){vec3 t=a-vec3(.61,.62,-.04);t.xy*=q(uTai);d=cau(t,vec3(.27,.27,.15));d=smax(d,-cau(t-vec3(0,0,.15),vec3(.17,.17,.09)),.05);}
  if(uLoai==4){vec3 t=a-vec3(.30,.70,-.06);t.xy*=q(.15+uTai*1.4);d=cau(t-vec3(0,.34,0),vec3(.21,.52,.14))*.7;d=smax(d,-cau(t-vec3(0,.36,.15),vec3(.12,.38,.10))*.7,.05);}
  if(uLoai==5){vec3 t=a-vec3(.50,.58,.04);t.xy*=q(.45+uTai);d=nang(t,vec3(0),vec3(0,.40,0),.20,.03);}
  if(uLoai==6){vec3 t=a-vec3(.80,.10,-.1);t.xy*=q(1.20+uTai);d=cau(t-vec3(0,.24,0),vec3(.17,.36,.07));d=smin(d,nang(p,vec3(0,.78,.1),vec3(0,.98,-.02),.11,.03),.05);d=smin(d,nang(p,vec3(0,.72,-.3),vec3(0,.92,-.46),.11,.03),.05);}
  if(uLoai==8){vec3 t=a-vec3(.70,.66,-.08);t.xy*=q(.35+uTai);d=cau(t,vec3(.40,.40,.13));d=smax(d,-cau(t-vec3(0,0,.13),vec3(.27,.27,.08)),.04);}
  if(uLoai==9||uLoai==13){vec3 t=a-vec3(.80,.26,-.06);t.xy*=q(uLoai==13?1.95+uTai:1.55+uTai);float k=clamp(t.y/.6,0.,1.);d=cau(vec3(t.x/(1.-.45*k),t.y-.24,t.z),vec3(.17,.34,.10))*.8;d=smax(d,-cau(t-vec3(0,.24,.10),vec3(.09,.24,.06)),.04);}
  if(uLoai==10){vec3 t=a-vec3(.58,.66,-.04);t.xy*=q(uTai);d=cau(t,vec3(.25,.25,.14));d=smax(d,-cau(t-vec3(0,0,.14),vec3(.15,.15,.08)),.04);}
  if(uLoai==12){vec3 t=a-vec3(.40,.72,-.05);t.xy*=q(.18+uTai);float k=clamp(t.y/.55,0.,1.);d=cau(vec3(t.x/(1.-.6*k),t.y-.20,t.z),vec3(.17,.36,.12))*.65;d=smax(d,-cau(t-vec3(0,.19,.11),vec3(.09,.24,.07)),.04);}
  if(uLoai==14){vec3 t=a-vec3(.92,.08,-.04);t.xy*=q(uTai);d=cau(t,vec3(.27,.29,.12));d=smax(d,-cau(t-vec3(.02,0,.12),vec3(.17,.19,.07)),.04);d=smin(d,nang(p,vec3(0,.80,.05),vec3(.10,1.04,.08),.10,.03),.07);d=smin(d,nang(p,vec3(-.05,.80,.02),vec3(-.13,.98,.05),.09,.03),.07);}
  if(uLoai==15){vec3 t=a-vec3(.72,.56,-.02);t.xy*=q(2.62+uTai*1.2);d=cau(t-vec3(0,.34,0),vec3(.21,.42,.12))*.9;d=smin(d,cau(t,vec3(.18,.18,.13)),.10);}
  if(uLoai==16){vec3 t=a-vec3(.52,.66,.05);t.xy*=q(.50+uTai);float k=clamp(t.y/.5,0.,1.);vec3 v=vec3(t.x/(1.-.62*k),t.y-.16,t.z-.30*k*k);d=cau(v,vec3(.25,.33,.11))*.6;d=smax(d,-cau(v-vec3(0,-.02,.10),vec3(.15,.21,.06))*.7,.04);}
  return d;
}
float sung(vec3 p){vec3 a=vec3(abs(p.x),p.yz);
  if(uLoai==9){float g=smin(nang(a,vec3(.40,.66,-.04),vec3(.84,.82,-.06),.175,.150),nang(a,vec3(.84,.82,-.06),vec3(1.02,1.10,-.02),.150,.095),.12);g=smin(g,nang(a,vec3(1.02,1.10,-.02),vec3(.90,1.36,.04),.095,.025),.10);return g;}
  if(uLoai==13){float g=smin(nang(a,vec3(.25,.72,.10),vec3(.36,1.06,.02),.150,.120),nang(a,vec3(.36,1.06,.02),vec3(.60,1.22,-.10),.120,.045),.09);return g+.012*sin(length(a.xy-vec2(.25,.72))*36.);}
  if(uLoai!=6)return 9.;a-=vec3(.36,.70,-.02);a.xy*=q(.30);float r=mix(.125,.03,clamp(a.y/.46,0.,1.));return nang(a,vec3(0),vec3(.02,.44,-.04),.125,.028)+.010*sin(a.y*46.)*step(0.,a.y);}
float trungKhoi(vec3 p){p.y+=.62;float k=p.y>0.?1.42:1.06;return cau(p,vec3(1.06,k,1.02));}
float rang(vec3 p){float g=atan(p.x,p.z)/PI*9.;float r=abs(fract(g)-.5)*2.;float z=.19*(r-.5)*(.8+.35*sin(floor(g)*2.7+1.))+.05*sin(floor(g+.5)*4.1);return -.42+z+.34*smoothstep(.25,-.75,p.z);}
float voKhoi(vec3 p,out float ben){float d=trungKhoi(p);ben=d;float day=abs(d+.035)-.035;return smax(day,(p.y-rang(p))*.75,.018);}
float banTay(vec3 p,vec3 c,float s){vec3 t=p-c;t.x*=s;float d=cau(t,vec3(.185,.155,.165));for(int i=-1;i<2;i++)d=smin(d,cau(t-vec3(float(i)*.095,-.085,.10),vec3(.062,.085,.075)),.045);return d;}
float mieng(vec3 h){ // chỗ khoét
  float y0=yMieng(), z0=uLoai==3||uLoai==8||uLoai==13?.88:uLoai==9?.86:uLoai==12?.98:.82;vec3 m=h-vec3(0,y0-uHa*.50,z0);m.y-=m.x*m.x*1.1;if(m.y>0.)m.y*=1.9;
  return cau(m,vec3(max(uRong,.02),max(uHa,.012),.30));}
bool gDo=false;
vec2 gop(vec2 a,vec2 b){return a.x<b.x?a:b;}
// món ở bên cạnh quả trứng, theo nghề hay sở thích. 30 kem, 31 than, 32 đỏ, 33 gỗ, 34 lá, 35 thép, 36 đất nung, 37 màn hình, 38 hồng, 39 cam, 40 xanh, 41 vàng, 42 bóng
const vec3 CHOMON=vec3(-.86,-1.02,1.12);
vec2 mon(vec3 p){
  vec3 t=p-CHOMON;t.xz*=q(-.28);vec2 r=vec2(9.,0.);
  if(uMon==1){r=vec2(hop(t-vec3(0,-.20,.10),vec3(.40,.028,.25),.025),35.);r=gop(r,vec2(hop(t-vec3(0,-.168,.06),vec3(.33,.008,.13),.008),31.));vec3 m=t-vec3(0,.10,-.17);m.yz*=q(.26);r=gop(r,vec2(hop(m,vec3(.40,.28,.025),.03),35.));r=gop(r,vec2(hop(m-vec3(0,0,.022),vec3(.355,.235,.010),.02),37.));}
  if(uMon==2){vec3 m=t-vec3(0,.02,0);m.yz*=q(.28);m.xy*=q(-.10);r=vec2(hop(m,vec3(.27,.37,.065),.05),40.);r=gop(r,vec2(hop(m-vec3(0,.225,.058),vec3(.21,.085,.014),.012),37.));vec2 k=m.xy-vec2(0,-.095);vec2 i=clamp(floor(k/.13+.5),vec2(-1),vec2(1));r=gop(r,vec2(hop(vec3(k-i*.13,m.z-.068),vec3(.048,.048,.026),.022),i.x>.5?39.:30.));}
  if(uMon==3){vec3 m=t-vec3(.02,-.06,0);float c=tru(m,.23,.21,.05);c=smax(c,-tru(m-vec3(0,.09,0),.185,.2,.03),.015);r=vec2(c,32.);r=gop(r,vec2(tru(m-vec3(0,.10,0),.185,.012,.005),36.));vec3 v=m-vec3(-.25,0,.02);r=gop(r,vec2(length(vec2(length(v.xy)-.115,v.z))-.035,32.));r=gop(r,vec2(tru(m-vec3(0,-.215,0),.36,.022,.02),30.));
    for(int i=0;i<2;i++){float x=float(i)*.14-.07;vec3 w=m-vec3(x+.035*sin(m.y*17.+float(i)*2.),.42,0);r=gop(r,vec2(max(length(w.xz)-.020,abs(w.y)-.11)*.8,30.));}}
  if(uMon==4){for(int i=0;i<3;i++){float f=float(i);vec3 m=t-vec3(.02*sin(f*3.),-.20+f*.135,0);m.xz*=q(.22*sin(f*2.3+.6));float bia=hop(m,vec3(.37,.064,.26),.02);bia=max(bia,-hop(m-vec3(.05,0,.05),vec3(.37,.044,.26),.005));r=gop(r,vec2(bia,i==0?40.:i==1?39.:34.));r=gop(r,vec2(hop(m-vec3(.01,0,.0),vec3(.345,.046,.24),.005),30.));}
    vec3 m=t-vec3(.02,.22,.06);m.xy*=q(1.35);m.xz*=q(.3);float d=abs(m.x);r=gop(r,vec2(max(length(m.xz)-.030,abs(m.y)-.24),41.));r=gop(r,vec2(nang(m,vec3(0,.24,0),vec3(0,.31,0),.030,.006),33.));}
  if(uMon==5){vec3 m=t-vec3(.05,.02,.0);m.yz*=q(.20);float a=atan(m.x,m.y);float g=length(vec2(length(m.xy)-.27,m.z))-.036;g=max(g,m.y-.10);r=vec2(g,31.);r=gop(r,vec2(min(nang(m,vec3(-.255,.09,0),vec3(-.17,.42,.0),.026,.020),nang(m,vec3(.255,.09,0),vec3(.17,.42,.0),.026,.020)),35.));r=gop(r,vec2(min(length(m-vec3(-.15,.45,.02)),length(m-vec3(.15,.45,.02)))-.040,31.));vec3 c=m-vec3(.0,-.30,.07);c.yz*=q(1.45);r=gop(r,vec2(tru(c,.165,.050,.02),35.));r=gop(r,vec2(tru(c-vec3(0,.045,0),.125,.014,.01),40.));}
  if(uMon==6){vec3 m=t-vec3(.04,.18,-.02);m.xy*=q(-.30);m.yz*=q(.14);float th=smin(cau(m-vec3(0,-.34,0),vec3(.29,.25,.12)),cau(m-vec3(0,-.06,0),vec3(.205,.18,.12)),.10);th=smax(th,abs(m.z)-.075,.03);r=vec2(th,39.);r=gop(r,vec2(tru((m-vec3(0,-.17,.075)).xzy,.080,.006,.003),31.));r=gop(r,vec2(hop(m-vec3(0,.36,.070),vec3(.040,.42,.028),.012),36.));r=gop(r,vec2(hop(m-vec3(0,.82,.055),vec3(.075,.095,.028),.02),36.));r=gop(r,vec2(hop(m-vec3(0,-.40,.085),vec3(.10,.020,.016),.01),36.));for(int i=0;i<3;i++)r=gop(r,vec2(max(length(m.xz-vec2(float(i-1)*.024,.108))-.0055,abs(m.y-.18)-.58),30.));}
  if(uMon==7)r=vec2(length(t-vec3(0,.02,0))-.32,42.);
  if(uMon==8){vec3 m=t-vec3(0,-.16,0);float w=.20+.10*clamp((m.y+.15)/.3,0.,1.);r=vec2(max(length(m.xz)-w,abs(m.y)-.14)-.012,36.);r=gop(r,vec2(tru(m-vec3(0,.14,0),.325,.035,.02),36.));for(int i=0;i<7;i++){float g=float(i)*2.4,n=.42+.30*fract(float(i)*.618);vec3 v=m-vec3(0,.16,0);v.xz*=q(g);v.xy*=q(n*(i<2?.3:1.));float k=clamp(v.y/.6,0.,1.);r=gop(r,vec2(cau(v-vec3(0,.29+.06*fract(float(i)*.37),0),vec3(.105,.27,.035))*.7,34.));}}
  if(uMon==9){r=vec2(hop(t-vec3(0,-.02,0),vec3(.36,.225,.12),.05),31.);r=gop(r,vec2(hop(t-vec3(0,.13,.0),vec3(.365,.060,.125),.03),35.));r=gop(r,vec2(hop(t-vec3(0,.23,0),vec3(.12,.06,.09),.03),35.));r=gop(r,vec2(tru((t-vec3(0,-.04,.16)).xzy,.185,.09,.02),35.));r=gop(r,vec2(tru((t-vec3(0,-.04,.24)).xzy,.150,.05,.02),31.));r=gop(r,vec2(cau(t-vec3(0,-.04,.265),vec3(.11,.11,.045)),43.));r=gop(r,vec2(tru(t-vec3(-.24,.215,0),.055,.03,.01),32.));}
  if(uMon==10){vec3 m=t-vec3(0,-.10,0);float w=.12+.10*smoothstep(.22,-.10,m.y)-.05*smoothstep(-.08,-.24,m.y);r=vec2(max(length(m.xz)-w,abs(m.y)-.23)*.8-.012,40.);vec3 g0=vec3(0,.10,0),g1=vec3(-.06,.50,.02),g2=vec3(.14,.86,.0),g3=vec3(-.30,.80,.05),g4=vec3(.22,.52,.08);float c=min(min(nang(m,g0,g1,.030,.024),nang(m,g1,g2,.022,.012)),min(nang(m,g1,g3,.020,.012),nang(m,mix(g0,g1,.6),g4,.020,.012)));r=gop(r,vec2(c,33.));
    for(int i=0;i<9;i++){float f=float(i);vec3 c0=i<3?mix(g1,g2,.2+.38*f):i<6?mix(g1,g3,.25+.36*(f-3.)):mix(mix(g0,g1,.6),g4,.35+.32*(f-6.));vec3 v=m-c0-vec3(.05*sin(f*2.1),.03*cos(f*3.),.06);v.xy*=q(f);float h=9.;for(int k=0;k<5;k++){float w2=float(k)*PI*.4;h=smin(h,cau(v-vec3(cos(w2),sin(w2),0)*.058,vec3(.046,.046,.022)),.01);}r=gop(r,vec2(h*.9,38.));r=gop(r,vec2(length(v-vec3(0,0,.02))-.026,41.));}}
  if(uMon==12){vec3 m=t-vec3(.02,-.01,0);float b=smax(cau(m,vec3(.37,.30,.37)),m.y-.04,.02);b=smax(b,-cau(m-vec3(0,.04,0),vec3(.325,.26,.325)),.015);r=vec2(b*.9,m.y>-.075&&m.y<-.015?40.:30.);r=gop(r,vec2(tru(m+vec3(0,.27,0),.15,.03,.01),30.));r=gop(r,vec2(tru(m-vec3(0,-.015,0),.315,.012,.005),39.));
    for(int i=0;i<4;i++){float f=float(i);vec3 v=m-vec3(-.09+.05*f,.012,.02+.05*sin(f*2.));r=gop(r,vec2(length(vec2(length(v.xz)-(.10+.03*f),v.y))-.017,41.));}
    for(int i=0;i<3;i++){float f=float(i);vec3 v=m-vec3(.10+.05*cos(f*2.2),.030,-.02+.10*sin(f*2.2));v.xz*=q(f*1.3);v.yz*=q(.35);r=gop(r,vec2(cau(v,vec3(.095,.016,.062))*.8,36.));}
    for(int i=0;i<6;i++){float f=float(i);r=gop(r,vec2(tru(m-vec3(.20*cos(f*1.9+.4),.036,.18*sin(f*1.9+.4)),.024,.012,.004),34.));}
    r=gop(r,vec2(min(nang(m,vec3(-.10,.03,.02),vec3(.34,.40,-.10),.013,.018),nang(m,vec3(-.05,.03,-.06),vec3(.40,.37,-.15),.013,.018)),33.));}
  if(uMon==13){vec3 m=t-vec3(-.02,-.02,.02);m.yz*=q(-.75);float c=tru(m,.36,.055,.03);c=smax(c,-tru(m-vec3(0,.035,0),.325,.05,.02),.012);r=vec2(c,31.);r=gop(r,vec2(nang(m,vec3(.33,.02,-.10),vec3(.70,.16,-.30),.036,.046),33.));
    float g=atan(m.x,m.z);vec3 v=m-vec3(-.02,-.005,0);r=gop(r,vec2((length(vec2(length(v.xz)-.0,v.y*4.))-(.205+.028*sin(g*3.+1.)+.018*sin(g*5.)))*.45,30.));r=gop(r,vec2(cau(v-vec3(.02,.045,.01),vec3(.088,.062,.088)),41.));}
  if(uMon==14){vec3 m=t-vec3(0,.04,0);m.xy*=q(-.42);m.yz*=q(.12);r=vec2(length(m-vec3(0,.30,0))-.155-.006*sin(m.x*90.)*sin(m.y*90.),35.);r=gop(r,vec2(tru(m-vec3(0,.185,0),.115,.026,.012),32.));r=gop(r,vec2(nang(m,vec3(0,.16,0),vec3(0,-.34,0),.088,.058),31.));r=gop(r,vec2(hop(m-vec3(0,.02,.078),vec3(.022,.045,.012),.01),41.));}
  if(uMon==11){vec3 m=t-vec3(0,.06,0);m.xy*=q(-.50);float g=hop(m,vec3(.062,.28,.035),.03);float d1=smax(tru((m-vec3(0,.36,0)).xzy,.165,.045,.02),-hop(m-vec3(0,.50,0),vec3(.068,.17,.2),.01),.015);float d2=smax(tru((m+vec3(0,.34,0)).xzy,.135,.045,.02),-tru((m+vec3(0,.34,0)).xzy,.065,.2,.01),.015);r=vec2(smin(g,min(d1,d2),.05),35.);}
  return r;
}
vec2 canh(vec3 p){
  vec3 h=trongDau(p);vec3 a=vec3(abs(h.x),h.yz);
  float than=cau(p-vec3(0,-.52,0),vec3(.74,.70,.62));
  float long_=smin(smin(dauKhoi(h),taiKhoi(h),uLoai==6?.05:.10)*1.13,than,.22);
  float lo=mieng(h)*1.13;bool mo_=uLoai==7;vec2 r;
  if(uLoai==0||uLoai==5)lo=9.;
  if(uLoai==7){vec3 b=abs(h-vec3(0,.08,0))-vec3(.50,.38,.40);long_=smin(length(max(b,0.))+min(max(b.x,max(b.y,b.z)),0.)-.30,than,.10);lo=9.;}
  r=vec2(smax(long_,-lo,.022),(lo<8.&&uHa>.03&&-lo>long_-.012)?6.:1.);
  if(lo<8.&&uHa>.03){r=gop(r,vec2(max(lo-.012,long_+.10),6.));vec3 l=h-vec3(0,(uLoai==3?-.33:uLoai<8?-.28:yMieng())-uHa*1.30,uLoai==12?.82:.68);r=gop(r,vec2(max(cau(l,vec3(uRong*.72,uHa*.62,.16)),lo+.004),7.));
    if(uMieng==2)r=gop(r,vec2(max(smax(lo+.012,abs(h.y+(uLoai==3?.335:uLoai<8?.285:-yMieng()+.01)-h.x*h.x*1.1)-.045,.01),long_+.035),9.));}
  // tay
  for(int s=-1;s<2;s+=2){vec3 c=s<0?uTayT:uTayP;float f=float(s);vec3 vai=vec3(f*.66,-.42,.18);float t=nang(p,vai,c,.15,.13);t=smin(t,banTay(p,c,f),.07);r=gop(r,vec2(t,2.));}
  // mắt
  if(uMat<1||uMat>=3){if(uLoai!=7){vec3 e=a-(uLoai==5?vec3(.345,.03,.67):MATO);e.xz*=q(-.30);r=gop(r,vec2(cau(e,vec3(uMat==4?.245:.228,uMat==4?.315:.295,.10)),5.));}}
  if(uLoai==7){vec3 b=abs(h-vec3(0,.08,.62))-vec3(.36,.24,.02);r=gop(r,vec2(length(max(b,0.))+min(max(b.x,max(b.y,b.z)),0.)-.13,14.));vec3 t=a-vec3(.84,.06,0);r=gop(r,vec2(cau(t,vec3(.10,.22,.22)),12.));r=gop(r,vec2(nang(h,vec3(0,.72,0),vec3(0,1.05,0),.035,.03),12.));r=gop(r,vec2(length(h-vec3(0,1.12,0))-.11,11.));}
  // mũi, mỏ
  if(uLoai==1||uLoai==4)r=gop(r,vec2(cau(h-vec3(0,-.165,.845),vec3(.072,.050,.05)),8.));
  if(uLoai==2)r=gop(r,vec2(cau(h-vec3(0,-.13,.885),vec3(.105,.075,.07)),12.));
  if(uLoai==3)r=gop(r,vec2(cau(h-vec3(0,-.175,1.055),vec3(.088,.068,.065)),12.));
  if(uLoai==0||uLoai==5){vec3 m=h-vec3(0,-.17,.74);float w=uLoai==0?.20:.13;float tr=cau(m-vec3(0,.02,.03),vec3(w,.095,.20)),du=cau(m-vec3(0,-.05-uHa*.55,.0),vec3(w*.82,.06,.16));tr=smax(tr,-(m.y+.035-m.z*.10),.02);
    if(uHa>.03){vec3 k=m-vec3(0,-.03-uHa*.25,-.01);r=gop(r,vec2(cau(k,vec3(w*.80,.03+uHa*.42,.12)),6.));r=gop(r,vec2(cau(m-vec3(0,-.03-uHa*.40,.03),vec3(w*.45,.04,.10)),7.));}
    r=gop(r,vec2(smin(tr,du,.02),13.));}
  if(uLoai==8){r=gop(r,vec2(cau(h-vec3(0,-.155,.985),vec3(.068,.055,.05)),8.));if(uHa<.03||uMieng==1)r=gop(r,vec2(hop(h-vec3(0,yMieng()-.055,.90),vec3(.058,.052,.022),.018),9.));}
  if(uLoai==10)r=gop(r,vec2(cau(h-vec3(0,-.155,.86),vec3(.090,.062,.055)),8.));
  if(uLoai==14)r=gop(r,vec2(cau(a-vec3(.042,-.165,.895),vec3(.020,.026,.02)),12.));
  if(uLoai==15)r=gop(r,vec2(cau(h-vec3(0,-.125,.93),vec3(.115,.080,.07)),12.));
  if(uLoai==9)r=gop(r,vec2(cau(a-vec3(.17,-.215,.945),vec3(.058,.042,.035)),12.));
  if(uLoai==12)r=gop(r,vec2(cau(a-vec3(.135,-.255,1.070),vec3(.040,.052,.04)),12.));
  if(uLoai==13){r=gop(r,vec2(cau(h-vec3(0,-.170,1.005),vec3(.075,.050,.045)),8.));r=gop(r,vec2(smin(cau(h-vec3(0,-.60,.72),vec3(.12,.17,.10)),nang(h,vec3(0,-.62,.72),vec3(.03,-.82,.76),.07,.02),.05),9.));}
  if(uLoai==11){float g=smin(nang(p,vec3(.78,-.70,-.25),vec3(1.10,-.16,-.12),.20,.16),nang(p,vec3(1.10,-.16,-.12),vec3(1.00,.34,-.10),.16,.115),.12);g=smin(g,nang(p,vec3(1.00,.34,-.10),vec3(1.22,.62,-.06),.115,.03),.09);r=gop(r,vec2(g,18.));
    if(uHa<.13&&uMieng==1){vec3 l=h-vec3(0,yMieng()-uHa*.7,.95);r=gop(r,vec2(min(nang(l,vec3(0),vec3(0,-.03,.24),.028,.022),nang(vec3(abs(l.x),l.yz),vec3(0,-.03,.24),vec3(.055,-.02,.34),.020,.008)),7.));}}
  if(uLoai==12){float g=9.;for(int i=0;i<6;i++){float f=float(i);float w=.62-f*.42;vec3 c=vec3(.05*sin(f*2.),.10+.80*cos(w),.78*sin(w));g=smin(g,cau(h-c,vec3(.19,.17,.19)),.09);}g=smin(g,nang(h,vec3(.0,.78,.50),vec3(.17,.46,.80),.13,.03),.09);g=smin(g,nang(h,vec3(-.03,.78,.50),vec3(-.12,.50,.80),.11,.03),.07);r=gop(r,vec2(g,18.));}
  if(uLoai==6||uLoai==9||uLoai==13)r=gop(r,vec2(sung(h)*.9,9.));
  if(uMat==5){vec3 t=a-vec3(.43,-.25,.775);r=gop(r,vec2(cau(t,vec3(.085,.115,.06)),16.));}
  float ben;float v=voKhoi(p,ben);r=gop(r,vec2(v,ben>-.034?3.:4.));
  float truocDo=r.x;
  if(uDeo==1){vec3 e=a-vec3(.365,.03,.86);e.xz*=q(-.26);float g=length(vec2(length(e.xy)-.315,e.z))-.030;g=min(g,nang(a,vec3(0,.075,.935),vec3(.065,.06,.93),.026,.026));g=min(g,nang(a,vec3(.67,.06,.74),vec3(.92,.08,.08),.026,.022));r=gop(r,vec2(g,12.));}
  if(uDeo==2){float g=length(vec2(length(h.xy-vec2(0,.10))-.97,h.z+.02))-.052;g=smax(g,-(h.y-.06),.02);r=gop(r,vec2(g,12.));vec3 t=a-vec3(.94,.02,.0);r=gop(r,vec2(cau(t,vec3(.12,.25,.24)),12.));r=gop(r,vec2(cau(t-vec3(.075,0,0),vec3(.07,.16,.155)),11.));r=gop(r,vec2(min(nang(h,vec3(-.95,-.14,.12),vec3(-.62,-.42,.66),.022,.022),cau(h-vec3(-.56,-.43,.72),vec3(.08,.055,.055))),12.));}
  if(uDeo==3){vec3 t=h-vec3(.50,.74,.40);t.xy*=q(.50);t.yz*=q(.55);vec3 b=vec3(abs(t.x),t.yz);b.xy*=q(-.12);float w=.10+.55*clamp(b.x,0.,.34);float g=cau(b-vec3(.20,0,0),vec3(.205,w*.92,.095))*.7;g=smax(g,-cau(b-vec3(.44,0,.0),vec3(.10,.06,.2)),.03);r=gop(r,vec2(g,11.));r=gop(r,vec2(cau(t,vec3(.085,.095,.115)),15.));}
  if(uDeo==4){vec3 t=h-vec3(0,.40,-.03);float g=cau(t,vec3(.95,.76,.83));g=smax(g,-(t.y-.10),.03)+.008*sin(atan(t.x,t.z)*34.);r=gop(r,vec2(g*.8,11.));float v2=length(vec2(length(t.xz/vec2(1.10,1.))-.80,(t.y-.10)*.62))-.085+.010*sin(atan(t.x,t.z)*44.);r=gop(r,vec2(v2*.75,15.));r=gop(r,vec2(length(h-vec3(0,1.24,-.03))-.19+.022*nhieu(h*22.),9.));}
  if(uDeo==5){vec3 t=h-vec3(.60,.66,.46);t.xz*=q(-.62);t.yz*=q(.62);float g=9.;for(int i=0;i<5;i++){float w=float(i)*PI*.4+.3;vec3 c=t-vec3(cos(w),sin(w),0)*.155;g=smin(g,cau(c,vec3(.125,.125,.05)),.02);}r=gop(r,vec2(g*.9,9.));r=gop(r,vec2(cau(t-vec3(0,0,.045),vec3(.09,.09,.065)),17.));}
  if(uDeo==6){vec3 t=h-vec3(0,1.26,-.02);t.yz*=q(.10);float k=length(t.xz);float g=(k+t.y*1.62)*.525;g=max(g,-t.y-.74);g=max(g,-(k+(t.y+.07)*1.62)*.525);r=gop(r,vec2(g*.95-.012,19.));float b=length(vec2(length(h.xy-vec2(0,.14))-.94,(h.z-.02-.20*smoothstep(.2,-.8,h.y))))-.028;b=max(b,h.y-.52);r=gop(r,vec2(b*.9,24.));}
  if(uDeo==7){vec3 t=h-vec3(0,.74,-.04);t.xy*=q(.07);r=gop(r,vec2(tru(t,.60,.17,.03),20.));float g=9.;for(int i=0;i<7;i++){float w=float(i)*PI/3.;vec3 c=i==6?vec3(0,.40,0):vec3(cos(w)*.40,.30,sin(w)*.40);g=smin(g,length(t-c)-(i==6?.40:.30),.05);}r=gop(r,vec2(g*.95,20.));}
  if(uDeo==8){vec3 t=h-vec3(0,.40,-.03);float g=cau(t,vec3(.97,.72,.87));g=smax(g,-(t.y-.12),.02);g=smin(g,max(cau(t-vec3(0,.05,0),vec3(.13,.76,.92)),-(t.y-.14)),.04);g=smin(g,hop(t-vec3(0,.14,.66),vec3(.52,.030,.36),.028),.05);r=gop(r,vec2(g*.85,21.));}
  if(uDeo==9){vec3 e=a-vec3(.345,.56,.625);e.yz*=q(-.72);e.xz*=q(-.30);float g=cau(e,vec3(.285,.205,.050));r=gop(r,vec2(g,23.));float v2=max(cau(e,vec3(.325,.245,.045)),-cau(e-vec3(0,0,.03),vec3(.28,.2,.1)));r=gop(r,vec2(min(v2,nang(a,vec3(0,.62,.70),vec3(.09,.61,.69),.030,.030)),22.));r=gop(r,vec2(nang(a,vec3(.62,.56,.46),vec3(.88,.26,.0),.024,.024),22.));}
  if(uDeo==10){vec3 t=h-vec3(.10,.98,.0);t.xy*=q(.16);float w=atan(t.x,t.z);float cao=.17+.15*abs(fract(w/PI*2.5)-.5)*2.;float g=max(abs(length(t.xz)-.40-.10*t.y)-.028,abs(t.y-.02)-cao);r=gop(r,vec2(g*.62-.008,22.));float n5=PI*.4,k=floor(w/n5)*n5+n5*.5;for(int i=-1;i<2;i++){float z=k+float(i)*n5*.5;}r=gop(r,vec2(length(vec2(length(t.xz)-.385,t.y+.13))-.045,22.));float wk=(floor(w/n5+.5))*n5;r=gop(r,vec2(length(t-vec3(sin(wk)*.40,-.02,cos(wk)*.40))-.058,24.));}
  if(uDeo==11){vec3 t=h-vec3(0,.72,-.03);t.xy*=q(-.06);float g=tru(t,.66,.17,.03);r=gop(r,vec2(g,23.));vec3 b=t-vec3(0,.22,0);b.xz*=q(PI*.25);b.xz=b.xz;r=gop(r,vec2(hop(b,vec3(.76,.035,.76),.02),23.));vec3 c=t-vec3(0,.27,0);r=gop(r,vec2(min(length(c)-.055,nang(t,vec3(0,.27,0),vec3(.80,.265,.32),.018,.018)),22.));r=gop(r,vec2(min(nang(t,vec3(.80,.265,.32),vec3(.84,-.08,.36),.020,.024),nang(t,vec3(.84,-.10,.36),vec3(.85,-.32,.36),.055,.075)),22.));}
  gDo=r.x<truocDo;
  if(uMon>0)r=gop(r,mon(p));
  return r;
}
vec3 phap(vec3 p){vec2 e=vec2(.0012,0);return normalize(vec3(canh(p+e.xyy).x-canh(p-e.xyy).x,canh(p+e.yxy).x-canh(p-e.yxy).x,canh(p+e.yyx).x-canh(p-e.yyx).x));}
float bong(vec3 o,vec3 d){float r=1.,t=.03;for(int i=0;i<40;i++){float h=canh(o+d*t).x;r=min(r,9.*h/t);t+=clamp(h,.02,.16);if(h<.0008||t>3.5)break;}r=clamp(r,0.,1.);return r*r*(3.-2.*r);}
float khuat(vec3 p,vec3 n){float s=0.,k=1.;for(int i=0;i<6;i++){float h=.012+.075*float(i);s+=(h-canh(p+n*h).x)*k;k*=.80;}return mix(.22,1.,clamp(1.-1.35*s,0.,1.));}
float net(float d,float w){return 1.-smoothstep(w-.008,w+.008,d);}
vec3 mauMat(vec3 h,vec3 n){ // con mắt: tròng màu, đồng tử, hai đốm sáng
  float s=sign(h.x);vec2 u=vec2(abs(h.x)-(uLoai==5?.350:.362),h.y-.03);vec2 nh=vec2(uNhin.x*s,uNhin.y);float R=uMat==4?.315:.295;vec2 v=u/vec2(.765,1.)/R;
  vec3 c=vec3(.055,.028,.026);vec2 w=v-nh*.9;float r=length(w);
  float tr=1.-smoothstep(.74,.82,r);vec3 trong_=mix(cMat*.42,cMat*1.25,smoothstep(.45,-.85,w.y));trong_+=cMat*.55*smoothstep(.55,.0,length(w-vec2(0.,-.48)));
  c=mix(c,trong_,tr*smoothstep(.35,-.25,w.y+.12*sin(atan(w.y,w.x)*24.)*.25));c=mix(c,vec3(.03,.012,.014),1.-smoothstep(.36,.46,length(w/vec2(.92,1.05))));
  float lid=uMat==3?.30-.10*s*0.:uMat==5?.55-u.x*1.4:9.;
  c=mix(c,vec3(1),1.-smoothstep(.235,.27,length(v-vec2(-.24*s*s,.40)-nh*.35)));c=mix(c,vec3(1),.95*(1.-smoothstep(.10,.135,length(v-vec2(.30,-.36)-nh*.3))));
  c=mix(c,vec3(1),.35*(1.-smoothstep(.0,.5,abs(length(v)-.80)/.12))*smoothstep(-.3,-.9,v.y));
  if(v.y>lid)c=cB*.92;else if(v.y>lid-.14)c=mix(vec3(.16,.07,.05),c,.05);
  return c;}
float ngoi_(vec2 p,float r){float a=atan(p.x,p.y),n=PI*.4;a=mod(a+n*.5,n)-n*.5;p=length(p)*vec2(sin(abs(a)),cos(a));vec2 A=vec2(0,r),B=r*.50*vec2(sin(n*.5),cos(n*.5));vec2 e=B-A,w=p-A;float d=length(w-e*clamp(dot(w,e)/dot(e,e),0.,1.));return e.x*w.y-e.y*w.x>0.?d:-d;}
float timH(vec2 p){p.x=abs(p.x);p.y+=.5;if(p.y+p.x>1.)return length(p-vec2(.25,.75))-sqrt(2.)/4.;return sqrt(min(dot(p-vec2(0,1),p-vec2(0,1)),dot(p-.5*max(p.x+p.y,0.),p-.5*max(p.x+p.y,0.))))*sign(p.x-p.y);}
float hoaVan(vec3 p,out vec3 c){ // hoa văn vẽ lên vỏ, chừa chỗ chữ Z. Trả độ đậm
  c=vec3(1);float g=atan(p.x,p.z),y=p.y;float a=0.;vec2 u=vec2(g*.98,y);
  if(uVo==1||uVo==3||uVo==4){float o=uVo==1?.36:.40;float h=floor((u.y+1.9)/o);vec2 k=vec2(u.x+mod(h,2.)*o*.5,u.y+1.9);vec2 i=floor(k/o);vec2 f=(k/o-i-.5);float ng=bam(vec3(i,3.));float s=.78+.35*ng;f=f/s;float w=(ng-.5)*1.2;f*=q(w);
    if(uVo==1){float d=ngoi_(f,.36);c=mix(vec3(1.,.80,.20),vec3(.80,.42,.06),smoothstep(-.055,-.03,d));a=1.-smoothstep(.0,.03,d);}
    if(uVo==4){float d=timH(f/.58+vec2(0,.05))*.58;c=mix(vec3(1.,.26,.36),vec3(.68,.08,.20),smoothstep(-.05,-.028,d));a=1.-smoothstep(0.,.03,d);c=mix(c,vec3(1.,.80,.82),1.-smoothstep(.03,.06,length(f-vec2(-.12,.12))));}
    if(uVo==3){float r=length(f),an=atan(f.y,f.x);float d=r-(.25+.105*cos(an*5.));c=mix(vec3(1.,.70,.80),vec3(.86,.25,.45),smoothstep(-.055,-.028,d));c=mix(c,vec3(1.,.72,.12),1.-smoothstep(.085,.11,r));a=1.-smoothstep(0.,.03,d);}}
  if(uVo==2){float k=fract((g+y*.55)*1.75);float d=abs(k-.5);c=mix(vec3(1.,.985,.95),vec3(.86,.34,.28),smoothstep(.135,.15,d));a=(1.-smoothstep(.185,.20,d))*.96;}
  if(uVo==5){float k=(y+1.75)/.27;float n=floor(k);float x=u.x*3.6+mod(n,2.)*.5;vec2 f=vec2(fract(x)-.5,fract(k));float r=length(vec2(f.x*1.,f.y*.98));float v=0.;for(int i=0;i<3;i++)v=max(v,1.-smoothstep(.030,.050,abs(r-(.47-.15*float(i)))));c=mix(vec3(.93,.98,1.),vec3(.18,.44,.76),v);a=1.-smoothstep(.50,.52,r);a=max(a,v)*.96;}
  if(uVo==6){float v=0.;float k=(y+1.62)/.92;float d1=min(min(abs(y+1.42),abs(y+1.12)),min(abs(y+.86),abs(y+1.36)));v=1.-smoothstep(.013,.022,d1);float x=fract(g*3.2)-.5;if(y>-1.36&&y<-1.12){float f=(y+1.36)/.24;v=max(v,1.-smoothstep(.0,.05,abs(x)-(1.-f)*.42));}if(y>-1.12&&y<-.86){vec2 f=vec2((fract(g*2.4)-.5)/2.4,y+.99);float r=length(f);v=max(v,1.-smoothstep(.010,.020,min(abs(r-.085),abs(r-.045))));v=max(v,1.-smoothstep(.012,.022,r));}
    c=vec3(.50,.27,.09);a=v*.92;}
  a*=smoothstep(.335,.365,length(p.xy-vec2(.40,-1.02))+(p.z<0.?9.:0.));a*=smoothstep(.02,.05,rang(p)-y);
  return a;}
vec3 mauLong(vec3 p,vec3 h){
  vec3 a=vec3(abs(h.x),h.yz);vec3 c=cB;c=mix(c,cA,smoothstep(.0,.9,h.y)*.32);
  if(uLoai==1||uLoai==4)c=mix(c,cC,smoothstep(.06,-.03,cau(h-vec3(0,-.29,.72),vec3(.29,.17,.24))));
  if(uLoai==2)c=mix(c,cC,smoothstep(.05,-.02,cau(h-vec3(0,-.24,.70),vec3(.30,.21,.28))));
  if(uLoai==3){float m=smoothstep(.05,-.05,h.y+.13-.36*abs(h.x)-.06*sin(abs(h.x)*7.))*step(0.,h.z);c=mix(c,cC,m);}
  if(uLoai==5)c=mix(c,cC,smoothstep(.02,-.02,length(a.xy-vec2(.34,.03))-.325)*step(.2,h.z));
  if(uLoai==6){c=mix(c,cC,smoothstep(.05,-.06,cau(h-vec3(0,-.28,.62),vec3(.46,.22,.42)))*.9);c=mix(c,cB*.62,smoothstep(.06,.0,length(a.xy-vec2(.26,.60))-.07)*.5);}
  if(uLoai==0)c=mix(c,cC,smoothstep(.12,-.2,length((p-vec3(0,-.5,.6))/vec3(.5,.5,.5))-1.)*.0);
  vec3 dam=mix(cB*.22,vec3(.10,.055,.045),.45);
  if(uLoai==8)c=mix(c,cC,smoothstep(.06,-.04,cau(h-vec3(0,-.27,.74),vec3(.27,.20,.30))));
  if(uLoai==9)c=mix(c,cC,smoothstep(.05,-.04,cau(h-vec3(0,-.31,.72),vec3(.50,.27,.34))));
  if(uLoai==10){c=mix(c,cC,smoothstep(.06,-.03,cau(h-vec3(0,-.30,.72),vec3(.34,.20,.26))));c=mix(c,cC,smoothstep(.04,-.04,length((a.xy-vec2(.30,.42))/vec2(1.5,1.))-.075)*step(.2,h.z));
    float v=0.;for(int i=0;i<3;i++){float f=float(i);v=max(v,net(abs(h.y-(.80-f*.135)-.10*cos(h.x*5.)),.034-.004*f)*step(a.x,.30-f*.075));float y=.16-f*.19;v=max(v,net(abs(h.y-y-.30*(a.x-.72)),.036*smoothstep(.60,.80,a.x)));}v=max(v,net(a.x,.026)*step(.44,h.y)*step(h.y,.90));c=mix(c,dam,v*step(-.25,h.z));}
  if(uLoai==11){c=mix(c,cC,smoothstep(.06,-.06,h.y+.24-.10*cos(h.x*3.))*step(0.,h.z));float g=abs(h.x)/.17+abs(h.y-.62)/.20;c=mix(c,cVo2,1.-smoothstep(.92,1.02,g));c=mix(c,cA,1.-smoothstep(.42,.52,g));g=length((a.xy-vec2(.46,.56))/vec2(1.,.8));c=mix(c,cVo2,.75*(1.-smoothstep(.075,.095,g)));}
  if(uLoai==12)c=mix(c,cC,smoothstep(.04,-.04,min(cau(h-vec3(0,-.33,.80),vec3(.40,.27,.36)),length((h.xy-vec2(0,.20))/vec2(.55,1.6))-.17))*step(0.,h.z));
  if(uLoai==13)c=mix(c,cC,smoothstep(.05,-.04,cau(h-vec3(0,-.30,.76),vec3(.30,.22,.30))));
  if(uLoai==14){float m=min(length((a.xy-vec2(.32,.06))/vec2(1.,1.12))-.385,length((h.xy-vec2(0,-.27))/vec2(1.35,.9))-.345);c=mix(c,cC,smoothstep(.02,-.02,m)*step(.1,h.z));}
  if(uLoai==15){c=mix(c,cC,smoothstep(.05,-.03,cau(h-vec3(0,-.25,.72),vec3(.31,.22,.30))));c=mix(c,cC,smoothstep(.03,-.03,length((h.xy-vec2(0,.30))/vec2(.55,1.9))-.16)*step(0.,h.z));vec3 t=a-vec3(.72,.56,-.02);t.xy*=q(2.62+uTai*1.2);c=mix(c,cVo2*.72,smoothstep(.04,.0,cau(t-vec3(0,.34,0),vec3(.21,.42,.12)))*smoothstep(-.05,.10,t.y));}
  if(uLoai==16)c=mix(c,mix(cC,vec3(1.,.56,.60),.55),smoothstep(.02,-.02,length((h.xy-vec2(0,-.17))/vec2(1.38,1.))-.172)*step(.80,h.z));
  // lòng tai
  float e=9.;if(uLoai==1||uLoai==3){vec3 t=a-vec3(.53,.60,-.02);t.xy*=q(.30+uTai);float H=uLoai==3?.70:.54;e=cau(t-vec3(0.,H*.30,.17),vec3(.31*.62,H*.53,.14));if(uLoai==3)c=mix(c,vec3(.17,.09,.07),smoothstep(.40,.52,t.y)*step(.6,h.y));}
  if(uLoai==2){vec3 t=a-vec3(.61,.62,-.04);t.xy*=q(uTai);e=cau(t-vec3(0,0,.15),vec3(.17,.17,.09));}if(uLoai==4){vec3 t=a-vec3(.30,.70,-.06);t.xy*=q(.15+uTai*1.4);e=cau(t-vec3(0,.36,.15),vec3(.125,.40,.10));}
  if(uLoai==8){vec3 t=a-vec3(.70,.66,-.08);t.xy*=q(.35+uTai);e=cau(t-vec3(0,0,.13),vec3(.28,.28,.08));}
  if(uLoai==9||uLoai==13){vec3 t=a-vec3(.80,.26,-.06);t.xy*=q(uLoai==13?1.95+uTai:1.55+uTai);e=cau(t-vec3(0,.24,.10),vec3(.095,.25,.06));}
  if(uLoai==10){vec3 t=a-vec3(.58,.66,-.04);t.xy*=q(uTai);e=cau(t-vec3(0,0,.14),vec3(.155,.155,.08));}
  if(uLoai==12){vec3 t=a-vec3(.40,.72,-.05);t.xy*=q(.18+uTai);e=cau(t-vec3(0,.19,.11),vec3(.095,.25,.07));}
  if(uLoai==14){vec3 t=a-vec3(.92,.08,-.04);t.xy*=q(uTai);e=cau(t-vec3(.02,0,.12),vec3(.175,.195,.07));}
  if(uLoai==16){vec3 t=a-vec3(.52,.66,.05);t.xy*=q(.50+uTai);float k=clamp(t.y/.5,0.,1.);e=cau(vec3(t.x/(1.-.62*k),t.y-.14,t.z-.30*k*k-.10),vec3(.15,.21,.06));}
  c=mix(c,uLoai==3?vec3(1.,.90,.80):vec3(1.,.55,.56),smoothstep(.035,.0,e));
  if(uLoai==6){vec3 t=a-vec3(.80,.10,-.1);t.xy*=q(1.20+uTai);c=mix(c,vec3(1.,.62,.52),smoothstep(.02,-.02,cau(t-vec3(0,.24,.06),vec3(.11,.28,.07)))*.8);}
  // má hồng
  c=mix(c,vec3(1.,.33,.36),(.55+.25*uMa)*smoothstep(.18,.04,length((a.xy-vec2(.63,-.235))/vec2(1.25,.85)))*step(0.,h.z));
  if(h.z>0.){ vec2 u=vec2(a.x-.36,h.y-.03);vec3 toi=vec3(.13,.055,.045);
    if(uMat==1){float y=.115-u.x*u.x*4.6;c=mix(c,toi,net(abs(u.y-y+.05),.030)*step(abs(u.x),.20));}
    if(uMat==2){float y=-.06+u.x*u.x*3.8;c=mix(c,toi,net(abs(u.y-y+.02),.027)*step(abs(u.x),.18));}
    float by=.40+uMayCao-u.x*u.x*1.6+uMay*u.x;if(uMayCao>-.5)c=mix(c,cB*.36,net(abs(u.y-by),.034)*step(abs(u.x),.15));
    if(uMieng==0||uMieng==4){float y0=yMieng();float x=a.x;float y=y0-.045*sin(clamp(x/.115,0.,1.)*PI);if(uMieng==4)y=y0-.02+.022*sin(h.x*42.);if(uLoai!=0&&uLoai!=5)c=mix(c,toi,net(abs(h.y-y),.014)*step(x,uMieng==4?.17:.118));}
    if((uLoai==1||uLoai==4||uLoai==8||uLoai==10||uLoai==13||uLoai==15)&&h.y<-.16)c=mix(c,toi,net(abs(h.x),.011)*step(yMieng()-.01,h.y));}
  return c;}
void main(){
  vec2 f=(gl_FragCoord.xy+uLech-.5*uCo)/uCo.y;vec3 o=vec3(0.,.66,8.2),nhin_=vec3(0,.13,0);vec3 w=normalize(nhin_-o),u=normalize(cross(w,vec3(0,1,0))),v=cross(u,w);vec3 d=normalize(f.x*u+f.y*v+1.98*w);
  float t=5.5;vec2 r;bool trung_=false;for(int i=0;i<170;i++){r=canh(o+d*t);if(r.x<.0007){trung_=true;break;}t+=r.x*.72;if(t>11.)break;}
  if(!trung_){ra=vec4(0);return;}
  vec3 p=o+d*t,n=phap(p),h=trongDau(p);int m=int(r.y+.5);if(uChiDo==1&&!(uDeo==1&&m==12&&gDo||uDeo==2&&(m==12||m==11)&&gDo||uDeo==3&&(m==11||m==15)&&gDo||uDeo==4&&(m==11||m==15||m==9)&&gDo||uDeo==5&&(m==9||m==17)&&gDo||m>=19&&m<=24)){ra=vec4(0);return;}
  if(uChiDo==3&&m<30){ra=vec4(0);return;}
  float hv=1.;vec3 hvMau=vec3(1);if(uChiDo==2){if(m!=3){ra=vec4(0);return;}hv=hoaVan(p,hvMau);if(hv<.004){ra=vec4(0);return;}}
  vec3 c=vec3(1);float bongLang=.35,min_=26.,xuyen=.5;
  if(m==1){c=mauLong(p,h);if(uLoai!=7)n=normalize(n+.030*(vec3(nhieu(p*34.),nhieu(p*34.+7.),nhieu(p*34.+13.))-.5));else{bongLang=.8;min_=60.;}}
  if(m==2)c=mix(cB,cA,.18);
  if(m==3){c=mix(cVo,cVo2,smoothstep(-.35,-1.45,p.y)*.75);float k=nhieu(p*5.);c*=.97+.05*k;for(int i=0;i<6;i++){float a_=float(i)*1.13-2.9;vec3 q0=vec3(sin(a_)*.98,-.80-.34*fract(float(i)*.618),cos(a_)*.96);c=mix(c,cVo2*.80+cVo*.12,.42*(1.-smoothstep(.085,.115,length(p-q0)*(1.+.25*fract(float(i)*.37)))));}bongLang=.75;min_=64.;xuyen=.3;
    { vec2 z=(p.xy-vec2(.40,-1.02))/.25;float w2=.115;float e=9.;vec2 q1=vec2(clamp(z.x,-.62,.62),.62),q3=vec2(clamp(z.x,-.62,.62),-.62);e=min(length(z-q1),length(z-q3));vec2 A=vec2(-.62,-.62),B=vec2(.62,.62);float k2=clamp(dot(z-A,B-A)/dot(B-A,B-A),0.,1.);e=min(e,length(z-A-(B-A)*k2));if(p.z>0.){c=mix(c,vec3(1.,.985,.95),1.-smoothstep(w2+.055,w2+.09,e));c=mix(c,cVo2*.72,1.-smoothstep(w2,w2+.035,e));}}
    float y=p.y-rang(p);float g=atan(p.x,p.z)*6.;float nu=abs(p.x-.66+.05*sin(p.y*31.)+.03*sin(p.y*67.)+(p.y+.5)*.25);if(p.z>0.&&p.y>-.86)c*=1.-.42*net(nu,.010);float n2=abs(p.x+.34+.05*sin(p.y*27.+1.)-(p.y+.5)*.3);if(p.z>0.&&p.y>-.80)c*=1.-.42*net(n2,.009);}
  if(m==4){c=mix(cVo,vec3(1),.45);xuyen=.6;}
  if(m==5){c=mauMat(h,n);bongLang=1.3;min_=180.;xuyen=0.;}
  if(m==6){c=vec3(.50,.10,.11);bongLang=.15;xuyen=.2;} if(m==7){c=vec3(1.,.44,.47);bongLang=.7;} if(m==8){c=vec3(.98,.42,.50);bongLang=1.;min_=70.;}
  if(m==9){c=vec3(1.,.965,.90);bongLang=.6;} if(m==11){c=vec3(.93,.20,.29);if(uDeo==4)c=vec3(.25,.48,.80);if(uLoai==7&&h.y>1.)c=cVo;if(uDeo==2)c=vec3(.93,.95,.98);bongLang=uDeo==4?.12:.7;min_=50.;} if(m==12){c=vec3(.085,.075,.085);bongLang=1.1;min_=90.;if(uLoai==7&&h.y>.7)c=vec3(.6);} if(m==13){c=vec3(1.,.55,.10);bongLang=.9;min_=60.;} if(m==15){c=uDeo==4?vec3(.42,.66,.95):vec3(.72,.10,.19);bongLang=.3;} if(m==16){c=vec3(.62,.88,1.);bongLang=1.6;min_=160.;} if(m==17)c=vec3(1.,.70,.16);
  if(uChiDo==2)c=hvMau;
  if(m==18){c=uLoai==11?mix(cB,cVo2,.55*step(.5,fract(p.y*4.2+.2))):cVo2*.86;bongLang=.45;if(uLoai==12)n=normalize(n+.10*(vec3(nhieu(p*vec3(26.,7.,26.)),nhieu(p*vec3(26.,7.,26.)+7.),nhieu(p*vec3(26.,7.,26.)+13.))-.5));}
  if(m==9&&uLoai==9&&h.y>.5&&!gDo){c=mix(vec3(.62,.48,.38),vec3(.22,.16,.15),smoothstep(.85,1.25,h.y));} if(m==9&&uLoai==13&&!gDo)c=h.y<-.4?cC:mix(vec3(.80,.66,.50),vec3(.52,.38,.28),smoothstep(.95,1.25,h.y));
  if(m==19){vec3 t=h-vec3(0,1.26,-.02);float k=length(t.xz);c=mix(vec3(.97,.84,.56),vec3(.80,.60,.30),.55*net(abs(fract(k*7.5)-.5),.10));c*=.94+.10*nhieu(vec3(atan(t.x,t.z)*34.,k*3.,0.));bongLang=.4;xuyen=.4;}
  if(m==20){c=vec3(.985,.975,.96);float w=atan(h.x,h.z+.04);if(h.y<.92)c*=1.-.10*net(abs(fract(w*4.)-.5),.10);bongLang=.12;} if(m==21){c=vec3(1.,.74,.10);bongLang=1.1;min_=80.;} if(m==22){c=vec3(1.,.72,.20);bongLang=1.5;min_=60.;} if(m==23){c=vec3(.075,.075,.10);bongLang=uDeo==9?2.:.35;min_=uDeo==9?160.:30.;} if(m==24){c=uDeo==10?vec3(.90,.12,.30):vec3(.95,.38,.52);bongLang=1.;min_=80.;}
  if(m>=30){bongLang=.7;min_=60.;xuyen=.2;vec3 b[14]=vec3[14](vec3(1.,.965,.91),vec3(.13,.13,.15),vec3(.90,.24,.24),vec3(.80,.55,.30),vec3(.36,.70,.36),vec3(.78,.81,.86),vec3(.55,.28,.18),vec3(.12,.34,.40),vec3(1.,.56,.68),vec3(.96,.58,.20),vec3(.22,.50,.80),vec3(1.,.80,.24),vec3(.98),vec3(.10,.16,.34));c=b[min(m-30,13)];
    if(m==36&&uMon==8)c=vec3(.86,.42,.26);if(m==35){bongLang=1.3;}if(m==43){bongLang=2.4;min_=140.;c+=vec3(.25,.05,.35)*pow(1.-abs(dot(n,d)),1.);}if(m==40&&uMon==10)c=vec3(.93,.96,1.)-vec3(.70,.48,.18)*net(abs(fract(p.y*7.)-.5),.16);
    if(m==37){vec3 t=p-CHOMON;t.xz*=q(-.28);if(uMon==1){float x=t.x+.27,y=t.y-.10;c=vec3(.10,.17,.26);for(int i=0;i<4;i++){float f=float(i);float hh=.09+.075*f-(i==2?.11:0.);c=mix(c,i==3?vec3(1.,.62,.28):vec3(.35,.80,.86),step(abs(x-f*.15-.05),.045)*step(-.17,y)*step(y,-.17+hh));}xuyen=-1.;}else{c=vec3(.62,.78,.60);float x=t.x;c=mix(c,vec3(.12,.20,.14),step(abs(fract((x-.02)*13.)-.5),.32)*step(0.,x+.02)*step(x,.17)*step(abs(t.y-.225),.045));}}
    if(m==42){vec3 v=normalize(p-(CHOMON+vec3(0,.02,0)));v.xy*=q(.4);v.yz*=q(.35);float ph=1.618,mx=0.,m2=0.;for(int i=0;i<12;i++){float sx=(i&1)==0?1.:-1.,sy=(i&2)==0?1.:-1.;vec3 k=i<4?vec3(0,sx,sy*ph):i<8?vec3(sx,sy*ph,0):vec3(sy*ph,0,sx);float z=dot(v,normalize(k));if(z>mx){m2=mx;mx=z;}else m2=max(m2,z);}c=mix(vec3(.97),vec3(.09,.09,.11),smoothstep(.925,.935,mx));c=mix(c,vec3(.35),(1.-smoothstep(.006,.014,mx-m2))*.9);}
  }
  if(m==14){c=vec3(.025,.06,.085);bongLang=1.4;min_=200.;xuyen=0.;vec2 e=vec2(abs(h.x)-.23,h.y-.10);float g=0.;if(uMat==1)g=net(abs(e.y-.06+e.x*e.x*8.),.026)*step(abs(e.x),.115);else if(uMat==2)g=net(abs(e.y+.03-e.x*e.x*6.),.024)*step(abs(e.x),.11);else{float H=uMat==3?.05:uMat==4?.13:.095;vec2 b=abs(e-vec2(uNhin.x*sign(h.x),uNhin.y)*.5)-vec2(.0,H-.05);g=1.-smoothstep(.055,.072,length(max(b,0.)));}
    float x=abs(h.x);if(uMieng==4)g=max(g,net(abs(h.y+.165-.018*sin(h.x*50.)),.016)*step(x,.12));else if(uHa>.03){float y=h.y+.13;g=max(g,step(y,0.)*(1.-smoothstep(.98,1.06,length(vec2(x/(uRong*.62),y/(uHa*.9))))));}else g=max(g,net(abs(h.y+.16-x*x*4.),.016)*step(x,.09));c=mix(c,vec3(.45,1.,.93),g);xuyen=-g;}
  // ánh sáng: đèn chính ấm, đèn phụ lạnh, đèn viền sau lưng
  c=pow(c,vec3(2.2));vec3 l1=normalize(vec3(-.55,.95,.95)),l2=normalize(vec3(.9,.15,.7)),l3=normalize(vec3(.45,.55,-.95));float ao=khuat(p,n),sh=bong(p+n*.012,l1);
  float nl=dot(n,l1),d1=clamp(nl*.82+.18,0.,1.);d1*=mix(.46,1.,sh);vec3 L=vec3(1.,.955,.87)*2.25*d1+vec3(.62,.76,1.)*.42*clamp(dot(n,l2)*.6+.4,0.,1.)*ao+mix(vec3(.62,.50,.46),vec3(.86,.93,1.05),n.y*.5+.5)*.62*ao;
  vec3 S=c*L*mix(vec3(1.),vec3(1.)-(1.-ao)*vec3(.35,.62,.72),.75);
  if(xuyen>0.){S+=c*vec3(1.,.42,.30)*xuyen*.35*pow(clamp(1.-abs(nl),0.,1.),2.)*sh*ao;}
  float fr=pow(clamp(1.+dot(d,n),0.,1.),3.);vec3 ha=normalize(l1-d);S+=vec3(1.,.97,.92)*bongLang*pow(clamp(dot(n,ha),0.,1.),min_)*sh*.95;vec3 rf=reflect(d,n);float hop=smoothstep(.55,.72,rf.y)*smoothstep(.75,.35,abs(rf.x+.35));S+=vec3(1)*hop*bongLang*.16*ao;
  S+=vec3(1.,.93,.86)*fr*(.55*clamp(dot(n,l3)*.5+.6,0.,1.))*ao*(xuyen>=0.?1.:.3);
  if(xuyen<0.)S+=c*(m==37?.75:1.6);
  S=S*.80;S=(S*(2.51*S+.03))/(S*(2.43*S+.59)+.14);S=pow(clamp(S,0.,1.),vec3(1./2.2));S=mix(vec3(dot(S,vec3(.3,.6,.1))),S,1.06);
  ra=vec4(clamp(S,0.,1.),uChiDo==2?hv:1.);
}
