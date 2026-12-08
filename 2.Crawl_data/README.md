# Module 2: Crawl Data – Thu Thập Đánh Giá Google Maps (30 Reviews / Quán)

Thư mục này chứa mã nguồn và dữ liệu thu thập **đánh giá (reviews) chi tiết** của các quán F&B tại **TP. Hồ Chí Minh** và **Hà Nội**, dựa trên danh sách 2.400 quán đã thu thập ở [Giai đoạn 1](../1.Crawl_link/README.md).

---

## 📌 1. Mục Tiêu & Kết Quả

- **Mục tiêu**: Lấy tối đa **30 đánh giá đầu tiên theo thứ tự mặc định của Google Maps ("Phù hợp nhất")** cho mỗi quán trong `1.Crawl_link/data/fnb_hcm_hn_leads.csv`, làm dữ liệu thô cho bài toán phân tích cảm xúc đa khía cạnh (ABSA).
- **Kết quả**: **64.779 đánh giá** từ **2.246 quán** (trung bình 28,8 đánh giá/quán, trung vị 30). 154 quán còn lại không lấy được đủ đánh giá hợp lệ nên không có trong file.

| Đợt thu thập | Phạm vi `stt_quan` | Số quán | Số đánh giá |
| :--- | :---: | :---: | :---: |
| **Đợt 1** | 1 – 1.500 | 1.414 | 42.273 |
| **Đợt 2 (bổ sung)** | 1.501 – 2.400 | 832 | 22.506 |
| **Tổng** | 1 – 2.400 | **2.246** | **64.779** |

- **Cân bằng địa lý**: TP.HCM 32.513 đánh giá · Hà Nội 32.266 đánh giá.
- **Phân bố số sao (thô)**:

| Số sao | 1★ | 2★ | 3★ | 4★ | 5★ | Thiếu (NaN) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Số đánh giá** | 9.510 | 2.812 | 5.268 | 13.474 | 33.395 | 320 |

> Dữ liệu thô lệch mạnh về 5★ (≈ 51,6%) và thiếu nhóm 3★ (≈ 8,1%). Việc làm sạch và lấy mẫu cân bằng được xử lý ở [Giai đoạn 3](../3.EDA/README.md).

---

## 📂 2. Cấu Trúc Thư Mục

```text
2.Crawl_data/
├── README.md                       # Tài liệu mô tả thư mục (file này)
├── scripts/
│   └── crawl_data.py               # Script cào đánh giá (Playwright, đa tab, lưu phiên đăng nhập)
├── data/
│   └── fnb_reviews_30_per_place.csv # Dữ liệu 64.779 đánh giá thô (CSV UTF-8 with BOM)
├── logs/
│   ├── review_checkpoint.json      # Checkpoint: danh sách URL 2.246 quán đã cào xong
│   └── crawl_log.txt               # Nhật ký chạy (không đưa lên Git)
└── chrome_user_data/               # Hồ sơ Chrome lưu phiên đăng nhập Google (không đưa lên Git)
```

---

## ⚙️ 3. Cách Hoạt Động Của `crawl_data.py`

1. **Đọc danh sách quán** từ `../1.Crawl_link/data/fnb_hcm_hn_leads.csv`, bỏ qua các quán đã có trong checkpoint.
2. **Mở Chrome với hồ sơ cố định** (`chrome_user_data/`) để giữ phiên đăng nhập Google – khi đã đăng nhập, Google Maps hiển thị đầy đủ danh sách đánh giá.
3. **Với mỗi quán** (chạy song song nhiều tab):
   - Tìm quán theo `tên + địa chỉ + quận + thành phố`, mở trang chi tiết và chuyển sang tab **"Bài đánh giá"**.
   - Cuộn danh sách tối đa 10 lần đến khi đủ 30 đánh giá hoặc không tải thêm được.
   - Bấm các nút **"Xem thêm"** để lấy toàn văn bình luận dài.
   - Trích xuất tên người đánh giá, số sao, thời gian, nội dung và lượt thích.
