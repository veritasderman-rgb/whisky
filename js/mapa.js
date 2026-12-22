// Přelet nad mapou: glóbus, oddálení podle vzdálenosti a přiblížení k palírně. Data Natural Earth (volné dílo).
import { geoOrthographic, geoPath, geoGraticule10, geoInterpolate, geoDistance, feature, mesh } from '../vendor/geo.min.js';
import { MESTA } from './mista.js';
const ease = t => t < 0 ? 0 : t > 1 ? 1 : t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
let data;
const nacti = () => data ||= Promise.all(['svet', 'blizko', 'globus'].map(n => fetch(`data/${n}.json`).then(r => { if (!r.ok) throw Error('mapa'); return r.json(); }))).then(([s, b, gl]) => {
  const blizko = {};
  for (const [k, o] of Object.entries(b)) {
    const [x0, y0, x1, y1] = o.box, kraj = (p, q) => (p[0] === q[0] && (p[0] === x0 || p[0] === x1)) || (p[1] === q[1] && (p[1] === y0 || p[1] === y1)), cary = [];
    for (const poly of o.zeme) for (const R of poly) { let c = [R[0]]; for (let i = 1; i <= R.length; i++) { const p = R[i - 1], q = R[i % R.length]; if (kraj(p, q)) { if (c.length > 1) cary.push(c); c = [q]; } else c.push(q); } if (c.length > 1) cary.push(c); }
    blizko[k] = { zeme: { type: 'MultiPolygon', coordinates: o.zeme.map(p => p.map(R => [...R, R[0]])) }, pobrezi: { type: 'MultiLineString', coordinates: cary }, hranice: { type: 'MultiLineString', coordinates: o.hranice } };
  }
  const kusy = (list, bod) => list.map(c => { const l = bod(c), k = [0, 0, 0]; for (const [x, y] of l) { const a = x * Math.PI / 180, e = y * Math.PI / 180; k[0] += Math.cos(e) * Math.cos(a); k[1] += Math.cos(e) * Math.sin(a); k[2] += Math.sin(e); } const st = [Math.atan2(k[1], k[0]) * 180 / Math.PI, Math.atan2(k[2], Math.hypot(k[0], k[1])) * 180 / Math.PI]; return { c, st, r: Math.max(...l.map(p => geoDistance(st, p))) }; });
  const zeme = feature(s, s.objects.land), pol = (zeme.features || [zeme]).flatMap(f => f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates);
  return { hrube: { zeme: feature(gl, gl.objects.land), hranice: mesh(gl, gl.objects.countries, (a, b) => a !== b) }, zeme: kusy(pol, c => c[0]), hranice: kusy(mesh(s, s.objects.countries, (a, b) => a !== b).coordinates, c => c), blizko, sit: geoGraticule10() };
});
nacti().catch(() => { data = null; });

