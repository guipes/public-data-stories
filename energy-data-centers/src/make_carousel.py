"""
LinkedIn carousel: commercial electricity demand, data centers and prices (U.S. EIA, DOE/LBNL).

Inputs (data/raw/):
  eia_epm_table_5_1_us_sales_by_sector.csv           EPM Table 5.1, thousand MWh (= GWh)
  eia_browser_commercial_sales_annual_2019_2025.csv   Electricity Data Browser, commercial sales, million kWh (= GWh)
  eia_browser_commercial_price_annual_2019_2025.csv   Electricity Data Browser, commercial average price, cents/kWh
Outputs:
  output/energy_data_centers_carousel.pdf   7 pages, 1080x1350 (4:5)
  output/pages/page_1.png ... page_7.png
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
N_PAGES = 7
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
TXVA = top.share_of_us_growth.head(2).sum()

print(f"US commercial 2019->2025: +{US_D/1000:.1f} TWh ({US_PCT:.1f}%)")
print(f"TX+VA share {TXVA:.1f}%, top5 {TOP5:.1f}%, top10 {TOP10:.1f}%, declining states {N_DECL}")
print(f"US commercial price 2019->2025: {US_P_PCT:+.1f}% ; r(sales%, price%) = {R:.2f}")
r12 = s51.loc["R12_SEP_2026"]
ytd = s51.loc["YTD_SEP_2026", "commercial"] / s51.loc["YTD_SEP_2025", "commercial"] - 1
print(f"R12 Sep 2026: commercial {r12.commercial/1000:.1f} TWh vs residential {r12.residential/1000:.1f} TWh; YTD {ytd*100:+.1f}%")


# ---------------------------------------------------------------- helpers
def text(ax, x, y, s, size, color=INK, weight="normal", ha="left", va="baseline", **kw):
    return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, family=FONT, **kw)


def rich(ax, fig, x, y, parts, size, weight="bold"):
    r = fig.canvas.get_renderer()
    for s, col in parts:
        t = text(ax, x, y, s, size, col, weight)
        x += t.get_window_extent(renderer=r).width
    return x


def page(n, title_lines, sentence, source):
    """Blank page with kicker, title, one sentence, source and credit. Returns fig, ax (pixel coords)."""
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    fig.canvas.draw()
    text(ax, L, 78, "ELECTRICITY & DATA CENTERS", 17, GREEN, "bold")
    text(ax, W - L, 78, f"{n}/{N_PAGES}", 17, LIGHT, "bold", ha="right")
    y = 150
    for parts in title_lines:
        rich(ax, fig, L, y, parts, 46)
        y += 58
    text(ax, L, y - 14, sentence, 21, "#3a3a3c", va="top", linespacing=1.35)
    ax.add_patch(Rectangle((L, 1178), W - 2 * L, 1.5, color=GRID, lw=0))
    text(ax, L, 1196, source, 14, GRAY, va="top", linespacing=1.35)
    text(ax, L, 1318, CREDIT, 15.5, INK, "bold")
    if n < N_PAGES:
        text(ax, W - L, 1318, "swipe →", 15.5, LIGHT, "bold", ha="right")
    return fig, ax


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

# ---------------------------------------------------------------- 1. commercial vs residential
fig, ax = page(
    1,
    [[("U.S. ", INK), ("businesses", GREEN), (" now buy as", INK)],
     [("much electricity as homes", INK)]],
    "Commercial electricity sales were flat from 2016 to 2019, rose\n"
    "10.5% by 2025 and kept growing in 2026. In the 12 months to\n"
    "September 2026, they edged past residential sales.",
    "Source: U.S. Energy Information Administration (EIA), Electric Power Monthly, Table 5.1,\n"
    "retail sales by sector, annual 2016-2025 and monthly through September 2026. Commercial\n"
    "includes offices, stores, schools, hospitals and, for many utilities, data centers.",
)
a = inset(fig, L + 70, 455, W - 2 * L - 250, 640)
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
a.text(2020.3, 1268, "Businesses (commercial)", color=GREEN, fontsize=19, fontweight="bold")
a.text(xr + 0.25, r12.commercial / 1000 + 6, f"{r12.commercial/1000:,.0f}", color=GREEN, fontsize=19,
       fontweight="bold", va="bottom", clip_on=False)
a.text(xr + 0.25, r12.residential / 1000 - 8, f"{r12.residential/1000:,.0f}", color=GRAY, fontsize=19,
       fontweight="bold", va="top", clip_on=False)
a.text(xr, 1485, "12 months\nto Sep\n2026", color=INK, fontsize=15.5, ha="center", va="top")
pages.append(fig)

# ---------------------------------------------------------------- 2. where the growth went
fig, ax = page(
    2,
    [[("Two states", GREEN), (" drove almost half", INK)],
     [("of the growth", INK)]],
    f"From 2019 to 2025, U.S. commercial sales rose by {US_D/1000:.0f} TWh.\n"
    f"Texas and Virginia each added about 33 TWh, together {TXVA:.0f}% of\n"
    f"the net increase. {N_DECL} states used less.",
    "Source: U.S. EIA, Electricity Data Browser, retail sales of electricity, commercial sector,\n"
    "annual 2019 and 2025 (million kWh). Change in TWh; percent change in parentheses.",
)
gain = top.head(10)
loss = st.sort_values("d_gwh").head(5).sort_values("d_gwh", ascending=False)
rows = list(gain.itertuples()) + [None] + list(loss.itertuples())
a = inset(fig, L + 210, 455, W - 2 * L - 380, 700)
yy = np.arange(len(rows))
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
pages.append(fig)

# ---------------------------------------------------------------- 3. concentration waffle
fig, ax = page(
    3,
    [[("Ten states", GREEN), (" delivered", INK)],
     [(f"{TOP10:.0f}% of the growth", INK)]],
    f"Each square is 1% of the {US_D/1000:.0f} TWh national increase, 2019 to\n"
    "2025. The other 40 states and DC added 9% combined, because\n"
    "gains in some were offset by declines in others.",
    "Source: U.S. EIA, Electricity Data Browser, retail sales of electricity, commercial sector,\n"
    "annual 2019 and 2025. Shares of the net U.S. change, rounded to whole squares.",
)
shares = top.share_of_us_growth.head(10)
groups = [(n, shares[n]) for n in shares.index]
groups.append(("All others", 100 - shares.sum()))
# whole squares by largest remainder
raw = np.array([g[1] for g in groups])
sq = np.floor(raw).astype(int)
for k in np.argsort(-(raw - sq))[: 100 - sq.sum()]:
    sq[k] += 1
assert sq.sum() == 100
cols = ["#0f5f35", GREEN] + [GREEN2] * 3 + [GREEN3] * 5 + ["#d9d9de"]
cells = []
for g, n, c in zip(groups, sq, cols):
    cells += [(g[0], c)] * n
cs, gap, x0, y0 = 54, 8, L, 470
for k, (name, c) in enumerate(cells):
    col, row = k % 10, k // 10
    ax.add_patch(FancyBboxPatch((x0 + col * (cs + gap), y0 + row * (cs + gap)), cs, cs,
                                boxstyle="round,pad=0,rounding_size=7", color=c, lw=0))
lx, ly = x0 + 10 * (cs + gap) + 30, y0 + 20
for (name, _), n, c in zip(groups, sq, cols):
    ax.add_patch(FancyBboxPatch((lx, ly - 18), 22, 22, boxstyle="round,pad=0,rounding_size=4", color=c, lw=0))
    bold = "bold" if n >= 20 else "normal"
    text(ax, lx + 36, ly, name, 19, INK, bold)
    text(ax, W - L, ly, f"{n}%", 19, INK, bold, ha="right")
    ly += 54 if name != "South Carolina" else 70
pages.append(fig)

# ---------------------------------------------------------------- 4. small multiples
fig, ax = page(
    4,
    [[("Virginia", GREEN), ("'s commercial demand", INK)],
     [("is up 60% in six years", INK)]],
    "EIA says Virginia's growth is largely driven by data centers.\n"
    "Five other big gainers are shown for scale, indexed to 2019 = 100,\n"
    "with the U.S. in gray.",
    "Sources: U.S. EIA, Electricity Data Browser, commercial retail sales, annual 2019-2025;\n"
    "EIA, Today in Energy, May 5, 2026 (Virginia). The data center attribution is EIA's and\n"
    "covers Virginia only. Other states are shown for scale."
)
panels = ["Virginia", "Oregon", "North Dakota", "Nebraska", "Oklahoma", "Texas"]
usi = US[YRS].values / US.y2019 * 100
pw, ph, gx, gy = 290, 270, 36, 70
for i, name in enumerate(panels):
    cx, cy = L + (i % 3) * (pw + gx), 500 + (i // 3) * (ph + gy)
    a = inset(fig, cx + 10, cy + 40, pw - 20, ph - 60)
    v = sales.loc[name, YRS].values / sales.loc[name, "y2019"] * 100
    a.plot(range(2019, 2026), usi, color=LIGHT, lw=2.5)
    a.plot(range(2019, 2026), v, color=GREEN, lw=4, solid_capstyle="round")
    a.scatter([2025], [v[-1]], color=GREEN, s=40, zorder=5)
    a.set_ylim(80, 190)
    a.set_xlim(2018.7, 2025.4)
    a.set_yticks([100, 150])
    a.set_xticks([2019, 2025])
    a.tick_params(labelsize=13.5)
    a.grid(axis="y", color=GRID, lw=1)
    a.set_axisbelow(True)
    text(ax, cx, cy + 22, name, 19.5, INK, "bold")
    text(ax, cx + pw, cy + 22, f"{v[-1]-100:+.0f}%", 19.5, GREEN, "bold", ha="right")
text(ax, L, 500 + 2 * (ph + gy) - 26, f"Gray line: U.S., {US_PCT:+.1f}%", 15.5, GRAY)
pages.append(fig)

# ---------------------------------------------------------------- 5. projections
fig, ax = page(
    5,
    [[("The projections are ", INK), ("steep", GREEN), (",", INK)],
     [("and far apart", INK)]],
    "Government forecasts agree that data centers will take a bigger\n"
    "share of U.S. electricity. They differ a lot on how much bigger.",
    "Sources: U.S. DOE / Lawrence Berkeley National Laboratory, 2024 United States Data Center Energy\n"
    "Usage Report (Dec 2024); U.S. EIA, Annual Energy Outlook 2026, via Today in Energy,\n"
    "May 19, 2026. Ranges span each report's scenarios. The two rows use different bases.",
)
blocks = [
    ("Data centers, share of all U.S. electricity", "DOE / LBNL", (2023, 4.4), (2028, 6.7, 12.0), 15),
    ("Data center servers, share of commercial-sector electricity", "EIA AEO2026", (2025, 7.0), (2050, 22.0, 33.0), 35),
]
by = 500
for title, who, now, fut, xmax in blocks:
    text(ax, L, by, title, 21, INK, "bold")
    text(ax, L, by + 32, who, 16.5, GRAY)
    x0p, x1p = L + 10, W - L - 10
    sx = lambda v: x0p + (x1p - x0p) * v / xmax
    yl = by + 140
    ax.plot([x0p, x1p], [yl, yl], color=GRID, lw=3, solid_capstyle="round")
    for t in range(0, xmax + 1, 5):
        text(ax, sx(t), yl + 48, f"{t}%", 15, LIGHT, ha="center")
        ax.plot([sx(t), sx(t)], [yl - 8, yl + 8], color=GRID, lw=2)
    ax.add_patch(FancyBboxPatch((sx(fut[1]), yl - 14), sx(fut[2]) - sx(fut[1]), 28,
                                boxstyle="round,pad=0,rounding_size=14", color=GREEN, lw=0, alpha=0.85, zorder=4))
    ax.scatter([sx(now[1])], [yl], s=520, color=INK, zorder=5)
    text(ax, sx(now[1]), yl - 34, f"{now[1]:g}%", 22, INK, "bold", ha="center")
    text(ax, sx(now[1]), yl - 62, f"{now[0]}", 16, GRAY, ha="center")
    mid = (sx(fut[1]) + sx(fut[2])) / 2
    text(ax, mid, yl - 34, f"{fut[1]:g}-{fut[2]:g}%", 22, GREEN, "bold", ha="center")
    text(ax, mid, yl - 62, f"{fut[0]} projection", 16, GRAY, ha="center")
    by += 330
text(ax, L, by - 40, "In energy terms: 176 TWh in 2023, and 325 to 580 TWh\nprojected for 2028 (DOE / LBNL).", 18, GRAY, linespacing=1.35)
pages.append(fig)

# ---------------------------------------------------------------- 6. prices vs demand
fig, ax = page(
    6,
    [[("More demand didn't mean", INK)],
     [("higher ", INK), ("average", GREEN), (" prices", INK)]],
    f"Where commercial sales grew fastest, the average commercial price\n"
    f"tended to rise less (r = {R:.1f}). That doesn't prove bills fell: large new\n"
    "customers on lower rates can pull the average down.",
    "Source: U.S. EIA, Electricity Data Browser, commercial retail sales and average retail price,\n"
    "annual 2019 and 2025. Average price = revenue / sales, nominal cents per kWh. 50 states + DC.",
)
a = inset(fig, L + 80, 455, W - 2 * L - 100, 615)
is_top = st.index.isin(top.head(10).index)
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
a.text(88, 62, "Green: the 10 states\nwith the most growth", fontsize=15, color=GREEN, ha="right", va="top")
pages.append(fig)

# ---------------------------------------------------------------- 7. takeaways + method
fig, ax = page(
    7,
    [[("What I take from it", INK)]],
    "",
    "Data: U.S. EIA Electric Power Monthly (Table 5.1) and Electricity Data Browser (commercial sales\n"
    "and prices by state); EIA Today in Energy (May 5 and May 19, 2026); DOE / LBNL (Dec 2024).\n"
    "Links to the data in the first comment.",
)
items = [
    ("1", "Commercial demand is growing again, unevenly.",
     "U.S. commercial sales grew 10.5% from 2019 to 2025,\nbut ten states account for 91% of the increase."),
    ("2", "Virginia shows how fast data centers can add load.",
     "+60% commercial demand in six years, which EIA\nattributes largely to data centers."),
    ("3", "Prices are a local story too.",
     "The fastest-growing states saw smaller average price\nincreases. Averages hide who pays what."),
]
y = 300
for num, head, body in items:
    ax.add_patch(FancyBboxPatch((L, y - 34), 54, 54, boxstyle="round,pad=0,rounding_size=27", color=GREEN, lw=0))
    text(ax, L + 27, y + 2, num, 24, "white", "bold", ha="center", va="center")
    text(ax, L + 82, y + 2, head, 23, INK, "bold", va="center")
    text(ax, L + 82, y + 34, body, 20, "#3a3a3c", va="top", linespacing=1.35)
    y += 190
y += 10
ax.add_patch(Rectangle((L, y - 30), W - 2 * L, 1.5, color=GRID, lw=0))
text(ax, L, y + 10, "Caveats", 19, INK, "bold")
cav = ("- Commercial sales are not the same as data center load. The link to data centers\n"
       "  comes from EIA's analysis for Virginia, not from the sales data alone.\n"
       "- Utilities classify large customers as commercial or industrial differently, so some\n"
       "  changes can reflect reclassification.\n"
       "- Prices are nominal averages (revenue / sales), not what any one customer pays.")
text(ax, L, y + 30, cav, 17, GRAY, va="top", linespacing=1.4)
pages.append(fig)

# ---------------------------------------------------------------- save
pdf_path = os.path.join(OUT, "energy_data_centers_carousel.pdf")
with PdfPages(pdf_path) as pdf:
    for i, f in enumerate(pages, 1):
        f.savefig(os.path.join(OUT_PAGES, f"page_{i}.png"), dpi=DPI, facecolor=BG)
        pdf.savefig(f, facecolor=BG)
        plt.close(f)
print("wrote", os.path.relpath(pdf_path, HERE))
