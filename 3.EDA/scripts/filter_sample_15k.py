#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
filter_sample_15k.py
--------------------
Đồ án môn học: Khai thác Dữ liệu Truyền thông Xã hội (IE403)
Nhiệm vụ:
  1. Đọc toàn bộ dữ liệu đánh giá F&B thô từ `2.Crawl_data/data/fnb_reviews_30_per_place.csv`.
  2. Áp dụng cùng quy trình làm sạch & ẩn danh hóa (Data Cleaning & Anonymization):
     - Loại bỏ NaN ở `so_sao`, `noi_dung_review`.
     - Xóa tag dịch tự động của Google: (Dịch bởi Google), (Translated by Google), (Bản gốc), (Original).
     - Chuẩn hóa khoảng trắng.
     - Lọc bình luận < 4 từ hoặc không có ký tự chữ cái tiếng Việt/Latin hợp lệ.
     - Khử trùng lặp nội dung review (`drop_duplicates(subset=['noi_dung_review'])`).
     - Mã hóa `stt_quan` -> `place_id` (P0001, P0002,...) và xóa `ten_reviewer`, `google_maps_url`.
  3. Tái lập và kiểm chứng khớp 100% 10.000 mẫu cũ (`stt_quan <= 1500`: REV_00001..REV_10000).
  4. Lọc sạch phần dữ liệu cào bổ sung (`stt_quan > 1500`), khử trùng chéo với tập sạch cũ,
     rồi lấy mẫu phân tầng đúng 5.000 mẫu mới cân bằng 3 mốc:
     - Tiêu cực (1.0 & 2.0 sao): 1.667 mẫu
     - Trung tính (3.0 sao)     : 1.666 mẫu
     - Tích cực (4.0 & 5.0 sao) : 1.667 mẫu
     Gán id nối tiếp REV_10001..REV_15000.
  5. Gộp liền mạch thành `3.EDA/data/dataset_15000_unlabeled.csv` (15.000 mẫu: 5.000 : 5.000 : 5.000),
     đối chiếu khớp 100% với `gold_standard_200_template.csv` và in đầy đủ thống kê EDA.
"""

import os
import re
import sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

RANDOM_STATE = 42

OLD_NEG_TARGET = 3333
OLD_NEU_TARGET = 3334
OLD_POS_TARGET = 3333

NEW_NEG_TARGET = 1667
NEW_NEU_TARGET = 1666
NEW_POS_TARGET = 1667

COLS_OUT = [
    "id", "place_id", "thanh_pho", "quan_huyen", "phan_loai",
    "so_sao", "thoi_gian", "so_luot_thich", "noi_dung_review",
]

VIETNAMESE_LATIN_PATTERN = re.compile(
    r'[a-zA-ZÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴĐàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]'
)

GOOGLE_TRANS_PATTERN = re.compile(
    r'\((?:Dịch bởi Google|Translated by Google|Bản gốc|Original)\)',
    re.IGNORECASE,
)

EMOJI_PATTERN = re.compile(r'[\U00010000-\U0010ffff\u2600-\u27bf]')

TEENCODE_DICT = {
    'ko (không)': r'\bko\b',
    'k (không)': r'\bk\b',
    'ok (ổn / đồng ý)': r'\bok\b',
    'đc (được)': r'\bđc\b',
    'nv (nhân viên)': r'\bnv\b',
    'kh (không / khách)': r'\bkh\b',
    'vs (với)': r'\bvs\b',
    'dc (được)': r'\bdc\b',
    'mn (mọi người)': r'\bmn\b',
    'oke (ok / được)': r'\boke\b',
}


def get_file_paths():
    base_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    project_root = os.path.abspath(os.path.join(base_dir, "..", ".."))
    return {
        "raw": os.path.join(project_root, "2.Crawl_data", "data", "fnb_reviews_30_per_place.csv"),
        "old_10k": os.path.join(base_dir, "dataset_10000_unlabeled.csv"),
        "out_15k": os.path.join(base_dir, "dataset_15000_unlabeled.csv"),
        "gold_200": os.path.join(base_dir, "gold_standard_200_template.csv"),
    }


def clean_review_text(text: str) -> str:
    """Xóa tag dịch tự động của Google và chuẩn hóa khoảng trắng."""
    if not isinstance(text, str):
        return ""
    text = GOOGLE_TRANS_PATTERN.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_valid_review(text: str, min_words: int = 4) -> bool:
    """Kiểm tra bình luận có >= min_words từ và chứa ký tự chữ cái hợp lệ."""
    if not text or not VIETNAMESE_LATIN_PATTERN.search(text):
        return False
    return len(text.split()) >= min_words


def clean_reviews_df(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Thực hiện toàn bộ phễu làm sạch & ẩn danh hóa trên một tập con raw."""
    n_raw = len(df)
    df1 = df.dropna(subset=["so_sao", "noi_dung_review"]).copy()
    n_after_nan = len(df1)

    df1["noi_dung_review"] = df1["noi_dung_review"].apply(clean_review_text)
    valid_mask = df1["noi_dung_review"].apply(lambda t: is_valid_review(t, min_words=4))
    df2 = df1[valid_mask].copy()
    n_after_len = len(df2)

    df3 = df2.drop_duplicates(subset=["noi_dung_review"]).copy()
    n_after_dedup = len(df3)

    df3["place_id"] = df3["stt_quan"].apply(lambda x: f"P{int(x):04d}")
    stats = {
        "raw": n_raw,
        "after_nan": n_after_nan,
        "dropped_nan": n_raw - n_after_nan,
        "after_len": n_after_len,
        "dropped_len": n_after_nan - n_after_len,
        "after_dedup": n_after_dedup,
        "dropped_dedup": n_after_len - n_after_dedup,
    }
    return df3, stats


