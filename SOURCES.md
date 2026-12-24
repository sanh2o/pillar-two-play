# SOURCES — PillarTwoPlay (Official Data & Statutory Provenance)

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

Live audit run: `2026-12-24T20:13:59Z` via `main/scripts/audit_sources.py`.
Total Gate G0 probe footprint in `data/raw/probes/`: **`9.85 MB`** (hard cap `< 10 MB`).

## Live Source Matrix

| ID | Source | HTTP | Size (bytes) | Truncated? | SHA-256 (probe/file) | Gate | Licence |
|---|---|---:|---:|:---:|---|---|---|
| `oecd_cbcr_i` | Table I — Aggregate totals by jurisdiction | 200 | 524,288 | yes (head) | `91ef7e7a24e0def9…` | G2 | OECD Terms & Conditions (open public statistics; attribution required) |
| `oecd_cbcr_ii` | Table II — Interquartile mean values by jurisdiction | 200 | 524,288 | yes (head) | `67a13e86446fe3b8…` | G2 | OECD Terms & Conditions (open public statistics; attribution required) |
| `oecd_cbcr_iii` | Table III — Aggregate totals by MNE group ETR x jurisdiction | 200 | 524,288 | yes (head) | `fa4c2bd564635f5d…` | G2 | OECD Terms & Conditions (open public statistics; attribution required) |
| `oecd_cbcr_iv` | Table IV — Aggregate totals by MNE sub-group ETR x jurisdiction | 200 | 524,288 | yes (head) | `caa0cb68a0034843…` | G2 | OECD Terms & Conditions (open public statistics; attribution required) |
| `oecd_cbcr_v` | Table V — Distribution points of MNE group size | 200 | 524,288 | yes (head) | `9718d2cef4fc3cd3…` | G2 | OECD Terms & Conditions (open public statistics; attribution required) |
| `oecd_cbcr_vi` | Table VI — Aggregate totals by MNE group size x jurisdiction | 200 | 524,288 | yes (head) | `f6e2339619d2f0e5…` | G2 | OECD Terms & Conditions (open public statistics; attribution required) |
| `oecd_cbcr_dsd_meta` | DSD_CBCR Data Structure & Codelists Metadata | 200 | 379,911 | no | `80489d4256d49999…` | G2 | OECD Terms & Conditions |
| `oecd_cit` | Statutory & small-business CIT rates (DSD_TAX_CIT@DF_CIT v2.0) | 200 | 524,288 | yes (head) | `62fd59a7c9db2d97…` | G2 | OECD Terms & Conditions |
| `oecd_etr_baseline` | Forward-looking ETR baseline (DSD_ETR@DF_ETR_BASELINE v2.1) | 200 | 524,288 | yes (head) | `f4aea76bfa93b29f…` | G2 | OECD Terms & Conditions |
| `oecd_etr_ibrd` | ETR for income-based tax incentives (DSD_ETR@DF_ETR_IBRD v2.1) | 200 | 524,288 | yes (head) | `9c6b8607f924a511…` | G2 | OECD Terms & Conditions |
| `oecd_etr_xbrd` | ETR for expenditure-based tax incentives (DSD_ETR@DF_ETR_XBRD v2.1) | 200 | 524,288 | yes (head) | `08169c8a746b886d…` | G2 | OECD Terms & Conditions |
| `oecd_wht_standard` | Standard withholding tax rates (DSD_WHT@DF_WHT_STANDARD v1.0) | 200 | 524,288 | yes (head) | `98ab7cf91c46b7d6…` | G2 | OECD Terms & Conditions |
| `oecd_globe_examples_pdf` | OECD GloBE Model Rules (Pillar Two) — Illustrative Examples PDF | 200 | 2,758,560 | no | `7b7ad685f2e080a0…` | G1 | OECD Terms & Conditions (official reference PDF) |
| `eu_directive_2022_2523` | Council Directive (EU) 2022/2523 (CELEX 32022L2523) — HTML | 200 | 795,950 | no | `5d91bcebeea1a557…` | G1/G2 | European Union reuse notice (EUR-Lex, free legal text) |
| `uk_finance_no2_act_2023_p3` | UK Finance (No. 2) Act 2023 Part 3 (Multinational Top-up Tax) | 200 | 626,143 | no | `89b864c81899e63e…` | G2 | UK Open Government Licence v3.0 |
| `canada_gmta_2024` | Canada Global Minimum Tax Act (S.C. 2024, c. 17, s. 81) | 403 | 0 | no | `HTTP 403: Forbidden` | G2 | Government of Canada Reproduction of Federal Law Order |
| `oecd_central_record_page` | OECD Central Record — Transitional Qualified Status (landing page) | 403 | 0 | no | `HTTP 403: Forbidden` | reference | OECD Terms & Conditions |
| `oecd_consolidated_commentary_2026` | OECD Consolidated Commentary to GloBE Model Rules (2026 landing page) | 403 | 0 | no | `HTTP 403: Forbidden` | reference | OECD Terms & Conditions |
| `pwc_pillar_two_tracker` | PwC Pillar Two Country Tracker (cross-check reference) | 404 | 0 | no | `HTTP 404: Not Found` | reference | Proprietary web reference (not redistributed) |

