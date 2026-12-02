# Dự Án Thu Thập & Xử Lý Dữ Liệu F&B (IE403)

Dự án thu thập, tiền xử lý, gán nhãn và phân tích cảm xúc đa khía cạnh (Aspect-Based Sentiment Analysis - ABSA) đối với ngành hàng F&B (Food & Beverage) tại hai trung tâm kinh tế lớn: **TP. Hồ Chí Minh** và **Hà Nội**.

---

## 📁 Cấu Trúc Dự Án

```text
IE403.R11/
│
├── 1.Crawl_link/                   # Giai đoạn 1: Thu thập liên kết và thông tin sơ bộ các quán F&B
│   ├── README.md                   # Tài liệu chi tiết hướng dẫn & mô tả dữ liệu Giai đoạn 1
│   ├── fnb_scraper.py              # Crawler Playwright đa tab tự động cào 2.400 quán từ Google Maps
│   ├── pilot_test.py               # Script kiểm thử pilot 5 truy vấn
│   ├── test_scraper.py             # Script test selector DOM Google Maps
│   ├── test_scraper2.py            # Script test trích xuất chi tiết thẻ article
│   ├── fnb_hcm_hn_leads.csv        # Dữ liệu chính thức (2.400 dòng CSV UTF-8, liền mạch 1..2400)
│   ├── fnb_hcm_hn_leads.xlsx       # Dữ liệu chính thức định dạng Excel (2.400 dòng)
│   ├── fnb_leads_backup.jsonl      # File backup realtime JSON Lines
│   ├── scraper_progress.json       # Checkpoint tiến trình cào (643 queries hoàn thành)
│   └── scraper_log.txt             # Lịch sử ghi log quá trình cào
│
├── 2.Crawl_data/                   # Giai đoạn 2: Thu thập dữ liệu đánh giá chi tiết
│   ├── README.md                   # Tài liệu chi tiết hướng dẫn & mô tả dữ liệu Giai đoạn 2
│   ├── crawl_data.py               # Crawler async thu thập tối đa 30 đánh giá cho mỗi quán
│   ├── fnb_reviews_30_per_place.csv# Tập dữ liệu 64.779 đánh giá thô trên Google Maps (2.246 quán)
│   └── review_checkpoint.json      # Checkpoint lưu tiến trình 2.246 quán đã thu thập đánh giá
│
├── 3.EDA/                          # Giai đoạn 3: Khám phá dữ liệu, làm sạch & lấy mẫu phân tầng 15k
│   ├── README.md                   # Báo cáo phân tích EDA chuyên sâu & thống kê số liệu thực tế (15k)
│   ├── filter_sample_15k.py        # Script lọc sạch, khử trùng chéo, ẩn danh và gộp 10k cũ + 5k mới = 15k
│   ├── export_excel_annotation.py  # Script xuất file Excel gán nhãn 200 mẫu cho 3 thành viên
│   ├── generate_figures.py         # Script vẽ & xuất 4 biểu đồ EDA độ nét cao (DPI=300)
│   ├── execute_notebook_inprocess.py # Script thực thi tự động toàn bộ cells của Notebook
│   ├── eda_raw_and_sampled.ipynb   # Jupyter Notebook hoàn chỉnh có sẵn outputs và lý giải học thuật
│   ├── dataset_15000_unlabeled.csv # Tập 15.000 đánh giá cân bằng 3 cực (5.000:5.000:5.000) cho LLM Labeling
│   ├── gold_standard_200_template.csv  # Template 200 mẫu ẩn số sao với 5 khía cạnh ABSA
│   ├── gold_standard_200_template.xlsx # Template Excel 200 mẫu (2 sheets: Hướng dẫn + Gán nhãn)
│   ├── annotation_3_members/       # 3 file Excel gán nhãn độc lập cho 3 thành viên
│   └── figures/                    # Thư mục lưu trữ biểu đồ trực quan hóa (DPI=300)
│       ├── star_distribution_comparison.png # So sánh phân bố số sao trước vs sau lấy mẫu (15k)
│       ├── word_count_analysis.png          # Độ dài từ, kiểm chứng max_length=128 cho PhoBERT & Boxplot
│       ├── teencode_and_emoji_stats.png     # Tỷ lệ sử dụng Emoji & Top 10 Teencode tiếng Việt
│       └── location_and_category_dist.png   # Phân bố địa lý (Hà Nội vs TP.HCM) và loại hình ẩm thực
│
└── README.md                       # Tài liệu tổng quan dự án (file này)
```

