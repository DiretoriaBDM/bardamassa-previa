// Jornada do cliente, 4ª versão: uma cena 3D só, movida pela rolagem. Medidas em metros.
// A casa segue a planta real: Esplanada, curva à esquerda na porta, Geral, Tribuna, à direita até a adega, escada atrás dela e Camarote.
// luz.js = materiais e luz assada | gente.js = torcida, cliente e garçom | pos.js = foco, brilho e tom | cena.bin e gente.bin = modelos
import * as T from 'three';
import { MeshoptDecoder as MD } from './meshopt_decoder.module.js';
import { U, LUZ, comum, texturas, matArq, matFrente, matPeca } from './luz.js';
import { IR, criaTorcida, criaPersonagem } from './gente.js';
import { criaPos } from './pos.js';

const $ = s => document.querySelector(s), VER = new URL(import.meta.url).search;
const lim = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, suave = t => t * t * (3 - 2 * t), faixa = (v, a, b) => suave(lim((v - a) / (b - a)));
const cel = matchMedia('(max-width:900px) and (max-aspect-ratio:6/5)'), calmo = matchMedia('(prefers-reduced-motion:reduce)').matches;
const respira = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });

/* ---------- Roteiro: u = telas roladas ---------- */
// [u, metros andados no caminho]
const PASSO = [[0, .9], [1.2, .9], [1.8, 1.9], [2.6, 4.9], [3.5, 9.6], [5, 18.2], [8.9, 35], [10.6, 41], [11.8, 41.9], [14.7, 53.6], [16.3, 60.2], [17.3, 63], [20.3, 73.38], [22.4, 73.38]];
// [u, telas de rolagem]: o começo pede mais rolagem, para o cliente sair andando com calma
const RITMO = [[0, 0], [1.2, 1.15], [1.8, 2.3], [2.6, 3.7], [3.5, 5], [5, 7], [8.9, 11.1], [22.4, 24.6]], RF = 24.6;
const FIM = 22.4, CHEGA = [19.42, 20.78], SERVE = [20.7, 21.08], PEGA = [21.1, 21.42], GOL = 21.55;
const AREAS = [['Esplanada', 1.9, 2.7], ['Geral', 5.5, 6.4], ['Tribuna', 9.1, 10.2], ['Arquibancada', 10.7, 11.4], ['Camarote', 17.1, 18.5]], VOLTA = 12.2; // da curva até a escada, a parte da adega é da Geral
// Textos presos ao chão (z na Esplanada, x na Geral) e textos em quadro (de u até u). a = nome da área
const TEXTOS = [
  { z: -14, a: 1, h: 'Esplanada', p: 'Ao ar livre, com telão externo de cerca de 12 m².' },
  { z: -10.4, h: 'As taças do Galo', p: 'A sala de troféus fica na fachada, e dá para ver da mesa.' },
  { z: -6, h: 'Traz o cachorro', p: 'Na Esplanada, os pets são bem-vindos.' },
  { x: 20.9, a: 1, h: 'Geral', p: 'No meio da torcida, com 14 TVs ao redor e as camisas do Galo nas paredes.' },
  { x: 25, h: 'Almoço todo dia', p: 'Das 11h30 às 15h. No sábado é feijoada com samba, e no domingo, buffet premium.' },
  { x: 28.4, h: 'Chopp em dobro', p: 'Happy hour de segunda a sexta, das 16h30 às 19h30. A taça de vinho sai a R$ 19,90.' },
  { x: 31.8, h: 'Tem música', p: 'Sexta à noite e sábado, no almoço e à noite. Segunda é dia de EA FC 27 no telão.' },
  { u: [9.1, 10.6], a: 1, h: 'Tribuna', p: 'De frente para o telão principal, de 150 m².' },
  { u: [10.6, 12.1], a: 1, h: 'Arquibancada', p: 'Um andar abaixo, em degraus de estádio que descem até o telão.' },
  { u: [12.1, 13.3], h: 'Dia de jogo do Galo', p: 'A entrada é por ingresso, e você já escolhe o setor na compra.' },
  { u: [13.3, 14.5], h: 'Adega e Espaço Kids', p: 'Um de frente para o outro. O Espaço Kids recebe crianças de até 12 anos.' },
  { u: [14.5, 16], h: 'Atrás da adega, a escada', p: 'Ela leva ao Camarote e ao Arcade, no andar de cima.' },
  { u: [16, 17.1], h: 'Arcade', p: 'Air hockey, basquete, pênalti, soco e videogames. Toque no ponto dourado e veja por dentro.' },
  { u: [17.1, 18.8], a: 1, h: 'Camarote', p: 'No mezanino, com vista exclusiva do telão e 4 TVs só para ele.' },
  { u: [18.8, 20.2], h: 'Todo jogo é em casa', p: 'Galo, Seleção, ligas da Europa, NBA e NFL.' }
];
// Câmera: giro e altura em graus, H = metros visíveis na vertical, o = [para a direita da tela, para cima, para perto] a partir do cliente, p = ponto fixo. m = no celular
const CAM = [
  { u: 0, giro: -68, alto: 5, H: 2.5, o: [-.82, 1.24, 0], m: { H: 3.6, o: [.1, 1.72, 0] } },
  { u: 1.1, giro: -76, alto: 9, H: 3.2, o: [-.35, 1.1, 0], m: { H: 3.9, o: [.25, 1.2, 0] } },
  { u: 2.2, giro: -84, alto: 17, H: 6.9, o: [2, .8, 1.2], m: { H: 7.4, o: [.5, .5, 1.4] } },
  { u: 4.3, giro: -92, alto: 15, H: 8.2, o: [2, 1.75, 1.2], m: { H: 8.2, o: [.5, 1.35, 1.4] } },
  { u: 5.35, giro: -46, alto: 23, H: 7.8, o: [1.9, .9, -.6], m: { H: 8.4, o: [.9, .6, -.6] } },
  { u: 6.3, giro: -26, alto: 20, H: 7.4, o: [1.9, .9, -.6], m: { H: 8, o: [.8, .6, -.4] } },
  { u: 7.3, giro: -2, alto: 18, H: 6.9, o: [2, .8, .5], m: { H: 7.4, o: [.5, .55, .8] } },
  { u: 8.2, giro: 0, alto: 18, H: 6.9, o: [2, .8, .6], m: { H: 7.4, o: [.5, .55, .8] } },
  { u: 9.6, giro: -48, alto: 27, H: 8.6, o: [2.4, .4, 0], m: { H: 10.2, o: [1.4, -.5, 0] } },
  { u: 10.9, giro: -86, alto: 15, H: 11.4, p: [47.6, 1.35, .2], m: { H: 15.5, p: [47.4, -.6, .2] } },
  { u: 11.8, giro: -91, alto: 14, H: 11, p: [47.6, 1.4, .4], m: { H: 15, p: [47.4, -.5, .4] } },
  { u: 12.9, giro: -124, alto: 28, H: 8, o: [1.6, .7, -1.6], m: { H: 9.4, o: [.5, -.2, -1.6] } },
  { u: 13.8, giro: -166, alto: 20, H: 6.8, o: [1, .9, -1.2], m: { H: 8.8, o: [1.3, 0, -1.2] } },
  { u: 14.45, giro: -146, alto: 34, H: 7.4, o: [.4, .8, -.6], m: { H: 8.6, o: [.3, .1, -.4] } },
  { u: 15.45, giro: -34, alto: 21, H: 7.4, o: [-1.2, 1, 0], m: { H: 8.4, o: [-.3, .2, 0] } },
  { u: 16.4, giro: -12, alto: 20, H: 9, p: [39.6, 2.9, 11], m: { H: 10.4, p: [38.3, 1.9, 11] } },
  { u: 17.5, giro: 20, alto: 22, H: 7.6, o: [.8, .7, -1.2], m: { H: 8.6, o: [.2, -.2, -1] } },
  { u: 19, giro: 24, alto: 20, H: 6.6, o: [1.4, .8, -1.2], m: { H: 7.6, o: [.4, -.1, -.6] } },
  { u: 20.3, giro: -40, alto: 13, H: 5, o: [.7, .9, 0], m: { H: 6, o: [.3, .5, 0] } },
  { u: 21.3, giro: -80, alto: 5, H: 3.9, p: [41, 4.55, .16], m: { H: 5.4, p: [40.4, 4.55, .1] } },
  { u: 22.4, giro: -85, alto: 4, H: 3.7, p: [41, 4.6, .16], m: { H: 5.2, p: [40.4, 4.6, .1] } }
];
// Interligação com o tour 360°: [metros no caminho, foto do tour]
const FOTOS = [[0.9, 1], [6.6, 14], [10.1, 12], [13.1, 11], [16, 7], [18.5, 5], [20.8, 102], [22.1, 98], [23.2, 97], [25, 85], [26.3, 83], [28.4, 72], [29.4, 71], [30.4, 70], [31.6, 59], [33.8, 511], [35.6, 510], [37.6, 509], [39.4, 503], [41.4, 505], [44.8, 507], [47.6, 508], [50.4, 529], [52.8, 43], [55, 151], [56.3, 18], [57.9, 17], [59, 16], [60, 15], [61.4, 131], [63.8, 132], [65.6, 133], [66.9, 135], [68, 136], [68.9, 138], [69.9, 139], [71.1, 141], [72.8, 143]];
// lugar de cada foto do tour no caminho: as que não estão no corredor usam o ponto mais próximo
const LUGAR = {1:0.9,531:22.1,532:22.1,533:22.1,534:22.1,535:22.1,536:22.1,537:22.1,538:22.1,539:22.1,540:22.1,541:22.1,511:33.8,510:35.6,509:37.6,501:39.4,502:39.4,503:39.4,504:41.4,505:41.4,512:41.4,513:41.4,514:41.4,515:41.4,516:41.4,517:41.4,518:41.4,519:41.4,520:41.4,506:44.8,507:44.8,521:44.8,522:44.8,523:44.8,524:44.8,508:47.6,525:47.6,526:47.6,527:47.6,528:50.4,529:50.4,3:18.5,5:18.5,7:16,9:16,11:13.1,12:10.1,14:6.6,15:60,16:59,17:57.9,18:56.3,19:48.2,20:48.2,301:50.6,302:50.6,303:50.6,304:50.6,305:50.6,306:50.6,307:50.6,308:50.6,309:50.6,310:50.6,400:61.4,401:61.4,402:61.4,403:61.4,404:61.4,405:61.4,406:61.4,407:61.4,408:61.4,409:61.4,410:61.4,411:61.4,412:61.4,413:61.4,414:61.4,208:41.4,209:41.4,210:41.4,211:41.4,212:41.4,213:41.4,214:41.4,215:41.4,216:41.4,217:41.4,218:41.4,219:41.4,220:41.4,221:41.4,222:41.4,223:41.4,224:41.4,21:48.2,22:41.4,23:41.4,24:41.4,25:41.4,26:41.4,27:41.4,28:41.4,29:41.4,30:41.4,31:41.4,32:41.4,201:41.4,202:41.4,203:41.4,204:41.4,205:41.4,206:41.4,207:41.4,33:39.4,34:39.4,35:39.4,36:44.8,37:44.8,38:44.8,39:48.2,43:52.8,45:50.6,46:44.8,47:37.2,48:37.2,49:37.2,50:37.2,51:34.9,52:33.8,53:34.9,54:33.8,55:33.8,56:33.8,58:32.8,59:31.6,60:31.6,61:31.6,62:31.6,63:31.6,64:31.6,65:31.6,66:30.4,67:30.4,68:30.4,69:30.4,70:30.4,71:29.4,72:28.4,73:28.4,74:28.4,75:28.4,76:28.4,78:26.3,80:26.3,81:26.3,82:26.3,83:26.3,85:25,86:25,87:25,88:25,89:25,91:25,93:23.2,94:22.1,95:23.2,96:23.2,97:23.2,98:22.1,99:22.1,100:22.1,102:20.8,129:73.4,130:73.4,131:61.4,132:63.8,133:65.6,134:65.7,135:66.9,136:68,137:68,138:68.9,139:69.9,140:70.1,141:71.1,142:72.5,143:72.8,144:73.4,145:73.4,146:73.4,147:73.4,148:73.4,149:73.4,150:73.4,151:55};
// Pontos dourados na cena que abrem a foto do lugar: [posição, visível de u até u, nome, endereço no tour]
const CANTOS = [[[18.3, 1.75, -11.5], 2, 4.4, 'Taças do Galo', 'canto-6'], [[23.27, 2.2, -2.47], 5.4, 7.7, 'Bar e chopeiras', 'canto-0'], [[31.2, 1.85, -1.8], 7, 9.1, 'Camisas do Galo', 'canto-2'], [[31.9, 1.9, 2.75], 7.4, 9.5, 'Palco', 'canto-1'], [[53, 3.6, 0], 10.4, 12, 'Telão de 150 m²', 'arquibancada'], [[39.05, 1.9, 12.2], 13, 14.5, 'Adega', 'canto-4'], [[45.6, 1.5, 11.6], 12.8, 15, 'Espaço Kids', 'kids'], [[43.3, 3.75, 9.9], 16, 17.4, 'Arcade', 'arcade']];


