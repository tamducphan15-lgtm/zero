"""gh giả: đề xuất gộp nằm trong tệp gh.json cạnh kho trần, bản đang kiểm là đầu nhánh thật trong kho đó."""
import json
import subprocess
import sys
from pathlib import Path

goc, co = Path(sys.argv[1]), sys.argv[2:]
so = goc / "gh.json"
d = json.loads(so.read_text("utf-8")) if so.exists() else {}
(goc / "gh.log").open("a", encoding="utf-8").write(" ".join(co).split("\n")[0] + "\n")
if co[:2] == ["pr", "create"]:
    d |= {"nhanh": co[co.index("--head") + 1], "goc": co[co.index("--base") + 1], "ket": d.get("ket", ["FAILURE", "SUCCESS"]), "pr": "OPEN"}
    print("https://github.com/thu/kho/pull/7")
elif co[:2] == ["pr", "view"]:
    ma = subprocess.run(["git", "--git-dir", str(goc / "xa.git"), "rev-parse", d["nhanh"]], capture_output=True, text=True).stdout.strip()
    d.setdefault("thay", [])
    if ma not in d["thay"]:
        d["thay"].append(ma)
    ket = d["ket"][min(d["thay"].index(ma), len(d["ket"]) - 1)]
    print(json.dumps({"state": d["pr"], "headRefOid": ma, "statusCheckRollup": [{"name": "bai kiem", "status": "COMPLETED", "conclusion": ket, "detailsUrl": "https://github.com/thu/kho/actions/runs/55/job/1"}]}))
elif co[:3] == ["run", "view", "55"]:
    print("AssertionError: tong(2, 3) ra 6, phai la 5")
elif co[:2] == ["pr", "merge"]:
    d["pr"] = "MERGED"
so.write_text(json.dumps(d), "utf-8")
