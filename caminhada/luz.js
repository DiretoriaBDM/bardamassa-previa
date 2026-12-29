// Luz e materiais da caminhada: texturas geradas na placa de vídeo, luz assada (mapas, vértices e sondas), reflexo e sombra viva
import * as T from 'three';
export const U = { uMax: { value: 4 }, uMaxT: { value: 1 }, uTela: { value: new T.Color(0, 0, 0) }, uSol: { value: new T.Vector3(-.5, .74, .46).normalize() }, uSolC: { value: new T.Color(0, 0, 0) }, uLed: { value: 1 }, uNeon: { value: 1 }, uT: { value: 0 }, uOlho: { value: new T.Vector3() },
  tMapa: { value: null }, tMapaT: { value: null }, tVert: { value: null }, tSonda: { value: null }, tCor: { value: null }, tAmbA: { value: null }, tAmbB: { value: null }, uAmbK: { value: 0 }, uAmbF: { value: 1 }, uAmbM: { value: .5 },
  tSomb: { value: null }, uSombM: { value: new T.Matrix4() }, uSombK: { value: .7 }, uPes: { value: Array.from({ length: 4 }, () => new T.Vector4(0, -99, 0, 0)) }, tRef: { value: null }, uRefK: { value: 0 }, uRefY: { value: 0 }, uTelaPx: { value: new T.Vector2(1, 1) }, uCorte: { value: -99 }, uAlto: { value: 0 }, uGol: { value: 0 }, uFundo: { value: new T.Color('#f4f2ee') }, uClaro: { value: 1 }, uNev: { value: new T.Vector4(0, 0, 0, 0) } };