/* ---------- Motor ---------- */
const T0 = performance.now(), MARCAS = [], marca = n => MARCAS.push(`${n} ${Math.round(performance.now() - T0)}`);
const palco = $('#palco'); let R;
function semTresD() { $('#viagem').style.height = '100svh'; $('.dica').remove(); $('#abre p').textContent = 'Seu navegador não abre a cena em 3D, mas a mesa está pronta aqui embaixo.'; $('#carga').remove(); $('#lado').remove(); }
try { if (!('DecompressionStream' in window)) throw 0; R = new T.WebGLRenderer({ antialias: false, alpha: false, stencil: false, depth: false, powerPreference: 'high-performance' }); if (!R.extensions.has('EXT_color_buffer_float') && !R.extensions.has('EXT_color_buffer_half_float')) throw 0; } catch (e) { semTresD(); throw e; }
palco.prepend(R.domElement); R.autoClear = false; R.outputColorSpace = T.SRGBColorSpace; R.toneMapping = T.NoToneMapping; R.info.autoReset = false;
const cena = new T.Scene(), cam = new T.PerspectiveCamera(16, 1, 1, 160), V3 = (x, y, z) => new T.Vector3(x, y, z), POS = criaPos(R);
// nível: 3 = completo, 2 = sem foco, 1 = celular (sem reflexo do piso), 0 = só o essencial
let nivel = cel.matches ? 1 : 3;
const barra = $('#carga b'), prog = v => barra && (barra.style.width = v + '%'); prog(6);

/* ---------- Arquivos ---------- */
const baixados = {}, PESO = 5.6e6, conta = () => prog(6 + 66 * Math.min(1, Object.values(baixados).reduce((a, b) => a + b, 0) / PESO));
async function baixa(u) { const r = await fetch(u + VER); if (!r.ok) throw Error(u + ' ' + r.status); const rd = r.body.getReader(), l = []; baixados[u] = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; l.push(value); baixados[u] += value.length; conta(); } return new Blob(l); }
async function pacote(u) { const b = await baixa(u), a = await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), n = new DataView(a).getUint32(0, true); return { J: JSON.parse(new TextDecoder().decode(new Uint8Array(a, 4, n))), B: new Uint8Array(a, 4 + n) }; }
const decod = B => ([k, o, l, c, s]) => { const f = B.subarray(o, o + l); if (k == 'r') return f.slice(); const r = new Uint8Array(c * s); if (k == 'v') MD.decodeVertexBuffer(r, c, s, f); else MD.decodeIndexBuffer(r, c, s, f); return r; };
const malhas = dec => m => { const r = { n: m.n }, tp = { p: Int16Array, n: Int8Array, u: Uint16Array, j: Uint8Array, w: Uint8Array }; for (const k in m.f) { const a = dec(m.f[k]); r[k] = new tp[k](a.buffer); } const i = new Uint32Array(dec(m.i).buffer); r.i = m.n < 65536 ? Uint16Array.from(i) : i; if (m.q) { r.q = {}; for (const k in m.q) r.q[k] = new Int16Array(dec(m.q[k]).buffer); } return r; };
async function imagem(u, op = {}) { const b = await baixa(u); let i; try { i = await createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none', ...(op.lado ? { resizeWidth: op.lado, resizeQuality: 'high' } : {}) }); } catch (e) { i = new Image(); i.src = URL.createObjectURL(b); await i.decode(); } const t = new T.Texture(i); t.flipY = false; t.colorSpace = T.NoColorSpace; t.generateMipmaps = !op.dado; t.minFilter = op.dado == 2 ? T.NearestFilter : op.dado ? T.LinearFilter : T.LinearMipmapLinearFilter; t.magFilter = op.dado == 2 ? T.NearestFilter : T.LinearFilter; t.anisotropy = op.dado ? 1 : 8; t.needsUpdate = true; return t; }
let modoAt = document.documentElement.dataset.bdm == 'dark' ? 'escuro' : 'claro'; // o modo claro ou escuro vale para o site inteiro (casa.js)
document.documentElement.dataset.modo = modoAt;
const mapas = {}, mapa = m => mapas[m] = mapas[m] || Promise.all([imagem(`mapa-${m}.webp`, { dado: 1 }), pacote(`vert-${m}.bin`).then(({ J: j, B }) => { const d = decod(B)(j.v), n = d.length / 4, a = new Uint8Array(1024 * Math.ceil(n / 1024) * 4); a.set(d); const t = new T.DataTexture(a, 1024, Math.ceil(n / 1024)); t.needsUpdate = true; return t; })]);
const ATLAS = ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'k1', 'k2'].map(k => 'g-' + k), PTX = [...['roupa', 'tenis', 'pele', 'cabelo', 'eyes_brown', 'eyebrows_eyebrow001', 'eyelashes_eyelashes02'].map(k => 'p-cliente-' + k), ...['roupa', 'tenis', 'meia', 'pele', 'cabelo', 'eyes_brown', 'eyebrows_eyebrow003', 'eyelashes_eyelashes02', 'avental'].map(k => 'p-garcom-' + k), 'p-roupa-n'];
const tex = {}, puxa = l => Promise.all(l.map(async k => tex[k] = await imagem(k + '.webp', cel.matches && k.startsWith('g-') ? { lado: 512 } : {}))), foto = async u => { const i = new Image(); i.src = u + VER; await i.decode(); return i; };
await MD.ready; const pTex = puxa([...PTX, ...ATLAS]), pTela = imagem('mapa-tela.webp', { dado: 1 }), pFoto = Promise.all(['logo-branco.png', 'arte-esplanada.jpg', 'escudo-galo.webp', 'camisas.webp'].map(foto)), pJogo = fetch('jogo.json' + VER).then(r => r.ok ? r.json() : null).catch(() => null); mapa(modoAt);
const [cenaP, genteP] = await Promise.all([pacote('cena.bin'), pacote('gente.bin')]); marca('baixou'); const J = cenaP.J, dC = decod(cenaP.B), mC = malhas(dC), dG = decod(genteP.B), mG = malhas(dG);
const [logoI, arteI, escI, camI] = await pFoto; await Promise.all([document.fonts.load('900 100px "Big Shoulders Display"').catch(() => { }), document.fonts.load('400 16px "Space Grotesk"').catch(() => { })]); prog(74);
const tela = (w, h, f, srgb) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = 8; return t; };
const logoCor = cor => { const c = document.createElement('canvas'); c.width = logoI.width; c.height = logoI.height; const g = c.getContext('2d'); g.drawImage(logoI, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = cor; g.fillRect(0, 0, c.width, c.height); return c; };

/* ---------- Casa ---------- */
// 0 = casa, 1 = mezanino do Camarote, 2 = parede do fundo do Camarote, 5 = fachada depois da porta
const casa = Array.from({ length: 6 }, () => new T.Group()); cena.add(...casa);
const TX = texturas(R, cel.matches); marca('texturas');
['camisa0', 'camisa1'].forEach((n, i) => { const t = tela(512, 578, (g, w, h) => g.drawImage(camI, i * camI.width / 2, 0, camI.width / 2, camI.height, 0, 0, w, h)); TX[n] = { a: t, b: TX.reboco.b, t: new T.Vector2(1, 1), foto: 1 }; });
const lados = {}, ESP = { piso: 1, pedra: 1, corredor: .85, madeiraP: .75 };
for (const [m, g, ox, oy, oz, ux, uy, uz, vx, vy, vz, u0, v0, uu, uv, vu, vv, lx, ly, lw, lh, top] of J.arq) {
  const k = m + g, L = lados[k] = lados[k] || { m, g, p: [], n: [], u: [], l: [], t: [], d: [], i: [] }, b = L.p.length / 3, n = V3(ux, uy, uz).cross(V3(vx, vy, vz)).normalize(), [W, H] = J.lm, lu = Math.hypot(ux, uy, uz), lv = Math.hypot(vx, vy, vz);
  for (const [a, c] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { L.p.push(ox + a * ux + c * vx, oy + a * uy + c * vy, oz + a * uz + c * vz); L.n.push(n.x, n.y, n.z); L.u.push(u0 + a * uu + c * vu, v0 + a * uv + c * vv); L.l.push((lx + .5 + a * (lw - 1)) / W, (ly + .5 + c * (lh - 1)) / H); L.t.push(ux / lu, uy / lu, uz / lu); L.d.push(...(m == 'frente' ? [top, 0, 0, 0] : [a, c, lu, lv])); }
  L.i.push(b, b + 1, b + 2, b, b + 2, b + 3);
}
const frenteM = matFrente();
for (const k in lados) { const L = lados[k], g = new T.BufferGeometry(), at = (n, a, q) => g.setAttribute(n, new T.Float32BufferAttribute(a, q)); at('position', L.p, 3); at('normal', L.n, 3); at('uv', L.u, 2); at('aLuz', L.l, 2); at('aTan', L.t, 3); at('aTam', L.d, 4); g.setIndex(L.i); const o = new T.Mesh(g, L.m == 'frente' ? frenteM : matArq(TX[L.m], { espelho: ESP[L.m], emi: TX[L.m].foto ? .55 : L.m == 'adega' ? .5 : 0, foto: TX[L.m].foto, min: L.g == 2 ? 3.1 : L.g == 5 ? -.03 : -99, bev: { couro: .05, mostarda: .04, branco: .03, tampo: .006 }[L.m] })); o.frustumCulled = false; o.userData.arq = L.m; casa[L.g].add(o); }
// peças repetidas: a cada quadro só vai para a placa o que aparece
const nCor = J.inst.reduce((a, i) => a + (i.c ? i.q : 0), 0) || 1, corD = new Uint8Array(6 * nCor * 4), pecas = [], matP = matPeca(J.mats, J.lv[0]); let li = 0;
const geos = J.mod.map(m => { const b = mC(m.m), g = { p: new T.BufferAttribute(b.p, 4, true), n: new T.BufferAttribute(b.n, 4, true), i: new T.BufferAttribute(b.i, 1), e: m.e, v: b.n.length / 4 }; const a = [1e9, 1e9, 1e9], z = [-1e9, -1e9, -1e9]; for (let i = 0; i < b.p.length; i += 4) for (let k = 0; k < 3; k++) { const v = b.p[i + k] / 32767 * m.e; if (v < a[k]) a[k] = v; if (v > z[k]) z[k] = v; } g.c = V3((a[0] + z[0]) / 2, (a[1] + z[1]) / 2, (a[2] + z[2]) / 2); g.r = Math.hypot(z[0] - a[0], z[1] - a[1], z[2] - a[2]) / 2; return g; }); await respira();
for (const I of J.inst) { const q = geos[I.m], M = new Float32Array(dC(I.M).buffer), C = I.c && dC(I.c), g = new T.InstancedBufferGeometry(), N = I.q, L = [], ia = {}; g.setAttribute('aP', q.p); g.setAttribute('aN', q.n); g.setAttribute('position', q.p); g.setIndex(q.i); for (const k of 'ABCL') { ia[k] = new T.InstancedBufferAttribute(new Float32Array(N * (k == 'L' ? 2 : 4)), k == 'L' ? 2 : 4); ia[k].setUsage(T.DynamicDrawUsage); g.setAttribute('i' + k, ia[k]); }
  for (let k = 0; k < N; k++) { const e = M.subarray(k * 12, k * 12 + 12); let ln = -1; if (C && C.subarray(k * 24, k * 24 + 24).some(v => v)) { corD.set(C.subarray(k * 24, k * 24 + 24), li * 24); ln = li++; } const c = V3(e[0] * q.c.x + e[1] * q.c.y + e[2] * q.c.z + e[3], e[4] * q.c.x + e[5] * q.c.y + e[6] * q.c.z + e[7], e[8] * q.c.x + e[9] * q.c.y + e[10] * q.c.z + e[11]); L.push({ e, l: I.s != null ? -(I.s + k + 1) : I.o + k * q.v, ln, s: new T.Sphere(c, q.r * Math.hypot(e[0], e[4], e[8]) + .02) }); }
  const mt = matP.clone(); mt.uniforms = { ...matP.uniforms, uEsc: { value: q.e }, uMin: { value: I.g == 2 ? 3.1 : I.g == 5 ? -.03 : -99 } }; const o = new T.Mesh(g, mt); o.frustumCulled = false; g.instanceCount = 0; casa[I.g].add(o); pecas.push({ o, g, ia, L, G: I.g, miudo: I.s != null, alto: q.r > .3 }); }
U.tCor.value = new T.DataTexture(corD, 6, nCor); U.tCor.value.needsUpdate = true; marca('casa'); await respira();
const fr = new T.Frustum(), pm = new T.Matrix4(), esf = new T.Sphere();
function enche(c, reflexo) { if (c) { pm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); fr.setFromProjectionMatrix(pm); } for (const p of pecas) { if (!casa[p.G].visible || reflexo && p.miudo) { p.o.visible = false; continue; } const dy = casa[p.G].position.y; let n = 0; for (const i of p.L) { if (c) { esf.center.copy(i.s.center); esf.center.y += dy; esf.radius = i.s.radius; if (!fr.intersectsSphere(esf)) continue; } p.ia.A.array.set(i.e.subarray(0, 4), n * 4); p.ia.B.array.set(i.e.subarray(4, 8), n * 4); p.ia.C.array.set(i.e.subarray(8, 12), n * 4); p.ia.L.array[n * 2] = i.l; p.ia.L.array[n * 2 + 1] = i.ln; n++; } p.g.instanceCount = n; p.o.visible = n > 0; if (n) for (const k in p.ia) { p.ia[k].clearUpdateRanges(); p.ia[k].addUpdateRange(0, n * p.ia[k].itemSize); p.ia[k].needsUpdate = true; } } }
// sondas: seis direções por ponto do caminho, pessoa e objeto miúdo; coluna 6 = sol visível
const nS = J.nC + J.nP + J.inst.reduce((a, i) => a + (i.s != null ? i.q : 0), 0), sondaD = {}, visD = dC(J.vis), telaS = dC(J.sonda.tela); for (const m of ['claro', 'escuro']) { const e = dC(J.sonda[m]), d = new Uint8Array(8 * nS * 4); for (let i = 0; i < nS; i++) { for (let k = 0; k < 6; k++) { const o = (i * 8 + k) * 4, p = (i * 6 + k) * 3; d[o] = e[p]; d[o + 1] = e[p + 1]; d[o + 2] = e[p + 2]; d[o + 3] = telaS[i * 6 + k]; } d[(i * 8 + 6) * 4] = visD[i]; } const t = new T.DataTexture(d, 8, nS); t.needsUpdate = true; sondaD[m] = { t, d }; }
// vidros
const VG = 'out vec3 vP,vN;void main(){vP=(modelMatrix*vec4(position,1.)).xyz;vN=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}', MIST = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor };
const vidroM = (k = 1) => new T.ShaderMaterial({ glslVersion: T.GLSL3, side: T.DoubleSide, ...MIST, uniforms: comum({ uK: { value: k } }), vertexShader: VG, fragmentShader: 'precision highp float;precision highp sampler2D;' + LUZ + 'uniform float uK;in vec3 vP,vN;out vec4 o;void main(){if(vP.y<uCorte)discard;vec3 V=normalize(uOlho-vP),N=normalize(vN);N*=sign(dot(N,V));float f=.04+.96*pow(clamp(1.-abs(dot(N,V)),0.,1.),5.);vec3 r=envi(reflect(-V,N),.03);o=vec4(r*f*uK+vec3(.004),.03+f*.4);}' }), vidroC = vidroM(1.5);
for (const gr of [0, 1, 5]) { const p = [], ix = []; J.vid.filter(v => v[9] == gr).forEach(([x, y, z, a, b, c, d, e, f], i) => { p.push(x, y, z, x + a, y + b, z + c, x + a + d, y + b + e, z + c + f, x + d, y + e, z + f); ix.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); }); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); const o = new T.Mesh(g, vidroC); o.renderOrder = 2; o.frustumCulled = false; o.userData.vidro = true; casa[gr].add(o); }

