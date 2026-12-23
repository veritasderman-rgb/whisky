// Vykreslená lahev (Blender): každé světlo je zvlášť obrázek a skládá se až tady, takže se světlo na skle může hýbat.
// Whisky, která nemá složku lahve/<id>, se ukáže jako jednodušší 3D lahev z lahev.js.
const SVETLA = ['zaklad', 'ohen', 'pozadi', 's1', 's2', 's3', 's4'];
const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t), usek = (t, a, b) => ease((t - a) / (b - a));
const obr = src => new Promise((ok, ne) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ne(new Error(src)); i.src = src; });

const VS = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D t0,t1,t2,t3,t4,t5,t6,tP; uniform vec2 uR; uniform float uV[7]; uniform float uK,uT,uF,uZ,uKour,uNalit,uKon,uKryt; uniform vec3 uC; out vec4 o;
vec3 lo(vec3 e){ vec3 a=min(pow(e,vec3(2.2)),.985); return a/(1.-a); }
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; }
vec3 svetlo(vec2 q){ // plná scéna, q v pixelech obrázku 2400 x 1080
  vec2 u=q/vec2(2400.,1080.); float prava=mix(.14,1.,1.-smoothstep(1290.,1440.,q.x)); prava=mix(prava,1.,uK);
  return lo(texture(t0,u).rgb)*uV[0]+lo(texture(t1,u).rgb)*uV[1]+lo(texture(t2,u).rgb)*uV[2]*prava+lo(texture(t3,u).rgb)*uV[3]+lo(texture(t4,u).rgb)*uV[4]+lo(texture(t5,u).rgb)*uV[5]+lo(texture(t6,u).rgb)*uV[6]; }
