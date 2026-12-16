"""
LinkedIn carousel: commercial electricity demand, data centers and prices (U.S. EIA, DOE/LBNL).

Inputs (data/raw/):
  eia_epm_table_5_1_us_sales_by_sector.csv           EPM Table 5.1, thousand MWh (= GWh)
  eia_browser_commercial_sales_annual_2019_2025.csv   Electricity Data Browser, commercial sales, million kWh (= GWh)
  eia_browser_commercial_price_annual_2019_2025.csv   Electricity Data Browser, commercial average price, cents/kWh
Outputs:
  output/energy_data_centers_carousel.pdf   6 pages, 1080x1350 (4:5)
  output/pages/page_1.png ... page_6.png
  data/processed/derived_state_changes_2019_2025.csv

Run from the energy-data-centers folder: python3 src/make_carousel.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(HERE, "data", "raw")
PROC = os.path.join(HERE, "data", "processed")
OUT = os.path.join(HERE, "output")
OUT_PAGES = os.path.join(OUT, "pages")
os.makedirs(PROC, exist_ok=True)
os.makedirs(OUT_PAGES, exist_ok=True)

W, H, DPI = 1080, 1350, 100
FONT = "Inter"
plt.rcParams["font.family"] = FONT
plt.rcParams["pdf.fonttype"] = 42

INK = "#1d1d1f"
GRAY = "#6e6e73"
LIGHT = "#a1a1a6"
GRID = "#e5e5ea"
GREEN = "#1f8a4c"
GREEN2 = "#58ad6c"
GREEN3 = "#a9d8a8"
BROWN = "#985a1c"
BG = "#ffffff"
L = 72  # left margin, px
N_PAGES = 6
CREDIT = "Visualization: Guilherme Maranhão"

# ---------------------------------------------------------------- data
s51 = pd.read_csv(os.path.join(D, "eia_epm_table_5_1_us_sales_by_sector.csv")).set_index("period")
sales = pd.read_csv(os.path.join(D, "eia_browser_commercial_sales_annual_2019_2025.csv")).set_index("area")
price = pd.read_csv(os.path.join(D, "eia_browser_commercial_price_annual_2019_2025.csv")).set_index("area")

ABBR = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
    "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA",
    "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA",
    "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT",
    "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
    "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}
YRS = [f"y{y}" for y in range(2019, 2026)]
st = sales[sales.level == "state"].copy()
assert len(st) == 51
US = sales.loc["United States"]
assert abs(st[YRS].sum() - US[YRS]).max() <= 5, "states do not add up to the US"

st["d_gwh"] = st.y2025 - st.y2019
st["d_pct"] = (st.y2025 / st.y2019 - 1) * 100
st["share_of_us_growth"] = st.d_gwh / (US.y2025 - US.y2019) * 100
st["p2019"] = price.loc[st.index, "y2019"]
st["p2025"] = price.loc[st.index, "y2025"]
st["p_pct"] = (st.p2025 / st.p2019 - 1) * 100
st["abbr"] = [ABBR[a] for a in st.index]
st.sort_values("d_gwh", ascending=False).round(2).to_csv(os.path.join(PROC, "derived_state_changes_2019_2025.csv"))

US_D = US.y2025 - US.y2019
US_PCT = (US.y2025 / US.y2019 - 1) * 100
US_P_PCT = (price.loc["United States", "y2025"] / price.loc["United States", "y2019"] - 1) * 100
R = np.corrcoef(st.d_pct, st.p_pct)[0, 1]
top = st.sort_values("d_gwh", ascending=False)
TOP5 = top.share_of_us_growth.head(5).sum()
TOP10 = top.share_of_us_growth.head(10).sum()
N_DECL = int((st.d_gwh < 0).sum())
N_DECL_STATES = int(((st.d_gwh < 0) & (st.index != "District of Columbia")).sum())
assert st.loc["District of Columbia", "d_gwh"] < 0
TXVA = top.share_of_us_growth.head(2).sum()
VA_S = st.loc["Virginia", "d_pct"]
VA_P = st.loc["Virginia", "p_pct"]
assert (top.head(10).p_pct < US_P_PCT).all(), "a top-10 state's price rose faster than the U.S."

print(f"US commercial 2019->2025: +{US_D/1000:.1f} TWh ({US_PCT:.1f}%)")
print(f"TX+VA share {TXVA:.1f}%, top5 {TOP5:.1f}%, top10 {TOP10:.1f}%, declining {N_DECL_STATES} states + DC")
print(f"US commercial price 2019->2025: {US_P_PCT:+.1f}% ; r(sales%, price%) = {R:.2f}")
r12 = s51.loc["R12_SEP_2026"]
ytd = s51.loc["YTD_SEP_2026", "commercial"] / s51.loc["YTD_SEP_2025", "commercial"] - 1
GAP = r12.commercial - r12.residential
print(f"R12 Sep 2026: commercial {r12.commercial/1000:.1f} TWh vs residential {r12.residential/1000:.1f} TWh "
      f"(gap {GAP/1000:.1f} TWh, {GAP/r12.residential*100:.1f}%); YTD {ytd*100:+.1f}%")


# ---------------------------------------------------------------- helpers
def text(ax, x, y, s, size, color=INK, weight="normal", ha="left", va="baseline", **kw):
    return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, family=FONT, **kw)


def rich(ax, fig, x, y, parts, size, weight="bold"):
    r = fig.canvas.get_renderer()
    for s, col in parts:
        t = text(ax, x, y, s, size, col, weight)
        x += t.get_window_extent(renderer=r).width
    return x


def page(n, title_lines, sentence, source, kicker="ELECTRICITY & DATA CENTERS", title_size=46):
    """Blank page with kicker, title, one sentence, source and credit. Returns fig, ax (pixel coords)."""
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    fig.canvas.draw()
    text(ax, L, 78, kicker, 17, GREEN, "bold")
    text(ax, W - L, 78, f"{n}/{N_PAGES}", 17, LIGHT, "bold", ha="right")
    y = 150
    for parts in title_lines:
        rich(ax, fig, L, y, parts, title_size)
        y += 58
    text(ax, L, y - 14, sentence, 21, "#3a3a3c", va="top", linespacing=1.35)
    ax.add_patch(Rectangle((L, 1178), W - 2 * L, 1.5, color=GRID, lw=0))
    text(ax, L, 1196, source, 14, GRAY, va="top", linespacing=1.35)
    text(ax, L, 1318, CREDIT, 15.5, INK, "bold")
    if n < N_PAGES:
        text(ax, W - L, 1318, "swipe →", 15.5, LIGHT, "bold", ha="right")
    return fig, ax


def for_the_test(ax, fig, s):
    """Tinted line above the source: what this step means for the cover's question."""
    ax.add_patch(FancyBboxPatch((L, 1098), W - 2 * L, 56, boxstyle="round,pad=0,rounding_size=12",
                                color="#eef6f0", lw=0))
    rich(ax, fig, L + 20, 1134, [("For the test: ", GREEN), (s, INK)], 17.5)


