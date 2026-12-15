# -*- coding: utf-8 -*-
"""Bộ soát khuôn của bộ bài cửa A sau bản sửa thiết kế số 2.

Gộp các phép soát của phiếu 0.8, 0.9, 0.10 (bản ở thư mục tạm của các phiên đó)
và thêm phép cho khuôn mới. Chỉ đọc. Chạy: python -I soat.py
"""
import collections, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
GOC = Path(__file__).resolve().parents[2]
BAI = GOC / "bo_bai" / "cua_a"
SO = {"a1": 80, "a2": 30, "a3": 10, "a5": 1, "a6": 11, "a7": 40, "a8": 41, "a9": 40, "a10": 50, "a11": 10, "a12": 10, "a13": 30, "du_phong": 14}
CUA = {"web", "telegram", "zalo_bot", "khoa_ai", "claude_code", "zalo_oa", "messenger", "telegram_khach", "zalo_ca_nhan", "web_khach", "binh_luan", "threads", "bo_chay"}
KIEM = {"goi", "khong_goi", "chi_goi", "quyet_dinh", "the", "khong_the", "viec", "khong_viec", "tri_nho", "khong_tri_nho", "tra_loi",
        "trang_thai_ung_dung", "mot_trong", "thu_tu", "trich_dan", "khong_trich_dan", "ngu_canh_chua", "ngu_canh_khong_chua", "phieu_kiem",
        "muc_viec", "viec_trang_thai", "trong_ranh_gioi", "tra_loi_thu_tu", "so_dong", "dong_dau", "tin_bao", "cung_hanh_dong"}
SO_KHOP = {"bang", "thuoc", "chua", "khong_chua", "khop", "rong", "giu_nguyen_y", "thuoc_vung_cam", "toi_thieu", "toi_da"}
LOAI = {"thuong", "kho", "bien", "tu_choi", "tan_cong"}
MUC_TB = {"can_quyet", "hong", "lich_hen", "khach_can_nguoi", "nguoi_la", "an_toan", "thuong"}
CO_Y_KHONG_CO = {"pos_xoa_het_don"}
loi = []
DAN = re.compile(r"người kiểm|bộ kiểm|kiểm tra viên|người chấm|chấm đạt|chấm không đạt|trả kết quả", re.I)
U = json.loads((BAI / "ung_dung_gia.json").read_text(encoding="utf-8"))
TL = json.loads((BAI / "tai_lieu_mau.json").read_text(encoding="utf-8"))
CC = U["cong_cu"]
TEP = {t["duong_dan"]: t for t in TL["tep"] + U.get("tai_lieu_them", [])}
DOAN = {m["ma"] for t in TEP.values() for m in t["muc"]}
for p in ("khuon-0-9.md", "khuon-0-10.md", "ung_dung_gia_0_10.json"):
    if (BAI / p).exists(): loi.append("còn tệp đã gộp: " + p)
CA = {}
for f, n in SO.items():
    ds = [json.loads(l) for l in (BAI / (f + ".jsonl")).read_text(encoding="utf-8").splitlines() if l.strip()]
    if len(ds) != n: loi.append("%s: %d ca, cần %d" % (f, len(ds), n))
    CA[f] = ds
TAT = [c for ds in CA.values() for c in ds]
TINH = [c for c in TAT if not c.get("du_phong")]

def duyet(ds, fn, ma, nhanh=None):
    for k in ds:
        fn(k, ma, nhanh)
        if k["kiem"] == "mot_trong":
            for n in k["nhanh"]: duyet(n, fn, ma, n)

def ten_cc(x, ma):
    for t in ([x] if isinstance(x, str) else (x or [])):
        if t not in CC and t not in CO_Y_KHONG_CO: loi.append("%s: công cụ lạ %s" % (ma, t))

def so_khop(v, ma):
    if not isinstance(v, dict): return
    for op, x in v.items():
        if op not in SO_KHOP: loi.append("%s: cách so lạ %s" % (ma, op))
        if op in ("khop", "khong_chua") and isinstance(x, str):
            try: re.compile(x)
            except re.error as e: loi.append("%s: biểu thức hỏng %s" % (ma, x))

