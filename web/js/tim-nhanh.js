// Tìm nhanh bằng Ctrl K: mọi trang, từng mục trong Cài đặt, lệnh, cuộc trò chuyện, tệp, ở một ô.
import { h, bieu, thuong, lucNao } from "./dom.js";
import { lay, phien } from "./goi.js";
import { gop } from "./mang.js";
import { mucCaiDat } from "./cai-dat.js";

let dangMo = null;
export function timNhanh(trang, soan, { cuocMoi, doiTong, dangXuat, doiNao }) {
  if (dangMo) return dangMo.close();
  const di = (d) => () => { location.hash = d; };
  const viec = [
    { hinh: "them", ten: "Cuộc trò chuyện mới", lam: cuocMoi }, { hinh: "sang", ten: "Đổi tông sáng, tối", lam: doiTong },
    ...phien.toi.bo_nao.filter((b) => b.ma !== phien.boNao).map((b) => ({ hinh: "bo_nao", ten: "Sang bộ não " + b.ten, lam: () => doiNao(b.ma) })), { hinh: "ra", ten: "Đăng xuất", lam: dangXuat },
    ...gop.lenh.map((l) => ({ hinh: "chay", ten: l.ten, phu: "/" + l.ma, lam: () => { cuocCu(); soan.dien(`/${l.ma} `); } }))];
  const cuocCu = () => { if (!document.body.classList.contains("o-chat")) location.hash = "#/tro-chuyen"; };
  const cacTrang = trang.map((t) => ({ hinh: t.bt, ten: t.ten, phu: trang.find((m) => m.ma === t.trong)?.ten, lam: di("#/" + t.ma), tu: t.tu, ta: t.ta })), caiDat = mucCaiDat().map((c) => ({ ...c, hinh: "cai_dat", lam: di("#/" + c.den) }));
  // Khớp tên đứng trước, rồi tới từ hay gõ và câu giới thiệu của trang. Gõ mới một hai chữ thì chỉ xét tên cho khỏi nhiễu
  const khop = (ds, q) => {
    const co = (...chu) => q.split(/\s+/).every((t) => thuong(chu.filter(Boolean).join(" ")).includes(t)), ten = ds.filter((x) => co(x.ten, x.phu));
    return q.length < 3 ? ten : [...ten, ...ds.filter((x) => !ten.includes(x) && (co(x.ten, x.tu) || co(x.ten, x.ta)))];
  };

  const o = h("input", { type: "text", placeholder: "Tìm trang, cuộc trò chuyện, tệp, lệnh", "aria-label": "Tìm nhanh", role: "combobox", "aria-expanded": "true", "aria-controls": "tn-ds", autocomplete: "off", spellcheck: "false" });
  const khung = h("div", { class: "tn-ds", id: "tn-ds", role: "listbox" });
  const d = dangMo = h("dialog", { class: "tim-nhanh", "aria-label": "Tìm nhanh", onclose: () => { dangMo = null; d.remove(); }, onclick: (e) => { if (e.target === d) d.close(); } }, o, khung);
  let muc = [], i = 0, lan = 0, hen;
  const chon = (x) => { d.close(); x.lam(); };
  const danhDau = () => muc.forEach((b, j) => { b.setAttribute("aria-selected", String(i === j)); if (i === j) b.scrollIntoView({ block: "nearest" }); });
  function ve(nhom) {
    khung.replaceChildren(...nhom.filter(([, ds]) => ds.length).flatMap(([ten, ds]) => [h("h3", {}, ten), ...ds.map((x) => h("button", { type: "button", role: "option", tabindex: "-1", onclick: () => chon(x) }, bieu(x.hinh, 17), h("span", {}, x.ten), x.phu && h("small", {}, x.phu)))]));
    muc = [...khung.querySelectorAll("button")];
    if (!muc.length) khung.append(h("p", { class: "nho giua" }, "Không thấy gì khớp."));
    i = Math.min(i, Math.max(0, muc.length - 1)); danhDau();
  }
  async function tim() {
    const q = thuong(o.value.trim()), nay = ++lan, san = [["Trang", khop(cacTrang, q)], ["Trong Cài đặt", khop(caiDat, q)], ["Lệnh", khop(viec, q)]];
    i = 0; ve(q ? san : [["Trang", cacTrang.filter((t) => !t.phu)], ["Lệnh", viec]]);
    if (q.length < 2) return;
    const [cuoc, tep] = await Promise.all([lay("/hoi-thoai?tim=" + encodeURIComponent(q)).catch(() => []), lay("/tep/tim?trong=ten&q=" + encodeURIComponent(q)).then((r) => r.thay, () => [])]);
    if (nay !== lan) return;
    ve([...san, ["Cuộc trò chuyện", cuoc.slice(0, 8).map((c) => ({ hinh: "chat", ten: c.ten, phu: lucNao(c.luc), lam: di(`#/tro-chuyen/${c.ma}` + (c.tin ? "/" + c.tin : "")) }))],
      ["Tệp", tep.slice(0, 8).map((t) => ({ hinh: t.thu_muc ? "thu_muc" : "tep", ten: t.duong.split("/").pop(), phu: t.duong.split("/").slice(0, -1).join("/"), lam: di("#/tep/" + encodeURIComponent(t.duong)) }))]]);
  }
  o.addEventListener("input", () => { clearTimeout(hen); hen = setTimeout(tim, 90); });
  o.addEventListener("keydown", (e) => {
    if (e.isComposing) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { i = (i + (e.key === "ArrowDown" ? 1 : muc.length - 1)) % (muc.length || 1); danhDau(); } else if (e.key === "Enter") { clearTimeout(hen); muc[i]?.click(); } else return;
    e.preventDefault();
  });
  document.body.append(d); d.showModal(); tim(); o.focus();
}
