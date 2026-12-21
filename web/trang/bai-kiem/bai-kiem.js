// cho_ky_thuat: trang chi tiết cho người làm phần mềm; tên bài kiểm là tên hàm trong code nên hiện nguyên văn.
// Trang bài kiểm (lát 1.15): bài nào xanh, bài nào đỏ, chạy lúc nào, mất bao lâu. Đọc kết quả lần chạy tầng lat gần
// nhất mà lệnh kiểm ghi ra; chỉ Chủ xem được. Chữ đưa lên trang luôn qua textContent.
import {$, bao, canVao, gio, goi, noiDangXuat, tao} from '/trang/dang-nhap/goi.js';

const TEN = {do: 'Đỏ', bo_qua: 'Bỏ qua', xanh: 'Xanh'};
const LOP = {do: 'loi', bo_qua: 'canh', xanh: 'tot'};
const NHOM = ['tat_ca', 'do', 'bo_qua', 'xanh'];
let kq = null;
let dangLoc = 'tat_ca';

function so(x, le) {
  return Number(x).toLocaleString('vi-VN', {maximumFractionDigits: le});
}

function lau(giay) {
  if (giay < 60) return so(giay, giay < 10 ? 2 : 1) + ' giây';
  return Math.floor(giay / 60) + ' phút ' + Math.round(giay % 60) + ' giây';
}

function huy(loai) {
  return tao('span', 'huy ' + LOP[loai], TEN[loai]);
}

// Gom bài theo tệp, giữ thứ tự máy chủ đưa (đỏ trước, rồi bỏ qua, rồi xanh): tệp có bài đỏ tự đứng đầu.
function theoTep(ds) {
  const nhom = new Map();
  for (const b of ds) {
    const cat = b.ten.indexOf('::');
    const tep = cat < 0 ? b.ten : b.ten.slice(0, cat);
    if (!nhom.has(tep)) nhom.set(tep, []);
    nhom.get(tep).push({ten: cat < 0 ? b.ten : b.ten.slice(cat + 2), kq: b.kq, giay: b.giay});
  }
  return nhom;
}

function veLoc() {
  const o = $('bk-loc');
  o.replaceChildren();
  for (const n of NHOM) {
    const dem = n === 'tat_ca' ? kq.bai.length : kq.dem[n];
    const nut = tao('button', 'nut', (n === 'tat_ca' ? 'Tất cả' : TEN[n]) + ' (' + so(dem, 0) + ')');
    nut.type = 'button';
    nut.setAttribute('aria-pressed', String(n === dangLoc));
    nut.addEventListener('click', () => { dangLoc = n; veLoc(); veDanhSach(); });
    o.append(nut);
  }
}

function veDanhSach() {
  const o = $('bk-ds');
  o.replaceChildren();
  const ds = kq.bai.filter((b) => dangLoc === 'tat_ca' || b.kq === dangLoc);
  $('bk-ds-trong').hidden = ds.length > 0;
  for (const [tep, cacBai] of theoTep(ds)) {
    const soDo = cacBai.filter((b) => b.kq === 'do').length;
    const tong = cacBai.reduce((t, b) => t + b.giay, 0);
    const khoi = tao('details', 'bk-tep');
    khoi.open = soDo > 0;
    const dau = tao('summary');
    dau.append(tao('span', 'bk-ten', tep));
    if (soDo) dau.append(tao('span', 'huy loi', so(soDo, 0) + ' đỏ'));
    dau.append(tao('span', 'bk-phu', so(cacBai.length, 0) + ' bài, ' + lau(tong)));
    const luoi = tao('ul', 'ds');
    for (const b of cacBai) {
      const li = tao('li');
      li.append(tao('span', 'chinh bk-ten', b.ten), huy(b.kq), tao('span', 'bk-phu', lau(b.giay)));
      luoi.append(li);
    }
    khoi.append(dau, luoi);
    o.append(khoi);
  }
}

function ve() {
  $('bk-tom').hidden = $('bk-the-ds').hidden = false;
  const o = $('bk-huy');
  o.textContent = (kq.dat ? 'Xanh' : 'Đỏ') + ', lát ' + kq.lat;
  o.className = 'huy ' + (kq.dat ? 'tot' : 'loi');
  $('bk-luc').textContent = gio(kq.luc) || 'Không rõ giờ';
  $('bk-lau').textContent = lau(kq.tong_giay) + ' (trần ' + lau(kq.tran) + ')';
  $('bk-dem').textContent = so(kq.bai.length, 0) + ' bài: ' + so(kq.dem.xanh, 0) + ' xanh, ' + so(kq.dem.do, 0) + ' đỏ, ' + so(kq.dem.bo_qua, 0) + ' bỏ qua';
  $('bk-cho-do').hidden = kq.cho_do.length === 0;
  const dsDo = $('bk-ds-cho-do');
  dsDo.replaceChildren();
  for (const c of kq.cho_do) {
    const li = tao('li');
    li.append(tao('span', 'chinh', c), huy('do'));
    dsDo.append(li);
  }
  dangLoc = kq.dem.do > 0 ? 'do' : 'tat_ca';
  veLoc();
  veDanhSach();
}

async function xem() {
  const toi = await canVao();
  if (!toi) return;
  $('than').hidden = false;
  const tl = await goi('GET', '/bai-kiem/ket-qua');
  if (tl.ma === 403) { $('khong-xem').hidden = false; return; }
  if (tl.ma !== 200) { bao(tl.d.detail || 'Chưa đọc được kết quả bài kiểm. Thử tải lại trang.'); return; }
  if (!tl.d.co) { $('bk-trong').hidden = false; return; }
  kq = tl.d;
  ve();
}

noiDangXuat();
xem();
