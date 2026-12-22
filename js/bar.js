// Vlastní scéna baru (když nechceš obraz z YouTube) a praskání krbu.
export function spustBar(c) {
  const g = c.getContext('2d'); let W, H; const sv = Array.from({ length: 26 }, (_, i) => ({ x: Math.random(), y: .08 + Math.random() * .5, r: .02 + Math.random() * .05, f: Math.random() * 6, b: ['255,176,92', '255,140,66', '226,98,48', '255,206,140'][i % 4] }));
  const jis = Array.from({ length: 34 }, () => ({ x: Math.random(), f: Math.random(), r: .5 + Math.random() }));
  const vel = () => { W = c.width = Math.min(1280, innerWidth); H = c.height = W * innerHeight / innerWidth; }; addEventListener('resize', vel); vel();
  let posl = 0;
  const kresli = t => {
    requestAnimationFrame(kresli); if (t - posl < 40 || c.style.opacity === '0') return; posl = t; t /= 1000;
    const p = g.createLinearGradient(0, 0, 0, H); p.addColorStop(0, '#140b08'); p.addColorStop(.62, '#2b120a'); p.addColorStop(1, '#0d0705'); g.globalCompositeOperation = 'source-over'; g.fillStyle = p; g.fillRect(0, 0, W, H);
    g.globalCompositeOperation = 'lighter';
    const blik = .82 + .1 * Math.sin(t * 7.1) + .08 * Math.sin(t * 11.7 + 1);
    const o = g.createRadialGradient(W * .5, H * 1.02, 0, W * .5, H * 1.02, W * .62); o.addColorStop(0, `rgba(255,112,32,${.42 * blik})`); o.addColorStop(.4, `rgba(180,58,18,${.2 * blik})`); o.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = o; g.fillRect(0, 0, W, H);
    for (const s of sv) { const x = (s.x + Math.sin(t * .03 + s.f) * .03) * W, y = s.y * H, r = s.r * W, a = .1 + .07 * Math.sin(t * .5 + s.f); const q = g.createRadialGradient(x, y, r * .1, x, y, r); q.addColorStop(0, `rgba(${s.b},${a})`); q.addColorStop(.82, `rgba(${s.b},${a * .75})`); q.addColorStop(1, `rgba(${s.b},0)`); g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
    for (const s of jis) { const q = (t * .06 * s.r + s.f) % 1; g.fillStyle = `rgba(255,150,60,${.8 * Math.sin(q * 3.14)})`; g.beginPath(); g.arc((s.x + Math.sin(t * .7 + s.f * 20) * .015) * W, H * (1 - q * .85), 1.4 * s.r, 0, 7); g.fill(); }
  };
  requestAnimationFrame(kresli);
}
let ctx, zisk, bezi;
export function ohen(v) {
  if (!ctx) { if (!v) return; ctx = new AudioContext(); zisk = ctx.createGain(); zisk.gain.value = 0; zisk.connect(ctx.destination);
    const n = ctx.sampleRate * 6, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { l = (l + .02 * (Math.random() * 2 - 1)) / 1.02; d[i] = l * 2.2 * Math.min(1, i / 9000, (n - i) / 9000 + .2); }
    const s = ctx.createBufferSource(); s.buffer = b; s.loop = true; const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 420; s.connect(f).connect(zisk); s.start(); }
  ctx.resume(); zisk.gain.linearRampToValueAtTime(v / 100 * .8, ctx.currentTime + 1);
  if (!bezi) { bezi = true; const praskni = () => { if (zisk.gain.value > .01) { const n = 200 + Math.random() * 1400 | 0, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / n * 7); const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = 900 + Math.random() * 3200; g.gain.value = .15 + Math.random() * .7; s.connect(f).connect(g).connect(zisk); s.start(); } setTimeout(praskni, Math.random() < .3 ? 40 + Math.random() * 90 : 200 + Math.random() * 1300); }; praskni(); }
}