def stratified_sample_three_buckets(
    df_clean: pd.DataFrame,
    n_neg: int,
    n_neu: int,
    n_pos: int,
    id_start: int,
) -> pd.DataFrame:
    """Lấy mẫu phân tầng đúng số lượng trên 3 mốc sao, trộn và đánh mã REV_xxxxx."""
    df_neg = df_clean[df_clean["so_sao"].isin([1.0, 2.0])].copy()
    df_neu = df_clean[df_clean["so_sao"] == 3.0].copy()
    df_pos = df_clean[df_clean["so_sao"].isin([4.0, 5.0])].copy()

    if len(df_neg) < n_neg or len(df_neu) < n_neu or len(df_pos) < n_pos:
        raise RuntimeError(
            f"Không đủ mẫu sạch để lấy mẫu phân tầng! "
            f"Cần (Neg={n_neg}, Neu={n_neu}, Pos={n_pos}) nhưng chỉ có "
            f"(Neg={len(df_neg)}, Neu={len(df_neu)}, Pos={len(df_pos)})."
        )

    s_neg = df_neg.sample(n=n_neg, random_state=RANDOM_STATE)
    s_neu = df_neu.sample(n=n_neu, random_state=RANDOM_STATE)
    s_pos = df_pos.sample(n=n_pos, random_state=RANDOM_STATE)

    df_out = pd.concat([s_neg, s_neu, s_pos], ignore_index=True)
    df_out = df_out.sample(frac=1.0, random_state=RANDOM_STATE).reset_index(drop=True)
    df_out["id"] = [f"REV_{id_start + i:05d}" for i in range(len(df_out))]
    return df_out[COLS_OUT].copy()


def verify_exact_frame_match(df_reconstructed: pd.DataFrame, old_csv_path: str):
    """Kiểm chứng 10.000 mẫu tái lập khớp 100% với dataset_10000_unlabeled.csv gốc."""
    df_disk = pd.read_csv(old_csv_path)
    if len(df_reconstructed) != len(df_disk):
        raise AssertionError(f"Số dòng không khớp: {len(df_reconstructed)} != {len(df_disk)}")

    for col in COLS_OUT:
        a = df_reconstructed[col].reset_index(drop=True)
        b = df_disk[col].reset_index(drop=True)
        if col == "so_sao":
            if not np.allclose(a.astype(float), b.astype(float)):
                raise AssertionError(f"Cột {col} không khớp với bản 10k gốc!")
        elif col == "so_luot_thich":
            if not (a.astype(str).str.strip() == b.astype(str).str.strip()).all():
                raise AssertionError(f"Cột {col} không khớp với bản 10k gốc!")
        else:
            if not (a.astype(str) == b.astype(str)).all():
                diff_idx = (a.astype(str) != b.astype(str)).idxmax()
                raise AssertionError(
                    f"Cột {col} sai khác tại dòng {diff_idx}: {a.iloc[diff_idx]!r} != {b.iloc[diff_idx]!r}"
                )


