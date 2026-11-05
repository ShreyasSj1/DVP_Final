#!/usr/bin/env python3
"""
RELYNDYA — Mock Dataset Generator & Pipeline Processor
Course: BISL504 Data Visualization Lab

Generates a complete, schema-compliant synthetic mock dataset mirroring
the original verified production datasets in data/ and clean_data/.
"""

import os
import argparse
import numpy as np
import pandas as pd

YEARS = ["FY2017", "FY2018", "FY2019", "FY2020", "FY2021", "FY2022", "FY2023", "FY2024"]

def generate_mock_datasets(seed=42, noise_level=0.05, scenario="realistic", out_data_dir=None, out_clean_dir=None):
    """
    Generates mock raw datasets and transforms them into clean wide/long datasets.
    """
    np.random.seed(seed)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    if out_data_dir is None:
        out_data_dir = os.path.join(base_dir, "mock_data", "data")
    if out_clean_dir is None:
        out_clean_dir = os.path.join(base_dir, "mock_data", "clean_data")
        
    os.makedirs(out_data_dir, exist_ok=True)
    os.makedirs(out_clean_dir, exist_ok=True)
    
    print(f"Generating mock datasets with seed={seed}, noise={noise_level}, scenario='{scenario}'...")
    print(f"Output raw directory:   {out_data_dir}")
    print(f"Output clean directory: {out_clean_dir}")
    
    n_years = len(YEARS)
    
    # Growth scenario multipliers
    if scenario == "high_growth":
        growth_boost = np.linspace(1.0, 1.25, n_years)
    elif scenario == "recession":
        growth_boost = np.linspace(1.0, 0.85, n_years)
    else: # realistic
        growth_boost = np.ones(n_years)
        
    def add_noise(base_arr, noise_std):
        perturb = 1.0 + np.random.normal(0, noise_std, len(base_arr))
        return base_arr * perturb * growth_boost

    # -------------------------------------------------------------------------
    # 1. MOCK RIL FINANCIAL SEGMENT DATA (RAW)
    # -------------------------------------------------------------------------
    # Baseline financial values (FY17-FY24)
    base_o2c = np.array([241674, 307031, 394846, 375416, 278940, 467113, 564639, 564748], dtype=float)
    base_retail = np.array([33765, 69198, 130566, 162936, 157629, 199704, 260364, 306786], dtype=float)
    base_digital = np.array([1207, 20154, 43410, 68462, 86493, 100163, 118791, 132045], dtype=float)
    base_others = np.array([53534, 34348, 53987, 52391, 16176, 25776, 32730, 35457], dtype=float)
    
    # Synthesize with noise
    mock_o2c = np.round(add_noise(base_o2c, noise_level)).astype(int)
    mock_retail = np.round(add_noise(base_retail, noise_level)).astype(int)
    mock_digital = np.round(add_noise(base_digital, noise_level)).astype(int)
    mock_others = np.round(add_noise(base_others, noise_level)).astype(int)
    
    # Gross Revenue is sum of segments to maintain mathematical consistency
    mock_gross = mock_o2c + mock_retail + mock_digital + mock_others
    
    # EBITDA ~ 16% - 18% of Gross Revenue
    ebitda_margins = np.array([0.168, 0.172, 0.148, 0.155, 0.181, 0.159, 0.157, 0.179])
    mock_ebitda = np.round(mock_gross * (ebitda_margins + np.random.normal(0, 0.005, n_years))).astype(int)
    
    # PAT ~ 7% - 9% of Gross Revenue
    pat_margins = np.array([0.091, 0.084, 0.064, 0.060, 0.099, 0.077, 0.068, 0.070])
    mock_pat = np.round(mock_gross * (pat_margins + np.random.normal(0, 0.003, n_years))).astype(int)
    
    # Capex
    base_capex = np.array([114742, 79697, 66684, 76432, 79640, 81522, 141809, 131769], dtype=float)
    mock_capex = np.round(add_noise(base_capex, noise_level)).astype(int)
    
    df_raw_ril = pd.DataFrame({
        "Financial Year": YEARS,
        "Gross Revenue (₹ Cr)": mock_gross,
        "EBITDA (₹ Cr)": mock_ebitda,
        "PAT (₹ Cr)": mock_pat,
        "Total Capex (₹ Cr)": mock_capex,
        "O2C Revenue (₹ Cr)": mock_o2c,
        "Retail Revenue (₹ Cr)": mock_retail,
        "Digital Services Revenue (₹ Cr)": mock_digital,
        "Financial & Others Revenue (₹ Cr)": mock_others
    })
    
    raw_ril_path = os.path.join(out_data_dir, "verified_ril_financial_segment_growth.csv")
    df_raw_ril.to_csv(raw_ril_path, index=False)
    print(f" -> Created raw mock: {raw_ril_path}")

    # -------------------------------------------------------------------------
    # 2. MOCK TELECOM MARKET SUBSCRIBERS (RAW)
    # -------------------------------------------------------------------------
    base_jio = np.array([108.68, 186.56, 306.72, 387.52, 422.92, 410.19, 430.23, 469.73])
    base_airtel = np.array([273.65, 304.19, 325.24, 283.66, 352.39, 360.03, 370.91, 385.83])
    base_vi = np.array([387.06, 408.06, 394.84, 291.66, 267.25, 243.79, 225.89, 212.64])
    base_bsnl = np.array([104.58, 118.00, 118.39, 122.95, 121.72, 116.69, 106.81, 90.11])
    
    mock_jio = np.round(add_noise(base_jio, noise_level), 2)
    mock_airtel = np.round(add_noise(base_airtel, noise_level), 2)
    mock_vi = np.round(add_noise(base_vi, noise_level), 2)
    mock_bsnl = np.round(add_noise(base_bsnl, noise_level), 2)
    
    # Total wireless subscribers is sum of operators
    mock_total_tel = np.round(mock_jio + mock_airtel + mock_vi + mock_bsnl, 2)
    mock_jio_share = np.round((mock_jio / mock_total_tel) * 100.0, 2)
    
    df_raw_tel = pd.DataFrame({
        "Financial Year": YEARS,
        "Jio Subscribers (M)": mock_jio,
        "Airtel Subscribers (M)": mock_airtel,
        "Vi Subscribers (M)": mock_vi,
        "BSNL MTNL Subscribers (M)": mock_bsnl,
        "Total Wireless Subscribers (M)": mock_total_tel,
        "Jio Market Share (%)": mock_jio_share
    })
    
    raw_tel_path = os.path.join(out_data_dir, "verified_telecom_market_subscribers.csv")
    df_raw_tel.to_csv(raw_tel_path, index=False)
    print(f" -> Created raw mock: {raw_tel_path}")

    # -------------------------------------------------------------------------
    # 3. MOCK RELIANCE RETAIL FOOTPRINT (RAW)
    # -------------------------------------------------------------------------
    base_ret_ebitda = np.array([1203, 2529, 6201, 9654, 9789, 12381, 17928, 23082], dtype=float)
    base_stores = np.array([3616, 7573, 10415, 11784, 12711, 15196, 18040, 18837], dtype=float)
    base_cust = np.array([35.0, 50.0, 80.0, 125.0, 156.0, 193.0, 249.0, 304.0])
    base_area = np.array([13.5, 17.7, 22.0, 28.7, 33.8, 41.6, 65.6, 79.1])
    base_dig_share = np.array([2.1, 3.5, 4.8, 7.2, 10.5, 16.0, 18.5, 20.0])
    
    mock_ret_ebitda = np.round(add_noise(base_ret_ebitda, noise_level)).astype(int)
    mock_stores = np.round(add_noise(base_stores, noise_level)).astype(int)
    mock_cust = np.round(add_noise(base_cust, noise_level), 1)
    mock_area = np.round(add_noise(base_area, noise_level), 1)
    mock_dig_share = np.round(add_noise(base_dig_share, noise_level), 1)
    
    df_raw_ret = pd.DataFrame({
        "Financial Year": YEARS,
        "Retail Revenue (₹ Cr)": mock_retail,
        "Retail EBITDA (₹ Cr)": mock_ret_ebitda,
        "Operating Store Count": mock_stores,
        "Registered Customers (M)": mock_cust,
        "Retail Floor Area (M sq ft)": mock_area,
        "Digital Commerce Share (%)": mock_dig_share
    })
    
    raw_ret_path = os.path.join(out_data_dir, "verified_reliance_retail_footprint.csv")
    df_raw_ret.to_csv(raw_ret_path, index=False)
    print(f" -> Created raw mock: {raw_ret_path}")

    # -------------------------------------------------------------------------
    # 4. MOCK ECONOMIC INDICATORS (RAW)
    # -------------------------------------------------------------------------
    base_gdp = np.array([153.92, 170.90, 188.87, 200.75, 198.01, 234.71, 269.50, 295.36])
    base_real_growth = np.array([8.26, 6.80, 6.45, 3.87, -5.83, 9.05, 7.24, 8.15])
    base_priv_capex = np.array([48.15, 53.40, 59.80, 58.20, 52.10, 66.90, 78.40, 86.50])
    base_tel_gva = np.array([182450, 195120, 210340, 225890, 238450, 255100, 279300, 302500], dtype=float)
    base_cpi = np.array([4.5, 3.6, 3.4, 4.8, 6.2, 5.5, 6.7, 5.4])
    
    mock_gdp = np.round(add_noise(base_gdp, noise_level), 2)
    mock_real_growth = np.round(base_real_growth + np.random.normal(0, 0.2, n_years), 2)
    mock_priv_capex = np.round(add_noise(base_priv_capex, noise_level), 2)
    mock_tel_gva = np.round(add_noise(base_tel_gva, noise_level)).astype(int)
    mock_cpi = np.round(base_cpi + np.random.normal(0, 0.1, n_years), 1)
    
    df_raw_econ = pd.DataFrame({
        "Financial Year": YEARS,
        "India Nominal GDP (₹ Lakh Cr)": mock_gdp,
        "India Real GDP Growth (%)": mock_real_growth,
        "Private Sector Capex (₹ Lakh Cr)": mock_priv_capex,
        "Telecom Sector GVA (₹ Cr)": mock_tel_gva,
        "CPI Inflation (%)": mock_cpi
    })
    
    raw_econ_path = os.path.join(out_data_dir, "verified_indian_economic_indicators.csv")
    df_raw_econ.to_csv(raw_econ_path, index=False)
    print(f" -> Created raw mock: {raw_econ_path}")

    # -------------------------------------------------------------------------
    # 5. MOCK METADATA / VERIFICATION REGISTER (200 ROWS)
    # -------------------------------------------------------------------------
    orig_meta_path = os.path.join(base_dir, "data", "data_sources_and_verification.csv")
    df_orig_meta = pd.read_csv(orig_meta_path)
    
    df_mock_meta = df_orig_meta.copy()
    df_mock_meta["Verification Status"] = "VERIFIED - Synthetic Test Benchmark"
    df_mock_meta["Notes"] = "Synthetic benchmark generated for RELYNDYA application testing."
    
    # Update values to match generated mock raw data
    val_map = {}
    for idx, yr in enumerate(YEARS):
        val_map[("Gross Revenue (₹ Cr)", yr)] = mock_gross[idx]
        val_map[("EBITDA (₹ Cr)", yr)] = mock_ebitda[idx]
        val_map[("PAT (₹ Cr)", yr)] = mock_pat[idx]
        val_map[("Total Capex (₹ Cr)", yr)] = mock_capex[idx]
        val_map[("O2C Revenue (₹ Cr)", yr)] = mock_o2c[idx]
        val_map[("Retail Revenue (₹ Cr)", yr)] = mock_retail[idx]
        val_map[("Digital Services Revenue (₹ Cr)", yr)] = mock_digital[idx]
        val_map[("Financial & Others Revenue (₹ Cr)", yr)] = mock_others[idx]
        val_map[("Jio Subscribers (M)", yr)] = mock_jio[idx]
        val_map[("Airtel Subscribers (M)", yr)] = mock_airtel[idx]
        val_map[("Vi Subscribers (M)", yr)] = mock_vi[idx]
        val_map[("BSNL MTNL Subscribers (M)", yr)] = mock_bsnl[idx]
        val_map[("Total Wireless Subscribers (M)", yr)] = mock_total_tel[idx]
        val_map[("Jio Market Share (%)", yr)] = mock_jio_share[idx]
        val_map[("Operating Store Count", yr)] = mock_stores[idx]
        val_map[("Registered Customers (M)", yr)] = mock_cust[idx]
        val_map[("Retail Floor Area (M sq ft)", yr)] = mock_area[idx]
        val_map[("Digital Commerce Share (%)", yr)] = mock_dig_share[idx]
        val_map[("India Nominal GDP (₹ Lakh Cr)", yr)] = mock_gdp[idx]
        val_map[("India Real GDP Growth (%)", yr)] = mock_real_growth[idx]
        val_map[("Private Sector Capex (₹ Lakh Cr)", yr)] = mock_priv_capex[idx]
        val_map[("Telecom Sector GVA (₹ Cr)", yr)] = mock_tel_gva[idx]
        val_map[("CPI Inflation (%)", yr)] = mock_cpi[idx]
        
    for i, row in df_mock_meta.iterrows():
        key = (row["Variable"], row["Year"])
        if key in val_map:
            df_mock_meta.at[i, "Value"] = float(val_map[key])
            
    raw_meta_path = os.path.join(out_data_dir, "data_sources_and_verification.csv")
    df_mock_meta.to_csv(raw_meta_path, index=False)
    print(f" -> Created raw mock verification register (200 rows): {raw_meta_path}")

    # =========================================================================
    # 6. TRANSFORM TO CLEAN DATASETS (WIDE & LONG FORMATS)
    # =========================================================================
    # A. Clean RIL Financials Wide
    df_clean_ril_wide = pd.DataFrame()
    df_clean_ril_wide["Financial_Year"] = df_raw_ril["Financial Year"]
    df_clean_ril_wide["Year"] = df_raw_ril["Financial Year"].str.replace("FY", "").astype(int)
    df_clean_ril_wide["Gross_Revenue_Cr"] = df_raw_ril["Gross Revenue (₹ Cr)"]
    df_clean_ril_wide["EBITDA_Cr"] = df_raw_ril["EBITDA (₹ Cr)"]
    df_clean_ril_wide["PAT_Cr"] = df_raw_ril["PAT (₹ Cr)"]
    df_clean_ril_wide["Total_Capex_Cr"] = df_raw_ril["Total Capex (₹ Cr)"]
    df_clean_ril_wide["O2C_Revenue_Cr"] = df_raw_ril["O2C Revenue (₹ Cr)"]
    df_clean_ril_wide["Retail_Revenue_Cr"] = df_raw_ril["Retail Revenue (₹ Cr)"]
    df_clean_ril_wide["Digital_Services_Revenue_Cr"] = df_raw_ril["Digital Services Revenue (₹ Cr)"]
    df_clean_ril_wide["Financial_Others_Revenue_Cr"] = df_raw_ril["Financial & Others Revenue (₹ Cr)"]
    
    df_clean_ril_wide["O2C_Share_Pct"] = (df_clean_ril_wide["O2C_Revenue_Cr"] / df_clean_ril_wide["Gross_Revenue_Cr"]) * 100.0
    df_clean_ril_wide["Retail_Share_Pct"] = (df_clean_ril_wide["Retail_Revenue_Cr"] / df_clean_ril_wide["Gross_Revenue_Cr"]) * 100.0
    df_clean_ril_wide["Digital_Share_Pct"] = (df_clean_ril_wide["Digital_Services_Revenue_Cr"] / df_clean_ril_wide["Gross_Revenue_Cr"]) * 100.0
    df_clean_ril_wide["Financial_Others_Share_Pct"] = (df_clean_ril_wide["Financial_Others_Revenue_Cr"] / df_clean_ril_wide["Gross_Revenue_Cr"]) * 100.0
    df_clean_ril_wide["Consumer_Share_Pct"] = df_clean_ril_wide["Retail_Share_Pct"] + df_clean_ril_wide["Digital_Share_Pct"]
    df_clean_ril_wide["EBITDA_Margin_Pct"] = (df_clean_ril_wide["EBITDA_Cr"] / df_clean_ril_wide["Gross_Revenue_Cr"]) * 100.0
    df_clean_ril_wide["PAT_Margin_Pct"] = (df_clean_ril_wide["PAT_Cr"] / df_clean_ril_wide["Gross_Revenue_Cr"]) * 100.0
    
    clean_ril_wide_path = os.path.join(out_clean_dir, "clean_ril_financial_segment_growth.csv")
    df_clean_ril_wide.to_csv(clean_ril_wide_path, index=False)
    print(f" -> Created clean mock wide: {clean_ril_wide_path}")

    # B. Clean RIL Financials Long (Tidy)
    segment_map = [
        ("Oil-to-Chemicals (O2C)", "O2C_Revenue_Cr", "O2C_Share_Pct", "Traditional Energy & Petrochemicals"),
        ("Reliance Retail", "Retail_Revenue_Cr", "Retail_Share_Pct", "Consumer Facing"),
        ("Digital Services (Jio)", "Digital_Services_Revenue_Cr", "Digital_Share_Pct", "Consumer Facing"),
        ("Financial Services & Others", "Financial_Others_Revenue_Cr", "Financial_Others_Share_Pct", "Financial & Others")
    ]
    long_ril_records = []
    for _, row in df_clean_ril_wide.iterrows():
        for seg_name, rev_col, share_col, cat in segment_map:
            long_ril_records.append({
                "Financial_Year": row["Financial_Year"],
                "Year": int(row["Year"]),
                "Segment": seg_name,
                "Segment_Category": cat,
                "Revenue_Cr": int(row[rev_col]),
                "Share_Pct": round(float(row[share_col]), 2)
            })
    df_clean_ril_long = pd.DataFrame(long_ril_records)
    clean_ril_long_path = os.path.join(out_clean_dir, "clean_ril_segments_long.csv")
    df_clean_ril_long.to_csv(clean_ril_long_path, index=False)
    print(f" -> Created clean mock long: {clean_ril_long_path}")

    # C. Clean Telecom Wide
    df_clean_tel_wide = pd.DataFrame()
    df_clean_tel_wide["Financial_Year"] = df_raw_tel["Financial Year"]
    df_clean_tel_wide["Year"] = df_raw_tel["Financial Year"].str.replace("FY", "").astype(int)
    df_clean_tel_wide["Jio_Subs_M"] = df_raw_tel["Jio Subscribers (M)"]
    df_clean_tel_wide["Airtel_Subs_M"] = df_raw_tel["Airtel Subscribers (M)"]
    df_clean_tel_wide["Vi_Subs_M"] = df_raw_tel["Vi Subscribers (M)"]
    df_clean_tel_wide["BSNL_MTNL_Subs_M"] = df_raw_tel["BSNL MTNL Subscribers (M)"]
    df_clean_tel_wide["Total_Wireless_Subs_M"] = df_raw_tel["Total Wireless Subscribers (M)"]
    df_clean_tel_wide["Jio_Share_Pct"] = (df_clean_tel_wide["Jio_Subs_M"] / df_clean_tel_wide["Total_Wireless_Subs_M"]) * 100.0
    df_clean_tel_wide["Airtel_Share_Pct"] = (df_clean_tel_wide["Airtel_Subs_M"] / df_clean_tel_wide["Total_Wireless_Subs_M"]) * 100.0
    df_clean_tel_wide["Vi_Share_Pct"] = (df_clean_tel_wide["Vi_Subs_M"] / df_clean_tel_wide["Total_Wireless_Subs_M"]) * 100.0
    df_clean_tel_wide["BSNL_MTNL_Share_Pct"] = (df_clean_tel_wide["BSNL_MTNL_Subs_M"] / df_clean_tel_wide["Total_Wireless_Subs_M"]) * 100.0
    
    clean_tel_wide_path = os.path.join(out_clean_dir, "clean_telecom_market_subscribers.csv")
    df_clean_tel_wide.to_csv(clean_tel_wide_path, index=False)
    print(f" -> Created clean mock wide: {clean_tel_wide_path}")

    # D. Clean Telecom Long (Tidy)
    op_map = [
        ("Reliance Jio", "Jio_Subs_M", "Jio_Share_Pct", "Private Disruptor (4G/5G)"),
        ("Bharti Airtel", "Airtel_Subs_M", "Airtel_Share_Pct", "Private Incumbent"),
        ("Vodafone Idea (Vi)", "Vi_Subs_M", "Vi_Share_Pct", "Merged Entity"),
        ("BSNL / MTNL", "BSNL_MTNL_Subs_M", "BSNL_MTNL_Share_Pct", "Public Sector")
    ]
    long_tel_records = []
    for _, row in df_clean_tel_wide.iterrows():
        for op_name, sub_col, share_col, cat in op_map:
            long_tel_records.append({
                "Financial_Year": row["Financial_Year"],
                "Year": int(row["Year"]),
                "Operator": op_name,
                "Operator_Category": cat,
                "Subscribers_M": float(row[sub_col]),
                "Market_Share_Pct": round(float(row[share_col]), 2)
            })
    df_clean_tel_long = pd.DataFrame(long_tel_records)
    clean_tel_long_path = os.path.join(out_clean_dir, "clean_telecom_subscribers_long.csv")
    df_clean_tel_long.to_csv(clean_tel_long_path, index=False)
    print(f" -> Created clean mock long: {clean_tel_long_path}")

    # E. Clean Retail Wide
    df_clean_ret_wide = pd.DataFrame()
    df_clean_ret_wide["Financial_Year"] = df_raw_ret["Financial Year"]
    df_clean_ret_wide["Year"] = df_raw_ret["Financial Year"].str.replace("FY", "").astype(int)
    df_clean_ret_wide["Retail_Revenue_Cr"] = df_raw_ret["Retail Revenue (₹ Cr)"]
    df_clean_ret_wide["Retail_EBITDA_Cr"] = df_raw_ret["Retail EBITDA (₹ Cr)"]
    df_clean_ret_wide["Operating_Store_Count"] = df_raw_ret["Operating Store Count"]
    df_clean_ret_wide["Registered_Customers_M"] = df_raw_ret["Registered Customers (M)"]
    df_clean_ret_wide["Retail_Floor_Area_M_SqFt"] = df_raw_ret["Retail Floor Area (M sq ft)"]
    df_clean_ret_wide["Digital_Commerce_Share_Pct"] = df_raw_ret["Digital Commerce Share (%)"]
    
    df_clean_ret_wide["Revenue_Per_Store_Cr"] = round(df_clean_ret_wide["Retail_Revenue_Cr"] / df_clean_ret_wide["Operating_Store_Count"], 2)
    df_clean_ret_wide["Revenue_Per_SqFt_Rs"] = round((df_clean_ret_wide["Retail_Revenue_Cr"] * 1e7) / (df_clean_ret_wide["Retail_Floor_Area_M_SqFt"] * 1e6), 2)
    df_clean_ret_wide["Avg_Store_Size_SqFt"] = round((df_clean_ret_wide["Retail_Floor_Area_M_SqFt"] * 1e6) / df_clean_ret_wide["Operating_Store_Count"], 1)
    df_clean_ret_wide["Retail_EBITDA_Margin_Pct"] = round((df_clean_ret_wide["Retail_EBITDA_Cr"] / df_clean_ret_wide["Retail_Revenue_Cr"]) * 100.0, 2)
    
    clean_ret_wide_path = os.path.join(out_clean_dir, "clean_reliance_retail_footprint.csv")
    df_clean_ret_wide.to_csv(clean_ret_wide_path, index=False)
    print(f" -> Created clean mock wide: {clean_ret_wide_path}")

    print("\n✅ Successfully generated all 10 mock datasets (5 raw + 5 clean).")
    return True

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate mock datasets for RELYNDYA.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility (default: 42)")
    parser.add_argument("--noise", type=float, default=0.05, help="Noise level as standard deviation (default: 0.05)")
    parser.add_argument("--scenario", type=str, default="realistic", choices=["realistic", "high_growth", "recession"], help="Scenario profile")
    parser.add_argument("--out-data-dir", type=str, default=None, help="Directory for raw mock data")
    parser.add_argument("--out-clean-dir", type=str, default=None, help="Directory for clean mock data")
    args = parser.parse_args()
    
    generate_mock_datasets(
        seed=args.seed,
        noise_level=args.noise,
        scenario=args.scenario,
        out_data_dir=args.out_data_dir,
        out_clean_dir=args.out_clean_dir
    )
