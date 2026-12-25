// Vídeo: lotes de sprites em WebGL2, luz dinâmica, brilho (bloom) e reflexo no chão molhado.
const VS = `#version 300 es
layout(location=0) in vec2 p; layout(location=1) in vec2 uv; layout(location=2) in vec4 col; layout(location=3) in vec4 add; layout(location=4) in float rim;
uniform vec4 V; out vec2 u; out vec4 c; out vec4 a; out float r;
void main(){ u=uv; c=col; a=add; r=rim; gl_Position=vec4((p.x-V.x)*V.z-1.0, 1.0-(p.y-V.y)*V.w, 0.0, 1.0); }`;
// add.a = brilho próprio: 0 iluminado, 0..1 sem luz (fundo), 1..3 só as partes acesas (janelas)
const FS = `#version 300 es
precision highp float; in vec2 u; in vec4 c; in vec4 a; in float r; uniform sampler2D T; uniform vec2 px; uniform vec3 rimC;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ vec4 t=texture(T,u); float al=t.a*c.a; if(al<0.004) discard;
 vec3 k=t.rgb*c.rgb+a.rgb; float e=a.a;
 if(e>1.0){ float l=max(t.r,max(t.g,t.b)); float w=clamp((t.r-t.b)*2.2+0.15,0.0,1.0); e=smoothstep(0.62,0.92,l)*max(w,0.25)*(a.a-1.0); }
 vec3 rm=vec3(0.0); if(r>0.0){ float n=texture(T,u+vec2(-px.x,-px.y)*2.2).a; float n2=texture(T,u+vec2(px.x,-px.y)*2.2).a; rm=rimC*(clamp(t.a-n,0.0,1.0)+0.55*clamp(t.a-n2,0.0,1.0))*r; }
 float m=min(e,1.0); o0=vec4(k*(1.0-m)*al,al); o1=vec4((k*e+rm)*al,al); }`;
const FS1 = `#version 300 es
precision highp float; in vec2 u; in vec4 c; in vec4 a; in float r; uniform sampler2D T; out vec4 o;
void main(){ vec4 t=texture(T,u); float al=t.a*c.a; o=vec4((t.rgb*c.rgb+a.rgb)*al,al); }`;
const VQ = `#version 300 es
out vec2 u; void main(){ vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2)); u=p; gl_Position=vec4(p*2.0-1.0,0.0,1.0); }`;
// céu do entardecer: degradê e nuvens em faixas de cor chapada, como na pintura
const SKY = `#version 300 es
precision highp float; in vec2 u; uniform vec4 S; uniform float t; uniform float dark; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
float h(vec2 p){ p=fract(p*vec2(127.1,311.7)); p+=dot(p,p+34.5); return fract(p.x*p.y); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ float s=0.0,a=0.5; for(int i=0;i<5;i++){ s+=a*n(p); p=p*2.03+vec2(1.7,9.2); a*=0.5; } return s; }
vec3 g(float y){ vec3 a=vec3(.10,.07,.26),b=vec3(.29,.12,.40),c=vec3(.62,.15,.36),d=vec3(.95,.31,.27),e=vec3(1.0,.62,.27);
 return y>.72?mix(b,a,smoothstep(.72,1.1,y)):y>.46?mix(c,b,smoothstep(.46,.72,y)):y>.22?mix(d,c,smoothstep(.22,.46,y)):mix(e,d,smoothstep(.0,.22,y)); }
void main(){ vec2 w=S.xy+u*S.zw; vec2 q=floor(w/3.0)*3.0; float y=clamp(q.y/900.0,-0.2,1.6);
 vec3 k=g(y); vec2 sp=vec2(520.0,95.0); float d=length(q-sp); 
 k+=vec3(1.0,.45,.12)*exp(-d/210.0)*.75;
 float f=fb(vec2(q.x*.0021+t*.006,q.y*.0062-t*.0012)); float f2=fb(vec2(q.x*.0046-t*.004+7.0,q.y*.014));
 float cl=f*.72+f2*.34; float lit=smoothstep(.0,.75,1.0-y);
 vec3 dk=mix(vec3(.13,.07,.28),vec3(.46,.10,.30),lit), lt=mix(vec3(.42,.15,.42),vec3(1.0,.36,.30),lit);
 if(cl>.60) k=mix(k,dk,.82); else if(cl>.55) k=mix(k,lt,.62); else if(cl>.525) k=mix(k,lt,.28);
 if(d<74.0&&cl<.60){ float st=step(.0,sin(q.y*.34)+.25+(q.y-60.0)*.02); k=mix(vec3(1.0,.42,.2),vec3(1.0,.84,.36),st); }
 float sr=h(floor(w/5.0)); if(y>.8&&sr>.9965&&cl<.5) k+=vec3(.5+.5*sin(t*2.0+sr*9e3))*.5*smoothstep(.8,1.1,y);
 k*=dark; o0=vec4(0,0,0,1); o1=vec4(k,1); }`;
