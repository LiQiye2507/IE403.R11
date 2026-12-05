# 4.LLM_labeling – Gán nhãn ABSA cho 15.000 review

Giai đoạn 4 của dự án: xây dựng bộ nhãn chuẩn (gold set) từ 3 người gán nhãn, đánh giá các LLM mã nguồn mở trên gold set, sau đó dùng model tốt nhất gán nhãn cho toàn bộ 15.000 review của `3.EDA/data/dataset_15000_unlabeled.csv`.

Mỗi review được gán nhãn cho **5 khía cạnh** `FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`, mỗi khía cạnh nhận 1 trong 4 nhãn `POSITIVE`, `NEGATIVE`, `NEUTRAL`, `NONE`.

---

## 📁 Cấu trúc thư mục

```text
4.LLM_labeling/
├── README.md                         # Tài liệu mô tả thư mục (file này)
├── annotators/                       # 200 review gán nhãn thủ công độc lập bởi 3 thành viên
│   ├── 1_Bao_annotator.xlsx
│   ├── 2_Canh_annotator.xlsx
│   └── 3_Bac_annotator.xlsx
├── gold/
│   ├── gold_set.xlsx                 # Gold set 200 review (bỏ phiếu đa số + nhóm chốt các ô bất đồng)
│   ├── gold_dev.xlsx                 # Tập dev 50 review
│   └── gold_test.xlsx                # Tập test 150 review
├── scripts/
│   ├── compute_kappa.py              # Cohen's Kappa từng cặp + Fleiss' Kappa cho 5 khía cạnh
│   ├── build_gold.py                 # Tạo gold set bằng bỏ phiếu đa số
│   └── split_dev_test.py             # Chia gold set thành dev/test giữ phân bố nhãn
├── notebooks/
│   ├── llm_labeling_eval.ipynb       # Đánh giá 4 LLM trên gold set (chạy trên Kaggle, có sẵn outputs)
│   └── llm_labeling_15k.ipynb        # Gán nhãn 15.000 review bằng gemma4:e4b (chạy trên Kaggle, có sẵn outputs)
├── results/
│   ├── kappa_result.csv              # Độ đồng thuận giữa 3 người gán nhãn
│   ├── llm_eval/
│   │   ├── llm_eval_metrics.csv      # Kappa & Macro-F1 từng khía cạnh, từng model, từng tập dev/test
│   │   ├── llm_eval_summary.csv      # Bảng tổng hợp Kappa/F1 trung bình
│   │   └── preds/                    # Nhãn dự đoán của từng model trên 200 review gold
│   └── llm_labels/
│       └── preds_gemma4_e4b.csv      # Nhãn gemma4:e4b cho 14.800 review (ngoài gold set)
└── data/
    └── dataset_15000_labeled.csv     # Bộ dữ liệu cuối: 15.000 review đã gán nhãn 5 khía cạnh
```

---

## 🔄 Quy trình

### Bước 1 – Độ đồng thuận giữa 3 người gán nhãn

200 review của bộ gold standard (`3.EDA/data/gold_standard_200_template.xlsx`) được 3 thành viên gán nhãn độc lập theo cùng một hướng dẫn. `compute_kappa.py` tính **Cohen's Kappa** cho từng cặp người gán và **Fleiss' Kappa** cho cả 3 người:

| Khía cạnh | Bảo–Cảnh | Bảo–Bắc | Cảnh–Bắc | **Fleiss** | Cả 3 đồng ý (%) |
|---|---|---|---|---|---|
| FOOD | 0.754 | 0.772 | 0.800 | **0.774** | 75.0 |
| SERVICE | 0.792 | 0.834 | 0.850 | **0.825** | 82.5 |
| PRICE | 0.686 | 0.652 | 0.794 | **0.710** | 77.0 |
| AMBIENCE | 0.784 | 0.860 | 0.802 | **0.815** | 83.0 |
| GENERAL | 0.443 | 0.744 | 0.495 | **0.546** | 56.0 |
| **Trung bình** | 0.692 | 0.772 | 0.748 | **0.734** | 74.7 |

Theo thang Landis & Koch, độ đồng thuận trung bình đạt mức **đáng kể (substantial, 0.61–0.80)**. `GENERAL` là khía cạnh khó nhất do ranh giới giữa nhận xét tổng thể và nhận xét về khía cạnh cụ thể khá mơ hồ.

### Bước 2 – Gold set

`build_gold.py` lấy nhãn theo **đa số (≥ 2/3 người)**. 11 ô mà cả 3 người gán 3 nhãn khác nhau được nhóm thảo luận và chốt nhãn trực tiếp trong `gold/gold_set.xlsx`.

### Bước 3 – Chia dev/test

`split_dev_test.py` chia gold set thành **dev 50** (dùng để chọn model) và **test 150** (dùng để báo cáo). Dữ liệu đa nhãn nên không stratify trực tiếp được: script thử 5.000 cách chia ngẫu nhiên (seed 42), chọn cách có phân bố nhãn của 5 khía cạnh và thành phố gần với toàn tập nhất, đồng thời đảm bảo mọi nhãn đều xuất hiện trong dev.

### Bước 4 – Đánh giá LLM trên gold set

`notebooks/llm_labeling_eval.ipynb` chạy 4 LLM mã nguồn mở qua **Ollama** trên **Kaggle (GPU T4 x2)**:

- Prompt dùng nguyên hướng dẫn gán nhãn của nhóm (định nghĩa khía cạnh, nhãn, trường hợp biên, 4 ví dụ mẫu); không dùng review nào trong dev/test làm ví dụ.
- Đầu ra bị ràng buộc bằng JSON schema nên model chỉ trả về đúng 4 nhãn hợp lệ; `temperature = 0`, `seed = 42`.
- `ENSEMBLE`: bỏ phiếu đa số của 3 model có Kappa trung bình trên dev cao nhất (qwen3.5:4b, gemma4:e4b, qwen3.5:9b).

| Model | Kappa dev | Kappa test | Macro-F1 dev | Macro-F1 test |
|---|---|---|---|---|
| **gemma4:e4b** | 0.736 | **0.804** | 0.767 | **0.812** |
| ENSEMBLE | 0.756 | 0.800 | 0.767 | 0.804 |
| qwen3.5:4b | 0.757 | 0.756 | 0.764 | 0.754 |
| qwen3.5:9b | 0.686 | 0.735 | 0.670 | 0.769 |
| llama3.1:8b | 0.626 | 0.689 | 0.633 | 0.713 |

Kappa từng khía cạnh trên tập test:

| Model | FOOD | SERVICE | PRICE | AMBIENCE | GENERAL |
|---|---|---|---|---|---|
| **gemma4:e4b** | 0.802 | 0.898 | **0.844** | 0.828 | 0.650 |
| ENSEMBLE | 0.847 | 0.918 | 0.761 | 0.827 | 0.647 |
| qwen3.5:4b | 0.811 | 0.877 | 0.643 | 0.797 | 0.652 |
| qwen3.5:9b | 0.846 | 0.900 | 0.647 | 0.806 | 0.478 |
| llama3.1:8b | 0.759 | 0.838 | 0.664 | 0.775 | 0.410 |

**Lựa chọn: gemma4:e4b.** Tập dev chỉ có 50 review nên chênh lệch trên dev dao động lớn; tính trên cả 200 review, gemma4:e4b (0.787) và ENSEMBLE (0.789) gần như ngang nhau, nhưng ENSEMBLE tốn gấp 3 lần thời gian chạy và làm giảm Kappa của `PRICE` (0.844 → 0.761) do hai model Qwen cùng yếu ở khía cạnh này. Kappa của gemma4:e4b so với gold set trên tập test (0.804) cao hơn độ đồng thuận giữa 3 người gán nhãn (Fleiss 0.734).

### Bước 5 – Gán nhãn 15.000 review

`notebooks/llm_labeling_15k.ipynb` dùng gemma4:e4b với đúng prompt của bước 4:

- 200 review thuộc gold set giữ nhãn của người gán; model gán 14.800 review còn lại.
- Giới hạn 128 token đầu ra và 120 giây/review để tránh model sinh chữ không dừng; review lỗi được gán lại ở lượt sau (tối đa 3 lượt).
- Kết quả lưu dần từng review nên có thể chạy tiếp ở phiên Kaggle sau nếu bị ngắt.
- Thời gian chạy thực tế: **~0,35 giây/review (~1,5 giờ)** trên GPU T4 x2, **0 review lỗi**.

Phân bố nhãn của `data/dataset_15000_labeled.csv` (%):

| Nhãn | FOOD | SERVICE | PRICE | AMBIENCE | GENERAL |
|---|---|---|---|---|---|
| POSITIVE | 29.8 | 21.5 | 10.6 | 24.0 | 16.9 |
| NEGATIVE | 29.0 | 37.1 | 18.3 | 18.8 | 32.9 |
| NEUTRAL | 20.6 | 3.0 | 10.3 | 5.1 | 6.7 |
| NONE | 20.6 | 38.3 | 60.8 | 52.1 | 43.5 |

Nhãn `NEUTRAL` rất hiếm ở `SERVICE` (3,0%) và `AMBIENCE` (5,1%), cần chú ý khi huấn luyện (dùng Macro-F1 làm chỉ số chính, cân nhắc class weight).

---

## 📄 Bộ dữ liệu cuối: `data/dataset_15000_labeled.csv`

CSV UTF-8 with BOM, 15.000 dòng, giữ nguyên thứ tự và các cột của `dataset_15000_unlabeled.csv`, thêm 6 cột:

| Cột | Mô tả |
|---|---|
| `FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL` | Nhãn `POSITIVE` / `NEGATIVE` / `NEUTRAL` / `NONE` |
| `nguon_nhan` | `gold` (200 review do người gán) hoặc `gemma4:e4b` (14.800 review do model gán) |

---

## ▶️ Cách chạy

```bash
cd 4.LLM_labeling/scripts
python -X utf8 compute_kappa.py     # in bảng Kappa, ghi results/kappa_result.csv
python -X utf8 split_dev_test.py    # tạo gold/gold_dev.xlsx, gold/gold_test.xlsx
```

`build_gold.py` không ghi đè `gold/gold_set.xlsx` đã chốt; chỉ chạy lại khi cần tạo gold set mới từ đầu.

Hai notebook chạy trên **Kaggle**: bật *Accelerator = GPU T4 x2* và *Internet = On*, thêm input là `gold_dev.xlsx`, `gold_test.xlsx` (và `dataset_15000_unlabeled.csv` với notebook gán 15k), rồi *Run All*. Notebook tự cài Ollama và tải model.
