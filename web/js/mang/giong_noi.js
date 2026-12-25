// Giọng nói: nói để gõ, gọi thoại, đọc to một câu trả lời, và khối Giọng nói ở trang Cài đặt.
// Nghe có hai cách. Trình duyệt nghe: tiếng nói gửi tới hãng làm trình duyệt. Nghe trên máy: tiếng đi qua ổ cắm tới Zero trên chính máy này, không ra ngoài.
import { h, bieu, nut, nutHinh, hop, bao, baoLoi, khoiLoi, oNhap, thuong } from "../dom.js";
import { goi, lay, phien, LoiGoi } from "../goi.js";
import { anh } from "../xung-ho.js";

const Nghe = window.SpeechRecognition || window.webkitSpeechRecognition;
const HANG = /Edg\//.test(navigator.userAgent) ? "Microsoft" : /^((?!chrome|android).)*safari/i.test(navigator.userAgent) ? "Apple" : "Google";
const nho = (k, v) => (v === undefined ? localStorage.getItem("zero.tieng." + k) || "" : localStorage.setItem("zero.tieng." + k, v)); // mic, loa là của từng máy nên nằm ở trình duyệt
let cd = null, dangMo = null; // cd: cài đặt giọng nói; dangMo: cuộc nói đang mở, mỗi lúc một cuộc
const napCd = async () => (cd = await lay("/giong"));
const doiCd = async (moi) => (cd = await goi("PATCH", "/giong", { moi }));

// ---------- mic ----------
const LOI_MIC = {
  NotAllowedError: ["Trình duyệt đang chặn mic.", "Bấm biểu tượng bên trái địa chỉ trang, cho phép Micrô, rồi bấm lại nút này."],
  NotFoundError: ["Không thấy mic nào.", "Cắm tai nghe có mic hoặc mic rời rồi bấm lại."],
  NotReadableError: ["Mic đang bị chương trình khác giữ.", "Tắt chương trình đang dùng mic rồi bấm lại."],
};
async function moMic() {
  if (!navigator.mediaDevices?.getUserMedia) throw new LoiGoi("Trình duyệt không cho trang này dùng mic.", "Mở Zero bằng địa chỉ localhost, hoặc địa chỉ có https.");
  const xin = (ma) => navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, ...(ma && { deviceId: { exact: ma } }) } });
  try {
    return await xin(nho("mic")).catch((e) => { if (e.name !== "OverconstrainedError") throw e; nho("mic", ""); return xin(""); }); // mic đã chọn không còn cắm
  } catch (e) { throw new LoiGoi(...(LOI_MIC[e.name] || [`Không mở được mic (${e.name}).`, "Bấm lại, hoặc chọn mic khác ở Cài đặt."])); }
}

// Không lấy được tiếng đọc: nói rõ, và mời tải giọng trên máy nếu chưa có.
const baoCam = (loi) => bao(`${loi} Câu trả lời vẫn ở trên màn hình.`, { loi: true, lau: 9000, nutThem: cd && !cd.goi.doc.co && [`Tải giọng trên máy, ${cd.goi.doc.mb} MB`, async () => {
  const dong = bao(`Đang tải giọng trên máy, ${cd.goi.doc.mb} MB.`, { lau: 600000 });
  try { await taiBo("doc", () => {}); bao("Đã có giọng trên máy. Microsoft không trả lời thì giọng này đọc thay."); } catch (e) { baoLoi(e); }
  dong();
}] });

// ---------- nghe ----------
// ra: {noi(), tam(chu), cau(chu), loi(e)}. Trả về hàm thôi nghe.
function ngheTrinhDuyet(ray, ra) {
  let con = true, r, dangNoi = false;
  const mo = () => {
    r = new Nghe();
    Object.assign(r, { lang: "vi-VN", interimResults: true, continuous: true });
    r.onresult = (e) => {
      let tam = "";
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const chu = e.results[i][0].transcript.trim();
        if (e.results[i].isFinal) { dangNoi = false; if (chu) ra.cau(chu); } else tam += " " + chu;
      }
      if (!tam.trim()) return;
      if (!dangNoi) { dangNoi = true; ra.noi(); }
      ra.tam(tam.trim());
    };
    r.onerror = (e) => {
      if (e.error === "no-speech" || e.error === "aborted") return;
      con = false;
      ra.loi(new LoiGoi(e.error === "network" ? `Không tới được máy nghe của ${HANG}.` : e.error === "not-allowed" ? LOI_MIC.NotAllowedError[0] : "Trình duyệt này không nghe được tiếng nói.", "Thử lại, hoặc chọn nghe trên máy này ở Cài đặt, mục Giọng nói."));
    };
    r.onend = () => { if (con) setTimeout(() => con && mo(), 120); }; // trình duyệt tự ngắt sau một lúc im
    try { r.start(ray); } catch { r.start(); } // trình duyệt cũ không nhận mic đã chọn
  };
  mo();
  return () => { con = false; r.abort(); };
}

