# FightIQ evaluation

Generated 2026-12-02 from 9,013 UFC bouts (1994-03-11 to 2026-11-21).

Every number below is **out of sample**: for each test year the model was trained only on bouts from earlier years, and every fighter stat was computed only from bouts before that fight date.

## Prediction quality, 2015–2026

| Model | Bouts | Accuracy | Log loss | Brier |
|---|---|---|---|---|
| FightIQ model (stats only) | 5,858 | 62.5% | 0.6434 | 0.2260 |
| Your original 9 features, rebuilt point-in-time | 5,858 | 60.8% | 0.6589 | 0.2333 |
| Elo rating only | 5,858 | 55.4% | 0.6827 | 0.2448 |

Bouts with historical odds (5,238 bouts, years where the blend had at least one prior year to learn from):

| Model | Bouts | Accuracy | Log loss | Brier |
|---|---|---|---|---|
| FightIQ model (stats only) | 5,238 | 62.7% | 0.6411 | 0.2249 |
| Bookmaker odds (margin removed) | 5,238 | 66.8% | 0.6043 | 0.2088 |
| **Blend: odds + FightIQ model** | 5,238 | 67.6% | 0.6022 | 0.2077 |

Lower log loss / Brier is better. The stats model alone is weaker than the betting market; the blend starts from the market price and adjusts it using the model.

## Calibration (favoured side)

**Stats model**

| Predicted | Bouts | Avg predicted | Actually won |
|---|---|---|---|
| 50%-60% | 2,587 | 55.0% | 53.5% |
| 60%-70% | 1,926 | 64.6% | 65.2% |
| 70%-80% | 1,014 | 74.2% | 74.4% |
| 80%-90% | 315 | 83.6% | 81.0% |
| 90%-100% | 16 | 91.5% | 75.0% |

**Blend**

| Predicted | Bouts | Avg predicted | Actually won |
|---|---|---|---|
| 50%-60% | 1,687 | 55.0% | 57.3% |
| 60%-70% | 1,661 | 65.0% | 63.9% |
| 70%-80% | 1,218 | 74.5% | 76.4% |
| 80%-90% | 587 | 84.2% | 86.7% |
| 90%-100% | 85 | 92.1% | 89.4% |

## Betting backtest (flat 1 unit, settled at the historical odds)

The rule used by `predict`: back a side when the blend gives it more than 5% expected value, and never bet a bout involving a UFC debutant (the model has no stats for them, and in the backtest it added nothing on those bouts).

| Strategy | Bets | Profit (units) | ROI |
|---|---|---|---|
| Stats model alone, EV > 0% | 3,705 | -87.0 | -2.3% |
| Stats model alone, EV > 5% | 3,160 | -59.8 | -1.9% |
| Stats model alone, EV > 10% | 2,657 | -33.1 | -1.2% |
| Stats model alone, EV > 20% | 1,922 | +3.6 | +0.2% |
| Blend, EV > 0% | 2,606 | +165.9 | +6.4% |
| Blend, EV > 5% | 1,121 | +138.3 | +12.3% |
| Blend, EV > 10% | 480 | +103.8 | +21.6% |
| Blend, EV > 20% | 131 | +42.6 | +32.6% |
| Blend, EV > 5%, debut bouts only (not bet) | 298 | -32.3 | -10.8% |
| Back every favourite | 4,184 | -125.1 | -3.0% |

Rule as used by `predict`: 95% interval for ROI (resampling whole cards) +5.7% to +18.9%.

By year:

| Year | Bets | Profit | ROI |
|---|---|---|---|
| 2016 | 183 | +22.5 | +12.3% |
| 2017 | 174 | +20.3 | +11.7% |
| 2018 | 133 | +18.4 | +13.8% |
| 2019 | 123 | +14.3 | +11.6% |
| 2020 | 87 | +11.3 | +13.0% |
| 2021 | 99 | +8.4 | +8.5% |
| 2022 | 69 | +2.2 | +3.2% |
| 2023 | 61 | +16.6 | +27.2% |
| 2024 | 62 | +5.0 | +8.1% |
| 2025 | 47 | +17.4 | +37.1% |
| 2026 | 83 | +2.0 | +2.4% |

By the odds of the side backed:

| Odds | Bets | ROI |
|---|---|---|
| 1.0–1.5 | 152 | +8.8% |
| 1.5–2.0 | 339 | +7.9% |
| 2.0–3.0 | 415 | +20.6% |
| 3.0–100.0 | 215 | +5.9% |

**Caveats.** The historical odds are closing prices: for each fighter the middle of the closing range across bookmakers on bestfightodds.com (`odds_history/bestfightodds.csv`), then the odds FightIQ published when each card locked, then a public dataset for anything missing. Bets are settled at that middle price; the best price on the day is usually better, the price earlier in the week can be worse. Treat this as evidence worth testing live, not as a guaranteed edge: the Record page compares every suggested bet with the closing line.

## Final model

Trained on 8,426 bouts (2005-02-05 to 2026-11-21). Coefficients are per unit of each A-minus-B feature; *impact* is the log-odds shift for a one-standard-deviation difference.

| Feature | Coefficient | Impact (1 sd) |
|---|---|---|
| td_avg | +0.2037 | +0.267 |
| age | -0.0501 | -0.263 |
| glicko | +0.6513 | +0.259 |
| ctrl_avg | -0.1175 | -0.244 |
| adj_slpm | +0.2258 | +0.211 |
| glicko_rd | -2.1383 | -0.207 |
| adj_sapm | -0.2217 | -0.197 |
| debut | -0.4327 | -0.189 |
| experience | -0.1778 | -0.175 |
| reach | +0.0505 | +0.166 |
| pro_win_pct | +1.7223 | +0.162 |
| adj_ctrld | -0.1026 | -0.142 |
| adj_ctrl | +0.0797 | +0.127 |
| slpm | -0.1046 | -0.124 |
| adj_td | -0.1148 | -0.118 |
| exp_str_acc | +1.9457 | +0.106 |
| layoff | +0.0934 | +0.075 |
| age_old | -0.0297 | -0.067 |
| adj_acc | +0.9249 | +0.065 |
| sapm | -0.0320 | -0.036 |
| adj_tdd | +0.0259 | +0.022 |
| pro_years | +0.0030 | +0.013 |
| pro_fights | +0.0059 | +0.003 |

Blend: logit(p) = 0.886 × logit(market) + 0.320 × model score.
