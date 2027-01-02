// Nhân vật của Zero: quả trứng của logo đã nở. Mỗi người một bạn: loài, màu, đồ đeo, món ở cạnh, hoa văn vỏ, tính nết. Hình tạc 3D rồi kết xuất sẵn bằng dung/tac_nhan_vat.py, nên máy yếu cũng mượt.
export const LOAI = { ga: "Gà con", meo: "Mèo", gau: "Gấu", cao: "Cáo", tho: "Thỏ", cu: "Cú", rong: "Rồng con", may: "Người máy", chuot: "Chuột", trau: "Trâu", ho: "Hổ", ran: "Rắn", ngua: "Ngựa", de: "Dê", khi: "Khỉ", cho: "Chó", heo: "Heo" };
export const MAU = { cam: "#FF8A3C", kem: "#D9B98A", bien: "#4BA3F0", la: "#55BE66", hong: "#FF86A4", tim: "#9A74EA", nang: "#E5A21F", ngoc: "#2FB3A7" }; // màu đại diện, cho thứ vẽ bằng canvas hay 3D
export const DO = { khong: "Không đeo gì", kinh: "Kính", tai_nghe: "Tai nghe", no: "Nơ", mu: "Mũ len", hoa: "Bông hoa", non_la: "Nón lá", dau_bep: "Mũ đầu bếp", bao_ho: "Mũ bảo hộ", kinh_ram: "Kính râm", vuong_mien: "Vương miện", tot_nghiep: "Mũ tốt nghiệp" };
const MU = ["mu", "non_la", "dau_bep", "bao_ho", "vuong_mien", "tot_nghiep"]; // đội một chiếc thôi
const LOP = ["kinh", "tai_nghe", "kinh_ram", ...MU, "no", "hoa"]; // thứ nào đè lên thứ nào
// Đeo nhiều thứ một lúc: "kinh,mu". Đọc ra danh sách theo thứ tự vẽ, bỏ thứ không có hình
export const cacDo = (deo) => LOP.filter((d) => (deo || "").split(",").includes(d));
export const cacMon = (mon) => (mon || "").split(",").filter((m) => m in MON && m !== "khong").slice(0, 2);
// Bật tắt một thứ trong danh sách. Mũ mới thay mũ cũ, món thứ ba đẩy món đầu ra
export function batTat(muc, gia, m) {
  const ds = (gia || "").split(",").filter((x) => x && x !== "khong");
  if (m === "khong") return "khong";
  if (ds.includes(m)) return ds.filter((x) => x !== m).join(",") || "khong";
  return [...ds.filter((x) => !(MU.includes(m) && MU.includes(x))), m].slice(muc === "lv_mon" ? -2 : -6).join(",");
}
export const MON = { khong: "Không có gì", lap_top: "Máy tính xách tay", may_tinh: "Máy tính bỏ túi", ca_phe: "Cà phê", sach: "Sách", ong_nghe: "Ống nghe", co_le: "Cờ lê", may_anh: "Máy ảnh", dan: "Đàn guitar", bong: "Bóng đá", cay: "Chậu cây", dao: "Cành đào", to_pho: "Tô phở", chao: "Chảo trứng", mic: "Micro" };
export const VO = { tron: "Trơn", sao: "Ngôi sao", soc: "Sọc", hoa: "Hoa", tim: "Trái tim", song: "Sóng nước", trong_dong: "Trống đồng" };
export const TINH = { diu: "Dịu dàng", vui: "Vui nhộn", nghich: "Tinh nghịch", diem: "Điềm đạm" };
// Con giáp theo năm sinh dương lịch. Sinh trước Tết thì thuộc năm liền trước
const GIAP = [["chuot", "Tý"], ["trau", "Sửu"], ["ho", "Dần"], ["meo", "Mão"], ["rong", "Thìn"], ["ran", "Tỵ"], ["ngua", "Ngọ"], ["de", "Mùi"], ["khi", "Thân"], ["ga", "Dậu"], ["cho", "Tuất"], ["heo", "Hợi"]];
export const conGiap = (nam) => GIAP[(nam - 4) % 12];
// Nghề: [nhãn, đồ đeo, món, chữ nhận ra nghề trong tên]
export const NGHE = {
  so_sach: ["Kế toán, tài chính", "kinh", "may_tinh,ca_phe", /kế toán|tài chính|thuế|sổ sách|thủ quỹ|kiểm toán|lương/i], van_phong: ["Văn phòng, hành chính", "khong", "lap_top", /hành chính|văn phòng|thư ký|trợ lý|nhân sự|dữ liệu|phân tích/i],
  ban_hang: ["Bán hàng, chăm khách", "tai_nghe", "ca_phe", /bán hàng|chăm|khách|tư vấn|sale|tổng đài/i], y_te: ["Y tế, sức khoẻ", "khong", "ong_nghe", /y tế|bác sĩ|dược|sức kho|phòng khám|điều dưỡng/i],
  day_hoc: ["Dạy học, nghiên cứu", "kinh,tot_nghiep", "sach", /giáo viên|dạy|gia sư|đào tạo|nghiên cứu|luật|pháp|biên tập|viết/i], bep: ["Bếp, quán ăn", "dau_bep", "to_pho,chao", /bếp|quán|nhà hàng|món|pha chế|cà phê/i],
  phan_mem: ["Phần mềm, công nghệ", "tai_nghe", "lap_top", /phần mềm|lập trình|code|developer|software|công nghệ|it\b/i],
  ky_thuat: ["Kỹ thuật, công trình", "bao_ho", "co_le", /kỹ thuật|công trình|xây|sửa|kho|vận hành|sản xuất|máy móc/i], sang_tao: ["Thiết kế, chụp ảnh", "kinh_ram", "may_anh", /thiết kế|ảnh|video|nội dung|marketing|truyền thông|quảng cáo/i],
  vuon: ["Trồng trọt, làm vườn", "non_la", "cay", /vườn|nông|trồng|cây|hoa/i], nhac: ["Âm nhạc, biểu diễn", "kinh_ram", "dan,mic", /nhạc|biểu diễn|sự kiện/i], the_thao: ["Thể thao", "mu", "bong", /thể thao|huấn luyện|gym/i],
};
export const theoTen = (ten) => { const n = Object.values(NGHE).find((x) => x[3].test(ten || "")); return n ? { deo: n[1], mon: n[2] } : {}; };
export const TAM = ["ranh", "nghi", "lam", "can", "xong", "loi", "khuya"]; // thêm `chop`: lúc rảnh chớp mắt
export const RONG = 316, CAO = 395; // cỡ một tấm hình
const DAU = [44, 22, 228, 236]; // khung cắt sát mặt cho cỡ nhỏ: [x, y, rộng, cao]