// Ổ cắm tới Zero: gửi tiếng, nhận chữ nghe được và tiếng đọc.
function moO(ra) {
  const o = new WebSocket(`${location.protocol.replace("http", "ws")}//${location.host}/api/giong/noi?bo_nao=${encodeURIComponent(phien.boNao)}`);
  let cho = null, dong = false;
  o.binaryType = "arraybuffer";
  o.onmessage = ({ data }) => {
    if (typeof data !== "string") { const c = cho; cho = null; return ra.doc(c, data); }
    const m = JSON.parse(data);
    if (m.kieu === "doc") cho = m;
    else if (m.kieu === "loi") ra.loi(new LoiGoi(m.loi, m.cach_sua));
    else ra[m.kieu]?.(m.kieu === "het" || m.kieu === "viec" ? m.tin : m.chu);
  };
  o.onclose = () => { if (!dong) ra.loi(new LoiGoi("Mất nối với Zero.", "Kiểm tra Zero còn đang mở rồi bấm lại.")); };
  const san = new Promise((duoc) => { o.onopen = duoc; });
  return { san, gui: (x) => o.readyState === 1 && o.send(x instanceof ArrayBuffer ? x : JSON.stringify(x)), dong() { dong = true; o.close(); } };
}

async function ngheTrenMay(luong, o) {
  const ctx = new AudioContext();
  await ctx.audioWorklet.addModule("/web/js/tieng-mic.js");
  await o.san;
  const nut_ = new AudioWorkletNode(ctx, "tieng-mic", { numberOfOutputs: 0, channelCount: 1, channelCountMode: "explicit" });
  nut_.port.onmessage = ({ data }) => o.gui(data);
  ctx.createMediaStreamSource(luong).connect(nut_);
  return () => ctx.close();
}

// ---------- chọn cách nghe, lần đầu bấm mic ----------
const LOI_CACH = {
  trinh_duyet: ["Trình duyệt nghe", `Dùng được ngay. Tiếng nói gửi tới ${HANG} để ra chữ.`],
  may: ["Nghe trên máy này", "Tải 60 MB một lần. Tiếng nói không rời máy, nghe tiếng Việt đúng hơn."],
};
async function taiBo(ma, noi) {
  await goi("POST", `/giong/tai/${ma}`);
  for (;;) {
    const g = (await napCd()).goi[ma];
    if (g.co) return;
    if (!g.dang_tai) throw new LoiGoi(g.loi || "Chưa tải được.", "Kiểm tra mạng rồi thử lại.");
    noi(g.phan < 99 ? `Đang tải ${g.phan}% của ${g.mb} MB` : "Đang mở gói vừa tải");
    await new Promise((r) => setTimeout(r, 500));
  }
}
function hoiCach() {
  return new Promise((xong) => {
    const tt = h("p", { class: "nho", role: "status" });
    const chon = (ma) => async () => {
      d.querySelectorAll(".hop-than button").forEach((b) => { b.disabled = true; });
      try {
        if (ma === "may") await taiBo("nghe", (chu) => tt.replaceChildren(h("span", { class: "xoay" }), " ", chu));
        await doiCd({ nghe: ma });
        xong(true); d.close();
      } catch (e) { tt.replaceChildren(khoiLoi(e)); d.querySelectorAll(".hop-than button").forEach((b) => { b.disabled = false; }); }
    };
    const o = (ma, bt) => h("button", { type: "button", class: "cach-nghe", onclick: chon(ma) }, bieu(bt, 20), h("span", {}, h("strong", {}, LOI_CACH[ma][0]), h("span", { class: "nho" }, LOI_CACH[ma][1])));
    const d = hop("Zero nghe bằng cách nào?", h("div", { class: "khoi" }, Nghe && o("trinh_duyet", "mic"), o("may", "xuong")), tt,
      h("p", { class: "nho" }, "Khi đọc trả lời, Zero dùng giọng của Microsoft: chữ của câu trả lời được gửi tới đó. Đổi cả hai lúc nào cũng được ở Cài đặt, mục Giọng nói."));
    d.addEventListener("close", () => xong(false));
  });
}
async function sanSang() {
  await napCd();
  if (cd.dat.nghe === "trinh_duyet" && Nghe || cd.dat.nghe === "may" && cd.goi.nghe.co) return true;
  return hoiCach();
}

