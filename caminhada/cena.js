// Jornada do cliente: uma cena 3D só, movida pela rolagem. Medidas em metros.
// A casa (casa.json) segue a planta real: Esplanada, curva à esquerda na porta, Geral, Tribuna, à direita até a adega, escada atrás dela e Camarote.
import * as T from 'three';
import { texturas, respira, carregaLuz, matArq, matPeca, comAmbiente, U } from './materiais.js';

const $ = s => document.querySelector(s);
const lim = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, suave = t => t * t * (3 - 2 * t), faixa = (v, a, b) => suave(lim((v - a) / (b - a)));
const cel = matchMedia('(max-width:900px)'), calmo = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- Roteiro: u = telas roladas ---------- */
// [u, metros andados no caminho]
const PASSO = [[0, .9], [1.2, .9], [5, 15.6], [8.9, 32.4], [10.6, 38.4], [11.8, 39.3], [14.7, 51.2], [17.1, 61.2], [20.3, 75.6], [22.4, 75.6]];
const FIM = 22.4, CHEGA = [19.2, 20.5], SERVE = [20.5, 21], PEGA = [21.05, 21.4], GOL = 21.55;
const AREAS = [['Esplanada', 1.9, 2.7], ['Geral', 5.5, 6.4], ['Tribuna', 9.1, 10.2], ['Arquibancada', 10.7, 11.4], ['Camarote', 17.1, 18.5]], VOLTA = 12.2; // da curva até a escada, a parte da adega é da Geral
// Textos presos ao chão (z na Esplanada, x na Geral) e textos em quadro (de u até u). a = nome da área
const TEXTOS = [
  { z: -11.4, a: 1, h: 'Esplanada', p: 'Ao ar livre, com telão externo de cerca de 12 m².' },
  { z: -7.1, h: 'As taças do Galo', p: 'A sala de troféus fica na fachada, e dá para ver da mesa.' },
  { z: -3.6, h: 'Traz o cachorro', p: 'Na Esplanada, os pets são bem-vindos.' },
  { x: 20.9, a: 1, h: 'Geral', p: 'No meio da torcida, com 14 TVs ao redor e as camisas do Galo nas paredes.' },
  { x: 25, h: 'Almoço todo dia', p: 'Das 11h30 às 15h. No sábado é feijoada com samba, e no domingo, buffet premium.' },
  { x: 28.4, h: 'Chopp em dobro', p: 'Happy hour de segunda a sexta, das 16h30 às 19h30. A taça de vinho sai a R$ 19,90.' },
  { x: 31.8, h: 'Tem música', p: 'Sexta à noite e sábado, no almoço e à noite. Segunda é dia de EA FC 27 no telão.' },
  { u: [9.1, 10.6], a: 1, h: 'Tribuna', p: 'De frente para o telão principal, de 150 m².' },
  { u: [10.6, 12.1], a: 1, h: 'Arquibancada', p: 'Um andar abaixo, em degraus de estádio que descem até o telão.' },
  { u: [12.1, 13.3], h: 'Dia de jogo do Galo', p: 'A entrada é por ingresso, e você já escolhe o setor na compra.' },
  { u: [13.3, 14.5], h: 'Adega e espaço kids', p: 'Um de frente para o outro. Até 3 anos não paga, e de 4 a 9 anos paga metade.' },
  { u: [14.5, 16], h: 'Atrás da adega, a escada', p: 'Ela leva ao Camarote, no andar de cima.' },
  { u: [16, 17.1], h: 'Todo jogo é em casa', p: 'Galo, Seleção, ligas da Europa, NBA e NFL.' },
  { u: [17.1, 20.2], a: 1, h: 'Camarote', p: 'No mezanino, com vista exclusiva do telão e 4 TVs só para ele.' }
];
// Câmera: giro e altura em graus, H = metros visíveis na vertical, o = [para a direita da tela, para cima, para perto] a partir do cliente, p = ponto fixo. m = no celular
const CAM = [
  { u: 0, giro: -68, alto: 5, H: 2.5, o: [-.82, 1.24, 0], m: { H: 3.6, o: [.1, 1.72, 0] } },
  { u: 1.1, giro: -76, alto: 9, H: 3.2, o: [-.35, 1.1, 0], m: { H: 3.9, o: [.25, 1.2, 0] } },
  { u: 2.2, giro: -84, alto: 17, H: 6.9, o: [2, .8, 1.2], m: { H: 7.4, o: [.5, .5, 1.4] } },
  { u: 4.3, giro: -92, alto: 17, H: 7.6, o: [2, 1.35, 1.2], m: { H: 7.4, o: [.5, .5, 1.4] } },
  { u: 5.3, giro: -48, alto: 21, H: 7.2, o: [1.2, .9, .4], m: { H: 7.8, o: [.4, .6, .8] } },
  { u: 6.3, giro: 8, alto: 18, H: 6.9, o: [2, .8, .6], m: { H: 7.4, o: [.5, .55, .8] } },
  { u: 8.2, giro: 0, alto: 18, H: 6.9, o: [2, .8, .6], m: { H: 7.4, o: [.5, .55, .8] } },
  { u: 9.6, giro: -48, alto: 27, H: 8.6, o: [2.4, .4, 0], m: { H: 10.2, o: [1.4, -.5, 0] } },
  { u: 11, giro: -72, alto: 33, H: 12, p: [47, -.1, .4], m: { H: 14.4, p: [47, -2.3, .3] } },
  { u: 11.8, giro: -82, alto: 33, H: 11.6, p: [46.4, -.1, 1.4], m: { H: 14, p: [46.4, -2.2, 1] } },
  { u: 12.9, giro: -124, alto: 28, H: 8, o: [1.6, .7, -1.6], m: { H: 9.4, o: [.5, -.2, -1.6] } },
  { u: 13.9, giro: -156, alto: 20, H: 6.8, o: [1, .9, -1.2], m: { H: 8.8, o: [1.5, 0, -1.2] } },
  { u: 14.7, giro: -96, alto: 36, H: 7.6, o: [.2, .8, 0], m: { H: 8.6, o: [0, .1, 0] } },
  { u: 15.3, giro: -34, alto: 21, H: 7.4, o: [-1.2, 1, 0], m: { H: 8.4, o: [-.3, .2, 0] } },
  { u: 16.4, giro: -12, alto: 20, H: 8.2, p: [37.4, 2.2, 11.6], m: { H: 9.6, p: [37, 1.2, 11.8] } },
  { u: 17.5, giro: 20, alto: 22, H: 7.6, o: [.8, .7, -1.2], m: { H: 8.6, o: [.2, -.2, -1] } },
  { u: 19, giro: 24, alto: 20, H: 6.6, o: [1.4, .8, -1.2], m: { H: 7.6, o: [.4, -.1, -.6] } },
  { u: 20.3, giro: -40, alto: 13, H: 5, o: [.7, .9, 0], m: { H: 6, o: [.3, .5, 0] } },
  { u: 21.3, giro: -80, alto: 5, H: 3.9, p: [42.6, 4.55, .16], m: { H: 5.4, p: [42, 4.55, .1] } },
  { u: 22.4, giro: -85, alto: 4, H: 3.7, p: [42.6, 4.6, .16], m: { H: 5.2, p: [42, 4.6, .1] } }
];
// Interligação com o tour 360°: [metros no caminho, foto do tour]
const FOTOS = [[.9, 1], [4, 14], [7.5, 12], [10.5, 11], [13.4, 7], [15.9, 5], [18.2, 102], [19.5, 98], [20.6, 97], [22.4, 85], [23.7, 83], [25.8, 72], [26.8, 71], [27.8, 70], [29, 59], [30.2, 58], [31.2, 52], [32.3, 51], [34.6, 50], [36.8, 33], [38.8, 27], [42.2, 38], [45.6, 39], [48, 45], [50.2, 43], [52.4, 151], [54, 18], [56.8, 17], [58, 16], [59.4, 15], [61, 131], [62.6, 132], [64.4, 133], [66.4, 136], [68.6, 138], [71, 139], [74, 140]];
// lugar de cada foto do tour no caminho: as que não estão no corredor usam o ponto mais próximo
const LUGAR = {1:0.9,3:15.9,5:15.9,7:13.4,9:13.4,11:10.5,12:7.5,14:4,15:59.4,16:58,17:56.8,18:54,19:45.6,20:45.6,21:45.6,22:38.8,23:38.8,24:38.8,25:38.8,26:38.8,27:38.8,28:38.8,29:38.8,30:38.8,31:38.8,32:38.8,33:36.8,34:36.8,35:36.8,36:42.2,37:42.2,38:42.2,39:45.6,43:50.2,45:48,46:42.2,47:34.6,48:34.6,49:34.6,50:34.6,51:32.3,52:31.2,53:32.3,54:31.2,55:31.2,56:31.2,58:30.2,59:29,60:29,61:29,62:29,63:29,64:29,65:29,66:27.8,67:27.8,68:27.8,69:27.8,70:27.8,71:26.8,72:25.8,73:25.8,74:25.8,75:25.8,76:25.8,78:23.7,80:23.7,81:23.7,82:23.7,83:23.7,85:22.4,86:22.4,87:22.4,88:22.4,89:22.4,91:22.4,93:20.6,94:19.5,95:20.6,96:20.6,97:20.6,98:19.5,99:19.5,100:19.5,102:18.2,129:74,130:74,131:61,132:62.6,133:64.4,134:64.4,135:66.4,136:66.4,137:66.4,138:68.6,139:71,140:74,141:74,142:74,143:74,144:74,145:74,146:74,147:74,148:74,149:74,150:74,151:52.4};
// Pontos dourados na cena que abrem a foto do lugar: [posição, visível de u até u, nome, endereço no tour]
const CANTOS = [[[18.3, 1.75, -7.2], 2, 4.4, 'Taças do Galo', 'canto-6'], [[25.6, 2.5, -1.5], 5.9, 8.2, 'Bar e chopeiras', 'canto-0'], [[31.2, 1.85, -1.8], 7, 9.1, 'Camisas do Galo', 'canto-2'], [[31.9, 1.9, 2.75], 7.4, 9.5, 'Palco', 'canto-1'], [[53, 3.6, 0], 10.4, 12, 'Telão de 150 m²', 'arquibancada'], [[38.4, 1.9, 12.2], 13, 14.5, 'Adega', 'canto-4'], [[45.6, 1.5, 11.6], 12.8, 15.4, 'Espaço kids e arcade', 'canto-5']];

