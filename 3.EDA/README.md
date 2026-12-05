# Giai Đoạn 3: Khám Phá & Tiền Xử Lý Dữ Liệu (EDA & Stratified Sampling - 15.000 Mẫu)

Thư mục này chứa toàn bộ mã nguồn, dữ liệu chuẩn hóa, hình ảnh trực quan hóa và báo cáo phân tích khám phá dữ liệu (Exploratory Data Analysis - EDA) cho đồ án môn học **Khai thác Dữ liệu Truyền thông Xã hội (IE403)** sau khi bổ sung thêm 5.000 dòng sạch cân bằng vào tập 10.000 dòng ban đầu.

---

## 📌 Mục Tiêu Nghiên Cứu

Giai đoạn này thực hiện quy trình tiền xử lý và khám phá dữ liệu cho toàn bộ **64.779** đánh giá cào từ Google Maps:
1. **Kiểm định chất lượng dữ liệu thô (Data Profiling)**: Đánh giá 64.779 đánh giá từ **2.246** quán có review (trong danh sách 2.400 quán tại TP.HCM và Hà Nội), nhận diện tỷ lệ khuyết thiếu và hiện tượng mất cân bằng số sao (*Class Imbalance*).
2. **Làm sạch & Chuẩn hóa (Data Cleaning & Normalization)**: Loại bỏ chuỗi dịch tự động của Google, lọc bình luận ngắn/rác (< 4 từ) và khử trùng lặp cả nội bộ lẫn trùng chéo giữa đợt 1 và đợt 2.
3. **Ẩn danh hóa dữ liệu (Anonymization)**: Loại bỏ tên tài khoản người đánh giá, URL Google Maps và mã hóa định danh quán thành `place_id` (`P0001`–`P2400`).
4. **Lấy mẫu phân tầng nối tiếp cân bằng (10.000 + 5.000 = 15.000 mẫu)**:
   - Giữ nguyên tuyệt đối **10.000 mẫu ban đầu** (`REV_00001`–`REV_10000`).
   - Lọc và lấy mẫu cân bằng đúng **5.000 mẫu mới** từ đợt 2 (`REV_10001`–`REV_15000`: 1.667 Tiêu cực, 1.666 Trung tính, 1.667 Tích cực).
   - Hợp nhất liền mạch thành tập **15.000 mẫu** cân bằng hoàn hảo **5.000 : 5.000 : 5.000** (*33,33% mỗi cực*) phục vụ gán nhãn bằng LLM.
5. **Bảo toàn tập đối chứng chuẩn ABSA (Gold Standard - 200 mẫu)**: Tập 200 mẫu ẩn số sao theo cấu trúc **5 khía cạnh (`FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`) × 3 cực (`POSITIVE`, `NEUTRAL`, `NEGATIVE`) + `NONE`** cùng 3 file Excel trong `data/annotation_3_members/` giữ nguyên và khớp 100% với tập 15.000 mẫu.
6. **Khảo sát đặc trưng ngôn ngữ mạng (15.000 mẫu)**: Phân tích độ dài câu (kiểm chứng ngưỡng `max_length=128` cho PhoBERT / ViSoBERT / CafeBERT), thống kê tần suất *Teencode* và *Emoji*.

---

## 📁 Cấu Trúc Thư Mục `3.EDA/`

