import { HOTOVE, SEZONA } from './scenky.js';
import { ozvuc, jeden, smycka } from './zvuky.js';
import { Okno, SIRKA, VYSKA } from './okno.js';
// Zátiší k jazzu podle domácího baru. Světla (žárovky, krb, základ) jsou zvlášť vykreslené v Blenderu a míchají se živě,
// plameny se počítají tady. Pohyb je schválně pomalý, aby nepřitahoval pozornost.
// Jednou za minutu až dvě a půl se něco stane. Scénky jsou krátká videa z Blenderu (nastroje/lahve/scenky.py), v paměti je vždy jen jedno.
// Z přední sklenky mezitím whisky pomalu mizí, pak se lahev zvedne a dolije ji.
const VRSTVY = ['lampy', 'zaklad', 'f1', 'f2', 'f3', 'maska', 'a1', 'a2', 'a3', 'a4', 'a5', 'prazdna', null, null, 'popredi', null];
// v = výřez v obrazu 2048 x 1152 (x0, x1, y0, y1); typ 1 = celý výřez scény, 2 = postava za věcmi na stole, 3 = před nimi; drz = [čas, na kolik vteřin se zastaví], pije = [od, do] vteřin videa, kdy ubývá whisky
const KLIPY = {
  sklenka: { v: [480, 900, 740, 1110], typ: 1, drz: [2.5, 25] }, kniha: { v: [0, 620, 700, 1060], typ: 1, drz: [2.66, 40] },
  postava: { v: [0, 2048, 0, 860], typ: 2 }, dudak: { v: [0, 2048, 0, 860], typ: 2 }, kocka: { v: [0, 2048, 60, 1152], typ: 3 }, trpaslik: { v: [0, 2048, 520, 1152], typ: 3 },
  drak: { v: [0, 2048, 0, 1152], typ: 3 }, letajici: { v: [0, 1150, 0, 640], typ: 2 }, krouzky: { v: [0, 2048, 60, 1140], typ: 3 }, kostka: { v: [560, 2048, 260, 1152], typ: 3 },
  lochneska: { v: [600, 940, 560, 1110], typ: 1 }, andilek: { v: [0, 2048, 0, 1152], typ: 3, pije: [4.7, 6.4] }, darek: { v: [0, 1500, 60, 900], typ: 2, drz: [2.95, 75] },
  prsten: { v: [840, 2048, 760, 1152], typ: 3, drz: [4.9, 15] }, runy: { v: [0, 720, 480, 880], typ: 2 }, orel: { v: [0, 2048, 0, 1000], typ: 3 }, pruvod: { v: [0, 2048, 0, 860], typ: 2 }, pavouk: { v: [0, 2048, 640, 1152], typ: 3 },
  bludicky: { v: [0, 2048, 180, 960], typ: 2 }, netopyr: { v: [0, 2048, 0, 1060], typ: 3 }, lektvar: { v: [1000, 2048, 300, 1152], typ: 3 }, vodnik: { v: [1380, 2048, 480, 1010], typ: 2 }, pani: { v: [0, 2048, 0, 860], typ: 2 }, havran: { v: [900, 2048, 280, 1152], typ: 3 },
  teleport: { v: [960, 2048, 120, 1152], typ: 3 }, talir: { v: [760, 2048, 0, 1152], typ: 3, pije: [3, 5.5] }, raketa: { v: [1100, 2048, 0, 1152], typ: 3 }, robot: { v: [1100, 2048, 420, 1152], typ: 3 },
  planeta: { v: [150, 1090, 180, 1000], typ: 2 }, skok: { v: [0, 2048, 0, 1152], typ: 3 },
  mimik: { v: [1000, 2048, 120, 1152], typ: 3 },
  mec: { v: [1240, 2048, 0, 1152], typ: 3 },
  silvestr: { v: [0, 2048, 0, 1152], typ: 3 },
  vlacek: { v: [0, 2048, 0, 1152], typ: 3 },
  kotlik: { v: [1000, 2048, 300, 1152], typ: 3 },
  lod: { v: [0, 2048, 0, 1152], typ: 3 },
  fenix: { v: [0, 2048, 0, 1152], typ: 3 },
  sachy: { v: [0, 2048, 480, 1152], typ: 3 },
  kostlivec: { v: [0, 2048, 300, 1152], typ: 3 },
  ovce: { v: [0, 2048, 560, 1152], typ: 3, pije: [4.6, 6.2] },
  golem: { v: [960, 2048, 0, 1152], typ: 3 },
  velikonoce: { v: [0, 2048, 200, 1152], typ: 3 },
  podzim: { v: [0, 2048, 0, 1152], typ: 3 },
  leto: { v: [0, 2048, 0, 1152], typ: 3 },
  halloween: { v: [700, 2048, 0, 1152], typ: 3 },
  carodejnice: { v: [0, 2048, 0, 1152], typ: 3 },
  demoni: { v: [520, 2048, 0, 1152], typ: 3 },
};
const NALEV = [620, 1520, 90, 1110], LAHVE = ['vecer', 'lagavulin-16', 'the-macallan-12-double-cask'];
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D t0,t1,t2,t3,t4,t5,t6,t7,t8,t9,t10,t11,t12,t13,t14,t15; uniform vec2 uR; uniform float uT; uniform float uV[5]; uniform float uA[5]; uniform vec3 uJ; uniform float uH; uniform vec4 uKv; uniform vec3 uKt; uniform vec3 uL; uniform vec3 uO; out vec4 o;
vec3 lo(vec3 e){ vec3 a=min(pow(e,vec3(2.2)),.985); return a/(1.-a); }
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; }
vec3 vid(vec2 v,vec2 r,float pul){ v=clamp(v/r,vec2(.003),vec2(.997)); return texture(t12,vec2((v.x+pul)*.5,v.y)).rgb; }
float kraj(vec2 v,vec2 r,float w){ vec2 a=smoothstep(vec2(0.),vec2(w),v)*smoothstep(vec2(0.),vec2(w),r-v); return a.x*a.y; }
// okno na zdi mezi trubkou a krbem; obraz je v dolní části textury t14
const vec4 OK=vec4(828.,1302.,392.,722.);
float h1(vec2 p){ return fract(sin(dot(p,vec2(12.989,78.233)))*43758.5453); }
vec3 okno(vec2 v){ return lo(texture(t14,(vec2(488.,1152.)+clamp(v,vec2(1.),vec2(473.,329.)))/vec2(2048.,1482.)).rgb); }
void main(){
  vec2 px=vec2(gl_FragCoord.x,uR.y-gl_FragCoord.y); float a=min(uR.x/1920.,uR.y/1080.),b=max(uR.x/1920.,uR.y/1080.),m=min(b,a*1.16);
  vec2 q=(px-uR*.5)/m; vec2 z=q/(1.012+.010*sin(uT*.047)); vec2 u=z/vec2(2048.,1152.)+.5;
  u=clamp(u+vec2(sin(uT*.061)*.0075,sin(uT*.043+1.)*.0045),.001,.999);
  vec3 c=lo(texture(t0,u).rgb)*uV[0]+lo(texture(t1,u).rgb)*uV[1]+lo(texture(t2,u).rgb)*uV[2]+lo(texture(t3,u).rgb)*uV[3]+lo(texture(t4,u).rgb)*uV[4];
  vec2 X=u*vec2(2048.,1152.);
  float oh=(uV[2]+uV[3]+uV[4])/3., st=uV[0]*.4+uV[1]*.6, popr=lo(texture(t14,X/vec2(2048.,1482.)).rgb).r;
  // lahev na stole: t13 současná, t15 ta, která ji střídá
  { vec2 v=X-vec2(900.,200.),R=vec2(340.,920.); if(v.x>0.&&v.y>0.&&v.x<R.x&&v.y<R.y){ vec2 w=clamp(v,vec2(1.),R-1.)/vec2(1020.,920.); vec2 d=vec2(1./3.,0.); float okr=kraj(v,R,14.);
    if(uL.x>0.||uL.z>0.){ vec3 A=lo(texture(t13,w).rgb)*st+lo(texture(t13,w+d).rgb)*oh, B=lo(texture(t15,w).rgb)*st+lo(texture(t15,w+d).rgb)*oh; c=mix(c,mix(A,B,uL.x),okr); }
    popr=max(popr,mix(lo(texture(t13,w+2.*d).rgb).r,lo(texture(t15,w+2.*d).rgb).r,uL.x)); } }
  // mezera po lahvi na polici
  { vec2 v=X-vec2(1230.,0.),R=vec2(240.,330.); if(uL.y>0.&&v.x>0.&&v.x<R.x&&v.y<R.y){ vec2 w=(clamp(v,vec2(1.),R-1.)+vec2(0.,1152.))/vec2(2048.,1482.); vec3 e=lo(texture(t14,w).rgb)*st+lo(texture(t14,w+vec2(240./2048.,0.)).rgb)*oh; c=mix(c,e,kraj(v+vec2(0.,30.),R+vec2(0.,30.),14.)*uL.y); } }
  if(uO.x>0.){ vec2 v=X-OK.xz,R=OK.yw-OK.xz; if(v.x>-60.&&v.y>-60.&&v.x<R.x+60.&&v.y<R.y+60.){ float vne=length(max(max(-v,v-R),0.)); if(vne>0.) c*=1.-.35*exp(-vne/14.)*uO.x*(1.-popr); }
    if(v.x>0.&&v.y>0.&&v.x<R.x&&v.y<R.y) c=mix(c,okno(v),kraj(v,R,5.)*(1.-popr)*uO.x);
    // odraz okna na desce stolu
    if(X.y>834.&&X.y<1150.&&v.x>-30.&&v.x<R.x+30.){ float h=X.y-834.; vec3 z=vec3(0.); float g0=h1(gl_FragCoord.xy); for(int i=0;i<12;i++){ float q=float(i)+g0; z+=okno(vec2(v.x+(h1(gl_FragCoord.xy+q*7.)-.5)*34.,clamp(R.y-h*.85+(q-6.)*13.,2.,R.y-32.))); } c+=z/12.*.10*(1.-popr)*smoothstep(-30.,40.,v.x)*smoothstep(R.x+30.,R.x-40.,v.x)*smoothstep(310.,60.,h)*uO.x; } }
  // hladina v přední sklence
  { vec2 v=X-vec2(1290.,660.),R=vec2(196.,420.); if(uH<.999&&v.x>0.&&v.y>0.&&v.x<R.x&&v.y<R.y){ vec3 e=vec3(0.); for(int i=0;i<5;i++) e+=lo(texture(t11,(v+vec2(float(i)*196.,0.))/vec2(980.,420.)).rgb)*uV[i];
    float cx=1387.,yL=mix(906.,829.,uH), w=74.*pow(clamp(uH*.94+.06,0.,1.),.36), pl=X.y>918.?uH:smoothstep(-1.5,1.5,X.y-yL); vec3 pln=c; c=mix(c,mix(e,pln,pl),kraj(v,R,12.));
    float el=length(vec2((X.x-cx)/w,(X.y-yL)/8.)); if(uH>.01){ vec2 g=vec2(cx+(X.x-cx)*74./w,829.+(X.y-yL))/vec2(2048.,1152.); vec3 hl=lo(texture(t0,g).rgb)*uV[0]+lo(texture(t1,g).rgb)*uV[1]+lo(texture(t2,g).rgb)*uV[2]+lo(texture(t3,g).rgb)*uV[3]+lo(texture(t4,g).rgb)*uV[4]; c=mix(c,hl,smoothstep(1.06,.94,el)); } } }
  // celý výřez scény: nalévání, sklenka, kniha
  if(uKt.x==1.){ vec2 v=X-uKv.xz,R=uKv.yw-uKv.xz; if(v.x>0.&&v.y>0.&&v.x<R.x&&v.y<R.y){ vec3 e=lo(vid(v,R,0.))*st+lo(vid(v,R,1.))*oh; vec2 l=uKv.x<1.?vec2(30.,0.):vec2(0.); float kr=kraj(v+l,R+l,18.)*uKt.y;
    // při nalévání je zeď součástí videa: okno se pozná podle barvy zdi, takže prosvítá i čirým sklem
    vec2 w=X-OK.xz,W=OK.yw-OK.xz; if(uO.x>0.&&uKt.z>1.5&&w.x>0.&&w.y>0.&&w.x<W.x&&w.y<W.y){ vec3 s=lo(vid(v,R,0.)); float zd=(1.-smoothstep(.12,.4,abs(s.r-s.g*1.03)/(s.g+.002)))*(1.-smoothstep(.028,.042,s.g))*smoothstep(.002,.0055,s.g); e=mix(e,okno(w),zd*kraj(w,W,5.)*uO.x); }
    c=mix(c,e,kr); } }
  // žárovičky na polici: Vánoce, Silvestr, Halloween
  if(uO.z>0.&&X.x>1030.&&X.y>325.&&X.y<425.) for(int i=0;i<18;i++){ float s=float(i); vec2 r=vec2(1066.+s*57.,356.+22.*abs(sin(s*1.5708*.5+.4))); float l=length(X-r); if(l>46.) continue; float z=.62+.38*sin(uT*(.7+h(vec2(s,1.)))+s*2.4); int b=int(mod(s,4.)); vec3 k=uO.z<1.5?(b==0?vec3(1.,.30,.10):b==1?vec3(1.,.62,.20):b==2?vec3(.25,.85,.30):vec3(.30,.50,1.)):uO.z<2.5?vec3(1.,.68,.28):(b==1||b==3?vec3(.62,.22,1.):vec3(1.,.36,.05)); c+=k*z*(1.-popr)*(smoothstep(9.,6.,l)*.95+exp(-l*l/330.)*.16); }
  c*=1.+uO.y;
  // světla auta
  if(uA[0]+uA[1]+uA[2]+uA[3]+uA[4]>0.) c+=(1.-uL.z*popr)*(lo(texture(t6,u).rgb)*uA[0]+lo(texture(t7,u).rgb)*uA[1]+lo(texture(t8,u).rgb)*uA[2]+lo(texture(t9,u).rgb)*uA[3]+lo(texture(t10,u).rgb)*uA[4]);
  // plameny za poleny, jen v otvoru krbu
  vec3 k=lo(texture(t5,u).rgb); vec2 f=vec2((u.x-.725)/.235,(.715-u.y)/.27);
  if(f.x>-.1&&f.x<1.1&&f.y>-.1&&f.y<1.2){ float t=uT*.42, w=fbm(vec2(f.x*3.+3.,f.y*1.6-t*.7))-.5; float x=f.x+w*.16*f.y;
    float j=fbm(vec2(x*6.5,f.y*2.1-t*1.25)), v=.42+.34*n(vec2(x*4.+uT*.05,uT*.22)); float pl=smoothstep(.0,.55,j*1.15+v*.75-f.y*1.02-.44)*smoothstep(-.02,.14,f.x)*smoothstep(1.02,.86,f.x)*smoothstep(-.1,.06,f.y);
    vec3 ba=mix(vec3(.75,.10,.012),vec3(1.35,.42,.055),smoothstep(.15,.95,pl)); c+=ba*pl*.98*k*(uV[2]+uV[3]+uV[4])*.62;
    for(int i=0;i<2;i++){ float s=float(i),zv=fract(uT*(.055+.013*s)+s*.37),kol=floor(uT*(.055+.013*s)+s*.37); vec2 r=vec2(.2+.6*h(vec2(kol,s))+.05*sin(uT*.8+s),zv*1.05); vec2 e=(f-r)*vec2(1.65,1.); c+=vec3(.8,.3,.06)*smoothstep(.016,.0,length(e))*k*(1.-zv)*smoothstep(0.,.1,zv); } }
  // prasklé poleno: hrst jisker
  if(uJ.x>=0.&&uJ.x<4.) for(int i=0;i<16;i++){ float s=float(i)+uJ.z*17., v=.16+.30*h(vec2(s,1.)), zt=uJ.x-h(vec2(s,2.))*.35; if(zt<0.) continue; vec2 r=vec2(uJ.y+(h(vec2(s,3.))-.5)*.62*(1.-exp(-zt*1.5))+.03*sin(zt*5.+s),.16+v*3.*(1.-exp(-zt*1.1))-.02*zt); float ziv=1.6+1.8*h(vec2(s,4.)); c+=vec3(1.9,.72,.16)*smoothstep(.013,.0,length((f-r)*vec2(1.55,1.)))*k*smoothstep(ziv,ziv*.4,zt); }
  // scénka s průhledností: vlevo barva, vpravo krytí
  if(uKt.x>=2.){ vec2 v=X-uKv.xz,R=uKv.yw-uKv.xz; if(v.x>0.&&v.y>0.&&v.x<R.x&&v.y<R.y){ float pr=uKt.x==2.?1.-clamp(popr,0.,1.):1., al=clamp((vid(v,R,1.).r-.012)*1.02,0.,1.); vec3 b=lo(max(vid(v,R,0.)-.012,0.)); float kk=pr*uKt.y; c=c*(1.-al*kk*uKt.z)+b*kk*(.8+.2*oh/.47); } }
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
    this.tex = [];
    this.pripraveno = Promise.all([...VRSTVY.map(n => n && obr(`zatisi/${n}.webp`)), obr('zatisi/lahve/vecer.webp')]).then(o => { this.okno = new Okno(); this.okno.naZvuk = (n, za, h = .9) => jeden(n, za, h, this.hlasitost?.() ?? 0); const vecer = o.pop(); o[12] = document.createElement('canvas'); o[13] = o[15] = vecer; o.forEach((x, i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, this.tex[i] = g.createTexture()); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, x); g.uniform1i(this.u('t' + i), i); }); this.je = true; });
  }
  velikost() { const d = Math.min(devicePixelRatio, 1.25); this.c.width = innerWidth * d; this.c.height = innerHeight * d; this.g.viewport(0, 0, this.c.width, this.c.height); if (this.je) this.snimek(this.t || 0); }
  nahraj(i, x) { const g = this.g; g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, this.tex[i]); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, x); }
  // k = co se má stát; bez parametru bere z promíchaného balíčku, takže se nic neopakuje, dokud neproběhne všechno
  udalost(k) {
    if (this.ud || !this.je) return; const m = new Date().getMonth(), d = new Date().getDate();
    if (!k) { if (!this.balik?.length) { this.balik = ['jiskry', 'zarovka', 'auto', 'jiskry', 'postava', 'postava', ...Object.keys(KLIPY).filter(x => x !== 'postava')].filter(x => HOTOVE.has(x)); for (let i = this.balik.length; i-- > 1;) { const n = Math.floor(Math.random() * (i + 1)); [this.balik[i], this.balik[n]] = [this.balik[n], this.balik[i]]; } } k = this.balik.pop(); if ((SEZONA[k] && !SEZONA[k].includes(this.okno.stav().o)) || (k === this.minula && this.balik.length)) return this.udalost(); }
    this.minula = k;
    if (k !== 'jiskry' && k !== 'zarovka' && k !== 'auto') this.naScenku?.(k);
    if (this.fronta === k) this.fronta = null; // jednou ťuknuto, jednou zahráno
    const u = this.ud = { k, t0: this.t, x: .2 + Math.random() * .6, s: Math.random() }; const zv = () => this.hlasitost?.() ?? 0;
    if (k === 'nalev' || KLIPY[k]) { u.klip = k === 'nalev' ? { v: NALEV, typ: 1 } : KLIPY[k]; let jm = k; if (k === 'nalev') jm = 'nalev_' + this.lahev; if (k === 'postava') { u.zpet = this.mezera > .5; if (u.zpet) jm = 'postava_zpet'; const na = u.zpet ? (Math.random() < .5 ? 'vecer' : LAHVE[2]) : LAHVE[1]; u.na = na; obr(`zatisi/lahve/${na}.webp`).then(o => { this.nahraj(15, o); u.lahevJe = true; }).catch(() => {}); } u.zvuk = ozvuc(k === 'nalev' ? k : jm, zv); this.pust(u, jm); } else u.zvuk = ozvuc(k, zv);
  }
  // z ovladače: zahraje hned, rozehraná scénka se napřed rychle dokončí
  spust(k) { if (KLIPY[k] || ['nalev', 'jiskry', 'zarovka', 'auto'].includes(k)) this.fronta = k; }
  async pust(u, jm) {
    try {
      const r = await fetch(`zatisi/klipy/${jm}.mp4`); if (!r.ok) throw r.status; const v = u.video = document.createElement('video'); v.muted = true; v.playsInline = true; v.preload = 'auto'; v.src = u.url = URL.createObjectURL(await r.blob());
      await new Promise((ok, ne) => { v.oncanplaythrough = ok; v.onerror = () => ne(v.error); }); if (this.ud !== u) return; await v.play(); this.nahraj(12, v); u.hraje = true;
    } catch (e) { console.warn('Scénka nejde přehrát', jm, e); this.uklid(u); if (u.k === 'nalev') this.dolij = true; }
  }
  uklid(u) { if (!u.kon) u.zvuk?.ticho(); if (u.video) { u.video.pause(); u.video.removeAttribute('src'); u.video.load(); URL.revokeObjectURL(u.url); } if (this.ud === u) this.ud = null; }
  start() { if (this.bezi) return; this.bezi = true; let posl = 0; const f = c => { if (!this.bezi) return; if (this.je && c - posl > 15) { posl = c; this.snimek(c / 1000); } requestAnimationFrame(f); }; requestAnimationFrame(f); }
  stop() { this.bezi = false; smycka(null, 0); if (this.ud?.video) this.uklid(this.ud); }
  snimek(t) {
    const dt = Math.min(.2, Math.max(0, t - (this.t ?? t))); this.t = t; this.hl ??= 1; this.lahev ??= 'vecer'; this.mezera ??= 0; this.dalsi ??= t + 40; if (this.dalsi - t > 400) this.dalsi = t + 60;
    if (this.fronta) { if (!this.ud && this.fronta === 'nalev' && this.hl > .05) this.hl -= dt / 2.5; else if (!this.ud) { this.udalost(this.fronta); this.fronta = null; this.dalsi = t + 70 + Math.random() * 80; } else if (this.ud.drzel) this.ud.drzel = Math.min(this.ud.drzel, t); else if (this.ud.video) this.ud.video.playbackRate = 2; }
    if (t > this.dalsi && !this.ud) { this.udalost(); this.dalsi = t + 70 + Math.random() * 80; }
    // whisky mizí asi sedm minut, pak se lahev zvedne a dolije
    if (this.dolij) { this.hl = Math.min(1, this.hl + dt / 6); if (this.hl >= 1) this.dolij = false; } else this.hl = Math.max(0, this.hl - dt / 420); if (!this.dolij && this.hl < .05 && !this.ud) this.udalost('nalev');
    const A = [0, 0, 0, 0, 0], g2 = this.g; let mrk = 1, vzpl = 0, J = -1, kryt = 0, stri = 0; const ud = this.ud, ub = ud ? t - ud.t0 : 0;
    if (ud?.klip && ud.hraje) {
      const v = ud.video, c = v.currentTime, K = ud.klip, zb = v.duration - c; ud.zvuk?.krok(c); if (ud.k === 'leto' && c > 4.6 && !ud.uder) ud.uder = this.okno.uder = true; if (c !== ud.posl && v.readyState > 1) { this.nahraj(12, v); ud.posl = c; }
      if (K.drz && !ud.drzel && c >= K.drz[0]) { ud.drzel = t + K.drz[1]; v.pause(); } if (ud.drzel && v.paused && t > ud.drzel && zb > .05) v.play();
      // plynulý nástup a odchod, ať není vidět šev
      const od = (ud.od ??= t); kryt = Math.min(1, (t - od) / (K.typ === 1 ? .3 : .12)); const konec = v.ended || zb <= .04; if (konec && !(ud.drzel && t < ud.drzel)) { ud.kon ??= t; kryt = Math.max(0, 1 - (t - ud.kon) / (K.typ === 1 ? .35 : K.drz ? 1.4 : .15)); if (ud.k === 'nalev') this.hl = 1; }
      if (K.pije && c > K.pije[0] && c < K.pije[1]) this.hl = Math.max(.06, this.hl - dt * .16);
      if (ud.k === 'postava') { const T = ud.zpet ? [4.15, 2.0] : [3.45, 4.85]; if (c > T[0]) this.mezera = ud.zpet ? 0 : 1; if (ud.lahevJe && ud.na !== this.lahev) { stri = Math.min(1, Math.max(0, (c - T[1]) / .7)); } }
      if (stri >= 1 || (ud.kon && ud.na && ud.na !== this.lahev && ud.lahevJe)) { this.lahev = ud.na; stri = 0; [this.tex[13], this.tex[15]] = [this.tex[15], this.tex[13]]; for (const i of [13, 15]) { g2.activeTexture(g2.TEXTURE0 + i); g2.bindTexture(g2.TEXTURE_2D, this.tex[i]); } }
      if (ud.kon && kryt <= 0) this.uklid(ud);
    } else if (ud && !ud.klip) {
      ud.zvuk?.krok(ub); if (ud.k === 'jiskry') { J = ub; vzpl = Math.min(1, ub * 9) * Math.exp(-ub * 1.25) * .75; }
      if (ud.k === 'zarovka') mrk = ub < .09 ? .25 : ub < .2 ? .9 : ub < .34 ? .12 : ub < .5 ? .75 : ub < 1.25 ? .3 + .05 * Math.sin(ub * 60) : Math.min(1, .3 + (ub - 1.25) * .9);
      if (ud.k === 'auto') { const p = (ub - .6) / 6 * 4.4 - .2, o = Math.min(1, ub / 1.4) * Math.min(1, Math.max(0, (7.4 - ub) / 1.6)); for (let i = 0; i < 5; i++) A[i] = Math.max(0, 1 - Math.abs(p - i)) * o * .13; }
      if (ub > { jiskry: 4, zarovka: 2.6, auto: 7.5 }[ud.k] || ub < 0) this.ud = null;
    } else if (ud && ub > 40) this.uklid(ud);
    const K = ud?.hraje && kryt > 0 ? ud.klip : null, e = x => x * x * (3 - 2 * x);
    g2.uniform4f(this.u('uKv'), ...(K ? [K.v[0], K.v[1], K.v[2], K.v[3]] : [0, 1, 0, 1])); g2.uniform3f(this.u('uKt'), K ? K.typ : 0, e(kryt), ud?.k === 'nalev' ? 2 : K?.stin || 1); g2.uniform3f(this.u('uL'), e(stri), this.mezera, this.lahev === 'vecer' ? 0 : 1);
    g2.uniform1f(this.u('uH'), this.hl); g2.uniform1fv(this.u('uA[0]'), A); g2.uniform3f(this.u('uJ'), J, ud?.x || 0, ud?.s || 0);
    // okno: malé plátno se přepisuje do volného místa v textuře popředí
    const ok = this.okno; if (ok.kresli(t)) { g2.activeTexture(g2.TEXTURE14); g2.bindTexture(g2.TEXTURE_2D, this.tex[14]); g2.texSubImage2D(g2.TEXTURE_2D, 0, 488, 1152, SIRKA, VYSKA, g2.RGB, g2.UNSIGNED_BYTE, ok.v); }
    const ob = ok.s.o; g2.uniform3f(this.u('uO'), 1, Math.min(.5, ok.blesk * .35 + (ok.zar || 0) * .22), ob === 'vanoce' ? 1 : ob === 'silvestr' ? 2 : ob === 'halloween' ? 3 : 0); smycka(ok.ruch(), this.hlasitost?.() ?? 0);
    const g = this.g, zar = (1 + vzpl) * (.92 + .16 * sum(t * .9, 1) + .10 * sum(t * 2.6, 9)), z = s => .30 + .42 * sum(t * .55, s * 13) + .10 * sum(t * 1.9, s * 31);
    g.uniform1fv(this.uV, [mrk * (1 + .025 * Math.sin(t * .8) * Math.sin(t * 1.9)), 1, z(1) * zar, z(2) * zar, z(3) * zar]); g.uniform2f(this.uR, this.c.width, this.c.height); g.uniform1f(this.uT, t % 7200); g.drawArrays(g.TRIANGLES, 0, 3);
  }
}
