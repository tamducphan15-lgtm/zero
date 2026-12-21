// Trang Người và cấp (lát 1.14): danh sách người, cấp ở từng bộ não, quyền bật tắt thêm, cửa vào đã nối; công tắc
// "cho người khác dùng Zero" (chỉ ở cổng tại máy); mời; đổi cấp; người này nghỉ và mở lại. Module của trình duyệt,
// không đóng gói, không tải gì từ mạng. Ai làm được gì do máy chủ quyết; trang chỉ hiện. Chữ đưa lên trang qua textContent.
import {$, CAP, bao, canVao, chep, goi, hetPhien, lam, noiDangXuat, tao} from '/trang/dang-nhap/goi.js';

// Cửa quyền chưa có: lựa chọn bật tắt thêm mới nằm trong sổ, chưa đổi điều người đó làm được. Trang phải nói rõ.
const CAU_QUYEN_CHUA_HIEU_LUC = 'Hôm nay các lựa chọn bật tắt thêm mới được ghi vào sổ. Chúng có hiệu lực khi phần quyền hạn làm xong; tới lúc đó mỗi người vẫn làm được đúng theo cấp.';
const CUA = {web: 'Web', telegram: 'Telegram', zalo_bot: 'Zalo Bot', khoa_ai: 'Khoá cho AI ngoài', claude_code: 'Claude Code'};
// Tên cho người đọc của từng quyền bật tắt thêm được. Quyền không có tên ở đây thì không hiện (mã nội bộ không ra màn hình).
const QUYEN = {
  doc_bo_nao: 'Đọc trong bộ não của mình',
  ghi_trong_bo_nao: 'Ghi trong bộ não',
  viec_theo_lich: 'Tạo, sửa việc tới giờ, việc lặp',
  sua_luat: 'Sửa luật của bộ não',
  nho_rieng: 'Nhớ riêng cho người đó',
  nho_chung: 'Nhớ chung cho cả bộ não',
  rac_cua_minh: 'Bỏ vào thùng rác đồ chính mình tạo',
  rac_nguoi_khac: 'Bỏ vào thùng rác đồ người khác tạo',
  duyet_khuon: 'Duyệt khuôn cho việc tự gửi ra ngoài',
  chia_se_xuat: 'Tạo link chia sẻ, cấp khoá cho AI bên ngoài, xuất cả bộ não',
  luu_dang_nhap_web: 'Lưu đăng nhập web',
  sua_chuyen_gia: 'Tạo, sửa chuyên gia, Team, kỹ năng',
  noi_ung_dung: 'Nối ứng dụng, nâng mức',
  doi_cong_tac: 'Đổi công tắc AI tự vận hành của bộ não',
  goi_y_thanh_viec: 'Biến một gợi ý thành việc',
  chay_khi_quan_sat: 'Cho một việc chạy khi công tắc ở Quan sát',
  rac_tep_tam: 'Bỏ vào thùng rác tệp tạm do Zero tạo',
  doc_ung_dung_da_tich: 'Đọc ứng dụng đã tích cho cấp này',
  doc_ung_dung_chua_tich: 'Đọc ứng dụng chưa tích cho cấp này',
  tra_loi_khach: 'Trả lời khách',
  don_lich_chua_du: 'Tạo đơn, đặt lịch khi chưa đủ số lần đúng',
  don_lich_du: 'Tạo đơn, đặt lịch khi đã đủ số lần đúng',
  ghi_gui_dang: 'Ghi, gửi, đăng qua ứng dụng',
  gui_hen_gio: 'Gửi tin hẹn giờ',
};
const CAU_CHI_CHU = 'Bốn điều luôn chỉ thuộc về Chủ, không bật thêm được cho ai: máy của anh, tiền và xoá hẳn không cần thẻ, mời người, đọc bộ não khác.';
let ds = null;

function ngay(ms) {
  const d = new Date(ms);
  return Number.isNaN(d.getTime()) ? '' : d.toLocaleDateString('vi-VN', {day: '2-digit', month: '2-digit', year: 'numeric'});
}

function hong(tl, cau) {
  if (tl.ma === 200) return false;
  if (tl.ma === 401) { hetPhien(tl); return true; }
  bao(tl.d.detail || cau);
  return true;
}

