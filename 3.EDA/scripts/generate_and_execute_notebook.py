#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_and_execute_notebook.py
--------------------------------
Script tự động sinh Jupyter Notebook `3.EDA/notebooks/eda_raw_and_sampled.ipynb`
cho tập dữ liệu mở rộng 15.000 mẫu (10.000 mẫu ban đầu + 5.000 mẫu bổ sung liền mạch),
với đầy đủ markdown học thuật, code trực quan hóa và thực thi để lưu outputs.
"""

import os
import sys
import nbformat as nbf
from nbclient import NotebookClient

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

BASE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "notebooks")
NOTEBOOK_PATH = os.path.join(BASE_DIR, "eda_raw_and_sampled.ipynb")


def create_notebook():
    nb = nbf.v4.new_notebook()
    cells = []

    # =========================================================================
    # CELL 1: Tiêu đề Markdown
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""# BÁO CÁO KHÁM PHÁ VÀ TRỰC QUAN HÓA DỮ LIỆU (EDA)
## Đồ Án Môn Học: Khai Thác Dữ Liệu Truyền Thông Xã Hội (IE403)
### Đề tài: Phân Tích Cảm Xúc Đa Khía Cạnh (ABSA) Đánh Giá F&B Trên Google Maps — Tập Dữ Liệu Mở Rộng 15.000 Mẫu

---

**Mục tiêu nghiên cứu của giai đoạn 3.EDA:**
1. **Khám phá và đánh giá chất lượng tập dữ liệu thô (Raw Data Profiling)**: Đánh giá toàn bộ **64.779** bản ghi đánh giá ẩm thực cào từ **2.246** cơ sở F&B có đánh giá (trong danh sách 2.400 quán tại Hà Nội và TP.HCM, qua 2 đợt cào nối tiếp); nhận diện tỷ lệ khuyết thiếu (missing data) và sự mất cân bằng nghiêm trọng về số sao (class imbalance).
2. **Quy trình làm sạch dữ liệu (Data Cleaning & Normalization)**: Loại bỏ các chuỗi dịch tự động của Google, loại bỏ bình luận rác/quá ngắn (< 4 từ), khử trùng lặp hoàn toàn cả nội bộ lẫn chéo giữa 2 đợt cào.
3. **Ẩn danh hóa (Data Anonymization)**: Loại bỏ tên tài khoản cá nhân của người đánh giá và URL Google Maps, mã hóa cơ sở F&B thành `place_id` (`P0001`–`P2400`).
4. **Chiến lược lấy mẫu phân tầng nối tiếp cân bằng (10.000 + 5.000 = 15.000 mẫu)**:
   - Bảo toàn nguyên vẹn **10.000 mẫu đầu** (`REV_00001`–`REV_10000`: 3.333 Tiêu cực, 3.334 Trung tính, 3.333 Tích cực).
   - Bổ sung liền mạch **5.000 mẫu sạch mới** từ các quán đợt 2 (`REV_10001`–`REV_15000`: 1.667 Tiêu cực, 1.666 Trung tính, 1.667 Tích cực).
   - Tổng hợp thành tập **15.000 mẫu** cân bằng tuyệt đối **5.000 : 5.000 : 5.000** (33.33% mỗi cực cảm xúc).
5. **Khảo sát đặc trưng ngôn ngữ tự nhiên (NLP Characteristics)**: Phân tích độ dài câu (đánh giá ngưỡng `max_length=128` cho các mô hình Transformer như PhoBERT, ViSoBERT, CafeBERT), thống kê tần suất từ lóng (Teencode) và biểu tượng cảm xúc (Emoji).
6. **Kiểm chứng bộ mẫu chuẩn đối chứng (Gold Standard - 200 mẫu)**: Đảm bảo tính nhất quán 100% của bộ 200 mẫu gán nhãn độc lập theo cấu trúc **5 khía cạnh ABSA (`FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`) × 3 cực cảm xúc (`POSITIVE`, `NEUTRAL`, `NEGATIVE` + `NONE`)** nằm trọn vẹn trong tập 15.000 mẫu."""))

    # =========================================================================
    # CELL 2: Setup Environment
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""import os
import re
import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Segoe UI', 'Arial', 'Calibri', 'Tahoma', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

pd.set_option('display.max_columns', None)
pd.set_option('display.max_colwidth', 100)

print("✅ Đã nạp thành công các thư viện phân tích dữ liệu và thiết lập đồ họa!")"""))

    # =========================================================================
    # CELL 3: Markdown Phần 1
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""---
## PHẦN 1: KHÁM PHÁ TẬP DỮ LIỆU THÔ (RAW DATASET PROFILING)

Tập dữ liệu thô trong `2.Crawl_data/data/fnb_reviews_30_per_place.csv` bao gồm **64.779** đánh giá thu thập nối tiếp từ **2.246** cơ sở F&B (trong tổng số 2.400 quán tại TP.HCM và Hà Nội):
- **Đợt 1 (`stt_quan` 1–1.500)**: 42.273 đánh giá từ 1.414 quán.
- **Đợt 2 bổ sung (`stt_quan` 1.501–2.400)**: 22.506 đánh giá từ 832 quán."""))

    # =========================================================================
    # CELL 4: Code đọc dữ liệu thô
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""raw_csv_path = "../../2.Crawl_data/data/fnb_reviews_30_per_place.csv"
df_raw = pd.read_csv(raw_csv_path)

