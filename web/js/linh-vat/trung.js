// Quả trứng: dáng, da, nét mặt. Linh vật ở mép màn và các chuyên gia trong văn phòng 3D dùng chung.
import { LatheGeometry, Vector2, Vector3, Color, ShaderMaterial, Mesh, TextureLoader } from "../../3d/three.js";

// Nửa đường viền của từng dáng, cao từ -1 tới 1. a: góc từ đỉnh xuống, trả về bán kính và chiều cao
const DANG = {
  trung: (a) => [0.8 * Math.sin(a) * (1 - 0.17 * Math.cos(a)), Math.cos(a)],
  tron: (a) => [0.92 * Math.sin(a), 0.92 * Math.cos(a) - 0.08],
  dau: (a) => [0.7 * Math.sign(Math.sin(a)) * Math.abs(Math.sin(a)) ** 0.72, Math.sign(Math.cos(a)) * Math.abs(Math.cos(a)) ** 0.8],
  giot: (a) => [0.86 * Math.sin(a) * (1 - 0.42 * Math.cos(a)) * 0.94, 1.12 * Math.cos(a) - 0.06],
};
const hinhDang = {};
const hinh = (dang) => (hinhDang[dang] ??= new LatheGeometry(Array.from({ length: 49 }, (_, i) => new Vector2(...DANG[dang](Math.PI * (1 - i / 48))).max(new Vector2(0, -9))), 64));

const DINH = `varying vec3 vP, vN, vV;
void main() { vP = position; vN = normalMatrix * normal; vec4 m = modelViewMatrix * vec4(position, 1.); vV = -m.xyz; gl_Position = projectionMatrix * m; }`;
const MAU = `precision highp float;
varying vec3 vP, vN, vV;
uniform vec3 uVo, uLong, uMuc, uMieng, uMay; uniform vec2 uNhin, uMo; uniform float uCuoi, uSang, uMa, uLuot, uKieu, uNen, uCoAnh; uniform sampler2D uAnh;
float net(float d) { float w = fwidth(d) * .75; return 1. - smoothstep(-w, w, d); }
float bau(vec2 p, vec2 r) { float k = length(p / r); return (k - 1.) * length(p) / max(k, 1e-3); }
float cung(vec2 p, float rong, float cong, float day) { // nét cong có hai đầu tròn
  float x = clamp(p.x, -rong, rong), t = 2. * cong * x / (rong * rong), y = p.y - cong * (x * x / (rong * rong) - .5);
  return length(vec2(p.x - x, y / sqrt(1. + t * t))) - day; }
void main() {
  vec3 n = normalize(vN), v = normalize(vV);
  vec2 f = vP.xy + vec2(0., .06); f.x *= 1. + .16 * f.x * f.x;
  float truoc = step(0., vP.z), mat = 0., dat = step(.5, uKieu) * step(uKieu, 1.5), kinh = step(1.5, uKieu);
  float d = bau(f, vec2(.61, .575));
  if (dat < .5) { // miệng vỏ lượn vào lòng
    mat = net(d) * truoc;
    n = normalize(n + truoc * exp(-pow(d / .045, 2.)) * .55 * sign(d) * vec3(f / max(length(f), .01), 0.));
  }
  vec3 r = reflect(-v, n);
  float khuech = smoothstep(-.55, 1., dot(n, normalize(vec3(-.45, .8, .65)))), nga = pow(1. - max(dot(n, v), 0.), 3.);
  // vỏ: sứ ấm, chỗ tối ngả hồng cam như ánh sáng đi qua vỏ trứng
  vec3 mau = uVo * mix(vec3(.50, .36, .33), vec3(1.06, 1.03, 1.), khuech) + uVo * vec3(1., .72, .5) * .16 * max(-n.y, 0.);
  mau = mix(mau + vec3(1., .93, .86) * nga * .22, mau * mix(vec3(1.), vec3(.70, .56, .48), smoothstep(.05, .8, nga)), uNen);
  // mặt: lòng đỏ nằm trong vỏ, hoặc màn kính tối
  vec3 trong_ = mix(uLong * mix(.66, 1.1, khuech) + uLong * uLong * .22 * smoothstep(.5, -.6, f.y), mix(vec3(.018, .016, .03), vec3(.07, .06, .1), khuech), kinh);
  if (uCoAnh > .5) trong_ = pow(texture2D(uAnh, vP.xy * vec2(.80, .84) + vec2(.5, .55)).rgb, vec3(2.2)) * mix(.8, 1.04, khuech);
  trong_ *= mix(1., .52, smoothstep(-.17, 0., d + .1 * (f.y * .9 - f.x * .5)));
  trong_ += uLong * uSang * (.3 + .55 * pow(.5 + .5 * cos(atan(f.y, f.x) - uLuot), 6.)) * smoothstep(-.42, -.02, d);
  mau = mix(mau, trong_, mat);
  // ánh cửa sổ in lên vỏ và lên mặt kính
  float hop = smoothstep(.80, .93, dot(r, normalize(vec3(-.42, .72, .62)))), hop2 = smoothstep(.93, .985, dot(r, normalize(vec3(.62, -.25, .7))));
  mau += (.62 * hop + .1 * hop2) * mix(mix(1., .3, dat), .3, mat) * vec3(1., .98, .95);
  float ve = mix(mat, truoc, dat) * (1. - uCoAnh);
  // má, mắt, miệng, mày
  vec2 q = f - uNhin * .12;
  vec2 k = (vec2(abs(q.x), q.y) - vec2(.40, -.12)) / vec2(.105, .075);
  mau = mix(mau, mix(uLong, vec3(1., .16, .13), .62), exp(-dot(k, k)) * uMa * .6 * ve);
  float ben = step(0., q.x), mo = mix(uMo.x, uMo.y, ben);
  vec2 e = vec2(abs(q.x) - .235, q.y - .07);
  float moRa = bau(e, vec2(.092, .142 * max(mo, .25))), nham = cung(e, .098, -.115 * uCuoi, .03), la = net(mix(nham, moRa, smoothstep(.12, .42, mo))) * ve;
  vec3 muc = mix(uMuc, uLong * 1.5 + .12, kinh);
  mau = mix(mau, muc, la);
  vec2 s = vec2(q.x - (ben * 2. - 1.) * .235, e.y);
  mau = mix(mau, vec3(1.), la * (1. - kinh) * smoothstep(.45, .7, mo) * max(net(length(s - vec2(-.029, .056)) - .033), .5 * net(length(s - vec2(.034, -.05)) - .016)));
  vec2 m = q - vec2(0., -.17);
  float khep = cung(m, uMieng.y, uMieng.x, .026), ho = bau(m + vec2(0., .02), vec2(uMieng.y, .1) * max(uMieng.z, .01));
  if (uMieng.x > .05) ho = max(ho, m.y - .03); // cười há thì môi trên thẳng
  mau = mix(mau, muc, net(mix(khep, ho, smoothstep(.15, .5, uMieng.z))) * ve);
  mau = mix(mau, vec3(.95, .25, .2), net(max(bau(m + vec2(0., .105), vec2(.07, .045)), ho + .014)) * smoothstep(.5, .8, uMieng.z) * ve * (1. - kinh));
  vec2 b = vec2(abs(q.x) - .235, q.y - .29 - uMay.z);
  mau = mix(mau, muc, net(cung(vec2(b.x, b.y - b.x * uMay.y), .07, -.022, .02)) * uMay.x * ve);
  mau /= 1. + max(max(mau.r, max(mau.g, mau.b)) - 1., 0.) * .6;
  gl_FragColor = vec4(pow(clamp(mau, 0., 1.), vec3(1. / 2.2)), 1.);
}`;

