"""Chia bộ dữ liệu 15.000 review đã gán nhãn cho bước huấn luyện.

- 14.800 review do LLM gán -> train / dev / test_llm theo tỉ lệ 80/10/10, stratify theo nhãn SERVICE + AMBIENCE
  (2 khía cạnh có nhãn NEUTRAL hiếm nhất) để mọi tập có đủ mẫu của các lớp hiếm.
- 200 review gold do người gán -> test_gold (tập test chính, nhãn chuẩn của người).
"""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "4.LLM_labeling" / "data" / "dataset_15000_labeled.csv"
OUT = ROOT / "data"
ASPECTS = ["FOOD", "SERVICE", "PRICE", "AMBIENCE", "GENERAL"]
COLS = ["id", "noi_dung_review"] + ASPECTS
SEED = 42

df = pd.read_csv(SRC)
assert len(df) == 15000 and df["id"].is_unique
gold, llm = df[df.nguon_nhan == "gold"], df[df.nguon_nhan != "gold"]
assert len(gold) == 200 and len(llm) == 14800

key = llm["SERVICE"] + "_" + llm["AMBIENCE"]
key = key.where(key.map(key.value_counts()) >= 20, "khac")  # gộp tổ hợp quá hiếm để stratify được
train, rest = train_test_split(llm, test_size=0.2, stratify=key, random_state=SEED)
dev, test_llm = train_test_split(rest, test_size=0.5, stratify=key.loc[rest.index], random_state=SEED)

OUT.mkdir(exist_ok=True)
splits = {"train": train, "dev": dev, "test_llm": test_llm, "test_gold": gold}
for name, part in splits.items():
    part[COLS].to_csv(OUT / f"{name}.csv", index=False, encoding="utf-8-sig")

ids = [set(p["id"]) for p in splits.values()]
assert sum(map(len, ids)) == 15000 and len(set().union(*ids)) == 15000, "các tập bị trùng review"

# phân bố nhãn (%) từng tập để kiểm tra
print({k: len(v) for k, v in splits.items()})
for a in ASPECTS:
    dist = pd.DataFrame({k: v[a].value_counts(normalize=True) * 100 for k, v in splits.items()}).round(1)
    print(f"\n{a}\n{dist}")
