# Commercial electricity demand, data centers and prices (U.S., 2016-2026)

A 6-page LinkedIn carousel (1080x1350) built from public U.S. Energy Information Administration (EIA) and DOE / LBNL data. Its finding: the 10 states that added the most commercial electricity sales from 2019 to 2025 all had price changes below the U.S. benchmark. The cover gives that finding with Virginia (sales +60%, price +22%, U.S. +25%); the pages after it show the evidence (data centers' scale, U.S. commercial demand, where the growth went, prices vs demand by state, the 10 states), with one caveat.

- Carousel: [output/energy_data_centers_carousel.pdf](output/energy_data_centers_carousel.pdf)
- Pages as images: [output/pages/](output/pages/)
- Post text and sources: [linkedin_post.md](linkedin_post.md)

![Page 1: Where electricity demand grew most, prices rose less](output/pages/page_1.png)

## Rebuild

```
pip install -r ../requirements.txt
python3 src/make_carousel.py
```

Run from this folder. The Inter font is used if installed.

## Headline numbers
- U.S. commercial retail sales: 1,361 TWh (2019) to 1,503 TWh (2025), +142 TWh, +10.5%.
- 12 months to Sep 2026 (preliminary): commercial 1,549 TWh vs residential 1,544 TWh, a gap of about 5 TWh (0.3%). Jan-Sep 2026 commercial +4.0% vs Jan-Sep 2025.
- Texas +32.7 TWh and Virginia +32.6 TWh, 45.9% of the net U.S. increase. Top 10 states: 91.2%. 18 states and DC declined.
- Virginia commercial sales +60.5% (2019-2025). EIA: growth "largely driven by data centers".
- Across 50 states + DC, % change in commercial sales vs % change in average commercial price, 2019-2025: r = -0.60. U.S. average commercial price +25.2% (nominal). All 10 states with the largest increases in commercial sales (in TWh) had commercial price changes below the U.S. benchmark.

## Data sources
| File | Source | Units | Period |
|---|---|---|---|
| data/raw/eia_epm_table_5_1_us_sales_by_sector.csv | EIA Electric Power Monthly, Table 5.1, https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_01 | thousand MWh (= GWh) | annual 2016-2025; monthly Jan 2024-Sep 2026; YTD and rolling 12 months to Sep |
| data/raw/eia_epm_table_5_4_b_ytd_sep_by_state.csv | EIA Electric Power Monthly, Table 5.4.B, https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_04_b | thousand MWh | Jan-Sep 2026 vs Jan-Sep 2025 |
| data/raw/eia_browser_commercial_sales_annual_2019_2025.csv | EIA Electricity Data Browser, retail sales, commercial, annual, https://www.eia.gov/electricity/data/browser/ (beta: topic 5) | million kWh (= GWh) | 2019-2025 |
| data/raw/eia_browser_commercial_price_annual_2019_2025.csv | EIA Electricity Data Browser, average retail price, commercial, annual (beta: topic 7) | cents/kWh, nominal | 2019-2025 |
| data/processed/derived_state_changes_2019_2025.csv | computed by src/make_carousel.py | GWh, % | 2019-2025 |

Text sources:
- EIA, Today in Energy, May 5, 2026, "Commercial electricity sales have soared in Virginia, driven by data centers": https://www.eia.gov/todayinenergy/detail.php?id=67664
- DOE news release, Dec 20, 2024 (LBNL report: 58 TWh in 2014, 176 TWh and ~4.4% of U.S. electricity in 2023; 325-580 TWh and 6.7%-12% by 2028): https://www.energy.gov/articles/doe-releases-new-report-evaluating-increase-electricity-demand-data-centers ; report: https://eta-publications.lbl.gov/publications/2024-lbnl-data-center-energy-usage-report

## Method and checks
- Values were transcribed from EIA tables and the Data Browser (eia.gov was not reachable by script). Every table was checked by sums: states add to census divisions and the U.S. (within rounding), months add to annual and YTD totals. Sales-weighted state prices reproduce the division and U.S. averages (2019, 2022, 2025).
- Shares of growth use the net U.S. change (gains minus declines), so they add to 100%.
- Average price = revenue / sales, nominal. Not adjusted for inflation.

## Caveats
- Commercial sales are not data center load. The data center attribution comes from EIA's Virginia analysis, not from the sales numbers; other states are not attributed.
- Utilities classify large customers as commercial or industrial differently; EIA notes some changes reflect reclassification (e.g., Jan-Sep 2026 Texas commercial +11.1 TWh while industrial -11.3 TWh).
- "Edged past residential" holds for the 12 months to Sep 2026; residential demand moves with weather. Not checked before 2016, so no "first time ever" claim.
- The 2028 projection (DOE / LBNL) is a range across scenarios, as a share of all U.S. electricity. EIA's AEO2026 figure for servers (share of commercial-sector electricity in 2050) measures something else and is left out of the carousel.
- Prices: the negative correlation between sales growth and average price change says nothing about what data centers did to rates or bills.

## Review checklist (Dec 16, 2026)
- [x] Declines: 18 states and DC (not 19 states). Fixed on page 4, README and post.
- [x] Commercial vs residential, 12 months to Sep 2026: 1,549.3 vs 1,544.4 TWh, gap 4.9 TWh (0.3%), preliminary. Shown on page 3.
- [x] "Commercial sector" used instead of "businesses".
- [x] Data center attribution stated for Virginia only (EIA, May 5, 2026). The last page's caveat says these data can't isolate data centers.
- [x] Only the DOE / LBNL 2028 projection kept (page 2); EIA's 2050 servers figure removed because it measures a different thing.
- [x] Price page (5) states that all 10 states with the largest increases in commercial sales (in TWh) had commercial price changes below the U.S. benchmark (+25.2%); the cover states the finding with Virginia, and page 6 shows the 10 states against U.S. +25%, with one caveat: these data can't isolate data centers and don't cover home bills.
- [x] Old pages 2 and 3 (bars and waffle) merged into page 4.
- [x] Narrative restructured as a test (Dec 16, 2026): cover poses the question, pages 2-5 are one step each, and the conclusion comes on the last page (6), with no lines announcing the structure. Cover question changed (Dec 16) from "are data centers making electricity more expensive?", which these data can't answer, to "did electricity get pricier where demand grew most?". Then (Dec 16) the finding moved to the cover, with the pages after it as evidence.
- [ ] Massachusetts 2020: a review reported a 1 GWh difference vs EIA's state series. Not rechecked; it doesn't change any figure shown.