const KIEU = { long_do: 0, dat_nan: 1, man_kinh: 2 };
export const VO = "#fff1df";

export function taoTrung() {
  const u = { uVo: { value: new Color(VO) }, uLong: { value: new Color() }, uMuc: { value: new Color("#2b0f08") }, uNhin: { value: new Vector2() }, uMo: { value: new Vector2(1, 1) }, uCuoi: { value: 1 }, uMieng: { value: new Vector3() },
    uMay: { value: new Vector3() }, uSang: { value: 0 }, uMa: { value: 0 }, uLuot: { value: 0 }, uKieu: { value: 0 }, uNen: { value: 0 }, uAnh: { value: null }, uCoAnh: { value: 0 } };
  const than = new Mesh(hinh("trung"), new ShaderMaterial({ uniforms: u, vertexShader: DINH, fragmentShader: MAU }));
  return {
    than, u,
    // sang: trang đang ở tông sáng, viền trứng sẫm lại để tách khỏi nền. anh: địa chỉ ảnh riêng thay cho khuôn mặt, xong thì gọi `ve`
    mac({ dang = "trung", da = "long_do", long, sang = false, anh = "", ve }) {
      than.geometry = hinh(dang); u.uKieu.value = KIEU[da]; u.uLong.value.set(long); u.uVo.value.set(da === "dat_nan" ? long : VO); u.uNen.value = +sang;
      u.uCoAnh.value = 0;
      if (anh && da !== "dat_nan") new TextureLoader().load(anh, (t) => { u.uAnh.value?.dispose(); u.uAnh.value = t; u.uCoAnh.value = 1; ve?.(); });
    },
    // t: bộ số của một tâm trạng, chop: 0 mở mắt, 1 nhắm
    mat(t, chop = 0) { u.uMo.value.setScalar(t.mo * (1 - chop)); u.uCuoi.value = t.cuoi - chop * 1.2 * t.mo; u.uMieng.value.set(...t.mieng); u.uMay.value.set(...t.may); u.uSang.value = t.sang; u.uMa.value = t.ma; },
  };
}
