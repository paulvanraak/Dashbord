import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const $ = id => document.getElementById(id), { sin, cos, min, max, abs, exp, PI } = Math;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, touch = matchMedia('(pointer: coarse)').matches;
const fail = e => { $('q').textContent = 'Laden mislukt: ' + (e.message || e); console.error(e); };

// ---- laden met voortgang
async function bytes(url, size) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  const rd = r.body.getReader(), parts = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; $('g').style.width = min(100, n / size * 100) + '%'; }
  const o = new Uint8Array(n); let k = 0; for (const p of parts) { o.set(p, k); k += p.length; }
  const b = atob(JSON.parse(new TextDecoder().decode(o)).glb), g = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) g[i] = b.charCodeAt(i); return g.buffer; // GLB als base64: laadt ook via een openbare link
}
const tex = (f, srgb) => new Promise((ok, no) => new THREE.TextureLoader().load(f, t => {
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; ok(t); }, undefined, () => no(new Error(f))));

async function start() {
  const [pad, buf, wn, vn, ...felt] = await Promise.all([fetch('pad.json').then(r => r.json()), bytes('landschap.json', 8332198), tex('water_normaal.jpg'), tex('vilt_normaal.jpg'),
    ...['ground', 'orange', 'navy', 'cyan', 'path', 'white'].map(k => tex(`vilt_${k}.jpg`, true))]);
  const gltf = await new GLTFLoader().parseAsync(buf, ''), { R, VC, WL, stones: ST } = pad, N = ST.length;
  const FELT = { Grond: felt[0], Akker_Oranje: felt[1], Akker_Marine: felt[2], Akker_Cyaan: felt[3], Pad: felt[4], Kade: felt[5] };

  const ren = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }); document.body.prepend(ren.domElement);
  ren.shadowMap.enabled = true; ren.shadowMap.type = THREE.PCFSoftShadowMap; ren.shadowMap.autoUpdate = false; ren.toneMapping = THREE.NeutralToneMapping;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1, .3, 1600);
  const SUN = new THREE.Vector3(.36, .19, -1).normalize(), LIGHT = new THREE.Vector3(.46, .36, -1).normalize();
  const U = { uM: { value: 0 }, uT: { value: 0 }, uSun: { value: SUN }, uFog: { value: 1 }, uTex: { value: null }, uRes: { value: new THREE.Vector2() }, uN: { value: wn } };

  // ---- lucht: teal -> crème -> roze horizon met laagstaande zon
  const SKY = `vec3 sky(vec3 d,vec3 s){float h=d.y;vec3 c=mix(vec3(.74,.45,.36),vec3(.62,.38,.35),smoothstep(-.06,.08,h));c=mix(c,vec3(.52,.44,.34),smoothstep(.06,.17,h));c=mix(c,vec3(.24,.37,.34),smoothstep(.14,.30,h));c=mix(c,vec3(.085,.23,.29),smoothstep(.27,.6,h));
    float a=max(dot(d,s),0.);c+=vec3(1.,.55,.22)*(pow(a,10.)*.22+pow(a,70.)*.5);return c;}`;
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U,
    vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 d;uniform vec3 uSun;uniform float uM;${SKY}void main(){vec3 n=normalize(d);if(uM>.5)n.y=-n.y;vec3 c=sky(n,uSun);float a=dot(n,uSun);c+=vec3(5.,3.9,2.4)*smoothstep(.9972,.9982,a)*(uM>.5?.35:1.);float b=sin(n.x*7.+n.y*31.)*sin(n.x*3.-n.y*47.);c+=vec3(.05,.035,.03)*b*smoothstep(.08,.3,n.y)*(1.-smoothstep(.4,.7,n.y));gl_FragColor=vec4(c,1.);}` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 32), skyMat); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
  { const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.SphereGeometry(500, 48, 32), skyMat)); const p = new THREE.PMREMGenerator(ren); scene.environment = p.fromScene(s, .02, .1, 1000).texture; scene.environmentIntensity = .78; }
  const sun = new THREE.DirectionalLight(0xffc48a, 3.6); sun.castShadow = true; sun.shadow.mapSize.set(touch ? 2048 : 4096, touch ? 2048 : 4096); sun.shadow.bias = -.0006; sun.shadow.normalBias = .12; sun.shadow.radius = 3; scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight(0xbfd6de, 0xc79a7c, .85));

  // ---- materialen: gespiegelde tweede doorgang (exact rond de cilinder) + warme nevel
  const patch = m => {
    m.side = THREE.DoubleSide; m.shadowSide = THREE.FrontSide;
    m.onBeforeCompile = s => {
      s.uniforms.uM = U.uM; s.uniforms.uSun = U.uSun; s.uniforms.uFog = U.uFog;
      s.vertexShader = 'uniform float uM;varying float vR;varying vec3 vP;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
        vec4 wp=vec4(transformed,1.);
        #ifdef USE_INSTANCING
        wp=instanceMatrix*wp;
        #endif
        wp=modelMatrix*wp;vP=wp.xyz;vec2 q=vec2(wp.y+${R.toFixed(1)},wp.z);vR=length(q);
        if(uM>.5){wp.yz=q/vR*(${(2 * (R + WL)).toFixed(3)}-vR)-vec2(${R.toFixed(1)},0.);gl_Position=projectionMatrix*viewMatrix*wp;}`);
      s.fragmentShader = `uniform float uM,uFog;uniform vec3 uSun;varying float vR;varying vec3 vP;${SKY}\n` + s.fragmentShader
        .replace('#include <clipping_planes_fragment>', `if(uM>.5&&vR<${(R + WL - .03).toFixed(3)})discard;\n#include <clipping_planes_fragment>`)
        .replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'))
        .replace('#include <opaque_fragment>', `
          float dist=length(vP-cameraPosition);vec3 dir=(vP-cameraPosition)/dist;
          float rim=pow(1.-saturate(abs(dot(normalize(vViewPosition),normal))),3.);outgoingLight+=diffuseColor.rgb*vec3(1.,.72,.45)*rim*.35;
          outgoingLight=mix(outgoingLight,sky(normalize(vec3(dir.x,max(dir.y,.0)+.02,dir.z)),uSun),uFog*(1.-exp(-max(dist-22.,0.)*.0050))*.72);
          #include <opaque_fragment>`);
    };
    if (FELT[m.name]) { m.map = FELT[m.name]; m.color.set(0xffffff); m.normalMap = vn; m.normalScale.set(.45, .45); }
    if (m.name === 'Goud') { m.envMapIntensity = 2.3; m.roughness = .27; m.color.set('#ffc862'); }
    if (m.name === 'Raam_Licht') m.emissiveIntensity = 1.5;
    m.needsUpdate = true;
  };
  const water = new THREE.ShaderMaterial({ uniforms: U, side: THREE.DoubleSide,
    vertexShader: 'varying vec2 vU;varying vec3 vP,vN;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader: `varying vec2 vU;varying vec3 vP,vN;uniform sampler2D uTex,uN;uniform vec2 uRes;uniform float uT,uFog;uniform vec3 uSun;${SKY}
    void main(){vec3 a=texture2D(uN,vU*vec2(1.,1.7)+vec2(uT*.010,uT*.014)).xyz*2.-1.,b=texture2D(uN,vU*vec2(2.3,3.6)-vec2(uT*.017,uT*.009)).xyz*2.-1.;vec2 r=a.xy+b.xy*.55;
      vec3 V=cameraPosition-vP;float D=length(V);V/=D;float k=1./(1.+D*.035);vec3 n=normalize(normalize(vN)+vec3(r.x,0.,r.y)*.17*(.35+.65*k));
      vec2 s=gl_FragCoord.xy/uRes;vec3 R=texture2D(uTex,clamp(s+vec2(r.x*.03,r.y*.055)*(.25+k),.002,.998)).rgb;
      float F=pow(1.-max(dot(n,V),0.),2.6);vec3 c=mix(vec3(.035,.15,.20),vec3(.06,.24,.29),clamp(.5+r.x*.6,0.,1.));c=mix(c,R,clamp(.30+.68*F,0.,.96));
      float g=pow(max(dot(n,normalize(V+uSun)),0.),340.);c+=vec3(3.4,2.3,1.2)*g;
      vec3 d=-V;c=mix(c,sky(normalize(vec3(d.x,max(d.y,0.)+.02,d.z)),uSun),uFog*(1.-exp(-max(D-30.,0.)*.005))*.7);gl_FragColor=vec4(c,1.);}` });

  // ---- glTF omzetten naar instanties per strook (weinig draw calls)
  const pivot = new THREE.Group(); pivot.position.y = -R; scene.add(pivot); const root = new THREE.Group(); root.position.y = R; pivot.add(root);
  gltf.scene.updateMatrixWorld(true); const seen = new Set(), bins = new Map(), waters = [], chunks = [], CH = 40, live = new Set(), balloons = [];
  for (const c of gltf.animations) for (const t of c.tracks) live.add(t.name.replace(/\.\w+$/, ''));
  const angle = p => Math.atan2(-p.z, p.y + R), ctr = new THREE.Vector3(), stoneMeshes = { lid: null, foot: {} };
  const inLive = o => { for (; o; o = o.parent) if (live.has(o.name)) return true; return false; };
  gltf.scene.traverse(o => {
    if (!o.isMesh) return; const m = o.material; if (!seen.has(m)) { seen.add(m); if (m.name !== 'Water') patch(m); }
    if (o.name === 'Zon' || m.name === 'Zon') return; if (m.name === 'Water') { waters.push(o); return; }
    if (inLive(o)) return;
    let sid = null, bal = null; for (let q = o; q; q = q.parent) { const e = /^StepStones(\d+)$/.exec(q.name); if (e) sid = +e[1]; if (/^Luchtballon/.test(q.name)) bal = q.name; }
    o.geometry.boundingSphere || o.geometry.computeBoundingSphere(); ctr.copy(o.geometry.boundingSphere.center).applyMatrix4(o.matrixWorld);
    const big = o.geometry.boundingSphere.radius * o.matrixWorld.getMaxScaleOnAxis(), k = Math.floor(angle(ctr) * R / CH), key = [o.geometry.uuid, m.uuid, sid ? 's' : bal || k].join();
    if (!bins.has(key)) bins.set(key, { g: o.geometry, m, k, list: [], ids: [], bal, big, stone: !!sid }); const b = bins.get(key); b.list.push(o.matrixWorld.clone()); b.ids.push(sid);
  });
  const stoneInst = [];
  for (const b of bins.values()) {
    const me = new THREE.InstancedMesh(b.g, b.m, b.list.length); b.list.forEach((x, i) => me.setMatrixAt(i, x)); me.castShadow = !/^(Pad|Grond|Onderkant)$/.test(b.m.name) || b.m.name === 'Pad'; me.receiveShadow = true;
    if (b.m.name === 'Wolk' && b.big > 3) me.castShadow = false;
    if (b.stone) { me.frustumCulled = false; stoneInst.push({ me, base: b.list, ids: b.ids }); root.add(me); }
    else if (b.bal) { const g = balloons.find(q => q.name === b.bal) || (() => { const q = new THREE.Group(); q.name = b.bal; balloons.push(q); root.add(q); return q; })(); g.add(me); }
    else { me.computeBoundingSphere(); const c = me.boundingSphere.center, a = angle(c); chunks.push({ me, a, e: me.boundingSphere.radius / R, sky: b.m.name === 'Wolk' && b.big > 3 }); root.add(me); }
  }
  for (const w of waters) { const me = new THREE.Mesh(w.geometry, water); me.matrixAutoUpdate = false; me.matrix.copy(w.matrixWorld); me.layers.set(1); root.add(me); }
  cam.layers.enable(1);
  // draaiende wieken en rotoren
  const movers = [];
  for (const n of live) { const o = gltf.scene.getObjectByName(n); if (o) movers.push(o); }
  for (const o of movers) { const p = o.parent, h = new THREE.Group(); p.matrixWorld.decompose(h.position, h.quaternion, h.scale); root.add(h); h.add(o); o.traverse(q => { if (q.isMesh) { q.castShadow = q.receiveShadow = true; } }); chunks.push({ me: h, a: angle(h.position), e: .04 }); }
  const mx = new THREE.AnimationMixer(root); for (const c of gltf.animations) mx.clipAction(c).play();

  // ---- nummerborden boven iedere tiende steen
  const signs = [];
  for (let n = 10; n <= N; n += 10) {
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.beginPath(); x.arc(64, 64, 62, 0, 7); x.fill(); x.fillStyle = '#07357f'; x.beginPath(); x.arc(64, 64, 55, 0, 7); x.fill();
    x.fillStyle = '#fff'; x.font = '800 46px Rubik,system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(n, 64, 68); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, toneMapped: false })), [u, v, h] = ST[n - 1], a = (v - VC) / R, r = R + h + 2.9; s.position.set(u, r * cos(a) - R, -r * sin(a)); s.scale.setScalar(1.35); s.userData.n = n; s.layers.set(1); root.add(s); signs.push(s);
  }

  // ---- beeldbewerking
  const mirror = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }); U.uTex.value = mirror.texture;
  const comp = new EffectComposer(ren, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: touch ? 2 : 4 })); comp.addPass(new RenderPass(scene, cam));
  const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .34, .75, 1.05); comp.addPass(bloom); comp.addPass(new OutputPass());
  const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, k: { value: 1 }, res: { value: new THREE.Vector2(1, 1) } },
    vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 u;uniform sampler2D tDiffuse;uniform float t,k;uniform vec2 res;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    void main(){vec2 c=u-.5;float r=dot(c,c)*2.;float e=smoothstep(.22,1.,r)*k;vec3 o=vec3(0.);float w=0.;for(int i=0;i<10;i++){float a=float(i)*2.4,q=sqrt((float(i)+.5)/10.);vec2 d=vec2(cos(a),sin(a))*q*e*7./res;o+=vec3(texture2D(tDiffuse,u+d+c*e*.0035).r,texture2D(tDiffuse,u+d).g,texture2D(tDiffuse,u+d-c*e*.0035).b);w+=1.;}
      o=clamp(o/w,0.,1.);float l=dot(o,vec3(.3,.59,.11));o=mix(vec3(l),o,1.08);o=mix(o,o*o*(3.-2.*o),.14);o*=1.-.24*smoothstep(.25,1.2,r)*k;o+=(h(u*res+t)-.5)*.028;gl_FragColor=vec4(o,1.);}` }); comp.addPass(grade);
  let pr = min(devicePixelRatio, touch ? 1.5 : 1.75);
  const size = () => { const w = innerWidth, h = innerHeight; ren.setPixelRatio(pr); ren.setSize(w, h, false); comp.setPixelRatio(pr); comp.setSize(w, h); mirror.setSize(w * pr * .5 | 0, h * pr * .5 | 0); U.uRes.value.set(w * pr, h * pr); grade.uniforms.res.value.set(w * pr, h * pr); cam.aspect = w / h; cam.fov = cam.aspect < 1 ? 66 : 50; cam.updateProjectionMatrix(); };
  addEventListener('resize', size); size();

  // ---- beweging
  const PLACES = [[1, 'Heuvelland'], [14, 'Dorpskerk'], [26, 'Kathedraal'], [40, 'Haven en tuibrug'], [58, 'Houten boogbrug'], [66, 'Molens'], [83, 'Grachten en Dom'], [97, 'Spoor en paleis'], [105, 'Zeebrug'], [121, 'Waddeneiland'], [140, 'Vuurtoren']];
  let goal = 1, pos = 1, yaw = 0, pit = 0, ty = 0, tp = 0, auto = false, over = false, fly = null, last = 0, orbit = null, autoT = 0, foglev = 1; const press = new Float32Array(N + 1);
  const samp = (p, i) => { p = min(max(p, 1), N) - 1; const a = Math.floor(p), b = min(a + 1, N - 1), f = p - a; return ST[a][i] + (ST[b][i] - ST[a][i]) * f; };
  const extr = p => p < 1 ? ST[0][1] + (p - 1) * 3.34 : p > N ? ST[N - 1][1] + (p - N) * 3.34 : samp(p, 1);
  const avg = (p, i, w) => { let s = 0; for (let k = -3; k <= 3; k++) s += samp(p + k * w / 3, i); return s / 7; };
  const L = (u, v, h, a0, o) => { const a = (v - VC) / R - a0, r = R + h; return o.set(u, r * cos(a) - R, -r * sin(a)); };
  const A = new THREE.Vector3(), B = new THREE.Vector3();
  const go = n => { goal = min(N, max(1, n)); if (over) setOver(false); if (fly) setFly(false); if (abs(goal - pos) > 14 || calm) pos = goal + (calm ? 0 : goal > pos ? -5 : 5); ui(); };
  const ui = () => { $('k').textContent = `${goal} / ${N}`; let c = 0; PLACES.forEach(([n], i) => { if (goal >= n) c = i; }); [...$('l').children].forEach((b, i) => b.setAttribute('aria-current', i === c)); $('p').disabled = goal === 1; $('f').disabled = goal === N; $('f').style.opacity = goal === N ? .5 : 1; $('p').style.opacity = goal === 1 ? .5 : 1; };
  const setAuto = v => { auto = v; autoT = 0; $('a').setAttribute('aria-pressed', v); if (v && over) setOver(false); if (v && fly) setFly(false); if (v && goal === N) go(1); };
  const setOver = v => { if (v && fly) setFly(false); over = v; if (v) { setAuto(false); cam.position.set(330, 95, 215); orbit = new OrbitControls(cam, ren.domElement); orbit.target.set(0, -92, 0); orbit.enableDamping = true; orbit.minDistance = 30; orbit.maxDistance = 800; if (cam.aspect < 1) cam.position.multiplyScalar(1.7); orbit.update(); } else { orbit?.dispose(); orbit = null; } };
  // vrij vliegen: positie in vlakke coördinaten, zodat 'omhoog' overal op de bol klopt
  const setFly = on => {
    if (on) { if (over) setOver(false); setAuto(false); fly = { u: avg(pos - 2.5, 0, 1.4), v: extr(pos - 2.75), h: avg(pos - .6, 2, 1.6) + 4.7, vel: new THREE.Vector3(), yaw: cam.rotation.y, pit: cam.rotation.x }; }
    else if (fly) { let b = 0; ST.forEach((s, i) => { if (Math.hypot(s[0] - fly.u, s[1] - fly.v) < Math.hypot(ST[b][0] - fly.u, ST[b][1] - fly.v)) b = i; }); fly = null; goal = pos = b + 1; yaw = ty = pit = tp = 0; ui(); }
    joy.x = joy.y = lift = 0; keys.clear(); ptr.clear(); document.body.classList.toggle('fly', !!fly); $('v').textContent = fly ? 'Terug naar het pad' : 'Vlieg'; tip(fly ? (touch ? 'Joystick: vliegen. Slepen: rondkijken. Knijpen: in- en uitzoomen.' : 'WASD: vliegen. Q en E: omlaag en omhoog. Slepen: rondkijken. Shift: sneller.') : '');
  };
  const joy = { x: 0, y: 0 }, keys = new Set(), ptr = new Map(); let lift = 0, tipT = 0;
  const tip = x => { clearTimeout(tipT); $('t').textContent = x; $('t').hidden = !x; if (x) tipT = setTimeout(() => $('t').hidden = true, 6000); };
  const dolly = (f, r = 0, up = 0) => { const e = new THREE.Vector3(r, up, -f).applyQuaternion(cam.quaternion); fly.u += e.x; fly.h += e.y; fly.v -= e.z * R / (R + max(fly.h, 0)); };
  { const J = $('j'), K = J.firstElementChild; let id = null; const mv = e => { const b = J.getBoundingClientRect(), q = b.width / 2; let x = (e.clientX - b.left - q) / (q * .72), y = (e.clientY - b.top - q) / (q * .72); const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } joy.x = x; joy.y = -y; K.style.transform = `translate(${x * q * .6}px,${y * q * .6}px)`; };
    J.addEventListener('pointerdown', e => { id = e.pointerId; J.setPointerCapture(id); mv(e); }); J.addEventListener('pointermove', e => { if (e.pointerId === id) mv(e); });
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) J.addEventListener(n, e => { if (e.pointerId === id) { id = null; joy.x = joy.y = 0; K.style.transform = ''; } }); }
  for (const [i, d] of [['up', 1], ['dn', -1]]) { const b = $(i); b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); lift = d; }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, () => { if (lift === d) lift = 0; }); }
  addEventListener('contextmenu', e => { if (e.target.closest?.('canvas,#j,#ud')) e.preventDefault(); });
  $('l').append(...PLACES.map(([n, t]) => { const b = document.createElement('button'), s = document.createElement('span'); b.append(t); s.textContent = n; b.append(s); b.onclick = () => { setAuto(false); go(n); menu(false); }; return b; }));
  const menu = v => { $('l').hidden = !v; $('m').setAttribute('aria-expanded', v); }; $('m').onclick = () => menu($('l').hidden);
  $('f').onclick = () => { setAuto(false); go(goal + 1); }; $('p').onclick = () => { setAuto(false); go(goal - 1); }; $('a').onclick = () => setAuto(!auto); $('v').onclick = () => setFly(!fly);
  { const b = document.createElement('button'), s = document.createElement('span'); b.append('Overzicht van boven'); s.textContent = '360°'; b.append(s); b.onclick = () => { setOver(true); menu(false); }; $('l').append(b); }
  addEventListener('blur', () => keys.clear()); addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('keydown', e => { if (fly) { if (e.key === 'Escape') return setFly(false); if (/^(Key[WASDQE]|Arrow|Shift)/.test(e.code)) { keys.add(e.code); if (e.code.startsWith('Arrow')) e.preventDefault(); } return; } if (e.code === 'KeyF') return setFly(true); const k = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1, PageDown: 10, PageUp: -10 }[e.key]; if (k) { e.preventDefault(); setAuto(false); go(goal + k); } else if (e.key === 'Escape') menu(false); });
  let wh = 0; ren.domElement.addEventListener('wheel', e => { if (over) return; e.preventDefault(); const dy = e.deltaY * (e.deltaMode ? 30 : 1); if (fly) return dolly(-dy * .03); wh += dy; const s = Math.trunc(wh / 60); if (s) { wh -= s * 60; setAuto(false); go(goal + max(-3, min(3, s))); } }, { passive: false });
  let dn = null; const ray = new THREE.Raycaster(), cv = ren.domElement; ray.layers.enable(1);
  // één vinger: verticaal = stap, horizontaal = kijken; vliegend: kijken. Twee vingers (vliegend): knijpen en schuiven
  cv.addEventListener('pointerdown', e => { menu(false); if (over) return; cv.setPointerCapture(e.pointerId); ptr.set(e.pointerId, { x: e.clientX, y: e.clientY }); dn = ptr.size === 1 ? { id: e.pointerId, x: e.clientX, y: e.clientY, yaw: ty, m: 0, ax: null } : null; });
  cv.addEventListener('pointermove', e => {
    const p = ptr.get(e.pointerId); if (!p || over) return; const ex = e.clientX - p.x, ey = e.clientY - p.y;
    if (fly) {
      if (ptr.size === 1) { const k = 1.5 * cam.fov / 50 * PI / 3 / innerHeight * (touch ? 1.3 : 1); fly.yaw += ex * k; fly.pit = max(-1.5, min(1.5, fly.pit + ey * k)); }
      else { const o = [...ptr.entries()].find(q => q[0] !== e.pointerId)[1], a = Math.hypot(p.x - o.x, p.y - o.y), b = Math.hypot(e.clientX - o.x, e.clientY - o.y), k = .035 + max(0, fly.h) * .0015; dolly((b - a) * k * 1.6, -ex * k * .5, ey * k * .5); }
      p.x = e.clientX; p.y = e.clientY; if (dn) dn.m += abs(ex) + abs(ey); return;
    }
    p.x = e.clientX; p.y = e.clientY; if (!dn || dn.id !== e.pointerId) return; const dx = e.clientX - dn.x, dy = e.clientY - dn.y; dn.m = max(dn.m, abs(dx) + abs(dy));
    if (!dn.ax && max(abs(dx), abs(dy)) > 9) dn.ax = abs(dx) > abs(dy) ? 'x' : 'y';
    if (dn.ax === 'x') ty = max(-PI, min(PI, dn.yaw + dx / innerWidth * (touch ? 2.6 : 3.4)));
    if (dn.ax === 'y' && !dn.done && abs(dy) > 38) { dn.done = true; setAuto(false); go(goal + (dy < 0 ? 1 : -1)); }
  });
  addEventListener('pointercancel', e => { ptr.delete(e.pointerId); dn = null; });
  addEventListener('pointerup', e => { ptr.delete(e.pointerId); if (dn && dn.m < 6 && !over && !fly && e.target === cv) { ray.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), cam); let n = null; const s = ray.intersectObjects(signs)[0];
      let bd = 1e9; for (const q of stoneInst) for (const h of ray.intersectObject(q.me)) if (h.distance < bd) { bd = h.distance; n = q.ids[h.instanceId]; } if (s && s.distance < bd) n = s.object.userData.n; if (n) { setAuto(false); go(n); } } dn = null; });

  const M = new THREE.Matrix4(), T = new THREE.Matrix4();
  function frame(now) {
    const dt = min(.05, (now - last) / 1000 || .016); last = now; const t = now / 1000; if (!calm) { U.uT.value = t; mx.update(dt); }
    if (auto) { autoT += dt; if (autoT > .95) { autoT = 0; goal < N ? go(goal + 1) : setAuto(false); } }
    const d = goal - pos; pos += d * (1 - exp(-dt * 3.4)); if (abs(goal - pos) < .0005) pos = goal; const sm = 1 - exp(-dt * 6); yaw += (ty - yaw) * sm; pit += (tp - pit) * sm; if (abs(d) > .3 && !dn) ty *= 1 - dt * 2.5;
    let a0 = 0;
    if (fly) {
      const K = (a, b) => (keys.has(a) || keys.has(b) ? 1 : 0), sp = (9 + max(0, fly.h) * .35) * (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 3 : 1);
      B.set(joy.x + K('KeyD', 'ArrowRight') - K('KeyA', 'ArrowLeft'), 0, -(joy.y + K('KeyW', 'ArrowUp') - K('KeyS', 'ArrowDown'))).multiplyScalar(sp); cam.rotation.set(fly.pit, fly.yaw, 0, 'YXZ'); B.applyQuaternion(cam.quaternion); B.y += (lift + K('KeyE') - K('KeyQ')) * sp * .8;
      fly.vel.lerp(B, 1 - exp(-dt * 6)); fly.u += fly.vel.x * dt; fly.h += fly.vel.y * dt; fly.v -= fly.vel.z * dt * R / (R + max(fly.h, 0));
      fly.u = max(-190, min(190, fly.u)); fly.v = max(pad.V0 - 90, min(pad.V1 + 90, fly.v)); fly.h = max(.4, min(190, fly.h)); a0 = (fly.v - VC) / R; cam.position.set(fly.u, fly.h, 0);
    } else if (!over) {
      const v = extr(pos), vc = extr(pos - 2.75), bob = calm ? 0 : sin(pos * PI * 2) * .05; a0 = (vc - VC) / R; const uc = avg(pos - 2.5, 0, 1.4), hc = avg(pos - .6, 2, 1.6);
      L(uc, vc, hc + 4.7 + bob, a0, cam.position); L(avg(pos + 3.4, 0, 2), v + 13, hc + 1.45, a0, A); B.copy(A).sub(cam.position); const l = B.length(), y = Math.atan2(-B.x, -B.z) + yaw, p = Math.asin(B.y / l) + pit;
      cam.rotation.set(p, y, 0, 'YXZ');
    } else orbit.update();
    const hi = fly ? min(1, max(0, (fly.h - 12) / 90)) : 0; foglev += ((over ? 0 : 1 - hi * .85) - foglev) * .2; U.uFog.value = foglev; pivot.rotation.x = a0; grade.uniforms.k.value = over ? .3 : 1; grade.uniforms.t.value = t % 10;
    const back = !!fly || abs(yaw) > .45; for (const c of chunks) { const da = c.a - a0; const far = (c.sky ? 1 : touch ? .55 : .62) + hi * 1.2 + c.e; c.me.visible = over || (da > -(back ? far : .07 + c.e) && da < far); }
    balloons.forEach((b, i) => { if (!calm) { b.position.y = sin(t * .5 + i * 1.7) * .7; b.position.x = sin(t * .23 + i) * 1.1; } });
    let dirty = false; for (let n = 1; n <= N; n++) { const g = n === Math.round(pos) && !over && !fly ? 1 : 0, q = press[n] + (g - press[n]) * (1 - exp(-dt * 9)); if (abs(q - press[n]) > 1e-4) dirty = true; press[n] = q; }
    if (dirty) for (const s of stoneInst) { s.ids.forEach((n, i) => { M.copy(s.base[i]); s.me.setMatrixAt(i, M.multiply(T.makeTranslation(0, -.16 * press[n] / M.getMaxScaleOnAxis(), 0))); }); s.me.instanceMatrix.needsUpdate = true; }
    for (const s of signs) s.visible = fly ? abs(ST[s.userData.n - 1][1] - fly.v) < 170 : !over && abs(s.userData.n - pos) < 60 && (s.userData.n > pos + 1.5 || back);
    const r = over ? 260 : 62 + Math.ceil(hi * 6) * 28, sc = sun.shadow.camera, fd = r * .65; if (over) sun.target.position.set(0, -60, 0); else sun.target.position.set(cam.position.x * .7 - sin(cam.rotation.y) * fd, -3, -cos(cam.rotation.y) * fd); if (sc.right !== r) { sc.left = sc.bottom = -r; sc.right = sc.top = r; sc.near = 1; sc.far = over ? 900 : 560; sc.updateProjectionMatrix(); }
    sun.position.copy(sun.target.position).addScaledVector(over ? B.set(.5, .75, .35).normalize() : LIGHT, over ? 450 : 260); 
    ren.shadowMap.needsUpdate = true;
    // spiegeling
    U.uM.value = 1; cam.layers.set(0); ren.setRenderTarget(mirror); ren.clear(); ren.render(scene, cam); ren.setRenderTarget(null); U.uM.value = 0; cam.layers.enable(1);
    comp.render(dt);
  }
  // resolutie aanpassen aan trage apparaten
  let fc = 0, ft = performance.now(); ui();
  const loop = n => { frame(n); if (++fc === 45) { const ms = (performance.now() - ft) / 45; if (ms > 30 && pr > .8) { pr = max(.75, pr * .8); size(); } fc = 0; ft = performance.now(); } requestAnimationFrame(loop); };
  window.__landschap = { setOver, frame, ren, jump: n => { go(n); pos = goal; }, state: () => ({ goal, yaw: ty, fly: fly && { u: fly.u, v: fly.v, h: fly.h, yaw: fly.yaw, pit: fly.pit }, over }), fly: o => { setFly(true); Object.assign(fly, o); }, look: (a, b) => { yaw = ty = a; pit = tp = b; } };
  if (new URLSearchParams(location.search).has('test')) { frame(16); $('w').remove(); window.__ready = true; return; }
  requestAnimationFrame(loop); tip(touch ? 'Swipe omhoog of omlaag voor de volgende of vorige steen. Swipe opzij om rond te kijken.' : 'Scroll of gebruik de pijltjes om te stappen. Sleep om rond te kijken.'); $('w').style.opacity = 0; setTimeout(() => $('w').remove(), 700);
}
start().catch(fail);
