# Module 1: Crawl Link & Dữ Liệu Quán F&B (Google Maps Scraper)

Thư mục này chứa toàn bộ mã nguồn, cấu hình, dữ liệu kiểm thử và kết quả thu thập liên kết cùng thông tin của **2.400 quán F&B** tại **TP. Hồ Chí Minh** và **Hà Nội** từ Google Maps (gồm 1.500 quán đợt đầu và 900 quán bổ sung nối tiếp liền mạch).

---

## 📌 1. Mục Tiêu & Tiêu Chí Thu Thập

- **Phạm vi địa lý**: Cân bằng tuyệt đối giữa 2 thành phố lớn:
  - **TP. Hồ Chí Minh**: **1.201 quán** (`50,04%`)
  - **Hà Nội**: **1.199 quán** (`49,96%`)
- **Phân loại ngành hàng**: Nhà hàng, Quán ăn, Quán café, Trà sữa, Tiệm bánh, Quán lẩu, Quán nướng/BBQ, Buffet, Quán nhậu/Bar, Quán phở/bún, Cơm niêu/Quán cơm...
- **Tiêu chí lọc bắt buộc (Strict Filters)**:
  - ⭐ **Rating (Điểm đánh giá)**: Trong khoảng **3.0 – 4.4 sao** (nhóm quán có nhiều phản hồi đa chiều phục vụ phân tích ABSA).
  - 📝 **Reviews (Số lượng đánh giá)**: **≥ 300 lượt đánh giá** (đảm bảo độ tin cậy và đủ 30 review chi tiết mỗi quán; thực tế dao động 300 – 22.335 lượt).
  - 🔁 **Khử trùng lặp**: Lọc trùng 100% dựa trên `google_maps_url` và tổ hợp `(Tên quán, Địa chỉ)`.

---

## 📂 2. Cấu Trúc Thư Mục

```text
1.Crawl_link/
├── README.md                   # Tài liệu mô tả chi tiết thư mục
├── fnb_scraper.py              # Script cào dữ liệu chính (Playwright đa tab, resume liền mạch)
├── pilot_test.py               # Script chạy thử nghiệm 5 truy vấn kiểm định logic
├── test_scraper.py             # Script kiểm tra feed, scroll & selector Google Maps
├── test_scraper2.py            # Script phân tích cấu trúc article, rating, reviews
├── article_sample.html         # File HTML mẫu của 1 article quán ăn (phục vụ debug)
├── test_page.html              # File HTML mẫu toàn trang kết quả tìm kiếm (phục vụ debug)
├── scraper_progress.json       # Checkpoint lưu 643 query đã hoàn thành & trạng thái cào
├── scraper_log.txt             # Nhật ký ghi log chi tiết của quá trình cào
├── fnb_hcm_hn_leads.csv        # Dữ liệu 2.400 quán đã cào (Định dạng CSV UTF-8-SIG, stt 1..2400)
├── fnb_hcm_hn_leads.xlsx       # Dữ liệu 2.400 quán đã cào (Định dạng Excel)
└── fnb_leads_backup.jsonl      # Bản sao lưu thời gian thực từng dòng dữ liệu (JSON Lines)
```

---

## 📑 3. Chi Tiết Các File

