class Loi(Exception):
    """Lỗi nói được cho người dùng: lý do, cách sửa, mã HTTP."""

    def __init__(self, loi: str, cach_sua: str | None = None, ma: int = 400):
        super().__init__(loi)
        self.loi, self.cach_sua, self.ma = loi, cach_sua, ma
