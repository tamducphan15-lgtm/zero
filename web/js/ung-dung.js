// Trang Ứng dụng: một ô dán, nối ngay, xem công cụ, chọn việc nào phải hỏi trước.
import { h, bieu, nut, congTac, oMatKhau, oNhap, khoiLoi, bieuMau, hoiXoa, bao, baoLoi, thuong } from "./dom.js";
import { goi, lay } from "./goi.js";
import { theTelegram } from "./telegram.js";

const TT = { tot: ["Đang chạy", "tot"], loi: ["Chưa nối được", "loi"], can_khoa: ["Cần khoá", "cho"] };

export async function trangUngDung(goc) {
  const ds = h("div", { class: "ds-the" }), loi = h("div");
  const o = h("textarea", { rows: "3", required: true, spellcheck: "false", autocapitalize: "off", placeholder: "https://mcp.vidu.com/mcp", class: "o-dan" });
  const nutNoi = h("button", { type: "submit", class: "nut nut-xac-nhan" }, "Nối");
  const f = h("form", { class: "the-kinh khoi", onsubmit: noi }, oNhap("Dán địa chỉ MCP, câu lệnh, hoặc đoạn JSON", o), loi,
    h("div", { class: "hang" }, nutNoi, h("span", { class: "nho", role: "status" })),
    h("details", { class: "nho" }, h("summary", {}, "Lấy những thứ này ở đâu?"),
      h("p", {}, "Mở trang của ứng dụng, tìm mục MCP, chép nguyên phần họ đưa rồi dán vào đây. Một trong ba dạng đều được:"),
      h("pre", { tabindex: "0" }, "https://mcp.vidu.com/mcp\n\nnpx -y ten-goi-mcp\n\n{\"mcpServers\": {\"ten\": {\"command\": \"npx\", \"args\": [\"-y\", \"ten-goi-mcp\"]}}}")));
  goc.append(h("p", { class: "dan" }, "Nối lịch, email, phần mềm bán hàng, bảng tính. Nối xong là dùng được ngay ở câu chat sau."), f, ds, theTelegram());
  o.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing && !o.value.trim().startsWith("{")) { e.preventDefault(); f.requestSubmit(); } });

  async function noi(e) {
    e.preventDefault();
    if (!o.value.trim()) return o.focus();
    const tt = f.querySelector("[role=status]");
    loi.replaceChildren(); nutNoi.disabled = o.disabled = true;
    tt.replaceChildren(h("span", { class: "xoay" }), "Đang nối và đọc danh sách việc làm được");
    try {
      const moi = [].concat(await goi("POST", "/ket-noi", { dan_vao: o.value.trim() }));
      o.value = "";
      ds.querySelector(".trong")?.remove();
      ds.prepend(...moi.map((k) => the(k, true)));
      const tot = moi.filter((k) => k.trang_thai === "tot");
      if (tot.length) bao(`Đã nối ${tot.map((k) => k.ten).join(", ")}. Dùng được ngay trong chat.`);
      ds.querySelector("input[type=password]")?.focus();
    } catch (x) { loi.replaceChildren(khoiLoi(x)); }
    nutNoi.disabled = o.disabled = false; tt.replaceChildren();
  }

  function the(k, vuaNoi) {
    const el = h("article", { class: "the-kinh ung-dung", "aria-label": k.ten });
    const ve = (moi) => { k = moi; el.classList.toggle("tat", !k.bat); el.replaceChildren(...than()); };
    const doi = async (than) => ve(await goi("PATCH", "/ket-noi/" + k.ma, than));
    const thu = async (e) => {
      const b = e.currentTarget; b.disabled = true; b.replaceChildren(h("span", { class: "xoay" }), "Đang thử");
      try { ve(await goi("POST", `/ket-noi/${k.ma}/thu`)); if (k.trang_thai === "tot") bao(`${k.ten} chạy tốt.`); } catch (x) { baoLoi(x); ve(k); }
    };
    function than() {
      const [chu, kieu] = k.bat ? TT[k.trang_thai] : ["Đang tắt", ""];
      return [
        h("div", { class: "ud-dau" }, h("div", { class: "ud-ten" }, h("h2", {}, k.ten), h("span", { class: "huy " + kieu }, chu)),
          congTac(k.bat, `Bật ${k.ten}`, (b) => doi({ bat: b }))),
        h("p", { class: "nho dia-chi" }, k.dia_chi || (k.dong_lenh && [].concat(k.dong_lenh).join(" "))),
        k.trang_thai === "loi" && k.bat && khoiLoi({ loi: k.loi || "Không nối được ứng dụng này.", cach_sua: k.cach_sua }),
        k.trang_thai === "can_khoa" && k.bat && khoa(),
        k.cong_cu?.length > 0 && congCu(),
        h("div", { class: "hang" }, k.bat && nut("Thử lại", thu, { bt: "thu_lai" }),
          nut("Gỡ", () => hoiXoa(`Gỡ ${k.ten}?`, "Zero không dùng được ứng dụng này nữa và quên khoá đã nhập. Dữ liệu bên trong ứng dụng không đổi.", "Gỡ", async () => {
            await goi("DELETE", "/ket-noi/" + k.ma); el.remove(); if (!ds.children.length) trong();
          }), { kieu: "nut-nguy" })),
      ].filter(Boolean);
    }
    const khoa = () => bieuMau([h("p", {}, k.loi || "Ứng dụng này cần khoá để vào. Lấy khoá ở phần cài đặt của ứng dụng rồi dán vào đây."), k.cach_sua && h("p", { class: "nho" }, k.cach_sua),
      k.can_khoa.map((t) => oNhap(t, oMatKhau({ name: t, autocomplete: "off", spellcheck: "false" })))], "Lưu khoá và nối",
    async (f) => { await doi({ bi_mat: Object.fromEntries(k.can_khoa.map((t) => [t, f.elements[t].value.trim()])) }); if (k.trang_thai === "tot") bao(`Đã nối ${k.ten}.`); });

    function congCu() {
      const hoi = () => k.cong_cu.filter((c) => c.hoi_truoc).length, dem = h("span"), demLai = () => { dem.textContent = `${k.cong_cu.length} việc làm được` + (hoi() ? `, ${hoi()} việc hỏi trước` : ""); };
      demLai();
      const ul = h("ul", { class: "ds-cong-cu" }, k.cong_cu.map((c) => h("li", { "data-tim": thuong(`${c.ten.replaceAll("_", " ")} ${c.mo_ta || ""}`) },
        h("div", { class: "cc-chu" }, h("strong", {}, c.ten.replaceAll("_", " ")), c.mo_ta && h("p", { class: "nho", title: c.mo_ta }, c.mo_ta)),
        congTac(c.hoi_truoc, `Hỏi trước khi chạy ${c.ten.replaceAll("_", " ")}`, async (b) => { await goi("PATCH", `/ket-noi/${k.ma}/cong-cu/${encodeURIComponent(c.ten)}`, { hoi_truoc: b }); c.hoi_truoc = b; demLai(); }))));
      const tim = k.cong_cu.length > 8 && h("input", { type: "search", placeholder: "Tìm việc", "aria-label": "Tìm việc trong " + k.ten, oninput: (e) => { const t = thuong(e.target.value.trim()); for (const li of ul.children) li.hidden = !li.dataset.tim.includes(t); } });
      return h("details", { class: "cong-cu", open: vuaNoi && k.cong_cu.length <= 8 }, h("summary", {}, bieu("mui_ten", 16), dem),
        h("div", { class: "cc-dau" }, tim, h("span", { class: "nho" }, "Hỏi trước khi chạy")), ul);
    }
    ve(k);
    return el;
  }
  const trong = () => ds.replaceChildren(h("p", { class: "trong" }, "Chưa có ứng dụng nào. Dán thử một địa chỉ vào ô trên."));

  try { const co = await lay("/ket-noi"); co.length ? ds.append(...co.map((k) => the(k))) : trong(); } catch (e) { ds.append(khoiLoi(e)); }
}
