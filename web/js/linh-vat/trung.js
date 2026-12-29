// Nhân vật trong văn phòng 3D: hình phẳng dựng đứng, quay theo người xem. Cùng bản vẽ với mọi nơi khác nên không bao giờ khác mặt.
import { CanvasTexture, Mesh, MeshBasicMaterial, PlaneGeometry, SRGBColorSpace } from "../../3d/three.js";
import { trungPhang } from "./phang.js";

const CAO = 2.6, RONG = 2.08, NET = 395; // NET: số điểm ảnh chiều cao của tấm hình
const nho = new Map(); // cùng hình cùng nét mặt thì vẽ một lần

const goi_ = (d) => fetch(d).then((r) => r.blob()).then((b) => new Promise((ok) => { const f = new FileReader(); f.onload = () => ok(f.result); f.readAsDataURL(b); }));
async function tam_(ban, tam) {
  const { anh, ...con } = ban, khoa = JSON.stringify([con, anh, tam]);
  if (!nho.has(khoa)) nho.set(khoa, (async () => {
    const s = trungPhang({ ...con, anh, tam, co: NET }); s.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    await Promise.all([...s.querySelectorAll("image")].map(async (e) => e.setAttribute("href", await goi_(e.getAttribute("href"))))); // SVG đứng riêng không tự tải hình ngoài được
    const i = new Image(); i.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(new XMLSerializer().serializeToString(s)); await i.decode();
    const c = document.createElement("canvas"); c.height = NET; c.width = NET * RONG / CAO; c.getContext("2d").drawImage(i, 0, 0, c.width, c.height);
    return c;
  })());
  return nho.get(khoa);
}

export function taoTrung() {
  const da = new MeshBasicMaterial({ transparent: true, alphaTest: 0.02, toneMapped: false }), than = new Mesh(new PlaneGeometry(RONG, CAO).translate(0, CAO / 2 - 1, 0), da);
  let ban = {}, tam = "ranh", lan = 0, goi;
  const ve = async () => { const n = ++lan, c = await tam_(ban, tam).catch(() => null); if (n !== lan || !c) return; da.map?.dispose(); da.map = new CanvasTexture(c); da.map.colorSpace = SRGBColorSpace; da.needsUpdate = true; goi?.(); };
  return { than, mac({ ve: ve_, ...b }) { ban = b; goi = ve_; ve(); }, datTam(t) { if (t !== tam) { tam = t; ve(); } } };
}
