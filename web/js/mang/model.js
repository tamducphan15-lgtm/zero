// Trang Model: model chính, mức suy luận, thứ tự dự phòng, khoá, nút Thử.
import { h, nut, nutHinh, congTac, oMatKhau, oNhap, khoiLoi, bieuMau, hoiXoa, bao, baoLoi, baoLau } from "../dom.js";
import { goi, lay } from "../goi.js";
import { coNutModel } from "./model_cuoc.js";

const MUC = [["", "Để model tự chọn"], ["low", "Thấp"], ["medium", "Vừa"], ["high", "Cao"], ["xhigh", "Rất cao"], ["max", "Cao nhất"]];
const MO_TA = {
  claude: "Dùng gói Claude đang đăng nhập trong Claude Code trên máy này.",
  chatgpt: "Dùng gói ChatGPT đang đăng nhập trong Codex trên máy này.",
  claude_api: "Trả tiền theo lượng dùng, không dính tới hạn mức của gói Claude.",
  openrouter: "Một khoá dùng được Grok, Gemini và nhiều hãng khác, trả tiền theo lượng dùng.",
};
const LAY_KHOA = { claude_api: "Lấy ở platform.claude.com, mục API keys.", openrouter: "Lấy ở openrouter.ai, mục Keys." };
const chon = (ds, gia, doi, nhan) =>
  h("select", { "aria-label": nhan, onchange: (e) => doi(e.target.value) }, ds.map(([ma, ten]) => h("option", { value: ma, selected: ma === gia }, ten)));

function tinhTrang(m) {
  if (m.can_khoa && !m.co_khoa) return ["Cần khoá", "cho"];
  if (m.vi_sao) return ["Chưa dùng được", "loi"];
  if (m.nghi) return [m.nghi[0].toUpperCase() + m.nghi.slice(1), "cho"];
  if (m.do && !m.do.goi) return ["Không đủ sức", "loi"];
  return m.do ? ["Dùng được", "tot"] : ["Chưa thử", ""];
}