/* ---------- Telões e placas ---------- */
const jogo = await pJogo, vid = document.createElement('video'); vid.muted = vid.playsInline = true; vid.loop = false; vid.crossOrigin = 'anonymous'; vid.preload = 'auto'; vid.setAttribute('playsinline', ''); vid.setAttribute('muted', '');
const telaTx = jogo ? new T.VideoTexture(vid) : tela(1280, 748, (g, w, h) => { const d = g.createLinearGradient(0, 0, 0, h); d.addColorStop(0, '#23222a'); d.addColorStop(.42, '#5b5a60'); d.addColorStop(.45, '#3c8f42'); d.addColorStop(1, '#4aa650'); g.fillStyle = d; g.fillRect(0, 0, w, h); }); telaTx.colorSpace = T.NoColorSpace; telaTx.generateMipmaps = false; telaTx.minFilter = telaTx.magFilter = T.LinearFilter;
if (jogo) { vid.src = (cel.matches ? 'jogo-m.mp4' : vid.canPlayType('video/webm;codecs="vp09.00.31.08"') ? 'jogo.webm' : 'jogo.mp4') + VER; vid.load(); }
const uTB = { value: 1.2 }, uLat = { value: tela(256, 1792, (g, W, H) => { g.fillStyle = '#050506'; g.fillRect(0, 0, W, H); for (let i = 0; i < 9; i++) g.drawImage(logoI, 38, 28 + i * 197, 180, 90); }) }, uGolT = { value: tela(1024, 600, (g, w, h) => { g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 400px "Big Shoulders Display",Impact,sans-serif'; g.fillText('GOOOL!', w / 2, h / 2 + 20, w - 40); }) };
const telaoM = (lados) => new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: comum({ tV: { value: telaTx }, tL: uLat, tG: uGolT, uTB, uLd: { value: lados } }), vertexShader: 'out vec2 vU;out vec3 vP;void main(){vU=uv;vP=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}', fragmentShader: 'precision highp float;precision highp sampler2D;' + LUZ + `uniform sampler2D tV,tL,tG;uniform float uTB,uLd;in vec2 vU;in vec3 vP;out vec4 o;void main(){if(vP.y<uCorte)discard;vec3 c;vec2 u=vU;if(uLd>0.&&(u.x<uLd||u.x>1.-uLd)){float x=u.x<uLd?u.x/uLd:(u.x-1.+uLd)/uLd;c=texture(tL,vec2(x,u.y)).rgb;c=c*c*.9+.0015;}else{if(uLd>0.)u.x=(u.x-uLd)/(1.-2.*uLd);c=pow(texture(tV,u).rgb,vec3(2.2));
if(uGol>.001&&uLd>0.){vec2 p=(u-vec2(.5,.62))*vec2(1.71,1.);float a=atan(p.y,p.x)*9./3.14159+uT*.55;float r=smoothstep(.42,.58,abs(fract(a)-.5)*2.);vec3 b=mix(c*.10,vec3(.55,.36,.10)*(.25+.5*r),.72);float k=1.+.05*sin(uT*8.);vec2 q=p/vec2(1.24,.727)/k+.5;float t=q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.?texture(tG,q).a:0.;c=mix(c,mix(b,vec3(1.35,1.3,1.18),t),uGol);}}
if(uLd>0.){vec2 g=vP.zy/.03;float f=max(fwidth(g.x),fwidth(g.y));vec2 h=abs(fract(g)-.5);float d=smoothstep(.5,.3,max(h.x,h.y));c*=mix(mix(.55,1.3,d),1.,smoothstep(.12,.36,f));}o=vec4(c*uTB,1.);}` });
const tvM = telaoM(0), telM = telaoM(1.15 / J.telao.w), plano = new T.PlaneGeometry(1, 1);
for (const [x, y, z, w, h, g, gr] of J.telas) { const m = new T.Mesh(plano, tvM); m.scale.set(w, h, 1); m.position.set(x, y + h / 2, z); m.rotation.y = g * Math.PI / 180; m.translateZ(.014); m.frustumCulled = false; casa[gr].add(m); }
{ const { x, k, y0, y1, w } = J.telao, g = new T.PlaneGeometry(1, 1, 48, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const z = mix(-w / 2, w / 2, p.getX(i) + .5); p.setXYZ(i, x - k * z * z, mix(y0, y1, p.getY(i) + .5), z); } const m = new T.Mesh(g, telM); m.frustumCulled = false; casa[0].add(m); }
const basico = (map, o = {}) => new T.MeshBasicMaterial({ map, toneMapped: false, ...o }), fotoT = i => { const t = new T.Texture(i); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; return t; };
const placas = [], arteM = basico(fotoT(arteI)); { const m = new T.Mesh(plano, arteM); m.scale.set(1.93, 2.53, 1); const [ax, ay, az, ag] = J.arte; m.position.set(ax, ay, az); m.rotation.y = ag * Math.PI / 180; m.translateZ(.004); casa[5].add(m); }
{ const t = tela(1024, 320, (g, w, h) => { g.fillStyle = '#fff'; g.font = '900 128px "Big Shoulders Display",Impact,sans-serif'; g.textBaseline = 'middle'; g.lineWidth = 17; g.strokeStyle = '#fff'; g.lineCap = g.lineJoin = 'round'; for (const [n, y] of [['CAMAROTE', 82], ['ARCADE', 240]]) { g.fillText(n, 236, y + 6); g.beginPath(); g.moveTo(166, y); g.lineTo(26, y); g.moveTo(78, y - 48); g.lineTo(24, y); g.lineTo(78, y + 48); g.stroke(); } }, 1), m = new T.Mesh(plano, basico(t, { transparent: true, depthWrite: false })); m.scale.set(1.9, .594, 1); m.position.set(39.2, 2.2, 12.64); casa[0].add(m); }
{ const t = new T.CanvasTexture(logoCor('#f4f1ea')); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const m = new T.Mesh(plano, basico(t, { transparent: true, depthWrite: false })); m.scale.set(1.2, 1.2 * logoI.height / logoI.width, 1); m.position.set(36.535, .92, 13.42); m.rotation.y = -Math.PI / 2; casa[0].add(m); placas.push(m.material); }
// escudo oficial no balcão do bar, no lado do corredor
{ const m = new T.Mesh(plano, basico(fotoT(escI), { transparent: true, depthWrite: false })); m.scale.set(.62 * escI.width / escI.height, .62, 1); m.position.set(24.02, .585, -1.294); casa[0].add(m); placas.push(m.material); }
// medalhas das chopeiras com a logo
{ const mm = basico(new T.CanvasTexture(logoCor('#141416')), { transparent: true }); mm.map.anisotropy = 8; const im = new T.InstancedMesh(plano, mm, 6), o = new T.Object3D(); for (let i = 0; i < 6; i++) { o.position.set(23.272 + .127, 1.917, -2.474 + .62 - i * .248); o.rotation.set(-.209, Math.PI / 2, 0, 'YXZ'); o.scale.set(.074, .0372, 1); o.updateMatrix(); im.setMatrixAt(i, o.matrix); } im.frustumCulled = false; casa[0].add(im); }
marca('telas'); prog(80); await respira();

/* ---------- Caminho ---------- */
const CM = J.caminho, [EX0, EX1, EZ0, EZ1, EY0, EY1, EPI, ERI] = CM.esc;
function trilho(seg, L) { return s => { s = lim(s, 0, L); for (const q of seg) { const c = q[q.length - 1]; if (s <= c + 1e-6) { const t = s / Math.max(c, 1e-6); if (!q[0]) return [mix(q[1], q[3], t), mix(q[2], q[4], t), Math.atan2(q[4] - q[2], q[3] - q[1])]; const a = mix(q[4], q[5], t); return [q[1] + q[3] * Math.cos(a), q[2] + q[3] * Math.sin(a), a + Math.sign(q[5] - q[4]) * Math.PI / 2]; } s -= c; } const q = seg[seg.length - 1]; return [q[3], q[4], Math.atan2(q[4] - q[2], q[3] - q[1])]; }; }
const plano2 = trilho(CM.seg, CM.L);
function chao(s) { if (s >= CM.topo) return EY1; if (s < CM.base) return 0; const [x, z] = plano2(s); if (x > EX1) return x < EX0 ? Math.min(EY0, ERI * (Math.floor((EX0 - x) / EPI) + 1)) : 0; return z > EZ0 ? EY0 : Math.min(EY1, EY0 + ERI * (Math.floor((EZ0 - z) / EPI) + 1)); }
const chaoS = s => { let a = 0; for (let i = -5; i <= 5; i++) a += chao(s + i * .1); return a / 11; };


/* ---------- Personagens: o cliente (protagonista) e o garçom ---------- */
await pTex; U.tMapaT.value = await pTela; marca('gente baixada');
const DG = genteP.J, cli = criaPersonagem(DG.pers.cliente, mG, tex, 'cliente', 'p-cliente-'), gar = criaPersonagem(DG.pers.garcom, mG, tex, 'garcom', 'p-garcom-'), PAI = DG.pai, torcida = criaTorcida(DG, dG, mG, tex, J.pess, J.nC, cel.matches); cena.add(cli.gr, gar.gr, torcida.gr); await respira();
const Q4 = (x = 0, y = 0, z = 0, w = 1) => new T.Quaternion(x, y, z, w), CIMA = V3(0, 1, 0), EX = V3(1, 0, 0), EZ = V3(0, 0, 1), LD = [['L', 1], ['R', -1]], gr = Math.PI / 180;
for (const P of [cli, gar]) { // medidas do corpo e giros das mãos
  const J3 = P.J.map(v => V3(...v)), d = P.P; P.v = J3; P.wq = P.v.map(() => Q4()); P.wp = P.v.map(() => V3()); P.escQ = .92; P.Q = d.anda.Q * P.escQ; P.mb = {}; P.dz = {}; P.fase = {}; P.vel = 0; P.amp = 0; P.lado = 0; P.antes = null;
  for (const [s, sg] of LD) { const m = d.mb[s], M = new T.Matrix4().set(m[0][0], m[0][1], m[0][2], 0, m[1][0], m[1][1], m[1][2], 0, m[2][0], m[2][1], m[2][2], 0, 0, 0, 0, 1); P.mb[s] = Q4().setFromRotationMatrix(M); const D = V3(...d.fm[s]).sub(J3[IR['mao' + s]]).normalize(), th = J3[IR['pol' + s]].clone().sub(J3[IR['mao' + s]]), n = V3().crossVectors(D, th).normalize(); P.dz[s] = { e: V3().crossVectors(D, n).normalize(), d: D, sg }; const z = d.anda['pe' + s].map(p => p[2]); P.fase[s] = z.indexOf(Math.max(...z)) / 32; let mn = 0; for (let i = 1; i < 32; i++) { const a = z[(i + P.fase[s] * 32 | 0) % 32]; if (a <= Math.min(...z) + 1e-6) mn = i; } P['ap' + s] = mn / 32; }
}
// cinemática: posições e giros de todos os ossos no mundo
function fk(P) { const y = Q4().setFromAxisAngle(CIMA, P.giro); for (let o = 0; o < 28; o++) { const p = PAI[o]; if (p < 0) { P.wq[o].copy(y).multiply(P.R[o]); P.wp[o].copy(P.v[o]).applyQuaternion(y).add(P.raiz); } else { P.wq[o].copy(P.wq[p]).multiply(P.R[o]); P.wp[o].copy(P.v[o]).sub(P.v[p]).applyQuaternion(P.wq[p]).add(P.wp[p]); } } }
const t1 = V3(), t2 = V3(), t3 = V3(), qa = Q4(), qb = Q4(), qc = Q4();
// leva o punho ou o tornozelo até o alvo; dica = lado do cotovelo ou do joelho
function ik(P, s, alvo, dica, mao, cad = ['braco', 'ante', 'mao']) {
  const [a, b, c] = cad.map(k => IR[k + s]), p = PAI[a], S = P.wp[a], l1 = P.v[b].distanceTo(P.v[a]), l2 = P.v[c].distanceTo(P.v[b]), u = t1.copy(alvo).sub(S), D = lim(u.length(), Math.abs(l1 - l2) + .01, (l1 + l2) * .997); u.normalize(); const x = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), q = t2.copy(dica).addScaledVector(u, -u.dot(dica)).normalize(), E = S.clone().addScaledVector(u, x).addScaledVector(q, h), W = S.clone().addScaledVector(u, D);
  qa.copy(P.wq[p]); const v1 = t3.copy(P.v[b]).sub(P.v[a]).applyQuaternion(qa).normalize(); qb.setFromUnitVectors(v1, E.clone().sub(S).normalize()).multiply(qa); P.R[a].copy(qa).invert().multiply(qb); P.wq[a].copy(qb); P.wp[b].copy(E); const v2 = t3.copy(P.v[c]).sub(P.v[b]).applyQuaternion(qb).normalize(); qc.setFromUnitVectors(v2, W.clone().sub(E).normalize()).multiply(qb); P.R[b].copy(qb).invert().multiply(qc); P.wq[b].copy(qc); P.wp[c].copy(W); if (mao) { P.R[c].copy(qc).invert().multiply(mao); P.wq[c].copy(mao); }
}
// giro da mão no mundo: d = para onde apontam os dedos, n = para onde olha a palma
const bas = new T.Matrix4(); const maoQ = (P, s, d, n) => { const z = d.clone().normalize(), y = n.clone().negate(); y.addScaledVector(z, -y.dot(z)).normalize(); return Q4().setFromRotationMatrix(bas.makeBasis(V3().crossVectors(y, z), y, z)).multiply(P.mb[s]); };
function dedos(P, s, a, b, p = 0) { const z = P.dz[s]; P.R[IR['dedo' + s]].setFromAxisAngle(z.e, a * gr * z.sg); P.R[IR['dedo2_' + s]].setFromAxisAngle(z.e, b * gr * z.sg); P.R[IR['pol' + s]].setFromAxisAngle(z.d, p * gr * z.sg); }
const amostra = (l, f, o) => { const x = ((f % 1) + 1) % 1 * l.length, i = x | 0, a = l[i], b = l[(i + 1) % l.length], w = x - i; if (a.length == 3) return o.set(mix(a[0], b[0], w), mix(a[1], b[1], w), mix(a[2], b[2], w)); const s = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1; return o.set(mix(a[0], b[0] * s, w), mix(a[1], b[1] * s, w), mix(a[2], b[2] * s, w), mix(a[3], b[3] * s, w)).normalize(); };
const curvaA = (a, b, t) => a + (((b - a + Math.PI) % 6.28319 + 6.28319) % 6.28319 - Math.PI) * t, SUP = Object.keys(DG.pers.cliente.anda.up);
/* Corpo inteiro: anda sobre um caminho (pl = planta, ch = altura do piso), com o pé travado no chão durante o apoio.
   c = { s, dt, t, pl, ch, para: [ângulo final, quanto virar], incl, olha: [giro, inclinação], maos(corpo) } */
