"""Bảng của cách làm việc trước khi có thư mục trợ lý. Sổ cũ và tệp xuất cũ còn mang chúng: khai để dữ liệu của người dùng không mất, và để `thu_muc`, `doi_bot`, `theo_lich` đọc mà chép sang. Riêng `ghi_chu`, `ghi_chu_ten`, `ghi_chu_noi` ở mục wiki thì `ghi_chu.py` còn dùng, để đổi tên tệp mà liên kết không gãy. Chỉ thêm, không sửa bước cũ."""

BANG = {
    "chu_dong": [
        """
    CREATE TABLE muc_tieu(viec TEXT PRIMARY KEY, phong TEXT NOT NULL DEFAULT '');
    CREATE TABLE cd_viec(viec TEXT PRIMARY KEY, sua_luc TEXT NOT NULL DEFAULT '', ra_moc TEXT NOT NULL DEFAULT '', ra_hoi TEXT NOT NULL DEFAULT '');
    """
    ],
    # muc: mức suy luận riêng, trống là theo bộ não. nhan: các nhãn, JSON. bo: 1 là ở thùng rác. cho: mã người đề xuất khi còn đợi Quản lý duyệt.
    # rieng_tep: tài liệu của một chuyên gia hay một phòng Team, xem tai_lieu.py. rieng_doan: các đoạn chữ đã đọc sẵn của từng tệp.
    # phong_nguoi: ai được vào phòng Team nào. phong_con: phiên riêng làm phần việc của phòng nào. Hai bảng này để ở đây vì hội thoại, trí nhớ, bài học cùng cần, dù mảng team có hay không.
    # cg_ban.kieu: cu (bản trước của một lần sửa) | de_nghi (bản sửa đang đợi)
    "cong_su": [
        """CREATE TABLE chuyen_gia(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, mo_ta TEXT NOT NULL DEFAULT '', vai TEXT NOT NULL DEFAULT '', muc TEXT NOT NULL DEFAULT '',
    anh TEXT NOT NULL DEFAULT '', nhan TEXT NOT NULL DEFAULT '[]', bo INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL)""",
        """
    ALTER TABLE chuyen_gia ADD COLUMN ghim INTEGER NOT NULL DEFAULT 0;
    ALTER TABLE chuyen_gia ADD COLUMN bo_luc TEXT NOT NULL DEFAULT '';
    ALTER TABLE chuyen_gia ADD COLUMN cho TEXT NOT NULL DEFAULT '';
    CREATE TABLE cg_ban(ma TEXT PRIMARY KEY, chuyen_gia TEXT NOT NULL, kieu TEXT NOT NULL, ban TEXT NOT NULL, nguoi TEXT NOT NULL, vi_sao TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE INDEX cg_ban_theo_ai ON cg_ban(chuyen_gia)""",
        """
    CREATE TABLE rieng_tep(chu TEXT NOT NULL, duong TEXT NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(chu, duong));
    CREATE TABLE phong_nguoi(phong TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(phong, nguoi));
    CREATE TABLE rieng_doan(duong TEXT PRIMARY KEY, moc TEXT NOT NULL, doan TEXT NOT NULL)""",
        "CREATE TABLE phong_con(con TEXT PRIMARY KEY, phong TEXT NOT NULL)",
    ],
    # nguoi: người lập. chuyen_gia: ai trả lời cuộc mới, trống là Zero. thu_muc: thư mục trong bộ não để tệp làm ra. cat: người và cuộc của dự án lúc bỏ, JSON, để lấy lại được
    "du_an": [
        """CREATE TABLE du_an(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, hinh TEXT NOT NULL DEFAULT '', huong_dan TEXT NOT NULL DEFAULT '', thu_muc TEXT NOT NULL DEFAULT '', chuyen_gia TEXT NOT NULL DEFAULT '',
    nguoi TEXT NOT NULL, bo_luc TEXT NOT NULL DEFAULT '', cat TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL)"""
    ],
    "gia_moi": [
        """CREATE TABLE gia_moi(tin TEXT PRIMARY KEY, nguoi TEXT NOT NULL, doi TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE gia_da_doi(ma TEXT PRIMARY KEY, tin TEXT NOT NULL, nguoi TEXT NOT NULL, nd TEXT NOT NULL, lui TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE INDEX gia_da_doi_theo_tin ON gia_da_doi(tin)"""
    ],
    "kho_zero": [
        """CREATE TABLE kho_nguon(ma TEXT PRIMARY KEY, repo TEXT NOT NULL, nhanh TEXT NOT NULL, nguoi TEXT NOT NULL, da_xem TEXT NOT NULL DEFAULT '', moi TEXT NOT NULL DEFAULT '', xem_luc TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL, UNIQUE(repo, nhanh));
CREATE TABLE kho_muc(nguon TEXT NOT NULL REFERENCES kho_nguon(ma) ON DELETE CASCADE, loai TEXT NOT NULL, duong TEXT NOT NULL, ma TEXT NOT NULL, ban TEXT NOT NULL, giay_phep TEXT NOT NULL DEFAULT '', vet TEXT NOT NULL, so_ban INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY(nguon, loai, duong))"""
    ],
    "ky_nang": [
        """CREATE TABLE ky_nang(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, nhom TEXT NOT NULL DEFAULT '', trang_thai TEXT NOT NULL, ban INTEGER NOT NULL DEFAULT 1, cho INTEGER NOT NULL DEFAULT 0,
    nguon TEXT NOT NULL DEFAULT '{}', ca TEXT NOT NULL DEFAULT '{}', luc TEXT NOT NULL, xoa_luc TEXT NOT NULL DEFAULT '');
CREATE TABLE ky_nang_ban(ky_nang TEXT NOT NULL REFERENCES ky_nang(ma) ON DELETE CASCADE, so INTEGER NOT NULL, luc TEXT NOT NULL, vi TEXT NOT NULL DEFAULT '', ten TEXT NOT NULL, khi_nao TEXT NOT NULL,
    chu TEXT NOT NULL, dau TEXT NOT NULL DEFAULT '{}', tep TEXT NOT NULL DEFAULT '[]', goi BLOB, PRIMARY KEY(ky_nang, so));
CREATE TABLE ky_nang_do(ky_nang TEXT NOT NULL REFERENCES ky_nang(ma) ON DELETE CASCADE, kieu TEXT NOT NULL, ban INTEGER NOT NULL, luc TEXT NOT NULL, ket TEXT NOT NULL);
CREATE TABLE cach_lam_ban(cach_lam TEXT NOT NULL, luc TEXT NOT NULL, ten TEXT NOT NULL, khi_nao TEXT NOT NULL, cac_buoc TEXT NOT NULL);
CREATE TRIGGER cach_lam_giu_ban AFTER UPDATE OF ten, khi_nao, cac_buoc ON cach_lam WHEN old.ten||char(0)||old.khi_nao||char(0)||old.cac_buoc IS NOT new.ten||char(0)||new.khi_nao||char(0)||new.cac_buoc
    BEGIN INSERT INTO cach_lam_ban VALUES(old.ma, strftime('%Y-%m-%dT%H:%M:%S', 'now', 'localtime'), old.ten, old.khi_nao, old.cac_buoc); END"""
    ],
    # phieu_chot.lui: {nho: [mã điều], trang: [{duong, chu}]} để đưa về như cũ; phần tệp nằm ở wiki_ban với đúng mã của phiếu.
    "phieu_chot": [
        "CREATE TABLE phieu_chot(ma TEXT PRIMARY KEY, tin TEXT NOT NULL, khoa TEXT NOT NULL, giu TEXT NOT NULL, dong TEXT NOT NULL, lui TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL, UNIQUE(tin, khoa))"
    ],
    "quy_trinh": [
        """
    CREATE TABLE quy_trinh(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, ten TEXT NOT NULL, mo_ta TEXT NOT NULL DEFAULT '', buoc TEXT NOT NULL, nguon TEXT NOT NULL DEFAULT '',
        trang_thai TEXT NOT NULL DEFAULT 'dung', ca TEXT NOT NULL DEFAULT '[]', ket_ca TEXT NOT NULL DEFAULT '', xoa INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE TABLE qt_buoc(ma TEXT PRIMARY KEY, lan TEXT NOT NULL, thu INTEGER NOT NULL, chang INTEGER NOT NULL, buoc TEXT NOT NULL, trang_thai TEXT NOT NULL DEFAULT 'cho',
        hoi_thoai TEXT NOT NULL DEFAULT '', tin TEXT NOT NULL DEFAULT '', lam_lai TEXT NOT NULL DEFAULT '', dan TEXT NOT NULL DEFAULT '', so_lan INTEGER NOT NULL DEFAULT 0, da_thu INTEGER NOT NULL DEFAULT 0,
        bam INTEGER NOT NULL DEFAULT 0, loi TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL DEFAULT '', xong_luc TEXT NOT NULL DEFAULT '');
    CREATE INDEX qt_buoc_theo_lan ON qt_buoc(lan);
    """
    ],
    # phong.truong: chuyên gia hợp nhất câu không gọi ai, chia và ghép việc; trống là Zero. cach: gọi vài người thì cung_luc hay lan_luot. phong_nguoi, phong_con nằm ở cong_su.py.
    # phong_viec.trang_thai: cho | lam | gop | hoi (có phần cần người quyết) | nghiem_thu | xong | bo | loi. loi_them: lời dặn lúc bấm Làm lại. nghi: người kiểm còn ngờ gì ở bản ghép.
    # phong_phan.trang_thai: cho | dang | kiem | dat | chua_dat. can: các phần phải xong trước, JSON số thứ tự. lan: đã làm lại mấy lần. nhan_xet: lời người kiểm.
    "team": [
        """
    CREATE TABLE phong(ma TEXT PRIMARY KEY, muc_dich TEXT NOT NULL DEFAULT '', truong TEXT NOT NULL DEFAULT '', cach TEXT NOT NULL DEFAULT 'cung_luc', nguoi TEXT NOT NULL, bo_luc TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE TABLE phong_cg(phong TEXT NOT NULL, chuyen_gia TEXT NOT NULL, PRIMARY KEY(phong, chuyen_gia));
    CREATE TABLE phong_viec(ma TEXT PRIMARY KEY, phong TEXT NOT NULL, nguoi TEXT NOT NULL, de TEXT NOT NULL, trang_thai TEXT NOT NULL DEFAULT 'cho', loi TEXT NOT NULL DEFAULT '', loi_them TEXT NOT NULL DEFAULT '',
        ket TEXT NOT NULL DEFAULT '', ket_tin TEXT NOT NULL DEFAULT '', nghi TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL, xong_luc TEXT NOT NULL DEFAULT '');
    CREATE INDEX phong_viec_theo_phong ON phong_viec(phong);
    CREATE TABLE phong_phan(ma TEXT PRIMARY KEY, viec TEXT NOT NULL, so INTEGER NOT NULL, chuyen_gia TEXT NOT NULL, giao TEXT NOT NULL, tieu_chi TEXT NOT NULL, can TEXT NOT NULL DEFAULT '[]',
        trang_thai TEXT NOT NULL DEFAULT 'cho', lan INTEGER NOT NULL DEFAULT 0, tin TEXT NOT NULL DEFAULT '', phieu TEXT NOT NULL DEFAULT '', nhan_xet TEXT NOT NULL DEFAULT '');
    CREATE INDEX phong_phan_theo_viec ON phong_phan(viec)"""
    ],
    "tri_nho": [
        """
    CREATE TABLE dieu(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, loai TEXT NOT NULL, chu TEXT NOT NULL, ten TEXT NOT NULL DEFAULT '', goi_khac TEXT NOT NULL DEFAULT '[]',
        ma_ud TEXT NOT NULL DEFAULT '{}', nguon TEXT NOT NULL DEFAULT '', tin TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL, soat TEXT NOT NULL,
        hoi TEXT NOT NULL DEFAULT '', hoi_ve TEXT NOT NULL DEFAULT '', xoa_luc TEXT NOT NULL DEFAULT '');
    CREATE INDEX dieu_theo_nguoi ON dieu(nguoi);
    CREATE INDEX dieu_theo_tin ON dieu(tin);
    CREATE TABLE dieu_cu(so INTEGER PRIMARY KEY AUTOINCREMENT, dieu TEXT NOT NULL REFERENCES dieu(ma) ON DELETE CASCADE, ban TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE INDEX dieu_cu_theo_dieu ON dieu_cu(dieu);
"""
    ],
    "wiki": [
        """
    CREATE TABLE ghi_chu(so INTEGER PRIMARY KEY AUTOINCREMENT, duong TEXT NOT NULL UNIQUE, ten TEXT NOT NULL, moc TEXT NOT NULL, tao REAL NOT NULL, sua REAL NOT NULL, dai INTEGER NOT NULL,
        xem_lai TEXT NOT NULL, nguon INTEGER NOT NULL, mau_thuan INTEGER NOT NULL);
    CREATE TABLE ghi_chu_ten(khoa TEXT NOT NULL, ghi_chu INTEGER NOT NULL);
    CREATE INDEX ghi_chu_ten_theo_khoa ON ghi_chu_ten(khoa);
    CREATE INDEX ghi_chu_ten_theo_ghi_chu ON ghi_chu_ten(ghi_chu);
    CREATE TABLE ghi_chu_noi(tu INTEGER NOT NULL, den TEXT NOT NULL, chu TEXT NOT NULL);
    CREATE INDEX ghi_chu_noi_theo_tu ON ghi_chu_noi(tu);
    CREATE INDEX ghi_chu_noi_theo_den ON ghi_chu_noi(den);
    CREATE VIRTUAL TABLE ghi_chu_doan USING fts5(ten, chu, goc UNINDEXED, tokenize='unicode61');
    CREATE VIRTUAL TABLE ghi_chu_tu USING fts5vocab(ghi_chu_doan, row);
    CREATE TABLE wiki_ban(so INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT NOT NULL, duong TEXT NOT NULL, truoc TEXT, sau TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE INDEX wiki_ban_theo_ma ON wiki_ban(ma);
"""
    ],
}
