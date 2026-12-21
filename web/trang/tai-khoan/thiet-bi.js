// Trang thiết bị: các thiết bị đang đăng nhập (của mình; Chủ thấy của mọi người), cho từng thiết bị ra, đăng xuất
// các nơi khác, lịch sử đăng nhập có lọc. Chưa vào thì đồ dùng chung dẫn sang /dang-nhap.
import {$, bao, canVao, gio, goi, hetPhien, lam, noiDangXuat, tao} from '/trang/dang-nhap/goi.js';

const LY_DO = {
  sai_mat_khau: 'Sai mật khẩu',
  sai_hai_lop: 'Sai mã hai lớp',
  khoa_tam: 'Đang bị khoá 15 phút vì sai nhiều lần',
  khong_ro_ai: 'Tên đăng nhập không có trong Zero',
  chua_mo: 'Zero chưa mở cho người này',
};
let toi = null;
let lichSu = [];
let loc = 'tat-ca';

// Rút tên trình duyệt và máy từ chuỗi trình duyệt tự khai; không nhận ra thì hiện nguyên chuỗi.
function tenMay(chuoi) {
  const may = [['iPhone', 'iPhone'], ['iPad', 'iPad'], ['Android', 'Android'], ['Windows', 'Windows'], ['Mac OS', 'Mac'], ['Linux', 'Linux']]
    .find(([dau]) => chuoi.includes(dau));
  const duyet = [['Edg', 'Edge'], ['OPR', 'Opera'], ['Firefox', 'Firefox'], ['Chrome', 'Chrome'], ['Safari', 'Safari']]
    .find(([dau]) => chuoi.includes(dau));
  if (may && duyet) return duyet[1] + ' trên ' + may[1];
  return chuoi || 'Trình duyệt';
}

async function xemThietBi() {
  const tl = await goi('GET', '/tai-khoan/phien');
  if (hetPhien(tl)) return;
  if (tl.ma !== 200) return bao(tl.d.detail || 'Chưa đọc được danh sách thiết bị. Thử tải lại trang.');
  const ds = $('ds-thiet-bi');
  ds.replaceChildren();
  let noiKhac = 0;
  for (const p of tl.d.phien) {
    const li = tao('li');
    const chinh = tao('span', 'chinh', tenMay(p.thiet_bi));
    if (p.phien_nay) chinh.append(tao('span', 'huy', 'Thiết bị này'));
    if (p.nguoi !== toi.nguoi) chinh.append(tao('span', 'huy mo', p.ten || 'Người khác'));
    else if (!p.phien_nay) noiKhac += 1;
    chinh.append(tao('span', 'phu', (p.giu ? 'Giữ đăng nhập' : 'Không ghi nhớ') + ' · Đăng nhập lúc ' + gio(p.luc_tao)));
    chinh.append(tao('span', 'phu', 'Hoạt động cuối ' + gio(p.luc_cuoi)));
    li.append(chinh);
    if (!p.phien_nay) {
      const nut = tao('button', 'nut nut-nguy', 'Cho ra');
      nut.type = 'button';
      nut.setAttribute('aria-label', 'Cho ra: ' + tenMay(p.thiet_bi));
      nut.addEventListener('click', () => lam(nut, async () => {
        const kq = await goi('POST', '/tai-khoan/phien/cho-ra', {ma: p.ma});
        if (hetPhien(kq)) return;
        if (kq.ma !== 200) bao(kq.d.detail || 'Chưa cho thiết bị này ra được.');
        else bao('Đã cho thiết bị đó ra. Yêu cầu kế tiếp của nó sẽ bị từ chối.', 'tot');
        await xemThietBi();
      }));
      li.append(nut);
    }
    ds.append(li);
  }
  $('nut-noi-khac').hidden = noiKhac === 0;
}

function veLichSu() {
  const ds = $('ds-lich-su');
  ds.replaceChildren();
  const hop = lichSu.filter((d) => loc === 'tat-ca' || (loc === 'dat' ? d.loai === 'dat' : d.loai === 'hong' || d.loai === 'mang_la'));
  $('ls-trong').hidden = hop.length > 0;
  for (const d of hop) {
    const li = tao('li');
    const chinh = tao('span', 'chinh');
    if (d.loai === 'dat') chinh.append('Đăng nhập được', tao('span', 'huy tot', 'Đạt'));
    else if (d.loai === 'hong') chinh.append(LY_DO[d.ly_do] || 'Đăng nhập không được', tao('span', 'huy loi', 'Không đạt'));
    else if (d.loai === 'mang_la') chinh.append('Đăng nhập từ một mạng lần đầu thấy', tao('span', 'huy canh', 'Cảnh báo'));
    else chinh.append('Dòng cũ, chữ đã được bỏ theo hạn giữ');
    const ai = d.nguoi === toi.nguoi ? '' : (d.ten || 'Không rõ là ai') + ' · ';
    chinh.append(tao('span', 'phu', ai + gio(d.luc)));
    li.append(chinh);
    ds.append(li);
  }
}

async function xemLichSu() {
  const tl = await goi('GET', '/tai-khoan/lich-su');
  if (hetPhien(tl)) return;
  if (tl.ma !== 200) return bao(tl.d.detail || 'Chưa đọc được lịch sử đăng nhập. Thử tải lại trang.');
  lichSu = tl.d.lich_su;
  veLichSu();
}

for (const nut of document.querySelectorAll('[data-loc]')) {
  nut.addEventListener('click', () => {
    loc = nut.dataset.loc;
    for (const n of document.querySelectorAll('[data-loc]')) n.setAttribute('aria-pressed', String(n === nut));
    veLichSu();
  });
}

$('nut-noi-khac').addEventListener('click', (e) => {
  if (!confirm('Đăng xuất mọi thiết bị khác của anh chị? Thiết bị này ở lại.')) return;
  lam(e.currentTarget, async () => {
    const tl = await goi('POST', '/tai-khoan/dang-xuat-noi-khac');
    if (hetPhien(tl)) return;
    if (tl.ma !== 200) bao(tl.d.detail || 'Chưa đăng xuất được các nơi khác.');
    else bao('Đã đăng xuất ' + tl.d.thu_hoi + ' nơi khác.', 'tot');
    await xemThietBi();
  });
});

noiDangXuat();
toi = await canVao();
if (toi) {
  if (toi.cap === 'chu') $('tb-dan').textContent += ' Anh chị là Chủ nên thấy thiết bị và lịch sử của mọi người.';
  $('than').hidden = false;
  await Promise.all([xemThietBi(), xemLichSu()]);
}
