"""Chia gold set thành dev (50) / test (150), giữ phân bố nhãn của 5 khía cạnh và thành phố gần với toàn tập.
Dữ liệu đa nhãn nên không stratify trực tiếp được: thử nhiều seed, chọn lần chia có phân bố lệch ít nhất
và mọi nhãn của mọi khía cạnh đều xuất hiện trong dev."""
import numpy as np
import pandas as pd

from compute_kappa import ASPECTS, GOLD_DIR

DEV_SIZE, N_TRIALS = 50, 5000
gold = pd.read_excel(GOLD_DIR / "gold_set.xlsx")
cols = ASPECTS + ["thanh_pho"]
onehot = pd.get_dummies(gold[cols]).astype(float)  # mỗi cột = 1 cặp (khía cạnh, nhãn) hoặc thành phố
target = onehot.mean()

best_score, best_dev = np.inf, None
rng = np.random.default_rng(42)
for _ in range(N_TRIALS):
    dev = rng.choice(len(gold), DEV_SIZE, replace=False)
    if (onehot.iloc[dev].sum() == 0).any():
        continue
    score = (onehot.iloc[dev].mean() - target).abs().sum()
    if score < best_score:
        best_score, best_dev = score, dev

assert best_dev is not None, "Không tìm được lần chia hợp lệ"
is_dev = gold.index.isin(best_dev)
gold[is_dev].to_excel(GOLD_DIR / "gold_dev.xlsx", sheet_name="Dev", index=False)
gold[~is_dev].to_excel(GOLD_DIR / "gold_test.xlsx", sheet_name="Test", index=False)

report = pd.concat({"Toàn bộ": onehot.mean(), "Dev": onehot[is_dev].mean(), "Test": onehot[~is_dev].mean()}, axis=1)
print(f"Dev {is_dev.sum()} / Test {(~is_dev).sum()}  (độ lệch tổng = {best_score:.3f})")
print((report * 100).round(1).to_string())