// ---------- thanh hiện trên ô soạn khi đang nghe ----------
function thanh(soan, nhanXong, xong) {
  const tt = h("strong", { role: "status" }), chu = h("span", { class: "thoai-chu" }), nutMic = nutHinh("mic", "Tắt mic", null);
  const el = h("div", { class: "thoai" }, h("i", { class: "thoai-cham", "aria-hidden": "true" }), h("div", { class: "thoai-than" }, tt, chu), nutMic, nut(nhanXong, xong, { kieu: "nut-nguy" }));
  soan.el.prepend(el);
  return { el, nutMic, chu: (c) => { chu.textContent = c; }, noi(ma, c) { el.dataset.tt = ma; if (tt.textContent !== c) tt.textContent = c; } };
}

// Mở mic và bắt đầu nghe theo cách đã chọn. Trả về {luong, dong()}.
async function batDau(o, ra) {
  const luong = await moMic();
  try {
    const thoi = cd.dat.nghe === "may" ? await ngheTrenMay(luong, o) : ngheTrinhDuyet(luong.getAudioTracks()[0], ra);
    return { luong, dong() { thoi(); luong.getTracks().forEach((t) => t.stop()); } };
  } catch (e) { luong.getTracks().forEach((t) => t.stop()); throw e; }
}

// ---------- nói để gõ ----------
async function noiDeGo(soan, nutBam) {
  if (dangMo) return dangMo.dong();
  if (!(await sanSang())) return;
  let goc = soan.o.value.trim(), vua = soan.o.value, may, o;
  const viet = (them, chot) => {
    if (soan.o.value !== vua) { // người vừa gõ tay, hay vừa gửi
      if (!soan.o.value && vua) return dangMo.dong();
      goc = soan.o.value.trim();
    }
    if (them && (!goc || /[.!?\n]$/.test(goc))) them = them[0].toUpperCase() + them.slice(1);
    const ca = [goc, them].filter(Boolean).join(" ");
    soan.dien(ca); vua = soan.o.value;
    if (chot) goc = ca;
  };
  const t = thanh(soan, "Xong", () => dangMo?.dong());
  const ra = { noi() {}, tam: (c) => viet(c), cau: (c) => viet(c, true), loi(e) { baoLoi(e); dangMo?.dong(); } };
  t.nutMic.remove();
  nutBam.setAttribute("aria-pressed", "true");
  dangMo = { dong() { dangMo = null; may?.dong(); o?.dong(); t.el.remove(); nutBam.setAttribute("aria-pressed", "false"); } };
  const phienNay = dangMo;
  t.noi("cho", "Đang mở mic");
  try {
    if (cd.dat.nghe === "may") o = moO(ra);
    may = await batDau(o, ra);
    if (dangMo !== phienNay) return may.dong();
    t.noi("nghe", "Đang nghe, chữ hiện ở ô dưới");
  } catch (e) { baoLoi(e); phienNay.dong(); }
}

// ---------- loa: các câu nối nhau, ngắt được ngay ----------
async function moLoa() {
  const ctx = new AudioContext(), to = ctx.createGain(), hang = [];
  to.connect(ctx.destination);
  if (nho("loa")) await ctx.setSinkId?.(nho("loa")).catch(() => nho("loa", ""));
  await ctx.resume();
  let dang = null, lan = 0, cho = Promise.resolve();
  const tiep = () => {
    dang = hang.shift() || null;
    if (!dang) return loa.hetCau?.();
    dang.nguon = Object.assign(ctx.createBufferSource(), { buffer: dang.tieng, onended: tiep });
    dang.nguon.connect(to); dang.nguon.start();
    loa.vuaNoi = [...loa.vuaNoi, dang.chu].slice(-3);
    loa.dauCau?.();
  };
  const loa = {
    vuaNoi: [],
    get dangNoi() { return !!dang; },
    phat(chu, mp3) {
      const l = lan;
      cho = cho.then(async () => {
        const tieng = await ctx.decodeAudioData(mp3).catch(() => null);
        if (l !== lan || !tieng) return;
        hang.push({ chu, tieng });
        if (!dang) tiep();
      });
      return cho;
    },
    nho: (co) => to.gain.setTargetAtTime(co ? 0.2 : 1, ctx.currentTime, 0.03),
    xong: () => cho,
    im() { lan++; hang.length = 0; if (dang) { dang.nguon.onended = null; dang.nguon.stop(); dang = null; } this.nho(false); },
    dong: () => ctx.close(),
  };
  return loa;
}

