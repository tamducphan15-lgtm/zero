// Âm thanh nhẹ, tự tạo bằng vài nốt chứ không tải tệp. Mỗi tiếng ứng với một chuyện có thật: đã gửi, đã xong, cần bấm, bị lỗi.
let may;
// [tần số, lúc bắt đầu, dài, to, tần số cuối]
const NOT = {
  gui: [[520, 0, 0.09, 0.035, 780]],
  xong: [[659.3, 0, 0.32, 0.04], [987.8, 0.1, 0.5, 0.035]],
  can: [[784, 0, 0.2, 0.05], [784, 0.17, 0.2, 0.045], [1046.5, 0.34, 0.5, 0.045]],
  loi: [[330, 0, 0.26, 0.05], [247, 0.16, 0.45, 0.045]],
};

// Mở loa mất chừng 0,1 giây và trang đứng đợi, nên làm lúc rảnh ngay sau cú bấm hay phím đầu tiên, không để tới lúc gửi. Mở xong cho ngủ, lúc kêu mới thức
export function chuanBi() { if (!may) { may = new AudioContext(); may.suspend(); } }

export function keu(ten) {
  may ??= new AudioContext();
  if (may.state === "suspended") may.resume(); // trình duyệt chỉ cho kêu sau lần bấm đầu tiên
  const nay = may.currentTime + 0.01;
  for (const [tan, sau, dai, to, cuoi] of NOT[ten]) {
    const o = may.createOscillator(), g = may.createGain(), t = nay + sau;
    o.type = "sine"; o.frequency.setValueAtTime(tan, t); if (cuoi) o.frequency.exponentialRampToValueAtTime(cuoi, t + dai);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(to, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + dai);
    o.connect(g).connect(may.destination); o.start(t); o.stop(t + dai + 0.02);
  }
}
// Chưa bấm gì vào trang thì trình duyệt không cho kêu, và cố kêu chỉ sinh cảnh báo
export const keuDuoc = () => navigator.userActivation?.hasBeenActive ?? true;
