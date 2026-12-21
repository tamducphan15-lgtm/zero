// Trang đăng nhập: tạo Chủ lần đầu (chỉ tại máy), đăng nhập (ô mã hai lớp chỉ hiện khi cần), đặt mật khẩu bằng mã
// cấp lại hoặc bằng lời mời của Chủ (cùng một loại mã, hai lời khác nhau), dòng báo quyền xem. Vào được rồi thì sang
// trang chủ.
import {$, bao, goi, lam, nho, noiNutMat} from '/trang/dang-nhap/goi.js';

const KHUNG = ['khung-tao', 'khung-vao', 'khung-dat-lai', 'khung-bao-xem'];
const sauThang = new URLSearchParams(location.hash.slice(1));
const laLoiMoi = Boolean(sauThang.get('loi-moi'));
let maCapLai = sauThang.get('loi-moi') || sauThang.get('cap-lai');
if (maCapLai) history.replaceState(null, '', location.pathname);

function hien(ma, tieuDe, dan) {
  for (const k of KHUNG) $(k).hidden = k !== ma;
  $('tieu-de').textContent = tieuDe;
  $('dan').textContent = dan || '';
  $('dan').hidden = !dan;
  const o = ma && $(ma).querySelector('input:not([type=checkbox])');
  if (o) o.focus();
}

async function xem() {
  bao('');
  if (maCapLai) {
    $('dl-loi-moi').hidden = !laLoiMoi;
    $('dl-cap-lai').hidden = laLoiMoi;
    $('dl-nut').textContent = laLoiMoi ? 'Đặt mật khẩu và nhận lời mời' : 'Đặt mật khẩu mới';
    return hien('khung-dat-lai', laLoiMoi ? 'Anh chị được mời dùng Zero' : 'Đặt mật khẩu mới', '');
  }
  const toi = await goi('GET', '/tai-khoan/toi');
  if (toi.ma === 200) { location.replace('/'); return; }
  if (toi.ma === 403 && toi.can === 'bao_xem') {
    $('dong-bao-xem').textContent = toi.d.detail || '';
    return hien('khung-bao-xem', 'Trước khi vào', 'Zero cần anh chị đọc dòng này một lần:');
  }
  if (toi.ma === 0) { hien(null, 'Đăng nhập Zero', ''); return bao(toi.d.detail); }
  const dau = await goi('GET', '/tai-khoan/lan-dau');
  if (dau.ma === 0) { hien(null, 'Đăng nhập Zero', ''); return bao(dau.d.detail); }
  if (dau.d.co_chu) {
    $('vao-giu').checked = nho('zero_giu') !== 'khong';
    return hien('khung-vao', 'Đăng nhập Zero', '');
  }
  if (dau.d.tao_duoc) return hien('khung-tao', 'Lần đầu mở Zero', '');
  hien(null, 'Zero chưa có tài khoản', 'Tài khoản Chủ chỉ tạo được trên chính máy chạy Zero. Ở máy đó, mở cửa sổ lệnh tại thư mục cài Zero, chạy lệnh "uv run dung\\chay.py mo", rồi làm tiếp trong cửa sổ trình duyệt vừa hiện.');
}

function haiLanKhop(a, b) {
  if ($(a).value.length < 8) { bao('Mật khẩu cần ít nhất 8 ký tự.'); $(a).focus(); return false; }
  if ($(a).value !== $(b).value) { bao('Hai lần gõ mật khẩu không giống nhau. Gõ lại ô thứ hai.'); $(b).focus(); return false; }
  return true;
}

$('khung-tao').addEventListener('submit', (e) => {
  e.preventDefault();
  lam(e.submitter, async () => {
    if (!$('tao-ten').value.trim()) { bao('Anh chị chưa gõ tên đăng nhập.'); return $('tao-ten').focus(); }
    if (!haiLanKhop('tao-mk', 'tao-mk2')) return;
    const than = {ten: $('tao-ten').value, mat_khau: $('tao-mk').value, ten_bo_nao: $('tao-bo-nao').value};
    const tl = await goi('POST', '/tai-khoan/tao-chu', than);
    if (tl.ma !== 200) return bao(tl.d.detail || 'Chưa tạo được tài khoản. Thử lại sau ít phút.');
    $('vao-ten').value = than.ten.trim();
    $('tao-mk').value = $('tao-mk2').value = '';
    await xem();
    bao('Đã tạo tài khoản Chủ. Hãy đăng nhập bằng tên và mật khẩu vừa đặt.', 'tot');
    $('vao-mk').focus();
  });
});

$('khung-vao').addEventListener('submit', (e) => {
  e.preventDefault();
  lam(e.submitter, async () => {
    if (!$('vao-ten').value.trim() || !$('vao-mk').value) return bao('Anh chị gõ cả tên đăng nhập và mật khẩu.');
    const giu = $('vao-giu').checked;
    nho('zero_giu', giu ? 'co' : 'khong');
    const than = {ten: $('vao-ten').value, mat_khau: $('vao-mk').value, giu};
    if (!$('o-ma').hidden && $('vao-ma').value.trim()) than.ma = $('vao-ma').value.trim();
    const tl = await goi('POST', '/tai-khoan/dang-nhap', than);
    if (tl.ma === 200) {
      $('vao-mk').value = $('vao-ma').value = '';
      return xem();
    }
    if (tl.d.trang_thai === 'can_hai_lop') {
      const lanDau = $('o-ma').hidden;
      $('o-ma').hidden = false;
      $('vao-ma').focus();
      return bao(tl.d.detail || 'Nhập mã xác thực hai lớp để vào.', lanDau ? 'luu-y' : '');
    }
    bao(tl.d.detail || 'Chưa đăng nhập được. Thử lại sau ít phút.');
  });
});

$('khung-dat-lai').addEventListener('submit', (e) => {
  e.preventDefault();
  lam(e.submitter, async () => {
    if (!haiLanKhop('dl-mk', 'dl-mk2')) return;
    const tl = await goi('POST', '/tai-khoan/dat-lai', {ma: maCapLai, mat_khau_moi: $('dl-mk').value});
    if (tl.ma !== 200) return bao(tl.d.detail || (laLoiMoi ? 'Chưa nhận được lời mời. Lời mời có thể đã dùng rồi hoặc đã quá 24 giờ: nhờ Chủ tạo một đường dẫn mới.' : 'Chưa đặt được mật khẩu. Nhờ Chủ cấp một mã mới.'));
    maCapLai = null;
    $('dl-mk').value = $('dl-mk2').value = '';
    await xem();
    bao(laLoiMoi ? 'Đã đặt mật khẩu. Anh chị đăng nhập bằng tên mà Chủ đã gõ khi mời và mật khẩu vừa đặt.' : 'Đã đặt mật khẩu mới. Hãy đăng nhập.', 'tot');
  });
});

$('nut-da-doc').addEventListener('click', (e) => lam(e.currentTarget, async () => {
  const tl = await goi('POST', '/vao/da-thay-bao-xem');
  if (tl.ma !== 200) return bao(tl.d.detail || 'Chưa ghi được. Thử bấm lại.');
  await xem();
}));

noiNutMat();
xem();