```text
3.EDA/
├── README.md                           # Tài liệu báo cáo chi tiết Giai đoạn 3 (file này)
├── scripts/
│   ├── filter_sample_15k.py            # Script tái lập 10k cũ, lọc sạch đợt 2 (+5k mới) và gộp liền mạch 15k
│   ├── export_excel_annotation.py      # Script xuất file Excel có Guideline, Dropdown & Conditional Formatting cho 3 người
│   ├── generate_figures.py             # Script vẽ và xuất 4 biểu đồ EDA độ phân giải cao (DPI=300) cho tập 15k
│   ├── generate_and_execute_notebook.py # Script sinh lại và thực thi Notebook
│   └── execute_notebook_inprocess.py   # Script thực thi tự động các cell và xuất outputs cho Notebook
├── notebooks/
│   └── eda_raw_and_sampled.ipynb       # Jupyter Notebook hoàn chỉnh có sẵn outputs và phân tích học thuật (15k)
├── data/
│   ├── dataset_15000_unlabeled.csv     # Bộ dữ liệu 15.000 đánh giá cân bằng 5.000:5.000:5.000 cho LLM gán nhãn
│   ├── gold_standard_200_template.csv  # Mẫu đối chứng 200 đánh giá (ẨN số sao) định dạng CSV
│   ├── gold_standard_200_template.xlsx # Mẫu đối chứng 200 đánh giá định dạng Excel (2 sheets: Hướng dẫn + Gán nhãn)
│   └── annotation_3_members/           # Thư mục chứa 3 file Excel độc lập cho 3 thành viên gán nhãn
│       ├── annotator_1.xlsx            # File gán nhãn của Thành viên 1
│       ├── annotator_2.xlsx            # File gán nhãn của Thành viên 2
│       └── annotator_3.xlsx            # File gán nhãn của Thành viên 3
└── figures/                            # Thư mục lưu trữ biểu đồ trực quan hóa độ phân giải cao (300 DPI)
    ├── star_distribution_comparison.png  # So sánh phân bố số sao trước (thô) và sau lấy mẫu (15k)
    ├── word_count_analysis.png           # Phân bố độ dài từ & Boxplot theo nhóm cảm xúc (15k)
    ├── teencode_and_emoji_stats.png      # Tỷ lệ sử dụng Emoji & Top 10 Teencode (15k)
    └── location_and_category_dist.png    # Phân bố địa lý và danh mục ngành hàng F&B (15k)
```

---

## 📊 1. Quy Trình Làm Sạch & Lấy Mẫu Phân Tầng (10k + 5k → 15k)

### 1.1. Phễu Lọc Dữ Liệu (Data Filtering Funnel)

| Bước thực hiện | Đợt 1 (`stt_quan` ≤ 1500) | Đợt 2 (`stt_quan` > 1500) | Tổng hợp 2 đợt | Ghi chú |
| :--- | :---: | :---: | :---: | :--- |
| **0. Dữ liệu thô ban đầu** | **42.273** (1.414 quán) | **22.506** (832 quán) | **64.779** (2.246 quán) | Đọc từ `2.Crawl_data/data/fnb_reviews_30_per_place.csv` |
| **1. Khử khuyết thiếu (NaN)** | 42.008 (-265) | 22.419 (-87) | **64.427** (-352) | Loại dòng thiếu `so_sao` hoặc `noi_dung_review` |
| **2. Làm sạch & Lọc độ dài** | 41.930 (-78) | 22.383 (-36) | **64.313** (-114) | Xóa tag Google Translate, yêu cầu $\ge 4$ từ & chữ cái |
| **3. Khử trùng lặp nội bộ** | 41.652 (-278) | 22.309 (-74) | **63.961** (-352) | `drop_duplicates(subset=['noi_dung_review'])` từng đợt |
| **4. Khử trùng chéo giữa 2 đợt** | 41.652 | 22.199 (-110) | **63.851** (-110) | Loại bình luận đợt 2 trùng nội dung với tập sạch đợt 1 |
| **5. Lấy mẫu phân tầng (`seed=42`)** | **10.000** (`REV_00001..10000`) | **5.000** (`REV_10001..15000`) | **15.000** | Gộp liền mạch, phủ **2.221 `place_id`** |

### 1.2. Giải Quyết Mất Cân Bằng Nhãn (Class Imbalance)

Trong **63.851** đánh giá sạch sau lọc, 5 sao chiếm **51,57%** (tổng nhóm tích cực 4–5 sao chiếm **72,55%**), trong khi 3 sao chỉ chiếm **8,21%** (5.245 mẫu). Nhờ bổ sung đợt 2 có **1.756** mẫu 3 sao sạch khả dụng, tập hợp nhất **15.000 mẫu** đạt cân bằng hoàn hảo:

| Nhóm cảm xúc | Số sao | Tập sạch tổng (63.851) | Đợt 1 (`1..10.000`) | Đợt 2 (`10.001..15.000`) | Tổng 15k | Tỷ lệ 15k (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tiêu cực (Negative)** | 1.0 & 2.0 sao | 12.279 (19,23%) | 3.333 | 1.667 | **5.000** | **33,33%** |
| *(Trong đó: 1 sao)* | 1.0 sao | 9.477 (14,84%) | 2.546 | 1.273 | 3.819 | 25,46% |
| *(Trong đó: 2 sao)* | 2.0 sao | 2.802 (4,39%) | 787 | 394 | 1.181 | 7,87% |
| **Trung tính (Neutral)** | 3.0 sao | 5.245 (8,21%) | 3.334 | 1.666 | **5.000** | **33,33%** |
| **Tích cực (Positive)** | 4.0 & 5.0 sao | 46.327 (72,55%) | 3.333 | 1.667 | **5.000** | **33,33%** |
| *(Trong đó: 4 sao)* | 4.0 sao | 13.399 (20,98%) | 991 | 451 | 1.442 | 9,61% |
| *(Trong đó: 5 sao)* | 5.0 sao | 32.928 (51,57%) | 2.342 | 1.216 | 3.558 | 23,72% |
| **Tổng cộng** | - | **63.851 (100%)** | **10.000** | **5.000** | **15.000** | **100%** |

![So sánh phân bố số sao trước và sau lấy mẫu](figures/star_distribution_comparison.png)

---

## 📈 2. Phân Tích Độ Dài Văn Bản & Luận Cứ Ngưỡng PhoBERT (15.000 Mẫu)

### 2.1. Thống Kê Độ Dài Từ (Word Count)

- **Số từ trung bình (Mean)**: **64,42 từ**
- **Trung vị (Median)**: **44,00 từ**
- **Độ lệch chuẩn (Std)**: **67,30 từ**
- **Phân vị 90% (P90)**: **135,00 từ**
- **Phân vị 95% (P95)**: **190,00 từ**
- **Phân vị 99% (P99)**: **336,01 từ**
- **Tỷ lệ bình luận $\le 128$ từ**: **89,09%**

![Phân tích độ dài bình luận và ngưỡng PhoBERT](figures/word_count_analysis.png)

### 2.2. Luận Chứng Thực Nghiệm Cho Ngưỡng Tokenization
Trong các mô hình Transformer tiếng Việt (PhoBERT `vinai/phobert-base-v2`, ViSoBERT, CafeBERT), chi phí Self-Attention tỷ lệ $O(L^2)$:
- Ngưỡng **`max_length = 128`** bao phủ trọn vẹn **89,09%** đánh giá và giảm **4 lần** chi phí Attention so với 256.
- Mức độ phủ giảm nhẹ từ 90,51% (10k) xuống 89,09% (15k) do 5.000 mẫu mới có tỷ lệ bung nút "Xem thêm" đầy đủ hơn (tỷ lệ bình luận bị cắt dấu `…` ở đợt 2 chỉ còn **1,64%** so với 9,41% ở đợt 1), giúp văn bản giữ trọn ngữ cảnh dài hơn ở phần cuối câu. Khi fine-tuning có thể thử nghiệm đối chứng giữa `max_length=128` và `max_length=256` (bao phủ >95% mẫu).

### 2.3. Tương Phản Độ Dài Giữa Các Nhóm Cảm Xúc (Boxplot Insights)

| Nhóm cảm xúc | Số lượng mẫu | Độ dài trung bình (Mean) | Trung vị (Median) | Độ lệch chuẩn (Std) |
| :--- | :---: | :---: | :---: | :---: |
| **Tiêu cực (1–2 sao)** | 5.000 | **75,03 từ** | **52,0 từ** | 75,49 |
| **Trung tính (3 sao)** | 5.000 | **65,95 từ** | **46,0 từ** | 67,24 |
| **Tích cực (4–5 sao)** | 5.000 | **52,28 từ** | **35,0 từ** | 55,76 |

---

## 💬 3. Đặc Trưng Ngôn Ngữ Mạng: Teencode & Emoji (15.000 Mẫu)

![Thống kê Emoji và Teencode](figures/teencode_and_emoji_stats.png)

### 3.1. Thói Quen Sử Dụng Biểu Tượng Cảm Xúc (Emoji)
- **Tỷ lệ trung bình toàn bộ 15.000 mẫu**: **9,61%** bình luận có chứa ít nhất 1 biểu tượng cảm xúc.
- **Theo nhóm cảm xúc**:
  - Nhóm Tích cực (4–5 sao): **11,24%** (mức 5 sao đạt **12,76%**).
  - Nhóm Tiêu cực (1–2 sao): **8,84%** (mức 1 sao đạt **8,25%**).
  - Nhóm Trung tính (3 sao): **8,76%**.

### 3.2. Top 10 Từ Lóng / Teencode Phổ Biến Nhất

| Hạng | Từ lóng / Teencode | Từ gốc chuẩn hóa | Tổng số lần xuất hiện | Số bình luận chứa từ |
| :---: | :--- | :--- | :---: | :---: |
| **1** | `ko` | không | 5.328 lần | 2.606 review |
| **2** | `k` | không | 2.673 lần | 1.457 review |
| **3** | `ok` | ổn / đồng ý | 1.298 lần | 1.130 review |
| **4** | `đc` | được | 997 lần | 767 review |
| **5** | `nv` | nhân viên | 916 lần | 640 review |
| **6** | `kh` | không / khách hàng | 426 lần | 234 review |
| **7** | `vs` | với | 346 lần | 288 review |
| **8** | `dc` | được | 328 lần | 269 review |
| **9** | `oke` | ok / được | 265 lần | 241 review |
| **10** | `mn` | mọi người | 238 lần | 213 review |

---

## 🗺️ 4. Phân Bố Không Gian Địa Lý & Ngành Hàng Ẩm Thực (15.000 Mẫu)

![Phân bố địa lý và loại hình ẩm thực](figures/location_and_category_dist.png)

- **Cân bằng địa lý giữa 2 thành phố**:
  - **Hà Nội**: 7.590 mẫu (**50,60%**)
  - **TP. Hồ Chí Minh**: 7.410 mẫu (**49,40%**)
- **Top 5 quận/huyện đóng góp nhiều đánh giá nhất**:
  1. Hoàn Kiếm (Hà Nội): 916 mẫu
  2. Đống Đa (Hà Nội): 898 mẫu
  3. Ba Đình (Hà Nội): 760 mẫu
  4. Quận 2 (TP.HCM): 629 mẫu
  5. Hai Bà Trưng (Hà Nội): 627 mẫu
- **Phân bổ danh mục ngành hàng F&B (15.000 mẫu)**:
  - Quán phở/bún: 2.961 mẫu (19,7%)
  - Nhà hàng: 2.930 mẫu (19,5%)
  - Quán café: 2.321 mẫu (15,5%)
  - Quán nhậu/Bar: 1.681 mẫu (11,2%)
  - Quán lẩu: 1.323 mẫu (8,8%)
  - Tiệm bánh: 1.025 mẫu (6,8%)
  - Quán nướng/BBQ: 962 mẫu (6,4%)
  - Quán ăn, Cơm niêu/Quán cơm, Buffet, Trà sữa: 1.797 mẫu (12,0%)

---

## 🎯 5. Tập Đối Chứng Chuẩn ABSA (Gold Standard - 200 Mẫu, 5 Khía Cạnh × 3 Cực Cảm Xúc)

File `3.EDA/data/gold_standard_200_template.csv` và bộ 3 file Excel trong `3.EDA/data/annotation_3_members/` giữ nguyên 200 mẫu chuẩn phân tầng trích xuất từ `REV_00001`–`REV_10000` (66 Tiêu cực, 68 Trung tính, 66 Tích cực; ẩn cột `so_sao`) và **khớp 100%** với `dataset_15000_unlabeled.csv`:
- **5 Khía cạnh**: `FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`.
- **4 Giá trị gán**: `POSITIVE`, `NEGATIVE`, `NEUTRAL`, `NONE`.
- **Kiểm định đồng thuận**: Tính *Average Pairwise Cohen's Kappa* ($\kappa = \frac{\kappa_{12} + \kappa_{23} + \kappa_{13}}{3}$) và *Fleiss' Kappa* giữa 3 thành viên trước khi đối sánh với LLM trên tập 15.000 mẫu.

---

## 🚀 6. Hướng Dẫn Tái Lập Kết Quả (Reproducibility)

```bash
# 1. Lọc bổ sung 5.000 mẫu sạch, kiểm chứng 10k cũ và xuất dataset_15000_unlabeled.csv
python -X utf8 3.EDA/scripts/filter_sample_15k.py

# 2. (Nếu cần xuất lại bộ Excel 200 mẫu cho 3 thành viên)
python -X utf8 3.EDA/scripts/export_excel_annotation.py

# 3. Vẽ và xuất 4 biểu đồ độ phân giải cao (DPI=300) vào 3.EDA/figures/
python -X utf8 3.EDA/scripts/generate_figures.py

# 4. Tạo và thực thi toàn bộ cells vào Jupyter Notebook
python -X utf8 3.EDA/scripts/generate_and_execute_notebook.py
```

Sau khi chạy xong, mở trực tiếp `3.EDA/notebooks/eda_raw_and_sampled.ipynb` để xem toàn bộ bảng thống kê và biểu đồ đã render sẵn.
