// 3D lahev: tvar podle regionu, vlastní etiketa, příjezd, nalití do degustační sklenky, kouř u rašelinových.
import * as T from '../vendor/three.min.js';
import { RoomEnvironment } from '../vendor/RoomEnvironment.js';

const TVARY = { // [poloměr, výška] zdola nahoru
  tall:  [[0,0],[.5,0],[.54,.05],[.54,2.05],[.51,2.22],[.4,2.4],[.24,2.55],[.185,2.72],[.18,3.2],[.21,3.22],[.21,3.32],[.17,3.34]],
  round: [[0,0],[.54,0],[.59,.06],[.62,.7],[.62,1.55],[.57,1.95],[.42,2.25],[.25,2.45],[.185,2.62],[.18,3.08],[.21,3.1],[.21,3.2],[.17,3.22]],
  broad: [[0,0],[.58,0],[.62,.05],[.62,1.85],[.6,1.98],[.5,2.1],[.28,2.2],[.19,2.34],[.185,2.86],[.22,2.88],[.22,2.98],[.17,3]],
  flask: [[0,0],[.6,0],[.65,.06],[.65,1.3],[.61,1.46],[.45,1.64],[.25,1.76],[.19,1.9],[.185,2.3],[.22,2.32],[.22,2.42],[.17,2.44]],
};
const STITEK = { tall: [.42, 1.86], round: [.46, 1.72], broad: [.32, 1.72], flask: [.22, 1.2] };
const v2 = p => p.map(([x, y]) => new T.Vector2(x, y));
const hladce = (body, n = 90) => new T.CatmullRomCurve3(body.map(([x, y]) => new T.Vector3(x, y, 0)), false, 'catmullrom', .34).getPoints(n).map(p => new T.Vector2(Math.max(0, p.x), p.y));
const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
const usek = (t, a, b) => ease((t - a) / (b - a));

// Kapalina s vodorovnou hladinou i v nakloněné lahvi
function kapalina(barva) {
  return new T.ShaderMaterial({
    side: T.DoubleSide,
    uniforms: { uL: { value: 0 }, uC: { value: new T.Color(barva) }, uB: { value: 0 } },
    vertexShader: `varying vec3 vW; varying vec3 vN; varying vec3 vV;
      void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vV=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform float uL; uniform float uB; uniform vec3 uC; varying vec3 vW; varying vec3 vN; varying vec3 vV;
      void main(){ if(vW.y>uL) discard;
        float f=abs(dot(normalize(vN),vV));
        vec3 jas=uC*1.12+vec3(.05,.012,.0); vec3 tma=uC*uC*.22;
        vec3 c=mix(tma,jas,pow(f,1.9));
        c+=vec3(1.,.62,.22)*pow(max(0.,1.-abs(vN.x*.8+.42)*3.2),2.)*.34;
        c*=.5+.62*smoothstep(uB,uL,vW.y);
        if(!gl_FrontFacing) c=uC*1.25+vec3(.07,.03,.0);
        gl_FragColor=vec4(c,1.); 
        #include <colorspace_fragment>
      }`,
  });
}

function etiketa(w) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 1100;
  const g = c.getContext('2d'), R = '#7A2A1E';
  g.fillStyle = '#F1E7D3'; g.fillRect(0, 0, 1024, 1100);
  g.strokeStyle = R; g.lineWidth = 4; g.strokeRect(36, 36, 952, 1028); g.lineWidth = 2; g.strokeRect(54, 54, 916, 992);
  g.fillStyle = R; g.textAlign = 'center';
  const mezery = (t, px) => { try { g.letterSpacing = px + 'px'; } catch {} return t; };
  g.font = "600 44px 'EB Garamond'"; g.fillText(mezery(w.region.toUpperCase(), 7), 512, 150); mezery('', 0);
  const kos = (x, y, r) => { g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y); g.fill(); };
  const linka = y => { g.fillRect(250, y - 1, 210, 3); g.fillRect(564, y - 1, 210, 3); kos(512, y, 13); };
  linka(205);
  g.fillStyle = '#1C1A17';
  let vel = 158, radky;
  const zalom = () => { g.font = `600 ${vel}px 'Cormorant Garamond'`; const out = ['']; for (const s of w.name.split(' ')) { const z = (out.at(-1) + ' ' + s).trim(); if (g.measureText(z).width > 850 && out.at(-1)) out.push(s); else out[out.length - 1] = z; } return out; };
  while ((radky = zalom()).length > 3 || radky.some(r => g.measureText(r).width > 860)) vel -= 6;
  const y0 = 510 - (radky.length - 1) * vel * .46;
  radky.forEach((r, i) => g.fillText(r, 512, y0 + i * vel * .92));
  g.fillStyle = R; linka(770);
  g.fillStyle = '#2f2a25'; g.font = "italic 400 54px 'EB Garamond'"; g.fillText(w.origin.split(' · ').slice(0, 2).join(' · '), 512, 860, 880);
  g.font = "600 50px 'EB Garamond'"; g.fillText(`${w.abv}   ·   ${w.vol}   ·   č. ${w.no}`, 512, 950, 880);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
}
function puf() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,.55)'); r.addColorStop(.5, 'rgba(255,255,255,.16)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new T.CanvasTexture(c);
}