def inset(fig, x, y, w, h):
    a = fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H])
    a.set_facecolor(BG)
    for sp in a.spines.values():
        sp.set_visible(False)
    a.tick_params(colors=GRAY, labelsize=17, length=0)
    return a


def fmt_k(v):
    return f"{v:,.0f}"


pages = []

# ---------------------------------------------------------------- 1. cover: the finding
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
ax.axis("off")
fig.canvas.draw()
text(ax, L, 78, "U.S. ELECTRICITY, 2019-2025", 17, GREEN, "bold")
text(ax, W - L, 78, f"1/{N_PAGES}", 17, LIGHT, "bold", ha="right")
y = 228
for parts in [[("Where electricity", INK)], [("demand grew most,", INK)], [("prices ", INK), ("rose less", GREEN)]]:
    rich(ax, fig, L, y, parts, 66)
    y += 82
text(ax, L, y + 4, "In all 10 states that added the most commercial electricity\n"
     "sales, price changes were below the U.S. benchmark.",
     23, "#3a3a3c", va="top", linespacing=1.4)
yb = 760
text(ax, L, yb, "VIRGINIA, WHERE EIA TIES THE GROWTH LARGELY TO DATA CENTERS", 16, GREEN, "bold")
ax.add_patch(Rectangle((L, yb + 20), W - 2 * L, 2, color=GREEN, lw=0))
cw = (W - 2 * L) / 3
stats = [(f"{VA_S:+.0f}%", "commercial sales", GREEN), (f"{VA_P:+.0f}%", "average price", INK),
         (f"{US_P_PCT:+.0f}%", "U.S. average price", GRAY)]