export const hinhNV = (loai, mau, tam) => `/web/anh/nv/${loai}-${mau}-${tam}.webp`;
export const hinhDo = (loai, deo, tam) => (`/web/anh/nv/${loai}-${deo}-${tam === "chop" ? "ranh" : tam}.webp`);
export const hinhVo = (vo, tam) => (vo && vo !== "tron" ? `/web/anh/nv/vo-${vo}-${tam === "chop" ? "ranh" : tam}.webp` : "");
export const hinhMon = (mon) => `/web/anh/nv/mon-${mon}.webp`;
export const khung = (co) => (co < 44 ? DAU : [0, 0, RONG, CAO]);

// Dấu hiệu quanh đầu, để đứng xa cũng biết Zero đang thế nào. Cỡ nhỏ thì thôi, nét mặt đã nói
const sao = (x, y, r, m) => `<path transform="translate(${x} ${y}) scale(${r})" d="M0-5C.7-1.2 1.2-.7 5 0 1.2.7.7 1.2 0 5-.7 1.2-1.2.7-5 0-1.2-.7-.7-1.2 0-5Z" fill="${m}"/>`;
const z = (x, y, co) => `<text x="${x}" y="${y}" font-family="'Be Vietnam Pro',system-ui,sans-serif" font-weight="800" font-size="${co}" fill="#7C6BD6" stroke="#fff" stroke-width="7" paint-order="stroke" stroke-linejoin="round">z</text>`;
export const DAU_HIEU = {
  nghi: [0, 1, 2].map((k) => `<circle class="nv-cham" cx="${262 + k * 17}" cy="${74 - k * 21}" r="${6 + k * 3}" fill="#fff" stroke="#B9AFA2" stroke-width="3.5"/>`).join(""),
  can: `<g class="nv-goi" transform="translate(52 44) rotate(-10)"><rect x="-21" y="-30" width="42" height="52" rx="19" fill="#F0415B"/><path d="M-7 19-4 36 12 17Z" fill="#F0415B"/><path d="M0-18V-1" stroke="#fff" stroke-width="8.500" stroke-linecap="round"/><circle cy="12" r="5" fill="#fff"/></g>`.replace("8.500", "8.5"),
  xong: sao(40, 62, 4, "#FFC531") + sao(286, 46, 5, "#FFC531") + sao(252, 14, 2.6, "#FF8FA3") + sao(72, 18, 2.4, "#6FD3C4"),
  khuya: z(250, 62, 40) + z(284, 32, 28),
};