/* ---------- Cena ---------- */
const T0 = performance.now(), MARCAS = [], marca = n => MARCAS.push(`${n} ${Math.round(performance.now() - T0)}`);
const palco = $('#palco'); let R;
try { R = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); } catch (e) { semTresD(); throw e; }
function semTresD() { $('#viagem').style.height = '100svh'; $('.dica').remove(); $('#abre p').textContent = 'Seu navegador não abre a cena em 3D, mas a mesa está pronta aqui embaixo.'; $('#carga').remove(); }
palco.prepend(R.domElement); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.toneMapping = T.NeutralToneMapping;
const cena = new T.Scene(), cam = new T.PerspectiveCamera(16, 1, 1, 160), V3 = (x, y, z) => new T.Vector3(x, y, z);
const sol = new T.DirectionalLight('#fff', 4), contra = new T.DirectionalLight('#ffdca6', 0); sol.castShadow = true; sol.shadow.mapSize.set(cel.matches ? 1024 : 2048, cel.matches ? 512 : 1024); sol.shadow.bias = -.0008; sol.shadow.normalBias = .012; sol.shadow.radius = 5;
Object.assign(sol.shadow.camera, { left: -5.6, right: 5.6, top: 2.8, bottom: -2.8, near: 1, far: 24 }); cena.add(sol, sol.target, contra, contra.target);
{ const e = new T.Scene(), g = new T.BoxGeometry(1, 1, 1), p = (x, y, z, w, h, d, k) => { const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: new T.Color(k, k * .97, k * .9), side: T.DoubleSide })); m.position.set(x, y, z); m.scale.set(w, h, d); e.add(m); };
  p(0, 0, 0, 20, 20, 20, .34); p(0, -9.8, 0, 20, .2, 20, .2); p(0, 9, 0, 11, .2, 5, 7); p(-9, 2.5, 2, .2, 7, 4, 5); p(9, 3, 4, .2, 6, 2, 6); p(2, 3, 9, 6, 1.2, .2, 5); const pm = new T.PMREMGenerator(R); cena.environment = pm.fromScene(e, .025).texture; }

const barra = $('#carga b'), prog = v => barra && (barra.style.width = v + '%'); prog(8);
// a geometria vem em dois arquivos (casa-1 e casa-2), baixados juntos com a descrição da casa
const baixados = [0, 0, 0], baixa = async (u, k) => { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); const rd = r.body && r.body.getReader(); if (!rd) return r.json(); const l = []; for (;;) { const { done, value } = await rd.read(); if (done) break; l.push(value); baixados[k] += value.length; prog(8 + 60 * Math.min(1, (baixados[0] + baixados[1] + baixados[2]) / 4.2e6)); } return JSON.parse(await new Blob(l).text()); };
const [J, [b1], [b2]] = await Promise.all(['casa.json', 'casa-1.json', 'casa-2.json'].map(baixa)); marca('baixou');
const by = new Uint8Array((b1.length + b2.length) / 4 * 3); let nb = 0; for (const b of [b1, b2]) { const bs = atob(b); for (let i = 0; i < bs.length; i++) by[nb++] = bs.charCodeAt(i); await respira(); } const B = by.buffer; const le = (Tp, [o, n]) => new Tp(B, o, n);
const imagem = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
const [logoI, arteI, escI] = await Promise.all([imagem('logo-branco.png'), imagem('arte-esplanada.jpg'), imagem('escudo-galo.webp'), document.fonts.load('900 100px "Big Shoulders Display"').catch(() => { }), document.fonts.load('400 16px "Space Grotesk"').catch(() => { })]); prog(74);
const tela = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
const logoT = new T.Texture(logoI); logoT.colorSpace = T.SRGBColorSpace; logoT.anisotropy = 8; logoT.needsUpdate = true;
const logoCor = cor => { const c = document.createElement('canvas'); c.width = logoI.width; c.height = logoI.height; const g = c.getContext('2d'); g.drawImage(logoI, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = cor; g.fillRect(0, 0, c.width, c.height); return c; };

/* ---------- Casa ---------- */
// 0 = casa, 1 = mezanino do Camarote, 2 = parede do fundo do Camarote, 3 e 4 = a mesma gente, antes e depois do gol, 5 = fachada depois da porta
const casa = Array.from({ length: 6 }, () => new T.Group()); cena.add(...casa);
const camisa = i => { const c = document.createElement('canvas'); c.width = 512; c.height = 578; const g = c.getContext('2d'), w = 512, h = 578, d = g.createRadialGradient(w / 2, h * .42, 40, w / 2, h / 2, 400); d.addColorStop(0, '#ffd874'); d.addColorStop(1, '#b97e1c'); g.fillStyle = d; g.fillRect(0, 0, w, h);
  g.shadowColor = 'rgba(40,22,0,.55)'; g.shadowBlur = 26; g.shadowOffsetY = 10; const p = new Path2D('M176 78 L66 128 L104 236 L146 218 L146 500 L366 500 L366 218 L408 236 L446 128 L336 78 Q256 128 176 78Z'); g.fillStyle = '#f3f0ea'; g.fill(p); g.shadowColor = 'transparent'; g.save(); g.clip(p);
  if (!i) { g.fillStyle = '#151517'; for (let x = 50; x < w; x += 72) g.fillRect(x, 0, 36, h); } const s = g.createLinearGradient(100, 0, 420, 0); s.addColorStop(0, 'rgba(0,0,0,.3)'); s.addColorStop(.3, 'rgba(0,0,0,0)'); s.addColorStop(.75, 'rgba(0,0,0,0)'); s.addColorStop(1, 'rgba(0,0,0,.34)'); g.fillStyle = s; g.fillRect(0, 0, w, h); g.restore();
  g.strokeStyle = i ? '#151517' : '#c4933d'; g.lineWidth = 9; g.stroke(new Path2D('M178 80 Q256 130 334 80')); g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 2; g.stroke(p); return c; };
marca('dados'); const TX = await texturas(camisa), lados = {}; marca('texturas'); prog(80);
const frenteM = new T.MeshBasicMaterial({ toneMapped: false });
for (const [m, g, ox, oy, oz, ux, uy, uz, vx, vy, vz, u0, v0, uu, uv, vu, vv, lx, ly, lw, lh] of J.arq) {
  const k = m + g, L = lados[k] = lados[k] || { m, g, p: [], n: [], u: [], l: [], i: [] }, b = L.p.length / 3, n = V3(ux, uy, uz).cross(V3(vx, vy, vz)).normalize(), e = (TX[m] || {}).m || 1, [W, H] = J.lm;
  for (const [a, c] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { L.p.push(ox + a * ux + c * vx, oy + a * uy + c * vy, oz + a * uz + c * vz); L.n.push(n.x, n.y, n.z); L.u.push((u0 + a * uu + c * vu) / e, (v0 + a * uv + c * vv) / e); L.l.push((lx + .5 + a * (lw - 1)) / W, (ly + .5 + c * (lh - 1)) / H); }
  L.i.push(b, b + 1, b + 2, b, b + 2, b + 3);
}
for (const k in lados) { const L = lados[k], g = new T.BufferGeometry(), at = (n, a, q) => g.setAttribute(n, new T.Float32BufferAttribute(a, q)); at('position', L.p, 3); at('normal', L.n, 3); at('uv', L.u, 2); at('aLuz', L.l, 2); g.setIndex(L.i); const o = new T.Mesh(g, L.m == 'frente' ? frenteM : matArq(TX[L.m])); o.receiveShadow = L.m != 'frente'; o.frustumCulled = false; casa[L.g].add(o); }
// peças repetidas
const nI = J.inst.reduce((a, i) => a + i.q, 0), corD = new Uint8Array(6 * nI * 4); let li = 0;
const mods = J.mod.map(m => { const p = new T.BufferAttribute(Float32Array.from(le(Int16Array, m.p), v => v / 32767 * m.e), 3), mt = le(Uint8Array, m.m); return { p, n: new T.BufferAttribute(le(Int8Array, m.no), 3, true), m: new T.BufferAttribute(Float32Array.from(mt), 1), i: new T.BufferAttribute(le(m.l ? Uint32Array : Uint16Array, m.i), 1), v: m.v }; });
const tCor = new T.DataTexture(corD, 6, nI), peca = matPeca(J.mats, tCor), zonas = [[], [], []], zona = x => x < 19.6 ? 0 : x < 34 ? 1 : 2, m4 = new T.Matrix4();
for (const I of J.inst) {
  const q = mods[I.m], M = le(Float32Array, I.M), C = I.c && le(Uint8Array, I.c), por = {};
  for (let k = 0; k < I.q; k++) { let ln = -1;
    if (C && C.subarray(k * 24, k * 24 + 24).some(v => v)) { corD.set(C.subarray(k * 24, k * 24 + 24), li * 24); ln = li++; } const z = I.g ? 9 : J.mod[I.m].n == 'fixo' ? 9 : zona(M[k * 12 + 3]); (por[z] = por[z] || []).push([k, ln]); }
  for (const z in por) { const l = por[z], g = new T.BufferGeometry(); g.setAttribute('position', q.p); g.setAttribute('normal', q.n); g.setAttribute('aM', q.m); g.setIndex(q.i); const a = new Float32Array(l.length * 2), o = new T.InstancedMesh(g, peca, l.length);
    l.forEach(([k, ln], i) => { a[i * 2] = I.o + k * q.v; a[i * 2 + 1] = ln; const e = M.subarray(k * 12, k * 12 + 12); m4.set(e[0], e[1], e[2], e[3], e[4], e[5], e[6], e[7], e[8], e[9], e[10], e[11], 0, 0, 0, 1); o.setMatrixAt(i, m4); }); g.setAttribute('aI', new T.InstancedBufferAttribute(a, 2)); o.receiveShadow = true; o.frustumCulled = false; casa[I.g].add(o); if (z < 9) zonas[z].push(o); }
}
tCor.minFilter = tCor.magFilter = T.NearestFilter; tCor.needsUpdate = true;
// vidros
const vidro = new T.MeshStandardMaterial({ color: '#dfe6e2', transparent: true, opacity: .1, roughness: .04, metalness: .3, depthWrite: false, side: T.DoubleSide, envMapIntensity: 1.6 });
for (const gr of [0, 1, 5]) { const p = [], ix = []; J.vid.filter(v => v[9] == gr).forEach(([x, y, z, a, b, c, d, e, f], i) => { p.push(x, y, z, x + a, y + b, z + c, x + a + d, y + b + e, z + c + f, x + d, y + e, z + f); ix.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); }); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); const o = new T.Mesh(g, vidro); o.renderOrder = 2; o.frustumCulled = false; casa[gr].add(o); }