print(f"Tổng số dòng dữ liệu thô: {len(df_raw):,} dòng")
print(f"Tổng số cột: {df_raw.shape[1]} cột")
print(f"Số quán thực tế có review: {df_raw['stt_quan'].nunique():,} quán")
print(f"  - Đợt 1 (stt_quan <= 1500): {(df_raw['stt_quan'] <= 1500).sum():,} dòng ({df_raw[df_raw['stt_quan'] <= 1500]['stt_quan'].nunique():,} quán)")
print(f"  - Đợt 2 (stt_quan >  1500): {(df_raw['stt_quan'] >  1500).sum():,} dòng ({df_raw[df_raw['stt_quan'] >  1500]['stt_quan'].nunique():,} quán)")
print("\\nDanh sách các cột:")
for i, col in enumerate(df_raw.columns, 1):
    print(f"  {i}. {col} (Kiểu: {df_raw[col].dtype})")

df_raw.head(3)"""))

    # =========================================================================
    # CELL 5: Khuyết thiếu (Missing Values)
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""null_counts = df_raw.isnull().sum()
null_pct = (null_counts / len(df_raw)) * 100
missing_df = pd.DataFrame({
    'Số lượng khuyết (NaN)': null_counts,
    'Tỷ lệ khuyết (%)': null_pct.round(3)
})
missing_df = missing_df[missing_df['Số lượng khuyết (NaN)'] > 0]
print("Bảng thống kê các trường bị khuyết thiếu trong tập thô:")
missing_df"""))

    # =========================================================================
    # CELL 6: Markdown Phân tích phân bố số sao thô
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""### Nhận định về chất lượng tập thô & Sự mất cân bằng số sao (Class Imbalance)
- Dữ liệu khuyết thiếu chủ yếu tập trung ở cột `so_sao` (320 dòng) và `noi_dung_review` (32 dòng), chiếm tỷ lệ rất nhỏ (**0,54%** tổng số dòng sau khi gộp điều kiện loại NaN — 352/64.779 dòng).
- Hãy kiểm tra phân bố tần suất của cột `so_sao` trên toàn bộ tập thô để đánh giá mức độ thiên lệch cảm xúc của người dùng Google Maps."""))

    # =========================================================================
    # CELL 7: Code phân bố số sao thô
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""star_counts = df_raw['so_sao'].dropna().value_counts().sort_index()
star_pct = (star_counts / star_counts.sum()) * 100

star_summary_raw = pd.DataFrame({
    'Số lượng đánh giá': star_counts,
    'Tỷ lệ phần trăm (%)': star_pct.round(2)
})
print("Phân bố số sao trong tập dữ liệu thô (64.459 dòng có số sao):")
display(star_summary_raw)

pos_raw_pct = star_pct.loc[[4.0, 5.0]].sum()
neg_raw_pct = star_pct.loc[[1.0, 2.0]].sum()
neu_raw_pct = star_pct.loc[3.0]
print(f"-> Tỷ lệ nhóm Tích cực (4-5 sao) : {pos_raw_pct:.2f}% (Chiếm áp đảo)")
print(f"-> Tỷ lệ nhóm Tiêu cực (1-2 sao) : {neg_raw_pct:.2f}%")
print(f"-> Tỷ lệ nhóm Trung tính (3 sao) : {neu_raw_pct:.2f}% (Rất khan hiếm)")"""))

    # =========================================================================
    # CELL 8: Markdown Phần 2
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""---
## PHẦN 2: QUY TRÌNH TIỀN XỬ LÝ & LẤY MẪU PHÂN TẦNG NỐI TIẾP 15.000 DÒNG