## Full SHA-256 Hashes & Exact URLs

- **`oecd_cbcr_i`** — Table I — Aggregate totals by jurisdiction
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRI,1.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRI,1.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `91ef7e7a24e0def9f06c7f62a75bbaf3cd84d85ecb9b86ef8597b1120521410d`
- **`oecd_cbcr_ii`** — Table II — Interquartile mean values by jurisdiction
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRII,1.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRII,1.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `67a13e86446fe3b84f74aa58bfcc7cbcd6d013066e57da25720f4efa53d54985`
- **`oecd_cbcr_iii`** — Table III — Aggregate totals by MNE group ETR x jurisdiction
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRIII,1.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRIII,1.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `fa4c2bd564635f5d99efcf3440f917b5aadeb10446857113bd7cd14b6c40e102`
- **`oecd_cbcr_iv`** — Table IV — Aggregate totals by MNE sub-group ETR x jurisdiction
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRIV,1.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRIV,1.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `caa0cb68a0034843a5d0c26e4d67f00e339bfc1ab94396068264e7df4a4e1069`
- **`oecd_cbcr_v`** — Table V — Distribution points of MNE group size
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRV,1.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRV,1.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `9718d2cef4fc3cd3ec0f8b80f462cb84190acdebf40e1824acf83ca59a4a3652`
- **`oecd_cbcr_vi`** — Table VI — Aggregate totals by MNE group size x jurisdiction
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRVI,1.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_CBCR@DF_CBCRVI,1.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `f6e2339619d2f0e56facbdd0020f48bb791c1785dc0e31997a18c2747f23ba61`
- **`oecd_cbcr_dsd_meta`** — DSD_CBCR Data Structure & Codelists Metadata
  - Probe URL: https://sdmx.oecd.org/public/rest/dataflow/OECD.CTP.TPS/DSD_CBCR@DF_CBCRI/1.1?references=all
  - SHA-256 (`379,911` bytes, truncated=False): `80489d4256d4999982801e8b6d1610b573d7e425d48851654e5459f64d15ef9f`
