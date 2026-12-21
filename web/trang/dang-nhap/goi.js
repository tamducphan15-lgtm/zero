// Đồ dùng chung của ba trang lát 1.13 và của trang chủ: gọi máy chủ, lời báo, nhớ lựa chọn trên máy, tông màu.
// Module của trình duyệt, không đóng gói, không tải gì từ mạng. Chữ đưa lên trang luôn qua textContent.

export const $ = (ma) => document.getElementById(ma);
export const DUONG_DANG_NHAP = '/dang-nhap';
// Tên cấp cho người đọc: MỘT bảng cho mọi trang, đủ Chủ và ba cấp của hợp đồng.
export const CAP = {chu: 'Chủ', quan_ly: 'Quản lý', thanh_vien: 'Thành viên', chi_hoi: 'Chỉ hỏi'};
const CAU_MAT_NOI = 'Không nối được tới Zero. Máy chạy Zero còn bật không? Thử tải lại trang.';

export function nho(khoa, giaTri) {
  try {
    if (giaTri === undefined) return localStorage.getItem(khoa);
    localStorage.setItem(khoa, giaTri);
  } catch (e) { /* trình duyệt chặn bộ nhớ: bỏ qua */ }
  return null;
}

export function datTong(tong) {
  const sang = tong === 'light';
  if (sang) document.documentElement.dataset.theme = 'light';
  else delete document.documentElement.dataset.theme;
  for (const nut of document.querySelectorAll('[data-tong]')) {
    nut.setAttribute('aria-pressed', String((nut.dataset.tong === 'light') === sang));
  }
}
datTong(nho('zero_tong'));

export async function goi(pt, duong, than) {
  const co = {method: pt, credentials: 'same-origin', cache: 'no-store', headers: {}};
  if (than !== undefined) { co.headers['Content-Type'] = 'application/json'; co.body = JSON.stringify(than); }
  try {
    const tl = await fetch(duong, co);
    let d = {};
    try { d = await tl.json(); } catch (e) { /* thân không phải JSON */ }
    return {ma: tl.status, can: tl.headers.get('X-Zero-Can'), d: d || {}};
  } catch (e) {
    return {ma: 0, can: null, d: {detail: CAU_MAT_NOI}};
  }
}

export function bao(chu, loai) {
  const o = $('bao');
  o.hidden = !chu;
  o.textContent = chu || '';
  o.className = 'bao' + (loai ? ' ' + loai : '');
  if (chu) o.scrollIntoView({block: 'nearest'});
}

// Chạy một việc gửi lên máy chủ: khoá nút trong lúc chờ để bấm nhiều lần không gửi nhiều lần.
export async function lam(nut, viec) {
  if (nut && nut.disabled) return;
  if (nut) nut.disabled = true;
  try { await viec(); } finally { if (nut) nut.disabled = false; }
}

export function noiNutMat() {
  for (const nut of document.querySelectorAll('[data-mat]')) {
    nut.addEventListener('click', () => {
      const o = $(nut.dataset.mat);
      const hien = o.type === 'password';
      o.type = hien ? 'text' : 'password';
      nut.textContent = hien ? 'Ẩn' : 'Hiện';
      nut.setAttribute('aria-pressed', String(hien));
    });
  }
}

export function gio(ms) {
  const d = new Date(ms);
  if (Number.isNaN(d.getTime())) return '';
  return d.toLocaleString('vi-VN', {hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit', year: 'numeric'});
}

// Trang đòi người: hỏi "tôi là ai". Chưa vào, hết phiên, hay chưa đọc dòng báo quyền xem thì sang trang đăng nhập.
export async function canVao() {
  const toi = await goi('GET', '/tai-khoan/toi');
  if (toi.ma === 200) return toi.d;
  if (toi.ma === 0) { $('than').hidden = false; bao(toi.d.detail); return null; }
  location.replace(DUONG_DANG_NHAP);
  return null;
}

// Câu trả lời 401 hay 403 giữa chừng nghĩa là thiết bị này vừa bị cho ra hoặc phiên vừa hết hạn.
export function hetPhien(tl) {
  if (tl.ma !== 401 && tl.ma !== 403) return false;
  location.replace(DUONG_DANG_NHAP);
  return true;
}

export function noiDangXuat() {
  const nut = $('nut-dang-xuat');
  nut.addEventListener('click', () => lam(nut, async () => {
    await goi('POST', '/tai-khoan/dang-xuat');
    location.replace(DUONG_DANG_NHAP);
  }));
}

export function tao(the, lop, chu) {
  const p = document.createElement(the);
  if (lop) p.className = lop;
  if (chu !== undefined) p.textContent = chu;
  return p;
}

export async function chep(chu, nut) {
  try {
    await navigator.clipboard.writeText(chu);
    const cu = nut.textContent;
    nut.textContent = 'Đã chép';
    setTimeout(() => { nut.textContent = cu; }, 1500);
  } catch (e) {
    bao('Trình duyệt không cho chép tự động. Anh chị bôi đen rồi chép tay.', 'luu-y');
  }
}
