# RELYNDYA — Mock Dataset Generation & Testing Guide

**Course:** BISL504 Data Visualization Lab  
**Project:** RELYNDYA — Visualizing Reliance's Business and Market Footprint in India  
**Module:** Mock Dataset Engine & Testing Harness  

---

## 1. Overview & Purpose

The RELYNDYA application features a complete **Synthetic Mock Dataset Engine** designed to facilitate testing, simulation, and validation without altering or compromising the audited production datasets frozen in `data/` and `clean_data/`.

This framework allows developers, evaluators, and test pipelines to:
1. Generate realistic, mathematically consistent synthetic datasets matching all 10 project CSV schemas.
2. Control simulation parameters including random seeds, variance/noise levels, and macroeconomic scenarios.
3. Switch the Streamlit web application between production data and synthetic test data seamlessly using an environment variable (`RELYNDYA_USE_MOCK=1`).
4. Execute automated headless unit and integration tests across all visualizations, KPI computations, and interactive controls.

---

## 2. Directory Structure & File Inventory

The mock data system mirrors the production data architecture with complete schema equivalence:

```
~/Desktop/DVP/
├── data/                               # [FROZEN] Master verified production datasets
├── clean_data/                         # [FROZEN] Cleaned production datasets
├── mock_data/                          # [GENERATED] Isolated synthetic test datasets
│   ├── data/                           # Raw synthetic source CSVs
│   │   ├── verified_ril_financial_segment_growth.csv  (8 rows x 9 cols)
│   │   ├── verified_telecom_market_subscribers.csv    (8 rows x 7 cols)
│   │   ├── verified_reliance_retail_footprint.csv     (8 rows x 7 cols)
│   │   ├── verified_indian_economic_indicators.csv    (8 rows x 6 cols)
│   │   └── data_sources_and_verification.csv          (200 rows x 11 cols)
│   └── clean_data/                     # Processed synthetic wide & long CSVs
│       ├── clean_ril_financial_segment_growth.csv     (8 rows x 17 cols, Wide)
│       ├── clean_ril_segments_long.csv                (32 rows x 6 cols, Long/Tidy)
│       ├── clean_telecom_market_subscribers.csv       (8 rows x 11 cols, Wide)
│       ├── clean_telecom_subscribers_long.csv         (32 rows x 6 cols, Long/Tidy)
│       └── clean_reliance_retail_footprint.csv        (8 rows x 12 cols, Wide)
├── scripts/
│   ├── generate_mock_data.py           # CLI generator producing raw & clean mock CSVs
│   ├── test_with_mock_data.py          # Automated verification test suite for mock data
│   └── verify_phase5.py                # Formal production verification test suite
└── docs/
    └── mock_data_guide.md              # This documentation guide
```

---

## 3. How to Generate Mock Data

