"""Mục tiêu (/goal): Zero làm tới khi đạt. Người đặt tiêu chí, mỗi vòng xong có một phiên riêng, chỉ đọc, mở kết quả thật ra chấm từng tiêu chí; chưa đạt thì làm tiếp trong cùng phiên.
Dừng khi đạt, hết số vòng hay hết ngân sách. Tất cả nằm trong một câu trả lời, nên Dừng, xem tiếp, thử lại đều như mọi câu khác. Vòng nào đạt gì do code ghi, model đang làm không tự báo đạt."""
import json
import re
import time
import unicodedata

from fastapi import APIRouter, Body, Depends

from .. import bao, hoi_thoai, kho, luot, nhat_ky
from ..duong import ai, bo
from ..loi import Loi
from . import quy_trinh

VONG, VONG_TOI_DA, BAO_KHI_QUA = 5, 20, 120
router = APIRouter()
DAU = """\
[Đây là mục tiêu phải đạt, không phải một câu hỏi. Đạt khi đủ mọi tiêu chí dưới đây, do người dùng đặt: không được sửa, bớt hay hiểu nhẹ đi.
{tieu_chi}
Làm cho tới khi chính bạn mở kết quả ra kiểm và thấy đủ từng tiêu chí, rồi mới trả lời. Sau đó một người kiểm riêng sẽ mở kết quả chấm lại; chưa đạt thì bạn được làm tiếp. Trong câu trả lời nói kết quả nằm ở đâu, tiêu chí nào chưa đạt thì nói thẳng.
Có tiêu chí mà bạn thấy không thể đạt được thì vẫn làm phần còn lại, và nói rõ vì sao.]
"""
TRUOC = "[Mục tiêu này đã làm {vong} vòng ở câu trước mà chưa đạt. Người kiểm nói:\n{sai}\nLàm tiếp từ chỗ đó, giữ phần đã đạt.]\n"
VONG_MOI = """\
[Vòng {vong} trên {toi_da}. Người dùng không thấy tin này. Người kiểm đã mở kết quả ra chấm, còn các tiêu chí CHƯA ĐẠT:
{sai}
Sửa đúng những chỗ đó bằng công cụ, giữ phần đã đạt, thứ đã gửi thì không gửi lại. Tự kiểm lại, rồi viết lại trọn câu trả lời, không nhắc tới người kiểm hay số vòng.{doi_cach}]"""
DOI_CACH = "\nTiêu chí này trượt hai vòng liền: đừng lặp lại cách cũ, tìm nguyên nhân gốc rồi đổi cách."


# ---------- đọc lời đặt mục tiêu ----------
def doc(chu: str) -> dict:
    """Dòng đầu là việc, mỗi dòng gạch đầu dòng là một tiêu chí. "tối đa 3 vòng", "ngân sách 2 đô" đứng ở đâu cũng được."""
    viec, tieu_chi, vong, tien = [], [], VONG, 0.0
    for d in chu.strip().splitlines():
        if m := re.search(r"tối đa\s+(\d+)\s+vòng", d, re.I):
            vong, d = int(m[1]), d.replace(m[0], "")
        if m := re.search(r"ngân sách\s+\$?(\d+(?:[.,]\d+)?)\s*(?:\$|đô(?:\s*la)?|usd)?", d, re.I):
            tien, d = float(m[1].replace(",", ".")), d.replace(m[0], "")
        d = d.strip(" ,;.") if re.fullmatch(r"[\s,;.]*", d) else d.strip()
        if m := re.match(r"(?:[-*•]|\d+[.)])\s+(.+)", d):
            tieu_chi.append(m[1].strip())
        elif d and not re.fullmatch(r"(?:đạt khi|tiêu chí)\s*:?", d, re.I):
            viec.append(d.rstrip(","))
    return chuan({"viec": "\n".join(viec), "tieu_chi": tieu_chi, "vong": vong, "ngan_sach": tien})


def chuan(d: dict) -> dict:
    tc = [str(t).strip()[:400] for t in d.get("tieu_chi") or [] if str(t).strip()][:10]
    return {"viec": str(d.get("viec") or "").strip(), "tieu_chi": tc, "vong": min(max(int(d.get("vong") or VONG), 1), VONG_TOI_DA), "ngan_sach": max(float(d.get("ngan_sach") or 0), 0)}