/* ---------- Jogo nos telões ---------- */
const JW = cel.matches ? 768 : 1280, JH = JW * .53 | 0, jg = document.createElement('canvas'); jg.width = JW; jg.height = JH; const tg = jg.getContext('2d'), telaTx = new T.CanvasTexture(jg); telaTx.colorSpace = T.SRGBColorSpace; telaTx.anisotropy = 8; telaTx.generateMipmaps = false; telaTx.minFilter = T.LinearFilter;
const tvc = document.createElement('canvas'); tvc.width = 480; tvc.height = 254; const tvg = tvc.getContext('2d'), tvTx = new T.CanvasTexture(tvc); tvTx.colorSpace = T.SRGBColorSpace; tvTx.anisotropy = 4; // as TVs usam uma cópia menor, sem serrilhado
const campo = document.createElement('canvas'); campo.width = JW; campo.height = JH; { // gramado e arquibancada, desenhados uma vez
  const g = campo.getContext('2d'), k = JW / 1280; g.scale(k, k); let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; let d = g.createLinearGradient(0, 0, 0, 210); d.addColorStop(0, '#0e0d10'); d.addColorStop(1, '#2b2830'); g.fillStyle = d; g.fillRect(0, 0, 1280, 215);
  for (let i = 0; i < 2600; i++) { const y = 14 + r() * 176, q = 3 + y / 60; g.globalAlpha = .35 + y / 330; g.fillStyle = ['#f3f0ea', '#17171a', '#8b857c', '#f3f0ea', '#c4933d', '#6b4a35'][r() * 6 | 0]; g.beginPath(); g.arc(r() * 1280, y, q * .6, 0, 7); g.fill(); } g.globalAlpha = 1;
  g.fillStyle = '#141416'; g.fillRect(0, 188, 1280, 30); g.fillStyle = '#f3f0ea'; g.font = '800 20px "Big Shoulders Display",sans-serif'; g.textBaseline = 'middle'; for (let i = 0; i < 9; i++) { g.globalAlpha = .85; g.drawImage(logoI, 30 + i * 146, 190, 50, 25); } g.globalAlpha = 1;
  g.save(); g.beginPath(); g.rect(0, 216, 1280, 470); g.clip(); for (let i = -9; i < 9; i++) { g.fillStyle = i & 1 ? '#3c8f42' : '#46a14c'; g.beginPath(); g.moveTo(640 + i * 105, 210); g.lineTo(640 + (i + 1) * 105, 210); g.lineTo(640 + (i + 1) * 190, 690); g.lineTo(640 + i * 190, 690); g.fill(); }
  d = g.createLinearGradient(0, 216, 0, 680); d.addColorStop(0, 'rgba(0,30,0,.32)'); d.addColorStop(.5, 'rgba(255,255,200,.07)'); d.addColorStop(1, 'rgba(0,20,0,.3)'); g.fillStyle = d; g.fillRect(0, 216, 1280, 470);
  g.strokeStyle = 'rgba(255,255,255,.88)'; g.lineWidth = 4; const l = (...p) => { g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); }; l([0, 246], [1240, 246], [1330, 690]); l([1240, 300], [965, 300], [990, 520], [1296, 520]); l([1252, 345], [1120, 345], [1136, 455], [1280, 455]); g.beginPath(); g.ellipse(250, 430, 150, 74, 0, 0, 7); g.stroke(); l([214, 246], [150, 690]); g.beginPath(); g.ellipse(978, 410, 36, 62, 0, 1.75, 4.55); g.stroke(); g.restore();
  g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 1; for (let i = 0; i <= 11; i++) l([1184 + i * 6, 292 + i * 1], [1196 + i * 6, 398 + i * 3]); for (let i = 0; i <= 9; i++) l([1184 + i * 1.4, 292 + i * 12], [1262, 302 + i * 13]); g.strokeStyle = '#fff'; g.lineWidth = 7; l([1188, 404], [1184, 290], [1262, 303], [1278, 440]);
}
const TIME = Array.from({ length: 14 }, (_, i) => ({ t: i % 2, x: 160 + (i * 197) % 900, y: 290 + (i * 131) % 300, f: i * 1.7, p: ['#8a5636', '#c98f68', '#5a3724'][i % 3] }));
function jogador(x, y, s, p, k) {
  tg.fillStyle = 'rgba(0,25,0,.32)'; tg.beginPath(); tg.ellipse(x + 7 * s, y, 15 * s, 4.5 * s, 0, 0, 7); tg.fill(); const q = Math.sin(k), c = p.t ? '#3a3a3e' : '#17171a'; tg.lineCap = 'round';
  for (const l of [1, -1]) { tg.strokeStyle = p.p; tg.lineWidth = 6 * s; tg.beginPath(); tg.moveTo(x, y - 22 * s); tg.lineTo(x + q * l * 7 * s + 2 * s, y - 12 * s); tg.stroke(); tg.strokeStyle = p.t ? '#e8e4dc' : '#17171a'; tg.beginPath(); tg.moveTo(x + q * l * 7 * s + 2 * s, y - 12 * s); tg.lineTo(x + q * l * 11 * s - 2 * s, y - 2 * s); tg.stroke(); }
  tg.strokeStyle = p.p; tg.lineWidth = 4.5 * s; for (const l of [1, -1]) { tg.beginPath(); tg.moveTo(x, y - 42 * s); tg.lineTo(x - q * l * 9 * s, y - 31 * s); tg.stroke(); }
  tg.fillStyle = c; tg.beginPath(); tg.roundRect(x - 7.5 * s, y - 30 * s, 15 * s, 10 * s, 3 * s); tg.fill(); tg.fillStyle = p.t ? '#a5a19a' : '#f3f0ea'; tg.beginPath(); tg.roundRect(x - 8.5 * s, y - 49 * s, 17 * s, 21 * s, 5 * s); tg.fill(); if (!p.t) { tg.fillStyle = '#121214'; for (const d of [-5.5, 0, 5.5]) tg.fillRect(x + (d - 1.4) * s, y - 48 * s, 2.8 * s, 19 * s); }
  tg.fillStyle = p.p; tg.beginPath(); tg.arc(x, y - 56 * s, 6.2 * s, 0, 7); tg.fill(); tg.fillStyle = '#1a1210'; tg.beginPath(); tg.arc(x - .6 * s, y - 58 * s, 6.2 * s, 3.1, 6.4); tg.fill();
}
function desenhaJogo(t, festa) {
  tg.setTransform(1, 0, 0, 1, 0, 0); tg.drawImage(campo, 0, 0); const k = JW / 1280; tg.setTransform(k, 0, 0, k, 0, 0);
  const c = festa ? 1 : (t * .13) % 1, bx = mix(250, 1215, c), by = mix(470, 372, c) - Math.abs(Math.sin(c * 9)) * 50 * (1 - c);
  TIME.map(p => ({ p, X: p.x + Math.sin(t * .7 + p.f) * 60 + c * 110, Y: p.y + Math.cos(t * .5 + p.f) * 24 })).sort((a, b) => a.Y - b.Y).forEach(({ p, X, Y }) => jogador(X, Y, .62 + Y / 620, p, t * 9 + p.f));
  tg.fillStyle = 'rgba(0,25,0,.3)'; tg.beginPath(); tg.ellipse(bx + 4, mix(478, 410, c), 9, 3, 0, 0, 7); tg.fill(); tg.fillStyle = '#fff'; tg.beginPath(); tg.arc(bx, by, 8, 0, 7); tg.fill(); tg.strokeStyle = '#333'; tg.lineWidth = 1.5; tg.stroke();
  if (festa) { tg.fillStyle = 'rgba(10,10,11,.66)'; tg.fillRect(0, 0, 1280, 680); tg.save(); tg.translate(cel.matches ? 516 : 420, 120); for (let i = 0; i < 18; i++) { tg.fillStyle = i & 1 ? 'rgba(255,255,255,.07)' : 'rgba(196,147,61,.2)'; tg.beginPath(); const a = i / 18 * 6.283 + t * .25; tg.moveTo(0, 0); tg.arc(0, 0, 1200, a, a + .35); tg.fill(); } tg.restore(); tg.fillStyle = '#fff'; tg.textAlign = 'center'; tg.textBaseline = 'middle'; tg.font = `900 ${(cel.matches ? 94 : 228) + Math.sin(t * 7) * 9}px "Big Shoulders Display",Impact,sans-serif`; tg.fillText('GOOOL!', cel.matches ? 516 : 420, cel.matches ? 100 : 122); }
  telaTx.needsUpdate = true; tvg.drawImage(jg, 0, 0, 480, 254); tvTx.needsUpdate = true;
}
const telaM = new T.MeshBasicMaterial({ map: telaTx, toneMapped: false }), tvM = new T.MeshBasicMaterial({ map: tvTx, toneMapped: false }), plano = new T.PlaneGeometry(1, 1);
for (const [x, y, z, w, h, g, gr] of J.telas) { const m = new T.Mesh(plano, tvM); m.scale.set(w, h, 1); m.position.set(x, y + h / 2, z); m.rotation.y = g * Math.PI / 180; m.translateZ(.014); casa[gr].add(m); }
{ const { x, k, y0, y1, w } = J.telao, faixaT = (za, zb, mt, n) => { const g = new T.PlaneGeometry(1, 1, n, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const z = mix(za, zb, p.getX(i) + .5); p.setXYZ(i, x - k * z * z, mix(y0, y1, p.getY(i) + .5), z); } g.computeBoundingSphere(); const m = new T.Mesh(g, mt); casa[0].add(m); };
  faixaT(-w / 2 + 1.15, w / 2 - 1.15, telaM, 40); const lt = tela(256, 1792, (g, W, H) => { g.fillStyle = '#0b0b0c'; g.fillRect(0, 0, W, H); for (let i = 0; i < 9; i++) g.drawImage(logoI, 38, 28 + i * 197, 180, 90); }), lm = new T.MeshBasicMaterial({ map: lt, toneMapped: false }); faixaT(-w / 2, -w / 2 + 1.15, lm, 3); faixaT(w / 2 - 1.15, w / 2, lm, 3); }
{ const t = new T.Texture(arteI); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; const m = new T.Mesh(plano, new T.MeshBasicMaterial({ map: t, toneMapped: false })); m.scale.set(1.93, 2.53, 1); const [ax, ay, az, ag] = J.arte; m.position.set(ax, ay, az); m.rotation.y = ag * Math.PI / 180; m.translateZ(.004); casa[5].add(m); }
marca('casa'); await respira();
// medalhas das chopeiras com a logo
{ const mm = new T.MeshBasicMaterial({ map: new T.CanvasTexture(logoCor('#141416')), transparent: true }); mm.map.colorSpace = T.SRGBColorSpace; mm.map.anisotropy = 8; const im = new T.InstancedMesh(plano, mm, 6), o = new T.Object3D(); [[25.6, -1.5]].forEach(([x, z], k) => { for (let i = 0; i < 6; i++) { o.position.set(x - .62 + i * .248, 1.917, z + .127); o.rotation.x = -.209; o.scale.set(.074, .0372, 1); o.updateMatrix(); im.setMatrixAt(k * 6 + i, o.matrix); } }); im.frustumCulled = false; casa[0].add(im); }
prog(84);