- **`oecd_cit`** — Statutory & small-business CIT rates (DSD_TAX_CIT@DF_CIT v2.0)
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_TAX_CIT@DF_CIT,2.0/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_TAX_CIT@DF_CIT,2.0/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `62fd59a7c9db2d9765c4a566528da15c2289a920d07c396d2228b8d613b206a3`
- **`oecd_etr_baseline`** — Forward-looking ETR baseline (DSD_ETR@DF_ETR_BASELINE v2.1)
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_ETR@DF_ETR_BASELINE,2.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_ETR@DF_ETR_BASELINE,2.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `f4aea76bfa93b29faf6e5ef20a87ec71f72234c513e946b80718e8bd9b9daad1`
- **`oecd_etr_ibrd`** — ETR for income-based tax incentives (DSD_ETR@DF_ETR_IBRD v2.1)
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_ETR@DF_ETR_IBRD,2.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_ETR@DF_ETR_IBRD,2.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `9c6b8607f924a51106638500f8539490449e42045b426999f70571fe478c2894`
- **`oecd_etr_xbrd`** — ETR for expenditure-based tax incentives (DSD_ETR@DF_ETR_XBRD v2.1)
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_ETR@DF_ETR_XBRD,2.1/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_ETR@DF_ETR_XBRD,2.1/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `08169c8a746b886d48d7e191fe6dfa8df7db6e1b9b55a80274704be9243f9a28`
- **`oecd_wht_standard`** — Standard withholding tax rates (DSD_WHT@DF_WHT_STANDARD v1.0)
  - Probe URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_WHT@DF_WHT_STANDARD,1.0/all?firstNObservations=25&format=csvfilewithlabels
  - Gate G2 Full Bulk URL: https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_WHT@DF_WHT_STANDARD,1.0/all?format=csvfilewithlabels
  - SHA-256 (`524,288` bytes, truncated=True): `98ab7cf91c46b7d67b44eb6e568c17c09da08de7035135016a206c2edef52ee2`
- **`oecd_globe_examples_pdf`** — OECD GloBE Model Rules (Pillar Two) — Illustrative Examples PDF
  - Probe URL: https://www.oecd.org/tax/beps/tax-challenges-arising-from-the-digitalisation-of-the-economy-global-anti-base-erosion-model-rules-pillar-two-examples.pdf
  - Final URL: https://www.oecd.org/content/dam/oecd/en/topics/policy-sub-issues/global-minimum-tax/tax-challenges-arising-from-the-digitalisation-of-the-economy-global-anti-erosion-model-rules-pillar-two-examples.pdf
  - SHA-256 (`2,758,560` bytes, truncated=False): `7b7ad685f2e080a0f00b5a09cd2ad00a55ec9de06dcea777dc758661ce57cc27`
- **`eu_directive_2022_2523`** — Council Directive (EU) 2022/2523 (CELEX 32022L2523) — HTML
  - Probe URL: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32022L2523
  - SHA-256 (`795,950` bytes, truncated=False): `5d91bcebeea1a55710f0a197ec86f51129a9ea2d7b3b0b6216ff8ac59b2796fd`
- **`uk_finance_no2_act_2023_p3`** — UK Finance (No. 2) Act 2023 Part 3 (Multinational Top-up Tax)
  - Probe URL: https://www.legislation.gov.uk/ukpga/2023/30/part/3/enacted
  - SHA-256 (`626,143` bytes, truncated=False): `89b864c81899e63e916a00390814eaf9652e6bc4f64c6bd9bba01a46fc7cda10`
- **`canada_gmta_2024`** — Canada Global Minimum Tax Act (S.C. 2024, c. 17, s. 81)
  - Probe URL: https://laws-lois.justice.gc.ca/eng/acts/G-2.5/FullText.html
  - Status Note: `HTTP 403: Forbidden`
- **`oecd_central_record_page`** — OECD Central Record — Transitional Qualified Status (landing page)
  - Probe URL: https://www.oecd.org/en/topics/policy-issues/global-minimum-tax/central-record-for-purposes-of-the-global-minimum-tax.html
  - Status Note: `HTTP 403: Forbidden`
- **`oecd_consolidated_commentary_2026`** — OECD Consolidated Commentary to GloBE Model Rules (2026 landing page)
  - Probe URL: https://www.oecd.org/en/publications/tax-challenges-arising-from-the-digitalisation-of-the-economy-consolidated-commentary-to-the-global-anti-base-erosion-model-rules-2026_4377e89f-en.html
  - Status Note: `HTTP 403: Forbidden`
- **`pwc_pillar_two_tracker`** — PwC Pillar Two Country Tracker (cross-check reference)
  - Probe URL: https://www.pwc.com/gx/en/services/tax/multinationals/pillar-two-readiness/country-tracker.html
  - Status Note: `HTTP 404: Not Found`