Nhằm mở rộng quy mô dữ liệu nhưng vẫn bảo toàn hoàn toàn 10.000 mẫu chuẩn trước đó, quy trình `filter_sample_15k.py` thực hiện hai nhánh lọc song song theo cùng bộ tiêu chuẩn nghiêm ngặt:
1. **Làm sạch văn bản**: Loại bỏ các nhãn dịch tự động Google Maps `(Dịch bởi Google)`, `(Translated by Google)`, `(Bản gốc)`, `(Original)` và chuẩn hóa khoảng trắng.
2. **Lọc chất lượng ngôn ngữ**: Yêu cầu độ dài $\\ge 4$ từ và chứa ký tự chữ cái tiếng Việt/Latin hợp lệ.
3. **Khử trùng lặp nội bộ & trùng chéo**: Đợt 1 (`stt_quan <= 1500`) cho **41.652** dòng sạch; Đợt 2 (`stt_quan > 1500`) lọc được 22.309 dòng sạch nội bộ, tiếp tục loại bỏ 110 dòng trùng lặp với đợt 1, còn **22.199** dòng sạch độc lập (tổng cộng **63.851** bình luận sạch duy nhất).
4. **Ẩn danh hóa**: Loại bỏ `ten_reviewer`, `google_maps_url`, mã hóa `stt_quan` sang `place_id` (`P0001`–`P2400`).
5. **Lấy mẫu phân tầng nối tiếp (`random_state=42`)**:
   - **10.000 mẫu đầu (`REV_00001`–`REV_10000`)**: giữ nguyên vẹn tuyệt đối (**3.333** Tiêu cực, **3.334** Trung tính, **3.333** Tích cực).
   - **5.000 mẫu bổ sung (`REV_10001`–`REV_15000`)**: lấy cân bằng từ tập sạch đợt 2 (**1.667** Tiêu cực, **1.666** Trung tính, **1.667** Tích cực).
   - **Tập gộp `dataset_15000_unlabeled.csv`**: đúng **15.000** mẫu cân bằng hoàn hảo **5.000 : 5.000 : 5.000** (**33,33%** mỗi cực)."""))

    # =========================================================================
    # CELL 9: Code nạp tập 15k
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""dataset_15k_path = "../data/dataset_15000_unlabeled.csv"
df_15k = pd.read_csv(dataset_15k_path)

print(f"Kích thước tập dữ liệu chuẩn mở rộng: {df_15k.shape}")
print(f"Số place_id duy nhất phủ trong 15k: {df_15k['place_id'].nunique():,}")
print(f"Số giá trị khuyết (NaN) toàn bảng   : {df_15k.isna().sum().sum()}")
print(f"Số nội dung review trùng lặp       : {df_15k['noi_dung_review'].duplicated().sum()}")
print(f"Danh sách các trường thông tin:\\n{df_15k.columns.tolist()}")

def assign_sentiment_group(s):
    if s in [1.0, 2.0]:
        return "Tiêu cực (1-2 sao)"
    elif s == 3.0:
        return "Trung tính (3 sao)"
    return "Tích cực (4-5 sao)"

df_15k['sentiment_group'] = df_15k['so_sao'].apply(assign_sentiment_group)

# Kiểm tra phân bố tổng thể và theo từng đợt nối tiếp
star_counts_15k = df_15k['so_sao'].value_counts().sort_index()
star_summary_15k = pd.DataFrame({
    'Số lượng mẫu (15k)': star_counts_15k,
    'Tỷ lệ (%)': (star_counts_15k / len(df_15k) * 100).round(2)
})
print("\\nPhân bố số sao sau khi lấy mẫu phân tầng (Tập 15.000 dòng):")
display(star_summary_15k)

batch_1 = df_15k.iloc[:10000]
batch_2 = df_15k.iloc[10000:]
group_comp = pd.DataFrame({
    'Đợt 1 (REV_00001..10000)': batch_1['sentiment_group'].value_counts(),
    'Đợt 2 (REV_10001..15000)': batch_2['sentiment_group'].value_counts(),
    'Tổng cộng (15.000)': df_15k['sentiment_group'].value_counts(),
})
group_comp['Tỷ lệ (%)'] = (group_comp['Tổng cộng (15.000)'] / len(df_15k) * 100).round(2)
print("\\nĐối chiếu cân bằng 3 nhóm cảm xúc qua 2 đợt:")
display(group_comp.loc[["Tiêu cực (1-2 sao)", "Trung tính (3 sao)", "Tích cực (4-5 sao)"]])"""))

    # =========================================================================
    # CELL 10: Markdown Phần 3
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""---
## PHẦN 3: TRỰC QUAN HÓA & ĐỐI SÁNH DỮ LIỆU CHUYÊN SÂU (TẬP 15.000 MẪU)

Chúng ta tiến hành khảo sát và đối sánh 4 khía cạnh trọng tâm trên tập 15.000 mẫu mới:
1. So sánh phân bố số sao trước (64.459 đánh giá thô có sao) và sau khi lấy mẫu phân tầng (15.000 đánh giá).
2. Phân tích phân bố độ dài từ (Word Count) và kiểm chứng ngưỡng `max_length=128` cho mô hình Transformer (PhoBERT).
3. Khảo sát đặc trưng ngôn ngữ mạng: Từ lóng (Teencode) và Biểu tượng cảm xúc (Emoji).
4. Phân bố không gian địa lý (Hà Nội vs TP.HCM) và phân loại hình thức ẩm thực."""))

    # =========================================================================
    # CELL 11: Markdown 3.1
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""### 3.1. So sánh phân bố số sao (Star Distribution Comparison)
Biểu đồ dưới đây minh họa sự chuyển dịch từ tập dữ liệu thô lệch mạnh về 5 sao (**51,8%**, nhóm 4–5 sao chiếm **72,7%**) sang tập chuẩn 15.000 dòng cân bằng chính xác **5.000 : 5.000 : 5.000** trên 3 cực cảm xúc."""))

    # =========================================================================
    # CELL 12: Code vẽ hình 1
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 2, figsize=(14, 5.8))
palette = ['#e74c3c', '#e67e22', '#f1c40f', '#2ecc71', '#27ae60']

