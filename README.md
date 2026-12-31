# FX budget risk for euro-area importers

![Euro-FX-Budget-Risk project cover](https://raw.githubusercontent.com/Rohith-gargula/Rohith-gargula/main/gallery/fx-cover.svg)
[Run the interactive scenario](https://rohith-gargula.github.io/Rohith-gargula/fx/) · [SQL](risk.sql) · [Python](build.py) · [Month-end rates](monthly.csv)



## Treasury decision

For a hypothetical €1.2m annual invoice book, how much cover keeps a 10% euro decline within a €36,000 reserve?

At a 25 basis point lock cost, **75% is the first tested quarter-step that closes the gap**. Compare executable prices for 50% and 75% cover before committing. The higher cover costs about €790 more on average in this simulation. It also removes some upside when the euro strengthens.

| Share locked | Mean extra cost | Annual 95% VaR | Worst 5% average | Stress gap |
|---:|---:|---:|---:|---:|
|0%|−€160|€6,151|€8,416|€97,333|
|50%|€1,420|€4,575|€5,708|€32,167|
|75%|€2,210|€3,788|€4,354|€0|
|100%|€3,000|€3,000|€3,000|€0|

[Scenario grid](scenarios.csv) · [Rolling forecasts](backtest.csv) · [Power BI project](PowerBI/) · [Tests](test_risk.py)

**Forecast validation.** In 2020–2025 the monthly 95% limit was exceeded 30 times in 432 forecasts (6.94% versus 5% nominal). SEK had 8 breaches in 72 months and GBP had 2. Each forecast takes the 57th ordered loss from the preceding 60 months. A short window, discrete ranks and shared currency shocks limit interpretation. These historical exceptions warrant further monitoring before operational use.

**Simulation design.** For each of 10,000 simulated years, Python draws 12 months with replacement from 2015–2025 using seed 2026. Each €100k monthly basket resets to equal euro weights. Sampling all six currencies together preserves contemporaneous dependence. Annual VaR uses rank 9,500 and Expected Shortfall averages the largest 500 annual costs. This in-sample bootstrap misses serial dependence and unprecedented shocks.

**Stress assumptions.** The stress case applies a 10% decline in foreign units per euro to each invoice relative to booking, increasing uncovered euro cost by 1/0.9 − 1 or 11.11%. Covered amounts settle at booking cost plus a hypothetical fee. Real forwards include rate differentials, spreads and maturity effects. This simplified comparison excludes collateral, early settlement and cash timing. Annual funding gaps can hide interim liquidity needs.

**Power BI Desktop.** Download or clone the full repository, open `PowerBI/Treasury.pbip` and refresh. Two pages compare monthly currency risk and annual coverage scenarios. Power Query embeds summary tables so no local data paths are needed. Python regenerates the source. Both pages were checked in Power BI Desktop after refresh. With all coverage levels selected, the lowest tested cover with no stress gap is 75%. Select 50% to see a remaining gap of €32,167.

Run `python build.py` then `python -m unittest -v` from the repository root. Tests use the frozen historical snapshot.


## Dashboard walkthrough

Monthly USD invoice costs with a 3% reserve

<details>
<summary>View Monthly USD invoice costs with a 3% reserve</summary>

[![Monthly USD invoice costs with a 3% reserve](fx.png)](https://rohith-gargula.github.io/Rohith-gargula/fx/)

</details>

Simulated annual costs at 75% cover

<details>
<summary>View Simulated annual costs at 75% cover</summary>

[![Simulated annual costs at 75% cover](fx-detail.png)](https://rohith-gargula.github.io/Rohith-gargula/fx/)

</details>

## Single-currency invoice analysis

**Which invoices deserve a liquidity review?** For a €100,000 booking with €3,000 held in reserve, USD exceeded the reserve twice as often as CHF. Yet CHF produced a much larger single shortfall. Track both the frequency of funding gaps and the amount needed in a stress month.

|Invoice currency|Months above 3% out of 132|95th percentile cost increase|Largest gap after reserve|
|---|---:|---:|---:|
|USD|8|3.14%|€4,395|
|GBP|4|2.54%|€2,630|
|PLN|2|2.21%|€1,229|
|SEK|6|2.91%|€727|
|CHF|4|2.22%|€11,864|
|INR|7|3.07%|€6,421|

**Try it.** Increase the buffer to 5% for CHF. Even with €105,000 available, the January 2015 payment would have required another €9,864. Check the timing and concentration of actual CHF obligations before proposing a reserve policy.

## Reproduce the analysis
Run `python build.py` from the repository root with Python 3.11+ and open `index.html`. Use `python build.py --refresh` to rebuild the fixed-period snapshot from the [European Central Bank reference rates](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip). Source ECB, transformed from daily to last published observation per month. No packages required.

December 2014 supplies the first booking rate. Each simulated invoice fixes foreign units equal to €100,000 at booking. SQLite LAG pairs consecutive month-ends. Divide booking rate by settlement rate and subtract one to measure the change in euro cost. Each currency must have every settlement month from January 2015 to December 2025. The nearest-rank 95th percentile uses the 126th ordered observation.

These are independent scenarios in the sense of separate invoices, with shared market conditions across currencies. The results describe historical reference rates. They exclude actual trades, spreads, fees, hedges and intramonth moves. A reserve covers a gap without reducing the cost.

## What changes when we measure the worst 5%?
[Compare the six currencies](stress.csv). For a €100,000 booking, USD had the highest one-month historical 95% Value at Risk (€3,139). INR had the highest Expected Shortfall (€5,035), while CHF had the largest single cost increase (€14,864). A treasury team screening by frequency alone would miss these differences.

Both metrics measure the increase in euro cost before applying any cash reserve. VaR uses the 126th of 132 sorted observations. Expected Shortfall averages the worst 5% of the empirical distribution, weighting the six largest losses fully and the seventh at 60%, then dividing by 6.6. A handful of months drive the result, so check individual events before using it for planning.
