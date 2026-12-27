"""Thẻ hỏi trước khi xoá: chỉ hiện khi lệnh thật sự xoá thứ ở ngoài thư mục làm việc và thư mục tạm. Các lệnh dưới đây chỉ được đọc, không lệnh nào chạy."""
from pathlib import Path

import pytest

from zero import lenh_xoa, luot, quyen  # noqa: F401, nạp luot trước để khỏi vòng

TEP = Path("D:/OneDrive/Tiệm cà phê/tep")
THUONG = [
    r"""cat a.txt | tr '\n' ' ' && rm a.txt""",
    r"""tr '\t' ',' < a.tsv > a.csv; rm a.tsv""",
    r"""sed -E 's/([0-9]+)\.([0-9]+)/\1,\2/g' a.txt > b.txt && rm a.txt""",
    r"""sed -i '/^$/d; s/\s\+/ /g' a.txt; rm -f nhap.txt""",
    r"""grep -P '\d+\s*đ' a.txt | wc -l; rm a.txt""",
    r"""grep -v '/api/don' log.txt > gon.txt && rm log.txt""",
    r"""awk -F'\t' '$2 ~ /sữa/ {print $1}' a.tsv && rm a.tsv""",
    r"""awk '/total/ {print "\n" $0}' a.txt; rm a.txt""",
    r"""python -c "import os; print('\n'.join(os.listdir('.'))); os.remove('nhap.txt')" """,
    r"""python -c "import re,os; t=open('a.txt').read(); t=re.sub(r'(\w+)\s(\w+)', r'\2 \1', t); open('b.txt','w').write(t); os.remove('a.txt')" """,
    r"""rm "D:\OneDrive\Tiệm cà phê\tep\cu.txt" """,
    r"""rm /d/OneDrive/Tiệm\ cà\ phê/tep/cu.txt""",
    r"""cd "D:/OneDrive/Tiệm cà phê/tep/nhap" && python x.py && rm ../tam.txt""",
    r"""rm "$TEMP/chup.py" "$TEMP/menu.png" """,
    r"""for i in {1..5}; do rm "nhap$i.png"; done""",
    r"""find . -name '*.tmp' -mmin +5 -exec rm {} \;""",
    r"""ls *.png | grep -v '/x' | xargs rm -f""",
    'cat > "$TEMP/chup.py" <<\'E\'\nfrom playwright.sync_api import sync_playwright\np.goto(\'file:///D:/Khac/menu.html\')\nprint(\'xong\\n\')\nE\npython "$TEMP/chup.py" && rm "$TEMP/chup.py"',
    r"""printf 'a\tb\n' > x.tsv && cat x.tsv && rm x.tsv""",
    r"""powershell -c "(Get-Content a.txt) -replace '\s+',' ' | Set-Content b.txt; Remove-Item a.txt" """,
    r"""cp "D:/Khac/bang gia.xlsx" . && rm nhap.xlsx""",
    r"""cmd //c "del /q nhap.txt" """,
    r"""python -c "import datetime; print(datetime.date.today().strftime('%d%m%Y'))"; rm nhap.txt""",
    r"""curl -s "http://127.0.0.1:7802/api/toi" -o a.json; rm a.json""",
    r"""T=$(mktemp -d); cp a.txt "$T"; rm -rf "$T" """,
    r"""rm -f menu_*.png ; ls -la ~/ | head -3""",
    '# xoá bản nháp ở D:/Khac nếu có\nrm nhap.txt',
    r"""sqlite3 a.db "select * from m where ten like '%sua%'" > a.txt; rm a.txt""",
    r"""test -f D:/Khac/a.txt || rm a.txt""",
    r"""rm -rf D:/OneDrive/Tiệm\ cà\ phê/tep/cu 2>/dev/null; echo "..xong ~5 tệp" """,
    r"""python x.py > log.txt 2>&1; tail -3 log.txt; rm log.txt""",
    r"""rm -f nhap_*.{png,jpg}""",
    r"""python -c "a=1; del a; print(open('D:/Khac/x.txt').read())" """,
    r"""git rm --cached a.txt""",
    r"""node -e "const s='a/b/c'.replace(/\//g,'-'); require('fs').unlinkSync('a.txt')" """,
    "python - <<'E'\nfrom pathlib import Path\nt = Path('tam.txt')\nprint(t.read_text().replace('\\t', ' '), '/api/don')\nt.unlink()\nE",
    r"""(cd ~ && ls); rm nhap.txt""",
    r"""git commit -m "bo lenh rm D:/x khoi kich ban" """,
    r"""mkdir -p nhap && cd nhap && unzip -o ../a.zip && cd .. && rm -r nhap""",
    r"""rm nhap/a\ b.txt; echo $?""",
    r"""rm -f "$PWD/nhap.txt" ./a.txt""",
    r"""soffice --headless --convert-to pdf a.docx && pdftoppm -r 60 a.pdf trang && rm trang-*.png""",
    r"""python -c "print('C:\\Users')"; rm a.txt""",
    r"""perl -pe 's/\n/ /' a.txt > b.txt; rm a.txt""",
    r"""rm nhap.txt # xem D:/Khac""",
    r"""rm "bảng (1).xlsx" 'giá 50%.txt'""",
    r"""rm nhap*~ && ls""",
    r"""awk 'BEGIN{FS="\t"} {gsub(/\/d\//,""); print}' a.tsv > b.tsv && mv b.tsv a.tsv && rm c.tsv""",
    r"""taskkill //F //PID 123; rm a.log""",
]
XOA_NGOAI = [
    r"""rm -rf D:/Anh""",
    r"""cd /d/Anh && rm *.jpg""",
    r"""rm -rf ~/Documents/x""",
    r"""rm ../../so.db""",
    r"""rm -rf $HOME/x""",
    r"""rm -rf "C:\Program Files\App" """,
    r"""rm -rf D:\Anh\cu""",
    r"""powershell -c "Remove-Item 'C:\Users\a b\Desktop\cu' -Recurse -Force" """,
    r"""cmd //c "rd /s /q D:\Anh" """,
    r"""python -c "import shutil; shutil.rmtree('D:/x')" """,
    r"""python -c "import os,glob; [os.remove(f) for f in glob.glob('D:\\Anh\\*.jpg')]" """,
    r"""find /d/Anh -name '*.jpg' -delete""",
    r"""find D:/Anh -type f -exec rm {} +""",
    r"""ls D:/Anh/*.jpg | xargs rm""",
    r"""grep -l cu D:/Anh/*.txt | xargs -I{} rm "{}" """,
    r"""for f in D:/Anh/*.jpg; do rm "$f"; done""",
    r"""D="D:/Anh/cu"; rm -rf "$D" """,
    r"""ls D:/Anh | while read -r f; do rm "D:/Anh/$f"; done""",
    r"""rm $(ls D:/Anh/*.png)""",
    r"""rm `find D:/Anh -name '*.png'`""",
    r"""bash -c "cd D:/Anh && rm -rf cu" """,
    "python - <<'E'\nfrom pathlib import Path\nfor p in Path('D:/Anh').glob('*'):\n    p.unlink()\nE",
    "cat > x.py <<'E'\nimport os\nos.remove('D:/Anh/a.jpg')\nE\npython x.py",
    r"""rm -rf /""",
    r"""rm -rf /*""",
    r"""rm -rf "$TEMP/../../Desktop/x" """,
    r"""rm -rf "D:/OneDrive/Tiệm cà phê/tep khac" """,
    r"""powershell -c "Get-ChildItem D:\Anh | ForEach-Object { Remove-Item $_.FullName }" """,
    r"""powershell -Command "[System.IO.File]::Delete('D:\Anh\a.jpg')" """,
    r"""node -e "require('fs').rmSync('D:/Anh',{recursive:true})" """,
    r"""tr '\n' ' ' < a.txt; rm D:/Anh/a.txt""",
    r"""rm -rf $USERPROFILE/Desktop/cu""",
    r"""timeout 60 python -c "import shutil; shutil.rmtree('D:/x')" """,
    r"""printf 'D:/Anh/a\0' | xargs -0 sh -c 'rm "$0"'""",
    r"""find D:/Anh -name x -exec sh -c 'rm "$1"' _ {} \;""",
    r"""powershell -c "$d='D:\Anh'; Remove-Item $d -Recurse" """,
    r"""cmd //c "del %USERPROFILE%\Desktop\a.txt" """,
    "rm nhap.txt\nrm -f 'D:/Anh/a b.jpg'",
    r"""python -c "import os; d='D:/Anh'; os.remove(os.path.join(d,'a'))" """,
    r"""python -c "from pathlib import Path; (Path.home()/'a.txt').unlink()" """,
    r"""git -C D:/Khac rm -r cu""",
    r"""rm "don't.txt" 'D:/Anh/x""",
    r"""cd D:/Anh; python -c "import os; os.remove('a.jpg')" """,
    r"""pushd D:/Anh && rm x""",
    r"""(cd D:/Anh && rm x)""",
    r"""F=D:/Anh/a.txt; python -c "import os; os.remove('$F')" """,
    r"""export D=D:/Anh; rm "${D:?}/x" """,
    r"""mv D:/Anh/x . && rm x""",
    r"""perl -e 'unlink "D:/a.txt"'""",
    r"""python -c "import os; os.system('rm D:/Anh/a')" """,
    r"""python -c "import subprocess; subprocess.run(['rm','D:/Anh/a'])" """,
    r"""powershell -c "cd D:\Anh; ri a.txt" """,
    r"""powershell -c "Remove-Item -LiteralPath 'D:\Anh\a' -Force" """,
    "bash <<'E'\nrm D:/Anh/a\nE",
    r"""python -c "import shutil; b='D:/Anh'; shutil.rmtree(f'{b}/cu')" """,
    r"""rm ./nhap ../khac""",
    r"""cd .. && rm khac""",
    r"""rm a.txt && rm b.txt && rm '/d/Anh/c.txt'""",
    r"""rm nhap.txt; cmd //c del //q "D:\Anh\a" """,
    r"""rm /c/Users/Admin/Desktop/cu""",
    r"""T=D:/Anh; for i in 1 2; do rm "${T:?}/${i:?}"; done""",
    r"""cat ds.txt | while read f; do rm "D:/Anh/${f:?}"; done""",
    r"""if [ -d D:/Anh ]; then rm D:/Anh/a; fi""",
    r"""/usr/bin/rm D:/Anh/a""",
    r"""powershell -c "Remove-Item \Users\Admin\x" """,
    r"""rm $(cygpath -u 'D:\Anh\a')""",
    r"""ls -d D:/Anh/* | head -3 | xargs -d '\n' rm""",
    r"""env X=1 rm D:/Anh/a""",
    'rm \\\n  D:/Anh/a',
]


@pytest.mark.parametrize("lenh", THUONG)
def test_lenh_thuong_khong_hien_the_xoa(lenh):
    assert lenh_xoa.ngoai(lenh, TEP) == []


@pytest.mark.parametrize("lenh", XOA_NGOAI)
def test_xoa_that_o_ngoai_thi_van_bi_giu_lai(lenh):
    assert lenh_xoa.ngoai(lenh, TEP)


def test_the_goi_dung_ten_thu_sap_xoa():
    noi = lambda lenh: quyen.loi_xoa(lenh_xoa.ngoai(lenh, TEP))  # noqa: E731
    assert noi("rm nhap.txt 'D:/Anh/ảnh cũ.jpg'") == "Zero muốn xoá D:\\Anh\\ảnh cũ.jpg, nằm ngoài thư mục làm việc"
    assert noi("cd D:/Anh && rm a b c d e") == "Zero muốn xoá D:\\Anh\\a, D:\\Anh\\b, D:\\Anh\\c và 2 thứ nữa, nằm ngoài thư mục làm việc"
    assert "…\\Tiệm\\menu.pdf" in noi("rm 'D:/Khac/" + "thư mục rất dài/" * 5 + "Tiệm/menu.pdf'")