raw_stars = df_raw['so_sao'].dropna().value_counts().sort_index()
total_raw = len(df_raw['so_sao'].dropna())
raw_pct = (raw_stars / total_raw) * 100

bars1 = axes[0].bar([f"{int(s)} sao" for s in raw_stars.index], raw_stars.values, color=palette, edgecolor='#333', linewidth=1.1, alpha=0.9)
axes[0].set_title(f"A. Phân Bố Số Sao Trước Lấy Mẫu\\n(Tập Thô: N = {total_raw:,} đánh giá)", fontsize=12, fontweight='bold', pad=10)
axes[0].set_xlabel("Đánh giá số sao (Rating)", fontsize=10.5, fontweight='bold')
axes[0].set_ylabel("Số lượng đánh giá", fontsize=10.5, fontweight='bold')
axes[0].grid(axis='y', linestyle='--', alpha=0.5)

for bar, count, pct in zip(bars1, raw_stars.values, raw_pct.values):
    axes[0].text(bar.get_x() + bar.get_width() / 2., bar.get_height() + max(raw_stars.values) * 0.015,
                 f"{count:,}\\n({pct:.1f}%)", ha='center', va='bottom', fontsize=9, fontweight='bold')
axes[0].set_ylim(0, max(raw_stars.values) * 1.15)

s_stars = df_15k['so_sao'].value_counts().sort_index()
total_15k = len(df_15k)
s_pct = (s_stars / total_15k) * 100

bars2 = axes[1].bar([f"{int(s)} sao" for s in s_stars.index], s_stars.values, color=palette, edgecolor='#333', linewidth=1.1, alpha=0.9)
axes[1].set_title(f"B. Phân Bố Số Sao Sau Lấy Mẫu Phân Tầng\\n(Tập Chuẩn: N = {total_15k:,} đánh giá)", fontsize=12, fontweight='bold', pad=10)
axes[1].set_xlabel("Đánh giá số sao (Rating)", fontsize=10.5, fontweight='bold')
axes[1].set_ylabel("Số lượng đánh giá", fontsize=10.5, fontweight='bold')
axes[1].grid(axis='y', linestyle='--', alpha=0.5)

for bar, count, pct in zip(bars2, s_stars.values, s_pct.values):
    axes[1].text(bar.get_x() + bar.get_width() / 2., bar.get_height() + max(s_stars.values) * 0.015,
                 f"{count:,}\\n({pct:.1f}%)", ha='center', va='bottom', fontsize=9, fontweight='bold')
axes[1].set_ylim(0, max(s_stars.values) * 1.15)

plt.tight_layout()
plt.show()"""))

    # =========================================================================
    # CELL 13: Markdown 3.2
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""### 3.2. Phân tích độ dài bình luận (Word Count) & Kiểm chứng ngưỡng `max_length=128` cho PhoBERT

Trong các mô hình Transformer như PhoBERT (`vinai/phobert-base-v2`), độ phức tạp tính toán của cơ chế Self-Attention tỷ lệ thuận với bình phương độ dài chuỗi đầu vào ($O(L^2)$). Dưới đây là kết quả đo lường phân bố độ dài từ trên toàn bộ **15.000 đánh giá**:"""))

    # =========================================================================
    # CELL 14: Code vẽ hình 2
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""df_15k['word_count'] = df_15k['noi_dung_review'].apply(lambda x: len(str(x).split()))

mean_wc = df_15k['word_count'].mean()
median_wc = df_15k['word_count'].median()
std_wc = df_15k['word_count'].std()
p90_wc = np.percentile(df_15k['word_count'], 90)
p95_wc = np.percentile(df_15k['word_count'], 95)
p99_wc = np.percentile(df_15k['word_count'], 99)
pct_128 = (df_15k['word_count'] <= 128).mean() * 100

print(f"--- BÁO CÁO THỐNG KÊ ĐỘ DÀI TỪ (N = {len(df_15k):,}) ---")
print(f"• Độ dài từ trung bình (Mean)   : {mean_wc:.2f} từ (Std = {std_wc:.2f})")
print(f"• Trung vị (Median)             : {median_wc:.0f} từ")
print(f"• Điểm phân vị thứ 90 (P90)     : {p90_wc:.2f} từ")
print(f"• Điểm phân vị thứ 95 (P95)     : {p95_wc:.2f} từ")
print(f"• Điểm phân vị thứ 99 (P99)     : {p99_wc:.2f} từ")
print(f"• Tỷ lệ bình luận <= 128 từ     : {pct_128:.2f}%")

