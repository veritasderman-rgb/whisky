// Zátiší k jazzu podle domácího baru. Světla (žárovky, krb, základ) jsou zvlášť vykreslené v Blenderu a míchají se živě,
// plameny se počítají tady. Pohyb je schválně pomalý, aby nepřitahoval pozornost.
const VRSTVY = ['lampy', 'zaklad', 'f1', 'f2', 'f3', 'maska'];
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D t0,t1,t2,t3,t4,t5; uniform vec2 uR; uniform float uT; uniform float uV[5]; out vec4 o;
vec3 lo(vec3 e){ vec3 a=min(pow(e,vec3(2.2)),.985); return a/(1.-a); }
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; }
void main(){
  vec2 px=vec2(gl_FragCoord.x,uR.y-gl_FragCoord.y); float a=min(uR.x/1920.,uR.y/1080.),b=max(uR.x/1920.,uR.y/1080.),m=min(b,a*1.16);
  vec2 q=(px-uR*.5)/m; vec2 z=q/(1.012+.010*sin(uT*.047)); vec2 u=z/vec2(2048.,1152.)+.5;
  u=clamp(u+vec2(sin(uT*.061)*.0075,sin(uT*.043+1.)*.0045),.001,.999);
  vec3 c=lo(texture(t0,u).rgb)*uV[0]+lo(texture(t1,u).rgb)*uV[1]+lo(texture(t2,u).rgb)*uV[2]+lo(texture(t3,u).rgb)*uV[3]+lo(texture(t4,u).rgb)*uV[4];
  // plameny za poleny, jen v otvoru krbu
  vec3 k=lo(texture(t5,u).rgb); vec2 f=vec2((u.x-.725)/.235,(.715-u.y)/.27);
  if(f.x>-.1&&f.x<1.1&&f.y>-.1&&f.y<1.2){ float t=uT*.42, w=fbm(vec2(f.x*3.+3.,f.y*1.6-t*.7))-.5; float x=f.x+w*.16*f.y;
    float j=fbm(vec2(x*6.5,f.y*2.1-t*1.25)), v=.42+.34*n(vec2(x*4.+uT*.05,uT*.22)); float pl=smoothstep(.0,.55,j*1.15+v*.75-f.y*1.02-.44)*smoothstep(-.02,.14,f.x)*smoothstep(1.02,.86,f.x)*smoothstep(-.1,.06,f.y);
    vec3 ba=mix(vec3(.75,.10,.012),vec3(1.35,.42,.055),smoothstep(.15,.95,pl)); c+=ba*pl*.98*k*(uV[2]+uV[3]+uV[4])*.62;
    for(int i=0;i<2;i++){ float s=float(i),zv=fract(uT*(.055+.013*s)+s*.37),kol=floor(uT*(.055+.013*s)+s*.37); vec2 r=vec2(.2+.6*h(vec2(kol,s))+.05*sin(uT*.8+s),zv*1.05); vec2 e=(f-r)*vec2(1.65,1.); c+=vec3(.8,.3,.06)*smoothstep(.016,.0,length(e))*k*(1.-zv)*smoothstep(0.,.1,zv); } }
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
    g.linkProgram(pr); if (!g.getProgramParameter(pr, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(pr)); g.useProgram(pr); this.u = n => g.getUniformLocation(pr, n); this.uV = this.u('uV[0]'); this.uR = this.u('uR'); this.uT = this.u('uT');
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); const a = g.getAttribLocation(pr, 'p'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
    addEventListener('resize', () => this.velikost()); this.velikost();
    this.pripraveno = Promise.all(VRSTVY.map(n => obr(`zatisi/${n}.webp`))).then(o => { o.forEach((x, i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, g.createTexture()); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, x); g.uniform1i(this.u('t' + i), i); }); this.je = true; });
  }
  velikost() { const d = Math.min(devicePixelRatio, 1.25); this.c.width = innerWidth * d; this.c.height = innerHeight * d; this.g.viewport(0, 0, this.c.width, this.c.height); if (this.je) this.snimek(this.t || 0); }
  start() { if (this.bezi) return; this.bezi = true; let posl = 0; const f = c => { if (!this.bezi) return; if (this.je && c - posl > 30) { posl = c; this.snimek(c / 1000 % 7200); } requestAnimationFrame(f); }; requestAnimationFrame(f); }
  stop() { this.bezi = false; }
  snimek(t) {
    this.t = t; const g = this.g, zar = .92 + .16 * sum(t * .9, 1) + .10 * sum(t * 2.6, 9), z = s => .30 + .42 * sum(t * .55, s * 13) + .10 * sum(t * 1.9, s * 31);
    g.uniform1fv(this.uV, [1 + .025 * Math.sin(t * .8) * Math.sin(t * 1.9), 1, z(1) * zar, z(2) * zar, z(3) * zar]); g.uniform2f(this.uR, this.c.width, this.c.height); g.uniform1f(this.uT, t); g.drawArrays(g.TRIANGLES, 0, 3);
  }
}