/* ---------- Caminho ---------- */
const CM = J.caminho, [EX0, EX1, EZ0, EZ1, EY0, EY1] = CM.esc;
function trilho(seg, L) { return s => { s = lim(s, 0, L); for (const q of seg) { const c = q[q.length - 1]; if (s <= c + 1e-6) { const t = s / Math.max(c, 1e-6); if (!q[0]) return [mix(q[1], q[3], t), mix(q[2], q[4], t), Math.atan2(q[4] - q[2], q[3] - q[1])]; const a = mix(q[4], q[5], t); return [q[1] + q[3] * Math.cos(a), q[2] + q[3] * Math.sin(a), a + Math.sign(q[5] - q[4]) * Math.PI / 2]; } s -= c; } const q = seg[seg.length - 1]; return [q[3], q[4], Math.atan2(q[4] - q[2], q[3] - q[1])]; }; }
const plano2 = trilho(CM.seg, CM.L);
function chao(s) { if (s >= CM.topo) return EY1; if (s < CM.base) return 0; const [x, z] = plano2(s); if (x > EX1) return x < EX0 ? Math.min(EY0, .19 * (Math.floor((EX0 - x) / .34) + 1)) : 0; return z > EZ0 ? EY0 : Math.min(EY1, EY0 + .2 * (Math.floor((EZ0 - z) * 3) + 1)); }
const chaoS = s => { let a = 0; for (let i = -5; i <= 5; i++) a += chao(s + i * .1); return a / 11; };