function chon(ma, cacLuaChon, dangChon) {
  const o = tao('select');
  if (ma) o.id = ma;
  for (const [giaTri, chu] of cacLuaChon) {
    const lc = tao('option', '', chu);
    lc.value = giaTri;
    lc.selected = giaTri === dangChon;
    o.append(lc);
  }
  return o;
}

function tenBoNao(ma) {
  const b = ds.bo_nao.find((x) => x.ma === ma);
  return b ? b.ten : 'Bộ não khác';
}

// Khối sửa cấp và quyền bật tắt thêm của một người ở một bộ não. Chỉ dựng cho Chủ.
function khoiSua(n, boNao, vai) {
  const khoi = tao('div', 'sua-bo-nao');
  const goc = n.ma + '-' + boNao.ma;
  khoi.append(tao('h3', '', boNao.ten));
  const oCap = tao('div', 'o');
  const nhan = tao('label', '', 'Cấp');
  nhan.htmlFor = 'cap-' + goc;
  const luaChon = ds.cap.map((c) => [c, CAP[c] || c]);
  if (!vai) luaChon.unshift(['', 'Chưa ở bộ não này']);
  const cap = chon('cap-' + goc, luaChon, vai ? vai.cap : '');
  oCap.append(nhan, cap);
  khoi.append(oCap);
  const dangCo = new Map((vai ? vai.bat_tat : []).map((b) => [b.dong, b.bat]));
  const luoi = tao('ul', 'quyen');
  const cacO = [];
  for (const dong of ds.quyen) {
    if (!QUYEN[dong] || ds.khong_bat_duoc.includes(dong)) continue;
    const li = tao('li');
    const nh = tao('label', '', QUYEN[dong]);
    nh.htmlFor = 'q-' + goc + '-' + dong;
    const giaTri = dangCo.has(dong) ? (dangCo.get(dong) ? 'bat' : 'tat') : '';
    const o = chon('q-' + goc + '-' + dong, [['', 'Theo cấp'], ['bat', 'Bật thêm'], ['tat', 'Tắt bớt']], giaTri);
    cacO.push([dong, o]);
    li.append(nh, o);
    luoi.append(li);
  }
  const chiTiet = tao('details', 'sua');
  chiTiet.append(tao('summary', '', 'Quyền bật tắt thêm'), tao('p', 'bao luu-y', CAU_QUYEN_CHUA_HIEU_LUC), tao('p', 'nho', CAU_CHI_CHU), luoi);
  khoi.append(chiTiet);
  const nut = tao('button', 'nut nut-chinh', 'Lưu cấp và quyền');
  nut.type = 'button';
  nut.addEventListener('click', () => lam(nut, async () => {
    if (!cap.value) { bao('Chọn một cấp trước khi lưu.'); return; }
    // giữ nguyên lựa chọn đang có ở những quyền trang không hiện
    const batTat = (vai ? vai.bat_tat : []).filter((b) => !cacO.some(([dong]) => dong === b.dong));
    for (const [dong, o] of cacO) if (o.value) batTat.push({dong, bat: o.value === 'bat'});
    const tl = await goi('POST', '/nguoi/cap', {nguoi: n.ma, bo_nao: boNao.ma, cap: cap.value, bat_tat: batTat});
    if (hong(tl, 'Chưa đổi được cấp.')) return;
    await xem();
    bao('Đã lưu cấp và quyền của ' + n.ten + ' ở ' + boNao.ten + '. Cấp có hiệu lực từ việc kế tiếp của người đó.', 'tot');
  }));
  const hang = tao('div', 'hang');
  hang.append(nut);
  khoi.append(hang);
  return khoi;
}