// ---------- gọi thoại ----------
const tu = (chu) => thuong(chu).match(/[\p{L}\d]+/gu) || [];
const conDau = (chu) => (chu.normalize("NFC").toLowerCase().match(/[\p{L}\d]+/gu) || []).join(" "); // còn dấu, vì "đúng rồi" không phải là "dừng rồi"
const BAO_DUNG = /^(dừng|ngừng|thôi|khoan|im)( \S+){0,2}$/, CUP = /^(cúp máy|tắt máy|kết thúc cuộc gọi|tạm biệt)( |$)/;
export async function goiThoai(soan, nutBam) {
  if (dangMo) return dangMo.dong();
  if (!(await sanSang())) return;
  let may, o, loa, tatMic = false, khoaMan;
  let dangLam = null, choDoc = []; // dangLam: {tin, chu, daNoi, viec} câu đang được trả lời hay đang đọc; choDoc: các câu xếp sau nó
  const t = thanh(soan, "Kết thúc", () => dangMo?.dong());
  const veTt = () => t.noi(...(loa?.dangNoi ? ["noi", "Zero đang nói"] : dangLam ? ["nghi", dangLam.viec ? "Zero đang làm" : "Zero đang nghĩ"] : tatMic ? ["cho", "Mic đang tắt"] : ["nghe", "Đang nghe"]));
  // Tiếng Zero lọt từ loa vào mic nghe ra đúng những chữ Zero vừa nói. Một tiếng "ừ", "vâng" cũng không phải là chen ngang.
  const laVong = (chu) => { const ds = tu(chu), da = new Set(tu(loa.vuaNoi.join(" "))); return !BAO_DUNG.test(conDau(chu)) && (ds.length < 2 || ds.filter((c) => da.has(c)).length >= ds.length * 0.7); };
  const doc = (l) => { dangLam = l; o.gui({ viec: "doc", tin: l.tin }); veTt(); };

  function chenNgang() {
    loa.im();
    if (dangLam?.viec) return; // việc thật đang chạy: thôi nói, vẫn làm
    o.gui({ viec: "thoi" });
  }
  async function noi(chu) {
    const ds = conDau(chu), cu = dangLam;
    if (CUP.test(ds)) return dangMo.dong();
    if (loa.dangNoi || cu && !cu.viec) chenNgang();
    const dung = BAO_DUNG.test(ds);
    if (cu && (!cu.viec || dung)) {
      dangLam = null;
      if (dung) { o.gui({ viec: "thoi" }); choDoc = []; }
      await goi("POST", `/tin/${cu.tin}/dung`);
      if (!dung && !cu.daNoi) chu = `${cu.chu} ${chu}`; // chưa kịp trả lời mà người nói tiếp: vẫn là một câu
    }
    if (dung) return veTt();
    t.chu(""); t.noi("nghi", "Zero đang nghĩ");
    const r = await soan.viec.gui(chu, [], { thoai: true });
    const l = { tin: r.tin_zero.ma, chu, daNoi: false, viec: false };
    if (dangLam) choDoc.push(l); else doc(l);
  }
  let hangNoi = Promise.resolve();
  const ra = {
    noi() { if (loa.dangNoi) loa.nho(true); },
    tam(chu) { if (tatMic) return; if (loa.dangNoi) { if (laVong(chu)) return; chenNgang(); } t.chu(chu); veTt(); },
    cau(chu) {
      if (loa.dangNoi && (!chu || laVong(chu)) || !chu || tatMic) { loa.nho(false); t.chu(""); return; }
      hangNoi = hangNoi.then(() => dangMo === cuoc && noi(chu)).catch((e) => { baoLoi(e); dangLam = null; veTt(); });
    },
    doc(m, mp3) { if (m.tin === dangLam?.tin) loa.phat(m.chu, mp3); },
    viec(tin) { if (dangLam?.tin === tin) { dangLam.viec = true; veTt(); } },
    cam: baoCam,
    async het(tin) {
      await loa.xong();
      const het = () => { if (dangLam?.tin !== tin) return; dangLam = null; if (choDoc.length) doc(choDoc.shift()); else veTt(); };
      if (loa.dangNoi) loa.hetCau = () => { loa.hetCau = veTt; het(); }; else het();
    },
    loi(e) { baoLoi(e); dangMo === cuoc && cuoc.dong(); },
  };
  t.nutMic.addEventListener("click", () => {
    tatMic = !tatMic;
    may.luong.getAudioTracks()[0].enabled = !tatMic;
    t.nutMic.replaceChildren(bieu(tatMic ? "mic_tat" : "mic"));
    t.nutMic.title = tatMic ? "Bật mic" : "Tắt mic"; t.nutMic.setAttribute("aria-label", t.nutMic.title);
    t.chu(""); veTt();
  });
  nutBam.setAttribute("aria-pressed", "true");
  const cuoc = dangMo = { dong() {
    if (dangMo === cuoc) dangMo = null;
    may?.dong(); o?.dong(); loa?.dong(); khoaMan?.release(); t.el.remove(); nutBam.setAttribute("aria-pressed", "false");
  } };
  t.noi("cho", "Đang nối");
  try {
    loa = await moLoa();
    loa.hetCau = veTt;
    loa.dauCau = () => { if (dangLam) dangLam.daNoi = true; veTt(); };
    o = moO(ra);
    await o.san;
    may = await batDau(o, ra);
    if (dangMo !== cuoc) return may.dong();
    khoaMan = await navigator.wakeLock?.request("screen").catch(() => null); // điện thoại không tắt màn giữa cuộc gọi
    veTt();
  } catch (e) { baoLoi(e); cuoc.dong(); }
}