fig, axes = plt.subplots(1, 2, figsize=(15, 5.8))

wc_plot = df_15k['word_count'][df_15k['word_count'] <= 250]
sns.histplot(wc_plot, bins=50, kde=True, ax=axes[0], color='#3498db', edgecolor='#2980b9', alpha=0.6)
axes[0].axvline(128, color='#c0392b', linestyle='--', linewidth=2.2, label=f'Ngưỡng PhoBERT = 128 ({pct_128:.2f}% bao phủ)')
axes[0].axvline(median_wc, color='#27ae60', linestyle=':', linewidth=2, label=f'Trung vị (Median) = {median_wc:.0f} từ')
axes[0].axvline(mean_wc, color='#8e44ad', linestyle='-.', linewidth=2, label=f'Trung bình (Mean) = {mean_wc:.2f} từ')

axes[0].set_title(f"A. Phân Bố Độ Dài Bình Luận (N = {len(df_15k):,})\\n& Kiểm Chứng Ngưỡng Tokenization PhoBERT", fontsize=12, fontweight='bold', pad=10)
axes[0].set_xlabel("Số lượng từ (Word count)", fontsize=10.5, fontweight='bold')
axes[0].set_ylabel("Số lượng bình luận", fontsize=10.5, fontweight='bold')
axes[0].set_xlim(0, 250)
axes[0].legend(loc='upper right', fontsize=9.5)
axes[0].grid(True, linestyle='--', alpha=0.5)

group_order = ["Tiêu cực (1-2 sao)", "Trung tính (3 sao)", "Tích cực (4-5 sao)"]
group_colors = ['#e74c3c', '#f39c12', '#2ecc71']

sns.boxplot(
    x='sentiment_group', y='word_count', hue='sentiment_group', hue_order=group_order, legend=False,
    data=df_15k, order=group_order, palette=group_colors, ax=axes[1],
    showmeans=True, meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "black", "markersize": 6.5},
    fliersize=2.5, linewidth=1.2
)
axes[1].set_title("B. So Sánh Độ Dài Bình Luận Theo 3 Nhóm Cảm Xúc\\n(Hình thoi trắng là giá trị Trung Bình - Mean)", fontsize=12, fontweight='bold', pad=10)
axes[1].set_xlabel("Nhóm cảm xúc", fontsize=10.5, fontweight='bold')
axes[1].set_ylabel("Số lượng từ", fontsize=10.5, fontweight='bold')
axes[1].set_ylim(0, 220)
axes[1].grid(axis='y', linestyle='--', alpha=0.5)

grp_stats = df_15k.groupby('sentiment_group')['word_count'].agg(['mean', 'median', 'std']).loc[group_order]
print("\\nThống kê độ dài theo 3 nhóm cảm xúc:")
display(grp_stats.round(2))
for idx, (grp, row) in enumerate(grp_stats.iterrows()):
    axes[1].text(idx, row['mean'] + 6, f"Mean: {row['mean']:.1f}\\nMed: {row['median']:.0f}",
                 ha='center', va='bottom', fontsize=9, fontweight='bold',
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor=group_colors[idx], alpha=0.85))

plt.tight_layout()
plt.show()"""))

    # =========================================================================
    # CELL 15: Markdown Nhận định Word count
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""### Phân tích chuyên sâu về hành vi đánh giá trên tập 15.000 mẫu:
1. **Sự tương phản rõ rệt về độ dài giữa 3 nhóm cảm xúc**:
   - **Nhóm Tiêu cực (1–2 sao)**: Có độ dài lớn nhất với trung bình **75,03 từ**, trung vị **52,0 từ** (`std = 75,49`). Khách hàng không hài lòng thường tường thuật chi tiết nguyên nhân (chất lượng món, thái độ nhân viên, thời gian chờ, vệ sinh, giá cả).
   - **Nhóm Trung tính (3 sao)**: Trung bình **65,95 từ**, trung vị **46,0 từ** (`std = 67,24`). Phổ biến các câu khen–chê đan xen nhiều khía cạnh.
   - **Nhóm Tích cực (4–5 sao)**: Ngắn nhất với trung bình **52,28 từ**, trung vị **35,0 từ** (`std = 55,76`).
2. **Đánh giá ngưỡng `max_length = 128` cho mô hình Transformer**:
   - Toàn tập 15.000 mẫu có độ dài trung bình **64,42 từ**, trung vị **44 từ**, phân vị 90 là **135 từ**, phân vị 95 là **190 từ**.
   - Ngưỡng `128` từ vẫn bao phủ **89,09%** bình luận mà không bị cắt cụt (giảm nhẹ so với 90,51% ở tập 10k do phần 5.000 mẫu bổ sung có tỷ lệ mở rộng nút "Xem thêm" tốt hơn, tỷ lệ bị cắt dấu `…` chỉ còn 1,64% so với 9,41% ở đợt 1). Khi fine-tuning PhoBERT/ViSoBERT/CafeBERT, có thể dùng `max_length=128` (tối ưu tốc độ gấp 4 lần ở Attention) hoặc đối chứng với `max_length=256` (bao phủ >95% mẫu)."""))

    # =========================================================================
    # CELL 16: Markdown 3.3
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""### 3.3. Đặc trưng ngôn ngữ mạng: Từ lóng (Teencode) và Biểu tượng cảm xúc (Emoji)