function anima(P, c) {
  const { s, dt, t, pl, ch } = c, d = P.P, chS = q => { let a = 0; for (let i = -4; i <= 4; i++) a += ch(q + i * .1); return a / 9; };
  if (P.antes == null) P.antes = s; const v = (s - P.antes) / Math.max(dt, .001); P.antes = s; P.vel = mix(P.vel, v, lim(dt * 9)); P.amp = mix(P.amp, lim(Math.abs(P.vel) * 1.5), lim(dt * 7)); if (P.vel < -.25) P.lado = mix(P.lado, 1, lim(dt * 7)); else if (P.vel > .05 || c.para) P.lado = mix(P.lado, 0, lim(dt * 7));
  const amp = P.amp, [x, z, a0] = pl(s), dir = P.lado > .5 ? -1 : 1, vira = q => c.para ? curvaA(q, c.para[0], c.para[1]) : q, a = vira(a0) + P.lado * Math.PI, f = s / P.Q * dir, by = chS(s), F = V3(Math.cos(a), 0, Math.sin(a)), D = V3(-F.z, 0, F.x), ramp = (chS(s + .4) - chS(s - .4)) / .8 * dir * amp, esc = Math.abs(ramp), ti = t / 4.27;
  P.giro = Math.PI / 2 - a; for (let i = 0; i < 28; i++) P.R[i].identity();
  for (const k of SUP) { const o = IR[k]; amostra(d.anda.up[k], f, qa); amostra(d.parado.up[k], ti, qb); P.R[o].copy(qb).slerp(qa, amp); }
  const qd = amostra(d.anda.quad, f, t1), ql = amostra(d.parado.quad, ti, t2), lat = mix(ql.x, qd.x, amp), dy = mix(ql.y, qd.y - .012, amp) - esc * .05, dz = mix(0, qd.z, amp) + (c.incl || 0) * -.1; P.raiz.set(x, by + dy, z).addScaledVector(D, -lat).addScaledVector(F, dz + .02);
  const inc = (c.incl || 0) + lim(ramp * .16, -.05, .12); if (inc) { qa.setFromAxisAngle(EX, inc * .5); P.R[1].multiply(qa); P.R[2].multiply(qa); } if (c.torce) P.R[2].multiply(qa.setFromAxisAngle(CIMA, c.torce));
  const [hy, hi] = c.olha || [0, 0]; for (const [o, k] of [[4, .42], [5, .58]]) P.R[o].premultiply(qa.setFromAxisAngle(CIMA, hy * k)).multiply(qb.setFromAxisAngle(EX, hi * k - inc * .4)); fk(P);
  const pés = []; for (const [sd, sg] of LD) {
    const fa = P.fase[sd], q = ((f - fa) % 1 + 1) % 1, ap = P['ap' + sd], r = amostra(d.anda['pe' + sd], f, V3()), zr = i => { const l = d.anda['pe' + sd]; return l[(i * 32 | 0) % 32][2] * P.escQ; }; let gy; const rz = r.z * P.escQ;
    if (q < ap) gy = ch(s + (rz + .02) * dir); else { const k = (q - ap) / (1 - ap), sl = s - ((q - ap) * P.Q - zr(fa + ap)) * dir, sn = s + ((1 - q) * P.Q + zr(fa)) * dir, y0 = ch(sl), y1 = ch(sn); gy = mix(y0, y1, lim(k * 1.55)) + Math.abs(y1 - y0) * .45 * Math.sin(k * Math.PI); }
    const zi = (sg > 0 ? .035 : -.03) + P.v[IR['pe' + sd]].z, rel = mix(zi, rz, amp), y = mix(ch(s) + P.v[IR['pe' + sd]].y, gy + r.y, lim(amp * 1.6)), [px, pz, pa] = pl(s + rel * dir * (c.para ? 1 - c.para[1] : 1)), aa = vira(pa) + P.lado * Math.PI, la = mix(.105, Math.max(.05, Math.abs(r.x)), amp) * sg, alvo = V3(px + Math.sin(aa) * la, y, pz - Math.cos(aa) * la); if (c.para && c.para[1] > 0) alvo.addScaledVector(F, rel * c.para[1]);
    const gq = Q4().setFromAxisAngle(CIMA, Math.PI / 2 - aa); amostra(d.anda['rp' + sd], f, qb); qb.slerp(Q4(), lim(esc * 1.6) * .75); const pq = gq.clone().multiply(Q4().setFromAxisAngle(CIMA, sg * .15).slerp(qb, amp)); ik(P, sd, alvo, F.clone().addScaledVector(D, -sg * .10), pq, ['coxa', 'perna', 'pe']); amostra(d.anda['rt' + sd], f, qb); P.R[IR['ponta' + sd]].identity().slerp(qb, amp * (1 - lim(esc)));
    pés.push(alvo.x + F.x * .06, alvo.y - P.v[IR['pe' + sd]].y, alvo.z + F.z * .06);
  }
  dedos(P, 'L', 20, 30); dedos(P, 'R', 20, 30); P.pes = pés; P.F = F; P.D = D; const C = { x, z, by, a, F, D, f, amp, yaw: -a, W: (p, h, q) => V3(x, h, z).addScaledVector(F, p).addScaledVector(D, q) }; if (c.maos) c.maos(C); P.resolve(PAI); return C;
}
// braço: mistura a pose do andar com o alvo (k de 0 a 1)
function braco(P, s, k, alvo, dica, d, n, f = [20, 30, 0]) { if (k <= 0) return; const w = IR['mao' + s], o = IR['braco' + s], c = IR['ante' + s], m = P.wp[w].clone().lerp(alvo, k), dh = P.wp[c].clone().sub(P.wp[o]).normalize().lerp(dica.clone().normalize(), k), q = P.wq[w].clone().slerp(maoQ(P, s, d, n), k); ik(P, s, m, dh, q); dedos(P, s, mix(20, f[0], k), mix(30, f[1], k), (f[2] || 0) * k); }
const palma = (P, s, a = .078, b = .03) => { const o = IR['mao' + s], q = P.wq[o].clone().multiply(P.mb[s].clone().invert()); return { p: P.wp[o].clone().add(V3(0, -b, a).applyQuaternion(q)), q }; };
// luz do lugar: seis direções calculadas ao longo do caminho, mais o brilho do telão
const DE = v => v * v / 65025; function ilumina(P, s) { const S = sondaD[modoAt].d, k = lim(s * 2, 0, J.nC - 1.001), n = k | 0, w = k - n, M = U.uMax.value * (modoAt == 'escuro' ? 1.3 : 1), MT = U.uMaxT.value, C = U.uTela.value; for (let i = 0; i < 6; i++) { const o = (n * 8 + i) * 4, p = o + 32, g = c => mix(DE(S[o + c]), DE(S[p + c]), w), t = g(3) * MT; P.amb[i].set(g(0) * M + t * C.r, g(1) * M + t * C.g, g(2) * M + t * C.b); } if (P.uVis) P.uVis.value = mix(visD[n], visD[n + 1], w) / 255; }
/* bandeja, chopp e taça de vinho */
const soltoM = (P, o) => new T.ShaderMaterial({ glslVersion: T.GLSL3, side: o.dois ? T.DoubleSide : T.FrontSide, uniforms: comum({ uAmb: { value: P.amb }, uC: { value: new T.Color(o.c) }, uRm: { value: new T.Vector3(o.r, o.m || 0, o.e || 0) } }), vertexShader: 'out vec3 vP,vN,vO;void main(){vO=position;vP=(modelMatrix*vec4(position,1.)).xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}', fragmentShader: 'precision highp float;precision highp sampler2D;' + LUZ + 'uniform vec3 uAmb[6],uC,uRm;in vec3 vP,vN,vO;out vec4 o;void main(){if(vP.y<uCorte)discard;vec3 N=normalize(vN),V=normalize(uOlho-vP),w=N*N;vec3 E=uAmb[N.x<0.?1:0]*w.x+uAmb[N.y<0.?3:2]*w.y+uAmb[N.z<0.?5:4]*w.z+uSolC*max(0.,dot(N,uSol))*.6;vec3 c=uC;if(uRm.z>0.)c*=mix(.62,1.25,clamp(vO.y,0.,1.));o=vec4(junta(c,uRm.x,uRm.y,N,V,E,1.)+c*(uAmb[2]*.35+.10)*uRm.z,1.);}' });
const band = new T.Group(); cena.add(band); const ambP = { amb: Array.from({ length: 6 }, () => V3(1, 1, 1)) }, torno = (p, n = 44) => new T.LatheGeometry(p.map(q => new T.Vector2(...q)), n), pc = (g, m, pai, x = 0, y = 0, z = 0) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); o.frustumCulled = false; pai.add(o); return o; };
pc(torno([[0, 0], [.17, 0], [.185, .005], [.192, .020], [.187, .023], [.18, .010], [0, .010]], 64), soltoM(ambP, { c: '#111113', r: .38 }), band); pc(new T.TorusGeometry(.1895, .0042, 10, 72).rotateX(Math.PI / 2), soltoM(ambP, { c: '#c9983f', r: .2, m: 1 }), band, 0, .021, 0);
const chopp = new T.Group(); cena.add(chopp); { const v = pc(torno([[0, 0], [.027, 0], [.0298, .004], [.032, .055], [.0385, .152], [.0372, .152], [.0306, .055], [.0283, .011], [0, .011]]), vidroM(2.4), chopp); v.renderOrder = 4; }
const liq = pc(torno([[0, 0], [.0279, 0], [.0368, 1], [0, 1]]), soltoM(ambP, { c: '#d98a12', r: .08, e: 1 }), chopp, 0, .0115, 0), esp = new T.Group(); chopp.add(esp); { const m = soltoM(ambP, { c: '#fff8ea', r: .9 }); pc(torno([[0, 0], [.0369, 0], [.0382, .022], [.0376, .029], [.031, .0355], [.017, .037], [0, .038]]), m, esp); for (let i = 0; i < 16; i++) { const a = i * 2.4, r = .029 * Math.sqrt(i / 16); pc(new T.SphereGeometry(.0072 + (i % 4) * .0015, 12, 8), m, esp, Math.cos(a) * r, .034, Math.sin(a) * r).scale.y = .55; } }
{ const m = new T.Mesh(new T.CylinderGeometry(.0384, .0345, .048, 24, 1, true, .15, 1.55), basico(new T.CanvasTexture(logoCor('#101012')), { transparent: true, depthWrite: false })); m.position.y = .092; m.renderOrder = 5; m.frustumCulled = false; chopp.add(m); }
const taca = new T.Group(); taca.position.set(-.05, .012, .085); band.add(taca); { const v = pc(torno([[0, .002], [.034, .002], [.0345, .0045], [.008, .009], [.0042, .02], [.0038, .08], [.0075, .092], [.0245, .105], [.038, .132], [.0395, .155], [.0343, .211], [.0333, .211], [.0383, .155], [.0366, .133], [.0226, .108], [0, .097]]), vidroM(2.4), taca); v.renderOrder = 4; pc(torno([[0, .0985], [.0113, .1], [.023, .1095], [.0362, .132], [.038, .15], [0, .1505]]), soltoM(ambP, { c: '#4d0a17', r: .06, e: .5 }), taca); }
const jato = pc(new T.CylinderGeometry(.0056, .0043, 1, 12), liq.material, cena);