/* ---------- Personagens: o cliente (protagonista) e o garçom, com o mesmo esqueleto ---------- */
const OS = ['quadril', 'peito', 'cabeca', 'bE', 'aE', 'bD', 'aD', 'cE', 'pE', 'cD', 'pD'], OM = l => V3(-.006, 1.405, l * .172), DB = l => V3(0, -.70711, l * .70711), QU = l => V3(0, .9, l * .088), JO = l => V3(.008, .488, l * .092), TO = l => V3(-.012, .09, l * .095);
const Xx = V3(), Yy = V3(), Zz = V3();
const baseZ = (m, a, b, z) => { Yy.copy(b).sub(a).normalize(); Zz.copy(z).addScaledVector(Yy, -z.dot(Yy)).normalize(); Xx.crossVectors(Yy, Zz); return m.makeBasis(Xx, Yy, Zz).setPosition(a); };
const escT = new T.Texture(escI); escT.colorSpace = T.SRGBColorSpace; escT.anisotropy = 8; escT.needsUpdate = true;
const PEL = '#c08760', PEL2 = '#a9744c', logoPreto = new T.CanvasTexture(logoCor('#fff')); logoPreto.anisotropy = 8; logoPreto.colorSpace = T.NoColorSpace;
const costas = tela(512, 512, (g, w) => { g.textAlign = 'center'; g.fillStyle = '#121214'; g.fillRect(28, 0, w - 56, 490); g.fillStyle = '#e0b04f'; g.font = '900 122px "Big Shoulders Display",Impact,sans-serif'; g.fillText('MASSA', w / 2, 118); g.font = '900 360px "Big Shoulders Display",Impact,sans-serif'; g.fillText('12', w / 2, 446); });
// estampa por posição na pose de base: gola, punhos, logo no peito, meião listrado, solado
const ESTAMPA_G = {
  camisa: ['#f2e400', .78, `float az=abs(vP.z); float man=dot(vP-vec3(-.006,1.405,sign(vP.z)*.172),vec3(0.,-.70711,sign(vP.z)*.70711)); float pd=length(cross(vP-vec3(-.006,1.405,sign(vP.z)*.172),vec3(0.,-.70711,sign(vP.z)*.70711))); float lz=step(.13,az)*step(pd,.112)*smoothstep(.166-fwidth(man),.166+fwidth(man),man); vec3 pr=vec3(.012);
diffuseColor.rgb*=.94+.06*sin(vP.y*420.)*sin(vP.y*52.+3.*sin(vP.z*38.)); diffuseColor.rgb=mix(diffuseColor.rgb,pr,lz);
if(vP.x>.03){vec2 q=vec2((.113-vP.z)/.076,(vP.y-1.318)/.0383);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.)diffuseColor.rgb=mix(diffuseColor.rgb,pr,texture2D(tLogo,q).a);
vec2 k=vec2((-.045-vP.z)/.05,(vP.y-1.303)/.0665);if(k.x>0.&&k.x<1.&&k.y>0.&&k.y<1.){vec4 e=texture2D(tEsc,k);diffuseColor.rgb=mix(diffuseColor.rgb,e.rgb,e.a);}}
if(vP.x<-.03){vec2 q=vec2(.5+vP.z/.22,(vP.y-1.24)/.1108);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.)diffuseColor.rgb=mix(diffuseColor.rgb,pr,texture2D(tLogo,q).a);}`],
  gola: ['#141416', .8, ''], short: ['#17171a', .72, 'diffuseColor.rgb*=.9+.2*sin(vP.y*900.);'], avental: ['#232327', .85, `diffuseColor.rgb*=.92+.12*sin(vP.y*1100.)*sin(vP.z*1100.); if(vP.x>.02){vec2 q=vec2((.12-vP.z)/.085,(vP.y-.9)/.0428);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.8,.78,.73),texture2D(tLogo,q).a);}`],
  braco: [PEL, .55, ''], mao: [PEL, .55, ''], perna: [PEL, .55, `float w=fwidth(vP.y); float me=1.-smoothstep(.447-w,.447+w,vP.y); float li=smoothstep(.0075+w,.0075-w,abs(vP.y-.422))+smoothstep(.0075+w,.0075-w,abs(vP.y-.396)); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.012),vec3(.86,.84,.79),clamp(li,0.,1.)),me);`],
  tenis: ['#1a1a1d', .6, 'float w=fwidth(vP.y); diffuseColor.rgb=mix(vec3(.84,.82,.77),diffuseColor.rgb,smoothstep(.0245-w,.0245+w,vP.y));']
};
// camisa listrada do cliente, com MASSA 12 nas costas, calça comprida e tênis branco
const ESTAMPA_C = {
  camisa: ['#f1eee7', .78, `float az=abs(vP.z); vec3 om=vec3(-.006,1.405,sign(vP.z)*.172),db=vec3(0.,-.70711,sign(vP.z)*.70711); float man=dot(vP-om,db); float pd=length(cross(vP-om,db)); float mg=smoothstep(-.012,.012,man-.05)*step(.12,az)*step(pd,.12); vec3 pr=vec3(.011);
float q1=atan(vP.z,abs(vP.x-.002)*1.12)*2.7075,q2=vP.x/.05,w1=(fwidth(vP.z)+fwidth(vP.x))*18.,w2=fwidth(q2); float f1=smoothstep(.25-w1,.25+w1,abs(fract(q1)-.5)),f2=smoothstep(.25-w2,.25+w2,abs(fract(q2)-.5)); float li=mix(f1,f2,mg); float lz=step(.13,az)*step(pd,.115)*smoothstep(.18-fwidth(man),.18+fwidth(man),man);
diffuseColor.rgb*=.95+.05*sin(vP.y*420.)*sin(vP.y*52.+3.*sin(vP.z*38.)); diffuseColor.rgb=mix(diffuseColor.rgb,pr,max(1.-li,lz));
if(vP.x>.03){vec2 k=vec2((-.045-vP.z)/.054,(vP.y-1.3)/.072);if(k.x>0.&&k.x<1.&&k.y>0.&&k.y<1.){vec4 e=texture2D(tEsc,k);diffuseColor.rgb=mix(diffuseColor.rgb,e.rgb,e.a);}}
if(vP.x<-.02&&mg<.5){vec2 q=vec2(.5+vP.z/.25,(vP.y-1.075)/.25);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec4 e=texture2D(tCos,q);diffuseColor.rgb=mix(diffuseColor.rgb,e.rgb,e.a);}}`],
  gola: ['#141416', .8, ''], calca: ['#33333a', .78, 'diffuseColor.rgb*=.92+.1*sin(vP.y*700.+vP.z*500.); if(abs(abs(vP.z)-.155)<.0016&&vP.y<.9)diffuseColor.rgb*=.7;'], braco: [PEL2, .55, ''], mao: [PEL2, .55, ''],
  tenis: ['#f2eee6', .55, 'float w=fwidth(vP.y); diffuseColor.rgb=mix(vec3(.93,.91,.87),diffuseColor.rgb*.94,smoothstep(.0245-w,.0245+w,vP.y)); if(vP.x<-.028&&vP.y>.05)diffuseColor.rgb=vec3(.02);']
};
function boneco(partes, ESTAMPA, cores) {
  const ossos = OS.map(n => { const b = new T.Bone(); b.name = n; b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; }), O = Object.fromEntries(ossos.map(b => [b.name, b.matrixWorld])), soltos = {}, matC = {}, gr = new T.Group(), amb = Array.from({ length: 6 }, () => V3(1, 1, 1)), uni = { uAmb: { value: amb }, tLogo: { value: logoPreto }, tEsc: { value: escT }, tCos: { value: costas } };
  O.quadril.setPosition(0, .93, 0); O.peito.setPosition(0, 1.05, 0); O.cabeca.setPosition(0, 1.503, 0);
  for (const [l, s] of [[-1, 'E'], [1, 'D']]) { const o = OM(l), d = DB(l), c = o.clone().addScaledVector(d, .265), w = c.clone().addScaledVector(d, .245), h = V3(1, 0, 0).cross(d); baseZ(O['b' + s], o, c, h); baseZ(O['a' + s], c, w, h); const n = V3(0, 0, -1); baseZ(O['c' + s], QU(l), JO(l), n); baseZ(O['p' + s], JO(l), TO(l), n); }
  const esq = new T.Skeleton(ossos, ossos.map(b => b.matrixWorld.clone().invert()));
  for (const g of partes) {
    const geo = new T.BufferGeometry(), at = (n, a, q, nz) => geo.setAttribute(n, new T.BufferAttribute(a, q, nz)); at('position', Float32Array.from(le(Int16Array, g.p), v => v / 32767 * g.e), 3); at('normal', le(Int8Array, g.no), 3, true); at('aAO', Float32Array.from(le(Uint8Array, g.ao), v => v / 255), 1); geo.setIndex(new T.BufferAttribute(le(Uint16Array, g.i), 1));
    let m, o; if (g.n == 'cabeca') { const cor = [, cores[0], , cores[1], , , , , '#fbf8f2', '#5a3617', '#fdfaf4', '#5a1c18', '#0b0909'], c = new Float32Array(g.v * 3), k = new T.Color(); le(Uint8Array, g.m).forEach((v, i) => k.set(cor[v] || '#f0f').toArray(c, i * 3)); at('color', c, 3); m = new T.MeshStandardMaterial({ vertexColors: true, roughness: .5 }); m.userData = { u: uni }; comAmbiente(m); }
    else { const k = Object.keys(ESTAMPA).find(k => g.n.startsWith(k)), [c, r, f] = ESTAMPA[k]; if (!matC[k]) { matC[k] = new T.MeshStandardMaterial({ color: c, roughness: r }); matC[k].userData = { u: uni, cab: 'uniform sampler2D tLogo,tEsc,tCos;' }; comAmbiente(matC[k], f); } m = matC[k]; }
    if (g.w) { const w = Float32Array.from(le(Uint8Array, g.w)); for (let i = 0; i < w.length; i += 4) { const q = w[i] + w[i + 1] + w[i + 2] + w[i + 3]; for (let k = 0; k < 4; k++) w[i + k] /= q; } at('skinIndex', new Uint16Array(le(Uint8Array, g.j)), 4); at('skinWeight', w, 4); o = new T.SkinnedMesh(geo, m); o.bind(esq, new T.Matrix4()); } else { o = new T.Mesh(geo, m); o.matrixAutoUpdate = false; soltos[g.n] = o; }
    o.castShadow = o.receiveShadow = true; o.frustumCulled = false; gr.add(o);
  }
  cena.add(gr); return { O, soltos, amb, gr, lado: 0, vel: 0, antes: null, amp: 0 };
}
const cli = boneco(J.cliente, ESTAMPA_C, [PEL2, '#1d1310']); await respira(); const gar = boneco(J.garcom, ESTAMPA_G, [PEL, '#2a1a13']); await respira();
// bandeja: um chopp e uma taça de vinho
const band = new T.Group(); cena.add(band); const ambP = Array.from({ length: 6 }, () => V3(1, 1, 1)); const semAO = g => { g.setAttribute('aAO', new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(1), 1)); return g; };
const pc = (g, m, pai, x = 0, y = 0, z = 0) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; pai.add(o); return o; }, torno = (p, n = 40) => semAO(new T.LatheGeometry(p.map(q => new T.Vector2(...q)), n)), comP = (m, f) => { m.userData = { u: { uAmb: { value: ambP } } }; return comAmbiente(m, f); }, mt = (c, o) => comP(new T.MeshStandardMaterial({ color: c, ...o }));
pc(torno([[0, 0], [.25, 0], [.262, .006], [.268, .024], [.262, .027], [.254, .012], [0, .012]], 56), mt('#1b1b1d', { roughness: .55 }), band); pc(semAO(new T.TorusGeometry(.265, .0058, 10, 64).rotateX(Math.PI / 2)), mt('#d3a24a', { metalness: 1, roughness: .22 }), band, 0, .025, 0);
const vidroC = new T.MeshPhysicalMaterial({ color: '#fff', transparent: true, opacity: .2, roughness: .02, metalness: 0, clearcoat: 1, clearcoatRoughness: .02, depthWrite: false, envMapIntensity: 1.8, side: T.DoubleSide });
const chopp = new T.Group(); cena.add(chopp); { const v = pc(new T.LatheGeometry([[0, 0], [.031, 0], [.034, .004], [.037, .06], [.0455, .176], [.0435, .176], [.0352, .06], [.0322, .012], [0, .012]].map(p => new T.Vector2(...p)), 44), vidroC, chopp); v.castShadow = false; v.renderOrder = 4; }
const chG = torno([[0, 0], [.0316, 0], [.0431, 1], [0, 1]]), liq = pc(chG, (() => { const m = new T.MeshStandardMaterial({ color: '#f0a01a', roughness: .08, emissive: '#c96f00', emissiveIntensity: .42 }); return comP(m, 'diffuseColor.rgb*=mix(.72,1.18,vP.y);'); })(), chopp, 0, .0125, 0); liq.castShadow = true;
const esp = new T.Group(); chopp.add(esp); { const m = mt('#fffaf0', { roughness: .95 }); pc(torno([[0, 0], [.0432, 0], [.0447, .026], [.044, .034], [.036, .0415], [.02, .043], [0, .0445]]), m, esp); for (let i = 0; i < 16; i++) { const a = i * 2.4, r = .034 * Math.sqrt(i / 16); pc(semAO(new T.SphereGeometry(.0085 + (i % 4) * .0018, 12, 8)), m, esp, Math.cos(a) * r, .04, Math.sin(a) * r).scale.y = .55; } }
{ const n = 24, g = new T.CylinderGeometry(.0449, .0402, .0445 * 1.25, n, 1, true, .15, 1.55), m = new T.Mesh(g, new T.MeshStandardMaterial({ map: new T.CanvasTexture(logoCor('#141416')), transparent: true, roughness: .5, depthWrite: false })); m.position.y = .108; m.renderOrder = 5; m.material.map.colorSpace = T.SRGBColorSpace; chopp.add(m); }
const taca = new T.Group(); taca.position.set(-.055, .012, .105); band.add(taca); { const v = pc(new T.LatheGeometry([[0, .002], [.036, .002], [.0365, .0045], [.008, .009], [.0045, .02], [.004, .085], [.008, .098], [.026, .112], [.0405, .14], [.042, .165], [.0365, .225], [.0355, .225], [.0408, .165], [.039, .141], [.024, .115], [0, .103]].map(p => new T.Vector2(...p)), 44), vidroC, taca); v.castShadow = false; v.renderOrder = 4; pc(torno([[0, .1045], [.012, .1065], [.0245, .1165], [.0385, .1405], [.0405, .16], [0, .1605]]), comP(new T.MeshStandardMaterial({ color: '#5e0c1c', roughness: .06, emissive: '#3d0510', emissiveIntensity: .4 })), taca); }
const jato = pc(semAO(new T.CylinderGeometry(.0062, .0048, 1, 12)), liq.material, cena); jato.castShadow = false;