The generator script [`scripts/generate_mock_data.py`](file:///Users/sj/Desktop/DVP/scripts/generate_mock_data.py) provides a flexible command-line interface.

### Default Generation (Realistic Baseline)
```bash
python3 scripts/generate_mock_data.py
```
This generates synthetic datasets with seed `42` and `5%` random perturbation, guaranteeing realistic growth trajectories and zero null values.

### Custom Parameter Options

| CLI Argument | Type | Default | Description |
| :--- | :---: | :---: | :--- |
| `--seed` | Integer | `42` | Random seed for exact numerical reproducibility. |
| `--noise` | Float | `0.05` | Standard deviation for Gaussian perturbation (e.g. `0.10` for 10% variance). |
| `--scenario` | String | `realistic` | Preset growth scenario: `realistic`, `high_growth`, or `recession`. |
| `--out-data-dir` | Path | `mock_data/data` | Destination directory for raw synthetic files. |
| `--out-clean-dir`| Path | `mock_data/clean_data`| Destination directory for processed wide/long files. |

#### Example: Generating High Growth Scenario
```bash
python3 scripts/generate_mock_data.py --scenario high_growth --noise 0.08 --seed 101
```

#### Example: Generating Recession Scenario for Stress Testing
```bash
python3 scripts/generate_mock_data.py --scenario recession --noise 0.05 --seed 202
```

---

## 4. How to Run the Application with Mock Data

You can switch to mock data using any of the following convenient methods:

### Method 1: In-App UI Toggle (Easiest — No Terminal Syntax Required)
1. Launch the application normally in any shell:
   ```bash
   streamlit run app.py
   ```
2. In the left sidebar, scroll down to **"🛠️ Dataset Source Mode"**.
3. Check the box **"Enable Mock Test Data"**.  
   *The application will instantly refresh in your browser and display synthetic test data with the `🧪 MOCK TEST DATA ACTIVE` banner.*

### Method 2: Command-Line Flag (`--mock`)
Launch Streamlit and pass `--mock` directly:
```bash
streamlit run app.py -- --mock
```

### Method 3: Universal Environment Variable (`env`)
In shells like `tcsh` or `csh`, direct assignment syntax (`VAR=val command`) triggers `Command not found`. Use the universal `env` command, which works across all shells (bash, zsh, csh, tcsh, fish):
```bash
env RELYNDYA_USE_MOCK=1 streamlit run app.py
```
*(If using `csh`/`tcsh` natively: `setenv RELYNDYA_USE_MOCK 1 && streamlit run app.py`)*

### Method 4: Production Mode (Default)
To view audited production records, simply launch without flags:
```bash
streamlit run app.py
```

---

## 5. Automated Verification & Test Suites

The repository contains two distinct, complementary test harnesses:

### 1. Mock Data Test Suite (`scripts/test_with_mock_data.py`)
Executes an end-to-end verification run with synthetic data:
```bash
python3 scripts/test_with_mock_data.py
```
**Verification Scope:**
- **File & Schema Checks:** Verifies that all 10 mock CSVs exist, match expected dimensions, and contain 0 null values.
- **Mathematical Invariants:** Asserts that segment revenues sum to Gross Revenue, telecom operator subscribers sum to Total Wireless Subscribers, and productivity ratios are properly calculated.
- **Plotly Assertions:** Ensures all 7 primary visualization functions generate valid `go.Figure` instances with active traces.
- **Streamlit AppTest Simulation:** Automates headless navigation through all 5 sidebar sections, verifies chart rendering, tests timeline slider range slicing, and validates the filter reset button.

### 2. Production Regression Test Suite (`scripts/verify_phase5.py`)
Validates that production datasets and baseline calculations remain unchanged:
```bash
python3 scripts/verify_phase5.py
```

---

## 6. Schema Reference & Mathematical Invariants

| Dataset Name | Primary Keys | Derived Columns & Consistency Rules |
| :--- | :--- | :--- |
| `verified_ril_financial_segment_growth.csv` | `Financial Year` | $\text{Gross Revenue} = \text{O2C} + \text{Retail} + \text{Digital} + \text{Others}$ |
| `clean_ril_financial_segment_growth.csv` | `Financial_Year`, `Year` | $\sum \text{Share\_Pct} = 100\%$, $\text{Consumer\_Share\_Pct} = \text{Retail} + \text{Digital}$ |
| `clean_ril_segments_long.csv` | `Financial_Year`, `Segment` | Tidy format with 4 segments per fiscal year (32 rows total) |
| `verified_telecom_market_subscribers.csv` | `Financial Year` | $\text{Total Wireless} = \text{Jio} + \text{Airtel} + \text{Vi} + \text{BSNL}$ |
| `clean_telecom_market_subscribers.csv` | `Financial_Year`, `Year` | Exact operator market shares $(\%)$ summing to $100\%$ |
| `clean_telecom_subscribers_long.csv` | `Financial_Year`, `Operator` | Tidy format with 4 operators per fiscal year (32 rows total) |
| `clean_reliance_retail_footprint.csv` | `Financial_Year`, `Year` | $\text{Rev/Store} = \text{Revenue} / \text{Stores}$, $\text{Rev/SqFt} = (\text{Rev} \times 10) / \text{Area}$ |
| `data_sources_and_verification.csv` | `Dataset`, `Variable`, `Year` | 200 audited line items matching generated values with synthetic test tags |
