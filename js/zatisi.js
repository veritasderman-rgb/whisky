// Zátiší k jazzu podle domácího baru. Světla (žárovky, krb, základ) jsou zvlášť vykreslené v Blenderu a míchají se živě,
// plameny se počítají tady. Pohyb je schválně pomalý, aby nepřitahoval pozornost.
// Jednou za pár minut se něco stane: praskne poleno, mrkne žárovka, projede auto, posune se sklenka, odjede nebo se vrátí kniha.
// Z přední sklenky mezitím whisky pomalu mizí a pak ji někdo dolije.
const VRSTVY = ['lampy', 'zaklad', 'f1', 'f2', 'f3', 'maska', 'a1', 'a2', 'a3', 'a4', 'a5', 'prazdna', 'sklenka', 'kniha'];
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D t0,t1,t2,t3,t4,t5,t6,t7,t8,t9,t10,t11,t12,t13; uniform vec2 uR; uniform float uT; uniform float uV[5]; uniform float uA[5]; uniform vec2 uS,uB; uniform vec3 uJ; uniform vec2 uP; uniform float uH; out vec4 o;
vec3 lo(vec3 e){ vec3 a=min(pow(e,vec3(2.2)),.985); return a/(1.-a); }
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; }
// pohyb po snímcích: vlevo stálá světla, vpravo oheň; co = (snímek 0-39, průhlednost)
vec3 snimek(sampler2D t,vec2 v,vec2 r,float i,float sl,float ra){ v=clamp(v,vec2(1.),r-1.); vec2 k=vec2(mod(i,sl),floor(i/sl))*r; vec2 cel=vec2(r.x*sl*2.,r.y*ra); return lo(texture(t,(k+v)/cel).rgb)*(uV[0]*.4+uV[1]*.6)+lo(texture(t,(k+v+vec2(r.x*sl,0.))/cel).rgb)*(uV[2]+uV[3]+uV[4])/3.; }
float kraj(vec2 v,vec2 r,float w){ vec2 a=smoothstep(vec2(0.),vec2(w),v)*smoothstep(vec2(0.),vec2(w),r-v); return a.x*a.y; }
void main(){
  vec2 px=vec2(gl_FragCoord.x,uR.y-gl_FragCoord.y); float a=min(uR.x/1920.,uR.y/1080.),b=max(uR.x/1920.,uR.y/1080.),m=min(b,a*1.16);
  vec2 q=(px-uR*.5)/m; vec2 z=q/(1.012+.010*sin(uT*.047)); vec2 u=z/vec2(2048.,1152.)+.5;
  u=clamp(u+vec2(sin(uT*.061)*.0075,sin(uT*.043+1.)*.0045),.001,.999);
  vec3 c=lo(texture(t0,u).rgb)*uV[0]+lo(texture(t1,u).rgb)*uV[1]+lo(texture(t2,u).rgb)*uV[2]+lo(texture(t3,u).rgb)*uV[3]+lo(texture(t4,u).rgb)*uV[4];
  vec2 X=u*vec2(2048.,1152.);
  { vec2 v=X-vec2(490.,760.),R=vec2(400.,340.); if(uS.y>0.&&v.x>0.&&v.y>0.&&v.x<R.x&&v.y<R.y){ float i=floor(uS.x),z=fract(uS.x); vec3 e=mix(snimek(t12,v,R,i,5.,8.),snimek(t12,v,R,min(39.,i+1.),5.,8.),z); c=mix(c,e,kraj(v,R,16.)*uS.y); } }
  { vec2 v=X-vec2(0.,720.),R=vec2(600.,320.); if(uB.y>0.&&v.y>0.&&v.x<R.x&&v.y<R.y){ float i=floor(uB.x),z=fract(uB.x); vec3 e=mix(snimek(t13,v,R,i,3.,14.),snimek(t13,v,R,min(39.,i+1.),3.,14.),z); c=mix(c,e,kraj(v+vec2(30.,0.),R+vec2(30.,0.),16.)*uB.y); } }
  // hladina v přední sklence
  { vec2 v=X-vec2(1290.,660.),R=vec2(196.,420.); if(uH<.999&&v.x>0.&&v.y>0.&&v.x<R.x&&v.y<R.y){ vec3 e=vec3(0.); for(int i=0;i<5;i++) e+=lo(texture(t11,(v+vec2(float(i)*196.,0.))/vec2(980.,420.)).rgb)*uV[i];
    float cx=1387.,yL=mix(906.,829.,uH)+sin(X.x*.1+uT*16.)*1.3*uP.x, w=74.*pow(clamp(uH*.94+.06,0.,1.),.36), pl=X.y>918.?uH:smoothstep(-1.5,1.5,X.y-yL); vec3 pln=c; c=mix(c,mix(e,pln,pl),kraj(v,R,12.));
    float el=length(vec2((X.x-cx)/w,(X.y-yL)/8.)); if(uH>.01){ vec2 g=vec2(cx+(X.x-cx)*74./w,829.+(X.y-yL))/vec2(2048.,1152.); vec3 hl=lo(texture(t0,g).rgb)*uV[0]+lo(texture(t1,g).rgb)*uV[1]+lo(texture(t2,g).rgb)*uV[2]+lo(texture(t3,g).rgb)*uV[3]+lo(texture(t4,g).rgb)*uV[4]; c=mix(c,hl,smoothstep(1.06,.94,el)); } } }
  if(uP.x>0.){ float yL=mix(906.,829.,uH), sir=mix(4.4,2.6,smoothstep(0.,yL,X.y))+sin(X.y*.05-uT*24.)*.4, dx=X.x-1387.-sin(X.y*.006+uT*3.), a=smoothstep(sir+1.2,sir-1.,abs(dx))*step(X.y,min(yL,uP.y))*uP.x; c=mix(c,vec3(.62,.21,.03)*(.45+.9*pow(max(0.,1.-abs(dx+sir*.35)/sir),3.))+vec3(1.,.7,.4)*pow(max(0.,1.-abs(dx+sir*.45)/(sir*.4)),2.)*.5,a*.82); }
  // světla auta
  if(uA[0]+uA[1]+uA[2]+uA[3]+uA[4]>0.) c+=lo(texture(t6,u).rgb)*uA[0]+lo(texture(t7,u).rgb)*uA[1]+lo(texture(t8,u).rgb)*uA[2]+lo(texture(t9,u).rgb)*uA[3]+lo(texture(t10,u).rgb)*uA[4];
  // plameny za poleny, jen v otvoru krbu
  vec3 k=lo(texture(t5,u).rgb); vec2 f=vec2((u.x-.725)/.235,(.715-u.y)/.27);
  if(f.x>-.1&&f.x<1.1&&f.y>-.1&&f.y<1.2){ float t=uT*.42, w=fbm(vec2(f.x*3.+3.,f.y*1.6-t*.7))-.5; float x=f.x+w*.16*f.y;
    float j=fbm(vec2(x*6.5,f.y*2.1-t*1.25)), v=.42+.34*n(vec2(x*4.+uT*.05,uT*.22)); float pl=smoothstep(.0,.55,j*1.15+v*.75-f.y*1.02-.44)*smoothstep(-.02,.14,f.x)*smoothstep(1.02,.86,f.x)*smoothstep(-.1,.06,f.y);
    vec3 ba=mix(vec3(.75,.10,.012),vec3(1.35,.42,.055),smoothstep(.15,.95,pl)); c+=ba*pl*.98*k*(uV[2]+uV[3]+uV[4])*.62;
    for(int i=0;i<2;i++){ float s=float(i),zv=fract(uT*(.055+.013*s)+s*.37),kol=floor(uT*(.055+.013*s)+s*.37); vec2 r=vec2(.2+.6*h(vec2(kol,s))+.05*sin(uT*.8+s),zv*1.05); vec2 e=(f-r)*vec2(1.65,1.); c+=vec3(.8,.3,.06)*smoothstep(.016,.0,length(e))*k*(1.-zv)*smoothstep(0.,.1,zv); } }
  // prasklé poleno: hrst jisker
  if(uJ.x>=0.&&uJ.x<4.) for(int i=0;i<16;i++){ float s=float(i)+uJ.z*17., v=.16+.30*h(vec2(s,1.)), zt=uJ.x-h(vec2(s,2.))*.35; if(zt<0.) continue; vec2 r=vec2(uJ.y+(h(vec2(s,3.))-.5)*.62*(1.-exp(-zt*1.5))+.03*sin(zt*5.+s),.16+v*3.*(1.-exp(-zt*1.1))-.02*zt); float ziv=1.6+1.8*h(vec2(s,4.)); c+=vec3(1.9,.72,.16)*smoothstep(.013,.0,length((f-r)*vec2(1.55,1.)))*k*smoothstep(ziv,ziv*.4,zt); }
  // prach v teplém světle
  for(int i=0;i<12;i++){ float s=float(i); vec2 r=vec2(h(vec2(s,1.)),h(vec2(s,2.))); r=fract(r+vec2(sin(uT*.03+s)*.05+uT*.0016*(h(vec2(s,3.))-.5),-uT*.0032*(.5+h(vec2(s,4.))))); float R=.0011+.0016*h(vec2(s,5.)); float l=length((u-r)*vec2(1.78,1.)); c+=vec3(.9,.62,.34)*smoothstep(R,0.,l)*.05*(.5+.5*sin(uT*.23+s*2.))*smoothstep(1.,.35,r.y); }
  c*=1.-.32*dot(q/vec2(1200.,760.),q/vec2(1200.,760.));
  c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); c=pow(c,vec3(1./2.2)); c+=(h(gl_FragCoord.xy+fract(uT))-.5)/190.;
  vec2 ok=smoothstep(vec2(1024.,576.),vec2(850.,574.),abs(z)); o=vec4(mix(vec3(.05,.04,.03),c,ok.x*ok.y),1.);
}`;
const obr = src => new Promise((ok, ne) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ne(new Error(src)); i.src = src; });
const sum = (t, s) => { const i = Math.floor(t), f = t - i, a = x => { const v = Math.sin((x + s) * 127.1) * 43758.5453; return v - Math.floor(v); }, u = f * f * (3 - 2 * f); return a(i) * (1 - u) + a(i + 1) * u; };

export class Zatisi {
  constructor(canvas) {
    const g = this.g = canvas.getContext('webgl2', { alpha: false, antialias: false }); if (!g) throw new Error('webgl2'); this.c = canvas;
    const pr = g.createProgram(); for (const [t, z] of [[g.VERTEX_SHADER, VS], [g.FRAGMENT_SHADER, FS]]) { const s = g.createShader(t); g.shaderSource(s, z); g.compileShader(s); if (!g.getShaderParameter(s, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(s)); g.attachShader(pr, s); }
    g.linkProgram(pr); if (!g.getProgramParameter(pr, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(pr)); g.useProgram(pr); const mista = {}; this.u = n => mista[n] ??= g.getUniformLocation(pr, n); this.uV = this.u('uV[0]'); this.uR = this.u('uR'); this.uT = this.u('uT');
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); const a = g.getAttribLocation(pr, 'p'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
    addEventListener('resize', () => this.velikost()); this.velikost();
    this.pripraveno = Promise.all(VRSTVY.map(n => obr(`zatisi/${n}.webp`))).then(o => { o.forEach((x, i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, g.createTexture()); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, x); g.uniform1i(this.u('t' + i), i); }); this.je = true; });
  }
  velikost() { const d = Math.min(devicePixelRatio, 1.25); this.c.width = innerWidth * d; this.c.height = innerHeight * d; this.g.viewport(0, 0, this.c.width, this.c.height); if (this.je) this.snimek(this.t || 0); }
  // k = co se má stát; bez parametru si vybere samo (střídá, neopakuje dvakrát totéž)
  udalost(k) {
    // sklenka a kniha sdílejí kus stolu, proto se hýbe vždy jen jedna
    const U = ['jiskry', 'zarovka', ...(this.kn ? [] : ['sklenka']), ...(this.sk ? [] : ['kniha']), ...(!this.sk && !this.kn && this.hl > .25 ? ['auto', 'auto', 'auto'] : [])].filter(x => x !== this.minula); k ??= U[Math.floor(Math.random() * U.length)];
    if (this.ud) return; this.minula = k; this.ud = { k, t0: this.t, x: .2 + Math.random() * .6, s: Math.random() }; if (k === 'sklenka') this.ud.z = this.sk; if (k === 'kniha') this.ud.z = this.kn;
  }
  start() { if (this.bezi) return; this.bezi = true; let posl = 0; const f = c => { if (!this.bezi) return; if (this.je && c - posl > 30) { posl = c; this.snimek(c / 1000); } requestAnimationFrame(f); }; requestAnimationFrame(f); }
  stop() { this.bezi = false; }
  snimek(t) {
    const dt = Math.min(.2, Math.max(0, t - (this.t ?? t))); this.t = t; this.sk ??= 0; this.kn ??= 0; this.hl ??= 1; this.dalsi ??= t + 45; if (this.dalsi - t > 400) this.dalsi = t + 60;
    if (t > this.dalsi && !this.ud && !this.lije) { this.udalost(); this.dalsi = t + 90 + Math.random() * 90; }
    // whisky mizí asi sedm minut, pak ji někdo dolije
    if (this.lije) { const b = t - this.lije; this.hl = b < .3 ? this.odH : Math.min(1, this.odH + (1 - this.odH) * (b - .3) / 2.5); if (b > 3.1 || b < 0) { this.lije = 0; this.hl = 1; } } else { this.hl = Math.max(0, this.hl - dt / 420); if (this.hl < .05 && !this.ud) { this.odH = this.hl; this.lije = t; } }
    const lb = this.lije ? t - this.lije : -1, A = [0, 0, 0, 0, 0]; let mrk = 1, vzpl = 0, J = -1; const ud = this.ud, ub = ud ? t - ud.t0 : 0;
    if (ud) {
      const konec = { jiskry: 4, zarovka: 2.6, auto: 7.5, sklenka: 3.4, kniha: 3.4 }[ud.k], e = Math.min(1, Math.max(0, (ub - .3) / 2.8));
      if (ud.k === 'jiskry') { J = ub; vzpl = Math.min(1, ub * 9) * Math.exp(-ub * 1.25) * .75; }
      if (ud.k === 'zarovka') mrk = ub < .09 ? .25 : ub < .2 ? .9 : ub < .34 ? .12 : ub < .5 ? .75 : ub < 1.25 ? .3 + .05 * Math.sin(ub * 60) : Math.min(1, .3 + (ub - 1.25) * .9);
      if (ud.k === 'auto') { const p = (ub - .6) / 6 * 4.4 - .2, o = Math.min(1, ub / 1.4) * Math.min(1, Math.max(0, (7.4 - ub) / 1.6)); for (let i = 0; i < 5; i++) A[i] = Math.max(0, 1 - Math.abs(p - i)) * o * .13; }
      if (ud.k === 'sklenka') this.sk = ud.z ? 39 * (1 - e) : 39 * e; if (ud.k === 'kniha') this.kn = ud.z ? 39 * (1 - e) : 39 * e;
      if (ub > konec || ub < 0) { if (ud.k === 'sklenka') this.sk = ud.z ? 0 : 39; if (ud.k === 'kniha') this.kn = ud.z ? 0 : 39; this.ud = null; }
    }
    const prol = (x, k) => { const c = x > 0 || (ud && ud.k === k && ub < 3.1) ? 1 : 0, n = k + 'P'; this[n] ??= 0; this[n] += Math.sign(c - this[n]) * Math.min(Math.abs(c - this[n]), dt / .28); return this[n]; }, u2 = (n, a, b) => g2.uniform2f(this.u(n), a, b), g2 = this.g;
    u2('uS', this.sk, prol(this.sk, 'sklenka')); u2('uB', this.kn, prol(this.kn, 'kniha')); u2('uP', lb >= 0 ? 1 - Math.min(1, Math.max(0, (lb - 2.6) / .35)) : 0, lb * lb * 9000 + lb * 900); g2.uniform1f(this.u('uH'), this.hl); g2.uniform1fv(this.u('uA[0]'), A); g2.uniform3f(this.u('uJ'), J, ud?.x || 0, ud?.s || 0);
    const g = this.g, zar = (1 + vzpl) * (.92 + .16 * sum(t * .9, 1) + .10 * sum(t * 2.6, 9)), z = s => .30 + .42 * sum(t * .55, s * 13) + .10 * sum(t * 1.9, s * 31);
    g.uniform1fv(this.uV, [mrk * (1 + .025 * Math.sin(t * .8) * Math.sin(t * 1.9)), 1, z(1) * zar, z(2) * zar, z(3) * zar]); g.uniform2f(this.uR, this.c.width, this.c.height); g.uniform1f(this.uT, t % 7200); g.drawArrays(g.TRIANGLES, 0, 3);
  }
}