Văn phong đánh giá thực tế trên Google Maps mang nhiều sắc thái ngôn ngữ mạng tiếng Việt:
- Tần suất cao từ viết tắt / teencode: `ko`, `k`, `ok`, `đc`, `nv`, `kh`, `vs`, `dc`, `oke`, `mn`...
- Emoji xuất hiện ở **9,61%** tổng bình luận tập 15.000 mẫu, tập trung cao nhất ở nhóm 5 sao (**12,76%**)."""))

    # =========================================================================
    # CELL 17: Code vẽ hình 3
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""emoji_pattern = re.compile(r'[\U00010000-\U0010ffff\u2600-\u27bf]')
df_15k['has_emoji'] = df_15k['noi_dung_review'].apply(lambda x: bool(emoji_pattern.search(str(x))))
emoji_rates = (df_15k.groupby('sentiment_group')['has_emoji'].mean() * 100).loc[group_order]
print(f"Tỷ lệ Emoji tổng thể (15k): {df_15k['has_emoji'].mean()*100:.2f}%")
print(f"  - Nhóm Tiêu cực : {emoji_rates.iloc[0]:.2f}% (1 sao: {df_15k[df_15k['so_sao']==1.0]['has_emoji'].mean()*100:.2f}%)")
print(f"  - Nhóm Trung tính: {emoji_rates.iloc[1]:.2f}%")
print(f"  - Nhóm Tích cực : {emoji_rates.iloc[2]:.2f}% (5 sao: {df_15k[df_15k['so_sao']==5.0]['has_emoji'].mean()*100:.2f}%)")

teencode_dict = {
    'ko (không)': r'\\bko\\b',
    'k (không)': r'\\bk\\b',
    'ok (ổn / đồng ý)': r'\\bok\\b',
    'đc (được)': r'\\bđc\\b',
    'nv (nhân viên)': r'\\bnv\\b',
    'kh (không / khách)': r'\\bkh\\b',
    'vs (với)': r'\\bvs\\b',
    'dc (được)': r'\\bdc\\b',
    'oke (ok / được)': r'\\boke\\b',
    'mn (mọi người)': r'\\bmn\\b',
}

tc_counts = []
for label, pat in teencode_dict.items():
    regex = re.compile(pat, re.IGNORECASE)
    occ = df_15k['noi_dung_review'].apply(lambda t: len(regex.findall(str(t)))).sum()
    revs = df_15k['noi_dung_review'].apply(lambda t: bool(regex.search(str(t)))).sum()
    tc_counts.append({'label': label, 'count': occ, 'reviews': revs})

df_tc = pd.DataFrame(tc_counts).sort_values(by='count', ascending=True)
display(df_tc.sort_values(by='count', ascending=False).reset_index(drop=True))

fig, axes = plt.subplots(1, 2, figsize=(15, 5.8))

bars_em = axes[0].bar(emoji_rates.index, emoji_rates.values, color=group_colors, edgecolor='#333', linewidth=1.1, alpha=0.9, width=0.55)
axes[0].set_title("A. Tỷ Lệ Bình Luận Chứa Emoji Theo Nhóm Cảm Xúc", fontsize=12, fontweight='bold', pad=10)
axes[0].set_xlabel("Nhóm cảm xúc", fontsize=10.5, fontweight='bold')
axes[0].set_ylabel("Tỷ lệ bình luận có emoji (%)", fontsize=10.5, fontweight='bold')
axes[0].set_ylim(0, max(emoji_rates.values) * 1.3)
axes[0].grid(axis='y', linestyle='--', alpha=0.5)

for bar, val in zip(bars_em, emoji_rates.values):
    axes[0].text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.3, f"{val:.2f}%",
                 ha='center', va='bottom', fontsize=10.5, fontweight='bold')

bars_tc = axes[1].barh(df_tc['label'], df_tc['count'], color='#9b59b6', edgecolor='#2c3e50', linewidth=1, alpha=0.85, height=0.65)
axes[1].set_title(f"B. Top 10 Từ Lóng / Teencode Phổ Biến Nhất (N = {len(df_15k):,})", fontsize=12, fontweight='bold', pad=10)
axes[1].set_xlabel("Số lần xuất hiện trong 15.000 đánh giá", fontsize=10.5, fontweight='bold')
axes[1].set_ylabel("Từ lóng / Teencode", fontsize=10.5, fontweight='bold')
axes[1].grid(axis='x', linestyle='--', alpha=0.5)
axes[1].set_xlim(0, max(df_tc['count']) * 1.18)

for bar in bars_tc:
    w = bar.get_width()
    axes[1].text(w + max(df_tc['count']) * 0.02, bar.get_y() + bar.get_height() / 2.,
                 f"{int(w):,} lần", ha='left', va='center', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.show()"""))

    # =========================================================================
    # CELL 18: Markdown 3.4
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""### 3.4. Phân bố không gian địa lý và phân loại ẩm thực
Khảo sát sự cân bằng giữa Hà Nội (**50,60%**) và TP.HCM (**49,40%**) cùng các quận/huyện trọng điểm và 12 nhóm loại hình F&B trong tập 15.000 mẫu."""))

    # =========================================================================
    # CELL 19: Code vẽ hình 4
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""fig = plt.figure(figsize=(16, 6.5))
gs = fig.add_gridspec(1, 3, width_ratios=[1, 1.25, 1.45])

ax_city = fig.add_subplot(gs[0])
ax_dist = fig.add_subplot(gs[1])
ax_cat = fig.add_subplot(gs[2])

city_counts = df_15k['thanh_pho'].value_counts()
wedges, texts, autotexts = ax_city.pie(
    city_counts.values, labels=city_counts.index, autopct='%1.1f%%', pctdistance=0.77,
    startangle=140, colors=['#3498db', '#e67e22'],
    wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2),
    textprops=dict(fontsize=10.5, fontweight='bold')
)
for at in autotexts:
    at.set_color('white')
    at.set_weight('bold')
ax_city.set_title(f"A. Phân Bố Theo Thành Phố\\n(N = {len(df_15k):,} đánh giá)", fontsize=11.5, fontweight='bold', pad=10)

top_dist = df_15k['quan_huyen'].value_counts().head(10).sort_values(ascending=True)
bars_dist = ax_dist.barh(top_dist.index, top_dist.values, color='#1abc9c', edgecolor='#16a085', linewidth=1, alpha=0.88, height=0.65)
ax_dist.set_title("B. Top 10 Quận/Huyện Đóng Góp\\nNhiều Đánh Giá Nhất", fontsize=11.5, fontweight='bold', pad=10)
ax_dist.set_xlabel("Số lượng đánh giá", fontsize=10, fontweight='bold')
ax_dist.grid(axis='x', linestyle='--', alpha=0.5)
ax_dist.set_xlim(0, max(top_dist.values) * 1.18)

for bar in bars_dist:
    w = bar.get_width()
    ax_dist.text(w + max(top_dist.values) * 0.02, bar.get_y() + bar.get_height() / 2.,
                 f"{int(w):,}", ha='left', va='center', fontsize=8.5, fontweight='bold')

top_cat = df_15k['phan_loai'].value_counts().head(10).sort_values(ascending=True)
bars_cat = ax_cat.barh(top_cat.index, top_cat.values, color='#e74c3c', edgecolor='#c0392b', linewidth=1, alpha=0.85, height=0.65)
ax_cat.set_title("C. Top Loại Hình Ẩm Thực (F&B)\\nTrong Tập Dữ Liệu 15K", fontsize=11.5, fontweight='bold', pad=10)
ax_cat.set_xlabel("Số lượng đánh giá", fontsize=10, fontweight='bold')
ax_cat.grid(axis='x', linestyle='--', alpha=0.5)
ax_cat.set_xlim(0, max(top_cat.values) * 1.18)

for bar in bars_cat:
    w = bar.get_width()
    pct = (w / len(df_15k)) * 100
    ax_cat.text(w + max(top_cat.values) * 0.02, bar.get_y() + bar.get_height() / 2.,
                f"{int(w):,} ({pct:.1f}%)", ha='left', va='center', fontsize=8.5, fontweight='bold')

plt.tight_layout()
plt.show()"""))

    # =========================================================================
    # CELL 20: Markdown Phần 4
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""---
## PHẦN 4: KIỂM CHỨNG TẬP MẪU CHUẨN ĐỐI CHỨNG (GOLD STANDARD 200 MẪU - 5 KHÍA CẠNH ABSA)