const LS = `#version 300 es
precision highp float; in vec2 u; in vec4 c; in vec4 a; in float r; out vec4 o;
void main(){ vec2 q=u*2.0-1.0; float d=length(q); float k=pow(clamp(1.0-d,0.0,1.0),1.7); if(a.a>0.5){ float w=abs(q.x)/mix(.12,1.0,u.y); k=smoothstep(1.0,.25,w)*smoothstep(1.0,.1,u.y)*smoothstep(0.0,.03,u.y); } o=vec4(c.rgb*c.a*k*0.5,0.0); }`;
const BR = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D T; uniform vec2 d; uniform float th; out vec4 o;
void main(){ if(th>0.0){ vec3 c=vec3(0); for(int i=0;i<4;i++){ c+=texture(T,u+d*(vec2(float(i&1),float(i>>1))-.5)).rgb; } c*=.25; float l=max(c.r,max(c.g,c.b)); o=vec4(c*smoothstep(th,th+.45,l),1); return; }
 vec3 c=texture(T,u).rgb*.227; c+=(texture(T,u+d*1.38).rgb+texture(T,u-d*1.38).rgb)*.316; c+=(texture(T,u+d*3.23).rgb+texture(T,u-d*3.23).rgb)*.07; o=vec4(c,1); }`;
const CP = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D A,E,L,B; uniform float t,line,wet,flash,ca,fade,vig,hurt; uniform vec4 W,dry; uniform vec3 flashC; uniform vec2 px; out vec4 o;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
vec3 S(vec2 v){ return texture(A,v).rgb*texture(L,v).rgb*2.0+texture(E,v).rgb; }
void main(){ vec2 v=u; vec3 c;
 if(ca>0.0){ vec2 q=(u-.5)*ca; c=vec3(S(v+q).r,S(v).g,S(v-q).b); } else c=S(v);
 float dy=line-u.y;
 if(wet>0.0&&dy>0.0&&dy<.34){ vec2 wp=W.xy+vec2(u.x,1.0-u.y)*W.zw; if(wp.y<202.0&&!(wp.x>dry.x&&wp.x<dry.y)&&!(wp.x>dry.z&&wp.x<dry.w)){ float pd=smoothstep(.36,.62,n(wp*vec2(.012,.05))*.65+n(wp*vec2(.031,.11))*.35);
  float rp=(n(vec2(wp.x*.05,wp.y*.35-t*1.3))-.5)*.012+(n(vec2(wp.x*.2,wp.y*.9+t*2.0))-.5)*.004; vec2 m=vec2(u.x+rp*(.35+dy*4.0),line+dy*1.25+rp*.6);
  vec3 rf=S(m)+texture(E,m+vec2(0,.02)).rgb*.35+texture(E,m+vec2(0,.05)).rgb*.2; float k=wet*(.16+.62*pd)*smoothstep(.34,.0,dy)*smoothstep(0.0,.006,dy); if(m.y<.995) c=mix(c,c*.35+rf*.8,k); } }
 c+=texture(B,u).rgb*1.05;
 vec2 q=u-.5; c*=1.0-vig*dot(q,q)*1.15; c*=1.16; c=c/(1.0+max(vec3(0.0),c-.72)*.62); c=clamp(c,0.0,1.0); c=mix(c,c*c*(3.0-2.0*c),.26);
 c+=vec3(.9,.05,.08)*hurt*smoothstep(.2,.75,length(q)); c=mix(c,flashC,flash); c+=(h(u*913.0+t)-.5)*.018; o=vec4(c*fade,1); }`;

