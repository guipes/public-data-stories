# Commercial electricity demand, data centers and prices (U.S., 2016-2026)

A 7-page LinkedIn carousel (1080x1350) built from public U.S. Energy Information Administration (EIA) and DOE / LBNL data: where U.S. commercial electricity demand is growing, how concentrated that growth is, what EIA says about data centers, and what happened to average prices.

- Carousel: [output/energy_data_centers_carousel.pdf](output/energy_data_centers_carousel.pdf)
- Pages as images: [output/pages/](output/pages/)
- Post text and sources: [linkedin_post.md](linkedin_post.md)

![Page 1: U.S. businesses now buy as much electricity as homes](output/pages/page_1.png)

## Rebuild

```
pip install -r ../requirements.txt
python3 src/make_carousel.py
```

Run from this folder. The Inter font is used if installed.

## Headline numbers
- U.S. commercial retail sales: 1,361 TWh (2019) to 1,503 TWh (2025), +142 TWh, +10.5%.
- 12 months to Sep 2026: commercial 1,549 TWh vs residential 1,544 TWh. Jan-Sep 2026 commercial +4.0% vs Jan-Sep 2025.
- Texas +32.7 TWh and Virginia +32.6 TWh, 45.9% of the net U.S. increase. Top 10 states: 91.2%. 19 states declined.
- Virginia commercial sales +60.5% (2019-2025). EIA: growth "largely driven by data centers".
- Across 50 states + DC, % change in commercial sales vs % change in average commercial price, 2019-2025: r = -0.60. U.S. average commercial price +25.2% (nominal).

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
- EIA, Today in Energy, May 19, 2026, "Data center server energy use grows across the commercial building stock" (AEO2026: servers ~7% of commercial electricity in 2025, 22%-33% by 2050): https://www.eia.gov/todayinenergy/detail.php?id=67704
- DOE news release, Dec 20, 2024 (LBNL report: 176 TWh and ~4.4% of U.S. electricity in 2023; 325-580 TWh and 6.7%-12% by 2028): https://www.energy.gov/articles/doe-releases-new-report-evaluating-increase-electricity-demand-data-centers ; report: https://eta-publications.lbl.gov/publications/2024-lbnl-data-center-energy-usage-report

## Method and checks
- Values were transcribed from EIA tables and the Data Browser (eia.gov was not reachable by script). Every table was checked by sums: states add to census divisions and the U.S. (within rounding), months add to annual and YTD totals. Sales-weighted state prices reproduce the division and U.S. averages (2019, 2022, 2025).
- Shares of growth use the net U.S. change (gains minus declines), so they add to 100%.
- Average price = revenue / sales, nominal. Not adjusted for inflation.

## Caveats
- Commercial sales are not data center load. The data center attribution comes from EIA's Virginia analysis, not from the sales numbers; other states are not attributed.
- Utilities classify large customers as commercial or industrial differently; EIA notes some changes reflect reclassification (e.g., Jan-Sep 2026 Texas commercial +11.1 TWh while industrial -11.3 TWh).
- "Edged past residential" holds for the 12 months to Sep 2026; residential demand moves with weather. Not checked before 2016, so no "first time ever" claim.
- Projections (LBNL, AEO2026) are scenario ranges with different bases (all U.S. electricity vs commercial sector).
