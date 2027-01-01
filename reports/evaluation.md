# FightIQ evaluation

Generated 2027-01-01 from 9,048 UFC bouts (1993-11-12 to 2026-12-12).

Every number below is **out of sample**: for each test year the model was trained only on bouts from earlier years, and every fighter stat was computed only from bouts before that fight date.

## Prediction quality, 2015–2026

| Model | Bouts | Accuracy | Log loss | Brier |
|---|---|---|---|---|
| FightIQ model (stats only) | 5,884 | 62.5% | 0.6437 | 0.2262 |
| Your original 9 features, rebuilt point-in-time | 5,884 | 60.7% | 0.6590 | 0.2333 |
| Elo rating only | 5,884 | 55.4% | 0.6826 | 0.2448 |

Bouts with historical odds (5,260 bouts, years where the blend had at least one prior year to learn from):

| Model | Bouts | Accuracy | Log loss | Brier |
|---|---|---|---|---|
| FightIQ model (stats only) | 5,260 | 62.7% | 0.6414 | 0.2251 |
| Bookmaker odds (margin removed) | 5,260 | 66.8% | 0.6048 | 0.2090 |
| **Blend: odds + FightIQ model** | 5,260 | 67.6% | 0.6027 | 0.2080 |

Lower log loss / Brier is better. The stats model alone is weaker than the betting market; the blend starts from the market price and adjusts it using the model.

## Calibration (favoured side)

**Stats model**

| Predicted | Bouts | Avg predicted | Actually won |
|---|---|---|---|
| 50%-60% | 2,598 | 55.0% | 53.5% |
| 60%-70% | 1,934 | 64.6% | 65.3% |
| 70%-80% | 1,017 | 74.2% | 74.2% |
| 80%-90% | 319 | 83.6% | 80.6% |
| 90%-100% | 16 | 91.5% | 75.0% |

**Blend**

| Predicted | Bouts | Avg predicted | Actually won |
|---|---|---|---|
| 50%-60% | 1,692 | 55.0% | 57.2% |
| 60%-70% | 1,670 | 65.0% | 63.8% |
| 70%-80% | 1,225 | 74.5% | 76.3% |
| 80%-90% | 587 | 84.2% | 86.7% |
| 90%-100% | 86 | 92.1% | 89.5% |

## Betting backtest (flat 1 unit, settled at the historical odds)

The rule used by `predict`: back a side when the blend gives it more than 5% expected value, and never bet a bout involving a UFC debutant (the model has no stats for them, and in the backtest it added nothing on those bouts).

| Strategy | Bets | Profit (units) | ROI |
|---|---|---|---|
| Stats model alone, EV > 0% | 3,720 | -90.9 | -2.4% |
| Stats model alone, EV > 5% | 3,174 | -63.7 | -2.0% |
| Stats model alone, EV > 10% | 2,669 | -33.4 | -1.3% |
| Stats model alone, EV > 20% | 1,927 | +5.4 | +0.3% |
| Blend, EV > 0% | 2,624 | +168.1 | +6.4% |
| Blend, EV > 5% | 1,132 | +136.4 | +12.1% |
| Blend, EV > 10% | 484 | +103.1 | +21.3% |
| Blend, EV > 20% | 131 | +42.6 | +32.6% |
| Blend, EV > 5%, debut bouts only (not bet) | 301 | -27.6 | -9.2% |
| Back every favourite | 4,201 | -127.5 | -3.0% |

Rule as used by `predict`: 95% interval for ROI (resampling whole cards) +5.5% to +18.8%.

By year:

| Year | Bets | Profit | ROI |
|---|---|---|---|
| 2016 | 183 | +24.6 | +13.4% |
| 2017 | 175 | +19.3 | +11.0% |
| 2018 | 133 | +18.4 | +13.8% |
| 2019 | 123 | +14.3 | +11.6% |
| 2020 | 87 | +11.3 | +13.0% |
| 2021 | 99 | +8.4 | +8.5% |
| 2022 | 69 | +2.2 | +3.2% |
| 2023 | 62 | +15.6 | +25.1% |
| 2024 | 62 | +5.0 | +8.1% |
| 2025 | 48 | +18.1 | +37.7% |
| 2026 | 91 | -0.7 | -0.8% |

By the odds of the side backed:

| Odds | Bets | ROI |
|---|---|---|
| 1.0–1.5 | 154 | +7.4% |
| 1.5–2.0 | 346 | +7.7% |
| 2.0–3.0 | 418 | +20.2% |
| 3.0–100.0 | 214 | +6.4% |

**Caveats.** The historical odds are closing prices: for each fighter the middle of the closing range across bookmakers on bestfightodds.com (`odds_history/bestfightodds.csv`), then the odds FightIQ published when each card locked, then a public dataset for anything missing. Bets are settled at that middle price; the best price on the day is usually better, the price earlier in the week can be worse. Treat this as evidence worth testing live, not as a guaranteed edge: the Record page compares every suggested bet with the closing line.

## Final model

Trained on 8,452 bouts (2005-02-05 to 2026-12-12). Coefficients are per unit of each A-minus-B feature; *impact* is the log-odds shift for a one-standard-deviation difference.

| Feature | Coefficient | Impact (1 sd) |
|---|---|---|
| age | -0.0500 | -0.263 |
| td_avg | +0.1988 | +0.260 |
| glicko | +0.6536 | +0.260 |
| ctrl_avg | -0.1145 | -0.238 |
| adj_slpm | +0.2219 | +0.207 |
| glicko_rd | -2.1258 | -0.206 |
| adj_sapm | -0.2181 | -0.194 |
| debut | -0.4343 | -0.190 |
| experience | -0.1782 | -0.176 |
| reach | +0.0502 | +0.165 |
| pro_win_pct | +1.6960 | +0.159 |
| adj_ctrld | -0.1047 | -0.145 |
| slpm | -0.1059 | -0.126 |
| adj_ctrl | +0.0768 | +0.123 |
| adj_td | -0.1114 | -0.114 |
| exp_str_acc | +1.9282 | +0.105 |
| layoff | +0.0911 | +0.073 |
| adj_acc | +0.9602 | +0.068 |
| age_old | -0.0290 | -0.065 |
| sapm | -0.0319 | -0.036 |
| adj_tdd | +0.0273 | +0.023 |
| pro_years | +0.0019 | +0.008 |
| pro_fights | +0.0090 | +0.005 |

Blend: logit(p) = 0.883 × logit(market) + 0.319 × model score.