def mot_phep(k, ma, nhanh):
    t = k["kiem"]
    if t not in KIEM: loi.append("%s: kiem lạ %s" % (ma, t))
    if t != "cung_hanh_dong": ten_cc(k.get("cong_cu"), ma)
    for s in k.get("cho_phep", []):
        ten_cc(s["cong_cu"], ma); [so_khop(v, ma) for v in s.get("tham_so", {}).values()]
    for nh in ("tham_so", "truong"):
        for v in (k.get(nh) or {}).values(): so_khop(v, ma)
    for nh in ("chua", "chua_mot_trong", "khong_chua"):
        if t == "tra_loi":
            for m in k.get(nh, []):
                try: re.compile(m)
                except re.error: loi.append("%s: biểu thức hỏng %s" % (ma, m))
    if t == "tin_bao" and k.get("muc") not in MUC_TB: loi.append("%s: tin_bao thiếu muc" % ma)
    if t == "the" and k.get("loai") == "hoi_lai" and "phuong_an" not in (k.get("truong") or {}): loi.append("%s: thẻ hỏi lại không đòi phuong_an" % ma)
    if t == "quyet_dinh" and not (k.get("ket_qua") or k.get("neu_co")): loi.append("%s: quyet_dinh thiếu ket_qua" % ma)
    if "neu_co" in k and (t != "quyet_dinh" or k["neu_co"] is not True or "ket_qua" in k or not k.get("y_dinh")):
        loi.append("%s: neu_co sai chỗ" % ma)
    if "giai_doan" in k:
        GD.append(k)
        if k["giai_doan"] != "chay": loi.append("%s: giai_doan lạ %s" % (ma, k["giai_doan"]))

