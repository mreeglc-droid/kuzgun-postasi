{
const $$ = (s, k = document) => [...k.querySelectorAll(s)];

/* Haber pencereleri: #haber-id adresiyle açılır, paylaşılabilir. */
function esle() {
  const id = decodeURIComponent(location.hash.slice(1));
  $$('dialog[open]').forEach(d => d.id !== id && d.close());
  const d = id.startsWith('haber-') && document.getElementById(id);
  if (d && !d.open) { d.showModal(); d.scrollTop = 0; }
}
const temizle = () => location.hash.startsWith('#haber-') && history.replaceState(null, '', location.pathname + location.search);
$$('dialog').forEach(d => {
  d.addEventListener('close', () => location.hash === '#' + d.id && temizle());
  d.addEventListener('click', o => { if (o.target === d || o.target.closest('.kapat')) { o.preventDefault(); d.close(); } });
});
addEventListener('hashchange', esle);
esle();

/* Bugünün sayısı çıkmadıysa okura söyle (Türkiye saatiyle 07.30'dan sonra). */
const g = document.getElementById('gecikme');
if (g && g.dataset.son === '1') {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map(x => [x.type, x.value]));
  const bugun = `${p.year}-${p.month}-${p.day}`;
  g.hidden = !(bugun > g.dataset.tarih && +p.hour * 60 + +p.minute >= 450);
}

/* Manşet, sütunu dolduran en büyük puntoya getirilir (en çok iki satır, dar ekranda üç). */
const mh = document.querySelector('.manset .b0 h2');
function sigdir() {
  const satir = innerWidth < 820 ? 3 : 2;
  for (let b = Math.min(170, mh.clientWidth / 3); b >= 34; b -= 2) {
    mh.style.fontSize = b + 'px';
    const s = getComputedStyle(mh);
    if (mh.scrollWidth <= mh.clientWidth + 1 && mh.firstElementChild.getClientRects().length <= satir && mh.clientHeight <= b * .94 * satir + parseFloat(s.paddingBottom) + 2) break;
  }
}
if (mh) { mh.style.overflowWrap = 'normal'; document.fonts.ready.then(sigdir); addEventListener('resize', sigdir); }

/* Canlı fotoğraflar: tek WebGL bağlamı bütün kareleri çizer, yalnızca görünenler oynar. */
const VS = 'attribute vec2 a;varying vec2 u;void main(){u=a*.5+.5;u.y=1.-u.y;gl_Position=vec4(a,0.,1.);}';
const FS = `precision highp float;varying vec2 u;uniform sampler2D s;uniform vec4 k;uniform vec2 o,ton;uniform float t,sis,kar,dalga,isik,suzul;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float b(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*n(p);p=p*2.03+7.1;a*=.5;}return v;}
float l(vec2 p){return dot(texture2D(s,p).rgb,vec3(.30,.59,.11));}
void main(){
 vec2 r=vec2(o.x/o.y,1.);
 float z=1.02+.014*sin(t*.13)+suzul*(.03+.03*sin(t*.21));
 vec2 q=(u-.5)/z+.5+vec2(sin(t*.17),cos(t*.14))*.004+suzul*vec2(sin(t*.23),cos(t*.19))*.010;
 if(dalga>0.){float d=smoothstep(dalga,dalga+.06,q.y),e=.25+max(q.y-dalga,0.)*2.2;
  q.x+=d*e*.006*sin(q.y*95./(e+.35)+t*1.9+3.*n(vec2(q.x*7.,t*.3)));
  q.y+=d*e*.004*sin(q.x*26.+t*1.25+4.*n(q*9.+t*.2));}
 q=clamp(q,.002,.998);
 vec2 m0=k.xy+q*k.zw,px=k.zw/(o*z);
 float g=l(m0);
 g+=.55*(g-.25*(l(m0+vec2(px.x,0.))+l(m0-vec2(px.x,0.))+l(m0+vec2(0.,px.y))+l(m0-vec2(0.,px.y))));
 g=clamp((g-ton.x)/(ton.y-ton.x),0.,1.);
 if(sis>0.){float f=b(u*r*vec2(1.7,3.)+vec2(t*.055,-t*.012)+b(u*r*2.2-t*.03));
  g=mix(g,.9,sis*smoothstep(.5,.9,f)*(.10+.20*u.y));}
 if(isik>0.){float w=fract(t*.075)*2.4-.7;g+=isik*.10*exp(-pow((u.x+u.y*.35-w)*4.,2.));}
 if(kar>0.){for(int i=0;i<3;i++){float j=float(i),y=10.+j*7.;vec2 p=u*r*y;p.y-=t*(1.5+j*.45);p.x+=sin(t*.5+j*2.+u.y*3.)*.6;vec2 c2=floor(p);float a=h(c2+j*17.);
  vec2 m=fract(p)-.5-(vec2(h(c2+3.),h(c2+8.))-.5)*.6;g=mix(g,1.,kar*step(.78,a)*smoothstep(.13-j*.015,.04,length(m))*(.9-j*.15));}}
 g*=1.-.10*pow(length((u-.5)*vec2(1.05,1.15))*1.28,3.);
 gl_FragColor=vec4(mix(vec3(.055,.048,.042),vec3(.975,.962,.93),clamp(g,0.,1.)),1.);}`;