---

## 🚀 Các Giai Đoạn Dự Án

1. **[1.Crawl_link](file:///c:/Users/ZiLing05/Desktop/IE403.R11/1.Crawl_link/README.md)**: 
   - Thu thập liền mạch **2.400 quán F&B** (`stt` 1–2.400: **1.201 tại TP.HCM**, **1.199 tại Hà Nội**; mở rộng từ 1.500 quán ban đầu thêm 900 quán mới).
   - Bộ lọc chất lượng: Đánh giá từ **3.0 – 4.4 sao**, số lượt reviews **≥ 300**, khử trùng lặp URL & tên/địa chỉ tuyệt đối.
   - Xuất file chính thức `fnb_hcm_hn_leads.csv` và `fnb_hcm_hn_leads.xlsx`.

2. **[2.Crawl_data](2.Crawl_data/README.md)**:
   - Thu thập chi tiết **64.779 đánh giá** từ Google Maps trên **2.246 quán** thực tế có review trong danh sách 2.400 quán (Đợt 1: 42.273 đánh giá / 1.414 quán; Đợt 2 bổ sung: 22.506 đánh giá / 832 quán).
   - Trích xuất 12 trường thông tin: `stt_quan`, tên quán, thành phố, quận/huyện, phân loại, URL, số sao, nội dung review, lượt thích, thời gian...

3. **[3.EDA](file:///c:/Users/ZiLing05/Desktop/IE403.R11/3.EDA/README.md)**:
   - **Làm sạch & Ẩn danh**: Khử khuyết thiếu NaN (loại 352 dòng), xóa nhãn dịch tự động Google, lọc bình luận `< 4` từ/không hợp lệ (loại 114 dòng), khử trùng lặp nội bộ và trùng chéo giữa 2 đợt (loại 462 dòng) → còn **63.851** bình luận sạch duy nhất. Ẩn danh hóa người dùng và mã hóa quán thành `place_id` (`P0001`–`P2400`).
   - **Mở rộng & Gộp phân tầng 15.000 mẫu (`dataset_15000_unlabeled.csv`)**: Giữ nguyên vẹn 10.000 mẫu ban đầu (`REV_00001`–`REV_10000`) và nối tiếp 5.000 mẫu sạch mới từ đợt 2 (`REV_10001`–`REV_15000`: 1.667 Tiêu cực, 1.666 Trung tính, 1.667 Tích cực), tạo tập cân bằng tuyệt đối **5.000 Tiêu cực (1–2★) : 5.000 Trung tính (3★) : 5.000 Tích cực (4–5★)** (33,33% mỗi cực, phủ 2.221 `place_id`).
   - **Bộ Gold Standard 200 mẫu (5 khía cạnh ABSA)**: Giữ nguyên hoàn toàn bộ 200 mẫu ẩn số sao (`FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`) khớp 100% với `REV_00001`–`REV_10000` trong tập 15k cùng 3 file Excel độc lập trong `annotation_3_members/`.
   - **Khám phá đặc trưng NLP (15.000 mẫu)**:
     - Độ dài bình luận: Trung bình **64,42 từ** (trung vị **44 từ**); ngưỡng **`max_length = 128`** bao phủ **89,09%** dữ liệu (P95 = 190 từ).
     - Tâm lý người dùng: Đánh giá tiêu cực dài hơn rõ rệt (mean **75,03 từ**) so với đánh giá tích cực (mean **52,28 từ**).
     - Ngôn ngữ mạng: Tỷ lệ Emoji tổng thể **9,61%** (nhóm 5★ đạt **12,76%**) và Top 10 Teencode (`ko`, `k`, `ok`, `đc`, `nv`, `kh`, `vs`, `dc`, `oke`, `mn`).
