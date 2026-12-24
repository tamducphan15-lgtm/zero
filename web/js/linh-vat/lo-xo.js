// Lò xo theo hai số của Apple: dap là độ tắt (1 là không nảy), ung là số giây để tới nơi. Đổi đích lúc nào cũng được, vận tốc giữ nguyên nên không giật.
export class LoXo {
  constructor(gia = 0, dap = 1, ung = 0.35) { Object.assign(this, { gia, dich: gia, toc: 0, dap, ung }); }
  buoc(dt) {
    const w = 2 * Math.PI / this.ung;
    for (let con = Math.min(dt, 0.1); con > 0; con -= 1 / 240) {
      const b = Math.min(con, 1 / 240);
      this.toc += (w * w * (this.dich - this.gia) - 2 * this.dap * w * this.toc) * b;
      this.gia += this.toc * b;
    }
    return this.gia;
  }
  yen(sai) { return Math.abs(this.dich - this.gia) < sai && Math.abs(this.toc) < sai * 8; }
  ve(dich) { this.gia = this.dich = dich; this.toc = 0; }
}
// Chỗ sẽ dừng nếu buông tay lúc đang chạy với vận tốc này (px mỗi giây)
export const da = (toc, giam = 0.995) => (toc / 1000) * giam / (1 - giam);
// Kéo quá mép thì càng xa càng nặng tay
export const day = (qua, rong) => (qua * rong * 0.55) / (rong + 0.55 * Math.abs(qua));
