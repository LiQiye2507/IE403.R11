# Dự Án Thu Thập & Xử Lý Dữ Liệu F&B (IE403)

Dự án thu thập, tiền xử lý, gán nhãn và phân tích cảm xúc đa khía cạnh (Aspect-Based Sentiment Analysis - ABSA) đối với ngành hàng F&B (Food & Beverage) tại hai trung tâm kinh tế lớn: **TP. Hồ Chí Minh** và **Hà Nội**.

---

## 📁 Cấu Trúc Dự Án

```text
IE403.R11/
│
├── 1.Crawl_link/                       # Giai đoạn 1: Thu thập liên kết và thông tin sơ bộ các quán F&B
│   ├── README.md                       # Tài liệu chi tiết hướng dẫn & mô tả dữ liệu Giai đoạn 1
│   ├── scripts/fnb_scraper.py          # Crawler Playwright đa tab tự động cào 2.400 quán từ Google Maps
│   ├── tests/                          # Script thử nghiệm (pilot, test selector DOM, trích xuất article) + HTML mẫu
│   ├── data/                           # fnb_hcm_hn_leads.csv/.xlsx (2.400 dòng, liền mạch 1..2400) + backup JSON Lines
│   └── logs/                           # scraper_progress.json (643 queries hoàn thành) + scraper_log.txt
│
├── 2.Crawl_data/                       # Giai đoạn 2: Thu thập dữ liệu đánh giá chi tiết
│   ├── README.md                       # Tài liệu chi tiết hướng dẫn & mô tả dữ liệu Giai đoạn 2
│   ├── scripts/crawl_data.py           # Crawler async thu thập tối đa 30 đánh giá cho mỗi quán
│   ├── data/fnb_reviews_30_per_place.csv # Tập dữ liệu 64.779 đánh giá thô trên Google Maps (2.246 quán)
│   └── logs/review_checkpoint.json     # Checkpoint lưu tiến trình 2.246 quán đã thu thập đánh giá
│
├── 3.EDA/                              # Giai đoạn 3: Khám phá dữ liệu, làm sạch & lấy mẫu phân tầng 15k
│   ├── README.md                       # Báo cáo phân tích EDA chuyên sâu & thống kê số liệu thực tế (15k)
│   ├── scripts/                        # Lọc & lấy mẫu 15k, xuất Excel gán nhãn, vẽ biểu đồ, thực thi Notebook
│   ├── notebooks/eda_raw_and_sampled.ipynb # Jupyter Notebook hoàn chỉnh có sẵn outputs và lý giải học thuật
│   ├── data/                           # dataset_15000_unlabeled.csv, gold_standard_200_template.csv/.xlsx, annotation_3_members/
│   └── figures/                        # 4 biểu đồ EDA (DPI=300)
│
├── 4.LLM_labeling/                     # Giai đoạn 4: Gold set, đánh giá LLM và gán nhãn 15.000 review
│   ├── README.md                       # Quy trình, kết quả Kappa và đánh giá LLM chi tiết
│   ├── annotators/                     # 3 file gán nhãn thủ công 200 review của 3 thành viên
│   ├── gold/                           # gold_set.xlsx (200) + gold_dev.xlsx (50) + gold_test.xlsx (150)
│   ├── scripts/                        # Tính Kappa, tạo gold set, chia dev/test
│   ├── notebooks/                      # Đánh giá 4 LLM & gán nhãn 15k bằng gemma4:e4b (Kaggle, Ollama)
│   ├── results/                        # Kappa, kết quả đánh giá LLM, nhãn dự đoán
│   └── data/dataset_15000_labeled.csv  # Bộ dữ liệu cuối 15.000 review đã gán nhãn 5 khía cạnh
│
├── 5.Model_training/                   # Giai đoạn 5: Huấn luyện & so sánh 4 model ABSA
│   ├── README.md                       # Cách chia dữ liệu và thiết lập huấn luyện chung
│   ├── scripts/split_data.py           # Chia train/dev/test_llm (80/10/10) + test_gold (200 review người gán)
│   ├── data/                           # train.csv, dev.csv, test_llm.csv, test_gold.csv
│   ├── notebooks/                      # TF-IDF, BiLSTM, PhoBERT, ViSoBERT (Colab/Kaggle)
│   ├── results/                        # Nhật ký chỉnh tham số, kết quả cuối, nhãn dự đoán của từng model
│   └── docs/                           # Hướng dẫn chạy & chỉnh tham số cho từng model
│
├── 6.Report/                           # Báo cáo đồ án và tài liệu giải thích
│   ├── IE403.R11_Report.docx           # Báo cáo cuối kỳ (6 chương + phụ lục hướng dẫn gán nhãn, prompt)
│   └── 1.crawl_link.docx … 5.model_training.docx  # Giải thích chi tiết từng giai đoạn 1–5
│
└── README.md                           # Tài liệu tổng quan dự án (file này)
```

---

## 🚀 Các Giai Đoạn Dự Án

1. **[1.Crawl_link](1.Crawl_link/README.md)**: 
   - Thu thập liền mạch **2.400 quán F&B** (`stt` 1–2.400: **1.201 tại TP.HCM**, **1.199 tại Hà Nội**; mở rộng từ 1.500 quán ban đầu thêm 900 quán mới).
   - Bộ lọc chất lượng: Đánh giá từ **3.0 – 4.4 sao**, số lượt reviews **≥ 300**, khử trùng lặp URL & tên/địa chỉ tuyệt đối.
   - Xuất file chính thức `fnb_hcm_hn_leads.csv` và `fnb_hcm_hn_leads.xlsx`.

