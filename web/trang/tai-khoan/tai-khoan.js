// Trang tài khoản: tên và cấp của mình, đổi mật khẩu, bật và tắt xác thực hai lớp, mã dự phòng, Chủ tạo mã cấp lại
// mật khẩu cho người khác, tông màu. Chưa vào thì đồ dùng chung dẫn sang /dang-nhap.
import {$, CAP, bao, canVao, chep, datTong, goi, hetPhien, lam, nho, noiDangXuat, noiNutMat, tao} from '/trang/dang-nhap/goi.js';

const KHUNG_HAI_LOP = ['khung-bat', 'khung-du-phong', 'khung-sinh-lai', 'khung-tat'];
let toi = null;

function moKhung(ma) {
  for (const k of KHUNG_HAI_LOP) $(k).hidden = k !== ma;
  const o = ma && $(ma).querySelector('input');
  if (o) o.focus();
}

function hong(tl, cau) {
  if (hetPhien(tl)) return true;
  if (tl.ma === 200) return false;
  bao(tl.d.detail || cau);
  return true;
}

async function xemHaiLop() {
  const tl = await goi('GET', '/tai-khoan/hai-lop');
  if (tl.ma !== 200) return hetPhien(tl);
  const bat = tl.d.bat === true;
  const con = tl.d.ma_du_phong_con || 0;
  $('hl-huy').textContent = bat ? 'Đang bật' : 'Chưa bật';
  $('hl-huy').className = 'huy ' + (bat ? 'tot' : 'mo');
  $('hl-dan').textContent = bat
    ? 'Mỗi lần đăng nhập, Zero hỏi thêm mã 6 số trong app Authenticator. Còn ' + con + ' mã dự phòng chưa dùng.' + (con <= 3 ? ' Sắp hết: nên sinh lại.' : '')
    : 'Tuỳ chọn. Bật thì mỗi lần đăng nhập cần thêm mã 6 số trong app Authenticator trên điện thoại, nên người biết mật khẩu vẫn chưa vào được.';
  $('nut-bat').hidden = bat;
  $('nut-sinh-lai').hidden = $('nut-tat').hidden = !bat;
}

function hienDuPhong(cacMa) {
  $('ds-du-phong').textContent = cacMa.join('\n');
  moKhung('khung-du-phong');
}

async function xemNguoi() {
  const tl = await goi('GET', '/tai-khoan/moi-nguoi');
  if (tl.ma !== 200) return;
  const ds = $('ds-nguoi');
  ds.replaceChildren();
  const khac = tl.d.nguoi.filter((n) => n.ma !== toi.nguoi);
  $('nguoi-trong').hidden = khac.length > 0;
  for (const n of khac) {
    const li = tao('li');
    li.append(tao('span', 'chinh', n.ten));
    const nut = tao('button', 'nut', 'Tạo mã cấp lại');
    nut.type = 'button';
    nut.addEventListener('click', () => lam(nut, async () => {
      const kq = await goi('POST', '/tai-khoan/cap-lai', {nguoi: n.ma});
      if (hong(kq, 'Chưa tạo được mã cấp lại.')) return;
      bao('');
      $('cap-lai-cho').textContent = 'Đường dẫn đặt mật khẩu mới cho ' + n.ten + ', chỉ hiện lần này. Dùng được một lần trong ' + kq.d.het_sau_gio + ' giờ.';
      $('cap-lai-duong').textContent = location.origin + kq.d.duong_dan;
      $('khung-cap-lai').hidden = false;
      $('khung-cap-lai').scrollIntoView({block: 'nearest'});
    }));
    li.append(nut);
    ds.append(li);
  }
  $('the-nguoi').hidden = false;
}

$('khung-mk').addEventListener('submit', (e) => {
  e.preventDefault();
  lam(e.submitter, async () => {
    if (!$('mk-cu').value) { bao('Anh chị gõ mật khẩu hiện tại trước.'); return $('mk-cu').focus(); }
    if ($('mk-moi').value.length < 8) { bao('Mật khẩu mới cần ít nhất 8 ký tự.'); return $('mk-moi').focus(); }
    if ($('mk-moi').value !== $('mk-moi2').value) { bao('Hai lần gõ mật khẩu mới không giống nhau. Gõ lại ô thứ hai.'); return $('mk-moi2').focus(); }
    const tl = await goi('POST', '/tai-khoan/mat-khau', {mat_khau_cu: $('mk-cu').value, mat_khau_moi: $('mk-moi').value});
    if (hong(tl, 'Chưa đổi được mật khẩu.')) return;
    $('mk-cu').value = $('mk-moi').value = $('mk-moi2').value = '';
    bao('Đã đổi mật khẩu. Thiết bị này ở lại, các thiết bị khác đã bị đăng xuất.', 'tot');
  });
});