File `gold_standard_200_template.csv` và bộ 3 file Excel trong `annotation_3_members/` vẫn được giữ nguyên hoàn toàn (66 Tiêu cực, 68 Trung tính, 66 Tích cực; ẩn cột `so_sao`) với cấu trúc **5 khía cạnh ABSA (`FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`) × 3 cực (`POSITIVE`, `NEUTRAL`, `NEGATIVE`) + `NONE`**. Toàn bộ 200 mã `id` thuộc phần `REV_00001`–`REV_10000` được bảo toàn 100% trong `dataset_15000_unlabeled.csv`."""))

    # =========================================================================
    # CELL 21: Code kiểm tra file 200 mẫu
    # =========================================================================
    cells.append(nbf.v4.new_code_cell("""gold_path = "../data/gold_standard_200_template.csv"
df_gold = pd.read_csv(gold_path)

matched = df_gold[['id', 'noi_dung_review']].merge(
    df_15k[['id', 'noi_dung_review', 'so_sao']], on='id', how='left', suffixes=('_gs', '_15k')
)
exact_match_cnt = (matched['noi_dung_review_gs'] == matched['noi_dung_review_15k']).sum()

print(f"Kích thước tập Gold Standard: {df_gold.shape}")
print(f"Cột `so_sao` có trong file không? -> {'so_sao' in df_gold.columns} (Đã ẩn hoàn toàn)")
print(f"Số mẫu khớp 100% ID & nội dung trong tập 15k: {exact_match_cnt} / {len(df_gold)}")
print("\\nDanh sách 13 cột trong Gold Standard (8 cột metadata + 5 cột khía cạnh ABSA):")
print(df_gold.columns.tolist())

