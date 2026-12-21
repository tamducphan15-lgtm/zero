// Mảnh đầu tiên của chỗ cắm `_khung` trên trang báo máy chủ đang sống: cho thấy chỗ cắm chạy.
// Phần sau muốn thêm gì vào trang đó thì thả một tệp .js cạnh tệp này, không sửa tệp nào của khung.
export default async function (o) {
  const tl = await fetch('/song', { credentials: 'same-origin' });
  if (!tl.ok) throw new Error(`máy chủ trả ${tl.status}`);
  const tin = await tl.json();
  o.textContent = tin.cong === 'tai_may' ? 'Anh đang vào qua cổng tại máy.' : 'Anh chị đang vào qua cổng ngoài.';
}