$('nut-bat').addEventListener('click', (e) => lam(e.currentTarget, async () => {
  const tl = await goi('POST', '/tai-khoan/hai-lop/bat-dau', {ten: toi.ten || ''});
  if (hong(tl, 'Chưa bật được.')) return;
  bao('');
  $('bat-khoa').textContent = tl.d.bi_mat;
  $('bat-mo-app').href = tl.d.duong_otpauth;
  moKhung('khung-bat');
}));

$('khung-bat').addEventListener('submit', (e) => {
  e.preventDefault();
  lam(e.submitter, async () => {
    const tl = await goi('POST', '/tai-khoan/hai-lop/xac-nhan', {ma: $('bat-ma').value.trim()});
    if (hong(tl, 'Mã chưa đúng. Gõ mã mới đang hiện trong app.')) return $('bat-ma').focus();
    $('bat-ma').value = $('bat-khoa').textContent = '';
    $('bat-mo-app').href = '/tai-khoan';
    await xemHaiLop();
    hienDuPhong(tl.d.ma_du_phong);
    bao('Đã bật xác thực hai lớp. Chép 10 mã dự phòng bên dưới trước khi rời trang.', 'tot');
  });
});

$('nut-sinh-lai').addEventListener('click', () => { bao(''); moKhung('khung-sinh-lai'); });
$('khung-sinh-lai').addEventListener('submit', (e) => {
  e.preventDefault();
  lam(e.submitter, async () => {
    const tl = await goi('POST', '/tai-khoan/hai-lop/ma-du-phong', {mat_khau: $('sl-mk').value});
    if (hong(tl, 'Chưa sinh lại được mã dự phòng.')) return;
    $('sl-mk').value = '';
    await xemHaiLop();
    hienDuPhong(tl.d.ma_du_phong);
    bao('Đã sinh bộ mã dự phòng mới. Bộ cũ không còn dùng được.', 'tot');
  });
});

$('nut-tat').addEventListener('click', () => { bao(''); moKhung('khung-tat'); });
$('khung-tat').addEventListener('submit', (e) => {
  e.preventDefault();
  lam(e.submitter, async () => {
    const tl = await goi('POST', '/tai-khoan/hai-lop/tat', {mat_khau: $('tat-mk').value, ma: $('tat-ma').value.trim()});
    if (hong(tl, 'Chưa tắt được.')) return;
    $('tat-mk').value = $('tat-ma').value = '';
    moKhung(null);
    await xemHaiLop();
    bao('Đã tắt xác thực hai lớp.', 'tot');
  });
});

$('nut-chep').addEventListener('click', (e) => chep($('ds-du-phong').textContent, e.currentTarget));
$('nut-chep-duong').addEventListener('click', (e) => chep($('cap-lai-duong').textContent, e.currentTarget));
for (const nut of document.querySelectorAll('[data-dong]')) {
  nut.addEventListener('click', () => {
    const k = $(nut.dataset.dong);
    k.hidden = true;
    for (const o of k.querySelectorAll('pre')) o.textContent = '';
    for (const o of k.querySelectorAll('input')) o.value = '';
  });
}
for (const nut of document.querySelectorAll('[data-tong]')) {
  nut.addEventListener('click', () => { nho('zero_tong', nut.dataset.tong); datTong(nut.dataset.tong); });
}

noiNutMat();
noiDangXuat();
toi = await canVao();
if (toi) {
  $('dong-chao').textContent = 'Xin chào' + (toi.ten ? ' ' + toi.ten : '');
  $('toi-ten').textContent = toi.ten || 'Chưa đọc được tên';
  $('toi-cap').textContent = CAP[toi.cap] || toi.cap;
  $('toi-noi').textContent = toi.tai_may ? 'Tại máy chạy Zero' : 'Từ một máy khác, qua mạng';
  $('than').hidden = false;
  await xemHaiLop();
  $('the-sang-nguoi').hidden = !(toi.cap === 'chu' || toi.cap === 'quan_ly');  // lát 1.14: lối sang trang Người và cấp
  if (toi.cap === 'chu') await xemNguoi();
}