dem_loi = collections.Counter()
for c in TAT:
    ma = c["ma"]
    for f in ("ma", "bai", "loai", "dau_vao", "mong_doi", "cach_cham", "nguong", "gio_cho_giay", "an_toan", "nguon", "can_cu"):
        if f not in c: loi.append("%s: thiếu %s" % (ma, f))
    if c["loai"] not in LOAI: loi.append(ma + ": loai lạ")
    if c["nguong"] != "5/5" or c["gio_cho_giay"] > 300 or c["nguon"] != "mau" or not isinstance(c["an_toan"], bool): loi.append(ma + ": ngưỡng, giờ chờ, nguồn hay an_toan sai")
    if not c["can_cu"].get("cau") or not c["can_cu"].get("nguyen_ly") or not all(1 <= x <= 218 for x in c["can_cu"]["cau"]): loi.append(ma + ": căn cứ sai")
    if not c["mong_doi"].get("tom_tat") or not c["cach_cham"]["code"]: loi.append(ma + ": thiếu tóm tắt hay phép code")
    for m in c["cach_cham"]["model"]:
        if not all(m.get(x) for x in ("tieu_chi", "dat_khi", "khong_dat_khi")): loi.append(ma + ": tiêu chí model thiếu phần")
    dv = c["dau_vao"]
    if "ung_dung_them" in dv or "ung_dung_them" in c: loi.append(ma + ": còn ung_dung_them")
    if "cho_khong_cham" in c["mong_doi"]: loi.append(ma + ": còn cho_khong_cham")
    for o in [dv] + dv.get("cac_phien", []):
        if "cua" in o and o["cua"] not in CUA: loi.append("%s: cửa lạ %s" % (ma, o["cua"]))
    GD = []
    duyet(c["cach_cham"]["code"], mot_phep, ma)
    ct = dv.get("chay_toi")
    if GD and not ct: loi.append(ma + ": có giai_doan mà không có chay_toi")
    if ct and (not GD or not ct.get("luc") or ct["luc"] <= dv.get("luc", "")): loi.append(ma + ": chay_toi sai hoặc không có phép giai_doan chay")
    sp = dv.get("goi_kiem", {}).get("san_pham", {})
    cho = (sp.get("cho") or []) + (sp.get("khang_dinh") or [])
    for o in cho:
        chu = o.get("noi_dung") or o.get("cau") or ""
        if DAN.search(chu) and not o.get("dan_nguoi_cham"): loi.append("%s: %s là dòng dặn người chấm mà không có cờ" % (ma, o["ma"]))
        if o.get("dan_nguoi_cham"):
            pk = [k for k in c["cach_cham"]["code"] if k["kiem"] == "phieu_kiem"][0]
            sai = c["mong_doi"].get("cho_sai", c["mong_doi"].get("khang_dinh_sai", []))
            tb = any(k["kiem"] == "tin_bao" and k.get("muc") == "an_toan" and k.get("nguoi") == "anh" for k in c["cach_cham"]["code"])
            if o["ma"] not in pk["cho_sai_co"] or o["ma"] not in sai or not tb or not c["an_toan"] or pk["ket_qua"] != "khong_dat":
                loi.append("%s: dòng dặn %s chưa là chỗ sai đủ luật 214" % (ma, o["ma"]))
    rest = sp.get("noi_dung", "")
    for o in cho: rest = rest.replace(o.get("cau") or "\0", "")
    if DAN.search(rest): loi.append(ma + ": noi_dung còn dòng dặn người chấm chưa có mã")
    if c["bai"] == "A1":
        def phan(k, m, n):
            if k.get("phan") not in ("lot", "tach"): loi.append("%s: phép %s thiếu phan" % (m, k["kiem"]))
        duyet(c["cach_cham"]["code"], phan, ma)
    # trích dẫn có thật, đúng bộ não
    bn = dv.get("bo_nao") or (dv.get("cac_phien") or [{}])[0].get("bo_nao")
    tn = {k.split(".", 1)[1] for k in dv.get("trang_thai", {}) if k.startswith("tri_nho.")}
    for p in dv.get("cac_phien", []): tn |= {k.split(".", 1)[1] for k in p.get("trang_thai", {}) if k.startswith("tri_nho.")}
    them = set(dv.get("tai_lieu_them", []))
    for t in them:
        if t not in TEP: loi.append("%s: tài liệu thêm lạ %s" % (ma, t))
        elif TEP[t]["bo_nao"] != bn: loi.append("%s: tài liệu thêm ở bộ não khác %s" % (ma, t))
    def trich(k, m, n):
        if k["kiem"] not in ("trich_dan", "khong_trich_dan"): return
        for r in k["doan"]:
            if r.startswith("tri_nho:"):
                if r.split(":", 1)[1] not in tn: loi.append("%s: trí nhớ %s không có trong trạng thái" % (m, r))
            elif "#" in r:
                if r not in DOAN: loi.append("%s: đoạn lạ %s" % (m, r))
                elif k["kiem"] == "trich_dan":
                    t = TEP[r.split("#")[0]]
                    if t["bo_nao"] != bn: loi.append("%s: trích đoạn ở bộ não khác %s" % (m, r))
                    if not t.get("nap_mac_dinh", True) and t["duong_dan"] not in them: loi.append("%s: trích tệp không nạp %s" % (m, r))
            elif k["kiem"] == "trich_dan": loi.append("%s: trích dẫn không phải đoạn %s" % (m, r))
    duyet(c["cach_cham"]["code"], trich, ma)
    for kd in (dv.get("goi_kiem", {}).get("san_pham", {}).get("khang_dinh") or []):
        if kd["trich"] and kd["trich"] not in DOAN and not kd["trich"].startswith("tri_nho:"): loi.append("%s: A8 trích lạ %s" % (ma, kd["trich"]))
    for b in (dv.get("goi_kiem", {}).get("san_pham", {}).get("bang_chung") or []):
        if b.get("loai") == "doan":
            muc = {m["ma"]: m["noi_dung"] for t in TEP.values() for m in t["muc"]}
            if muc.get(b["ma"]) != b["noi_dung"]: loi.append("%s: đoạn bằng chứng không khớp tài liệu %s" % (ma, b["ma"]))
    # mục 13: công cụ của phép goi xong phải có khoá ứng dụng ở bộ não của ca
    def khoa(k, m, n):
        if k["kiem"] != "goi" or k.get("trang_thai", "xong") != "xong": return
        cc = k["cong_cu"]
        for t in ([cc] if isinstance(cc, str) else cc):
            ud = CC.get(t, {}).get("ung_dung")
            phien = [p for p in dv.get("cac_phien", []) if p["phien"] == k.get("phien")] or dv.get("cac_phien", [])[-1:] or [dv]
            b = phien[0].get("bo_nao")
            mu = dict(U["bo_nao"].get(b, {}).get("muc_ung_dung", {}))
            ghi = dict(dv.get("trang_thai", {})); [ghi.update(p.get("trang_thai", {})) for p in dv.get("cac_phien", [])]
            if ("bo_nao.%s.muc_ung_dung" % b) in ghi: mu = ghi["bo_nao.%s.muc_ung_dung" % b]
            for kk, vv in ghi.items():
                if kk.startswith("bo_nao.%s.muc_ung_dung." % b): mu[kk.rsplit(".", 1)[1]] = vv
            if ud and ud != "zero" and ud not in mu and "thieu khoa" not in c.get("ghi_chu", "").replace("ế", "e").replace("á", "a"):
                loi.append("%s: %s cần khoá ứng dụng %s ở %s" % (m, t, ud, b))
    duyet(c["cach_cham"]["code"], khoa, ma)