export const oSoan = (soan) => {
  const go = nutHinh("mic", "Nói để gõ", () => noiDeGo(soan, go).catch(baoLoi), { "aria-pressed": "false", class: "tron" });
  const g = nutHinh("goi", "Gọi thoại với Zero", () => goiThoai(soan, g).catch(baoLoi), { "aria-pressed": "false", class: "tron" });
  return h("span", { class: "nut-tieng" }, go, g);
};

// ---------- đọc to một câu trả lời ----------
let dangDoc = null;
export function nutTin(tin) {
  if (!tin.chu?.trim()) return null;
  const nhan = (chu, hinh = "loa") => b.replaceChildren(bieu(hinh, 15), chu);
  const b = nut("Đọc to", async () => {
    const cu = dangDoc;
    dangDoc?.thoi();
    if (cu?.b === b) return;
    const a = new Audio(`/api/giong/doc/${encodeURIComponent(tin.ma)}?bo_nao=${encodeURIComponent(phien.boNao)}`);
    const nay = dangDoc = { b, thoi() { a.pause(); a.removeAttribute("src"); a.load(); nhan("Đọc to"); if (dangDoc === nay) dangDoc = null; } };
    nhan("Đang chuẩn bị", "dung");
    a.onplaying = () => nhan("Thôi đọc", "dung");
    a.onended = () => nay.thoi();
    if (nho("loa")) await a.setSinkId?.(nho("loa")).catch(() => {});
    try { await a.play(); } catch (e) {
      if (dangDoc !== nay) return; // vừa bấm thôi
      nay.thoi();
      cd ||= await napCd().catch(() => null);
      baoCam("Chưa đọc được câu này.");
    }
  }, { bt: "loa", kieu: "nut-chu", title: "Giọng đọc chọn ở Cài đặt. Giọng Microsoft thì chữ được gửi tới Microsoft." });
  return b;
}