4. **Lưu kết quả**: chỉ ghi quán có **≥ 6 đánh giá**; ghi nối tiếp vào CSV và cập nhật checkpoint sau mỗi quán.
5. **Tự dừng an toàn** khi:
   - Gặp **CAPTCHA** / "lưu lượng truy cập bất thường".
   - **5 quán liên tiếp** chỉ lấy được ≤ 5 đánh giá (thường do hết phiên đăng nhập hoặc bị giới hạn).

Khi chạy lại, script tự động xóa khỏi CSV các quán có < 6 đánh giá để cào lại, rồi tiếp tục từ checkpoint – không ghi đè dữ liệu đã đạt chuẩn.

---

## 📊 4. Cấu Trúc Dữ Liệu (`fnb_reviews_30_per_place.csv`)

Mỗi dòng là một đánh giá, gồm 12 cột:

| Cột | Kiểu dữ liệu | Ví dụ | Ghi chú |
| :--- | :--- | :--- | :--- |
| `stt_quan` | Số nguyên | `1` | Khớp với cột `stt` ở file leads Giai đoạn 1 |
| `ten_quan` | Chuỗi | `Quán Phá Lấu Bò Cô Thảo` | Tên quán |
| `thanh_pho` | Chuỗi | `TP.HCM` / `Hà Nội` | Thành phố |
| `quan_huyen` | Chuỗi | `Quận 4` | Quận/Huyện |
| `phan_loai` | Chuỗi | `Quán ăn` | Loại hình F&B |
| `google_maps_url` | Chuỗi (URL) | `https://www.google.com/maps/place/...` | Link quán |
| `stt_review` | Số nguyên | `1` .. `30` | Thứ tự đánh giá trong quán |
| `ten_reviewer` | Chuỗi | – | Tên người đánh giá (được loại bỏ khi ẩn danh ở Giai đoạn 3) |
| `so_sao` | Số thực | `4.0` | Số sao 1–5 (320 dòng thiếu) |
| `thoi_gian` | Chuỗi | `7 tháng trước` | Thời gian tương đối theo Google Maps |
| `noi_dung_review` | Chuỗi | `Quán nhỏ nhỏ ngay đường...` | Nội dung bình luận (32 dòng trống) |
| `so_luot_thich` | Số nguyên | `1` | Số lượt thích đánh giá |

> ⚠️ File thô chứa tên người đánh giá. Chỉ dùng `3.EDA/data/dataset_15000_unlabeled.csv` (đã ẩn danh) cho các bước gán nhãn và huấn luyện.

---

## 🚀 5. Hướng Dẫn Chạy

### Yêu cầu môi trường
```bash
pip install playwright
playwright install chromium
```
Nên cài sẵn Google Chrome; script ưu tiên dùng Chrome thật và tự chuyển sang Chromium nếu không có.

### Lần chạy đầu – đăng nhập Google
```bash
python -X utf8 scripts/crawl_data.py --interactive --min-stt 1
```
Trình duyệt mở ra, đăng nhập tài khoản Google rồi nhấn **Enter** trong terminal. Phiên đăng nhập được lưu trong `chrome_user_data/` cho các lần sau.

### Các tham số

| Tham số | Mặc định | Ý nghĩa |
| :--- | :---: | :--- |
| `--concurrency` | `3` | Số tab chạy song song |
| `--min-stt` | `1501` | Chỉ cào quán có `stt` ≥ giá trị này (mặc định là đợt 2) |
| `--max-stt` | không giới hạn | Chỉ cào quán có `stt` ≤ giá trị này |
| `--interactive` | tắt | Cho phép dừng chờ đăng nhập thủ công |

Ví dụ cào lại toàn bộ danh sách từ đầu:
```bash
python -X utf8 scripts/crawl_data.py --min-stt 1 --concurrency 3
```

### Mã thoát
- `0`: hoàn tất.
- `1`: không tìm thấy file danh sách quán.
- `2`: dừng do CAPTCHA, cần đăng nhập, hoặc nhiều quán liên tiếp lấy được quá ít đánh giá – chờ một thời gian rồi chạy lại, script sẽ tiếp tục từ checkpoint.
