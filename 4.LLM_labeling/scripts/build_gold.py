"""Tạo gold set từ 3 người gán nhãn bằng bỏ phiếu đa số (>= 2/3).
Ô mà cả 3 người gán khác nhau được để trống, tô vàng và ghi chú lại để nhóm thảo luận chốt nhãn."""
import pandas as pd
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from compute_kappa import ANNOT_DIR, ASPECTS, GOLD_DIR, data

meta = pd.read_excel(ANNOT_DIR / "1_Bao_annotator.xlsx", sheet_name="Gan_Nhan_200_Mau").set_index("id").drop(columns=ASPECTS)
votes = pd.concat(data, axis=1)  # cột 2 tầng: (người gán, khía cạnh)

gold, notes = pd.DataFrame(index=meta.index, columns=ASPECTS), pd.Series("", index=meta.index)
for rid in meta.index:
    for a in ASPECTS:
        labels = votes.loc[rid, (slice(None), a)]
        top = labels.value_counts()
        if top.iloc[0] >= 2:
            gold.at[rid, a] = top.index[0]
        else:
            notes[rid] += f"{a}: " + ", ".join(f"{n}={labels[(n, a)]}" for n in data) + "; "

out = meta.join(gold).assign(can_chot=notes.str.rstrip("; ")).reset_index()
path = GOLD_DIR / "gold_set.xlsx"
assert not path.exists(), f"{path.name} đã tồn tại (có thể đã chốt nhãn tay) - xoá/đổi tên trước nếu thật sự muốn tạo lại"
out.to_excel(path, sheet_name="Gold_Set", index=False)

# tô vàng ô cần chốt + dropdown nhãn cho 5 cột khía cạnh
from openpyxl import load_workbook

wb = load_workbook(path)
ws = wb["Gold_Set"]
cols = {a: out.columns.get_loc(a) + 1 for a in ASPECTS}
yellow = PatternFill("solid", fgColor="FFFF00")
for r, row in enumerate(out.itertuples(index=False), start=2):
    for a, c in cols.items():
        if pd.isna(getattr(row, a)):
            ws.cell(r, c).fill = yellow
dv = DataValidation(type="list", formula1='"POSITIVE,NEGATIVE,NEUTRAL,NONE"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f"{ws.cell(2, min(cols.values())).coordinate}:{ws.cell(len(out) + 1, max(cols.values())).coordinate}")
ws.freeze_panes = "A2"
wb.save(path)

n_todo = gold.isna().sum().sum()
print(f"Gold set: {len(out)} dòng, {n_todo} ô cần chốt trong {(notes != '').sum()} dòng -> {path.name}")
