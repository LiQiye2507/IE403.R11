"""Tính độ đồng thuận giữa 3 người gán nhãn (Cohen's Kappa từng cặp + Fleiss' Kappa) cho 5 khía cạnh."""
from itertools import combinations
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score
from statsmodels.stats.inter_rater import aggregate_raters, fleiss_kappa

ROOT = Path(__file__).resolve().parent.parent
ANNOT_DIR, GOLD_DIR, RESULT_DIR = ROOT / "annotators", ROOT / "gold", ROOT / "results"
FILES = {"Bao": "1_Bao_annotator.xlsx", "Canh": "2_Canh_annotator.xlsx", "Bac": "3_Bac_annotator.xlsx"}
ASPECTS = ["FOOD", "SERVICE", "PRICE", "AMBIENCE", "GENERAL"]
LABELS = {"POSITIVE", "NEGATIVE", "NEUTRAL", "NONE"}


def load(path):
    df = pd.read_excel(ANNOT_DIR / path, sheet_name="Gan_Nhan_200_Mau")
    df = df[df["id"].notna()].set_index("id")[ASPECTS]  # bỏ bảng thống kê cuối sheet (nếu có)
    df = df.apply(lambda s: s.astype(str).str.strip().str.upper())
    bad = df.stack()[~df.stack().isin(LABELS)]
    assert bad.empty, f"{path}: nhãn không hợp lệ\n{bad}"
    return df


data = {name: load(f) for name, f in FILES.items()}
ids = data["Bao"].index
assert all(d.index.equals(ids) for d in data.values()), "Thứ tự/tập id giữa các file không khớp"
print(f"Số mẫu: {len(ids)}\n")

rows = []
for a in ASPECTS:
    row = {"Aspect": a}
    for x, y in combinations(data, 2):
        row[f"Cohen {x}-{y}"] = cohen_kappa_score(data[x][a], data[y][a])
    table, _ = aggregate_raters(pd.concat([d[a] for d in data.values()], axis=1).to_numpy())
    row["Fleiss"] = fleiss_kappa(table)
    row["Đồng ý cả 3 (%)"] = (data["Bao"][a].eq(data["Canh"][a]) & data["Canh"][a].eq(data["Bac"][a])).mean() * 100
    rows.append(row)

result = pd.DataFrame(rows).set_index("Aspect")
result.loc["TRUNG BÌNH"] = result.mean()
print(result.round(3).to_string())
result.round(4).to_csv(RESULT_DIR / "kappa_result.csv", encoding="utf-8-sig")
