// Materiais da casa: texturas desenhadas na hora e luz já calculada (arquivos luz-*.png e piso-*.webp)
import * as T from 'three';
let sem = 9; const rnd = () => (sem = (sem * 16807) % 2147483647) / 2147483647;
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const tex = (c, cor = true) => { const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (cor) t.colorSpace = T.SRGBColorSpace; return t; };
const tela = (w, h, f) => { const c = cv(w, h); f(c.getContext('2d'), w, h); return c; };
// relevo (tons de cinza) vira mapa de normais
function relevo(c, forca) {
  const w = c.width, h = c.height, a = c.getContext('2d').getImageData(0, 0, w, h).data, o = cv(w, h), g = o.getContext('2d'), im = g.createImageData(w, h), f = forca / 255;
  for (let y = 0; y < h; y++) { const y0 = ((y + h - 1) % h) * w, y1 = ((y + 1) % h) * w, yw = y * w; for (let x = 0; x < w; x++) { const nx = (a[(yw + (x + w - 1) % w) * 4] - a[(yw + (x + 1) % w) * 4]) * f, ny = (a[(y1 + x) * 4] - a[(y0 + x) * 4]) * f, l = 1 / Math.hypot(nx, ny, 1), i = (y * w + x) * 4; im.data[i] = (nx * l * .5 + .5) * 255; im.data[i + 1] = (ny * l * .5 + .5) * 255; im.data[i + 2] = (l * .5 + .5) * 255; im.data[i + 3] = 255; } }
  g.putImageData(im, 0, 0); return tex(o, false);
}
const grao = (g, w, h, n, a) => { for (let i = 0; i < n; i++) { g.fillStyle = rnd() > .5 ? `rgba(255,255,255,${a * rnd()})` : `rgba(0,0,0,${a * rnd()})`; const s = 1 + rnd() * 3; g.fillRect(rnd() * w, rnd() * h, s, s); } };
const mancha = (g, w, h, n, r, cor) => { for (let i = 0; i < n; i++) { const x = rnd() * w, y = rnd() * h, q = r * (.4 + rnd()); for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) { if (x + dx + q < 0 || x + dx - q > w || y + dy + q < 0 || y + dy - q > h) continue; const d = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, q); d.addColorStop(0, cor(rnd())); d.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = d; g.fillRect(x + dx - q, y + dy - q, 2 * q, 2 * q); } } };
const veio = (g, w, h, cor, n) => { g.lineCap = 'round'; for (let i = 0; i < n; i++) { let x = rnd() * w, y = rnd() * h, a = rnd() * 6.3; g.strokeStyle = cor(rnd()); g.lineWidth = .6 + rnd() * 1.8; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 26; k++) { a += (rnd() - .5) * .7; x += Math.cos(a) * 14; y += Math.sin(a) * 14; g.lineTo(x, y); } g.stroke(); } };
const placas = (w, h, nx, ny, base, junta, f) => tela(w, h, g => { g.fillStyle = junta; g.fillRect(0, 0, w, h); const W = w / nx, Hh = h / ny; for (let j = 0; j < ny; j++) for (let i = -1; i < nx; i++) { const x = i * W + (j % 2) * W / 2; g.fillStyle = base(rnd()); g.fillRect(x + 1.2, j * Hh + 1.2, W - 2.4, Hh - 2.4); if (x + W > w) { g.fillRect(x - w + 1.2, j * Hh + 1.2, W - 2.4, Hh - 2.4); } } f && f(g, w, h); });
const tom = (r, g, b, v) => t => { const k = 1 + (t - .5) * v; return `rgb(${r * k | 0},${g * k | 0},${b * k | 0})`; };
// nome: [tela de cor, metros que ela cobre, aspereza, metal, tela de relevo, força]
// Uma por vez, devolvendo a vez ao navegador entre elas, para a página não travar enquanto abre
export const respira = () => new Promise(r => setTimeout(r));
export async function texturas(camisa) {
  const L = {};
  L.piso = { m: 2.4, r: .34, map: tex(placas(1024, 1024, 2, 4, tom(214, 207, 194, .07), '#a59d8f', (g, w, h) => { mancha(g, w, h, 60, 150, t => `rgba(${t > .5 ? '255,250,240' : '120,108,92'},.10)`); grao(g, w, h, 9000, .06); })) };
  await respira();
  L.corredor = { m: 2.4, r: .36, map: tex(placas(1024, 1024, 2, 8, tom(82, 78, 74, .16), '#2c2a28', (g, w, h) => { mancha(g, w, h, 50, 130, t => `rgba(${t > .5 ? '150,142,132' : '20,18,16'},.12)`); grao(g, w, h, 9000, .07); })) };
  await respira();
  const tabua = tela(1024, 1024, (g, w, h) => { const n = 12, a = h / n; for (let j = 0; j < n; j++) { const o = rnd() * w; for (const k of [-1, 0, 1]) { const x = o + k * w; g.fillStyle = tom(98, 68, 47, .34)(rnd()); g.fillRect(x, j * a, w, a); } g.save(); g.beginPath(); g.rect(0, j * a, w, a); g.clip(); for (let i = 0; i < 46; i++) { g.strokeStyle = `rgba(${rnd() > .4 ? '40,24,14' : '170,124,86'},${.05 + rnd() * .14})`; g.lineWidth = .6 + rnd() * 2; const y = (j + rnd()) * a, q = rnd() * 6; g.beginPath(); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / w * 6.283 * 2 + q) * 3); g.stroke(); } g.restore(); g.fillStyle = 'rgba(15,9,5,.75)'; g.fillRect(0, j * a - 1, w, 2); g.fillRect(o % w - 1, j * a, 2, a); } });
  L.madeiraP = { m: 1.9, r: .42, map: tex(tabua) };
  await respira();
  L.pedra = { m: 3.4, r: .3, map: tex(tela(1024, 1024, (g, w, h) => { g.fillStyle = '#ddd9d1'; g.fillRect(0, 0, w, h); mancha(g, w, h, 60, 130, t => `rgba(${t > .5 ? '255,255,252' : '150,143,133'},.16)`); veio(g, w, h, t => `rgba(120,112,102,${.05 + t * .16})`, 60); g.save(); g.beginPath(); for (const k of [-1, 0, 1]) { g.moveTo(k * w, 0); g.lineTo(k * w + w * .46, 0); g.lineTo(k * w + w * 1.46, h); g.lineTo(k * w + w, h); g.closePath(); } g.clip(); g.fillStyle = '#3b3a3b'; g.fillRect(0, 0, w, h); mancha(g, w, h, 60, 120, t => `rgba(${t > .5 ? '120,118,116' : '14,14,15'},.2)`); veio(g, w, h, t => `rgba(205,200,192,${.04 + t * .15})`, 70); g.restore(); g.strokeStyle = 'rgba(60,56,50,.4)'; g.lineWidth = 2; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(0, i * h / 4); g.lineTo(w, i * h / 4); g.moveTo(i * w / 4, 0); g.lineTo(i * w / 4, h); g.stroke(); } grao(g, w, h, 6000, .06); })) };
  await respira();
  const az = tela(512, 512, g => { g.fillStyle = '#000'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 8; i++) for (let j = 0; j < 2; j++) { const x = i * 64 + 3, y = j * 256 + 3, d = g.createLinearGradient(x, 0, x + 58, 0), k = 200 + rnd() * 55 | 0; d.addColorStop(0, `rgb(${k * .55 | 0},0,0)`); d.addColorStop(.12, `rgb(${k},0,0)`); d.addColorStop(.88, `rgb(${k},0,0)`); d.addColorStop(1, `rgb(${k * .55 | 0},0,0)`); g.fillStyle = d; g.fillRect(x, y, 58, 250); } });
  await respira();
  L.azulejo = { m: .6, r: .16, map: tex(tela(512, 512, g => { g.fillStyle = '#0b0b0c'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 8; i++) for (let j = 0; j < 2; j++) { g.fillStyle = tom(31, 31, 33, .5)(rnd()); g.fillRect(i * 64 + 3, j * 256 + 3, 58, 250); } })), nor: relevo(az, 2.2) };
  const fu = (g, claro) => { const N = 20, s = 1024 / N; for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const r = s * (.10 + .34 * Math.pow(.5 + .5 * Math.sin(i * .9 + Math.sin(j * .63) * 2.2) * Math.cos(j * .63 + i * .31), 1.6)); g.fillStyle = claro; g.beginPath(); g.arc((i + .5) * s, (j + .5) * s, r, 0, 7); g.fill(); } };
  await respira();
  L.perfurado = { m: 2.2, r: .48, me: .35, map: tex(tela(1024, 1024, g => { g.fillStyle = '#3b3b40'; g.fillRect(0, 0, 1024, 1024); grao(g, 1024, 1024, 5000, .05); fu(g, '#0b0b0c'); g.fillStyle = '#111'; g.fillRect(0, 0, 1024, 4); g.fillRect(0, 512, 1024, 3); g.fillRect(0, 0, 4, 1024); g.fillRect(512, 0, 3, 1024); })), nor: relevo(tela(1024, 1024, g => { g.fillStyle = '#fff'; g.fillRect(0, 0, 1024, 1024); g.filter = 'blur(1.5px)'; fu(g, '#400'); }), 1.4) };
  await respira();
  const rip = (g, a, b) => { g.fillStyle = a; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 10; i++) { g.fillStyle = b(rnd()); g.fillRect(i * 51.2 + 7, 0, 38, 512); } };
  await respira();
  L.ripado = { m: .7, r: .55, map: tex(tela(512, 512, g => { rip(g, '#1d1611', tom(134, 98, 66, .22)); g.globalAlpha = .5; for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(${rnd() > .5 ? '60,36,20' : '190,146,104'},.22)`; g.beginPath(); const x = rnd() * 512; g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); } })), nor: relevo(tela(512, 512, g => { g.filter = 'blur(2px)'; rip(g, '#000', () => '#fff'); }), 3) };
  await respira();
  L.concreto = { m: 2.4, r: .8, map: tex(tela(512, 512, (g, w, h) => { g.fillStyle = '#9a958c'; g.fillRect(0, 0, w, h); mancha(g, w, h, 70, 90, t => `rgba(${t > .5 ? '235,230,220' : '70,66,60'},.14)`); grao(g, w, h, 5000, .1); })) };
  await respira();
  const rip2 = (a, b, v) => tex(tela(512, 512, g => { rip(g, a, tom(...b, v)); }));
  L.ripadoB = { m: 1.1, r: .5, map: rip2('#b9b4aa', [226, 221, 211], .05), nor: L.ripado.nor }; await respira();
  L.ripadoP = { m: .7, r: .5, map: rip2('#0c0c0d', [40, 40, 43], .3), nor: L.ripado.nor }; await respira();
  L.adega = { m: 2.5, r: .5, brilho: 1, map: tex(tela(64, 256, (g, w, h) => { const d = g.createLinearGradient(0, 0, 0, h); d.addColorStop(0, '#f7c766'); d.addColorStop(.5, '#dc9331'); d.addColorStop(1, '#8c4f14'); g.fillStyle = d; g.fillRect(0, 0, w, h); })) };
  L.grama = { m: 1.2, r: .95, map: tex(tela(512, 512, (g, w, h) => { g.fillStyle = '#5b8a37'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { g.strokeStyle = tom(96, 142, 58, .7)(rnd()); const x = rnd() * w, y = rnd() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - .5) * 6, y - 4 - rnd() * 7); g.stroke(); } })) }; await respira();
  L.reboco = { m: 2, r: .7, cor: '#eeeae2' }; L.vitrine = { m: 2, r: .8, cor: '#2f2b28' }; L.preto = { m: 1, r: .5, cor: '#1d1d1f' };
  for (const i of [0, 1]) L['camisa' + i] = { m: 1, r: .7, map: tex(camisa(i)), brilho: 1 };
  return L;
}
/* ---------- luz calculada ---------- */
export const U = { tLuz: { value: null }, tPiso: { value: null }, uMax: { value: 3 }, uAlto: { value: 0 }, uSom: { value: .5 }, uRef: { value: 1 }, uAmb: { value: Array.from({ length: 6 }, () => new T.Vector3(1, 1, 1)) }, uSolL: { value: new T.Vector3(-.42, .82, .5).normalize() } };
const branca = new T.DataTexture(new Uint8Array([140, 140, 140, 255]), 1, 1); branca.needsUpdate = true; U.tLuz.value = U.tPiso.value = branca;
const feitas = {};
export async function carregaLuz(modo, max) {
  if (!feitas[modo]) { const ld = new T.TextureLoader(), l = await ld.loadAsync(`luz-${modo}.png`), p = await ld.loadAsync(`piso-${modo}.webp`); l.flipY = p.flipY = false; l.minFilter = l.magFilter = T.NearestFilter; l.generateMipmaps = false; p.generateMipmaps = false; p.minFilter = T.LinearFilter; feitas[modo] = [l, p]; }
  U.tLuz.value = feitas[modo][0]; U.tPiso.value = feitas[modo][1]; U.uMax.value = max[modo];
}
// troca as luzes da biblioteca pela luz calculada; a sombra de quem anda continua viva
const LUZ = `
vec3 geometryPosition = - vViewPosition; vec3 geometryNormal = normal; vec3 geometryViewDir = normalize( vViewPosition ); vec3 geometryClearcoatNormal = vec3( 0.0 );
vec3 iblIrradiance = vec3( 0.0 ), radiance = vec3( 0.0 ), clearcoatRadiance = vec3( 0.0 ); vec3 bk = LUZ_AQUI;
#ifdef USE_SHADOWMAP
float sg = getShadow( directionalShadowMap[ 0 ], directionalLightShadows[ 0 ].shadowMapSize, 1.0, directionalLightShadows[ 0 ].shadowBias, directionalLightShadows[ 0 ].shadowRadius, vDirectionalShadowCoord[ 0 ] );
bk *= mix( uSom, 1.0, max( sg, 1.0 - smoothstep( .02, .3, dot( normal, normalize( ( viewMatrix * vec4( uSolL, 0. ) ).xyz ) ) ) ) );
#endif
vec3 irradiance = bk * PI;`;
const REF = '#include <lights_fragment_maps>\nradiance *= uRef * clamp( dot( bk, vec3( .4 ) ), .04, 1.3 ); iblIrradiance = vec3( 0. );';
const CAB = 'uniform float uMax,uAlto,uSom,uRef; uniform vec3 uSolL; varying vec3 vW;\n#define SOB(p) (1.-.42*uAlto*smoothstep(33.8,35.2,p.x)*(1.-smoothstep(42.2,43.6,p.x))*(1.-smoothstep(10.2,11.2,p.z))*step(p.y,2.7)*step(-1.2,p.y))\n';
export function matArq(d) {
  const m = new T.MeshStandardMaterial({ map: d.map || null, color: d.cor || '#fff', roughness: d.r, metalness: d.me || 0, normalMap: d.nor || null }); if (d.nor) m.normalScale.set(.9, .9);
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = 'attribute vec2 aLuz; varying vec2 vLz; varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLz=aLuz; vW=position;'); s.fragmentShader = 'uniform sampler2D tPiso; varying vec2 vLz;\n' + CAB + s.fragmentShader.replace('#include <lights_fragment_begin>', LUZ.replace('LUZ_AQUI', '(texture2D(tPiso,vLz).rgb*texture2D(tPiso,vLz).rgb*uMax*SOB(vW))')).replace('#include <lights_fragment_maps>', REF).replace('#include <opaque_fragment>', (d.brilho ? 'outgoingLight+=diffuseColor.rgb*.55;\n' : '') + '#include <opaque_fragment>'); };
  m.customProgramCacheKey = () => 'arq' + (d.brilho || 0); return m;
}
// Peças repetidas: cor, aspereza e desenho vêm de uma paleta; a luz, de uma textura com um ponto por vértice
export function matPeca(mats, tCor) {
  const uP = { value: mats.map(q => new T.Vector4(q[0], q[1], q[2], q[3])) }, uQ = { value: mats.map(q => new T.Vector4(q[4], q[5], 0, 0)) }, m = new T.MeshStandardMaterial();
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { uP, uQ, tCor: { value: tCor } });
    s.vertexShader = `attribute float aM; attribute vec2 aI; uniform vec4 uP[${mats.length}]; uniform vec4 uQ[${mats.length}]; uniform sampler2D tCor,tLuz; varying vec4 vC; varying vec3 vR; varying vec3 vB,vO,vW;\n` + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
int nm=int(aM+.5); vC=uP[nm]; vR=vec3(vC.a,uQ[nm].x,uQ[nm].y); vO=position; if(nm<6&&aI.y>=0.){ vec4 q=texelFetch(tCor,ivec2(nm,int(aI.y+.5)),0); vC.rgb=pow(q.rgb,vec3(2.2)); if(nm==0&&q.a>.002) vR.z=7.; }
int nv=int(aI.x+.5)+gl_VertexID; vec3 lz=texelFetch(tLuz,ivec2(nv%1024,nv/1024),0).rgb; vB=lz*lz;`).replace('#include <project_vertex>', '#include <project_vertex>\nvW=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = 'varying vec4 vC; varying vec3 vR,vB,vO;\n' + CAB + `float hs(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);} float ns(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}\n` + s.fragmentShader
      .replace('#include <color_fragment>', `diffuseColor.rgb=vC.rgb; float tp=vR.z;
if(tp>6.5&&tp<7.5){float q=vO.z/.047,w=fwidth(q);float a=abs(fract(q*.5)-.5)*2.;diffuseColor.rgb=mix(vec3(.011),vec3(.86,.84,.8),smoothstep(.5-w,.5+w,a));}
else if(tp>.5&&tp<1.5){float g=ns(vec3(vO.x*5.,vO.y*9.,vO.z*60.)+ns(vO*9.)*2.);diffuseColor.rgb*=.78+.42*g;}
else if(tp>1.5&&tp<2.5){diffuseColor.rgb*=.9+.2*ns(vO*38.);}
else if(tp>2.5&&tp<3.5){diffuseColor.rgb*=.93+.14*ns(vO*150.);}
else if(tp>3.5&&tp<4.5){diffuseColor.rgb*=1.-.28*smoothstep(.09,.0,abs(ns(vW*7.)-.5));}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vR.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vR.y;')
      .replace('#include <lights_fragment_begin>', LUZ.replace('LUZ_AQUI', '(vB*uMax*SOB(vW))')).replace('#include <lights_fragment_maps>', REF + '\nradiance*=1.+1.5*metalnessFactor;')
      .replace('#include <opaque_fragment>', 'if(vR.z>8.5) outgoingLight=vC.rgb*1.6; else if(vR.z>7.5) outgoingLight+=vC.rgb*.22;\n#include <opaque_fragment>');
  };
  return m;
}
// Personagens: luz ambiente do ponto da casa onde ele está (seis direções) + sol com sombra
export function comAmbiente(m, frag = '', vert = '') {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, m.userData.u || {});
    s.vertexShader = 'attribute float aAO; varying float vAO; varying vec3 vP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position; vAO=aAO;' + vert);
    s.fragmentShader = `uniform vec3 uAmb[6]; uniform float uRef; varying float vAO; varying vec3 vP; ${m.userData.cab || ''}\nvec3 ambi(vec3 n){vec3 q=n*n;return q.x*(n.x>0.?uAmb[0]:uAmb[1])+q.y*(n.y>0.?uAmb[2]:uAmb[3])+q.z*(n.z>0.?uAmb[4]:uAmb[5]);}\n` + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n' + frag)
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>\nvec3 am=ambi(normalize((vec4(normal,0.)*viewMatrix).xyz)); irradiance=am*PI*mix(.25,1.,vAO); iblIrradiance=vec3(0.); radiance*=uRef*clamp(dot(am,vec3(.4)),.05,1.3)*vAO;`);
  };
  m.customProgramCacheKey = () => frag + vert; return m;
}