def cau(d: dict) -> str:
    """Câu hiện trong cuộc trò chuyện, cũng là câu model đọc."""
    return f"{d['viec']}\n\nĐạt khi:\n" + "\n".join(f"- {t}" for t in d["tieu_chi"])


@router.post("/api/lenh/goal")
def _doc(chu: str = Body(embed=True), _: dict = Depends(ai)):
    return doc(chu)


# ---------- trong lượt ----------
def _dat_ra(l) -> dict | None:
    lenh = (json.loads(l.hoi["vet"]).get("trang") or {}).get("lenh") or {} if l.hoi else {}
    d = chuan(lenh) if lenh.get("ma") == "goal" else None
    return {**d, "truoc": lenh.get("truoc", "")} if d and d["tieu_chi"] else None


def _cua_tin(bo_nao: str, dk: str, *tham) -> dict | None:
    t = kho.mot(bo_nao, f"SELECT vet FROM tin WHERE {dk} AND vet ->> '$.mang.dich' IS NOT NULL ORDER BY so DESC LIMIT 1", *tham)
    return t and json.loads(t["vet"])["mang"]["dich"]


def _ke(tieu_chi: list[str]) -> str:
    return "\n".join(f"{i}. {t}" for i, t in enumerate(tieu_chi, 1))


def _sai(d: dict) -> str:
    return "\n".join(f"{i}. {t}\n   {k['vi_sao']}" for i, (t, k) in enumerate(zip(d["tieu_chi"], d["lan"][-1]["ket"]), 1) if not k["dat"]) if d["lan"] else "(chưa kịp chấm vòng nào)"


def kem_cau(l) -> str:
    d = _dat_ra(l)
    if not d:
        return ""
    cu = _cua_tin(l.bo_nao, "ma=? AND hoi_thoai=?", d["truoc"], l.hoi_thoai) if d["truoc"] else _cua_tin(l.bo_nao, "tra_loi_cho=? AND ma<>?", l.hoi["ma"], l.ma)
    l.ke("dich", {"viec": d["viec"], "tieu_chi": d["tieu_chi"], "vong": 1, "toi_da": d["vong"], "ngan_sach": d["ngan_sach"], "tien": 0, "trang_thai": "lam", "lan": cu["lan"][-1:] if cu else []})
    return DAU.format(tieu_chi=_ke(d["tieu_chi"])) + (TRUOC.format(vong=cu["vong"], sai=_sai(cu)) if cu and cu["lan"] else "")


async def _cham(l, d: dict) -> list[dict]:
    """Người kiểm: một phiên sạch, chỉ đọc, không thấy mạch làm việc, chỉ thấy việc được giao, bài làm và các bước đã chạy."""
    buoc = "\n".join(f"- {b['nhan']} [{'xong' if b['trang_thai'] == 'xong' else 'KHÔNG xong'}]" for b in list(l.buoc.values())[-40:])
    vao = quy_trinh.KIEM.format(ten="Mục tiêu", thu=d["vong"], tong=d["toi_da"], buoc="chấm kết quả", nguoi=l.nguoi["ten"], giao=d["viec"], can_co=_ke(d["tieu_chi"]),
                                phieu=f"# Kết quả các bước trước\n{l.chu.strip()}\n\nCác bước người làm đã chạy:\n{buoc or '(không chạy bước nào)'}")
    t = await luot.giao(l.bo_nao, l.nguoi, vao, ten=f"Kiểm vòng {d['vong']}: {hoi_thoai.ten_tu_cau(d['viec'])}", quyen="doc", phong=l.phong, cac_cg=l.cac_cg)
    if t["trang_thai"] != "xong":
        raise Loi(t["loi"] or "Người kiểm bị dừng.")
    d["tien"] = round(d["tien"] + (json.loads(kho.mot(l.bo_nao, "SELECT vet FROM tin WHERE ma=?", t["ma"])["vet"]).get("tien") or 0), 4)
    cham = {int(i): (k.upper() == "ĐẠT", vi.replace("`", "").strip()) for i, k, vi in quy_trinh._DONG_CHAM.findall(unicodedata.normalize("NFC", t["chu"]))}
    return [{"dat": cham.get(i, (False, ""))[0], "vi_sao": cham.get(i, (False, "Người kiểm không nói gì về tiêu chí này."))[1]} for i in range(1, len(d["tieu_chi"]) + 1)]