export const caiDat = [{ ten: "Model", thu: 10, chiChu: true, ve() {
  const goc = h("div", { class: "khoi model" }, h("p", { class: "nho" }, "Đang xem các model dùng được"));
  const nap = () => lay("/model").then(ve, (e) => goc.replaceChildren(khoiLoi(e, nap)));
  let d;

  // Đổi model chính phải thử trước nên có thể mất vài giây: khoá cả khối và nói đang làm gì.
  async function doi(duong, than, dang) {
    const tt = goc.querySelector("[role=status]");
    goc.inert = true;
    if (dang) tt.replaceChildren(h("span", { class: "xoay" }), dang);
    try { ve(await goi("PATCH", "/model" + duong, than)); } catch (e) { baoLoi(e); ve(d); }
    goc.inert = false;
  }

  // Một câu thường tốn gì, theo chính các câu gần đây: "khoảng 0,44 đô, 45 giây một câu"
  const tonCau = (ten) => { const x = d.moi_cau[ten]; return x ? ("khoảng " + [x.tien != null && (x.tien < 0.01 ? "dưới 0,01 đô" : x.tien.toLocaleString("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " đô"), x.giay != null && Math.round(x.giay) + " giây"].filter(Boolean).join(", ") + " một câu").replace("khoảng dưới", "dưới") : ""; };
  const tenKem = (c) => (c.ma ? [c.ten, c.nghia] : [`${c.ten} (${d.dang.biet ? d.dang.ten : "chưa rõ model nào, xem dưới câu trả lời đầu"})`, d.dang.nghia]).filter(Boolean).join(": ");
  function dangDung() {
    const muc = MUC.find(([m]) => m === d.muc)?.[1] || "", ton = tonCau(d.dang.ten);
    return h("div", { class: "md-dang" }, h("p", { class: "nho" }, d.dang.thay ? `${d.dang.thay} nên câu kế tiếp trả lời bằng` : "Câu kế tiếp trả lời bằng"), h("p", { class: "md-ten" }, d.dang.ten, " ", d.muc && h("span", {}, `suy luận ${muc.toLowerCase()}`)),
      h("p", {}, [d.dang.nghia && d.dang.nghia[0].toUpperCase() + d.dang.nghia.slice(1), ton && ton[0].toUpperCase() + ton.slice(1)].filter(Boolean).map((x) => x + ".").join(" ") || (d.dang.biet ? "Hỏi Zero vài câu là biết một câu tốn bao nhiêu." : "Chưa rõ là model nào. Hỏi Zero một câu, tên model hiện dưới câu trả lời.")));
  }

  function ve(moi) {
    d = moi;
    goc.replaceChildren(dangDung(),
      h("p", { class: "nho" }, "Thứ tự từ trên xuống là thứ tự Zero thử. Model đứng đầu hết lượt hay hỏng thì câu đang hỏi chuyển ngay sang model kế tiếp đang bật, và câu trả lời ghi rõ model nào đã trả lời."),
      h("ol", { class: "ds-model" }, d.may.map(dong)),
      h("p", { class: "nho", role: "status" }),
      h("div", { class: "ud-dau" }, h("div", {}, h("strong", {}, "Nút chọn model cạnh nút Gửi"), h("p", { class: "nho" }, "Để đổi model cho riêng một cuộc. Không cần thì tắt cho gọn, Zero vẫn dùng model chính ở trên.")),
        congTac(coNutModel(), "Nút chọn model cạnh nút Gửi", (hien) => window.giaoDien.doi({ nut_model: hien ? "hien" : "an" }))),
      oNhap("Mức suy luận", chon(MUC, d.muc, (muc) => doi("", { muc })), "Càng cao càng kỹ, nhưng chậm hơn và tốn lượt hơn."),
      h("div", { class: "ud-dau" }, h("div", {}, h("strong", {}, "Việc dài và việc theo lịch cũng tự chuyển"), h("p", { class: "nho" }, "Tắt thì Zero đợi model chính có lại, và hỏi trước khi chuyển.")),
        congTac(d.nang, "Việc dài và việc theo lịch cũng tự chuyển", (nang) => goi("PATCH", "/model", { nang }))));
  }

  function dong(m, i) {
    const [chu, kieu] = tinhTrang(m), canKhoa = m.can_khoa && !m.co_khoa, tat = i > 0 && !m.bat && !canKhoa;
    const dich = (cach) => {
      const t = d.may.map((x) => x.may);
      [t[i], t[i + cach]] = [t[i + cach], t[i]];
      doi("", { thu_tu: t }, i && i + cach ? "" : "Đang thử model chính mới");
    };
    const thu = async (e) => {
      const b = e.currentTarget; b.disabled = true; b.replaceChildren(h("span", { class: "xoay" }), "Đang thử");
      try {
        const k = await goi("POST", `/model/${m.may}/thu`);
        if (k.goi && k.json) bao(`${m.ten} làm được việc của Zero. Thử mất ${baoLau(k.ms)}.`);
        else baoLoi({ loi: k.goi ? `${m.ten} trả lời được khi trò chuyện nhưng không chấm bài và gộp quy định được.` : `Model này của ${m.ten} không gọi được công cụ của Zero nên không được giao việc.`, cach_sua: k.loi || "Chọn model khác rồi thử lại." });
      } catch (x) { baoLoi(x); }
      nap();
    };
    const doiModel = (model) => doi("/" + m.may, { model }, i ? "" : "Đang thử model mới");
    return h("li", { class: tat ? "tat" : "", "aria-label": m.ten },
      h("div", { class: "ud-dau" },
        h("div", { class: "ud-ten" }, h("h3", {}, `${i + 1}. ${m.ten}`), h("span", { class: "huy" + (i ? "" : " chinh") }, i ? (tat || canKhoa ? "Không dùng" : "Dự phòng") : "Model chính"), h("span", { class: "huy " + kieu }, chu)),
        h("div", { class: "hang thu-tu" },
          nutHinh("len", `Đưa ${m.ten} lên`, () => dich(-1), { disabled: i === 0 }), nutHinh("xuong", `Đưa ${m.ten} xuống`, () => dich(1), { disabled: i === d.may.length - 1 }),
          i > 0 && !canKhoa && congTac(m.bat, `Dùng ${m.ten} làm dự phòng`, (bat) => doi("/" + m.may, { bat })))),
      h("p", { class: "nho" }, m.vi_sao && !canKhoa ? m.vi_sao : MO_TA[m.may]),
      canKhoa ? nhapKhoa(m) : h("div", { class: "hang chon-model" },
        m.may === "openrouter" ? timModel(m, doiModel) : chon(m.chon.some((c) => c.ma === m.model) ? m.chon.map((c) => [c.ma, i && !c.ma ? c.ten : tenKem(c)]) : [[m.model, m.model], ...m.chon.map((c) => [c.ma, tenKem(c)])], m.model, doiModel, "Model của " + m.ten),
        !m.vi_sao && nut("Thử", thu),
        m.can_khoa && nut("Bỏ khoá", () => hoiXoa(`Bỏ khoá ${m.ten}?`, "Zero quên khoá này và không dùng model đó nữa.", "Bỏ khoá", () => doi("/" + m.may, { khoa_moi: "" })), { kieu: "nut-nguy" })));
  }

  const nhapKhoa = (m) => h("details", {}, h("summary", { class: "nut" }, "Nhập khoá"),
    bieuMau([oNhap("Khoá " + m.ten, oMatKhau({ name: "khoa", autocomplete: "off", spellcheck: "false" }), LAY_KHOA[m.may] + " Khoá được mã hoá và chỉ nằm trên máy này.")], "Lưu khoá",
      async (f) => { ve(await goi("PATCH", "/model/" + m.may, { khoa_moi: f.elements.khoa.value })); bao(`Đã lưu khoá ${m.ten}. Bấm Thử để biết chắc nó chạy.`); }));

  function timModel(m, doiModel) {
    const kq = h("ul", { class: "ds-tim", hidden: true });
    let hen, luot = 0;
    const tim = async () => {
      const lan = ++luot;
      let ds;
      try { ds = await lay("/model/openrouter/ds?tim=" + encodeURIComponent(o.value.trim())); } catch (e) { kq.replaceChildren(h("li", {}, khoiLoi(e, tim))); kq.hidden = false; return; }
      if (lan !== luot) return;
      kq.replaceChildren(...(ds.length ? ds.map((c) => h("li", {}, h("button", { type: "button", onclick: () => doiModel(c.ma) }, h("span", {}, c.ten), h("small", {}, `${c.ma} · vào ${c.vao} $, ra ${c.ra} $ mỗi triệu token`)))) : [h("li", { class: "nho" }, "Không có model nào khớp.")]));
      kq.hidden = false;
    };
    const o = h("input", { type: "search", placeholder: m.model || "Tìm model, ví dụ grok", "aria-label": "Tìm model của OpenRouter", autocomplete: "off", onfocus: tim, oninput: () => { clearTimeout(hen); hen = setTimeout(tim, 200); },
      onkeydown: (e) => { if (e.key === "Escape") kq.hidden = true; } });
    return h("div", { class: "tim-model" }, m.model && h("p", {}, "Đang chọn ", h("strong", {}, m.model)), o, kq);
  }

  nap();
  return goc;
} }];

// Dưới mỗi câu trả lời: model nào đã viết. Cả trang cùng vẽ một lúc nên gom lại hỏi một lần.
let doi = new Map(), hen;
const daBiet = new Map();
export function nutTin(tin) {
  if (tin.vai !== "zero" || tin.trang_thai === "dang") return null;
  const o = h("span", { class: "tin-model", title: "Model đã viết câu này" }, daBiet.get(tin.ma) || "");
  if (!daBiet.has(tin.ma)) { doi.set(tin.ma, [...(doi.get(tin.ma) || []), o]); clearTimeout(hen); hen = setTimeout(hoiTen, 60); }
  return o;
}
async function hoiTen() {
  const cho = doi; doi = new Map();
  for (let ds = [...cho.keys()]; ds.length; ds = ds.slice(80)) try {
    const ten = await lay("/model/tin?ma=" + ds.slice(0, 80).map(encodeURIComponent).join(","));
    for (const ma of ds.slice(0, 80)) { daBiet.set(ma, ten[ma] || ""); cho.get(ma).forEach((o) => { o.textContent = ten[ma] || ""; }); }
  } catch { return; } // thiếu tên model thì câu trả lời vẫn đọc được
}