/* O cliente acena na chegada, olha a casa no caminho, recebe o chopp e brinda no gol */
const P0 = V3(), MESA = V3(J.mesa[0] - .02, J.mesa[1] + 1.066, J.mesa[2] + .02), copoMao = V3(), copoQ = Q4();
function cliente(s, u, dt, t) {
  const ola = 1 - faixa(u, .7, 1.25), volta = faixa(u, 20.35, 20.95), pega = lim((u - PEGA[0]) / (PEGA[1] - PEGA[0])), gol = faixa(u, 21.45, 21.75), tacas = faixa(u, 1.9, 2.3) * (1 - faixa(u, 4, 4.5)), telao = faixa(u, 10.5, 10.9) * (1 - faixa(u, 11.9, 12.3)), bar = faixa(u, 5.9, 6.4) * (1 - faixa(u, 7.1, 7.6)), estica = Math.sin(pega * Math.PI);
  cli.uMo.set(.55 + .3 * Math.max(ola, volta) * (1 - gol), gol * (.8 + .2 * Math.sin(t * 5)), Math.max(0, Math.sin(t * 1.9 + Math.sin(t * .7) * 2) - .985) * 66);
  anima(cli, { s, dt, t, pl: plano2, ch: chao, para: volta > 0 ? [1.62, volta] : ola > 0 ? [2.42, ola] : null, incl: estica * .12, olha: [ola * -(.22 + .05 * Math.sin(t * .7)) + tacas * .5 + bar * .5 - telao * .25 + volta * (.25 + gol * .5), ola * -.02 - gol * .22 + estica * .1],
    maos(c) { // direita: aceno, copo e brinde. esquerda: punho para cima no gol
      const oD = cli.wp[IR.bracoR].clone(), oE = cli.wp[IR.bracoL].clone(), { F, D } = c, ab = Math.sin(t * 6.2);
      if (gol > 0) braco(cli, 'L', gol, oE.clone().addScaledVector(F, .10).addScaledVector(D, -.15).addScaledVector(CIMA, .40 + Math.sin(t * 9) * .03), D.clone().negate().addScaledVector(F, .2), CIMA.clone().addScaledVector(F, .15), F.clone(), [84, 88, -30]);
      if (ola > 0) braco(cli, 'R', ola, oD.clone().addScaledVector(F, .13).addScaledVector(D, .20 + ab * .035).addScaledVector(CIMA, .20), D.clone().addScaledVector(CIMA, -.9), CIMA.clone().addScaledVector(D, ab * .38), F.clone().addScaledVector(D, .1), [6, 8, 4]);
      if (pega > 0) { const nc = MESA.clone().addScaledVector(F, -.075).addScaledVector(D, .03), br = oD.clone().addScaledVector(F, mix(.30, .16, gol)).addScaledVector(D, mix(-.04, .08, gol)); nc.y += .085; br.y += mix(-.12, .40 + Math.sin(t * 9) * .025, gol); const k1 = suave(lim(pega * 2)), k2 = suave(lim(pega * 2 - 1)), al = cli.wp[IR.maoR].clone().lerp(nc, k1).lerp(br, k2); braco(cli, 'R', k1, k1 < 1 ? nc : al, V3(0, -1, 0).addScaledVector(D, .7), F.clone().addScaledVector(CIMA, .1), D.clone().negate(), [mix(20, 50, k1), mix(20, 46, k1), -22]); }
    } });
  const p = palma(cli, 'R', .078, .036); copoMao.copy(p.p); copoMao.y -= .062; ilumina(cli, s); if (gol > .01) { copoQ.setFromAxisAngle(cli.F, Math.sin(t * 9) * .12 * gol); } else copoQ.identity();
}
/* O garçom tira o chopp no bar da Geral e, no fim, vem do fundo do Camarote e serve a mesa */
const queda = u => 11 * Math.pow(1 - faixa(u, 14.9, 16.2), 2); // altura de onde o mezanino desce
const PG = [[0, 38.15, -5, 38.15, .75, 5.75], [1, 38.75, .75, .6, Math.PI, Math.PI / 2, .9425], [0, 38.75, 1.35, 39.15, 1.35, .4], [1, 39.15, .9, .45, Math.PI / 2, 0, .7069], [0, 39.6, .9, 39.6, .86, .04]], LG = 7.839, planoG = trilho(PG, LG), BX = 24, BZ = -2.9, planoB = s => [BX - s, BZ, Math.PI], alto3 = () => EY1 + queda(uAt), baixo = () => 0; let jeito = '';
function garcom(u, dt, t) {
  const bar = u > 4.2 && u < 11.3, mesa = u > 14.9; gar.gr.visible = band.visible = bar || mesa; gar.pes = null; if (!bar && !mesa) { chopp.visible = jato.visible = false; return; } const novo = bar ? 'bar' : 'mesa'; if (novo != jeito) { jeito = novo; gar.antes = null; gar.vel = gar.amp = gar.lado = 0; }
  const s = bar ? 0 : lim((u - CHEGA[0]) / (CHEGA[1] - CHEGA[0])) * LG, serve = bar ? 0 : faixa(u, ...SERVE), depois = faixa(u, 21.1, 21.42), festa = faixa(u, 21.5, 21.75), perto = bar ? faixa(u, 5.5, 6.1) * (1 - faixa(u, 7.2, 7.9)) : 0;
  gar.uMo.set(.7 * (1 - festa), festa * (.75 + .25 * Math.sin(t * 5 + 1)), Math.max(0, Math.sin(t * 1.7 + 2 + Math.sin(t * .6) * 2) - .985) * 66);
  anima(gar, { s, dt, t, pl: bar ? planoB : planoG, ch: bar ? baixo : alto3, para: depois > 0 ? [-Math.PI / 2 - .72, depois] : null, incl: serve * .3 * (1 - depois), torce: serve * .1 * (1 - depois), olha: [perto * .75 + depois * .5, perto * .12 + serve * (1 - depois) * .2 - festa * .15],
    maos(c) { const { F, D } = c, servindo = c.W(.40, c.by + 1.30 + Math.sin(c.f * 12.566 + 1) * .006 * c.amp, mix(-.17, -.13, c.amp)); band.position.copy(servindo).lerp(MESA, serve); band.position.y += Math.sin(serve * Math.PI) * .09; band.rotation.set(Math.sin(c.f * 6.2832) * .014 * c.amp, mix(c.yaw, Math.PI / 2, depois), 0, 'YXZ'); band.updateMatrixWorld();
      const oD = gar.wp[IR.bracoR].clone(), dE = F.clone().multiplyScalar(.93).addScaledVector(D, .25).normalize(), mE = band.position.clone().addScaledVector(dE, -.095); mE.y -= .036; const be = band.position.clone().addScaledVector(F, -.255).addScaledVector(D, -.10); be.y += .012; mE.lerp(be, serve);
      braco(gar, 'L', 1 - depois, mE, CIMA.clone().negate().addScaledVector(D, -.55).addScaledVector(F, -.15), dE, CIMA.clone().lerp(D, serve * .5), [mix(10, 34, serve), mix(12, 40, serve), 0]);
      if (serve > 0 && depois < 1) { const bd = band.position.clone().addScaledVector(F, -.255).addScaledVector(D, .12); bd.y += .012; braco(gar, 'R', serve * (1 - depois), bd, CIMA.clone().negate().addScaledVector(D, .55), F.clone().addScaledVector(D, -.2), CIMA.clone().addScaledVector(D, -.8), [34, 40, 0]); }
      if (bar) { const m = band.position.clone().addScaledVector(F, .02).addScaledVector(D, -.215); m.set(25.66, 1.72, -1.13); braco(gar, 'R', perto * .0, m, D, F, D); }
      if (festa > 0) braco(gar, 'R', festa, oD.clone().addScaledVector(F, .10).addScaledVector(D, .15).addScaledVector(CIMA, .40 + Math.sin(t * 9 + 1) * .03), D.clone().addScaledVector(F, .2), CIMA.clone().addScaledVector(F, .1), F.clone(), [84, 88, -30]);
    } });
  ilumina(gar, bar ? 25 : CM.L - .85 - 1.2 * faixa(s, 4, LG)); ambP.amb.forEach((v, i) => v.copy(gar.amb[i]));
  // chopp: na bandeja até o cliente pegar
  chopp.visible = true; const mao = lim((u - PEGA[0]) / (PEGA[1] - PEGA[0])) >= .5; if (mao) { chopp.position.copy(copoMao); chopp.quaternion.copy(copoQ); } else { chopp.position.set(.02, .011, -.07).applyMatrix4(band.matrixWorld); chopp.quaternion.identity(); } encher(bar ? faixa(u, 5.2, 7.1) : 1, bar);
}
function encher(q, bar) { const h = Math.max(.004, q * .117); liq.scale.y = h; liq.visible = q > .01; const b = .76 + q * .25; esp.position.y = .0115 + h; esp.scale.set(b, .5 + q * .5, b); esp.visible = q > .03; const y = band.position.y + .025 + h; jato.visible = !!bar && q > .002 && q < .985; jato.scale.y = Math.max(.01, 1.555 - y); jato.position.set(23.54, (1.555 + y) / 2, -2.598); }
/* Marcador do protagonista, como num jogo de futebol: aro no chão e seta sobre a cabeça */
const ouroM = basico(null, { color: '#e0a63c', transparent: true, depthWrite: false }), aro = new T.Mesh(new T.RingGeometry(.36, .405, 72).rotateX(-Math.PI / 2), ouroM), seta = new T.Mesh(new T.ConeGeometry(.095, .14, 4).rotateX(Math.PI), basico(null, { color: '#f0b544' })); aro.renderOrder = 1; aro.frustumCulled = seta.frustumCulled = false; cena.add(aro, seta);
/* Confete */
const NC = calmo ? 0 : 420, conf = new T.InstancedMesh(new T.PlaneGeometry(.045, .075), basico(null, { side: T.DoubleSide }), Math.max(1, NC)), co = new T.Object3D(); conf.frustumCulled = false; conf.visible = false; for (let i = 0; i < NC; i++) conf.setColorAt(i, new T.Color(['#f3f0ea', '#d8a540', '#17171a', '#c9c9cc'][i % 4])); cena.add(conf);
marca('gente'); prog(88); await respira();

