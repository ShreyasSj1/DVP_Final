#!/usr/bin/env python3
"""
RELYNDYA — Automated Verification Suite for Mock Dataset
Course: BISL504 Data Visualization Lab

Executes full end-to-end testing of the RELYNDYA application and its
components using the generated mock datasets in mock_data/.
"""

import os
import sys
import json
import pandas as pd
import numpy as np

# Set workspace root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# Set mock mode environment variable
os.environ["RELYNDYA_USE_MOCK"] = "1"

from components.metrics import (
    calculate_cagr,
    render_overview_kpis,
    render_q1_section_kpis,
    render_q2_section_kpis,
    render_q3_section_kpis
)
from components.charts import (
    EXPECTED_YEARS,
    COLOR_MAP_RIL,
    COLOR_MAP_TEL,
    create_q1_revenue_trend,
    create_q1_grouped_bar,
    create_q1_composition_stacked,
    create_q1_revenue_heatmap,
    create_q2_subscribers_trend,
    create_q2_market_share_stacked,
    create_q2_market_share_heatmap,
    create_q3_revenue_vs_stores_dual,
    create_q3_customers_vs_area_dual
)

def run_mock_tests():
    print("=" * 75)
    print("RELYNDYA MOCK DATASET VERIFICATION SUITE")
    print("=" * 75)
    
    mock_data_dir = os.path.join(BASE_DIR, "mock_data", "data")
    mock_clean_dir = os.path.join(BASE_DIR, "mock_data", "clean_data")
    
    # -------------------------------------------------------------------------
    # TEST 1: Check existence, shapes, and zero nulls
    # -------------------------------------------------------------------------
    print("\n[TEST 1] Verifying mock dataset files, schemas, and completeness...")
    
    raw_expectations = {
        "verified_ril_financial_segment_growth.csv": (8, 9),
        "verified_telecom_market_subscribers.csv": (8, 7),
        "verified_reliance_retail_footprint.csv": (8, 7),
        "verified_indian_economic_indicators.csv": (8, 6),
        "data_sources_and_verification.csv": (200, 11)
    }
    
    clean_expectations = {
        "clean_ril_financial_segment_growth.csv": (8, 17),
        "clean_ril_segments_long.csv": (32, 6),
        "clean_telecom_market_subscribers.csv": (8, 11),
        "clean_telecom_subscribers_long.csv": (32, 6),
        "clean_reliance_retail_footprint.csv": (8, 12)
    }
    
    for f, shape in raw_expectations.items():
        path = os.path.join(mock_data_dir, f)
        assert os.path.exists(path), f"Missing mock raw file: {path}"
        df = pd.read_csv(path)
        assert df.shape == shape, f"Shape mismatch in {f}: expected {shape}, got {df.shape}"
        assert df.isna().sum().sum() == 0, f"Found nulls in mock raw file {f}"
        print(f" -> Raw mock verified: {f:42} {df.shape} (0 nulls)")
        
    for f, shape in clean_expectations.items():
        path = os.path.join(mock_clean_dir, f)
        assert os.path.exists(path), f"Missing mock clean file: {path}"
        df = pd.read_csv(path)
        assert df.shape == shape, f"Shape mismatch in {f}: expected {shape}, got {df.shape}"
        assert df.isna().sum().sum() == 0, f"Found nulls in mock clean file {f}"
        print(f" -> Clean mock verified: {f:40} {df.shape} (0 nulls)")
        
    print(" ✅ All 10 mock datasets exist, have exact expected shapes, and contain 0 nulls.")

    # -------------------------------------------------------------------------
    # TEST 2: Mathematical consistency of mock data
    # -------------------------------------------------------------------------
    print("\n[TEST 2] Verifying mathematical and relational invariants on mock data...")
    df_ril_wide = pd.read_csv(os.path.join(mock_clean_dir, "clean_ril_financial_segment_growth.csv"))
    df_ril_long = pd.read_csv(os.path.join(mock_clean_dir, "clean_ril_segments_long.csv"))
    df_tel_wide = pd.read_csv(os.path.join(mock_clean_dir, "clean_telecom_market_subscribers.csv"))
    df_tel_long = pd.read_csv(os.path.join(mock_clean_dir, "clean_telecom_subscribers_long.csv"))
    df_ret_wide = pd.read_csv(os.path.join(mock_clean_dir, "clean_reliance_retail_footprint.csv"))
    df_econ = pd.read_csv(os.path.join(mock_data_dir, "verified_indian_economic_indicators.csv"))
    
    # Check 1: RIL segment sum == Gross Revenue
    calc_gross = (
        df_ril_wide["O2C_Revenue_Cr"] +
        df_ril_wide["Retail_Revenue_Cr"] +
        df_ril_wide["Digital_Services_Revenue_Cr"] +
        df_ril_wide["Financial_Others_Revenue_Cr"]
    )
    diff_gross = np.abs(df_ril_wide["Gross_Revenue_Cr"] - calc_gross).max()
    assert diff_gross == 0, f"RIL Gross Revenue != sum of segments, max diff={diff_gross}"
    print(" -> RIL Segment revenues sum exactly to Gross Revenue across all years.")

    # Check 2: Telecom subscribers sum == Total Wireless Subscribers
    calc_tel = (
        df_tel_wide["Jio_Subs_M"] +
        df_tel_wide["Airtel_Subs_M"] +
        df_tel_wide["Vi_Subs_M"] +
        df_tel_wide["BSNL_MTNL_Subs_M"]
    )
    diff_tel = np.abs(df_tel_wide["Total_Wireless_Subs_M"] - calc_tel).max()
    assert diff_tel < 0.05, f"Telecom sum mismatch, max diff={diff_tel}"
    print(" -> Telecom operator subscribers sum to Total Wireless Subscribers across all years.")

    # Check 3: Retail productivity metrics
    calc_store_prod = df_ret_wide["Retail_Revenue_Cr"] / df_ret_wide["Operating_Store_Count"]
    diff_store_prod = np.abs(df_ret_wide["Revenue_Per_Store_Cr"] - calc_store_prod).max()
    assert diff_store_prod < 0.05, f"Retail store productivity mismatch, max diff={diff_store_prod}"
    print(" -> Retail store productivity correctly derived.")

    # Check 4: CAGRs compute with valid floats
    cagr_gross = calculate_cagr(df_ril_wide.loc[0, "Gross_Revenue_Cr"], df_ril_wide.loc[7, "Gross_Revenue_Cr"], 7)
    cagr_retail = calculate_cagr(df_ret_wide.loc[0, "Retail_Revenue_Cr"], df_ret_wide.loc[7, "Retail_Revenue_Cr"], 7)
    cagr_jio = calculate_cagr(df_tel_wide.loc[0, "Jio_Subs_M"], df_tel_wide.loc[7, "Jio_Subs_M"], 7)
    assert 5.0 <= cagr_gross <= 35.0, f"Unexpected mock RIL CAGR: {cagr_gross}"
    assert 15.0 <= cagr_retail <= 60.0, f"Unexpected mock Retail CAGR: {cagr_retail}"
    assert 10.0 <= cagr_jio <= 45.0, f"Unexpected mock Jio CAGR: {cagr_jio}"
    print(f" -> Mock CAGRs are healthy & realistic: RIL={cagr_gross:.2f}%, Retail={cagr_retail:.2f}%, Jio={cagr_jio:.2f}%")
    print(" ✅ All mathematical and relational invariants on mock data passed.")

    # -------------------------------------------------------------------------
    # TEST 3: Plotly Figures Rendering on Mock Data
    # -------------------------------------------------------------------------
    print("\n[TEST 3] Verifying Plotly visualizations with mock data...")
    segments = list(COLOR_MAP_RIL.keys())
    operators = list(COLOR_MAP_TEL.keys())
    years = EXPECTED_YEARS
    
    f1 = create_q1_revenue_trend(df_ril_long, segments, years)
    assert f1 is not None and len(f1.data) > 0, "create_q1_revenue_trend failed on mock data"
    print(" -> Mock Q1.1 Revenue Trend Chart: Valid & Plotted")

    f2 = create_q1_grouped_bar(df_ril_long, segments, years)
    assert f2 is not None and len(f2.data) > 0, "create_q1_grouped_bar failed on mock data"
    print(" -> Mock Q1.2 Grouped Bar Chart: Valid & Plotted")

    f3 = create_q1_composition_stacked(df_ril_long, segments, years)
    assert f3 is not None and len(f3.data) > 0, "create_q1_composition_stacked failed on mock data"
    print(" -> Mock Q1.3 100% Stacked Area Chart: Valid & Plotted")

    f1_heat = create_q1_revenue_heatmap(df_ril_long, segments, years)
    assert f1_heat is not None and len(f1_heat.data) > 0, "create_q1_revenue_heatmap failed on mock data"
    print(" -> Mock Q1.4 Segment Revenue Intensity Heatmap: Valid & Plotted")

    f4 = create_q2_subscribers_trend(df_tel_long, operators, years)
    assert f4 is not None and len(f4.data) > 0, "create_q2_subscribers_trend failed on mock data"
    print(" -> Mock Q2.1 Telecom Subscribers Multi-Line Chart: Valid & Plotted")

    f5 = create_q2_market_share_stacked(df_tel_long, operators, years)
    assert f5 is not None and len(f5.data) > 0, "create_q2_market_share_stacked failed on mock data"
    print(" -> Mock Q2.2 Operator Market Share 100% Area Chart: Valid & Plotted")

    f2_heat = create_q2_market_share_heatmap(df_tel_long, operators, years)
    assert f2_heat is not None and len(f2_heat.data) > 0, "create_q2_market_share_heatmap failed on mock data"
    print(" -> Mock Q2.3 Operator Market Share Concentration Heatmap: Valid & Plotted")

    f6 = create_q3_revenue_vs_stores_dual(df_ret_wide, years)
    assert f6 is not None and len(f6.data) > 0, "create_q3_revenue_vs_stores_dual failed on mock data"
    assert f6.layout.yaxis.rangemode == "tozero"
    print(" -> Mock Q3.1 Retail Revenue vs Store Count Dual-Axis: Valid & Plotted")

    f7 = create_q3_customers_vs_area_dual(df_ret_wide, years)
    assert f7 is not None and len(f7.data) > 0, "create_q3_customers_vs_area_dual failed on mock data"
    assert f7.layout.yaxis.rangemode == "tozero"
    print(" -> Mock Q3.2 Retail Customers vs Floor Area Dual-Axis: Valid & Plotted")
    print(" ✅ All 9 Plotly visualizations generate valid figures on mock data.")

    # -------------------------------------------------------------------------
    # TEST 4: Streamlit AppTest Headless Multi-Section Run with Mock Data
    # -------------------------------------------------------------------------
    print("\n[TEST 4] Running Streamlit AppTest with RELYNDYA_USE_MOCK=1...")
    from streamlit.testing.v1 import AppTest
    
    at = AppTest.from_file(os.path.join(BASE_DIR, "app.py"))
    at.run()
    
    # Verify mock warning banner is present in UI
    warnings = at.warning
    has_mock_banner = any("MOCK TEST DATA ACTIVE" in str(w.value) for w in warnings)
    assert has_mock_banner, "Mock warning banner was not rendered when RELYNDYA_USE_MOCK=1"
    print(" -> Confirmed: '🧪 MOCK TEST DATA ACTIVE' banner is prominently displayed.")
    
    # Verify Executive Overview
    assert at.session_state["timeline_range"] == ("FY2017", "FY2024")
    print(" -> Section 1 (Executive Overview): Rendered without errors on mock data.")
    
    # Navigate to Q1
    at.sidebar.radio[0].set_value("🔄 Business Diversification (Q1)").run()
    charts_q1 = at.get("plotly_chart")
    assert len(charts_q1) >= 3, f"Expected >= 3 charts in Q1, got {len(charts_q1)}"
    print(f" -> Section 2 (Business Diversification): Rendered {len(charts_q1)} Plotly charts on mock data.")
    
    # Navigate to Q2
    at.sidebar.radio[0].set_value("📶 Jio & Telecom Dynamics (Q2)").run()
    charts_q2 = at.get("plotly_chart")
    assert len(charts_q2) >= 2, f"Expected >= 2 charts in Q2, got {len(charts_q2)}"
    for c in charts_q2:
        spec = json.loads(c.proto.spec)
        for trace in spec.get("data", []):
            assert len(trace.get("x", [])) == 8, f"Trace {trace.get('name')} in Q2 does not have 8 points on mock data"
    print(f" -> Section 3 (Jio & Telecom Dynamics): Rendered {len(charts_q2)} Plotly charts with full 8-point traces on mock data.")
    
    # Navigate to Q3
    at.sidebar.radio[0].set_value("🛍️ Reliance Retail Reach (Q3)").run()
    charts_q3 = at.get("plotly_chart")
    assert len(charts_q3) >= 2, f"Expected >= 2 charts in Q3, got {len(charts_q3)}"
    print(f" -> Section 4 (Reliance Retail Reach): Rendered {len(charts_q3)} Plotly charts on mock data.")
    
    # Navigate to Data Sources & Methodology
    at.sidebar.radio[0].set_value("📚 Data Sources & Methodology").run()
    tables = at.get("dataframe")
    assert len(tables) >= 1, "Expected metadata summary table to render on mock data"
    print(" -> Section 5 (Data Sources & Methodology): Rendered metadata table on mock data.")

    # Test slider adjustment with mock data
    at.sidebar.select_slider[0].set_value(("FY2018", "FY2023")).run()
    assert at.session_state["timeline_range"] == ("FY2018", "FY2023")
    print(" -> Timeline Range slider interactively sliced mock data across FY2018–FY2023 without error.")

    # Test reset button
    at.sidebar.button[0].click().run()
    assert at.session_state["timeline_range"] == ("FY2017", "FY2024")
    print(" -> Reset button restored default timeline range on mock data.")
    
    print(" ✅ Streamlit AppTest headless multi-section verification passed on mock data.")
    
    print("\n" + "=" * 75)
    print("ALL MOCK DATASET VERIFICATION CHECKS PASSED (100% SUCCESS RATE)")
    print("=" * 75)
    return True

if __name__ == "__main__":
    success = run_mock_tests()
    if not success:
        sys.exit(1)