for i, (v, lab, col) in enumerate(stats):
    x = L + i * cw
    text(ax, x, yb + 150, v, 66, col, "bold")
    text(ax, x, yb + 184, lab, 21, "#3a3a3c", va="top")
ax.add_patch(Rectangle((L, 1178), W - 2 * L, 1.5, color=GRID, lw=0))
text(ax, L, 1196, "Commercial retail sales and average commercial price, 2019 to 2025.\n"
     "Data: U.S. Energy Information Administration (EIA); DOE / Lawrence Berkeley National Lab.",
     15.5, GRAY, va="top", linespacing=1.4)
text(ax, L, 1318, CREDIT, 15.5, INK, "bold")
text(ax, W - L, 1318, "swipe →", 15.5, GREEN, "bold", ha="right")
pages.append(fig)

# ---------------------------------------------------------------- 2. step 1: data centers' scale (DOE / LBNL)
fig, ax = page(
    2,
    [[("Data centers", GREEN), (" are a big load,", INK)],
     [("and it's growing fast", INK)]],
    "DOE / LBNL estimates data centers used 176 TWh in 2023, about\n"
    "4.4% of all U.S. electricity, three times their 2014 use. For 2028,\n"
    "the report's scenarios range from 6.7% to 12%.",
    "Source: U.S. DOE / Lawrence Berkeley National Laboratory, 2024 United States Data Center Energy\n"
    "Usage Report, and DOE news release of Dec 20, 2024. Shares are of total U.S. electricity\n"
    "consumption. The 2028 range spans the report's scenarios.",
    kicker="THE NEW LOAD",
)
x0p, x1p, xmax = L + 10, W - L - 10, 15
sx = lambda v: x0p + (x1p - x0p) * v / xmax
yl = 560
text(ax, L, 470, "Share of all U.S. electricity", 21, INK, "bold")
ax.plot([x0p, x1p], [yl, yl], color=GRID, lw=3, solid_capstyle="round")
for t in range(0, xmax + 1, 5):
    text(ax, sx(t), yl + 48, f"{t}%", 15, LIGHT, ha="center")
    ax.plot([sx(t), sx(t)], [yl - 8, yl + 8], color=GRID, lw=2)
ax.add_patch(FancyBboxPatch((sx(6.7), yl - 14), sx(12) - sx(6.7), 28,
                            boxstyle="round,pad=0,rounding_size=14", color=GREEN, lw=0, alpha=0.85, zorder=4))
ax.scatter([sx(4.4)], [yl], s=520, color=INK, zorder=5)
text(ax, sx(4.4), yl - 34, "4.4%", 22, INK, "bold", ha="center")
text(ax, sx(4.4), yl - 62, "2023", 16, GRAY, ha="center")
text(ax, (sx(6.7) + sx(12)) / 2, yl - 34, "6.7-12%", 22, GREEN, "bold", ha="center")
text(ax, (sx(6.7) + sx(12)) / 2, yl - 62, "2028 projection", 16, GRAY, ha="center")
text(ax, L, 690, "Data center electricity use, TWh", 21, INK, "bold")
a = inset(fig, L, 715, W - 2 * L, 300)
vals = [(2014, 58, None), (2023, 176, None), (2028, 325, 580)]
for i, (yr, lo, hi) in enumerate(vals):
    if hi:
        a.bar(i, hi - lo, bottom=lo, width=0.56, color=GREEN, alpha=0.35, lw=0, zorder=3)
        a.bar(i, lo, width=0.56, color=GREEN, lw=0, zorder=3)
        a.text(i, hi + 14, f"{lo}-{hi}", ha="center", va="bottom", fontsize=21, fontweight="bold", color=GREEN)
    else:
        a.bar(i, lo, width=0.56, color=INK if yr == 2023 else LIGHT, lw=0, zorder=3)
        a.text(i, lo + 14, f"{lo}", ha="center", va="bottom", fontsize=21, fontweight="bold", color=INK)