// Junta (joelho ou cotovelo) entre a e b, dobrando para o lado d
const j1 = V3(), j2 = V3();
function junta(a, b, l1, l2, d) { const e = j1.copy(b).sub(a); let c = e.length(); const m = (l1 + l2) * .9985; if (c > m) { b.copy(a).addScaledVector(e.normalize(), m); c = m; } else e.normalize(); const k = (c * c + l1 * l1 - l2 * l2) / (2 * c), h = Math.sqrt(Math.max(0, l1 * l1 - k * k)), n = j2.copy(d).addScaledVector(e, -d.dot(e)).normalize(); return V3().copy(a).addScaledVector(e, k).addScaledVector(n, h); }
const P = .58, Q = 1.18, q1 = new T.Quaternion(), e1 = new T.Euler(0, 0, 0, 'YXZ'), mA = new T.Matrix4(), UM = V3(1, 1, 1), CIMA = V3(0, 1, 0), MESA = V3(J.mesa[0] - .02, J.mesa[1] + 1.0645, J.mesa[2] + .02);
const gira = (m, p, y, i, r) => m.compose(p, q1.setFromEuler(e1.set(r, y, -i, 'YXZ')), UM), curvaA = (a, b, t) => a + (((b - a + Math.PI) % 6.28319 + 6.28319) % 6.28319 - Math.PI) * t;
// Corpo inteiro: anda sobre um caminho (pl = planta, ch = altura do piso), com o pé travado no chão durante o apoio.
// c = { s, dt, t, pl, ch, para: ângulo final e quanto virar, incl, cabeca: [giro, inclinação], mao(l, ombro, F, D, ciclo) => { m, d, dx, pal } }
function anima(B, c) {
  const { O, soltos } = B, { s, dt, t, pl, ch } = c, chS = q => { let a = 0; for (let i = -4; i <= 4; i++) a += ch(q + i * .1); return a / 9; };
  if (B.antes == null) B.antes = s; const v = (s - B.antes) / Math.max(dt, .001); B.antes = s; B.vel = mix(B.vel, v, lim(dt * 9)); B.amp = mix(B.amp, lim(Math.abs(B.vel) * 1.4), lim(dt * 7)); if (B.vel < -.25) B.lado = mix(B.lado, 1, lim(dt * 7)); else if (B.vel > .05 || c.para) B.lado = mix(B.lado, 0, lim(dt * 7));
  const amp = B.amp, [x, z, a0] = pl(s), dir = B.lado > .5 ? -1 : 1, vira = q => c.para ? curvaA(q, c.para[0], c.para[1]) : q, a = vira(a0) + B.lado * Math.PI, f = s / Q, by = chS(s), F = V3(Math.cos(a), 0, Math.sin(a)), D = V3(-F.z, 0, F.x), rampa = (chS(s + .4) - chS(s - .4)) / .8 * dir * amp;
  const cic = Math.cos(f * 6.2832) * amp, lateral = Math.sin(f * 6.2832) * amp * -.017 * dir, quad = by + .888 - amp * .034 - Math.cos(f * 12.566) * .014 * amp - Math.max(0, -rampa) * .05, incl = (c.incl || 0) + amp * .04 + lim(rampa * .22, -.06, .16), yaw = -a, resp = Math.sin(t * 1.5) * .0035;
  gira(O.quadril, V3(x, quad + .03, z).addScaledVector(D, lateral).addScaledVector(F, -(c.incl || 0) * .2), yaw - cic * .07 * dir, incl * .3, Math.sin(f * 6.2832) * amp * .03); gira(O.peito, V3(0, .12 + resp, 0).applyMatrix4(O.quadril), yaw + cic * .1 * dir + (c.torce || 0), incl, -Math.sin(f * 6.2832) * amp * .02);
  const [hy, hi] = c.cabeca || [0, 0]; gira(O.cabeca, V3(.004, .453, 0).applyMatrix4(O.peito), yaw + hy + Math.sin(t * .6) * .04, incl * .35 - .02 + hi + Math.sin(t * .9) * .015, Math.sin(t * .5) * .02); soltos.cabeca.matrix.copy(O.cabeca);
  for (const [l, sg, i] of [[-1, 'E', 0], [1, 'D', 1]]) {
    const q = ((f + i * .5) % 1 + 1) % 1, r = Q * P / 2; let rel, y, bico = 0; if (q < P) { rel = r - q * Q; y = ch(s + rel + .02); bico = lim((q - P * .72) / (P * .28)) * -.55; } else { const k = (q - P) / (1 - P), e = suave(k), y0 = ch(s - r - .1), y1 = ch(s + mix(r, r + (1 - q) * Q, .9)); rel = mix(-r, r, e); y = mix(y0, y1, lim(k * 1.7)) + Math.sin(k * Math.PI) * (.1 + Math.abs(y1 - y0) * .35); bico = mix(-.55, .3, k); }
    rel *= amp; if (amp < .5) y = mix(ch(s + rel), y, amp * 2); const [fx, fz, fa] = pl(s + rel), aa = vira(fa) + B.lado * Math.PI, lat = l * (.088 + (1 - amp) * .012), pe = V3(fx - Math.sin(aa) * lat, y + .09 - bico * bico * .06, fz + Math.cos(aa) * lat).addScaledVector(F, (1 - amp) * (l * .035));
    const h = V3(0, -.03, l * .088).applyMatrix4(O.quadril), n = V3(0, 0, -1).transformDirection(O.quadril), j = junta(h, pe, .412, .398, F.clone().addScaledVector(D, l * .06)); baseZ(O['c' + sg], h, j, n); baseZ(O['p' + sg], j, pe, n);
    mA.makeTranslation(0.012, -.09, -l * .095); soltos['tenis' + sg].matrix.compose(pe, q1.setFromEuler(e1.set(0, -aa - l * .09, bico * amp * dir, 'YXZ')), UM).multiply(mA);
  }
  const corpo = { x, z, by, a, F, D, f, amp, cic, yaw, W: (p, h, q) => V3(x, h, z).addScaledVector(F, p).addScaledVector(D, q) }; if (c.antesDasMaos) c.antesDasMaos(corpo);
  for (const [l, sg] of [[-1, 'E'], [1, 'D']]) {
    const o = V3(-.006, .355, l * .172).applyMatrix4(O.peito), g = cic * l, solta = { m: V3().copy(o).addScaledVector(F, g * .2 + .045).addScaledVector(D, l * (.072 - Math.max(0, g) * .03)), d: V3().addScaledVector(F, -1).addScaledVector(D, l * .22) }; solta.m.y -= .468 - Math.abs(g) * .05;
    const k = c.mao ? c.mao(l, o, corpo, solta) : solta, m = k.m, j = junta(o, m, .265, .245, k.d), ub = V3().copy(j).sub(o).normalize(), fl = V3().copy(m).sub(j).addScaledVector(ub, -V3().copy(m).sub(j).dot(ub)); if (fl.length() < .02) fl.copy(F); const h = fl.normalize().cross(ub); baseZ(O['b' + sg], o, j, h); baseZ(O['a' + sg], j, m, h);
    const ant = V3().copy(m).sub(j).normalize(), dx = k.dx ? V3().copy(ant).lerp(k.dx, k.kd == null ? 1 : k.kd).normalize() : ant, pal = V3().copy(D).multiplyScalar(-l); if (k.pal) pal.lerp(k.pal, k.kd == null ? 1 : k.kd);
    const zz = V3().crossVectors(dx, pal).normalize(), yy = V3().crossVectors(zz, dx); soltos['mao' + sg].matrix.makeBasis(dx, yy, zz).setPosition(m); B['palma' + sg] = { m: m.clone(), dx, yy };
  }
}
// luz do lugar: seis direções calculadas ao longo do caminho
function ilumina(amb, s) { const S = J.sonda[modoAt], k = lim(s * 2, 0, S.length - 1.001), n = k | 0, w = k - n; for (let i = 0; i < 6; i++) amb[i].set(...[0, 1, 2].map(c => mix(S[n][i][c], S[n + 1][i][c], w))); }
const junto = (a, b, k) => k <= 0 ? a : { m: V3().copy(a.m).lerp(b.m, k), d: V3().copy(a.d).lerp(b.d, k), dx: b.dx, pal: b.pal, kd: k };

/* O cliente acena na chegada, olha a casa no caminho, recebe o chopp e brinda no gol */
const copoMao = V3();
function cliente(s, u, dt, t) {
  const ola = 1 - faixa(u, .7, 1.25), volta = faixa(u, 20.35, 20.95), pega = faixa(u, ...PEGA), gol = faixa(u, 21.45, 21.75), tacas = faixa(u, 1.9, 2.3) * (1 - faixa(u, 4, 4.5)), telao = faixa(u, 10.5, 10.9) * (1 - faixa(u, 11.9, 12.3)), estica = Math.sin(lim((u - PEGA[0]) / (PEGA[1] - PEGA[0])) * Math.PI);
  anima(cli, { s, dt, t, pl: plano2, ch: chao, para: volta > 0 ? [1.62, volta] : null, incl: estica * .16,
    cabeca: [ola * -(.85 + .05 * Math.sin(t * .7)) + tacas * .55 + telao * .35 - volta * (.3 + gol * .45), ola * .03 + gol * -.1],
    mao(l, o, c, solta) {
      if (l < 0) { // esquerda: punho para cima no gol
        const alto = { m: V3().copy(o).addScaledVector(c.F, .1).addScaledVector(c.D, -.17), d: V3().copy(c.D).multiplyScalar(-1).addScaledVector(c.F, .3) }; alto.m.y += .42 + Math.sin(t * 9) * .02; return junto(solta, alto, gol); }
      const ab = Math.sin(t * 6.5), tchau = { m: V3().copy(o).addScaledVector(c.F, -.12 + ab * .05).addScaledVector(c.D, .2), d: V3().copy(c.F).multiplyScalar(-1).addScaledVector(CIMA, -.7).addScaledVector(c.D, .5), dx: V3().copy(CIMA).addScaledVector(c.F, -.1 + ab * .4).normalize(), pal: V3().copy(c.D) }; tchau.m.y += .3;
      if (ola > 0) return junto(solta, tchau, ola);
      const v = lim((u - PEGA[0]) / (PEGA[1] - PEGA[0])); if (v <= 0) return solta; const noCopo = V3().copy(MESA).addScaledVector(c.F, -.1).addScaledVector(c.D, .03); noCopo.y += .1;
      const brinde = V3().copy(o).addScaledVector(c.F, .3).addScaledVector(c.D, mix(-.02, .1, gol)); brinde.y += mix(-.05, .36 + Math.sin(t * 9) * .02, gol); const k1 = suave(lim(v * 2)), k2 = suave(lim(v * 2 - 1));
      const m = V3().copy(solta.m).lerp(noCopo, k1).lerp(brinde, k2); return { m, d: V3().copy(solta.d).lerp(V3(0, -1, 0).addScaledVector(c.D, .5), k1), dx: V3().copy(c.F).addScaledVector(CIMA, .15 * gol).normalize(), pal: V3().copy(c.D).multiplyScalar(-1), kd: k1 };
    } });
  const p = cli.palmaD; copoMao.copy(p.m).addScaledVector(p.dx, .062).addScaledVector(p.yy, .042); copoMao.y -= .085; ilumina(cli.amb, s);
}
/* O garçom tira o chopp no bar da Geral e, no fim, serve a mesa do Camarote */
const PG = [[0, 37.6, 1.6, 40.55, 1.6, 2.95], [1, 40.55, .95, .65, Math.PI / 2, 0, 1.0210176], [0, 41.2, .95, 41.2, .86, .09]], LG = 4.061, planoG = trilho(PG, LG), BX = 25.264, BZ = -.95, planoB = s => [BX + s, BZ, 0], alto3 = () => EY1, baixo = () => 0;
let jeito = '';
function garcom(u, dt, t, sCli) {
  const bar = u > 4.4 && u < 11.3, mesa = u > CHEGA[0] - .3; gar.gr.visible = band.visible = bar || mesa; if (!bar && !mesa) { chopp.visible = jato.visible = false; return; } const novo = bar ? 'bar' : 'mesa'; if (novo != jeito) { jeito = novo; gar.antes = null; gar.vel = gar.amp = gar.lado = 0; }
  const s = bar ? 0 : lim((u - CHEGA[0]) / (CHEGA[1] - CHEGA[0])) * LG, serve = bar ? 0 : faixa(u, ...SERVE), depois = faixa(u, 21.05, 21.4), festa = faixa(u, 21.5, 21.75), perto = bar ? faixa(u, 5.6, 6.3) * (1 - faixa(u, 7.9, 8.6)) : 0;
  anima(gar, { s, dt, t, pl: bar ? planoB : planoG, ch: bar ? baixo : alto3, para: depois > 0 ? [-Math.PI / 2 - .72, depois] : null, incl: serve * .24 * (1 - depois), torce: -serve * .12 * (1 - depois), cabeca: [perto * -1 - depois * .5, -perto * .02],
    antesDasMaos(c) { const servindo = c.W(.43, c.by + 1.335 + Math.sin(c.f * 12.566 + 1) * .008 * c.amp, mix(-.2, -.13, c.amp)); band.position.copy(servindo).lerp(MESA, serve); band.position.y += Math.sin(serve * Math.PI) * .1; band.rotation.set(Math.sin(c.f * 6.2832) * .02 * c.amp, mix(c.yaw, Math.PI / 2, depois), 0, 'YXZ'); band.updateMatrixWorld(); },
    mao(l, o, c, solta) {
      if (l < 0) { const dx = V3().copy(c.F).multiplyScalar(.86).addScaledVector(c.D, -.42).normalize(), m = V3().copy(band.position).addScaledVector(dx, -.075); m.y -= .034; const beira = V3().copy(band.position).addScaledVector(c.F, -.31).addScaledVector(c.D, -.1); beira.y += .035; m.lerp(beira, serve); return junto({ m, d: V3().addScaledVector(c.F, -.2).addScaledVector(CIMA, -1).addScaledVector(c.D, -.45), dx, pal: CIMA }, { ...solta, dx: V3().copy(c.F).multiplyScalar(.3).addScaledVector(CIMA, -1).normalize(), pal: V3().copy(c.D) }, depois); }
      const beira = V3().copy(band.position).addScaledVector(c.F, -.29).addScaledVector(c.D, .13); beira.y += .035; const punho = { m: V3().copy(o).addScaledVector(c.F, .1).addScaledVector(c.D, .16), d: V3().copy(c.D).addScaledVector(c.F, .3) }; punho.m.y += .43 + Math.sin(t * 9 + 1) * .02;
      return junto(junto(solta, { m: beira, d: V3().copy(solta.d).addScaledVector(CIMA, -1), dx: V3().copy(c.F), pal: V3().copy(c.D).multiplyScalar(-1) }, serve * (1 - depois)), punho, festa);
    } });
  ilumina(gar.amb, bar ? 23.6 : 74); ambP.forEach((v, i) => v.copy(gar.amb[i]));
  // chopp: na bandeja até o cliente pegar
  chopp.visible = true; const mao = lim((u - PEGA[0]) / (PEGA[1] - PEGA[0])) >= .5; if (mao) chopp.position.copy(copoMao); else chopp.position.set(0, .012, -.08).applyMatrix4(band.matrixWorld);
  encher(bar ? faixa(u, 5.6, 7.6) : 1, bar);
}
function encher(q, bar) { const h = Math.max(.004, q * .134); liq.scale.y = h; liq.visible = q > .01; const b = .74 + q * .27; esp.position.y = .0125 + h; esp.scale.set(b, .5 + q * .5, b); esp.visible = q > .03; const y = band.position.y + .025 + h; jato.visible = !!bar && q > .002 && q < .985; jato.scale.y = Math.max(.01, 1.555 - y); jato.position.set(25.724, (1.555 + y) / 2, -1.232); }