def print_eda_summary(df_raw: pd.DataFrame, df_15k: pd.DataFrame):
    """In toàn bộ thống kê định lượng chuẩn xác của tập 15.000 dòng."""
    df = df_15k.copy()
    df["word_count"] = df["noi_dung_review"].apply(lambda x: len(str(x).split()))
    df["has_emoji"] = df["noi_dung_review"].apply(lambda x: bool(EMOJI_PATTERN.search(str(x))))

    def get_grp(s):
        if s in (1.0, 2.0):
            return "Tiêu cực (1-2 sao)"
        if s == 3.0:
            return "Trung tính (3 sao)"
        return "Tích cực (4-5 sao)"

    df["group"] = df["so_sao"].apply(get_grp)

    print("\n" + "=" * 72)
    print("📈 THỐNG KÊ CHI TIẾT TẬP 15.000 DÒNG (PHỤC VỤ BÁO CÁO & NOTEBOOK)")
    print("=" * 72)
    print(f"• Tổng số dòng thô        : {len(df_raw):,} | Số quán thực tế có review: {df_raw['stt_quan'].nunique():,}")
    print(f"• Số place_id trong 15k   : {df['place_id'].nunique():,}")
    print("\n[Phân bố số sao tập 15k]")
    for s, cnt in df["so_sao"].value_counts().sort_index().items():
        print(f"  - {s:.1f} sao: {cnt:5,d} ({cnt/len(df)*100:5.2f}%)")
    print("[Phân bố 3 nhóm cảm xúc]")
    for g in ["Tiêu cực (1-2 sao)", "Trung tính (3 sao)", "Tích cực (4-5 sao)"]:
        cnt = (df["group"] == g).sum()
        print(f"  - {g:20s}: {cnt:5,d} ({cnt/len(df)*100:5.2f}%)")

    wc = df["word_count"]
    print("\n[Độ dài từ (Word Count)]")
    print(f"  - Mean={wc.mean():.2f}, Median={wc.median():.2f}, Std={wc.std():.2f}")
    print(
        f"  - P90={np.percentile(wc, 90):.2f}, P95={np.percentile(wc, 95):.2f}, "
        f"P99={np.percentile(wc, 99):.2f}, <=128 từ: {(wc <= 128).mean()*100:.2f}%"
    )
    for g in ["Tiêu cực (1-2 sao)", "Trung tính (3 sao)", "Tích cực (4-5 sao)"]:
        sub = df[df["group"] == g]["word_count"]
        print(f"  - {g:20s}: Mean={sub.mean():.2f}, Median={sub.median():.1f}, Std={sub.std():.2f}")

    print("\n[Emoji]")
    print(f"  - Tổng thể: {df['has_emoji'].mean()*100:.2f}%")
    for g in ["Tiêu cực (1-2 sao)", "Trung tính (3 sao)", "Tích cực (4-5 sao)"]:
        print(f"  - {g:20s}: {df[df['group']==g]['has_emoji'].mean()*100:.2f}%")
    print(f"  - 1 sao: {df[df['so_sao']==1.0]['has_emoji'].mean()*100:.2f}% | 5 sao: {df[df['so_sao']==5.0]['has_emoji'].mean()*100:.2f}%")

    print("\n[Top 10 Teencode]")
    for label, pat in TEENCODE_DICT.items():
        rx = re.compile(pat, re.IGNORECASE)
        occ = df["noi_dung_review"].apply(lambda t: len(rx.findall(str(t)))).sum()
        rev_cnt = df["noi_dung_review"].apply(lambda t: bool(rx.search(str(t)))).sum()
        print(f"  - {label:22s}: {occ:5,d} lần / {rev_cnt:5,d} review")

    print("\n[Thành phố & Top 5 Quận/Huyện & Phân loại]")
    for c, cnt in df["thanh_pho"].value_counts().items():
        print(f"  - Thành phố {c}: {cnt:,} ({cnt/len(df)*100:.2f}%)")
    print("  - Top 5 Quận/Huyện:", df["quan_huyen"].value_counts().head(5).to_dict())
    print("  - Phân loại:", df["phan_loai"].value_counts().to_dict())
    print("=" * 72)


