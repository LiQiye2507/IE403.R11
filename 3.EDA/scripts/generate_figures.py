#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_figures.py
-------------------
Vẽ 4 biểu đồ EDA (PNG 300 DPI) vào thư mục `3.EDA/figures/`:
  1. star_distribution_comparison.png : phân bố số sao trước và sau khi lấy mẫu.
  2. word_count_analysis.png          : phân bố độ dài bình luận và theo nhóm cảm xúc.
  3. teencode_and_emoji_stats.png     : tỉ lệ bình luận có emoji và 10 teencode phổ biến.
  4. location_and_category_dist.png   : phân bố theo thành phố, quận/huyện và loại hình quán.
Số được ghi theo kiểu Việt (dấu chấm phân cách nghìn, dấu phẩy thập phân).
"""

import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # thư mục 3.EDA
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
FIG_DIR = os.path.join(BASE_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

RAW_PATH = os.path.join(PROJECT_ROOT, "2.Crawl_data", "data", "fnb_reviews_30_per_place.csv")
SAMPLED_PATH = os.path.join(BASE_DIR, "data", "dataset_15000_unlabeled.csv")

INK, INK2 = "#191919", "#666666"
POS, NEG, NEU, BAR = "#257de0", "#f47230", "#00b894", "#257de0"  # cùng màu nhãn với các hình Chương 5
GROUPS = ["Tiêu cực (1–2 sao)", "Trung tính (3 sao)", "Tích cực (4–5 sao)"]
GROUP_COLORS = [NEG, NEU, POS]
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.titlesize": 12, "axes.titlecolor": INK})


def vn(x, d=0):
    """12345.6 -> '12.345,6'"""
    return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def clean(ax, grid="y"):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid, color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    fmt = matplotlib.ticker.FuncFormatter(lambda v, _: vn(v))
    (ax.yaxis if grid == "y" else ax.xaxis).set_major_formatter(fmt)


def group_of(star):
    return GROUPS[0] if star <= 2 else GROUPS[1] if star == 3 else GROUPS[2]


def save(fig, name):
    out = os.path.join(FIG_DIR, name)
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Đã lưu:", out)


def load_data():
    return pd.read_csv(RAW_PATH), pd.read_csv(SAMPLED_PATH)


def plot_figure_1_star_distribution(df_raw, df_15k):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    raw = df_raw["so_sao"].dropna()
    for ax, s, title in [
        (axes[0], raw, f"A. Dữ liệu thô: {vn(len(raw))} bình luận có số sao\n(bỏ {vn(len(df_raw) - len(raw))} bình luận thiếu số sao)"),
        (axes[1], df_15k["so_sao"], f"B. Bộ dữ liệu sau lấy mẫu: {vn(len(df_15k))} bình luận\n(5.000 bình luận mỗi nhóm cảm xúc)"),
    ]:
        cnt = s.value_counts().sort_index()
        colors = [GROUP_COLORS[GROUPS.index(group_of(k))] for k in cnt.index]
        bars = ax.bar([f"{int(k)} sao" for k in cnt.index], cnt.values, color=colors, width=0.62, edgecolor="white", linewidth=2)
        for b, v in zip(bars, cnt.values):
            ax.text(b.get_x() + b.get_width() / 2, v, f"{vn(v)}\n({vn(v / len(s) * 100, 1)}%)",
                    ha="center", va="bottom", fontsize=9.5, color=INK)
        ax.set_ylim(0, cnt.max() * 1.2)
        ax.set_title(title, loc="left")
        ax.set_ylabel("Số bình luận")
        clean(ax)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in GROUP_COLORS]
    fig.legend(handles, GROUPS, ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.06), frameon=False)
    fig.tight_layout()
    save(fig, "star_distribution_comparison.png")


def plot_figure_2_word_count(df_15k):
    df = df_15k.copy()
    df["word_count"] = df["noi_dung_review"].astype(str).str.split().str.len()
    df["group"] = df["so_sao"].apply(group_of)
    wc = df["word_count"]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    ax = axes[0]
    ax.hist(wc[wc <= 300], bins=60, color=BAR, edgecolor="white", linewidth=0.6)
    for x, ls, label in [(wc.median(), ":", f"Trung vị = {vn(wc.median())} từ"),
                         (wc.mean(), "-.", f"Trung bình = {vn(wc.mean(), 1)} từ"),
                         (128, "--", f"128 từ ({vn((wc <= 128).mean() * 100, 1)}% bình luận ≤ 128)"),
                         (256, "-", f"256 từ ({vn((wc <= 256).mean() * 100, 1)}% bình luận ≤ 256)")]:
        ax.axvline(x, color=INK2, linestyle=ls, linewidth=1.3, label=label)
    ax.set_xlim(0, 300)
    ax.set_title(f"A. Phân bố độ dài ({vn(len(df))} bình luận, cắt ở 300 từ)", loc="left")
    ax.set_xlabel("Số từ")
    ax.set_ylabel("Số bình luận")
    ax.legend(frameon=True, facecolor="white", edgecolor="none", framealpha=1, fontsize=9.5)
    clean(ax)

    ax = axes[1]
    data = [df.loc[df["group"] == g, "word_count"] for g in GROUPS]
    bp = ax.boxplot(data, widths=0.5, patch_artist=True, showfliers=False, showmeans=True,
                    medianprops=dict(color="white", linewidth=1.8),
                    meanprops=dict(marker="D", markerfacecolor="white", markeredgecolor=INK, markersize=6))
    for patch, c in zip(bp["boxes"], GROUP_COLORS):
        patch.set(facecolor=c, edgecolor=c)
    for i, d in enumerate(data, 1):
        ax.text(i + 0.3, d.mean(), f"TB {vn(d.mean(), 1)}\nTV {vn(d.median())}", va="center", fontsize=9.5, color=INK)
    ax.set_xticks([1, 2, 3], GROUPS)
    ax.set_title("B. Độ dài theo nhóm cảm xúc (hình thoi: trung bình, vạch trắng: trung vị)", loc="left")
    ax.set_ylabel("Số từ")
    clean(ax)
    fig.tight_layout()
    save(fig, "word_count_analysis.png")


def plot_figure_3_teencode_and_emoji(df_15k):
    df = df_15k.copy()
    emoji_re = re.compile(r"[\U00010000-\U0010ffff☀-➿]")
    df["has_emoji"] = df["noi_dung_review"].astype(str).apply(lambda t: bool(emoji_re.search(t)))
    df["group"] = df["so_sao"].apply(group_of)
    rates = df.groupby("group")["has_emoji"].mean().loc[GROUPS] * 100

    teencode = {"ko (không)": r"\bko\b", "k (không)": r"\bk\b", "ok (ổn)": r"\bok\b", "đc (được)": r"\bđc\b",
                "nv (nhân viên)": r"\bnv\b", "kh (không / khách)": r"\bkh\b", "vs (với)": r"\bvs\b",
                "dc (được)": r"\bdc\b", "mn (mọi người)": r"\bmn\b", "oke (ok)": r"\boke\b"}
    text = df["noi_dung_review"].astype(str)
    counts = pd.Series({k: text.apply(lambda t, r=re.compile(p, re.IGNORECASE): len(r.findall(t))).sum()
                       for k, p in teencode.items()}).sort_values()

    fig, axes = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [1, 1.25]})
    ax = axes[0]
    bars = ax.bar(GROUPS, rates.values, color=GROUP_COLORS, width=0.55)
    for b, v in zip(bars, rates.values):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{vn(v, 1)}%", ha="center", va="bottom", fontsize=10, color=INK)
    ax.set_ylim(0, rates.max() * 1.2)
    ax.set_title("A. Tỉ lệ bình luận có emoji theo nhóm cảm xúc", loc="left")
    ax.set_ylabel("Tỉ lệ (%)")
    clean(ax)

    ax = axes[1]
    ax.barh(counts.index, counts.values, color=BAR, height=0.62)
    for i, v in enumerate(counts.values):
        ax.text(v + counts.max() * 0.01, i, vn(v), va="center", fontsize=9.5, color=INK)
    ax.set_xlim(0, counts.max() * 1.12)
    ax.set_title(f"B. Số lần xuất hiện của 10 teencode phổ biến ({vn(len(df))} bình luận)", loc="left")
    ax.set_xlabel("Số lần xuất hiện")
    clean(ax, "x")
    fig.tight_layout()
    save(fig, "teencode_and_emoji_stats.png")


def plot_figure_4_location_and_category(df_15k):
    df = df_15k
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.4), gridspec_kw={"width_ratios": [0.8, 1.1, 1.3]})

    ax = axes[0]
    city = df["thanh_pho"].value_counts()
    ax.barh(city.index[::-1], city.values[::-1], color=BAR, height=0.5)
    for i, v in enumerate(city.values[::-1]):
        ax.text(v / 2, i, f"{vn(v)}\n({vn(v / len(df) * 100, 1)}%)", ha="center", va="center", fontsize=10, color="white")
    ax.set_title("A. Theo thành phố", loc="left")
    ax.set_xlabel("Số bình luận")
    clean(ax, "x")

    for ax, col, title, pct in [(axes[1], "quan_huyen", "B. 10 quận/huyện nhiều bình luận nhất", False),
                                (axes[2], "phan_loai", "C. 10 loại hình quán phổ biến nhất", True)]:
        top = df[col].value_counts().head(10).sort_values()
        ax.barh(top.index, top.values, color=BAR, height=0.62)
        for i, v in enumerate(top.values):
            label = f"{vn(v)} ({vn(v / len(df) * 100, 1)}%)" if pct else vn(v)
            ax.text(v + top.max() * 0.01, i, label, va="center", fontsize=9.5, color=INK)
        ax.set_xlim(0, top.max() * (1.3 if pct else 1.15))
        ax.set_title(title, loc="left")
        ax.set_xlabel("Số bình luận")
        clean(ax, "x")
    fig.tight_layout()
    save(fig, "location_and_category_dist.png")


def main():
    df_raw, df_15k = load_data()
    plot_figure_1_star_distribution(df_raw, df_15k)
    plot_figure_2_word_count(df_15k)
    plot_figure_3_teencode_and_emoji(df_15k)
    plot_figure_4_location_and_category(df_15k)


if __name__ == "__main__":
    main()
