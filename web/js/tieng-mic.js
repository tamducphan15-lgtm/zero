// Chạy trong luồng tiếng của trình duyệt: đổi tiếng mic về 16.000 mẫu một giây, 16 bit, gửi ra mỗi 100 ms.
class TiengMic extends AudioWorkletProcessor {
  constructor() { super(); this.buoc = sampleRate / 16000; this.vi = 0; this.tong = 0; this.dem = 0; this.ra = new Int16Array(1600); this.so = 0; }
  process([[kenh]]) {
    for (const m of kenh || []) {
      this.tong += m; this.dem++; this.vi++;
      if (this.vi < this.buoc) continue;
      this.vi -= this.buoc;
      this.ra[this.so++] = Math.max(-1, Math.min(1, this.tong / this.dem)) * 32767; // lấy trung bình các mẫu gộp lại, đủ sạch cho tiếng nói
      this.tong = this.dem = 0;
      if (this.so === this.ra.length) { this.port.postMessage(this.ra.buffer.slice(0)); this.so = 0; }
    }
    return true;
  }
}
registerProcessor("tieng-mic", TiengMic);
