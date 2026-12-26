// Quyền của một ứng dụng: ba nấc và ai dùng được. Luật thật ở zero/quyen.py, chỗ này chỉ nói nó bằng lời thường.
import { h, nut, bao, baoLoi } from "./dom.js";
import { goi, lay, phien } from "./goi.js";
import { anh } from "./xung-ho.js";

const NAC = [["xem", "Chỉ xem"], ["hoi", "Hỏi trước"], ["lam", "Làm luôn"]];
const LOI = {
  xem: () => "Zero chỉ tra cứu. Tạo, sửa, gửi, xoá đều bị chặn.",
  hoi: () => `Tra cứu thì làm luôn. Tạo, sửa, gửi, xoá thì ${anh()} bấm Đồng ý mới làm.`,
  lam: () => "Zero làm luôn, không hỏi. Riêng xoá, trả tiền, chuyển tiền, hoàn tiền thì vẫn hỏi.",
};
const daBo = (k) => k.cong_cu.filter((c) => c.se === "chay" && k.muc === "hoi" && c.loai !== "xem");

// Một câu: nấc đang chọn làm được gì
export const noiNac = (k) => (k.muc ? LOI[k.muc]() : "Đang theo cài đặt cũ: Zero làm luôn, trừ những việc đang bật Hỏi trước ở dưới.");
export const tenNac = (k) => (k.muc ? NAC.find(([m]) => m === k.muc)[1] : "Cài đặt cũ");
export const huyNac = (k) => h("span", { class: "huy huy-nac" }, tenNac(k));
// Việc mà nấc này vốn hỏi nhưng đã được cho làm luôn, từng cái một, để thấy là việc nào và lấy lại được
export const boHoi = (k, hoiLai) => h("div", { class: "ud-bo-hoi" }, daBo(k).length > 0 && [h("p", {}, "Việc đã bỏ hỏi"), h("ul", { class: "ds-gan" }, daBo(k).map((c) => h("li", {}, h("div", { title: c.ten }, c.viec), nut("Hỏi lại", () => hoiLai(c), { kieu: "nut-chu", "aria-label": "Hỏi lại: " + c.viec }))))]);
// Vừa bấm "Luôn đồng ý việc này" ở một thẻ
export const baoLuon = (x) => bao(`Từ giờ Zero tự làm việc "${x.viec}" trong ${x.ung_dung}. Đổi lại ở Ứng dụng.`, { hoanTac: async () => { await goi("PATCH", `/ket-noi/${x.ma}/cong-cu/${encodeURIComponent(x.cong_cu)}`, { hoi_truoc: true }); } });
export const loiDaNoi = (k) => (k.muc === "hoi" ? `Đã nối ${k.ten}, đang ở nấc Hỏi trước: tạo, sửa, gửi thì Zero hỏi ${anh()} đã.` : `Đã nối ${k.ten}. Dùng được ngay trong Trò chuyện.`);

// Luật "phải đủ cả người lẫn chuyên gia" nói bằng tên thật của tiệm, đọc là hiểu ngay
function viDu({ nguoi, chuyen_gia }, co) {
  const chu = nguoi.find((x) => x.la_chu), duoc = nguoi.find((x) => !x.la_chu && co("nguoi", x.ma)), ai = (duoc || chu)?.ten || "Chủ", thoi = nguoi.find((x) => !x.la_chu && !co("nguoi", x.ma));
  const vao = chuyen_gia.find((x) => co("chuyen_gia", x.ma)), ngoai = chuyen_gia.find((x) => !co("chuyen_gia", x.ma));
  return [vao ? `${ai} nhờ ${vao.ten} thì được.` : `${ai} hỏi thẳng Zero thì được.`, ngoai && `${ai} nhờ ${ngoai.ten} thì không.`, thoi && `${thoi.ten} thì chưa dùng được, nhờ ai cũng vậy.`].filter(Boolean).join(" ");
}

const chon = (nhan, ten, ds, dang, doi) => h("div", { class: "chon-tong", role: "radiogroup", "aria-label": nhan }, ds.map(([ma, chu]) => h("label", {}, h("input", { type: "radio", name: ten, value: ma, checked: ma === dang, onchange: () => doi(ma) }), h("span", {}, chu))));

const cacAi = new Map(); // (bộ não) → người và chuyên gia, nhớ một phút: thẻ vẽ lại sau mỗi cú bấm thì danh sách có ngay, không chớp, con trỏ không rơi mất
const layAi = async () => { const b = phien.boNao; if (!cacAi.has(b)) { cacAi.set(b, await lay("/ket-noi/ai")); setTimeout(() => cacAi.delete(b), 60000); } return cacAi.get(b); };

// Đi bằng phím thì mũi tên đổi nấc và lưu luôn: nới rộng hơn thì nói ra và cho lấy lại, kể cả những việc đã bỏ hỏi ở nấc cũ
function baoNoi(k, moi, xong) {
  const thu = (m) => NAC.findIndex(([x]) => x === m), bo = daBo(k);
  if (k.muc && thu(moi) > thu(k.muc)) bao(`${k.ten} sang nấc ${NAC[thu(moi)][1]}.`, { hoanTac: async () => { await goi("PATCH", `/ket-noi/${k.ma}/quyen`, { muc: k.muc }); for (const c of bo) await goi("PATCH", `/ket-noi/${k.ma}/cong-cu/${encodeURIComponent(c.ten)}`, { hoi_truoc: false }); xong((await lay("/ket-noi")).find((x) => x.ma === k.ma)); } });
}

