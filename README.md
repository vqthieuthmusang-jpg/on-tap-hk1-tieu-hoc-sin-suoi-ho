# Ôn tập Học kỳ I — Toán & Tiếng Việt Tiểu học (Lớp 1–5, 500 câu)

Ứng dụng Web tương tác phục vụ giảng dạy và ôn tập Học kỳ I cho học sinh **Trường PTDTBT TH&THCS Sin Suối Hồ** (xã Sin Suối Hồ, tỉnh Lai Châu), bám sát chương trình **GDPT 2018**, hoạt động **100% Offline** (không cần Internet, không dùng thư viện CDN hay server).

- **Mở trực tuyến (GitHub Pages):** https://vqthieuthmusang-jpg.github.io/on-tap-hk1-tieu-hoc-sin-suoi-ho/
- **Mã nguồn & ngân hàng câu hỏi:** https://github.com/vqthieuthmusang-jpg/on-tap-hk1-tieu-hoc-sin-suoi-ho

## Ngân hàng 500 câu hỏi

| Lớp | Toán | Tiếng Việt | Tổng | Cơ bản (60%) | Thông hiểu (30%) | Vận dụng (10%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lớp 1 | 50 | 50 | 100 | 60 | 30 | 10 |
| Lớp 2 | 50 | 50 | 100 | 60 | 30 | 10 |
| Lớp 3 | 50 | 50 | 100 | 60 | 30 | 10 |
| Lớp 4 | 50 | 50 | 100 | 60 | 30 | 10 |
| Lớp 5 | 50 | 50 | 100 | 60 | 30 | 10 |
| **Tổng** | **250** | **250** | **500** | **300** | **150** | **50** |

## Tính năng nổi bật

- Giao diện Glassmorphism tươi sáng, họa tiết SVG vùng cao Sin Suối Hồ, tối ưu trình chiếu lớp học và màn hình cảm ứng.
- Chọn nhanh Lớp (1–5), Môn (Toán / Tiếng Việt / Cả hai môn), Số câu (10 / 20 / 30 / 50), Mức độ (Tất cả / Cơ bản / Khá giỏi) và Đồng hồ đếm ngược (15s / 30s / Không giới hạn).
- Bảng điểm thi đua **3 Tổ** trực tiếp trên màn hình (`+10`, `-5`, tự động cộng điểm khi trả lời đúng, đặt lại điểm).
- Tự động xáo trộn câu hỏi và thứ tự 4 đáp án A/B/C/D; hỗ trợ phím tắt `1–4` / `A–D` và `Enter` / `Space`.
- Phản hồi đúng/sai kèm giải thích ngắn gọn, hiệu ứng pháo giấy Canvas khi hoàn thành và danh sách xem lại các câu cần chú ý.
- Âm thanh tự sinh bằng Web Audio API (có nút Bật/Tắt), nút Toàn màn hình, Đổi lớp/môn và Làm lại lượt mới.

## Cách sử dụng Offline trên máy tính

1. Nhấp đúp `Chay_Ngay.bat` (hoặc mở trực tiếp `on_tap_hk1_lop1_5_500cau.html` bằng trình duyệt).
2. Khi chỉnh sửa các tệp câu hỏi trong thư mục `data/`, chạy lệnh sau để kiểm định và đóng gói lại:

```bash
python build.py
```

*(Sau đó sao chép `on_tap_hk1_lop1_5_500cau.html` thành `index.html` trước khi đẩy cập nhật lên GitHub Pages.)*