/* Marcador do protagonista, como num jogo de futebol: aro no chão e seta sobre a cabeça */
const ouroM = new T.MeshBasicMaterial({ color: '#d9a441', transparent: true, depthWrite: false, toneMapped: false }), aro = new T.Mesh(new T.RingGeometry(.35, .415, 56).rotateX(-Math.PI / 2), ouroM), seta = new T.Mesh(new T.ConeGeometry(.115, .17, 4).rotateX(Math.PI), new T.MeshBasicMaterial({ color: '#e3ad48', toneMapped: false })); aro.renderOrder = 1; cena.add(aro, seta);

/* ---------- Confete ---------- */
const NC = calmo ? 0 : 240, conf = new T.InstancedMesh(new T.PlaneGeometry(.06, .095), new T.MeshBasicMaterial({ side: T.DoubleSide, toneMapped: false }), Math.max(1, NC)), co = new T.Object3D(); conf.frustumCulled = false; conf.visible = false; for (let i = 0; i < NC; i++) conf.setColorAt(i, new T.Color(['#f3f0ea', '#c4933d', '#17171a', '#c9c9cc'][i % 4])); cena.add(conf);

/* ---------- Textos na tela ---------- */
// A caminhada e o tour usam o mesmo endereço (#node85). No mesmo site o tour abre por cima; no protótipo, em outra aba.
const TOUR = document.documentElement.dataset.tour, junto360 = !/^https?:/.test(TOUR);
function ligaTour(a, h) { if (junto360) a.onclick = e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); abreTour(h()); }; else { a.target = '_blank'; a.rel = 'noopener'; } if (!a.id) a.href = TOUR + '#' + h(); }
TEXTOS.forEach(t => { const d = document.createElement('div'); d.className = 'tx' + (t.a ? ' area' : '') + (t.u ? ' quadro' : ''); const h = document.createElement(t.a ? 'h2' : 'h3'), p = document.createElement('p'); h.textContent = t.h; p.textContent = t.p; d.append(h, p); palco.append(d); t.el = d; });
const nav = $('.areas'); AREAS.forEach(([n, , u]) => { const b = document.createElement('button'); b.textContent = n; b.onclick = () => ir(u); nav.append(b); });
CANTOS.forEach(c => { const b = document.createElement('a'); b.className = 'canto'; ligaTour(b, () => c[4]); b.innerHTML = '<i></i><span></span>'; b.lastChild.textContent = c[3]; b.setAttribute('aria-label', c[3] + ': abrir em 360 graus'); palco.append(b); c.el = b; c.v = V3(...c[0]); });
const viagem = $('#viagem'), curso = () => viagem.offsetHeight - innerHeight, ir = u => scrollTo({ top: viagem.offsetTop + u / FIM * curso(), behavior: calmo ? 'auto' : 'smooth' });

/* ---------- Modo claro e escuro ---------- */
let modoAt = 'claro';
async function modo(m, grava) {
  if (grava) try { localStorage.setItem('modo', m); } catch (x) { } await carregaLuz(m, J.max); modoAt = m; const e = m == 'escuro'; document.documentElement.dataset.modo = m;
  cena.background = new T.Color(e ? '#0c0c0d' : '#f4f2ee'); frenteM.color.set(e ? '#161617' : '#e6e2da'); sol.intensity = e ? .9 : 4.3; sol.color.set(e ? '#ffdca8' : '#fff2dc'); contra.intensity = e ? 1.5 : .8; U.uSom.value = e ? .62 : .46; U.uRef.value = e ? .95 : .9; cena.environmentIntensity = e ? .8 : .62; R.toneMappingExposure = e ? 1.15 : .88; vidro.opacity = e ? .08 : .12;
}
$('#modo').onclick = () => modo(document.documentElement.dataset.modo == 'escuro' ? 'claro' : 'escuro', 1);

