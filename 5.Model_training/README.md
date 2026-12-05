# 5.Model_training – Huấn luyện model ABSA

Giai đoạn 5: huấn luyện và so sánh 4 model trên bộ dữ liệu 15.000 review đã gán nhãn ở giai đoạn 4 (`4.LLM_labeling/data/dataset_15000_labeled.csv`). Mỗi review có nhãn cho 5 khía cạnh `FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`, mỗi khía cạnh 1 trong 4 nhãn `POSITIVE`, `NEGATIVE`, `NEUTRAL`, `NONE`.

## 📁 Cấu trúc thư mục

```text
5.Model_training/
├── README.md
├── scripts/
│   └── split_data.py            # Chia dữ liệu train/dev/test_llm/test_gold
├── data/
│   ├── train.csv                # 11.840 review (nhãn LLM)
│   ├── dev.csv                  # 1.480 review (nhãn LLM) - chọn tham số, dừng sớm
│   ├── test_llm.csv             # 1.480 review (nhãn LLM) - Test A: so sánh các model
│   └── test_gold.csv            # 200 review (nhãn người gán) - Test B: kiểm chứng với nhãn chuẩn
├── notebooks/
│   ├── 1_tfidf.ipynb            # TF-IDF + Logistic Regression / SVM (baseline)
│   ├── 2_bilstm.ipynb           # BiLSTM + embedding fastText tiếng Việt
│   ├── 3_phobert.ipynb          # PhoBERT (vinai/phobert-base-v2)
│   └── 4_visobert.ipynb         # ViSoBERT (uitnlp/visobert)
└── docs/                        # Hướng dẫn chạy và chỉnh tham số cho từng model (Word)
```

## 🔀 Chia dữ liệu

- 14.800 review do LLM gán nhãn được chia **80/10/10** thành train/dev/test_llm, stratify theo nhãn `SERVICE` + `AMBIENCE` (2 khía cạnh có nhãn `NEUTRAL` hiếm nhất: 3,0% và 5,1%), seed 42.
- 200 review gold do 3 thành viên gán nhãn làm **test_gold**. Test trên tập này đo độ chính xác của model so với nhãn của người, không phụ thuộc vào sai sót của LLM.

```bash
python -X utf8 5.Model_training/scripts/split_data.py
```

## ⚙️ Thiết lập chung cho 4 model

- **Tiền xử lý:** chữ thường, giữ emoji, rút gọn ký tự lặp, chuẩn hoá teencode bằng từ điển. PhoBERT tách từ thêm bằng `pyvi`.
- **Chỉ số chính:** Macro-F1 (4 nhãn) từng khía cạnh và trung bình 5 khía cạnh; có thêm accuracy và khoảng tin cậy bootstrap 95% trên test_gold.
- **Chọn tham số chỉ dựa trên dev**; tập test chỉ đánh giá ở lần chạy cuối (`FINAL_RUN = True`), kết quả là trung bình ± độ lệch chuẩn qua 3 seed.
- Trọng số lớp (class weight) và dừng sớm theo Macro-F1 dev cho các model học sâu.
- Notebook chạy trên **Google Colab** hoặc **Kaggle** (GPU T4); dữ liệu đặt ở `My Drive/IE403_data`, kết quả lưu ở `My Drive/IE403_results/<model>`.