def run_pipeline():
    paths = get_file_paths()
    if not os.path.exists(paths["raw"]):
        print(f"❌ Không tìm thấy file thô: {paths['raw']}")
        sys.exit(1)

    print("=" * 72)
    print("🚀 BẮT ĐẦU QUY TRÌNH LỌC BỔ SUNG 5.000 MẪU & GỘP TẬP 15.000 MẪU")
    print("=" * 72)

    df_raw = pd.read_csv(paths["raw"])
    df_raw["stt_quan_num"] = pd.to_numeric(df_raw["stt_quan"], errors="coerce")

    df_raw_old = df_raw[df_raw["stt_quan_num"] <= 1500].copy()
    df_raw_new = df_raw[df_raw["stt_quan_num"] > 1500].copy()

    # ── PHẦN A: Tái lập & kiểm chứng 10.000 mẫu cũ ────────────────────────────
    df_old_clean, stats_old = clean_reviews_df(df_raw_old)
    df_10k_out = stratified_sample_three_buckets(
        df_old_clean, OLD_NEG_TARGET, OLD_NEU_TARGET, OLD_POS_TARGET, id_start=1
    )

    if os.path.exists(paths["old_10k"]):
        verify_exact_frame_match(df_10k_out, paths["old_10k"])
        print("✅ Đã kiểm chứng khớp 100% REV_00001..REV_10000 với dataset_10000_unlabeled.csv gốc!")
    else:
        print("ℹ️ Không còn file dataset_10000_unlabeled.csv cũ; đã tái lập 10.000 mẫu đầu từ stt_quan <= 1500.")

    # ── PHẦN B: Làm sạch & lấy mẫu 5.000 mẫu mới từ stt_quan > 1500 ──────────
    df_new_clean_raw, stats_new = clean_reviews_df(df_raw_new)
    old_clean_texts = set(df_old_clean["noi_dung_review"])
    cross_dup_mask = df_new_clean_raw["noi_dung_review"].isin(old_clean_texts)
    n_cross_dups = int(cross_dup_mask.sum())
    df_new_clean = df_new_clean_raw[~cross_dup_mask].copy()

    new_neg_avail = int(df_new_clean["so_sao"].isin([1.0, 2.0]).sum())
    new_neu_avail = int((df_new_clean["so_sao"] == 3.0).sum())
    new_pos_avail = int(df_new_clean["so_sao"].isin([4.0, 5.0]).sum())

    print("\n📊 PHỄU LỌC DỮ LIỆU:")
    print(
        f"  • Đợt 1 (quán 1..1500)   : raw={stats_old['raw']:,} -> sau NaN={stats_old['after_nan']:,} "
        f"-> sau lọc từ={stats_old['after_len']:,} -> sau khử trùng={stats_old['after_dedup']:,}"
    )
    print(
        f"  • Đợt 2 (quán > 1500)    : raw={stats_new['raw']:,} -> sau NaN={stats_new['after_nan']:,} "
        f"-> sau lọc từ={stats_new['after_len']:,} -> sau khử trùng nội bộ={stats_new['after_dedup']:,} "
        f"-> sau khử trùng chéo (-{n_cross_dups})={len(df_new_clean):,}"
    )
    print(
        f"  • Khả dụng đợt 2         : Tiêu cực={new_neg_avail:,} | "
        f"Trung tính (3★)={new_neu_avail:,} | Tích cực={new_pos_avail:,}"
    )

    df_5k_out = stratified_sample_three_buckets(
        df_new_clean, NEW_NEG_TARGET, NEW_NEU_TARGET, NEW_POS_TARGET, id_start=10001
    )

    # ── PHẦN C: Gộp liền mạch thành 15.000 mẫu & kiểm định toàn vẹn ─────────
    df_15k_out = pd.concat([df_10k_out, df_5k_out], ignore_index=True)

    assert len(df_15k_out) == 15000, f"Expected 15000 rows, got {len(df_15k_out)}"
    assert df_15k_out.isna().sum().sum() == 0, "Phát hiện NaN trong dataset_15000_unlabeled!"
    assert df_15k_out["noi_dung_review"].duplicated().sum() == 0, "Phát hiện trùng lặp review!"
    assert df_15k_out["id"].duplicated().sum() == 0, "Phát hiện trùng lặp ID!"

    n_neg_tot = int(df_15k_out["so_sao"].isin([1.0, 2.0]).sum())
    n_neu_tot = int((df_15k_out["so_sao"] == 3.0).sum())
    n_pos_tot = int(df_15k_out["so_sao"].isin([4.0, 5.0]).sum())
    assert (n_neg_tot, n_neu_tot, n_pos_tot) == (5000, 5000, 5000), (
        f"Mất cân bằng: {(n_neg_tot, n_neu_tot, n_pos_tot)}"
    )

    if os.path.exists(paths["gold_200"]):
        df_gs = pd.read_csv(paths["gold_200"])
        merged_gs = df_gs[["id", "noi_dung_review"]].merge(
            df_15k_out[["id", "noi_dung_review"]], on="id", how="left", suffixes=("_gs", "_15k")
        )
        assert merged_gs["noi_dung_review_15k"].notna().all(), "Gold Standard 200 có ID không nằm trong 15k!"
        assert (merged_gs["noi_dung_review_gs"] == merged_gs["noi_dung_review_15k"]).all(), (
            "Nội dung Gold Standard 200 không khớp với dataset 15k!"
        )
        print("✅ Đã kiểm chứng 200/200 mẫu Gold Standard khớp hoàn toàn trong dataset 15k!")

    df_15k_out.to_csv(paths["out_15k"], index=False, encoding="utf-8-sig")
    print(f"\n✅ Đã xuất thành công: {paths['out_15k']} ({len(df_15k_out):,} dòng)")

    print_eda_summary(df_raw, df_15k_out)


if __name__ == "__main__":
    run_pipeline()