/* ---------- Quadro a quadro ---------- */
let W = 1, Hh = 1, dpr = 1, escala = 1, lentos = 0; const alvo = V3(), pr = V3();
function medir() { W = palco.clientWidth; Hh = palco.clientHeight; dpr = Math.min(devicePixelRatio, cel.matches ? 1.75 : 2) * escala; R.setPixelRatio(dpr); R.setSize(W, Hh, false); cam.aspect = W / Hh; cam.updateProjectionMatrix(); }
const posS = u => { for (let i = 1; i < PASSO.length; i++) if (u <= PASSO[i][0]) { const [a, x] = PASSO[i - 1], [b, y] = PASSO[i]; return mix(x, y, (u - a) / (b - a)); } return PASSO[PASSO.length - 1][1]; };
function camera(u, x, y, z) {
  let i = 1; while (i < CAM.length - 1 && CAM[i].u < u) i++; const K = q => cel.matches ? { ...q, ...(q.m.p ? { o: null } : q.m.o ? { p: null } : {}), ...q.m } : q, a = K(CAM[i - 1]), b = K(CAM[i]), t = suave(lim((u - a.u) / (b.u - a.u)));
  const gi = mix(a.giro, b.giro, t) * Math.PI / 180, al = mix(a.alto, b.alto, t) * Math.PI / 180, H = mix(a.H, b.H, t), d = H / (2 * Math.tan(cam.fov * Math.PI / 360)), sg = Math.sin(gi), cg = Math.cos(gi), pt = q => q.p || [x + q.o[0] * cg + q.o[2] * sg, y + q.o[1], z - q.o[0] * sg + q.o[2] * cg], A = pt(a), C = pt(b);
  alvo.set(mix(A[0], C[0], t), mix(A[1], C[1], t), mix(A[2], C[2], t)); cam.position.set(alvo.x + d * sg * Math.cos(al), alvo.y + d * Math.sin(al), alvo.z + d * cg * Math.cos(al)); cam.lookAt(alvo);
  cam.near = u > 20 ? mix(1, d - (cel.matches ? 5.5 : 4.6), faixa(u, 20, 21.1)) : Math.max(1, d - 30); cam.far = d + 70; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
let uS = 0, tAnt = 0, tJogo = 0, areaAt = '', fotoAt = 0;
function quadro(ms) {
  requestAnimationFrame(quadro); const dt = Math.min(.05, (ms - tAnt) / 1000 || .016); tAnt = ms; const topo = viagem.getBoundingClientRect(); if (topo.bottom < -40 || document.hidden || !camada.hidden) return;
  const uA = lim(-topo.top / curso()) * FIM; uS = calmo ? uA : Math.abs(uA - uS) > 7 ? uA : mix(uS, uA, 1 - Math.exp(-dt * 7)); desenha(uS, dt, ms / 1000);
  if (dt > .034) { if (++lentos > 40 && escala > .6) { escala -= .2; lentos = 0; medir(); } } else lentos = Math.max(0, lentos - .5);
}
let uAt = 0;
function desenha(u, dt, t) {
  uAt = u; const s = posS(u), festa = u > GOL, [x, z] = plano2(s), gy = chaoS(s);
  cliente(s, u, dt, t); garcom(u, dt, t); camera(u, x, gy, z);
  const sd = U.uSolL.value; sol.target.position.set(x, gy + .85, z); sol.position.copy(sol.target.position).addScaledVector(sd, 12); contra.target.position.copy(sol.target.position); contra.position.copy(cam.position).sub(alvo).setY(0).normalize().multiplyScalar(-6).add(sol.target.position); contra.position.y += 3.4;
  const mk = faixa(u, 1.3, 2) * (1 - faixa(u, 20, 20.6)), noDeg = faixa(s, CM.base - .9, CM.base - .4) * (1 - faixa(s, CM.topo + .3, CM.topo + .8)); aro.position.set(x, chao(s) + .014, z); ouroM.opacity = mk * (1 - noDeg) * .95; aro.visible = ouroM.opacity > .01; seta.visible = mk > .02; seta.scale.setScalar(Math.max(.01, mk)); seta.position.set(x, gy + 2.08 + Math.sin(t * 3) * .035, z); seta.rotation.y = t * 1.4;
  // o mezanino pousa sobre a Tribuna quando o cliente começa a subir; a fachada depois da porta abre para a Geral aparecer
  const mz = faixa(u, 14.9, 16.2); casa[1].visible = mz > 0; casa[1].position.y = 11 * Math.pow(1 - mz, 2); U.uAlto.value = mz;
  for (const i of [2, 3, 4]) casa[i].position.y = casa[1].position.y; casa[3].visible = mz > 0 && !festa; casa[4].visible = festa; if (festa) casa[4].position.y += Math.abs(Math.sin(t * 6.5)) * .07;
  const mu = faixa(u, 16.5, 17.2) * (cam.position.x > 34.3 ? 1 : 0); casa[2].visible = mu > 0; casa[2].scale.y = Math.max(.01, mu); casa[2].position.y += 3.1 * (1 - casa[2].scale.y);
  const fa = faixa(u, 5.05, 5.9); casa[5].visible = fa < .995; casa[5].position.y = -6.4 * fa;
  const ver = [u < 7.4, u > 3.6 && u < 12 || u > 14.6, u > 6.2]; ver.forEach((v, i) => zonas[i].forEach(o => o.visible = v));
  if (t - tJogo > .045) { tJogo = t; desenhaJogo(t, festa); }
  conf.visible = festa && NC > 0; if (conf.visible) { for (let i = 0; i < NC; i++) { const q = i * 7.31, f = .9 + (i % 5) * .15; co.position.set(41.6 + (q * 1.7) % 9, EY1 + 4.4 - ((t * f + q) % 5.6), -4.2 + (q * 2.3) % 8.6); co.rotation.set(t * 3 + q, t * 2 + q, q); co.updateMatrix(); conf.setMatrixAt(i, co.matrix); } conf.instanceMatrix.needsUpdate = true; }
  R.render(cena, cam);
  // textos
  $('#abre').style.opacity = 1 - faixa(u, .75, 1.25); $('#abre').style.visibility = u > 1.3 ? 'hidden' : ''; $('#trilha').style.transform = `scaleX(${u / FIM})`; $('#pular').style.visibility = u > 20.4 || u < 1.25 ? 'hidden' : ''; $('#ver360').style.visibility = u < 1.25 ? 'hidden' : '';
  const pj = (a, b, c) => { pr.set(a, b, c).project(cam); return [(pr.x * .5 + .5) * W, (-pr.y * .5 + .5) * Hh]; }; let prox = 1e5;
  for (let i = TEXTOS.length - 1; i >= 0; i--) { const q = TEXTOS[i], e = q.el.style; let op;
    if (q.u) op = faixa(u, q.u[0], q.u[0] + .22) * (1 - faixa(u, q.u[1] - .22, q.u[1])); // quadro
    else { const fora = q.z != null; op = fora ? faixa(u, 1.95, 2.35) * (1 - faixa(u, 4.15, 4.55)) : faixa(u, 5.95, 6.4) * (1 - faixa(u, 8.5, 8.9)); if (op > 0) { let [X, Yt] = fora ? pj(12.48, 0, q.z) : pj(q.x, 0, 3.92); if (cel.matches) { X = Math.min(Math.max(16, X), prox - (q.a ? 300 : 236) - 26); prox = Math.max(16, X); } if (X < -480 || X > W + 40) op = 0; e.transform = `translate(${X}px,${Math.min(Yt + (cel.matches ? 20 : 26), Hh - (cel.matches ? 190 : q.a ? 150 : 132))}px)`; } }
    e.visibility = op > .01 ? 'visible' : 'hidden'; e.opacity = op; }
  for (const c of CANTOS) { const op = faixa(u, c[1], c[1] + .25) * (1 - faixa(u, c[2] - .25, c[2])); let ok = op > .02; if (ok) { const [X, Y] = pj(...c[0]); ok = X > 26 && X < W - 26 && Y > 70 && Y < Hh - 90; if (ok) { c.el.style.transform = `translate(${X}px,${Y}px)`; c.el.classList.toggle('esq', X > W - 210); } } c.el.style.visibility = ok ? 'visible' : 'hidden'; c.el.style.opacity = op; }
  const ft = fotoDe(u); if (ft != fotoAt) { fotoAt = ft; $('#ver360').href = TOUR + '#node' + ft; } let ar = ''; for (const [n, q] of AREAS) if (u >= q) ar = n; if (u > VOLTA && u < AREAS[4][1]) ar = 'Geral'; if (ar != areaAt) { areaAt = ar; $('#agora').textContent = ar; [...nav.children].forEach(b => b.setAttribute('aria-current', b.textContent == ar)); }
}

/* ---------- Ligação com o tour 360° ---------- */
const uDe = s => { for (let i = 1; i < PASSO.length; i++) if (s <= PASSO[i][1]) { const [a, x] = PASSO[i - 1], [b, y] = PASSO[i]; return y == x ? a : mix(a, b, (s - x) / (y - x)); } return PASSO[PASSO.length - 1][0]; };
const fotoDe = u => { const s = posS(u); return FOTOS.reduce((a, b) => Math.abs(b[0] - s) < Math.abs(a[0] - s) ? b : a)[1]; }, uFoto = n => LUGAR[n] == null ? null : Math.max(1.35, uDe(LUGAR[n]));
const pula = u => { if (u == null) return; uS = u; scrollTo({ top: viagem.offsetTop + u / FIM * curso(), behavior: 'instant' }); };
let ultimo = null; const camada = $('#tour');
function abreTour(h) { ultimo = null; const q = camada.querySelector('iframe'); if (q) q.contentWindow.location.hash = '#' + h; else { const f = document.createElement('iframe'); f.title = 'Tour 360° do Bar da Massa'; f.allow = 'fullscreen; gyroscope; accelerometer'; f.src = TOUR + '?caminhada=1#' + h; camada.prepend(f); } camada.hidden = false; document.documentElement.style.overflow = 'hidden'; $('#fechaTour').focus({ preventScroll: true }); }
function fechaTour() { if (camada.hidden) return; camada.hidden = true; document.documentElement.style.overflow = ''; if (ultimo != null) pula(uFoto(ultimo)); $('#ver360').focus({ preventScroll: true }); }
$('#fechaTour').onclick = fechaTour; addEventListener('keydown', e => { if (e.key == 'Escape') fechaTour(); });
addEventListener('message', e => { if (e.origin != location.origin || !e.data || e.data.bdm != 'tour') return; if (e.data.n) ultimo = e.data.n; if (e.data.fecha) fechaTour(); });
function doEndereco() { const m = location.hash.match(/^#node(\d+)/); if (m) { pula(uFoto(+m[1])); return true; } const a = AREAS.find(a => '#' + a[0].toLowerCase() == location.hash); if (a) { pula(a[2]); return true; } return false; }
addEventListener('hashchange', doEndereco); ligaTour($('#ver360'), () => 'node' + fotoDe(uAt));

/* ---------- Início ---------- */
const texs = new Set(); let salvo; try { salvo = localStorage.getItem('modo'); } catch (e) { }
await modo(salvo || (document.documentElement.dataset.theme == 'dark' ? 'escuro' : 'claro')); prog(96); medir(); addEventListener('resize', medir); marca('gente'); await respira();
casa.forEach(c => c.visible = true); conf.visible = true; await Promise.race([R.compileAsync(cena, cam), new Promise(r => setTimeout(r, 9000))]); marca('materiais');
cena.traverse(o => { if (o.material) for (const k of ['map', 'normalMap']) o.material[k] && texs.add(o.material[k]); }); for (const x of texs) { R.initTexture(x); await respira(); } marca('envio'); 
// ensaio: desenha cada parte uma vez, fora da vista, para nada travar na primeira aparição durante a rolagem
{ const partes = [...casa, cli.gr, gar.gr, band, chopp, jato, conf, aro, seta], tela3d = R.domElement; tela3d.style.visibility = 'hidden'; partes.forEach(o => { o.visible = false; o.traverse(q => { q.frustumCulled = false; }); }); [liq, esp].forEach(o => { o.visible = true; }); R.setViewport(0, 0, 96, 54);
  desenhaJogo(0, false); for (const o of partes) { o.visible = true; R.render(cena, cam); o.visible = false; await respira(); } casa[0].visible = cli.gr.visible = true; medir(); tela3d.style.visibility = ''; } marca('ensaio');
$('#carga').remove(); $('#abre').classList.add('ok');
if (location.hash == '#fps') { // medidor de fluidez: abrir a página com #fps no fim do link
  const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:16px;bottom:16px;z-index:30;background:#121212;color:#fff;padding:6px 10px;border-radius:4px'; document.body.append(d); let n = 0, t0 = performance.now(), pior = 0, ant = t0, tudo = [];
  (function f(t) { requestAnimationFrame(f); n++; pior = Math.max(pior, t - ant); ant = t; if (t - t0 > 1000) { tudo.push(Math.round(n * 1000 / (t - t0))); d.textContent = `quadros por segundo: ${tudo.slice(-9).join(' ')} | pior quadro ${pior.toFixed(0)} ms | nitidez ${dpr.toFixed(2)} | ${(R.info.render.triangles / 1e3).toFixed(0)} mil triângulos, ${R.info.render.calls} peças | ${MARCAS.join(', ')}`; n = 0; t0 = t; pior = 0; } })(t0);
}
window.cena3d = { desenha, posS, FIM, R, cam, U, CAM, TEXTOS, cli, gar, casa, plano2, chao, uFoto, fotoDe }; doEndereco(); requestAnimationFrame(quadro);