/* ---------- Textos na tela ---------- */
// A caminhada e o tour usam o mesmo endereço (#node85). No mesmo site o tour abre por cima; no protótipo, em outra aba.
const TOUR = document.documentElement.dataset.tour, junto360 = !/^https?:/.test(TOUR);
function ligaTour(a, h) { if (junto360) a.onclick = e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); abreTour(h()); }; else { a.target = '_blank'; a.rel = 'noopener'; } if (!a.id) a.href = TOUR + '#' + h(); }
TEXTOS.forEach(t => { const d = document.createElement('div'); d.className = 'tx' + (t.a ? ' area' : '') + (t.u ? ' quadro' : ''); const h = document.createElement(t.a ? 'h2' : 'h3'), p = document.createElement('p'); h.textContent = t.h; p.textContent = t.p; d.append(h, p); palco.append(d); t.el = d; });
const nav = $('.areas'); AREAS.forEach(([n, , u]) => { const b = document.createElement('button'); b.textContent = n; b.onclick = () => ir(u); nav.append(b); });
CANTOS.forEach(c => { const b = document.createElement('a'); b.className = 'canto'; ligaTour(b, () => c[4]); b.innerHTML = '<i></i><span></span>'; b.lastChild.textContent = c[3]; b.setAttribute('aria-label', c[3] + ': abrir em 360 graus'); palco.append(b); c.el = b; c.v = V3(...c[0]); });
const viagem = $('#viagem'), curso = () => viagem.offsetHeight - innerHeight, ir = u => scrollTo({ top: viagem.offsetTop + paraR(u) / RF * curso(), behavior: calmo ? 'auto' : 'smooth' });


/* ---------- Modo claro e escuro ---------- */
const TOM = { // luz do telão, exposição, brilho e cor de cada modo
  claro: { fundo: '#f4f2ee', led: .55, neon: 0, tb: .95, tl: 1.5, sol: 1, ex: 1.75, pt: 1.38, st: 1.34, br: .07, lim: 2.2, vi: .10, cor: [1.015, 1, .975], amb: .55, ambF: 1, arte: .95, so: .62 },
  escuro: { fundo: '#0c0c0d', led: 1.5, neon: 1.5, tb: 1.55, tl: 4.2, sol: 0, ex: .95, pt: 1.32, st: 1.30, br: .13, lim: 1.5, vi: .42, cor: [1.03, 1, .955], amb: .34, ambF: 1, arte: 1.3, so: .78 }
};
let K = TOM[modoAt], corTela = [.42, .60, .38], mapaPronto = false;
async function modo(m) {
  const [mp, vt] = await mapa(m); modoAt = m; K = TOM[m]; document.documentElement.dataset.modo = m; const F = POS.fim, C = J.modos.claro;
  U.tMapa.value = mp; U.tVert.value = vt; U.tSonda.value = sondaD[m].t; U.uMax.value = J.max[m]; U.uMaxT.value = J.max.tela; U.uFundo.value.set(K.fundo); U.uClaro.value = m == 'claro' ? 1 : 0; U.uLed.value = K.led; U.uNeon.value = K.neon; uTB.value = K.tb; U.uSolC.value.setRGB(...C.cs.map(v => v * K.sol)); U.uSombK.value = K.so; U.uAmbM.value = K.amb; U.uAmbF.value = K.ambF; arteM.color.setScalar(K.arte); placas.forEach(p => p.color.setScalar(m == 'claro' ? .85 : 1.1));
  F.uEx.value = K.ex; F.uPt.value = K.pt; F.uSt.value = K.st; F.uBr.value = K.br; F.uVi.value = K.vi; F.uCor.value.set(...K.cor); POS.lim.value = K.lim; mapaPronto = false;
}
addEventListener('bdm-tema', e => modo(e.detail == 'dark' ? 'escuro' : 'claro').then(() => captura()));

