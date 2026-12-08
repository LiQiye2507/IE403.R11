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
├── results/                     # tfidf/, bilstm/, phobert/, visobert/ - mỗi thư mục gồm:
│   ├── runs_log.csv             #   nhật ký mọi lần chỉnh tham số và lần chạy cuối
│   ├── ket_qua_cuoi.csv         #   F1 từng khía cạnh trên dev/test_llm/test_gold (trung bình 3 seed)
│   ├── ket_qua_tung_seed.csv    #   kết quả chi tiết từng seed
│   └── pred_test_llm.csv, pred_test_gold.csv   # nhãn dự đoán của seed tốt nhất theo dev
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

## 📊 Kết quả

Macro-F1 trung bình 5 khía cạnh, trung bình ± độ lệch chuẩn qua 3 seed (42, 43, 44):

| Model | dev | test_llm (1.480) | test_gold (200) | Thời gian train / seed |
|---|---|---|---|---|
| TF-IDF + Logistic Regression | 0,7062 | 0,7020 | 0,6889 | 1,6 phút |
| BiLSTM + fastText | 0,7569 ± 0,0019 | 0,7527 ± 0,0023 | 0,7203 ± 0,0042 | 1,7 phút |
| **PhoBERT** | **0,8471 ± 0,0015** | **0,8423 ± 0,0017** | **0,7835 ± 0,0048** | 22,4 phút |
| ViSoBERT | 0,8093 ± 0,0008 | 0,8105 ± 0,0024 | 0,7583 ± 0,0135 | 22,9 phút |

F1 từng khía cạnh (trung bình 3 seed), dạng `test_llm / test_gold`:

| Khía cạnh | TF-IDF | BiLSTM | PhoBERT | ViSoBERT |
|---|---|---|---|---|
| FOOD | 0,773 / 0,733 | 0,792 / 0,765 | **0,870 / 0,832** | 0,843 / 0,786 |
| SERVICE | 0,707 / 0,721 | 0,772 / 0,777 | **0,853 / 0,820** | 0,817 / 0,803 |
| PRICE | 0,709 / 0,676 | 0,795 / 0,750 | **0,893 / 0,776** | 0,847 / 0,744 |
| AMBIENCE | 0,660 / 0,715 | 0,741 / 0,667 | **0,827 / 0,795** | 0,797 / 0,765 |
| GENERAL | 0,661 / 0,600 | 0,663 / 0,643 | **0,769** / 0,693 | 0,748 / **0,694** |

**Tham số cuối** (chọn theo dev Macro-F1, chi tiết trong `results/<model>/runs_log.csv`):

| Model | Tham số |
|---|---|
| TF-IDF | n-gram từ 1–2, Logistic Regression, C = 10, class_weight = balanced |
| BiLSTM | fastText cc.vi.300, hidden 256, 1 lớp, dropout 0,5, lr 2e-3, batch 64, max_len 256, trọng số lớp sqrt |
| PhoBERT | lr 3e-5, batch 16, max_len 256, trọng số lớp sqrt, tối đa 10 epoch, dừng sớm sau 2 epoch |
| ViSoBERT | lr 2e-5, batch 16, max_len 256, trọng số lớp sqrt, tối đa 10 epoch, dừng sớm sau 2 epoch |

**Nhận xét:**
- Thứ hạng giống nhau trên cả 2 tập test: PhoBERT > ViSoBERT > BiLSTM > TF-IDF. Kết luận không phụ thuộc vào việc nhãn test do LLM hay do người gán.
- Điểm trên test_gold thấp hơn test_llm khoảng 3–6 điểm ở cả 4 model, vì model học từ nhãn của LLM nên mang theo cả sai sót của nhãn này.
- test_gold chỉ có 200 review nên dao động lớn hơn (ViSoBERT: 0,743–0,766 giữa các seed). So sánh giữa các model nên dựa chủ yếu trên test_llm.
- `max_len = 256` tốt hơn 128 cho cả 3 model học sâu: review dài thường nhắc tới nhiều khía cạnh hơn.
- GENERAL là khía cạnh khó nhất; nhãn NEUTRAL có F1 thấp nhất ở mọi khía cạnh do hiếm và dễ lẫn với POSITIVE/NEGATIVE.

**Lưu ý về tokenizer của ViSoBERT:** repo `uitnlp/visobert` chỉ có file `sentencepiece.bpe.model` (kiểu BPE). Bản `transformers` mới tự chuyển file này sang tokenizer kiểu Unigram nên cắt sai từ (`ngon` → `▁ng` + `on`, `món` → `▁m` + `ón`), dù từ vựng có sẵn `▁ngon`, `▁món`. Notebook mã hoá trực tiếp bằng `sentencepiece` và kiểm tra lại khi chạy. Trước khi sửa, ViSoBERT chỉ đạt 0,7599 trên test_llm và 0,7203 trên test_gold (ngang BiLSTM); sau khi sửa tăng khoảng 5 điểm.
