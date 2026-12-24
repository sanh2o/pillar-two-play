# G2_CALIBRATION_AUDIT — Synthetic Global MNE Population (`N = 250,000`)

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

Generated: `2026-12-24T20:39:34Z` · Canonical OECD CbCR year: **`2023`** · Seed: `20261224` · Runtime: **`7.47 s`**.
Artifact: `data/synthetic_mnes_250k.parquet` (**`72.85 MB`**, zstd Parquet, `1,514,637` active `(MNE, jurisdiction)` cells, mean **`6.06`** jurisdictions/MNE).
Super-population weight: `w = 0.025880` (`6,470` effective OECD CbCR groups / `250,000` synthetic MNEs).

## Hard Calibration Gate (`< 1.0%` L1 Relative Error)

| Marginal | Official 2023 OECD CbCR Target | Weighted Synthetic Total | Relative Error | Status |
|---|---:|---:|---:|:---:|
| `pos_profit_usd` | 8,871,157,998,959.00 | 8,871,157,998,959.00 | **`0.000000%`** | ✅ |
| `pos_tax_accrued_usd` | 1,531,925,396,325.00 | 1,531,925,396,325.00 | **`0.000000%`** | ✅ |
| `total_rev_usd` | 106,601,354,064,429.00 | 106,601,354,064,429.00 | **`0.000000%`** | ✅ |
| `total_employees` | 176,623,838.00 | 176,623,838.00 | **`0.000000%`** | ✅ |
| `total_assets_usd` | 46,974,189,192,952.00 | 46,974,189,192,952.00 | **`0.000000%`** | ✅ |
| `neg_profit_usd` | -1,793,868,229,209.00 | -1,793,868,229,209.00 | **`0.000000%`** | ✅ |

- Max per-jurisdiction L1 relative error across all 55 jurisdictions (6 marginals each): **`0.000000%`** (gate `< 1.0%`).
- Secondary Table III check — share of positive profit in `ETR < 15%` bucket: synthetic **`41.3%`** vs. OECD Table III **`36.5%`**.
- Synthetic MNE revenue quantiles (USD millions): `{"p10": 524.95, "p25": 1456.32, "p50": 4430.38, "p75": 13468.71, "p90": 36086.19, "p95": 65086.55}`.
- Static vectorized `globe_engine` smoke pass (`2,000 × 55`): **`OK`** (zero NaNs/Infs; zero Gate G3 self-play run).

## Top 15 Jurisdictions Residual Sample

| ISO3 | Group | Cells | Pos Profit Err | Pos Tax Err | Rev Err | Emp Err | Assets Err |
|---|---|---:|---:|---:|---:|---:|---:|
| `USA` | `DEVELOPED_HUB` | 140,667 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `CHN` | `DEVELOPING_MARKET` | 114,006 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `SAU` | `DEVELOPING_MARKET` | 25,567 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `JPN` | `DEVELOPED_HUB` | 67,156 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `GBR` | `DEVELOPED_HUB` | 67,350 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `CAN` | `DEVELOPED_HUB` | 45,869 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `DEU` | `DEVELOPED_HUB` | 59,269 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `SGP` | `CONDUIT_HAVEN` | 61,436 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `IRL` | `CONDUIT_HAVEN` | 44,907 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `BRA` | `DEVELOPING_MARKET` | 34,436 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `AUS` | `DEVELOPED_HUB` | 42,062 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `HKG` | `CONDUIT_HAVEN` | 46,290 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `CHE` | `CONDUIT_HAVEN` | 41,782 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `FRA` | `DEVELOPED_HUB` | 37,051 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
| `IDN` | `DEVELOPING_MARKET` | 25,801 | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0.0000% |