function dongNguoi(n) {
  const li = tao('li', 'nguoi');
  const dau = tao('div', 'nguoi-dau');
  dau.append(tao('span', 'nguoi-ten', n.ten));
  if (n.la_chu) dau.append(tao('span', 'huy', 'Chủ'));
  if (n.ma === ds.toi) dau.append(tao('span', 'huy mo', 'Đang đăng nhập'));
  if (n.trang_thai === 'nghi') dau.append(tao('span', 'huy canh', 'Đã nghỉ'));
  if (n.trang_thai === 'khoa') dau.append(tao('span', 'huy loi', 'Đang khoá'));
  li.append(dau);
  const cap = n.la_chu ? 'Chủ ở mọi bộ não'
    : (n.vai.map((v) => tenBoNao(v.bo_nao) + ': ' + (CAP[v.cap] || v.cap)).join('; ') || 'Chưa có cấp ở bộ não nào');
  li.append(tao('div', 'nguoi-dong', 'Cấp: ' + cap));
  const them = n.vai.reduce((tong, v) => tong + v.bat_tat.length, 0);
  if (them) {
    li.append(tao('div', 'nguoi-dong', 'Quyền bật tắt thêm: ' + them + ' quyền khác với cấp'));
    li.append(tao('div', 'nguoi-dong canh', CAU_QUYEN_CHUA_HIEU_LUC));
  }
  li.append(tao('div', 'nguoi-dong', n.cua.length
    ? 'Cửa vào đã nối: ' + n.cua.map((c) => CUA[c] || 'Cửa khác').join(', ')
    : 'Chưa nối cửa vào nào (chưa đặt mật khẩu)'));
  if (n.trang_thai === 'nghi') {
    li.append(tao('div', 'nguoi-dong canh', n.da_don_rieng
      ? 'Nghỉ từ ' + ngay(n.luc_nghi) + '. Phần riêng đã bị xoá, không mở lại được nữa.'
      : 'Nghỉ từ ' + ngay(n.luc_nghi) + '. Đang bị khoá ở mọi cửa. Phần riêng sẽ bị xoá từ ngày ' + ngay(n.han_xoa_rieng) + '; mở lại trước ngày đó thì không mất gì.'));
  }
  if (!ds.la_chu || n.la_chu) return li;
  const hang = tao('div', 'hang');
  if (n.trang_thai === 'nghi') {
    if (!n.da_don_rieng && ds.luc < n.han_xoa_rieng) {
      const nut = tao('button', 'nut', 'Mở lại cho ' + n.ten);
      nut.type = 'button';
      nut.disabled = !ds.moi_duoc;
      nut.addEventListener('click', () => lam(nut, async () => {
        if (hong(await goi('POST', '/nguoi/mo-lai', {nguoi: n.ma}), 'Chưa mở lại được.')) return;
        await xem();
        bao('Đã mở lại cho ' + n.ten + '. Người đó đăng nhập lại bằng mật khẩu cũ.', 'tot');
      }));
      hang.append(nut);
    }
  } else if (n.trang_thai === 'dang_dung') {
    if (ds.moi_duoc) {
      const sua = tao('details', 'sua');
      const than = tao('div', 'sua-than');
      for (const b of ds.bo_nao) than.append(khoiSua(n, b, n.vai.find((v) => v.bo_nao === b.ma)));
      sua.append(tao('summary', '', 'Đổi cấp và quyền của ' + n.ten), than);
      li.append(sua);
    }
    const nut = tao('button', 'nut nut-nguy', 'Người này nghỉ');
    nut.type = 'button';
    nut.addEventListener('click', () => lam(nut, async () => {
      if (!confirm('Cho ' + n.ten + ' nghỉ? Người này bị khoá ngay ở mọi cửa. Sau 90 ngày phần riêng của họ bị xoá; trước đó anh mở lại được.')) return;
      const tl = await goi('POST', '/nguoi/nghi', {nguoi: n.ma});
      if (hong(tl, 'Chưa cho nghỉ được.')) return;
      await xem();
      bao(n.ten + ' đã nghỉ và bị khoá ở mọi cửa. Phần riêng sẽ bị xoá từ ngày ' + ngay(tl.d.han_xoa_rieng) + '.', 'tot');
    }));
    hang.append(nut);
  }
  if (hang.childElementCount) li.append(hang);
  return li;
}

