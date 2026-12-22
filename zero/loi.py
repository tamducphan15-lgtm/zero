class Loi(Exception):
    """Lỗi nói được cho người dùng: lý do, cách sửa, mã HTTP, hỏng ở đâu (zero, model, mang)."""

    def __init__(self, loi: str, cach_sua: str | None = None, ma: int = 400, loai: str = "zero"):
        super().__init__(loi)
        self.loi, self.cach_sua, self.ma, self.loai = loi, cach_sua, ma, loai