df_gold[['id', 'place_id', 'thanh_pho', 'phan_loai', 'noi_dung_review', 'FOOD', 'SERVICE', 'PRICE', 'AMBIENCE', 'GENERAL']].head(3)"""))

    # =========================================================================
    # CELL 22: Markdown Phần 5
    # =========================================================================
    cells.append(nbf.v4.new_markdown_cell("""---
## PHẦN 5: KẾT LUẬN VÀ KẾ HOẠCH GIAI ĐOẠN TIẾP THEO

### 1. Tổng kết kết quả sau khi bổ sung 5.000 dòng (Tổng 15.000 mẫu):
- **Dữ liệu liền mạch & sạch 100%**: Cào bổ sung từ 1.500 lên **2.400 quán** (2.246 quán thu được review, **64.779** dòng thô); lọc sạch còn **63.851** bình luận duy nhất (0 NaN, 0 trùng nội bộ, 0 trùng chéo giữa 2 đợt), ẩn danh hóa qua `place_id`.
- **Cân bằng tuyệt đối 3 cực trên quy mô 15.000 dòng**: Giữ nguyên vẹn 10.000 mẫu cũ (`REV_00001`–`REV_10000`) và nối tiếp 5.000 mẫu mới (`REV_10001`–`REV_15000`: 1.667 Tiêu cực, 1.666 Trung tính, 1.667 Tích cực), đạt đúng **5.000 : 5.000 : 5.000** (`33,33%` mỗi cực).
- **Thông số mô hình hóa Transformer**: Tập 15.000 mẫu có độ dài trung bình **64,42 từ** (trung vị **44 từ**); ngưỡng `max_length=128` bao phủ **89,09%** bình luận (P95 = 190 từ).
- **Đặc trưng ngôn ngữ mạng**: **9,61%** bình luận chứa Emoji (nhóm 5★ đạt **12,76%**), dẫn đầu Teencode là `ko` (5.328 lần), `k` (2.673 lần), `ok` (1.298 lần), `đc` (997 lần), `nv` (916 lần).

### 2. Kế hoạch triển khai giai đoạn 4 (LLM-Assisted ABSA Labeling & Fine-tuning):
1. **Annotation 200 Gold Standard**: 3 thành viên gán nhãn độc lập trên `annotator_1.xlsx`, `annotator_2.xlsx`, `annotator_3.xlsx` và tính **Average Pairwise Cohen's Kappa** & **Fleiss' Kappa** cho từng khía cạnh trong 5 khía cạnh (`FOOD`, `SERVICE`, `PRICE`, `AMBIENCE`, `GENERAL`).
2. **Prompt Engineering & Multi-LLM Labeling**: Dùng Gemini Flash / Llama 3 / Gemma 3 gán nhãn đa khía cạnh cho toàn bộ **15.000 mẫu** (`dataset_15000_unlabeled.csv`), đối sánh chất lượng với Gold Standard 200.
3. **Huấn luyện & Đánh giá**: Fine-tuning và so sánh `PhoBERT-base-v2`, `ViSoBERT`, `CafeBERT` trên tập dữ liệu 15.000 mẫu chuẩn hóa."""))

    nb.cells = cells
    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"✅ Đã tạo file notebook: {NOTEBOOK_PATH}")


def execute_notebook():
    print("⏳ Đang thực thi toàn bộ cells trong notebook bằng nbclient...")
    with open(NOTEBOOK_PATH, "r", encoding="utf-8") as f:
        nb = nbf.read(f, as_version=4)

    client = NotebookClient(nb, timeout=600, kernel_name='python3', resources={'metadata': {'path': BASE_DIR}})
    client.execute()

    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print("✅ Đã hoàn tất thực thi và lưu executed outputs vào notebook!")


if __name__ == "__main__":
    create_notebook()
    from execute_notebook_inprocess import execute_notebook as exec_inprocess
    exec_inprocess()