function ve() {
  const ct = ds.cong_tac;
  $('the-cong-tac').hidden = $('the-moi').hidden = !ds.la_chu;
  $('ct-huy').textContent = ct.bat ? 'Đang bật' : 'Đang tắt';
  $('ct-huy').className = 'huy ' + (ct.bat ? 'tot' : 'mo');
  $('ct-hang').hidden = !ct.doi_duoc;
  $('ct-chi-tai-may').hidden = ct.doi_duoc;
  const nutCt = $('nut-cong-tac');
  nutCt.textContent = ct.bat ? 'Tắt, chỉ mình anh dùng Zero' : 'Bật, cho người anh mời dùng Zero';
  nutCt.className = 'nut ' + (ct.bat ? 'nut-nguy' : 'nut-chinh');
  $('moi-khoa').hidden = ds.moi_duoc;
  $('moi-khoa').textContent = ds.ly_do_khoa;
  for (const o of $('khung-moi').querySelectorAll('input, select, button')) o.disabled = !ds.moi_duoc;
  if (!$('moi-bo-nao').childElementCount) {
    $('moi-bo-nao').replaceWith(chon('moi-bo-nao', ds.bo_nao.map((b) => [b.ma, b.ten]), ds.bo_nao.length ? ds.bo_nao[0].ma : ''));
    $('moi-cap').replaceWith(chon('moi-cap', ds.cap.map((c) => [c, CAP[c] || c]), 'thanh_vien'));
    $('moi-bo-nao').disabled = $('moi-cap').disabled = !ds.moi_duoc;
  }
  $('td-ds').textContent = ds.la_chu ? 'Mọi người' : 'Người trong ' + (ds.bo_nao.length ? ds.bo_nao[0].ten : 'bộ não của anh chị');
  $('ds-dan').textContent = ds.la_chu
    ? 'Chọn cấp là xong; cần thì bật tắt thêm từng quyền cho một người.'
    : 'Anh chị là Quản lý nên chỉ xem được người trong bộ não này. Mời người và đổi cấp là việc của Chủ.';
  const o = $('ds-nguoi');
  o.replaceChildren(...ds.nguoi.map(dongNguoi));
  $('ds-trong').hidden = ds.nguoi.some((n) => n.ma !== ds.toi);
}

async function xem() {
  const tl = await goi('GET', '/nguoi/danh-sach');
  if (tl.ma === 403 && !ds) { $('khong-xem').hidden = false; for (const t of document.querySelectorAll('main > section')) t.hidden = true; return false; }
  if (hong(tl, 'Chưa đọc được danh sách người.')) return false;
  ds = tl.d;
  ve();
  return true;
}

async function khoiDau() {
  const toi = await canVao();
  if (!toi) return;
  noiDangXuat();
  $('than').hidden = false;
  await xem();
  $('nut-cong-tac').addEventListener('click', () => lam($('nut-cong-tac'), async () => {
    const bat = !ds.cong_tac.bat;
    if (!bat && !confirm('Tắt công tắc? Mọi người anh đã mời sẽ bị chặn ở mọi cửa cho tới khi anh bật lại.')) return;
    if (hong(await goi('POST', '/nguoi/cong-tac', {bat}), 'Chưa đổi được công tắc.')) return;
    await xem();
    bao(bat ? 'Đã bật. Người anh mời dùng được Zero.' : 'Đã tắt. Chỉ còn mình anh vào được Zero.', 'tot');
  }));
  $('khung-moi').addEventListener('submit', (e) => {
    e.preventDefault();
    lam($('nut-moi'), async () => {
      const ten = $('moi-ten').value.trim();
      if (!ten) { bao('Gõ tên của người được mời.'); $('moi-ten').focus(); return; }
      const tl = await goi('POST', '/nguoi/moi', {ten, bo_nao: $('moi-bo-nao').value, cap: $('moi-cap').value});
      if (hong(tl, 'Chưa mời được.')) return;
      bao('');
      $('moi-ten').value = '';
      $('duong-dan-cho').textContent = 'Đường dẫn mời ' + ten + ', chỉ hiện lần này. Người đó mở đường dẫn, đặt mật khẩu rồi đăng nhập bằng tên ' + ten + '. Dùng được một lần trong ' + tl.d.het_sau_gio + ' giờ.';
      $('duong-dan').textContent = location.origin + tl.d.duong_dan;
      $('khung-duong-dan').hidden = false;
      await xem();
      $('khung-duong-dan').scrollIntoView({block: 'nearest'});
    });
  });
  $('nut-chep').addEventListener('click', () => chep($('duong-dan').textContent, $('nut-chep')));
  $('nut-xong').addEventListener('click', () => { $('khung-duong-dan').hidden = true; $('duong-dan').textContent = ''; });
}

khoiDau();