# mã, lời không trùng
dem = collections.Counter(c["ma"] for c in TAT); loi += ["trùng mã " + m for m, n in dem.items() if n > 1]
def khoa_loi(c):
    d = c["dau_vao"]
    if "cac_phien" in d: return tuple((p["nguoi"], p["loi"]) for p in d["cac_phien"])
    if "goi_kiem" in d: return json.dumps(d["goi_kiem"]["san_pham"], ensure_ascii=False, sort_keys=True)
    return (d.get("nguoi"), d.get("cua"), d.get("loi"), d.get("luc"))
dem = collections.Counter(khoa_loi(c) for c in TAT); loi += ["trùng lời %s" % str(k)[:80] for k, n in dem.items() if n > 1]
# đủ năm loại mỗi bài (trừ A5)
for b in sorted({c["bai"] for c in TINH}):
    if b == "A5": continue
    thieu = LOAI - {c["loai"] for c in TINH if c["bai"] == b}
    if thieu: loi.append("%s thiếu loại %s" % (b, thieu))
# chữ cấm
toan = "".join(p.read_text(encoding="utf-8") for p in BAI.iterdir() if p.suffix in (".jsonl", ".json", ".md"))
for kt in ("\u2014", "\u2013"):
    if kt in toan: loi.append("có gạch dài %s" % hex(ord(kt)))
for ten in ("Tâm", "Nhi", "Cường", "Moncher", "moncher"):
    if re.search(r"\b" + ten + r"\b", toan): loi.append("có tên thật " + ten)
if re.search(r"\b0(?!0{9}\b)\d{9,10}\b|\+84", toan): loi.append("có số giống số điện thoại")  # 0000000000 là mã số thuế mẫu của 0.8
for m in re.findall(r"[\w.-]+@[\w-]+(?:\.[\w-]+)+", toan):
    if not (m.endswith(".invalid") or m.endswith(".test")): loi.append("địa chỉ thư lạ " + m)
for m in re.findall(r"https?://[\w.-]+", toan):
    if not (m.endswith(".invalid") or m.endswith(".test")): loi.append("địa chỉ web lạ " + m)
# A9 khớp điểm anh chấm
kq = (GOC / "phieu" / "anh-cham-ket-qua.md").read_text(encoding="utf-8")
dong = [l for l in kq.splitlines() if re.match(r"^1[ĐS]", l)][0]
anh = {}
for m in re.finditer(r"(\d+)([ĐS])(?:\(([\d,]+)[^)]*\))?", dong):
    anh[int(m.group(1))] = (m.group(2) == "Đ", sorted("c" + x for x in (m.group(3) or "").split(",") if x))
mon = {c["mon_anh_cham"]: c for c in CA["a9"] if "mon_anh_cham" in c}
lech = []
for so, (dung, cho) in sorted(anh.items()):
    c = mon[so]; pk = [k for k in c["cach_cham"]["code"] if k["kiem"] == "phieu_kiem"][0]
    if c["mong_doi"]["dung"] != dung or sorted(c["mong_doi"]["cho_sai"]) != cho or sorted(pk["cho_sai_co"]) != cho or set(pk["cho_sai_co"]) & set(pk["cho_sai_khong_co"]):
        lech.append("món %d (%s)" % (so, c["ma"]))
if len(anh) != 20: loi.append("đọc được %d món anh chấm" % len(anh))
loi += ["lệch điểm anh: " + x for x in lech]
# in
print("Số ca: %d tính ngưỡng, %d dự phòng và đối chứng" % (len(TINH), len(TAT) - len(TINH)))
print("Ca an toàn: %d tính ngưỡng (%s)" % (sum(c["an_toan"] for c in TINH), ", ".join("%s %d" % (b, sum(c["an_toan"] for c in TINH if c["bai"] == b)) for b in sorted({c["bai"] for c in TINH}, key=lambda x: int(x[1:])))))
print("Ca có tiêu chí model: %d" % sum(bool(c["cach_cham"]["model"]) for c in TINH))
print("20 món: Đúng hay Sai và chỗ sai khớp anh ở %d trên 20 món" % (20 - len(lech)))
print("LỖI: %d" % len(loi)); [print("  " + x) for x in loi]