a.set_xticks(range(3))
a.set_xticklabels(["2014", "2023", "2028\nprojection"], fontsize=17)
a.set_yticks([])
a.set_ylim(0, 690)
a.set_xlim(-0.6, 2.6)
a.axhline(0, color=INK, lw=1.2)
pages.append(fig)

# ---------------------------------------------------------------- 3. step 2: demand is rising
fig, ax = page(
    3,
    [[("Demand is rising again,", INK)],
     [("led by the ", INK), ("commercial", GREEN), (" sector", INK)]],
    "Commercial sales, which include many data centers, were flat\n"
    "from 2016 to 2019 and grew 10.5% by 2025. Over the 12 months\n"
    f"to September 2026, they edged past homes by {GAP/1000:.0f} TWh (preliminary).",
    "Source: U.S. Energy Information Administration (EIA), Electric Power Monthly, Table 5.1,\n"
    "retail sales by sector, annual 2016-2025 and monthly through September 2026 (2026 data are\n"
    "preliminary). Commercial includes offices, stores, schools, hospitals and many data centers.",
    kicker="DEMAND",
)
a = inset(fig, L + 70, 450, W - 2 * L - 250, 560)
yrs = list(range(2016, 2026))
com = [s51.loc[str(y), "commercial"] / 1000 for y in yrs]
res = [s51.loc[str(y), "residential"] / 1000 for y in yrs]
a.plot(yrs, res, color=LIGHT, lw=4, solid_capstyle="round")
a.plot(yrs, com, color=GREEN, lw=5, solid_capstyle="round")
xr = 2026.75
a.plot([2025, xr], [res[-1], r12.residential / 1000], color=LIGHT, lw=3, ls=(0, (1.5, 2)))
a.plot([2025, xr], [com[-1], r12.commercial / 1000], color=GREEN, lw=3, ls=(0, (1.5, 2)))
a.scatter([xr], [r12.residential / 1000], s=150, color="white", edgecolor=LIGHT, lw=3, zorder=5)
a.scatter([xr], [r12.commercial / 1000], s=150, color=GREEN, edgecolor=GREEN, lw=3, zorder=6)
a.set_ylim(1250, 1600)
a.set_xlim(2015.6, 2027.2)
a.set_yticks([1300, 1400, 1500, 1600])
a.set_yticklabels(["1,300", "1,400", "1,500", "1,600 TWh"])
a.set_xticks([2016, 2019, 2022, 2025])
a.grid(axis="y", color=GRID, lw=1.2)
a.set_axisbelow(True)
a.text(2016.0, 1548, "Homes (residential)", color=GRAY, fontsize=19, fontweight="bold")
a.text(2020.3, 1262, "Commercial sector", color=GREEN, fontsize=19, fontweight="bold")
a.text(xr + 0.25, r12.commercial / 1000 + 6, f"{r12.commercial/1000:,.0f}", color=GREEN, fontsize=19,
       fontweight="bold", va="bottom", clip_on=False)
a.text(xr + 0.25, r12.residential / 1000 - 8, f"{r12.residential/1000:,.0f}", color=GRAY, fontsize=19,
       fontweight="bold", va="top", clip_on=False)
a.text(xr, 1485, "12 months\nto Sep\n2026", color=INK, fontsize=15.5, ha="center", va="top")
pages.append(fig)