vec3 kus(int i,vec2 v){ v=clamp(v,vec2(1.),vec2(289.,519.)); return lo(texture(tP,(v+vec2(float(i%4)*290.,float(i/4)*520.))/vec2(1160.,1040.)).rgb); }
vec3 prazdna(vec2 v){ vec3 s=vec3(0.); for(int i=0;i<7;i++) s+=kus(i,v)*uV[i]; return s; }
void main(){
  vec2 px=vec2(gl_FragCoord.x,uR.y-gl_FragCoord.y); float m=min(uR.x/1920.,uR.y/1080.);
  vec2 q=(px-uR*.5)/m+vec2(960.,540.); q.x+=480.*(1.-uK); // v klidu se obraz posune na střed
  vec2 st=mix(vec2(1050.,760.),vec2(1010.,640.),uK); q=(q-st)/uZ+st;
  vec3 c=svetlo(clamp(q,vec2(1.),vec2(2399.,1079.)));
  vec2 v=q-vec2(1050.,520.);
  if(v.x>0.&&v.y>0.&&v.x<290.&&v.y<520.&&uF<.999){
    float kraj=smoothstep(0.,14.,v.x)*smoothstep(290.,276.,v.x)*smoothstep(0.,14.,v.y)*smoothstep(520.,506.,v.y);
    float yL=mix(890.,770.,uF)+sin(q.x*.09+uT*17.)*1.6*uNalit, w=97.*pow(clamp(uF*.94+.06,0.,1.),.36);
    float plna=q.y>905.?uF:smoothstep(-1.5,1.5,q.y-yL); vec3 e=prazdna(v); c=mix(c,mix(e,c,plna),kraj);
    float el=length(vec2((q.x-1193.)/w,(q.y-yL)/9.)); // hladina
    if(uF>.01){ vec3 hl=svetlo(vec2(1193.+(q.x-1193.)*97./w,770.+(q.y-yL))); c=mix(c,hl,smoothstep(1.06,.94,el)*(1.-smoothstep(.9,1.,uF)*0.)); }
  }
  if(uNalit>0.){ float yL=mix(890.,770.,uF), sir=mix(5.2,3.1,smoothstep(0.,yL,q.y))+sin(q.y*.045-uT*26.)*.5; float dx=q.x-1193.-sin(q.y*.006+uT*3.)*1.2, a=smoothstep(sir+1.2,sir-1.,abs(dx))*step(q.y,min(yL,uKon))*uNalit;
    vec3 p=uC*(.42+.9*pow(max(0.,1.-abs(dx+sir*.35)/sir),3.))+vec3(1.,.8,.5)*pow(max(0.,1.-abs(dx+sir*.45)/(sir*.4)),2.)*.7; c=mix(c,p*(uV[0]+.15),a*.84); }
  if(uKour>0.){ vec2 k=vec2(q.x*.0034,q.y*.0024+uT*.055); float f=fbm(k+vec2(fbm(k*1.7+uT*.03),uT*.012)*1.5); f=smoothstep(.42,.86,f); float mi=exp(-pow((q.x-1010.)/420.,2.))*smoothstep(1000.,560.,q.y)*smoothstep(-160.,300.,q.y);
    c+=vec3(.5,.36,.25)*f*mi*uKour*(uV[1]*.6+.4); }
  float okraj=smoothstep(0.,220.,q.x)*smoothstep(2400.,2150.,q.x)*smoothstep(-2.,0.,q.y+1.)*smoothstep(1082.,1080.,q.y);
  c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); c=pow(c,vec3(1./2.2));
  c+=(h(gl_FragCoord.xy+fract(uT))-.5)/200.; vec3 noc=vec3(.071,.043,.035);
  o=vec4(mix(noc,max(c,noc*.55),okraj)*uKryt,uKryt);
}`;

class Foto {
  constructor(canvas) {
    const g = this.g = canvas.getContext('webgl2', { alpha: true, antialias: false, premultipliedAlpha: true }); if (!g) throw new Error('webgl2'); this.c = canvas;
    const pr = g.createProgram(); for (const [t, z] of [[g.VERTEX_SHADER, VS], [g.FRAGMENT_SHADER, FS]]) { const s = g.createShader(t); g.shaderSource(s, z); g.compileShader(s); if (!g.getShaderParameter(s, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(s)); g.attachShader(pr, s); }
    g.linkProgram(pr); if (!g.getProgramParameter(pr, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(pr)); g.useProgram(pr); this.u = new Proxy({}, { get: (o, k) => o[k] ??= g.getUniformLocation(pr, k) });
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); const a = g.getAttribLocation(pr, 'p'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
    this.tex = [...SVETLA, 'P'].map((n, i) => { const t = g.createTexture(); g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, t); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); g.uniform1i(this.u[i < 7 ? 't' + i : 'tP'], i); return t; });
    this.w = null; this.klid = false; this.k = 0; this.posl = 0; this.kryt = 0; addEventListener('resize', () => this.velikost()); this.velikost();
  }
  velikost() { const d = Math.min(devicePixelRatio, 1.25); this.c.width = innerWidth * d; this.c.height = innerHeight * d; this.g.viewport(0, 0, this.c.width, this.c.height); }
  async nacti(w) {
    const z = `lahve/${w.id}/`; const [plne, prazdne] = await Promise.all([Promise.all(SVETLA.map(s => obr(`${z}${s}.webp`))), Promise.all(SVETLA.map(s => obr(`${z}p_${s}.webp`)))]);
    const a = document.createElement('canvas'); a.width = 1160; a.height = 1040; const x = a.getContext('2d'); prazdne.forEach((o, i) => x.drawImage(o, i % 4 * 290, (i >> 2) * 520)); return [...plne, a];
  }
  async nasad(w, obrazy, tempo) {
    if (this.w && this.bezi) { this.odchod = performance.now() / 1000; await new Promise(r => setTimeout(r, 380)); }
    const g = this.g; obrazy.forEach((o, i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, this.tex[i]); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, o); });
    const n = parseInt(w.tint.slice(1), 16), l = v => (v / 255) ** 2.2; g.uniform3f(this.u.uC, l(n >> 16) * 1.9, l(n >> 8 & 255) * 1.35, l(n & 255) * 1.2);
    this.w = w; this.odchod = 0; this.t0 = performance.now() / 1000; this.tempo = tempo; this.t1 = this.t0 + 3.2 / tempo;
  }
  nalej() { this.t1 = performance.now() / 1000; }
  start() { if (this.bezi) return; this.bezi = true; const f = () => { if (!this.bezi) return; this.snimek(performance.now() / 1000); requestAnimationFrame(f); }; f(); }
  stop() { this.bezi = false; }
  snimek(t) {
    if (!this.w) return; const g = this.g, u = this.u, dt = Math.min(.1, Math.max(0, t - this.posl)); this.posl = t;
    this.k = this.klid ? Math.min(1, this.k + dt / 3) : Math.max(0, this.k - dt / 1.4);
    const a = (t - this.t0) * this.tempo, b = t - this.t1, odch = this.odchod ? 1 - usek(t - this.odchod, 0, .34) : 1;
    // příjezd: nejdřív oheň, pak po skle přejede odlesk zleva doprava a rozsvítí se whisky
    const ohen = usek(a, 0, 1.3) * (1.02 + .16 * Math.sin(t * 2.1) * Math.sin(t * 3.7 + 1) + .1 * Math.sin(t * 9.3) * Math.sin(t * 5.9) + .04 * Math.sin(t * 17));
    const uvod = 1 - usek(a, 2.3, 3.6), p = a < 2.3 ? a / 2.3 * 3 : null, klidne = 1.5 + 1.5 * Math.sin((t - this.t0) * .23 + .6), poz = p === null ? klidne * (1 - uvod) + 3 * uvod : p, sil = (.35 + uvod * 1.5 * usek(a, 0, .4)) * (1 - uvod) + uvod * 1.7 * usek(a, 0, .4);
    const V = [usek(a, .9, 2.6) * (1.02 + .02 * Math.sin(t * .9)), ohen, usek(a, .5, 2.4) * (1 + .05 * Math.sin(t * .7)), 0, 0, 0, 0];
    const celk = Math.max(.75 * usek(a, 2.4, 3.8), sil); for (let i = 0; i < 4; i++) V[3 + i] = Math.max(0, 1 - Math.abs(poz - i)) * celk;
    g.uniform1fv(u['uV[0]'], V.map(v => v * odch)); g.uniform2f(u.uR, this.c.width, this.c.height); g.uniform1f(u.uT, t % 4000); g.uniform1f(u.uK, ease(this.k)); g.uniform1f(u.uKryt, usek(a, 0, .5));
    g.uniform1f(u.uZ, 1 + .045 * (1 - Math.exp(-a / 14)) + .006 * Math.sin(t * .21) + .05 * ease(this.k));
    // nalévání: pramínek shora, hladina stoupá
    g.uniform1f(u.uNalit, b > 0 && b < 2.75 ? 1 - usek(b, 2.45, 2.75) : 0); g.uniform1f(u.uKon, b * b * 9000 + b * 900); g.uniform1f(u.uF, b < .28 ? 0 : usek(b, .28, 2.7) * .4 + .6 * Math.min(1, (b - .28) / 2.42));
    g.uniform1f(u.uKour, [0, .16, .27, .4][this.w.smoke] * usek(a, 1.4, 4)); g.drawArrays(g.TRIANGLES, 0, 3);
  }
}

export class Jeviste {
  constructor(foto, stara) { this.cF = foto; this.cS = stara; try { this.foto = new Foto(foto); } catch (e) { console.warn('Vykreslené lahve nejdou, zůstává 3D', e); } this.akt = null; this._klid = false; this.poradi = 0; }
  get w() { return this.akt?.w; }
  set klid(v) { this._klid = v; if (this.akt) this.akt.klid = v; }
  get klid() { return this._klid; }
  async ukaz(w, tempo = 1) {
    if (this.w?.id === w.id) return; const moje = ++this.poradi; let o = null;
    if (this.foto) try { o = await this.foto.nacti(w); } catch {}
    if (moje !== this.poradi) return;
    if (o) { if (this.akt !== this.foto) this.akt?.stop(); await this.foto.nasad(w, o, tempo); this.akt = this.foto; }
    else { if (!this.stara) { const { Lahev } = await import('./lahev.js'); this.stara = new Lahev(this.cS); } this.foto?.stop(); await this.stara.ukaz(w, tempo); this.akt = this.stara; }
    this.akt.klid = this._klid; this.cF.style.display = o ? '' : 'none'; this.cS.style.display = o ? 'none' : ''; if (this.chce) this.akt.start();
  }
  nalej() { this.akt?.nalej(); }
  start() { this.chce = true; this.akt?.start(); }
  stop() { this.chce = false; this.foto?.stop(); this.stara?.stop(); }
}