2. **[2.Crawl_data](2.Crawl_data/README.md)**:
   - Thu thập chi tiết **64.779 đánh giá** từ Google Maps trên **2.246 quán** thực tế có review trong danh sách 2.400 quán (Đợt 1: 42.273 đánh giá / 1.414 quán; Đợt 2 bổ sung: 22.506 đánh giá / 832 quán).
   - Trích xuất 12 trường thông tin: `stt_quan`, tên quán, thành phố, quận/huyện, phân loại, URL, số sao, nội dung review, lượt thích, thời gian...

3. **[3.EDA](3.EDA/README.md)**:
   - **Làm sạch & Ẩn danh**: Khử khuyết thiếu NaN (loại 352 dòng), xóa nhãn dịch tự động Google, lọc bình luận `< 4` từ/không hợp lệ (loại 114 dòng), khử trùng lặp nội bộ và trùng chéo giữa 2 đợt (loại 462 dòng) → còn **63.851** bình luận sạch duy nhất. Ẩn danh hóa người dùng và mã hóa quán thành `place_id` (`P0001`–`P2400`).
   - **Mở rộng & Gộp phân tầng 15.000 mẫu (`dataset_15000_unlabeled.csv`)**: Giữ nguyên vẹn 10.000 mẫu ban đầu (`REV_00001`–`REV_10000`) và nối tiếp 5.000 mẫu sạch mới từ đợt 2 (`REV_10001`–`REV_15000`: 1.667 Tiêu cực, 1.666 Trung tính, 1.667 Tích cực), tạo tập cân bằng tuyệt đối **5.000 Tiêu cực (1–2★) : 5.000 Trung tính (3★) : 5.000 Tích cực (4–5★)** (33,33% mỗi cực, phủ 2.221 `place_id`).
   - **Bộ Gold Standard 200 mẫu (5 khía cạnh ABSA)**: Giữ nguyên hoàn toàn bộ 200 mẫu ẩn số sao (`FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`) khớp 100% với `REV_00001`–`REV_10000` trong tập 15k cùng 3 file Excel độc lập trong `3.EDA/data/annotation_3_members/`.
   - **Khám phá đặc trưng NLP (15.000 mẫu)**:
     - Độ dài bình luận: Trung bình **64,42 từ** (trung vị **44 từ**); ngưỡng **`max_length = 128`** bao phủ **89,09%** dữ liệu (P95 = 190 từ).
     - Tâm lý người dùng: Đánh giá tiêu cực dài hơn rõ rệt (mean **75,03 từ**) so với đánh giá tích cực (mean **52,28 từ**).
     - Ngôn ngữ mạng: Tỷ lệ Emoji tổng thể **9,61%** (nhóm 5★ đạt **12,76%**) và Top 10 Teencode (`ko`, `k`, `ok`, `đc`, `nv`, `kh`, `vs`, `dc`, `oke`, `mn`).

4. **[4.LLM_labeling](4.LLM_labeling/README.md)**:
   - **Độ đồng thuận 3 người gán nhãn** trên 200 review: Fleiss' Kappa trung bình **0,734** (FOOD 0,774 · SERVICE 0,825 · PRICE 0,710 · AMBIENCE 0,815 · GENERAL 0,546).
   - **Gold set 200 review** (bỏ phiếu đa số, nhóm chốt 11 ô bất đồng hoàn toàn), chia **dev 50 / test 150** giữ phân bố nhãn.
   - **Đánh giá 4 LLM mã nguồn mở** (qwen3.5:9b, qwen3.5:4b, llama3.1:8b, gemma4:e4b) qua Ollama trên Kaggle: **gemma4:e4b** tốt nhất với Kappa **0,804** / Macro-F1 **0,812** trên tập test.
   - **Gán nhãn 15.000 review** bằng gemma4:e4b (200 review gold giữ nhãn người gán) → `4.LLM_labeling/data/dataset_15000_labeled.csv`.

5. **[5.Model_training](5.Model_training/README.md)**:
   - **Chia dữ liệu**: 14.800 review nhãn LLM → train 11.840 / dev 1.480 / test_llm 1.480 (stratify, seed 42); 200 review gold → test_gold.
   - **Huấn luyện 4 model** (chọn tham số trên dev, kết quả trung bình 3 seed): TF-IDF + Logistic Regression, BiLSTM + fastText, PhoBERT, ViSoBERT.
   - **Kết quả (Macro-F1 test_llm / test_gold)**: **PhoBERT tốt nhất 0,842 / 0,784**, ViSoBERT 0,811 / 0,758, BiLSTM 0,753 / 0,720, TF-IDF 0,702 / 0,689.

6. **[6.Report](6.Report/)**:
   - **Báo cáo cuối kỳ** `IE403.R11_Report.docx`: giới thiệu bài toán, cơ sở lý thuyết, xây dựng bộ dữ liệu, phương pháp, thực nghiệm & phân tích lỗi, kết luận; phụ lục gồm hướng dẫn gán nhãn và prompt dùng cho LLM.
   - **5 tài liệu giải thích** (`1.crawl_link.docx` … `5.model_training.docx`): mô tả chi tiết script, hằng số, luồng xử lý, cấu trúc file dữ liệu và những điểm dễ nhầm của từng giai đoạn.