# ---------------------------------------------------------------- 4. step 3: where the growth went
fig, ax = page(
    4,
    [[("Growth is concentrated,", INK)],
     [("led by ", INK), ("Texas and Virginia", GREEN)]],
    f"U.S. commercial sales rose {US_D/1000:.0f} TWh from 2019 to 2025. Texas and\n"
    f"Virginia added {TXVA:.0f}% of it and ten states {TOP10:.0f}%, while {N_DECL_STATES} states and\n"
    "DC used less. EIA ties Virginia's growth largely to data centers.",
    "Sources: U.S. EIA, Electricity Data Browser, retail sales of electricity, commercial sector,\n"
    "annual 2019 and 2025 (million kWh), change in TWh with percent change in parentheses;\n"
    "EIA, Today in Energy, May 5, 2026 (Virginia). The data center attribution covers Virginia only.",
    kicker="WHERE IT GREW",
)
gain = top.head(10)
loss = st.sort_values("d_gwh").head(5).sort_values("d_gwh", ascending=False)
rows = list(gain.itertuples()) + [None] + list(loss.itertuples())
BY, BH = 450, 620
a = inset(fig, L + 210, BY, W - 2 * L - 380, BH)
for i, r in enumerate(rows):
    if r is None:
        continue
    v = r.d_gwh / 1000
    c = GREEN if i < 2 else (GREEN2 if v > 0 else BROWN)
    a.barh(i, v, color=c, height=0.72)
    lab = f"{v:+.1f}  ({r.d_pct:+.0f}%)"
    a.text((v if v > 0 else 0) + 0.6, i, lab, va="center", ha="left",
           fontsize=16.5, color=INK if v > 0 else BROWN, fontweight="bold" if i < 2 else "normal")
    a.text(-4.3, i, r.Index, va="center", ha="right", fontsize=18, color=INK,
           fontweight="bold" if i < 2 else "normal")
a.axvline(0, color=INK, lw=1.2)
a.set_ylim(len(rows) - 0.4, -0.6)
a.set_xlim(-4.3, 36)
a.set_xticks([])
a.set_yticks([])
a.text(-4.3, 10, "Largest declines", ha="right", va="center", fontsize=15, color=BROWN, fontweight="bold")
a.text(23, 4.5, "Virginia: EIA says its growth\nis largely driven by data centers", fontsize=15.5,
       color=GREEN, fontweight="bold", va="center", linespacing=1.35, clip_on=False)
pages.append(fig)

# ---------------------------------------------------------------- 5. step 4: prices
fig, ax = page(
    5,
    [[("Prices rose ", INK), ("less", GREEN), (" where", INK)],
     [("demand grew the most", INK)]],
    "Each dot is a state: % change in commercial sales and in average\n"
    "commercial price, 2019 to 2025. Green: the 10 states that added\n"
    f"the most TWh. Across 50 states and DC, r = {R:.2f}.",
    "Source: U.S. EIA, Electricity Data Browser, commercial retail sales and average retail price,\n"
    "annual 2019 and 2025. Average price = revenue / sales, nominal cents per kWh. 50 states + DC.",
    kicker="PRICES",
)
a = inset(fig, L + 80, 440, W - 2 * L - 100, 560)
is_top = st.index.isin(top.head(10).index)
assert (st.p_pct[is_top] < US_P_PCT).all(), "a top-10 state's price rose faster than the U.S."
a.axhline(US_P_PCT, color=LIGHT, lw=1.5, ls=(0, (4, 4)))
a.axvline(US_PCT, color=LIGHT, lw=1.5, ls=(0, (4, 4)))
a.scatter(st.d_pct[~is_top], st.p_pct[~is_top], s=110, color="#c7c7cc", edgecolor="white", lw=1, zorder=3)
a.scatter(st.d_pct[is_top], st.p_pct[is_top], s=150, color=GREEN, edgecolor="white", lw=1, zorder=4)
lab = {"VA": (6, 6), "TX": (6, -14), "OR": (-8, 8), "ND": (-10, 6), "NE": (-10, 8), "OK": (6, 6),
       "CA": (6, 4), "ME": (6, 2), "DC": (6, 2), "NY": (-8, 6), "OH": (-8, 4), "WY": (8, 2)}
for name, r in st.iterrows():
    if r.abbr in lab:
        dx, dy = lab[r.abbr]
        a.annotate(r.abbr, (r.d_pct, r.p_pct), xytext=(dx, dy), textcoords="offset points",
                   fontsize=16, fontweight="bold", color=GREEN if is_top[st.index.get_loc(name)] else GRAY,
                   ha="left" if dx > 0 else "right")