const RUIDO = `float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);} float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);} vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);} float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
/* ---------- texturas ladrilháveis geradas por shader ---------- */
const TEXG = RUIDO + `
uniform int uM; uniform vec2 uTam; in vec2 vU; layout(location=0) out vec4 oA; layout(location=1) out vec4 oB; vec2 PER;
float vn(vec2 p,vec2 per){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 a=mod(i,per),b=mod(i+1.,per);return mix(mix(h21(a),h21(vec2(b.x,a.y)),f.x),mix(h21(vec2(a.x,b.y)),h21(b),f.x),f.y);}
float fb(vec2 p,vec2 per){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*vn(p,per);p*=2.;per*=2.;a*=.5;}return s;}
vec3 vor(vec2 p,vec2 per){vec2 i=floor(p),f=fract(p);float d=9.,d2=9.;float id=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y);vec2 q=mod(i+g,per);vec2 r=g+h22(q+7.)-f;float k=dot(r,r);if(k<d){d2=d;d=k;id=h21(q+3.);}else if(k<d2)d2=k;}return vec3(sqrt(d),sqrt(d2),id);}
float cx(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
vec3 hx(int h){return pow(vec3(float((h>>16)&255),float((h>>8)&255),float(h&255))/255.,vec3(2.2));}
// devolve cor (linear), altura em metros, aspereza, metal
struct S{vec3 c;float h,r,m;};
S laje(vec2 p,vec2 t,vec3 a,vec3 b,float r,float desl){vec2 q=p/t;q.x+=floor(q.y)*desl;vec2 i=floor(q);vec2 per=uTam/t;i=mod(i,per);vec2 f=(fract(q)-.5)*t;float d=cx(f,t*.5-.0012,.002);float n=fb(p*3.,uTam*3.),n2=fb(p*vec2(11.,23.)+9.,uTam*vec2(11.,23.)),k=h21(i+2.);S s;s.c=mix(a,b,smoothstep(.25,.75,n)*.75+k*.25)*(.93+.14*k);s.c*=.94+.12*n2;s.c*=1.-.16*smoothstep(.62,.9,vn(p*260.,uTam*260.));s.h=-.0016*smoothstep(-.0022,.0002,d)+.00012*n2;s.c=mix(s.c,a*.34,smoothstep(-.0014,.0004,d));s.r=r+.10*(n-.5)+.3*smoothstep(-.0014,.0004,d);s.m=0.;return s;}
S tabua(vec2 p,vec2 t,vec3 a,vec3 b,float r){vec2 q=p/t;float col=mod(floor(q.y),uTam.y/t.y);q.x+=h11(col+4.)*3.;float ix=mod(floor(q.x),uTam.x/t.x);vec2 f=(vec2(fract(q.x),fract(q.y))-.5)*t;float d=cx(f,t*.5-.0008,.0014),k=h21(vec2(ix,col)+5.);float o=k*37.;vec2 g=vec2(p.x*2.+o,p.y*46.);vec2 pg=vec2(uTam.x*2.,uTam.y*46.);float w=fb(vec2(p.x*1.5,p.y*7.)+o,vec2(uTam.x*1.5,uTam.y*7.)*64.);float v=fb(g+vec2(0.,w*7.),vec2(4096.)),po=smoothstep(.56,.80,vn(vec2(p.x*22.+o,p.y*420.),vec2(4096.)));S s;s.c=mix(a,b,smoothstep(.2,.8,v))*(.72+.5*k);s.c*=1.-.42*po;s.c*=.86+.26*smoothstep(.3,.7,w);s.h=-.0014*smoothstep(-.0016,.0002,d)-.00016*po+.0001*v;s.c=mix(s.c,a*.18,smoothstep(-.0012,.0004,d));s.r=r+.16*(v-.4)+.12*po;s.m=0.;return s;}
S ripa(vec2 p,float per,float gap,vec3 a,vec3 b,float r,bool lisa){float q=p.x/per,i=mod(floor(q),uTam.x/per),f=(fract(q)-.5)*per,l=.5*(per-gap),d=abs(f)-l,k=h11(i+3.);S s;float v=lisa?.5:fb(vec2(p.x*60.+k*40.,p.y*2.6+k*19.),vec2(4096.));s.c=mix(a,b,v)*(.88+.24*k);float e=smoothstep(-.004,0.,d);s.h=d<0.?-.0025*e*e:-.018;s.c*=d<0.?1.-.35*e*e:.10;s.r=r+.1*(v-.5);s.m=0.;return s;}
S mat(vec2 p){S s;s.c=vec3(.5);s.h=0.;s.r=.6;s.m=0.;
 if(uM==0)return laje(p,vec2(1.2,.6),hx(0xb5afa5),hx(0xc9c4ba),.30,.5);
 if(uM==1)return laje(p,vec2(1.2,.6),hx(0x3f3d3b),hx(0x55524f),.36,.5);
 if(uM==2){float k=fract((p.x+p.y)/uTam.x);float w=abs(k-.5),z=min(w,.5-w)*uTam.x*.7071;bool pr=k<.5;vec3 v=vor(p*80.,uTam*80.),v2=vor(p*170.+3.,uTam*170.);float g1=smoothstep(.44,.30,v.x)*step(pr?.80:.52,v.z),g2=smoothstep(.42,.28,v2.x)*step(pr?.74:.5,v2.z);vec3 ba=pr?hx(0x1d1d1f):hx(0xd9d5cc);vec3 c1=pr?mix(hx(0x8f8c86),hx(0xe2ded5),step(.7,v.z)):mix(mix(hx(0xb1aba0),hx(0xf2efe8),step(.62,v.z)),hx(0x6b6761),step(.93,v.z));vec3 c2=pr?hx(0x56534f):hx(0xbdb7ac);s.c=mix(ba,c2,g2*(pr?.45:.55));s.c=mix(s.c,c1,g1*(pr?.42:.62));s.c*=.95+.1*fb(p*2.,uTam*2.);float ju=smoothstep(.0035,.002,z);s.c=mix(s.c,hx(0x9b9890),ju);s.r=mix(.15+.06*fb(p*4.,uTam*4.),.3,ju);s.m=ju*.8;s.h=-.0002*ju;return s;}
 if(uM==3){vec2 t=vec2(.075,.30);vec2 q=p/t,i=mod(floor(q),uTam/t),f=(fract(q)-.5)*t;float d=cx(f,t*.5-.0012,.004),k=h21(i+1.);s.c=mix(hx(0x0c0c0e),hx(0x17171a),k);s.h=-.004*smoothstep(-.009,.0,d)+(k-.5)*.0012*(f.x+f.y)*30.*.02;s.h+=(h21(i+7.)-.5)*.02*f.x+(h21(i+9.)-.5)*.012*f.y;s.c=mix(s.c,hx(0x060607),smoothstep(-.001,.0006,d));s.r=mix(.10+.05*k,.8,smoothstep(-.001,.0006,d));return s;}
 if(uM==4){float pr=.075;vec2 q=p/pr;q.x+=.5*mod(floor(q.y),2.);vec2 i=mod(floor(q),uTam/pr),f=(fract(q)-.5)*pr;float n=fb(i*.13+3.,vec2(64.)),ra=mix(.007,.030,smoothstep(.32,.68,n));float d=length(f)-ra;s.c=hx(0x4b4b50)*(.9+.2*fb(p*vec2(2.,60.),uTam*vec2(2.,60.)));s.m=.55;s.r=.42;float b=smoothstep(.0012,-.0004,d);s.c=mix(s.c,vec3(.004),b);s.m*=1.-b;s.r=mix(s.r,.9,b);s.h=-.004*smoothstep(.0016,-.0010,d);return s;}
 if(uM==5){float n=fb(p*5.,uTam*5.);s.c=hx(0xe9e5dc)*(.96+.07*n);s.r=.78;s.h=.0003*fb(p*40.,uTam*40.);return s;}
 if(uM==6){s.c=hx(0x232123);s.r=.5;return s;}
 if(uM==7)return ripa(p,.05,.014,hx(0x5d3a20),hx(0x9a6a3c),.5,false);
 if(uM==8){float n=fb(p*vec2(7.,7.),uTam*7.);s.c=hx(0x19191b)*(.9+.2*n);s.r=.52+.1*n;s.h=.00008*fb(p*90.,uTam*90.);return s;}
 if(uM==9)return tabua(p,vec2(1.5,.15),hx(0x38281e),hx(0x725540),.34);
 if(uM==10){float n=fb(p*4.,uTam*4.),v=vn(p*70.,uTam*70.);s.c=mix(hx(0x7f7a72),hx(0x9d978e),n);s.r=.62;s.h=-.0005*smoothstep(.75,.9,v);return s;}
 if(uM==11)return ripa(p,.05,.016,hx(0xd3cec3),hx(0xe6e2d9),.55,true);
 if(uM==12)return ripa(p,.05,.016,hx(0x141416),hx(0x202023),.42,true);
 if(uM==13){float n=fb(p*3.,uTam*3.);s.c=mix(hx(0xb8741a),hx(0xe6a63a),n);s.r=.5;return s;}
 if(uM==14){float n=fb(p*vec2(160.,170.),uTam*vec2(160.,170.)),m=fb(p*3.,uTam*3.);s.c=mix(hx(0x2c5a22),hx(0x7fae4a),n)*(.8+.35*m);s.r=.9;s.h=.012*n;return s;}
 if(uM==15){S q=tabua(p,vec2(3.,.75),hx(0x100d0c),hx(0x2f2724),.34);return q;}
 if(uM==16){float n=fb(p*vec2(6.,6.),uTam*6.);s.c=hx(0x161618)*(.9+.2*n);s.r=.40+.08*n;return s;}
 if(uM==17){vec3 v=vor(p*95.,uTam*95.);float n=fb(p*3.,uTam*3.),m=fb(p*9.,uTam*9.);s.c=mix(hx(0x8c4a20),hx(0xb86f38),n)*(.9+.2*m);float g=smoothstep(.0,.35,v.y-v.x);s.h=.00035*g+.0012*m;s.r=.46-.10*g+.1*(n-.5);return s;}
 if(uM==18)return tabua(p,vec2(3.,.20),hx(0x85603b),hx(0xba8f62),.40);
 if(uM==19){float w=fb(p*2.2,uTam*2.2);float a=abs(fb(p*3.+w*1.6,uTam*3.)-.5)*2.,b=abs(fb(p*7.+w*2.+5.,uTam*7.)-.5)*2.;s.c=mix(hx(0xe9e6df),hx(0xd9d5cc),w);s.c=mix(s.c,hx(0x77736c),smoothstep(.10,.0,a)*.55+smoothstep(.05,.0,b)*.25);s.r=.14;return s;}
 if(uM==20){float a=sin(p.x*2.*3.14159/uTam.x*260.)*sin(p.y*2.*3.14159/uTam.y*260.);s.c=hx(0x3a3a3d)*(.92+.12*a);s.r=.72;s.h=.0002*a;return s;}
 if(uM==21){float n=fb(p*6.,uTam*6.),a=sin(p.x*2.*3.14159/uTam.x*220.)*sin(p.y*2.*3.14159/uTam.y*220.);s.c=hx(0xd39a27)*(.92+.12*n+.05*a);s.r=.7;s.h=.0002*a;return s;}
 if(uM==22){float n=fb(p*4.,uTam*4.);s.c=hx(0xf0ede6)*(.96+.06*n);s.r=.42;return s;}
 return s;}
void main(){vec2 p=vU*uTam;vec2 e=uTam/float(textureSize(tX,0).x);S s=mat(p),a=mat(p+vec2(e.x,0.)),b=mat(p+vec2(0.,e.y));vec2 g=vec2(s.h-a.h,s.h-b.h)/e;vec3 n=normalize(vec3(g,1.));oA=vec4(sqrt(clamp(s.c,0.,1.)),s.m);oB=vec4(n.xy*.5+.5,clamp(s.r,0.03,1.),n.z);}`;
export const TIPO = { piso: [0, 2.4, 2.4], corredor: [1, 2.4, 2.4], pedra: [2, 3.6, 3.6], azulejo: [3, .6, .6], perfurado: [4, 2.4, 2.4], reboco: [5, 2, 2], vitrine: [6, 1, 1], ripado: [7, 1.2, 1.2], preto: [8, 2, 2], madeiraP: [9, 3, 3], concreto: [10, 2, 2], ripadoB: [11, 1.2, 1.2], ripadoP: [12, 1.2, 1.2], adega: [13, 1, 1], grama: [14, 1.5, 1.5], tampo: [15, 3, 1.5], laca: [16, 1, 1], couro: [17, 1, 1], carvalho: [18, 3, 1.2], marmore: [19, 1.5, 1.5], grafite: [20, 1, 1], mostarda: [21, 1, 1], branco: [22, 1, 1] };
export function texturas(R, leve) {
  const r = {}, q = new T.Mesh(new T.PlaneGeometry(2, 2)), c = new T.Scene(), o = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); q.frustumCulled = false; c.add(q); const an = R.capabilities.getMaxAnisotropy();
  const m = new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: { uM: { value: 0 }, uTam: { value: new T.Vector2() }, tX: { value: null } }, vertexShader: 'out vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'precision highp float;uniform sampler2D tX;' + TEXG, depthTest: false, depthWrite: false }); q.material = m;
  for (const k in TIPO) { const [i, x, y] = TIPO[k], n = (k == 'pedra' || k == 'madeiraP' || k == 'piso' ? 2048 : /vitrine|adega|laca|branco/.test(k) ? 256 : /grafite|mostarda|reboco|preto|marmore/.test(k) ? 512 : 1024) >> (leve ? 1 : 0), t = new T.WebGLRenderTarget(n, n, { count: 2, depthBuffer: false, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, anisotropy: Math.min(an, 8) }); m.uniforms.uM.value = i; m.uniforms.uTam.value.set(x, y); m.uniforms.tX.value = { isTexture: true }; const d = new T.DataTexture(new Uint8Array(4), 1, 1); m.uniforms.tX.value = d; m.fragmentShader = m.fragmentShader.replace(/float\(textureSize\(tX,0\)\.x\)|LADO/g, 'LADO'); m.defines = { LADO: n + '.' }; m.needsUpdate = true; R.setRenderTarget(t); R.render(c, o); r[k] = { a: t.textures[0], b: t.textures[1], t: new T.Vector2(x, y) }; }
  R.setRenderTarget(null); return r;
}
/* ---------- trechos comuns ---------- */
export const LUZ = RUIDO + `
uniform float uMax,uMaxT,uLed,uNeon,uT,uAmbK,uAmbF,uAmbM,uSombK,uRefK,uRefY,uCorte,uAlto,uGol,uClaro; uniform vec3 uTela,uSol,uSolC,uOlho,uFundo; uniform samplerCube tAmbA,tAmbB; uniform sampler2D tSomb,tRef; uniform mat4 uSombM; uniform vec4 uPes[4]; uniform vec2 uTelaPx;
vec3 envi(vec3 d,float r){float l=r*(1.7-.7*r)*6.5;vec3 a=textureLod(tAmbA,d,l).rgb;if(uAmbK>.002)a=mix(a,textureLod(tAmbB,d,l).rgb,uAmbK);return a*uAmbF;}
vec2 brdf(float nv,float r){const vec4 c0=vec4(-1.,-.0275,-.572,.022),c1=vec4(1.,.0425,1.04,-.04);vec4 q=r*c0+c1;float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;return vec2(-1.04,1.04)*a+q.zw;}
float ggx(vec3 N,vec3 V,vec3 L,float r){vec3 H=normalize(L+V+vec3(0.,1e-5,0.));float a=r*r,n=max(dot(N,H),0.),l=max(dot(L,H),.08),d=n*n*(a*a-1.)+1.;return min(a*a/(4.*d*d*l*l*(a*4.+2.)+1e-5),12.);}
float sombra(vec3 p,vec3 n){vec4 q=uSombM*vec4(p+n*.02,1.);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(.01)))||any(greaterThan(s.xy,vec2(.99)))||s.z>1.)return 1.;float r=0.,g=h31(p*917.)*6.283;vec2 t=vec2(1./1024.);for(int i=0;i<10;i++){float a=g+float(i)*2.39996,k=sqrt((float(i)+.5)/10.)*6.5;float d=textureLod(tSomb,s.xy+vec2(cos(a),sin(a))*k*t,0.).r;r+=smoothstep(.0,.004,s.z-d-.0012);}return 1.-r*.1;}
float pes(vec3 p){float a=1.;for(int i=0;i<4;i++){vec4 q=uPes[i];if(q.w<=0.)continue;vec3 d=p-q.xyz;float k=dot(d.xz,d.xz)/(q.w*q.w);a*=1.-.62*exp(-k*2.2)*smoothstep(.20,.0,abs(d.y));}return a;}
float baixo(vec3 p){float f=smoothstep(41.6,40.7,p.x)*smoothstep(36.3,37.2,p.x)*smoothstep(11.2,10.4,p.z),h=smoothstep(8.9,9.8,p.z)*smoothstep(11.2,10.4,p.z)*smoothstep(37.4,38.2,p.x)*smoothstep(43.6,42.6,p.x),k=smoothstep(42.1,43.,p.x)*smoothstep(50.8,49.8,p.x)*smoothstep(7.9,8.8,p.z)*smoothstep(13.9,13.,p.z);return 1.-uAlto*.62*max(f,max(h,k))*step(p.y,3.);}
// cor final: difusa pela luz assada, brilho pelo ambiente local
vec3 junta(vec3 c,float r,float m,vec3 N,vec3 V,vec3 E,float occ){float nv=clamp(dot(N,V),.02,1.);vec3 F=mix(vec3(.04),c,m);vec2 b=brdf(nv,r);float le=dot(E,vec3(.3,.59,.11));float so=mix(1.,clamp(le/uAmbM,0.,1.6),.82)*occ;return c*(1.-m)*E+envi(reflect(-V,N),r)*(F*b.x+b.y)*so;}
`;
export const comum = o => ({ ...U, ...o });
/* ---------- pisos e paredes ---------- */
const VA = `in vec2 aLuz;in vec3 aTan;in vec4 aTam;out vec3 vP,vN,vTg;out vec2 vUv,vL;out vec4 vTam;void main(){vP=(modelMatrix*vec4(position,1.)).xyz;vN=normal;vTg=aTan;vUv=uv;vL=aLuz;vTam=aTam;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const FA = `precision highp float;precision highp sampler2D;` + LUZ + `uniform sampler2D tA,tB,tMapa,tMapaT;uniform vec2 uT2;uniform float uEspelho,uEmi,uMin,uFoto,uBev;in vec3 vP,vN,vTg;in vec2 vUv,vL;in vec4 vTam;out vec4 o;
void main(){if(vP.y<max(uCorte,uMin))discard;vec2 u=vUv/uT2;vec4 a=texture(tA,u),b=texture(tB,u);if(uFoto>.5)a.a=0.;vec3 c=a.rgb*a.rgb;vec3 N=normalize(vN+vec3(0.,1e-5,0.)),Tg=normalize(vTg),Bt=cross(N,Tg);vec2 k=b.xy*2.-1.;
vec2 q=vTam.xy*vTam.zw,e=min(q,vTam.zw-q);vec2 sg=vec2(q.x<vTam.z*.5?-1.:1.,q.y<vTam.w*.5?-1.:1.);vec2 be=smoothstep(uBev,.0,e)*sg*.75;k+=be;vec3 n=normalize(Tg*k.x+Bt*k.y+N*sqrt(max(.05,1.-dot(k,k))));vec3 V=normalize(uOlho-vP);
vec3 E=texture(tMapa,vL).rgb;E=E*E*uMax;float tl=texture(tMapaT,vL).r;E+=tl*tl*uMaxT*uTela;E*=mix(1.,sombra(vP,N),uSombK)*pes(vP)*baixo(vP);float r=b.z;
vec3 cor=junta(c,r,a.a,n,V,E,1.);
if(uEspelho>.5&&uRefK>0.&&abs(vP.y-uRefY)<.03&&N.y>.5){vec2 s=gl_FragCoord.xy*uTelaPx;float d=length(uOlho-vP);float l=1.1+r*5.2;vec3 rf=textureLod(tRef,vec2(s.x,1.-s.y)+k*vec2(.05,-.05),l).rgb;float nv=clamp(dot(N,V),.02,1.);vec2 bb=brdf(nv,r*.8);float le=dot(E,vec3(.3,.59,.11));vec3 am=envi(reflect(-V,n),r)*(.04*bb.x+bb.y)*mix(1.,clamp(le/uAmbM,0.,1.6),.82);cor+=(rf*(.05*bb.x+bb.y)*uEspelho-am)*uRefK;}
cor+=c*uEmi;o=vec4(cor,1.);}`;
export function matArq(tx, op = {}) { return new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: comum({ tA: { value: tx.a }, tB: { value: tx.b }, uT2: { value: tx.t }, uEspelho: { value: op.espelho || 0 }, uEmi: { value: op.emi || 0 }, uMin: { value: op.min ?? -99 }, uFoto: { value: op.foto ? 1 : 0 }, uBev: { value: op.bev || .008 } }), vertexShader: VA, fragmentShader: FA }); }
// base da maquete: borda fina de pedra e corpo que se perde no fundo
export const matFrente = () => new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: comum({}), vertexShader: `in vec4 aTam;out vec3 vP,vN;out float vD;void main(){vP=position;vN=normal;vD=aTam.x-position.y;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`, fragmentShader: `precision highp float;` + LUZ + `in vec3 vP,vN;in float vD;out vec4 o;void main(){if(vP.y<uCorte)discard;float w=fwidth(vD);float b=1.-smoothstep(.13-w,.13+w,vD),l=smoothstep(.006+w,.006-w,abs(vD-.134));vec3 f=uFundo;float lado=mix(.93,1.,abs(vN.x));vec3 c=mix(f*mix(.80,.99,smoothstep(.0,3.2,vD))*lado,f,smoothstep(1.2,5.5,vD));c*=1.-.30*exp(-max(vD-.13,0.)*7.);vec3 ped=mix(vec3(.030,.029,.028),vec3(.50,.48,.45),uClaro)*lado*(.9+.2*vn3(vP*90.));c=mix(c,ped,b);c=mix(c,vec3(.62,.42,.15),l*.75);o=vec4(c,0.);}` });
/* ---------- móveis e objetos repetidos ---------- */
const TIPOS = `vec3 detalhe(int t,vec3 p,vec3 c,inout float r,inout vec3 n,vec3 pos){
 if(t==1){vec3 q=vec3(p.x*7.,p.y*7.,p.z*62.);float w=vn3(vec3(p.x*3.,p.y*3.,p.z*9.));float g=vn3(q+vec3(0.,0.,w*6.)),f=vn3(q*vec3(3.,3.,4.));c*=.70+.42*g+.16*f;r+=.10*(g-.5);}
 else if(t==2){float e=.0035;vec3 q=p*150.;float a=vn3(q);n=normalize(n+.13*(vec3(vn3(q+vec3(1.,0.,0.)),vn3(q+vec3(0.,1.,0.)),vn3(q+vec3(0.,0.,1.)))-a));float m=vn3(p*9.);c*=.86+.26*m;r+=.12*(a-.5);}
 else if(t==3){float a=sin(p.x*900.)*sin(p.y*900.)*sin(p.z*900.);c*=.93+.1*vn3(p*60.)+.05*a;}
 else if(t==4){float v=abs(vn3(p*4.+3.*vn3(p*3.))-.5)*2.;float w=smoothstep(.10,.0,v)*.35+smoothstep(.05,.0,abs(vn3(p*11.+vn3(p*5.)*2.)-.5))*.16;c=mix(c,vec3(.30,.29,.28),w);}
 return c;}`;
