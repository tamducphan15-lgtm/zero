// Trang chủ: chưa vào thì dẫn sang trang đăng nhập; vào rồi thì hiện tên theo sổ và lối sang trang tài khoản.
import {$, CAP, DUONG_DANG_NHAP, goi, tao} from '/trang/dang-nhap/goi.js';

const toi = await goi('GET', '/tai-khoan/toi');
const o = $('chao');
if (toi.ma === 200 && o) {
  const ten = toi.d.ten ? ' ' + toi.d.ten : '';
  o.textContent = 'Xin chào' + ten + '. Anh chị đang vào với cấp ' + (CAP[toi.d.cap] || toi.d.cap) + '. ';
  const tk = tao('a', '', 'Tài khoản');
  tk.href = '/tai-khoan';
  const tb = tao('a', '', 'Thiết bị');
  tb.href = '/thiet-bi';
  o.append(tk, ' · ', tb);
} else if (toi.ma !== 0) {
  location.replace(DUONG_DANG_NHAP);
}