export class GL {
  constructor(cv) {
    this.cv = cv;
    const g = this.g = cv.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' });
    if (!g) throw new Error('Este navegador não tem WebGL 2.');
    this.pS = this.prog(VS, FS); this.pU = this.prog(VS, FS1); this.pL = this.prog(VS, LS);
    this.pK = this.prog(VQ, SKY); this.pB = this.prog(VQ, BR); this.pC = this.prog(VQ, CP);
    this.N = 9000; this.F = 13; this.buf = new Float32Array(this.N * 4 * this.F); this.n = 0; this.calls = 0;
    const ix = new Uint16Array(this.N * 6);
    for (let i = 0, k = 0; i < this.N; i++) { const b = i * 4; ix[k++] = b; ix[k++] = b + 1; ix[k++] = b + 2; ix[k++] = b + 2; ix[k++] = b + 1; ix[k++] = b + 3; }
    this.vao = g.createVertexArray(); g.bindVertexArray(this.vao);
    this.vb = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, this.vb); g.bufferData(g.ARRAY_BUFFER, this.buf.byteLength, g.DYNAMIC_DRAW);
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, ix, g.STATIC_DRAW);
    let o = 0; [2, 2, 4, 4, 1].forEach((s, i) => { g.enableVertexAttribArray(i); g.vertexAttribPointer(i, s, g.FLOAT, false, this.F * 4, o * 4); o += s; });
    this.empty = g.createVertexArray();
    this.tex = {}; this.meta = {}; this.cur = null; this.mode = null; this.add = false;
    this.rimC = [1, .55, .3]; this.hf = !!g.getExtension('EXT_color_buffer_float') || !!g.getExtension('EXT_color_buffer_half_float');
    this.view = { x: 0, y: 0, w: 1280, h: 720 };
  }
  prog(v, f) {
    const g = this.g, p = g.createProgram();
    for (const [t, s] of [[g.VERTEX_SHADER, v], [g.FRAGMENT_SHADER, f]]) {
      const h = g.createShader(t); g.shaderSource(h, s); g.compileShader(h);
      if (!g.getShaderParameter(h, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(h) + s.slice(0, 300));
      g.attachShader(p, h);
    }
    g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p));
    const u = {}; const n = g.getProgramParameter(p, g.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) { const a = g.getActiveUniform(p, i); u[a.name] = g.getUniformLocation(p, a.name); }
    return { p, u };
  }
  texture(name, img, repeat) {
    const g = this.g, t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t);
    g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, img);
    g.generateMipmap(g.TEXTURE_2D);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.LINEAR);
    const w = repeat ? g.REPEAT : g.CLAMP_TO_EDGE;
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, w); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, w);
    g.texParameterf(g.TEXTURE_2D, g.TEXTURE_MAX_LOD, 2);
    this.tex[name] = { t, w: img.width, h: img.height };
  }
  target(w, h, n = 1, hdr = false) {
    const g = this.g, f = g.createFramebuffer(), t = []; g.bindFramebuffer(g.FRAMEBUFFER, f);
    for (let i = 0; i < n; i++) {
      const x = g.createTexture(); g.bindTexture(g.TEXTURE_2D, x);
      if (hdr && this.hf) g.texImage2D(g.TEXTURE_2D, 0, g.RGBA16F, w, h, 0, g.RGBA, g.HALF_FLOAT, null);
      else g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, w, h, 0, g.RGBA, g.UNSIGNED_BYTE, null);
      for (const [a, b] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, a, b);
      g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0 + i, g.TEXTURE_2D, x, 0); t.push(x);
    }
    g.drawBuffers([...Array(n).keys()].map(i => g.COLOR_ATTACHMENT0 + i));
    return { f, t, w, h };
  }
  resize(w, h) {
    const g = this.g; this.cv.width = w; this.cv.height = h; this.w = w; this.h = h;
    for (const k of ['fs', 'fl', 'b0', 'b1']) if (this[k]) { g.deleteFramebuffer(this[k].f); this[k].t.forEach(t => g.deleteTexture(t)); }
    this.fs = this.target(w, h, 2); this.fl = this.target(w >> 1, h >> 1, 1, true); this.b0 = this.target(w >> 2, h >> 2); this.b1 = this.target(w >> 2, h >> 2);
  }
  // ---------------------------------------------------------------- lotes
  flush() {
    if (!this.n) return; const g = this.g, P = this.mode;
    g.bindVertexArray(this.vao); g.bindBuffer(g.ARRAY_BUFFER, this.vb);
    g.bufferSubData(g.ARRAY_BUFFER, 0, this.buf, 0, this.n * 4 * this.F);
    if (this.cur) { g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, this.cur.t); if (P.u.px) g.uniform2f(P.u.px, 1 / this.cur.w, 1 / this.cur.h); }
    g.drawElements(g.TRIANGLES, this.n * 6, g.UNSIGNED_SHORT, 0); this.n = 0; this.calls++;
  }
  use(P, v) {
    this.flush(); this.mode = P; const g = this.g; g.useProgram(P.p); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); this.add = false;
    g.uniform4f(P.u.V, v.x, v.y, 2 / v.w, 2 / v.h); if (P.u.T) g.uniform1i(P.u.T, 0); if (P.u.rimC) g.uniform3fv(P.u.rimC, this.rimC);
  }
  blend(add) { if (add === this.add) return; this.flush(); this.add = add; const g = this.g; g.blendFunc(g.ONE, add ? g.ONE : g.ONE_MINUS_SRC_ALPHA); }
  bind(t) { if (t !== this.cur) { this.flush(); this.cur = t; } if (this.n >= this.N - 24) this.flush(); }
  // quatro cantos: x0,y0 (cima-esq) x1,y1 (baixo-esq) x2,y2 (cima-dir) x3,y3 (baixo-dir)
  quad(x0, y0, x1, y1, x2, y2, x3, y3, u0, v0, u1, v1, c, a, ad, e, rim) {
    const b = this.buf; let k = this.n * 4 * this.F; const r = c[0], g = c[1], l = c[2], A = ad[0], B = ad[1], C = ad[2];
    b[k] = x0; b[k + 1] = y0; b[k + 2] = u0; b[k + 3] = v0; b[k + 4] = r; b[k + 5] = g; b[k + 6] = l; b[k + 7] = a; b[k + 8] = A; b[k + 9] = B; b[k + 10] = C; b[k + 11] = e; b[k + 12] = rim; k += 13;
    b[k] = x1; b[k + 1] = y1; b[k + 2] = u0; b[k + 3] = v1; b[k + 4] = r; b[k + 5] = g; b[k + 6] = l; b[k + 7] = a; b[k + 8] = A; b[k + 9] = B; b[k + 10] = C; b[k + 11] = e; b[k + 12] = rim; k += 13;
    b[k] = x2; b[k + 1] = y2; b[k + 2] = u1; b[k + 3] = v0; b[k + 4] = r; b[k + 5] = g; b[k + 6] = l; b[k + 7] = a; b[k + 8] = A; b[k + 9] = B; b[k + 10] = C; b[k + 11] = e; b[k + 12] = rim; k += 13;
    b[k] = x3; b[k + 1] = y3; b[k + 2] = u1; b[k + 3] = v1; b[k + 4] = r; b[k + 5] = g; b[k + 6] = l; b[k + 7] = a; b[k + 8] = A; b[k + 9] = B; b[k + 10] = C; b[k + 11] = e; b[k + 12] = rim;
    this.n++;
  }
  // sprite do atlas. o: flip, sx, sy, rot, skew (inclina), bend (curva o alto: cabelo atrasado), breath, c, a, add, e, rim, blend
  sp(name, x, y, o = {}) {
    const m = this.meta[name]; if (!m) return; const T = this.tex[m[0]]; this.blend(!!o.blend); this.bind(T);
    const k = m[7], f = o.flip ? -1 : 1, sx = (o.sx ?? 1) * k * f, sy = (o.sy ?? 1) * k, c = o.c || WHITE, a = o.a ?? 1, ad = o.add || ZERO, e = o.e || 0, rim = o.rim || 0;
    const u0 = m[1] / T.w, u1 = (m[1] + m[3]) / T.w, cr = o.rot ? Math.cos(o.rot) : 1, sr = o.rot ? Math.sin(o.rot) : 0;
    const L = -m[5] * sx, R = (m[3] - m[5]) * sx, H = m[4], sk = (o.skew || 0) * f, bd = (o.bend || 0) * f, br = o.breath || 0, rows = sk || bd || br ? 7 : 1;
    let px0, py0, px1, py1, pv;
    for (let i = 0; i <= rows; i++) {
      const t = i / rows, q = 1 - t;                     // q = altura (1 no alto)
      const yy = (t * H - m[6]) * sy - br * q * q, off = sk * q * H * k + bd * q * q * H * k;
      const xl = L + off, xr = R + off, v = (m[2] + t * H) / T.h;
      const ax = x + xl * cr - yy * sr, ay = y + xl * sr + yy * cr, bx = x + xr * cr - yy * sr, by = y + xr * sr + yy * cr;
      if (i) this.quad(px0, py0, ax, ay, px1, py1, bx, by, u0, pv, u1, v, c, a, ad, e, rim);
      px0 = ax; py0 = ay; px1 = bx; py1 = by; pv = v;
    }
  }
  // textura que repete, em coordenadas do mundo
  tile(name, x, y, w, h, o = {}) {
    const T = this.tex[name], m = this.meta[name]; this.blend(false); this.bind(T);
    const ox = o.ox ?? x, oy = o.oy ?? y, c = o.c || WHITE;
    this.quad(x, y, x, y + h, x + w, y, x + w, y + h, (x - ox) / m[0], (y - oy) / m[1], (x + w - ox) / m[0], (y + h - oy) / m[1], c, o.a ?? 1, o.add || ZERO, o.e || 0, 0);
  }
  rect(x, y, w, h, c, a = 1, e = 0, add = false) {
    const m = this.meta.px, T = this.tex[m[0]]; this.blend(add); this.bind(T); const u = (m[1] + 4) / T.w, v = (m[2] + 4) / T.h;
    this.quad(x, y, x, y + h, x + w, y, x + w, y + h, u, v, u, v, c, a, ZERO, e, 0);
  }
  line(x0, y0, x1, y1, w, c, a = 1, e = 0, add = false) {
    const m = this.meta.px, T = this.tex[m[0]]; this.blend(add); this.bind(T); const u = (m[1] + 4) / T.w, v = (m[2] + 4) / T.h;
    const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = -dy / l * w / 2, ny = dx / l * w / 2;
    this.quad(x0 + nx, y0 + ny, x0 - nx, y0 - ny, x1 + nx, y1 + ny, x1 - nx, y1 - ny, u, v, u, v, c, a, ZERO, e, 0);
  }
  // --------------------------------------------------------------- quadro
  begin(v) { const g = this.g; this.view = v; this.calls = 0; g.bindFramebuffer(g.FRAMEBUFFER, this.fs.f); g.viewport(0, 0, this.w, this.h); g.disable(g.BLEND); g.clearColor(0, 0, 0, 1); g.clear(g.COLOR_BUFFER_BIT); }
  sky(x, y, w, h, t, dark) { const g = this.g; g.useProgram(this.pK.p); g.bindVertexArray(this.empty); g.disable(g.BLEND); g.uniform4f(this.pK.u.S, x, y, w, h); g.uniform1f(this.pK.u.t, t); g.uniform1f(this.pK.u.dark, dark); g.drawArrays(g.TRIANGLES, 0, 3); }
  scene(v) { this.use(this.pS, v); }
  lights(v, amb, list) {
    const g = this.g; this.flush(); g.bindFramebuffer(g.FRAMEBUFFER, this.fl.f); g.viewport(0, 0, this.fl.w, this.fl.h);
    g.clearColor(amb[0] * .5, amb[1] * .5, amb[2] * .5, 1); g.clear(g.COLOR_BUFFER_BIT); this.use(this.pL, v); this.blend(true); this.cur = null;
    for (const l of list) { if (l.x + l.r < v.x || l.x - l.r > v.x + v.w || l.y + l.r < v.y || l.y - l.r > v.y + v.h) continue;
      if (l.cone) this.quad(l.x - l.cone, l.y, l.x - l.cone, l.y + l.r, l.x + l.cone, l.y, l.x + l.cone, l.y + l.r, 0, 0, 1, 1, l.c, l.i, CONE, 1, 0);
      else this.quad(l.x - l.r, l.y - l.r, l.x - l.r, l.y + l.r, l.x + l.r, l.y - l.r, l.x + l.r, l.y + l.r, 0, 0, 1, 1, l.c, l.i, ZERO, 0, 0); }
    this.flush(); this.blend(false);
  }
  pass(P, tgt, fn) { const g = this.g; g.bindFramebuffer(g.FRAMEBUFFER, tgt ? tgt.f : null); g.viewport(0, 0, tgt ? tgt.w : this.w, tgt ? tgt.h : this.h); g.useProgram(P.p); g.bindVertexArray(this.empty); g.disable(g.BLEND); fn(g, P.u); g.drawArrays(g.TRIANGLES, 0, 3); }
  compose(o) {
    const T = (g, i, t) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, t); };
    this.pass(this.pB, this.b0, (g, u) => { T(g, 0, this.fs.t[1]); g.uniform1i(u.T, 0); g.uniform2f(u.d, 3 / this.w, 3 / this.h); g.uniform1f(u.th, .5); });
    for (let i = 0; i < 2; i++) {
      this.pass(this.pB, this.b1, (g, u) => { T(g, 0, this.b0.t[0]); g.uniform2f(u.d, (1 + i) / this.b0.w, 0); g.uniform1f(u.th, 0); });
      this.pass(this.pB, this.b0, (g, u) => { T(g, 0, this.b1.t[0]); g.uniform2f(u.d, 0, (1 + i) / this.b0.h); g.uniform1f(u.th, 0); });
    }
    const v = this.view;
    this.pass(this.pC, null, (g, u) => {
      T(g, 0, this.fs.t[0]); T(g, 1, this.fs.t[1]); T(g, 2, this.fl.t[0]); T(g, 3, this.b0.t[0]);
      g.uniform1i(u.A, 0); g.uniform1i(u.E, 1); g.uniform1i(u.L, 2); g.uniform1i(u.B, 3);
      g.uniform1f(u.t, o.t % 1000); g.uniform1f(u.line, 1 - (o.line - v.y) / v.h); g.uniform1f(u.wet, o.wet || 0); g.uniform1f(u.flash, o.flash || 0); g.uniform3fv(u.flashC, o.flashC || WHITE);
      g.uniform1f(u.ca, o.ca || 0); g.uniform1f(u.fade, o.fade ?? 1); g.uniform1f(u.vig, .6); g.uniform1f(u.hurt, o.hurt || 0); g.uniform4f(u.W, v.x, v.y, v.w, v.h); g.uniform2f(u.px, 1 / this.w, 1 / this.h); g.uniform4fv(u.dry, o.dry || [0, 0, 0, 0]);
    });
    this.cur = null;
  }
  over(v) { const g = this.g; g.bindFramebuffer(g.FRAMEBUFFER, null); g.viewport(0, 0, this.w, this.h); this.cur = null; this.use(this.pU, v); }
}
export const WHITE = [1, 1, 1], ZERO = [0, 0, 0], CONE = [0, 0, 0];
