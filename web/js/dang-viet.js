// Chữ còn đang chảy: vá phần đuôi viết dở để dấu markdown thô không bao giờ lộ ra. Chữ đã đủ thì vẽ bản thật, không đi qua đây.

const RAO = /^ {0,3}(`{3,}|~{3,})/, VACH = /^\s*\|?\s*:?-+:?\s*(\|\s*:?-*:?\s*)*\|?\s*$/;

function dangTrongRao(dong) { // đang ở giữa một khối mã thì chữ là chữ, không vá
  let mo = "";
  for (const d of dong) {
    const m = RAO.exec(d)?.[1];
    if (!mo && m) mo = m;
    else if (mo && m && m[0] === mo[0] && m.length >= mo.length && !d.trim().slice(m.length)) mo = "";
  }
  return !!mo;
}

// Một dòng còn dở: mã, đậm, nghiêng, gạch chưa đóng thì đóng giúp; liên kết chưa xong thì chỉ hiện chữ của nó
function vaDong(d) {
  const dau = /^\s*(?:(?:[-*+]|\d{1,9}[.)]|>|#{1,6})\s+)*(?:\[[ xX]\]\s+)?/.exec(d)[0];
  let c = d.slice(dau.length);
  const ma = [...c.matchAll(/`+/g)];
  if (ma.length % 2) { // đang trong một đoạn mã
    const cuoi = ma.at(-1), trong = c.slice(cuoi.index + cuoi[0].length);
    return trong.trim() ? vaKep(c.slice(0, cuoi.index), true) : dau + vaKep(c.slice(0, cuoi.index));
    function vaKep(truoc, giu) { const v = dongKep(truoc, giu); return giu ? dau + v.chu + cuoi[0] + trong.replace(/`+$/, "") + cuoi[0] + v.dong : v; }
  }
  c = c.replace(/!\[[^\]\n]*(?:\](?:\([^)\n]*)?)?$/, "").replace(/\[\[([^\]\n|]*)(?:\|[^\]\n]*)?\]?$/, "$1").replace(/\[([^\]\n[]*)$/, "$1").replace(/\[([^\]\n[]*)\](?:\([^)\n]*)?$/, "$1").replace(/<\/?[a-z]*$/i, "").replace(/\\$/, "");
  return dau + dongKep(c);
}
function dongKep(c, tach) {
  let dong = "";
  const sach = (x) => x.replace(/`+[^`]*`+/g, (m) => "\u0001".repeat(m.length)); // dấu nằm trong mã thì không tính
  for (const k of ["**", "~~"]) {
    const vi = [];
    for (let i = sach(c).indexOf(k); i >= 0; i = sach(c).indexOf(k, i + 2)) vi.push(i);
    if (vi.length % 2 === 0) continue;
    if (!c.slice(vi.at(-1) + 2).replace(/[*~\s]/g, "") && !tach) c = c.slice(0, vi.at(-1)).trimEnd();
    else { c = tach ? c : c.replace(/[\s*~]+$/, ""); dong = k + dong; }
  }
  if (!dong && /(^|[^*])\*$/.test(c)) { // một dấu sao ở cuối: vừa mở, hay vừa đóng chữ nghiêng
    const truoc = sach(c).slice(0, -1).replace(/\*\*/g, "");
    if (!/(^|[^*])\*[^\s*][^*]*$/.test(truoc)) c = c.slice(0, -1);
  } else if (!dong) {
    const le = sach(c).replace(/\*\*/g, "\u0001\u0001"), sao = [...le.matchAll(/\*/g)].map((m) => m.index);
    if (sao.length % 2 && /[^\s*]/.test(c[sao.at(-1) + 1] || "") && !/[\p{L}\p{N}]/u.test(c[sao.at(-1) - 1] || "")) { if (!tach) c = c.trimEnd(); dong = "*"; }
  }
  return tach ? { chu: c, dong } : c + dong;
}

export function va(chu) {
  const dong = chu.split("\n");
  if (dangTrongRao(dong)) return /^\s*[`~]+$/.test(dong.at(-1)) && dong.length > 1 && RAO.test(dong.at(-1)) === false ? dong.slice(0, -1).join("\n") : chu;
  let cuoi = dong.pop();
  if (/^ {0,3}(`{1,2}|~{1,2})$/.test(cuoi)) return dong.join("\n");
  if (/^\s*(#{1,6}|>+|[-*+_]{1,}(\s*[-*_])*|\d{1,3}[.)]?|([-*+]|\d{1,3}[.)])\s+(\[[ xX]?\]?)?)\s*$/.test(cuoi)) return dong.join("\n"); // mới có dấu đầu dòng, chưa có chữ
  if (cuoi.trimStart().startsWith("|")) { // bảng hiện từ lúc biết chắc là bảng, và hiện từng hàng trọn
    let tu = dong.length;
    while (tu > 0 && dong[tu - 1].trimStart().startsWith("|")) tu--;
    const so = dong.length - tu;
    if (so < 2) return dong.slice(0, tu).join("\n");
    return dong.join("\n");
  }
  if (!cuoi.trim() && dong.at(-1)?.trimStart().startsWith("|")) { // vừa hết dòng đầu bảng hay dòng gạch
    let tu = dong.length;
    while (tu > 0 && dong[tu - 1].trimStart().startsWith("|")) tu--;
    if (dong.length - tu < 2 || !VACH.test(dong[tu + 1])) return dong.slice(0, tu).join("\n");
  }
  return [...dong, vaDong(cuoi)].join("\n");
}