## `DSD_CBCR@DF_CBCRI` Schema Summary (from live SDMX metadata)

- Dimensions: `['REF_AREA', 'COUNTERPART_AREA', 'FREQ', 'MEASURE', 'UNIT_MEASURE', 'STATISTICAL_OPERATION', 'AGGREGATION_TYPE', 'PROFIT_GROUPING', 'EFFECTIVE_TAX_RATE', 'MNE_SIZE']`
- Codelist counts: `{"CL_AGGREGATION_TYPE_CBCR_CTS": 5, "CL_AREA": 558, "CL_DECIMALS": 16, "CL_ETR_GROUPING_CBCR_CTS": 13, "CL_FREQ": 34, "CL_MEASURE_CBCR_CTS": 28, "CL_MNE_SIZE_GROUPING_CBCR_CTS": 7, "CL_OBS_STATUS": 20, "CL_PROFIT_GROUPING_CBCR_CTS": 4, "CL_STATISTICAL_OP_CBCR_CTS": 9, "CL_UNIT_MEASURE": 968}`

## Notes on Access-Gated Reference Pages

- Any reference landing page returning HTTP `403` / `410` (bot wall or moved permalink) is recorded transparently above without bypassing access controls.
- Gate G1 statutory validation uses the live HTTP-200 **OECD GloBE Illustrative Examples PDF** (`oecd_globe_illustrative_examples.pdf`) and **Council Directive (EU) 2022/2523** (`eu_directive_2022_2523.html`).
- Gate G2 population calibration uses the live HTTP-200 **OECD SDMX API** (`sdmx.oecd.org`) for CbCR Tables I–VI, statutory CIT rates, forward-looking ETRs, and standard WHT rates — paired with a curated national enactment YAML backed by primary statute URLs.

## Gate G2 Bulk Downloads (SHA-256 Verified)

Downloaded: `2026-12-24T20:37:18Z` via `main/src/population/ingest_oecd.py`.
Canonical calibration year selected: **`2023`**.
Total compressed footprint in `data/raw/`: **`2.47 MB`** (raw CSVs not kept uncompressed).

| ID | File | Rows | Compressed | Uncompressed | SHA-256 (`.csv.gz`) |
|---|---|---:|---:|---:|---|
| `oecd_cbcr_table1_2021_2023` | `oecd_cbcr_table1_2021_2023.csv.gz` | 263,085 | 2,002,656 B | 25,864,861 B | `6ee184cb2599f3c16979ff4e5d4b2f8ff3a7ce63b722f9ac3f7ab631f0234516` |
| `oecd_cbcr_table3_2022_2023` | `oecd_cbcr_table3_2022_2023.csv.gz` | 61,518 | 458,056 B | 6,543,906 B | `55b80ff8a6216f8b195ba6b2414b27c45f0c1a0240fc39a99face03345c12f23` |
| `oecd_cbcr_table5_2021_2023` | `oecd_cbcr_table5_2021_2023.csv.gz` | 2,360 | 21,548 B | 221,112 B | `e1060384299d1fd16c7c53ccecc41a2de92601b9e4717a993e9889ebd07cc195` |
| `oecd_cit_2023_2026` | `oecd_cit_2023_2026.csv.gz` | 2,060 | 7,771 B | 191,388 B | `14d2812f1d3bff7f12231bd26905ad8ee6f4eef3cf350b8c621894dd082fcf6f` |
| `oecd_etr_baseline_2023_2025` | `oecd_etr_baseline_2023_2025.csv.gz` | 11,305 | 95,252 B | 1,275,133 B | `ad4f81ed031cc98c0153255840aaca419bdd7b525afc533363ec28bccbdaafd0` |
| `oecd_etr_xbrd_2023_2025` | `oecd_etr_xbrd_2023_2025.csv.gz` | 660 | 3,366 B | 64,961 B | `654be046b1dbe37236f4e8b2e437e5406007da5a475dc22f5c4ff15b2efedaef` |