export class Lahev {
  constructor(canvas) {
    this.r = new T.WebGLRenderer({ canvas, alpha: true, antialias: true });
    this.r.toneMapping = T.ACESFilmicToneMapping; this.r.toneMappingExposure = 1.05;
    this.s = new T.Scene();
    const pm = new T.PMREMGenerator(this.r); this.s.environment = pm.fromScene(new RoomEnvironment(), .03).texture; this.s.environmentIntensity = .42;
    this.cam = new T.PerspectiveCamera(27, 1, .1, 60);
    const l1 = new T.DirectionalLight('#ffd9a8', 2.1); l1.position.set(3, 4, 4); this.s.add(l1);
    this.rim = new T.PointLight('#ff8a3a', 30, 14); this.rim.position.set(-2.6, 2.4, -1.8); this.s.add(this.rim);
    this.prejezd = new T.PointLight('#fff0d8', 0, 10); this.s.add(this.prejezd);
    // stůl: jen teplá záře a stín
    const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
    const z = g.createRadialGradient(256, 256, 20, 256, 256, 256); z.addColorStop(0, 'rgba(214,120,48,.5)'); z.addColorStop(.35, 'rgba(120,52,22,.28)'); z.addColorStop(1, 'rgba(20,10,8,0)');
    g.fillStyle = z; g.fillRect(0, 0, 512, 512);
    const stul = new T.Mesh(new T.PlaneGeometry(8, 8), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false })); stul.rotation.x = -Math.PI / 2; stul.position.y = -.004; this.s.add(stul); this.stul = stul;
    this.sklo = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
      vertexShader: `varying vec3 vN; varying vec3 vV; varying float vY; void main(){ vec4 w=modelMatrix*vec4(position,1.); vY=position.y; vN=normalize(mat3(modelMatrix)*normal); vV=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `varying vec3 vN; varying vec3 vV; varying float vY;
        void main(){ vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 v=normalize(vV); float f=1.-abs(dot(n,v)); vec3 r=reflect(-v,n);
          float hrana=pow(f,3.2);
          float okno=smoothstep(.62,.7,r.x)*(1.-smoothstep(.84,.92,r.x))*smoothstep(-.3,.1,r.y)*step(0.,r.z+.6);
          float pruh=smoothstep(-.9,-.86,r.x)*(1.-smoothstep(-.8,-.72,r.x));
          vec3 c=vec3(1.,.86,.68)*(hrana*.5+(gl_FrontFacing?okno*.34+pruh*.3:0.))+vec3(.03,.02,.014);
          gl_FragColor=vec4(c,.06+hrana*.35); }` });
    this.postavSklenku();
    this.kour = []; const m = puf();
    for (let i = 0; i < 26; i++) { const s = new T.Sprite(new T.SpriteMaterial({ map: m, transparent: true, opacity: 0, depthWrite: false, color: '#cbb9a8' })); s.userData = { f: Math.random(), x: (Math.random() - .5) * 2.4, r: .7 + Math.random() }; this.s.add(s); this.kour.push(s); }
    this.w = null; this.t0 = 0; this.t1 = -99; this.bezi = false; this.tempo = 1; this.klid = false; this.k = 0; this.posl = 0;
    addEventListener('resize', () => this.velikost()); this.velikost();
  }
  velikost() {
    const W = innerWidth, H = innerHeight; this.r.setPixelRatio(Math.min(devicePixelRatio, 1.25)); this.r.setSize(W, H, false);
    this.cam.aspect = W / H; this.cam.position.set(0, 1.95, 9.3); this.cam.lookAt(0, 1.62, 0);
    this.W = W; this.H = H; this.stred();
  }
  // v klidovém režimu se lahev se sklenkou přesune doprostřed
  stred() {
    const { W, H } = this; this.cam.setViewOffset(W, H, Math.min(W, H * 16 / 9) * (.262 - .24 * ease(this.k || 0)), 0, W, H); this.cam.updateProjectionMatrix();
  }
  postavSklenku() {
    const g = new T.Group();
    const stena = hladce([[.03,.3],[.16,.33],[.3,.46],[.355,.64],[.33,.84],[.265,1.05],[.235,1.26],[.25,1.34]], 60);
    const noha = [[0,0],[.25,0],[.27,.03],[.24,.08],[.12,.16],[.085,.24],[.12,.31],[.03,.32]];
    g.add(new T.Mesh(new T.LatheGeometry(stena, 72), this.sklo()), new T.Mesh(new T.LatheGeometry(v2(noha), 72), this.sklo()));
    const uvnitr = [new T.Vector2(0, .335), ...stena.filter(p => p.y > .34).map(p => new T.Vector2(p.x - .018, p.y))];
    this.dram = new T.Mesh(new T.LatheGeometry(uvnitr, 72), kapalina('#c4781a')); this.dram.renderOrder = -1; g.add(this.dram);
    g.position.set(1.0, 0, .75); this.s.add(g); this.sklenka = g;
    this.proud = new T.Mesh(new T.CylinderGeometry(.016, .011, 1, 14), new T.MeshBasicMaterial({ color: '#d98a2a', transparent: true, opacity: .9 })); this.proud.visible = false; this.s.add(this.proud);
  }
  async ukaz(w, tempo = 1) {
    if (this.w?.id === w.id) return;
    try { await Promise.all([document.fonts.load("600 100px 'Cormorant Garamond'", 'Aěř'), document.fonts.load("600 40px 'EB Garamond'", 'Aěř'), document.fonts.load("italic 40px 'EB Garamond'", 'Aěř'), document.fonts.load("500 40px 'EB Garamond'", 'Aěř')]); } catch {}
    if (this.lahev) { this.s.remove(this.lahev); this.lahev.traverse(o => { o.geometry?.dispose(); o.material?.map?.dispose(); o.material?.dispose(); }); }
    const p = TVARY[w.shape] || TVARY.tall, vrch = p.at(-1)[1], obrys = hladce(p, 130), g = new T.Group(), osa = new T.Group();
    const krk = p.at(-4)[1];
    const uvnitr = obrys.filter(q => q.y > .07 && q.y < krk).map(q => new T.Vector2(Math.max(0, q.x - .035), q.y));
    this.liq = new T.Mesh(new T.LatheGeometry([new T.Vector2(0, .07), ...uvnitr], 96), kapalina(w.tint)); this.liq.renderOrder = -1;
    const sklo = new T.Mesh(new T.LatheGeometry(obrys, 96), this.sklo());
    const [a, b] = STITEK[w.shape] || STITEK.tall, rr = Math.max(...p.map(q => q[0])) + .008, sir = Math.min(2.25, (b - a) / rr * .94);
    const st = new T.Mesh(new T.CylinderGeometry(rr, rr, b - a, 64, 1, true, -sir / 2, sir), new T.MeshStandardMaterial({ map: etiketa(w), roughness: .82, envMapIntensity: .6 })); st.position.y = (a + b) / 2;
    const zada = new T.Mesh(new T.CylinderGeometry(rr - .002, rr - .002, b - a, 64, 1, true, -sir / 2, sir), new T.MeshStandardMaterial({ color: '#5d4632', side: T.BackSide, roughness: 1 })); zada.position.y = st.position.y;
    const zatka = new T.Mesh(new T.LatheGeometry(v2([[.0,-.42],[.205,-.42],[.215,-.4],[.232,.05],[.235,.2],[.22,.235],[0,.24]]), 64), new T.MeshPhysicalMaterial({ color: '#5a1c13', roughness: .38, clearcoat: .7, clearcoatRoughness: .25 })); zatka.position.y = vrch - .02;
    osa.add(this.liq, sklo, zada, st); g.add(osa, zatka); this.osa = osa; this.zatka = zatka; this.vrch = vrch; this.krk = krk; this.lahev = g; this.s.add(g);
    this.dram.material.uniforms.uC.value.set(w.tint); this.proud.material.color.set(w.tint).multiplyScalar(1.5);
    this.w = w; this.t0 = performance.now() / 1000; this.tempo = tempo; this.t1 = this.t0 + 3.4 / tempo;
  }
  nalej() { this.t1 = performance.now() / 1000; }
  start() { if (this.bezi) return; this.bezi = true; const f = () => { if (!this.bezi) return; this.snimek(performance.now() / 1000); requestAnimationFrame(f); }; f(); }
  stop() { this.bezi = false; }
  snimek(t) {
    if (!this.w) return;
    const cil = this.klid ? 1 : 0, dt = Math.min(.1, Math.max(0, t - this.posl)); this.posl = t; if (this.k !== cil) { this.k = cil ? Math.min(1, this.k + dt / 2.4) : Math.max(0, this.k - dt / 1.1); this.stred(); }
    const a = (t - this.t0) * this.tempo, b = (t - this.t1) * this.tempo, prij = usek(a, 0, 2.6);
    const L = this.lahev, D = 5.6;
    // příjezd: ze tmy, otočka etiketou k nám, pak jen lehké dýchání
    const zvedni = usek(b, .5, 1.6) - usek(b, 4.1, 5.3), nakl = usek(b, 1, 2.1) - usek(b, 3.7, 4.7);
    L.rotation.set(0, 0, 0); this.osa.rotation.y = (1 - prij) * -5.2 + Math.sin(t * .35) * .16 * prij * (1 - nakl);
    this.zatka.position.y = this.vrch - .02 + (usek(b, 0, .5) - usek(b, 5.2, 5.7)) * .9; this.zatka.position.x = -(usek(b, .2, .7) - usek(b, 4.9, 5.4)) * .9; this.zatka.visible = !(b > .55 && b < 5.05);
    L.rotation.z = -nakl * 1.78; // hrdlo míří ke sklence
    L.position.set(-.42 * prij - .0 + zvedni * -1.0, (1 - prij) * -.5 + zvedni * 2.25, 0 + zvedni * .75);
    L.updateMatrixWorld(true);
    const hrdlo = new T.Vector3(.16, this.vrch, 0).applyMatrix4(L.matrixWorld), dno = new T.Vector3(0, .07, 0).applyMatrix4(L.matrixWorld);
    const u = this.liq.material.uniforms; const plna = L.position.y + this.krk * .74;
    u.uL.value = plna * (1 - nakl) + (hrdlo.y + .06) * nakl; u.uB.value = Math.min(dno.y, hrdlo.y);
    // sklenka a proud
    const dole = .335, hl = dole + .36 * usek(b, 2.15, 4), du = this.dram.material.uniforms; du.uL.value = b < 2.15 ? -1 : hl + Math.sin(t * 9) * .006 * (b < 4.4 ? 1 : 0); du.uB.value = dole;
    const tece = b > 2.05 && b < 3.95; this.proud.visible = tece;
    if (tece) { const dno2 = Math.max(hl, .34), zac = hrdlo.y - (b > 3.7 ? (b - 3.7) * 6 : 0), kon = b < 2.2 ? T.MathUtils.lerp(hrdlo.y, dno2, (b - 2.05) / .15) : dno2; const h = Math.max(.01, zac - kon); this.proud.scale.set(1, h, 1); this.proud.position.set(this.sklenka.position.x, kon + h / 2, this.sklenka.position.z); if (zac <= kon) this.proud.visible = false; }
    this.sklenka.position.y = (usek(a, 1.4, 2.8) - 1) * 2.4;
    // sladit hrdlo s osou sklenky
    if (nakl > 0) { L.position.x += (this.sklenka.position.x - .03 - hrdlo.x) * nakl; }
    this.prejezd.position.set(-3 + a * 2.4, 2.2, 2.4); this.prejezd.intensity = a < 3 ? 26 * Math.sin(Math.min(1, a / 3) * Math.PI) : 0;
    this.rim.intensity = 26 + Math.sin(t * 7.3) * 2 + Math.sin(t * 13.1) * 1.6; this.stul.material.opacity = prij * (.85 + Math.sin(t * 5.1) * .04);
    const sila = [0, .08, .14, .2][this.w.smoke] * prij;
    this.kour.forEach(s => { const q = (t * .055 * s.userData.r + s.userData.f) % 1; s.position.set(-.42 + s.userData.x * (.6 + q) + Math.sin(t * .4 + s.userData.f * 9) * .25, .1 + q * 3.7, -1.1); s.scale.setScalar(.9 + q * 2.3); s.material.opacity = sila * Math.sin(q * Math.PI); s.material.rotation = s.userData.f * 6 + t * .06; });
    this.r.render(this.s, this.cam);
  }
}
