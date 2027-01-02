"""Nút "Lưu thành Word" dưới câu trả lời: chép nguyên câu đó thành tệp .docx trong mảng việc của cuộc, không gọi model. Tệp thành một thẻ của câu trả lời, y như tệp Zero làm ra trong lượt."""

import json
import re
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import chu_nha, ghi_vp, hoi_thoai, hop_nha, kho
from ..duong import ai, bo
from ..loi import Loi
from . import mang_viec, ten_mang, tep, thu_muc

router = APIRouter()
CHUNG = "Lưu từ trò chuyện"


def _viec(bo_nao: str, nha: Path, tin: dict) -> str:
    """Mảng việc mà cuộc này động tới gần nhất, tính tới câu đang lưu. Không có thì vào một mảng chung, vì tệp không được nằm thẳng trong `_du-an/`."""
    for t in kho.doc(bo_nao, "SELECT vet, cac_buoc FROM tin WHERE hoi_thoai=? AND so<=? ORDER BY so DESC", tin["hoi_thoai"], tin["so"]):
        noi = json.dumps([json.loads(t["vet"]), json.loads(t["cac_buoc"])], ensure_ascii=False).replace("\\\\", "/")
        for ma in reversed(re.findall(r'_du-an/([^/"<>:|?*\\]+)/', noi)):
            if (nha / "cong-viec" / "_du-an" / ma).is_dir():
                return f"_du-an/{ma}"
    co = next((d for d, t in ten_mang.ten_cho(kho.that(nha / "cong-viec")).items() if t == CHUNG), "")
    return co or mang_viec.tao(CHUNG, "câu trả lời lưu thành Word mà chưa thuộc việc nào", nha, bo_nao)["duong"]


def _ten(chu: str, cuoc: str) -> str:
    dau = m[1] if (m := re.search(r"(?m)^#{1,6}\s+(.+)$", chu)) else cuoc
    dau = " ".join(re.sub(r'[<>:"/\\|?*\x00-\x1f*_`#]+', " ", dau).split())
    return (dau[:61].rsplit(" ", 1)[0] if len(dau) > 60 else dau).strip(" .") or "Câu trả lời"


def _cho_word(chu: str) -> str:
    """Bỏ thứ chỉ có nghĩa trên trang: rào khối mã, và liên kết tới tệp trong thư mục trợ lý (giữ lại chữ của nó)."""
    chu = re.sub(r"(?m)^\s*(`{3,}|~{3,}).*$", "", chu)
    return re.sub(r"\[([^\]]+)\]\((?!https?:|mailto:|tel:)[^)]*\)", r"\1", chu)


@router.post("/api/tin/{ma}/word")
def luu(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    tin = hoi_thoai.lay_tin(b, n["ma"], ma)
    if tin["vai"] != "zero" or tin["trang_thai"] == "dang" or not tin["chu"].strip():
        raise Loi("Câu này chưa có gì để lưu.")
    nha = thu_muc.nha(b)
    goc = nha / "cong-viec"
    with tep._sua(b):
        mang = json.loads(kho.mot(b, "SELECT vet FROM tin WHERE ma=?", ma)["vet"]).get("mang", {})
        co = mang.get("tep", [])
        cu = next((x["duong"] for x in co if x.get("word") and (goc / x["duong"]).is_file()), "")
        if not cu:
            viec = _viec(b, nha, tin)
            p = tep._khong_trung(
                hop_nha.that(nha, f"{viec}/{_ten(tin['chu'], hoi_thoai.lay(b, n['ma'], tin['hoi_thoai'])['ten'])}.docx", ghi=True)
            )
            chu_nha.cua(nha).chup("lưu câu trả lời thành Word trên trang")
            ghi_vp.ghi_van_ban(kho.that(goc), p, _cho_word(tin["chu"]))
            cu = p.relative_to(kho.that(goc)).as_posix()
            kho.ghi(
                b,
                "UPDATE tin SET vet=json_set(vet, '$.mang', json(?)) WHERE ma=?",
                json.dumps({**mang, "tep": [*co, {"duong": cu, "moi": True, "word": True}]}, ensure_ascii=False),
                ma,
            )
    return {"duong": cu, "viec": thu_muc.ten_mang((goc / cu).parent)}
