# Tách Vật Thể Khỏi Nền (OpenCV GrabCut)

Dự án tách vật thể khỏi nền theo hướng **OpenCV truyền thống**, sử dụng thuật toán **GrabCut** (GMM + Graph Cut) kết hợp hậu xử lý hình thái học (**Opening/Closing**) và làm mượt biên (**Gaussian Feathering**).

## Tính năng chính
- Đọc và ghi ảnh hỗ trợ đầy đủ đường dẫn Unicode (tiếng Việt có dấu) trên Windows.
- Chọn ảnh linh hoạt qua tham số `--input`, mặc định `input.jpg` hoặc hộp thoại chọn tệp.
- Tự động thu phóng ảnh lớn khi làm việc/hiển thị (`--max-work-size`) và ánh xạ mặt nạ về đúng kích thước gốc.
- Tương tác hai giai đoạn: khoanh khung ROI (`GC_INIT_WITH_RECT`) và vẽ cọ giữ/xóa (`GC_INIT_WITH_MASK`) với xem trước trực tiếp.
- Xuất đồng bộ 5 tệp: `output_black.jpg`, `output_white.jpg`, `output_transparent.png`, `output_mask.png`, `output_comparison.jpg`.
- Hỗ trợ chế độ dòng lệnh `--no-gui` phục vụ tự động hóa và kiểm thử định lượng.

## Cài đặt yêu cầu
- Python 3.10+ (đã kiểm thử trên Python 3.14.6 Anaconda)
- Thư viện: `opencv-python`, `numpy`, `matplotlib` (chỉ cần `matplotlib` khi chạy `test_grabcut.py` để vẽ biểu đồ báo cáo)

## Cách sử dụng

### 1. Chế độ tương tác (mở cửa sổ chọn ROI & vẽ cọ tinh chỉnh)
```powershell
C:\Users\ADMIN\anaconda3\python.exe tach_nen_grabcut.py --input "samples\mau_1_tuong_phan_cao.jpg"
```
Hoặc chạy trực tiếp không truyền tham số (chương trình dùng `input.jpg` nếu có, hoặc mở hộp thoại chọn ảnh):
```powershell
C:\Users\ADMIN\anaconda3\python.exe tach_nen_grabcut.py
```

**Phím tắt trong cửa sổ tinh chỉnh:**
- **Chuột trái:** Tô xanh lá — giữ lại vật thể (`GC_FGD`)
- **Chuột phải:** Tô đỏ — đánh dấu xóa nền (`GC_BGD`)
- **`g` hoặc `SPACE`:** Cập nhật lại kết quả GrabCut
- **`]` / `[` (hoặc `+` / `-`):** Tăng / giảm kích thước nét cọ
- **`r`:** Đặt lại mặt nạ ban đầu
- **`s` hoặc `ENTER`:** Lưu 5 tệp kết quả
- **`q` hoặc `ESC`:** Hủy và thoát

### 2. Chế độ dòng lệnh không giao diện (`--no-gui`)
```powershell
C:\Users\ADMIN\anaconda3\python.exe tach_nen_grabcut.py --input "samples\mau_1_tuong_phan_cao.jpg" --rect 180,75,280,335 --output-dir out --no-gui
```

### 3. Chạy kiểm thử tự động & thực nghiệm
```powershell
C:\Users\ADMIN\anaconda3\python.exe test_grabcut.py
```