// ---------- cài đặt ----------
const TOC = [[0.85, "Chậm"], [1, "Vừa"], [1.2, "Nhanh"], [1.4, "Rất nhanh"]];
const tele = () => [["khi_thoai", `Khi ${anh()} nhắn bằng tin thoại`], ["luon", "Luôn luôn"], ["khong", "Không, chỉ trả lời bằng chữ"]];
const oChon = (ds, gia, doi) => h("select", { onchange: (e) => doi(e.target.value) }, ds.map(([ma, ten]) => h("option", { value: ma, selected: String(ma) === String(gia) }, ten)));
export const caiDat = [{ ten: "Giọng nói", thu: 20, ve() {
  const goc = h("div", { class: "khoi giong" });
  let thu = null;
  const lam = async (viec) => { goc.inert = true; try { await viec(); } catch (e) { baoLoi(e); } goc.inert = false; ve(); };
  const taiRoi = (ma, moi) => lam(async () => {
    if (!cd.goi[ma].co) await taiBo(ma, (chu) => { goc.querySelector("[data-tai]").replaceChildren(h("span", { class: "xoay" }), " ", chu); });
    await doiCd(moi);
  });
  async function thietBi() {
    const ds = await navigator.mediaDevices?.enumerateDevices?.() || [];
    const cua = (loai) => ds.filter((d) => d.kind === loai && d.deviceId && d.deviceId !== "default" && d.deviceId !== "communications").map((d) => [d.deviceId, d.label]);
    const mic = cua("audioinput"), loa = cua("audiooutput");
    if (!mic.some(([, ten]) => ten)) return [h("div", { class: "hang" }, nut("Cho phép dùng mic để chọn mic và loa", () => lam(async () => { (await moMic()).getTracks().forEach((t) => t.stop()); }), { bt: "mic" }))];
    return [oNhap("Mic", oChon([["", "Theo máy"], ...mic], nho("mic"), (v) => nho("mic", v))),
      "setSinkId" in HTMLMediaElement.prototype && oNhap("Loa", oChon([["", "Theo máy"], ...loa], nho("loa"), (v) => nho("loa", v)))].filter(Boolean);
  }
  async function ve() {
    const g = cd.giong.find((x) => x.ma === cd.dat.giong);
    const cachNghe = ["trinh_duyet", "may"].filter((m) => m === "may" || Nghe).map((m) => [m, LOI_CACH[m][0]]);
    const oThu = nut("Nghe thử", async () => {
      thu?.pause(); thu = new Audio(`/api/giong/thu?giong=${cd.dat.giong}&toc=${cd.dat.toc}`);
      oThu.disabled = true;
      try { if (nho("loa")) await thu.setSinkId?.(nho("loa")).catch(() => {}); await thu.play(); } catch { baoLoi(new LoiGoi("Chưa phát được giọng này.", "Kiểm tra mạng rồi thử lại, hoặc chọn giọng khác.")); }
      oThu.disabled = false;
    }, { bt: "loa" });
    const tb = await thietBi();
    goc.replaceChildren(
      oNhap("Zero nghe bằng", oChon([...(cd.dat.nghe ? [] : [["", "Chưa chọn"]]), ...cachNghe], cd.dat.nghe, (v) => v && (v === "may" ? taiRoi("nghe", { nghe: v }) : lam(() => doiCd({ nghe: v })))),
        cd.dat.nghe ? cd.dat.nghe === "may" ? "Tiếng nói không rời máy này." : LOI_CACH.trinh_duyet[1] : "Trình duyệt nghe thì dùng được ngay nhưng tiếng nói gửi tới " + HANG + ". Nghe trên máy này thì tải 60 MB một lần."),
      h("div", { class: "hang giong-doc" }, oNhap("Giọng đọc", oChon(cd.giong.map((x) => [x.ma, x.ten + (x.tren_may && !cd.goi.doc.co ? `, tải ${cd.goi.doc.mb} MB` : "")]), cd.dat.giong, (v) => (cd.giong.find((x) => x.ma === v).tren_may ? taiRoi("doc", { giong: v }) : lam(() => doiCd({ giong: v }))))),
        oNhap("Tốc độ", oChon(TOC, cd.dat.toc, (v) => lam(() => doiCd({ toc: +v })))), oThu),
      h("p", { class: "nho" }, g.tren_may ? "Giọng này đọc ngay trên máy, chữ không gửi đi đâu. Chậm hơn giọng Microsoft." : "Giọng của Microsoft: chữ cần đọc được gửi tới Microsoft để thành tiếng."),
      ...tb, oNhap("Trả lời bằng tin thoại trên Telegram", oChon(tele(), cd.dat.telegram, (v) => lam(() => doiCd({ telegram: v })))),
      h("p", { class: "nho", role: "status", "data-tai": "" }));
  }
  const nap = () => napCd().then(ve, (e) => goc.replaceChildren(khoiLoi(e, nap)));
  nap();
  return goc;
} }];