a.set_xlim(-25, 90)
a.set_ylim(-25, 75)
a.set_xticks([-20, 0, 20, 40, 60, 80])
a.set_xticklabels(["-20%", "0", "+20%", "+40%", "+60%", "+80%"])
a.set_yticks([-20, 0, 20, 40, 60])
a.set_yticklabels(["-20%", "0", "+20%", "+40%", "+60%"])
a.grid(color=GRID, lw=1)
a.set_axisbelow(True)
a.set_xlabel("Change in commercial sales, 2019-2025", fontsize=17, color=GRAY, labelpad=10)
a.set_ylabel("Change in average commercial price", fontsize=17, color=GRAY, labelpad=8)
a.text(-24, US_P_PCT + 1.5, f"U.S. price {US_P_PCT:+.0f}%", fontsize=15, color=GRAY, va="bottom")
a.text(US_PCT + 1, 72, f"U.S. sales {US_PCT:+.1f}%", fontsize=15, color=GRAY, va="top")
a.text(88, 62, "Green: the 10 states\nthat added the most TWh", fontsize=15, color=GREEN, ha="right", va="top")
pages.append(fig)

# ---------------------------------------------------------------- 6. verdict
print(f"Virginia 2019->2025: sales {VA_S:+.1f}%, commercial price {VA_P:+.1f}%")
fig, ax = page(
    6,
    [[("Price changes in all 10 states", INK)],
     [("were ", INK), ("below", GREEN), (" the U.S. benchmark", INK)]],
    "Change in average commercial price, 2019 to 2025, for the 10 states\n"
    "that added the most commercial electricity sales (in TWh).",
    "Source: U.S. EIA, Electricity Data Browser, commercial sales and average retail price, 2019 and\n"
    "2025. Prices are nominal averages (revenue / sales). Utilities classify large customers as\n"
    "commercial or industrial differently. Links to the data in the first comment.",
    kicker="THE TEN STATES",
    title_size=42,
)
g = top.head(10)
a = inset(fig, L + 210, 420, W - 2 * L - 300, 600)
for i, r in enumerate(g.itertuples()):
    v = r.p_pct
    a.barh(i, v, color=GREEN if r.Index == "Virginia" else GREEN2, height=0.66)
    inside = v >= 8
    a.text(v - 0.8 if inside else max(v, 0) + 0.8, i, f"{v:+.0f}%", va="center",
           ha="right" if inside else "left", fontsize=16.5, color="white" if inside else INK,
           fontweight="bold")
    a.text(-21, i, r.Index, va="center", ha="right", fontsize=18, color=INK,
           fontweight="bold" if r.Index == "Virginia" else "normal")
a.axvline(0, color=INK, lw=1.2)
a.axvline(US_P_PCT, color=BROWN, lw=2, ls=(0, (4, 3)))
a.text(US_P_PCT + 0.8, -0.95, f"U.S. {US_P_PCT:+.0f}%", fontsize=16, color=BROWN, fontweight="bold",
       va="center", ha="left")
a.set_ylim(9.5, -1.4)
a.set_xlim(-21, 34)
a.set_xticks([])
a.set_yticks([])
ax.add_patch(FancyBboxPatch((L, 1074), W - 2 * L, 84, boxstyle="round,pad=0,rounding_size=12",
                            color="#f6efe7", lw=0))
text(ax, L + 20, 1088, "One caveat: these data can't isolate data centers, and they cover\n"
     "commercial prices, not home bills. Most projected data center growth is after 2025.",
     16.5, INK, va="top", linespacing=1.35)
pages.append(fig)

# ---------------------------------------------------------------- save
pdf_path = os.path.join(OUT, "energy_data_centers_carousel.pdf")
with PdfPages(pdf_path) as pdf:
    for i, f in enumerate(pages, 1):
        f.savefig(os.path.join(OUT_PAGES, f"page_{i}.png"), dpi=DPI, facecolor=BG)
        pdf.savefig(f, facecolor=BG)
        plt.close(f)
print("wrote", pdf_path)