export class Mapa {
  constructor(canvas) { this.c = canvas; this.g = canvas.getContext('2d'); this.beh = 0; }
  zrus() { this.beh++; }
  // z, do: [šířka, délka]; vrací true po doletu, false při zrušení nebo bez dat
  async let(z, misto, trvani = 5200, drz = 2300) {
    const beh = ++this.beh; let D; try { D = await nacti(); } catch { return false; } if (beh !== this.beh) return false;
    const W = this.c.width = Math.min(1600, innerWidth), H = this.c.height = Math.round(W * innerHeight / innerWidth);
    const A = [z[1], z[0]], B = [misto[1], misto[0]], d = geoDistance(A, B), po = geoInterpolate(A, B), blizko = W * 10.2, stred = Math.max(H * .44, Math.min(blizko * .8, W / Math.max(.05, d * 1.9)));
    const zac = z.start ? H * .44 : blizko, tr = d < .02 ? trvani * .6 : trvani;
    return new Promise(ok => { const t0 = performance.now(); const f = () => {
      if (beh !== this.beh) return ok(false); const cas = performance.now() - t0, t = cas / tr;
      this.kresli(D, W, H, t, cas, { A, B, po, blizko, stred, zac, misto, prime: z.start }); if (cas > tr + drz) return ok(true); requestAnimationFrame(f); }; f(); });
  }
  kresli(D, W, H, t, cas, { A, B, po, blizko, stred, zac, misto, prime }) {
    const g = this.g, u = ease(lin(t, .08, .9)), s = Math.exp(Math.log(zac) + (Math.log(blizko) - Math.log(zac)) * ease(lin(t, prime ? .3 : 0, 1)) - (prime ? 0 : (Math.log((zac + blizko) / 2) - Math.log(stred)) * Math.pow(Math.sin(Math.PI * lin(t, 0, 1)), 1.4)));
    const p = po(u), P = geoOrthographic().rotate([-p[0], -p[1]]).scale(s).translate([W * .5, H * .47]).clipAngle(90).clipExtent([[-20, -20], [W + 20, H + 20]]).precision(.6), cesta = geoPath(P, g);
    g.fillStyle = '#120B09'; g.fillRect(0, 0, W, H);
    g.beginPath(); cesta({ type: 'Sphere' }); const m = g.createRadialGradient(W * .42, H * .36, 0, W * .5, H * .5, Math.max(W * .62, Math.min(s, W))); m.addColorStop(0, '#2c1a13'); m.addColorStop(1, '#170d0a'); g.fillStyle = m; g.fill();
    g.beginPath(); cesta(D.sit); g.strokeStyle = 'rgba(208,138,78,.13)'; g.lineWidth = 1; g.stroke();
    const N = D.blizko[misto[2]], a = N ? ease(lin(Math.log(s), Math.log(blizko * .34), Math.log(blizko * .72))) * lin(t, .55, .7) : 0;
    const vrstva = (zeme, pobr, hran, al) => { if (al <= 0) return; g.globalAlpha = al; g.beginPath(); cesta(zeme); g.fillStyle = '#5a3220'; g.fill(); g.beginPath(); cesta(pobr); g.strokeStyle = 'rgba(232,170,112,.75)'; g.lineWidth = W / 1100; g.stroke(); g.beginPath(); cesta(hran); g.setLineDash([5, 4]); g.strokeStyle = 'rgba(240,230,212,.32)'; g.stroke(); g.setLineDash([]); g.globalAlpha = 1; };
    if (a < 1) { if (s < H * 1.5) vrstva(D.hrube.zeme, D.hrube.zeme, D.hrube.hranice, 1 - a); else { const okruh = Math.asin(Math.min(1, Math.hypot(W, H) * .56 / s)), vid = l => l.filter(k => geoDistance(k.st, p) < okruh + k.r).map(k => k.c), z = { type: 'MultiPolygon', coordinates: vid(D.zeme) }; vrstva(z, z, { type: 'MultiLineString', coordinates: vid(D.hranice) }, 1 - a); } } if (N) vrstva(N.zeme, N.pobrezi, N.hranice, a);
    if (!prime && u < 1) { g.beginPath(); cesta({ type: 'LineString', coordinates: Array.from({ length: 41 }, (_, i) => po(u * i / 40)) }); g.strokeStyle = '#D08A4E'; g.lineWidth = W / 480; g.globalAlpha = 1 - lin(t, .75, .9); g.stroke(); g.globalAlpha = 1; }
    const q = lin(t, .86, 1); if (q <= 0) return; const px = W / 1600;
    g.textBaseline = 'middle'; g.font = `400 ${25 * px}px 'EB Garamond'`; const b = P(B);
    for (const [n, la, lo] of MESTA) { const c = P([lo, la]); if (!c || c[0] < 40 || c[0] > W - 150 * px || c[1] < 30 || c[1] > H * .8 || Math.hypot(c[0] - b[0], (c[1] - b[1]) * 2) < 90 * px || n === misto[3]) continue; g.globalAlpha = q * .8; g.fillStyle = '#B39D86'; g.beginPath(); g.arc(c[0], c[1], 3.4 * px, 0, 7); g.fill(); g.fillText(n, c[0] + 11 * px, c[1]); }
    g.globalAlpha = q; const k = (cas / 1700) % 1; g.strokeStyle = `rgba(208,138,78,${.8 * (1 - k)})`; g.lineWidth = 3 * px; g.beginPath(); g.arc(b[0], b[1], (12 + 62 * k) * px, 0, 7); g.stroke();
    const r = 14 * px * (1.6 - .6 * q); g.fillStyle = '#F0E6D4'; g.beginPath(); g.moveTo(b[0], b[1] - r); g.lineTo(b[0] + r, b[1]); g.lineTo(b[0], b[1] + r); g.lineTo(b[0] - r, b[1]); g.fill();
    g.font = `600 ${58 * px}px 'Cormorant Garamond'`; g.lineJoin = 'round'; g.strokeStyle = 'rgba(18,11,9,.85)'; g.lineWidth = 9 * px; g.strokeText(misto[3], b[0] + 32 * px, b[1] - 3 * px); g.fillText(misto[3], b[0] + 32 * px, b[1] - 3 * px); g.globalAlpha = 1;
  }
}