// xong(k): vẽ lại cả thẻ bằng dữ liệu máy chủ vừa trả
export function khoiQuyen(k, xong, hoiLai) {
  const o = h("div", { class: "ud-quyen" }), ten = "nac-" + k.ma;
  const gui = async (than, giu) => {
    try { xong(await goi("PATCH", `/ket-noi/${k.ma}/quyen`, than)); if (than.muc) baoNoi(k, than.muc, xong); } catch (e) { baoLoi(e); xong(k); }
    document.querySelector(giu)?.focus(); // thẻ vừa vẽ lại: người dùng phím vẫn đứng đúng chỗ
  };
  const cau = h("p", { class: "nho ud-cau" }, noiNac(k));
  const nac = h("div", { class: "ud-muc" }, h("span", { class: "gd-nhan" }, "Zero được làm gì"), chon("Zero được làm gì với " + k.ten, ten, NAC, k.muc, (m) => gui({ muc: m }, `[name="${ten}"][value="${m}"]`)), cau,
    !k.muc && h("ul", { class: "nho ud-ba-nac" }, NAC.map(([m, chu]) => h("li", {}, h("strong", {}, chu + ": "), LOI[m]()))), boHoi(k, hoiLai));
  const nguoi = h("div", { class: "ud-ai" });
  const ai = h("div", { class: "ud-muc" }, h("span", { class: "gd-nhan" }, "Ai dùng được"), chon("Ai dùng được " + k.ten, "ai-" + k.ma, [["0", "Mọi người"], ["1", `Chỉ ai ${anh()} chọn`]], k.chi_dinh ? "1" : "0", (m) => gui({ chi_dinh: m === "1" }, `[name="ai-${k.ma}"][value="${m}"]`)), nguoi);
  const veAi = (r) => {
    const co = (loai, ma) => k.ai.some(([l, m]) => l === loai && m === ma), id = (loai, ma) => `ai-${k.ma}-${loai}-${ma}`;
    const nut = (loai) => (x) => h("label", { class: "o-thu" }, h("input", { type: "checkbox", id: id(loai, x.ma), checked: Boolean(x.la_chu) || co(loai, x.ma), disabled: Boolean(x.la_chu), onchange: (e) => gui({ ai: [loai, x.ma], duoc: e.target.checked }, "#" + id(loai, x.ma)) }), h("span", {}, x.ten, x.la_chu ? " (Chủ)" : ""));
    const nhom = (chu, loai, ds) => ds.length > 0 && h("fieldset", { class: "ud-nhom" }, h("legend", { class: "nho" }, chu), ds.map(nut(loai)));
    nguoi.replaceChildren(...[nhom("Người", "nguoi", r.nguoi), nhom("Chuyên gia", "chuyen_gia", r.chuyen_gia),
      h("p", { class: "nho" }, viDu(r, co))].filter(Boolean));
  };
  // Bot khách đứng riêng: "Mọi người" không gồm bot, chỉ hiện khi đã có bot được chọn để tra ở ứng dụng này
  const oBot = h("div", { class: "ud-ai" }), veBot = (r) => { const ds = r.bot.filter((x) => x.ung_dung.includes(k.ma)); if (ds.length) oBot.replaceChildren(h("fieldset", { class: "ud-nhom" }, h("legend", { class: "nho" }, "Bot khách tra được"), ds.map((x) => h("label", { class: "o-thu" }, h("input", { type: "checkbox", id: `ai-${k.ma}-bot-${x.ma}`, checked: k.ai.some(([l, m]) => l === "bot" && m === x.ma), onchange: (e) => gui({ ai: ["bot", x.ma], duoc: e.target.checked }, `#ai-${k.ma}-bot-${x.ma}`) }), h("span", {}, x.ten))))); };
  const veHet = (r) => { if (k.chi_dinh) veAi(r); veBot(r); };
  ai.append(oBot);
  cacAi.has(phien.boNao) ? veHet(cacAi.get(phien.boNao)) : layAi().then(veHet, baoLoi);
  o.append(nac, ai);
  return o;
}

// Đầu trang Ứng dụng: người trong tiệm đang nhờ nối gì. noi(ten): mở hộp nối ứng dụng đó
export function khoiLoiNho(noi) {
  const o = h("div", { class: "ud-nho" });
  const ve = (ds) => o.replaceChildren(...ds.map((x) => {
    const dap = (dap_, chu) => async () => { try { ve(await goi("POST", `/ung-dung/nho/${x.nguoi}/${x.slug}`, { dap: dap_ })); bao(chu); } catch (e) { baoLoi(e); } };
    return h("section", { class: "the-hoi", "aria-label": `${x.ai} nhờ nối ${x.ten}` }, h("div", { class: "the-dau" }, h("strong", {}, x.da_noi ? `${x.ai} nhờ mở ${x.ten} cho mình` : `${x.ai} nhờ nối ${x.ten}`)),
      h("div", { class: "hang" }, x.da_noi ? nut("Đồng ý", dap("dong_y", `${x.ai} dùng được ${x.ten} rồi.`), { kieu: "nut-xac-nhan" }) : nut("Nối", () => noi(x.ten), { kieu: "nut-xac-nhan" }), nut("Không", dap("khong", `Đã trả lời ${x.ai} là không.`)), nut("Không, đừng hỏi lại", dap("chan", `${x.ai} không nhờ lại ${x.ten} được nữa.`), { kieu: "nut-chu" })));
  }));
  const nap = () => lay("/ung-dung/nho").then(ve, () => {});
  nap();
  return { el: o, nap };
}