/* ---------- Reflexos do ambiente: quatro pontos da casa ---------- */
const cinza = new T.WebGLCubeRenderTarget(4, { type: T.HalfFloatType }), CUBOS = [[15.4, 1.5, -8], [26, 1.7, .9], [40, 1.8, 1.5], [38, 4.9, .6]].map(p => ({ p: V3(...p), t: new T.WebGLCubeRenderTarget(128, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }) })), cubo = new T.CubeCamera(.08, 70, cinza);
U.tAmbA.value = U.tAmbB.value = cinza.texture;
function captura() { // desenha a casa em volta de cada ponto, com a luz do modo atual
  const v = [cli.gr, gar.gr, band, chopp, jato, conf, aro, seta, torcida.gr].map(o => [o, o.visible]); v.forEach(([o]) => o.visible = false); const vg = casa.map(c => [c.visible, c.position.y]); casa.forEach(c => c.position.y = 0); U.tAmbA.value = U.tAmbB.value = cinza.texture; U.uAmbK.value = 0; U.uRefK.value = 0; U.uCorte.value = -99; U.uPes.value.forEach(p => p.w = 0); const a = U.uAlto.value; U.uAlto.value = 0; const bg = cena.background; cena.background = new T.Color(modoAt == 'claro' ? '#8d8983' : '#0a0a0b'); tvM.visible = false; // as TVs ficam fora do reflexo: perto do ponto de captura, o gramado pintava os vidros de verde
  if (!cinza.ok) { const l = new T.Scene(); l.background = new T.Color(.12, .12, .12); cubo.renderTarget = cinza; R.autoClear = true; cubo.update(R, l); cinza.ok = 1; }
  R.autoClear = true; CUBOS.forEach((c, i) => { casa.forEach((g, k) => g.visible = i == 3 ? k < 5 : k == 0 || k == 5 && i == 0); enche(null); cubo.renderTarget = c.t; cubo.position.copy(c.p); U.uOlho.value.copy(c.p); cubo.updateMatrixWorld(); cubo.update(R, cena); }); R.autoClear = false; v.forEach(([o, x]) => o.visible = x); casa.forEach((c, i) => { c.visible = vg[i][0]; c.position.y = vg[i][1]; }); tvM.visible = true; U.uAlto.value = a; cena.background = bg; R.setRenderTarget(null); mapaPronto = true;
}
/* ---------- Sombra viva do cliente e do garçom, e reflexo do piso ---------- */
const somT = new T.WebGLRenderTarget(1024, 1024, { depthBuffer: true, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); somT.depthTexture = new T.DepthTexture(1024, 1024, T.UnsignedIntType); somT.depthTexture.minFilter = somT.depthTexture.magFilter = T.NearestFilter; U.tSomb.value = somT.depthTexture;
const cenaS = new T.Scene(), camS = new T.OrthographicCamera(-1.9, 1.9, 1.9, -1.9, .1, 12), opaco = new T.MeshBasicMaterial(); cenaS.matrixWorldAutoUpdate = false; const sC = new T.Group(), sG = new T.Group(); cli.sombra.forEach(o => sC.add(o)); gar.sombra.forEach(o => sG.add(o)); const bS = new T.Mesh(new T.CylinderGeometry(.19, .19, .015, 32), opaco); bS.matrixAutoUpdate = false; bS.frustumCulled = false; cenaS.add(sC, sG, bS);
function sombras(x, y, z) { const d = K.sol ? U.uSol.value : t1.set(.16, 1, .12).normalize(), al = t2.set(x, y + .85, z); if (gar.gr.visible && Math.hypot(gar.raiz.x - x, gar.raiz.z - z) < 3.2) { al.x = (x + gar.raiz.x) / 2; al.z = (z + gar.raiz.z) / 2; } camS.position.copy(al).addScaledVector(d, 6); camS.up.set(0, 0, -1); camS.lookAt(al); camS.updateMatrixWorld(); sG.visible = bS.visible = gar.gr.visible; bS.matrixWorld.copy(band.matrixWorld); U.uSombM.value.multiplyMatrices(camS.projectionMatrix, camS.matrixWorldInverse); R.setRenderTarget(somT); R.setClearColor(0xffffff, 1); R.clear(); R.render(cenaS, camS); }
const vazio = new T.DataTexture(new Uint8Array(4), 1, 1); vazio.needsUpdate = true; U.tRef.value = vazio; const refT = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter }), camR = new T.PerspectiveCamera();
function reflexo(u, t) { const y = u > 16.6 ? EY1 : 0, k = u > 16.2 && u < 17 ? Math.abs(u - 16.6) / .4 : u > 14.6 && u < 15 ? 1 : 1; U.uRefY.value = y; if (nivel < 2) { U.uRefK.value = 0; return; } camR.copy(cam); camR.position.y = 2 * y - cam.position.y; const al = alvo.clone(); al.y = 2 * y - al.y; camR.up.set(0, 1, 0); camR.lookAt(al); camR.updateMatrixWorld(); camR.projectionMatrix.copy(cam.projectionMatrix); camR.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
  const v = [aro, seta, conf].map(o => [o, o.visible]); v.forEach(([o]) => o.visible = false); U.uCorte.value = y + .025; U.uRefK.value = 0; U.tRef.value = vazio; U.uOlho.value.copy(camR.position); enche(camR, true); torcida.passo(camR, t, golT(), ver, 0, casa[1].position.y); R.setRenderTarget(refT); limpa(); R.render(cena, camR); U.uCorte.value = -99; U.tRef.value = refT.texture; U.uRefK.value = k; v.forEach(([o, x]) => o.visible = x); U.uOlho.value.copy(cam.position); }

// fundo na cor exata da página (alfa 0 = não passa pelo tom)
const GL = R.getContext(), limpa = () => { const f = U.uFundo.value; R.clear(true, true, false); GL.colorMask(true, true, true, true); GL.clearBufferfv(GL.COLOR, 0, [f.r, f.g, f.b, 0]); };

/* ---------- Quadro a quadro ---------- */
let W = 1, Hh = 1, dpr = 1, escala = 1, lentos = 0; const alvo = V3(), pr = V3(), ver = [true, false, false, false, false, true];
function medir() { W = palco.clientWidth; Hh = palco.clientHeight; const mp = cel.matches ? 1.5e6 : 3.4e6; dpr = Math.min(devicePixelRatio, cel.matches ? 1.75 : 2, Math.sqrt(mp / (W * Hh))) * escala; dpr = Math.max(dpr, .5); R.setPixelRatio(dpr); R.setSize(W, Hh, false); const w = R.domElement.width, h = R.domElement.height; POS.tam(w, h, nivel > 0 ? 4 : 0); POS.op.foco = nivel > 2; POS.op.brilho = nivel > 0; POS.raio.value = h / 135; refT.setSize(w >> 1, h >> 1); U.uTelaPx.value.set(1 / w, 1 / h); cam.aspect = W / Hh; cam.updateProjectionMatrix(); }
// curva suave que passa pelos pontos sem voltar atrás, e o caminho de volta (de y para x)
function curvaM(P) { const n = P.length, h = [], d = [], m = []; for (let i = 0; i < n - 1; i++) { h[i] = P[i + 1][0] - P[i][0]; d[i] = (P[i + 1][1] - P[i][1]) / h[i]; } m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
  return x => { if (x <= P[0][0]) return P[0][1]; if (x >= P[n - 1][0]) return P[n - 1][1]; let i = 0; while (x > P[i + 1][0]) i++; const t = (x - P[i][0]) / h[i], a = t * t, b = a * t; return (2 * b - 3 * a + 1) * P[i][1] + (b - 2 * a + t) * h[i] * m[i] + (3 * a - 2 * b) * P[i + 1][1] + (b - a) * h[i] * m[i + 1]; }; }
const volta = (f, y, b) => { let a = 0; for (let i = 0; i < 26; i++) { const m = (a + b) / 2; if (f(m) < y - 1e-4) a = m; else b = m; } return b; };
const posS = curvaM(PASSO), deR = curvaM(RITMO.map(([u, r]) => [r, u])), paraR = u => u <= 0 ? 0 : u >= FIM ? RF : volta(deR, u, RF);
function camera(u, x, y, z) {
  let i = 1; while (i < CAM.length - 1 && CAM[i].u < u) i++; const K = q => cel.matches ? { ...q, ...(q.m.p ? { o: null } : q.m.o ? { p: null } : {}), ...q.m } : q, a = K(CAM[i - 1]), b = K(CAM[i]), t = suave(lim((u - a.u) / (b.u - a.u)));
  const gi = mix(a.giro, b.giro, t) * Math.PI / 180, al = mix(a.alto, b.alto, t) * Math.PI / 180, H = mix(a.H, b.H, t), d = H / (2 * Math.tan(cam.fov * Math.PI / 360)), sg = Math.sin(gi), cg = Math.cos(gi), pt = q => q.p || [x + q.o[0] * cg + q.o[2] * sg, y + q.o[1], z - q.o[0] * sg + q.o[2] * cg], A = pt(a), C = pt(b);
  alvo.set(mix(A[0], C[0], t), mix(A[1], C[1], t), mix(A[2], C[2], t)); cam.position.set(alvo.x + d * sg * Math.cos(al), alvo.y + d * Math.sin(al), alvo.z + d * cg * Math.cos(al)); cam.lookAt(alvo);
  cam.near = u > 20 ? mix(1, d - (cel.matches ? 2.7 : 3.3), faixa(u, 20.4, 21.2)) : Math.max(1, d - 30); cam.far = d + 70; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}