const VP = `in vec4 aP,aN,iA,iB,iC;in vec2 iL;uniform sampler2D tVert,tSonda,tCor,tMats,tMats2;uniform float uEsc;uniform int uLargV;uniform float uMaxV,uMaxVT;out vec3 vP,vN,vO,vC,vE,vNo;flat out vec4 vM;out float vAO;
void main(){vec3 p=aP.xyz*uEsc,n=normalize(aN.xyz+vec3(0.,1e-5,0.));vO=p;vNo=n;vP=vec3(dot(iA,vec4(p,1.)),dot(iB,vec4(p,1.)),dot(iC,vec4(p,1.)))+(modelMatrix*vec4(0.,0.,0.,1.)).xyz;vN=normalize(vec3(dot(iA.xyz,n),dot(iB.xyz,n),dot(iC.xyz,n))+vec3(0.,1e-5,0.));int m=int(aP.w*32767.+.5);vec4 a=texelFetch(tMats,ivec2(m,0),0);vC=a.rgb;vM=texelFetch(tMats2,ivec2(m,0),0);vM.w=float(m);vAO=aN.w;
if(iL.y>=0.&&m<6){vec4 q=texelFetch(tCor,ivec2(m,int(iL.y)),0);if(q.r+q.g+q.b>0.)vC=pow(q.rgb,vec3(2.2));}
if(iL.x>=0.){int i=int(iL.x)+gl_VertexID;ivec2 c=ivec2(i%uLargV,i/uLargV);vec4 e=texelFetch(tVert,c,0);vE=e.rgb*e.rgb*uMaxV+e.a*e.a*uMaxVT*uTelaV;}
else{int l=int(-iL.x-.5);vec3 w=vN*vN;ivec3 k=ivec3(vN.x<0.?1:0,vN.y<0.?3:2,vN.z<0.?5:4);vec4 x=texelFetch(tSonda,ivec2(k.x,l),0),y=texelFetch(tSonda,ivec2(k.y,l),0),z=texelFetch(tSonda,ivec2(k.z,l),0);vec4 e=x*x*w.x+y*y*w.y+z*z*w.z;vE=(e.rgb*uMaxV+e.a*uMaxVT*uTelaV)*vAO;}
gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const FP = `precision highp float;precision highp sampler2D;` + LUZ + TIPOS + `uniform float uMin;in vec3 vP,vN,vO,vC,vE,vNo;flat in vec4 vM;in float vAO;out vec4 o;
void main(){if(vP.y<max(uCorte,uMin))discard;vec3 N=normalize(vN+vec3(0.,1e-5,0.)),V=normalize(uOlho-vP),c=vC;float r=vM.x,m=vM.y;int t=int(vM.z+.5);if(t==9){o=vec4(c*(uLed*3.4),1.);return;}
c=detalhe(t,vO,c,r,N,vP);vec3 E=vE*mix(1.,sombra(vP,N),uSombK)*mix(1.,pes(vP),.6)*baixo(vP);vec3 cor=junta(c,clamp(r,.05,1.),m,N,V,E,1.);
if(t==8){cor+=c*E*.55+c*vec3(1.,.62,.12)*.10*(.4+uLed);} if(t==10)cor+=c*uNeon;o=vec4(cor,1.);}`;
export function matPeca(mats, largV) {
  const n = mats.length, a = new Float32Array(n * 4), b = new Float32Array(n * 4); mats.forEach((m, i) => { a.set([m[0], m[1], m[2], 1], i * 4); b.set([m[3], m[4], m[5], 0], i * 4); }); const tx = d => { const t = new T.DataTexture(d, n, 1, T.RGBAFormat, T.FloatType); t.needsUpdate = true; return t; };
  return new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: comum({ tMats: { value: tx(a) }, tMats2: { value: tx(b) }, uEsc: { value: 1 }, uLargV: { value: largV }, uMaxV: U.uMax, uMaxVT: U.uMaxT, uTelaV: U.uTela }), vertexShader: 'uniform vec3 uTelaV;precision highp sampler2D;' + VP, fragmentShader: FP });
}
export const LUZS = { TIPOS };