async def truoc_giao(l) -> None:
    d = l.vet.get("mang", {}).get("dich")
    if not d or l.thu:
        return
    d, tien_kiem = json.loads(json.dumps(d)), 0.0

    def ghi(**moi) -> None:
        d.update(moi, tien=round((l.vet.get("tien") or 0) + tien_kiem, 4))
        l.ke("dich", json.loads(json.dumps(d)))
    try:
        while True:
            ghi(trang_thai="kiem")
            d["tien"] = 0
            ket = await _cham(l, d)
            tien_kiem += d["tien"]
            truoc, d["lan"] = d["lan"], [*d["lan"], {"vong": d["vong"], "ket": ket}]
            ghi()
            if all(k["dat"] for k in ket):
                return ghi(trang_thai="dat")
            if d["vong"] >= d["toi_da"]:
                return ghi(trang_thai="het_vong")
            if d["ngan_sach"] and d["tien"] >= d["ngan_sach"]:
                return ghi(trang_thai="het_tien")
            ghi(trang_thai="lam", vong=d["vong"] + 1)
            lai = truoc and any(not a["dat"] and not b["dat"] for a, b in zip(truoc[-1]["ket"], ket))
            cu, yc = l.chu, luot.yeu_cau(l, VONG_MOI.format(vong=d["vong"], toi_da=d["toi_da"], sai=_sai(d), doi_cach=DOI_CACH if lai else ""), kho.mot(l.bo_nao, "SELECT phien FROM hoi_thoai WHERE ma=?", l.hoi_thoai)["phien"])
            yc.ke = lambda: luot.ke_ca_luot(l)
            try:
                await luot.nghe_claude(l, yc)
            finally:
                l.chu = l.chu if l.chu.strip() else cu
    except Loi as e:
        nhat_ky.ghi(l.bo_nao, "Mục tiêu dừng giữa chừng", f"{l.ma}: {e.loi}", loi=True)
        ghi(trang_thai="hong", loi=e.loi)


KET = {"dat": "Đã đạt", "het_vong": "Hết số vòng mà chưa đạt", "het_tien": "Hết ngân sách mà chưa đạt", "hong": "Dừng giữa chừng"}


def tom_tat(d: dict) -> str:
    """Một dòng do code viết, cho nơi không vẽ được thẻ."""
    dat = sum(k["dat"] for k in d["lan"][-1]["ket"]) if d["lan"] else 0
    return f"{KET.get(d['trang_thai'], 'Chưa xong')}: {dat} trên {len(d['tieu_chi'])} tiêu chí, {d['vong']} vòng."


def sau_luot(l, trang_thai: str) -> None:
    d = l.vet.get("mang", {}).get("dich")
    if d and trang_thai == "xong" and not l.nen and not l.tg and time.monotonic() - l.bat_dau > BAO_KHI_QUA:
        bao.gui(l.bo_nao, l.nguoi["ma"], "ket_qua", f"Mục tiêu: {hoi_thoai.ten_tu_cau(d['viec'])}", tom_tat(d), hoi_thoai=l.hoi_thoai, tin=l.ma)


@router.post("/api/dich/{tin}/tiep")
async def _tiep(tin: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Chưa đạt mà đã dừng: thêm một lượt vòng nữa, làm tiếp từ lời người kiểm."""
    t = hoi_thoai.lay_tin(b, n["ma"], tin)
    d = json.loads(t["vet"]).get("mang", {}).get("dich")
    if not d or t["trang_thai"] == "dang" or d["trang_thai"] == "dat":
        raise Loi("Mục tiêu này đang chạy hoặc đã đạt.", ma=409)
    lenh = {"ma": "goal", "viec": d["viec"], "tieu_chi": d["tieu_chi"], "vong": d["toi_da"], "ngan_sach": d["ngan_sach"], "truoc": tin}
    return await luot.gui(b, n, t["hoi_thoai"], f"Làm tiếp mục tiêu này, thêm {d['toi_da']} vòng", [], trang={"lenh": lenh})