let golIni = -1, tAg = 0; const golT = () => golIni < 0 ? -1 : tAg - golIni;
// jogo no telão: laço de jogada, e o gol quando o cliente recebe o chopp
function filme(festa, dt) { if (!jogo) return; const [a, b, c] = jogo.partes; if (vid.readyState < 2) return; if (vid.paused && !document.hidden) vid.play().catch(() => { }); const t = vid.currentTime; if (festa) { if (!filme.g) { filme.g = 1; vid.currentTime = b; } else if (t > c - .12) vid.currentTime = jogo.festa || b; } else { if (filme.g) { filme.g = 0; vid.currentTime = a; } else if (t > b - .10) vid.currentTime = a; } const i = lim(t * jogo.fps | 0, 0, jogo.cor.length - 1), q = jogo.cor[i]; for (let k = 0; k < 3; k++) corTela[k] = mix(corTela[k], q[k], lim(dt * 14)); }
let uS = 0, tAnt = 0, areaAt = '', fotoAt = 0, uAt = 0, tCub = 0;
// o cliente segue a rolagem em passo de gente: sai devagar, e só corre se ficar muito para trás
function segue(uA, dt) {
  const d = uA - uS; if (calmo || Math.abs(d) > 7) { uS = uA; return; } if (!(dt > 0) || !d) return; let p = d * (1 - Math.exp(-dt * 6)); const a = posS(uS), x = Math.max(0, Math.abs(posS(uA) - a) - 4), teto = (mix(1.45, 3.2, faixa(a, 1.5, 14)) + .55 * x + .13 * x * x) * dt, anda = Math.abs(posS(uS + p) - a); if (anda > 1e-6 && anda > teto) p *= teto / anda; uS += p;
}
function quadro(ms) {
  requestAnimationFrame(quadro); const dt = Math.min(.05, (ms - tAnt) / 1000 || .016); tAnt = ms; const topo = viagem.getBoundingClientRect(); if (topo.bottom < -40 || document.hidden || !camada.hidden) { if (!vid.paused) vid.pause(); return; }
  const uA = deR(lim(-topo.top / curso()) * RF); segue(uA, dt); desenha(uS, dt, ms / 1000);
  // se a placa não acompanha, tira primeiro o que menos se nota: foco, nitidez, reflexo
  if (dt > .030) { if (++lentos > 34) { lentos = 0; if (nivel > 2) nivel = 2; else if (escala > .72) escala -= .14; else if (nivel > 0) nivel--; medir(); } } else lentos = Math.max(0, lentos - .6);
}
// borda do piso do Camarote quando a câmera chega perto: fecha o corte com a laje, a fita de luz e o fundo
const laje = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ glslVersion: T.GLSL3, depthFunc: T.AlwaysDepth, uniforms: { ...comum({}), uB: { value: new T.Vector2() } }, vertexShader: 'uniform vec2 uB;out vec2 vS;void main(){vS=position.xy;gl_Position=vec4(position.xy,-1.,1.);}', fragmentShader: 'precision highp float;precision highp sampler2D;' + LUZ + 'uniform vec2 uB;in vec2 vS;out vec4 o;void main(){float d=(uB.x-vS.y)*uB.y;if(d<0.)discard;if(d<.045)o=vec4(vec3(1.,.80,.56)*1.5*smoothstep(0.,.008,d)*smoothstep(.045,.037,d)+.004,1.);else if(d<.34)o=vec4(vec3(.020,.018,.017)*(1.-.5*smoothstep(.05,.34,d)),1.);else o=vec4(uFundo,0.);}' })); laje.frustumCulled = false; laje.renderOrder = 99; laje.visible = false; cena.add(laje);
function borda(u) {
  if (!(laje.visible = u > 20.4)) return; const fy = cam.getWorldDirection(t1).y, al = Math.asin(-fy), n = cam.near, v = (EY1 - cam.position.y + n * Math.sin(al)) / Math.cos(al), hh = n * Math.tan(cam.fov * Math.PI / 360);
  laje.material.uniforms.uB.value.set(v / hh, hh * Math.cos(al)); if (v / hh < -1) laje.visible = false;
}
function desenha(u, dt, t) {
  uAt = u; tAg = t; U.uT.value = t; R.info.reset(); const s = posS(u), festa = u > GOL, [x, z] = plano2(s), gy = chaoS(s), gol = faixa(u, 21.5, 21.72); if (festa && golIni < 0) golIni = t; else if (!festa) golIni = -1; U.uGol.value = gol; filme(festa, dt);
  U.uTela.value.setRGB(...corTela.map((v, i) => mix(v, [1.0, .78, .42][i] * (.75 + .25 * Math.sin(t * 8)), gol * .8) * K.tl));
  cliente(s, u, dt, t); garcom(u, dt, t); camera(u, x, gy, z); U.uOlho.value.copy(cam.position); borda(u);
  const mk = faixa(u, 1.3, 2) * (1 - faixa(u, 20, 20.6)), noDeg = faixa(s, CM.base - .9, CM.base - .4) * (1 - faixa(s, CM.topo + .3, CM.topo + .8)); aro.position.set(x, chao(s) + .012, z); ouroM.opacity = mk * (1 - noDeg) * .95; aro.visible = ouroM.opacity > .01; seta.visible = mk > .02; seta.scale.setScalar(Math.max(.01, mk)); seta.position.set(x, gy + cli.P.h + .33 + Math.sin(t * 3) * .035, z); seta.rotation.y = t * 1.4;
  // o mezanino pousa sobre a Tribuna quando o cliente começa a subir; a fachada depois da porta abre para a Geral aparecer
  const mz = faixa(u, 14.9, 16.2), mu = faixa(u, 16.5, 17.2) * (1 - faixa(u, 19.25, 19.8)), fa = faixa(u, 5.05, 5.9); casa[1].visible = mz > 0; casa[1].position.y = queda(u); U.uAlto.value = mz; casa[2].visible = mu > 0; casa[2].position.y = casa[1].position.y - 3.05 * (1 - mu); { const pa = faixa(u, 10.05, 10.7) * (1 - faixa(u, 13.1, 13.7)); casa[3].visible = pa < .995; casa[3].position.y = -3.9 * pa; } casa[5].visible = fa < .995; casa[5].position.y = -6.4 * fa; ver[1] = ver[3] = mz > 0;
  // reflexos do ambiente: passa de um ponto da casa para o outro conforme a posição
  { const g = u < 5 ? 0 : u < 6 ? u - 5 : u < 8.6 ? 1 : u < 9.8 ? 1 + (u - 8.6) / 1.2 : u < 15.4 ? 2 : u < 16.8 ? 2 + (u - 15.4) / 1.4 : 3, i = Math.min(2, g | 0); if (mapaPronto) { U.tAmbA.value = CUBOS[i].t.texture; U.tAmbB.value = CUBOS[i + 1].t.texture; U.uAmbK.value = suave(lim(g - i)); } }
  { let i = 0; const P4 = U.uPes.value; for (const p of [cli, gar]) for (let k = 0; k < 2; k++, i++) { const q = p.pes; if (q && (p != gar || gar.gr.visible)) P4[i].set(q[k * 3], q[k * 3 + 1], q[k * 3 + 2], .17); else P4[i].w = 0; } }
  conf.visible = festa && NC > 0; if (conf.visible) { for (let i = 0; i < NC; i++) { const q = i * 7.31, f = .9 + (i % 5) * .15; co.position.set(39.6 + (q * 1.7) % 9.6, EY1 + 4.6 - ((golT() * f + (q % 5.6)) % 5.9), -4.6 + (q * 2.3) % 9.4); co.rotation.set(t * 3 + q, t * 2 + q, q); co.updateMatrix(); conf.setMatrixAt(i, co.matrix); } conf.instanceMatrix.needsUpdate = true; }
  sombras(x, gy, z); reflexo(u, t); enche(cam); torcida.passo(cam, t, golT(), ver, cel.matches ? 11 : 15, casa[1].position.y);
  R.setRenderTarget(POS.cenaT); limpa(); R.render(cena, cam); const dF = cam.position.distanceTo(t1.set(x, gy + 1, z)); const fl = faixa(u, 10.2, 10.8) * (1 - faixa(u, 12, 12.6)) + faixa(u, 20.2, 20.9); POS.aplica(cam, dF, dF * ((K.sol ? .72 : .6) + fl * 1.6), t); interfaceU(u);
}
function interfaceU(u) {
  $('#abre').style.opacity = 1 - faixa(u, .75, 1.25); $('#abre').style.visibility = u > 1.3 ? 'hidden' : ''; $('#trilha').style.transform = `scaleX(${paraR(u) / RF})`; $('#lado').style.visibility = u < 1.25 ? 'hidden' : '';
  const pj = (a, b, c) => { pr.set(a, b, c).project(cam); return [(pr.x * .5 + .5) * W, (-pr.y * .5 + .5) * Hh]; }; let prox = 1e5, chaoOp = 0;
  for (let i = TEXTOS.length - 1; i >= 0; i--) { const q = TEXTOS[i], e = q.el.style; let op;
    if (q.u) op = faixa(u, q.u[0], q.u[0] + .22) * (1 - faixa(u, q.u[1] - .22, q.u[1])); // quadro
    else { const fora = q.z != null; op = fora ? faixa(u, 1.95, 2.35) * (1 - faixa(u, 4.15, 4.55)) : faixa(u, 5.95, 6.4) * (1 - faixa(u, 8.5, 8.9)); if (op > 0) { let [X, Yt] = fora ? pj(12.48, 0, q.z) : pj(q.x, 0, 3.92); if (cel.matches) { X = Math.min(Math.max(16, X), prox - (q.a ? 300 : 236) - 26); prox = Math.max(16, X); } if (X < -480 || X > W + 40) op = 0; chaoOp = Math.max(chaoOp, op); e.transform = `translate(${X}px,${Math.min(Yt + (cel.matches ? 34 : 58), Hh - (cel.matches ? 190 : q.a ? 150 : 132))}px)`; } }
    e.visibility = op > .01 ? 'visible' : 'hidden'; e.opacity = op; }
  $('#base').style.opacity = chaoOp * .92;
  for (const c of CANTOS) { const op = faixa(u, c[1], c[1] + .25) * (1 - faixa(u, c[2] - .25, c[2])); let ok = op > .02; if (ok) { const [X, Y] = pj(...c[0]); ok = X > 26 && X < W - 26 && Y > 100 && Y < Hh - 90; if (ok) { c.el.style.transform = `translate(${X}px,${Y}px)`; c.el.classList.toggle('esq', X > W - 210); c.el.classList.toggle('mudo', !cel.matches && Y < 176 && X > W - 780); } } c.el.style.visibility = ok ? 'visible' : 'hidden'; c.el.style.opacity = op; }
  const ft = fotoDe(u); if (ft != fotoAt) { fotoAt = ft; $('#ver360').href = TOUR + '#node' + ft; const a3 = document.querySelector('.casa-abas .a3'); if (a3) a3.href = TOUR + '#node' + ft; } let ar = ''; for (const [n, q] of AREAS) if (u >= q) ar = n; if (u > VOLTA && u < AREAS[4][1]) ar = 'Geral'; if (ar != areaAt) { areaAt = ar; [...nav.children].forEach(b => { const eu = b.textContent == ar; b.setAttribute('aria-current', eu); if (eu && nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: b.offsetLeft - (nav.clientWidth - b.offsetWidth) / 2, behavior: 'smooth' }); }); }
}

/* ---------- Ligação com o tour 360° ---------- */
const uDe = s => volta(posS, s, FIM);
const fotoDe = u => { const s = posS(u); return FOTOS.reduce((a, b) => Math.abs(b[0] - s) < Math.abs(a[0] - s) ? b : a)[1]; }, uFoto = n => LUGAR[n] == null ? null : Math.max(1.35, uDe(LUGAR[n]));
const pula = u => { if (u == null) return; uS = u; scrollTo({ top: viagem.offsetTop + paraR(u) / RF * curso(), behavior: 'instant' }); };
let ultimo = null; const camada = $('#tour');
function abreTour(h) { ultimo = null; const q = camada.querySelector('iframe'); if (q) q.contentWindow.location.hash = '#' + h; else { const f = document.createElement('iframe'); f.title = 'Tour 360° do Bar da Massa'; f.allow = 'fullscreen; gyroscope; accelerometer'; f.src = TOUR + '?caminhada=1#' + h; camada.prepend(f); } camada.hidden = false; document.documentElement.style.overflow = 'hidden'; $('#fechaTour').focus({ preventScroll: true }); }
function fechaTour() { if (camada.hidden) return; camada.hidden = true; document.documentElement.style.overflow = ''; if (ultimo != null) pula(uFoto(ultimo)); $('#ver360').focus({ preventScroll: true }); }
$('#fechaTour').onclick = fechaTour; addEventListener('keydown', e => { if (e.key == 'Escape') fechaTour(); });
addEventListener('message', e => { if (e.origin != location.origin || !e.data || e.data.bdm != 'tour') return; if (e.data.n) ultimo = e.data.n; if (e.data.fecha) fechaTour(); });
function doEndereco() { const m = location.hash.match(/^#node(\d+)/); if (m) { pula(uFoto(+m[1])); return true; } const a = AREAS.find(a => '#' + a[0].toLowerCase() == location.hash); if (a) { pula(a[2]); return true; } return false; }
addEventListener('hashchange', doEndereco); ligaTour($('#ver360'), () => 'node' + fotoDe(uAt));


/* ---------- Início ---------- */
await modo(modoAt); medir(); prog(92); await respira();
// ensaio: compila e desenha cada parte uma vez, fora da vista, para nada travar durante a rolagem
R.domElement.style.visibility = 'hidden'; casa.forEach(c => c.visible = true); captura(); marca('reflexos'); prog(96); await respira();
{ const w = nivel, L = [0, 5.6, 8, 10.8, 13.6, 17.6, 20.9, 22.2]; addEventListener('resize', medir); POS.tam(96, 54, w > 0 ? 4 : 0); refT.setSize(48, 27); for (const u of L) { desenha(u, .05, 1 + u); await respira(); } golIni = -1; [cli, gar].forEach(p => { p.antes = null; p.vel = p.amp = p.lado = 0; }); medir(); } R.domElement.style.visibility = ''; marca('ensaio');
$('#carga').remove(); $('#abre').classList.add('ok');
if (location.hash == '#fps') { // medidor de fluidez: abrir a página com #fps no fim do link
  const d = document.createElement('div'); d.id = 'fps'; d.style.cssText = 'position:fixed;left:16px;bottom:16px;z-index:30;background:#121212;color:#fff;padding:6px 10px;border-radius:4px;max-width:calc(100vw - 32px)'; document.body.append(d); let n = 0, t0 = performance.now(), pior = 0, ant = t0, tudo = [];
  (function f(t) { requestAnimationFrame(f); n++; pior = Math.max(pior, t - ant); ant = t; if (t - t0 > 1000) { tudo.push(Math.round(n * 1000 / (t - t0))); d.textContent = `quadros por segundo: ${tudo.slice(-9).join(' ')} | pior quadro ${pior.toFixed(0)} ms | nível ${nivel} | nitidez ${dpr.toFixed(2)} | ${(R.info.render.triangles / 1e3).toFixed(0)} mil triângulos, ${R.info.render.calls} peças, ${torcida.n} pessoas | ${MARCAS.join(', ')}`; n = 0; t0 = t; pior = 0; } })(t0);
}
window.cena3d = { desenha, posS, FIM, paraR, RF, R, cam, U, CAM, TEXTOS, cli, gar, casa, plano2, chao, uFoto, fotoDe, POS, TOM, modo, captura, torcida, vid, filme, medir, nivel: v => { nivel = v; medir(); }, ensaio: v => { if (v) { POS.tam(96, 54, 0); refT.setSize(48, 27); } else medir(); } }; if (!doEndereco()) tAnt = performance.now(); requestAnimationFrame(quadro);