| Tên File | Loại | Mô Tả Chức Năng |
| :--- | :--- | :--- |
| **`fnb_scraper.py`** | Source Code | Tool cào chính dùng **Playwright** chạy Chromium headless đa tab (`--concurrency 3`, `--target 2400`). Tự động tìm kiếm theo Ma trận Từ khóa × Quận/Huyện, cân bằng luân phiên TP.HCM và Hà Nội, phát hiện CAPTCHA, khử trùng và lưu checkpoint. |
| **`pilot_test.py`** | Script Test | Script chạy thử 5 truy vấn mẫu để kiểm tra tỷ lệ pass/filter dữ liệu và regex bóc tách rating/review count. |
| **`test_scraper.py`** | Script Test | Script khảo sát ban đầu về cấu trúc DOM trang tìm kiếm Google Maps, thẻ `[role="feed"]` và `a[href*="/maps/place"]`. |
| **`test_scraper2.py`** | Script Test | Script khảo sát sâu cấu trúc của từng thẻ kết quả `[role="article"]`, bóc tách qua `aria-label` và text nội dung. |
| **`article_sample.html`** | Dữ liệu mẫu | Đoạn mã HTML trích xuất từ 1 thẻ `article` để đối chiếu selector CSS và Regex. |
| **`test_page.html`** | Dữ liệu mẫu | Toàn bộ mã nguồn HTML của một trang tìm kiếm Google Maps dùng kiểm định khi layout thay đổi. |
| **`fnb_hcm_hn_leads.csv`** | Dataset | Bộ dữ liệu chính thức gồm **2.400 dòng** quán F&B liền mạch (`1..1500` giữ nguyên đợt 1, `1501..2400` bổ sung đợt 2), mã hóa UTF-8 with BOM. |
| **`fnb_hcm_hn_leads.xlsx`** | Dataset | Bộ dữ liệu chính thức định dạng Microsoft Excel `.xlsx` (2.400 dòng). |
| **`fnb_leads_backup.jsonl`** | Backup | File log JSON Lines ghi tuần tự mỗi khi có quán mới được cào. |
| **`scraper_progress.json`** | State File | Lưu danh sách **643** truy vấn đã hoàn thành để hỗ trợ chạy tiếp tục (Resume) liền mạch. |
| **`scraper_log.txt`** | Log | Lưu lịch sử chạy từng bước, số lượng cào theo thành phố và báo cáo QC cuối cùng. |

---

## 📊 4. Cấu Trúc Dữ Liệu Thu Thập (`fnb_hcm_hn_leads.csv` / `.xlsx`)

Mỗi bản ghi đại diện cho một quán F&B bao gồm 10 trường thông tin:

| Cột | Kiểu Dữ Liệu | Ví Dụ | Ghi Chú |
| :--- | :--- | :--- | :--- |
| `stt` | Số nguyên | `1` .. `2400` | Số thứ tự tăng dần liền mạch từ 1 đến 2.400 |
| `ten_quan` | Chuỗi ký tự | `Quán Phá Lấu Bò Cô Thảo` | Tên chính thức của quán trên Google Maps |
| `thanh_pho` | Chuỗi ký tự | `TP.HCM` / `Hà Nội` | Thành phố trực thuộc |
| `quan_huyen` | Chuỗi ký tự | `Quận 4`, `Cầu Giấy` | Quận/Huyện bóc tách từ địa chỉ hoặc truy vấn |
| `phan_loai` | Chuỗi ký tự | `Quán ăn`, `Quán café`, `Nhà hàng` | Phân loại dựa trên keyword và tên quán |
| `diem_danh_gia` | Số thực (Float) | `4.2` | Điểm đánh giá (Đảm bảo $3.0 \le \text{rating} \le 4.4$) |
| `so_luong_danh_gia`| Số nguyên | `764` | Số lượt đánh giá (Đảm bảo $\ge 300$) |
| `dia_chi` | Chuỗi ký tự | `243/29G Tôn Đản...` | Địa chỉ hiển thị trên bài viết |
| `so_dien_thoai` | Chuỗi ký tự | `0901234567` | Số điện thoại liên hệ (nếu hiển thị trên feed) |
| `google_maps_url` | Chuỗi ký tự (URL) | `https://www.google.com/maps/place/...` | Link chuẩn hóa dẫn trực tiếp đến địa điểm |

---

## ⚙️ 5. Hướng Dẫn Cài Đặt & Chạy Lại (Re-run)

### Yêu Cầu Môi Trường
- Python **>= 3.10**
- Thư viện cần thiết:
  ```bash
  pip install playwright pandas openpyxl
  playwright install chromium
  ```

### Các Lệnh Thực Thi
1. **Kiểm tra DOM / Selector & Pilot**:
   ```bash
   python test_scraper.py
   python test_scraper2.py
   python pilot_test.py
   ```
2. **Chạy Production Scraper (hỗ trợ resume và đặt mục tiêu)**:
   ```bash
   python -X utf8 fnb_scraper.py --target 2400 --concurrency 3
   ```
   *Lưu ý: Script hỗ trợ resume tự động thông qua `scraper_progress.json`, bảo toàn các dòng đã thu thập và chống khóa file an toàn.*
