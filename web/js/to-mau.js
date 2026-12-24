// Tô màu mã nguồn bằng một biểu thức cho mỗi họ ngôn ngữ, và ô sửa có tô màu. Màu lấy từ --tok-* ở mau.css.
import { h } from "./dom.js";

const TU = {
  py: "and as assert async await break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield match case self",
  js: "async await break case catch class const continue debugger default delete do else enum export extends false finally for from function get if implements import in instanceof interface let new null of private protected public readonly return set static super switch this throw true try type typeof undefined var void while yield",
  c: "abstract as async await bool break case catch char class const continue default defer delete do double else enum extends extern false final finally float fn for foreach func function go goto if impl implements import in int interface internal let long match mod mut namespace new nil null override package private protected pub public range readonly return self short signed static string struct super switch this throw throws trait true try type typedef union unsigned use using var virtual void volatile where while yield",
  sh: "begin break case catch continue do done elif else end esac exit export fi finally for foreach function if in local param process return set shift switch then throw trap try until while",
  sql: "add all alter and as asc begin between by case check commit constraint create cross default delete desc distinct drop else end exists foreign from group having in index inner insert into is join key left like limit not null on or order outer primary references right rollback select set table then transaction union unique update values view when where with",
};
const THANG = /("""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|#[^\n]*)/.source, GACH = /(\/\*[\s\S]*?(?:\*\/|$)|\/\/[^\n]*)/.source, CHU = /("(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)/.source;
const SO = /\b(0[xXbo][\da-fA-F_]+|\d[\d_]*(?:\.\d+)?(?:[eE][+-]?\d+)?)\b/.source, TEN = /([A-Za-z_$][\w$]*)(?=(\s*\()?)/.source;
const HO = [
  [/^(py|pyi|toml|yaml|yml|ini|cfg|r|rb)$/, THANG, "py"], [/^(m?[jt]sx?|cjs|json[c5]?|vue|svelte)$/, GACH, "js"], [/^(c|h|cc|cpp|hpp|cs|java|kt|go|rs|swift|php|dart|scss|less)$/, GACH, "c"],
  [/^(sh|bash|ps1|psm1|bat|cmd|dockerfile|makefile|env|gitignore)$/, /(#[^\n]*|<#[\s\S]*?#>)/.source, "sh"], [/^sql$/, /(--[^\n]*|\/\*[\s\S]*?\*\/)/.source, "sql"], [/^css$/, /(\/\*[\s\S]*?(?:\*\/|$))/.source, "c"],
];
const mau = new Map();
function cua(ten) {
  const duoi = (ten.split(/[\\/]/).pop().split(".").pop() || "").toLowerCase();
  if (!mau.has(duoi)) {
    const ho = HO.find(([m]) => m.test(duoi));
    mau.set(duoi, /^(x?html?|xml|svg|md)$/.test(duoi) ? { the: true, m: /(<!--[\s\S]*?(?:-->|$))|("[^"\n]*"|'[^'\n]*')(?=[^<>]*>)|(<\/?[A-Za-z][\w:-]*|\/?>)|([\w:-]+)(?==["'])/g }
      : ho ? { tu: new Set(TU[ho[2]].split(" ")), thuong: ho[2] === "sql", m: new RegExp([ho[1], CHU, SO, TEN].join("|") + (duoi === "js" || duoi === "ts" || duoi === "jsx" || duoi === "tsx" || duoi === "mjs" ? "|(`(?:\\\\[\\s\\S]|[^`\\\\])*`?)" : ""), "g") } : null);
  }
  return mau.get(duoi);
}

export function toMau(chu, ten) {
  const l = cua(ten);
  if (!l || chu.length > 200_000) return [chu];
  const ra = [];
  let cuoi = 0;
  for (const m of chu.matchAll(l.m)) {
    const lop = m[1] ? "c" : m[2] ? "s" : l.the ? (m[3] ? "k" : "a") : m[3] ? "n" : m[6] ? "s" : l.tu.has(l.thuong ? m[4].toLowerCase() : m[4]) ? "k" : m[5] ? "t" : null;
    if (!lop) continue;
    if (m.index > cuoi) ra.push(chu.slice(cuoi, m.index));
    cuoi = m.index + (m[4] && !l.the ? m[4].length : m[0].length);
    ra.push(h("span", { class: "tok-" + lop }, chu.slice(m.index, cuoi)));
  }
  ra.push(chu.slice(cuoi));
  return ra;
}

// Ô sửa: chữ gõ nằm trong textarea trong suốt, chữ có màu vẽ ngay bên dưới nó.
export function oSua(chu, ten, { doi, luu }) {
  const o = h("textarea", { class: "ma-go", spellcheck: "false", autocapitalize: "off", autocomplete: "off", wrap: "off", "aria-label": "Nội dung " + ten, value: chu }), nen = h("pre", { "aria-hidden": "true" }), dong = h("div", { class: "ma-dong", "aria-hidden": "true" });
  let hen = 0, soDong = 0;
  const ve = () => {
    hen = 0; nen.replaceChildren(...toMau(o.value, ten), "\n");
    const n = o.value.split("\n").length;
    if (n !== soDong) { soDong = n; dong.textContent = Array.from({ length: n }, (_, i) => i + 1).join("\n"); }
  };
  o.addEventListener("input", () => { hen ||= requestAnimationFrame(ve); doi(); });
  o.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); luu(); }
    if (e.key === "Tab" && !e.shiftKey && !e.ctrlKey && !e.altKey) { e.preventDefault(); document.execCommand("insertText", false, /^\t/m.test(o.value) ? "\t" : "  ".repeat(/\.py$/.test(ten) ? 2 : 1)); }
    if (e.key === "Escape") o.blur(); // phím Tab đang dùng để thụt dòng, nên có lối ra cho người dùng bàn phím
  });
  ve();
  return { el: h("div", { class: "ma-sua" }, dong, h("div", { class: "ma-chong" }, nen, o)), o };
}

// Khác biệt của một tệp, dạng git, thành bảng: số dòng cũ, số dòng mới, chữ.
export function veKhac(khac, ten) {
  const than = h("tbody"), dong = khac.split("\n");
  let cu = 0, moi = 0, vao = false;
  for (const d of dong) {
    const m = /^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@(.*)/.exec(d);
    if (m) { cu = +m[1]; moi = +m[2]; than.append(h("tr", { class: "k-khuc" }, h("td", { colspan: "3" }, vao || cu > 1 ? "⋯" + m[3] : ""))); vao = true; continue; }
    if (!vao || d === "") continue;
    const k = d[0];
    if (k === "\\" || k === "…") { than.append(h("tr", { class: "k-khuc" }, h("td", { colspan: "3" }, k === "…" ? d : "Hết tệp mà không xuống dòng"))); continue; }
    than.append(h("tr", { class: k === "+" ? "k-them" : k === "-" ? "k-bot" : null }, h("td", { class: "k-so" }, k === "+" ? "" : cu++), h("td", { class: "k-so" }, k === "-" ? "" : moi++), h("td", { class: "k-chu" }, h("span", { class: "an-mat" }, k === "+" ? "Thêm: " : k === "-" ? "Bớt: " : ""), toMau(d.slice(1), ten))));
  }
  return vao ? h("div", { class: "k-khung", tabindex: "0", role: "region", "aria-label": "Khác biệt của " + ten }, h("table", { class: "khac" }, than)) : h("p", { class: "nho" }, "Tệp này không phải chữ, hoặc tệp trống, nên không hiện từng dòng.");
}