const azalt = matchMedia('(prefers-reduced-motion: reduce)');
const kutular = $$('.canli');
const cam = document.createElement('canvas'), AYAR = { preserveDrawingBuffer: true, antialias: false };
const gl = kutular.length && (cam.getContext('webgl2', AYAR) || cam.getContext('webgl', AYAR));
let dur = azalt.matches;

if (gl) {
  const derle = (tur, k) => { const s = gl.createShader(tur); gl.shaderSource(s, k); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); return s; };
  const p = gl.createProgram();
  gl.attachShader(p, derle(gl.VERTEX_SHADER, VS)); gl.attachShader(p, derle(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(p, 'a'), 2, gl.FLOAT, false, 0, 0);
  const U = Object.fromEntries(['k', 'o', 'ton', 't', 'sis', 'kar', 'dalga', 'isik', 'suzul'].map(x => [x, gl.getUniformLocation(p, x)]));
  const dokular = new Map(), kareler = new Map();

  const doku = img => {
    if (!dokular.has(img.src)) {
      const d = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, d);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
      for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
      /* Küçültülen fotoğraf kırılmasın: WebGL 2 varsa mipmap kullan */
      if (gl.texStorage2D) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
      dokular.set(img.src, d);
    }
    return dokular.get(img.src);
  };

  /* Solgun kareyi aç: en koyu ve en açık yüzde birlik uçları siyaha ve beyaza yaklaştır. */
  const tonla = (img, [x, y, w, h]) => {
    const t = document.createElement('canvas'); t.width = t.height = 96;
    const c = t.getContext('2d', { willReadFrequently: true }), W = img.naturalWidth, H = img.naturalHeight;
    c.drawImage(img, x * W, y * H, w * W, h * H, 0, 0, 96, 96);
    const v = c.getImageData(0, 0, 96, 96).data, g = [];
    for (let i = 0; i < v.length; i += 4) g.push((v[i] * .30 + v[i + 1] * .59 + v[i + 2] * .11) / 255);
    g.sort((a, b) => a - b);
    return [Math.min(g[92], .3), Math.max(g[g.length - 93], .6)];
  };

  function ciz(kutu, t) {
    const k = kareler.get(kutu), en = kutu.clientWidth, boy = kutu.clientHeight;
    if (!k || !en) return;
    const o = Math.min(devicePixelRatio || 1, 2), W = Math.round(en * o), H = Math.round(boy * o);
    if (k.tuval.width !== W || k.tuval.height !== H) { k.tuval.width = W; k.tuval.height = H; }
    if (cam.width < W || cam.height < H) { cam.width = Math.max(cam.width, W); cam.height = Math.max(cam.height, H); }
    /* object-fit: cover karşılığı: kırpılmış alanı kutunun oranına uydur */
    let [x, y, w, h] = k.kirp; const oran = (w * k.img.naturalWidth) / (h * k.img.naturalHeight), hedef = W / H;
    if (oran > hedef) { const yw = w * hedef / oran; x += (w - yw) / 2; w = yw; } else { const yh = h * oran / hedef; y += (h - yh) * .5; h = yh; }
    const dalga = k.h.dalga ? (k.kirp[1] + k.h.dalga * k.kirp[3] - y) / h : 0;
    gl.viewport(0, cam.height - H, W, H);
    gl.bindTexture(gl.TEXTURE_2D, doku(k.img));
    gl.uniform4f(U.k, x, y, w, h); gl.uniform2f(U.o, W, H); gl.uniform2f(U.ton, ...k.ton); gl.uniform1f(U.t, t + k.kayma); gl.uniform1f(U.dalga, dalga);
    for (const a of ['sis', 'kar', 'isik', 'suzul']) gl.uniform1f(U[a], k.h[a] || 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    k.c.drawImage(cam, 0, 0, W, H, 0, 0, W, H);
    kutu.classList.add('hazir');
  }

  const gorunen = new Set();
  let son = 0, saat = 8, istek = 0;
  function dongu(simdi) {
    istek = 0;
    if (simdi - son >= 40) {
      if (!dur) saat += Math.min((simdi - son) / 1000, .1);
      son = simdi;
      const acik = document.querySelector('dialog[open]');
      for (const k of gorunen) if (!acik || acik.contains(k) || !k.classList.contains('hazir')) ciz(k, saat);
    }
    if (!dur) baslat();
  }
  const baslat = () => { if (!istek && !document.hidden) istek = requestAnimationFrame(dongu); };
  const gozcu = new IntersectionObserver(L => { L.forEach(g => g.isIntersecting ? gorunen.add(g.target) : gorunen.delete(g.target)); son = 0; baslat(); }, { rootMargin: '80px' });

  kutular.forEach((kutu, i) => {
    kutu.classList.add('bekliyor'); /* ham kare, çizim gelene dek görünmesin */
    const img = kutu.querySelector('img');
    const kur = () => {
      try {
        const tuval = document.createElement('canvas'); tuval.setAttribute('aria-hidden', 'true');
        const kirp = JSON.parse(kutu.dataset.kirp);
        kareler.set(kutu, { img, tuval, c: tuval.getContext('2d'), h: JSON.parse(kutu.dataset.hareket), kirp, ton: tonla(img, kirp), kayma: i * 11.3 });
        doku(img); kutu.append(tuval); gozcu.observe(kutu);
      } catch (h) { kareler.delete(kutu); kutu.classList.remove('bekliyor'); console.warn('Fotoğraf durağan kaldı:', h); }
    };
    img.complete && img.naturalWidth ? kur() : img.addEventListener('load', kur, { once: true });
  });
  const olcu = new ResizeObserver(() => { son = 0; baslat(); });
  kutular.forEach(k => olcu.observe(k));
  document.addEventListener('visibilitychange', baslat);
  gl.canvas.addEventListener('webglcontextlost', () => { dur = true; kutular.forEach(k => { k.classList.remove('hazir', 'bekliyor'); k.querySelector('canvas')?.remove(); }); });

  const dugme = document.getElementById('hareket');
  const yaz = () => { dugme.textContent = dur ? 'Hareketi başlat' : 'Hareketi durdur'; document.body.classList.toggle('dur', dur); };
  dugme.hidden = false; yaz();
  dugme.addEventListener('click', () => { dur = !dur; yaz(); son = 0; baslat(); });
}
}
