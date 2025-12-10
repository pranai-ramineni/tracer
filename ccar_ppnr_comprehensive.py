"""
Comprehensive CCAR PPNR Model with Quarterly Projections
Shows step-by-step dataframe transformations with full traceability
"""
import pandas as pd
import numpy as np
from tracer import TracedDataFrame, start_tracing, stop_tracing, save_trace

def run_ccar_ppnr_model():
    """
    Complete CCAR PPNR model with:
    - 3 input dataframes (loan portfolio, economic scenarios, risk parameters)
    - Multiple calculation steps
    - Quarterly revenue projections
    - Full calculation traceability
    """

    print("="*80)
    print("CCAR PPNR MODEL - QUARTERLY REVENUE PROJECTIONS")
    print("="*80)

    # =========================================================================
    # INPUT 1: Loan Portfolio
    # =========================================================================
    print("\n[INPUT 1] Loading Loan Portfolio...")
    loan_portfolio = TracedDataFrame(pd.DataFrame({
        'loan_id': ['L001', 'L002', 'L003', 'L004', 'L005'],
        'loan_amount': [500000, 750000, 1000000, 250000, 600000],
        'interest_rate': [0.05, 0.06, 0.055, 0.07, 0.065],
        'risk_rating': ['AA', 'A', 'BBB', 'BB', 'A'],
        'origination_quarter': ['Q1', 'Q1', 'Q2', 'Q2', 'Q3']
    }), name="loan_portfolio")
    print(loan_portfolio)

    # =========================================================================
    # INPUT 2: Economic Scenarios (Baseline, Adverse, Severely Adverse)
    # =========================================================================
    print("\n[INPUT 2] Loading Economic Scenarios...")
    scenarios = TracedDataFrame(pd.DataFrame({
        'scenario': ['Baseline', 'Adverse', 'Severely_Adverse'],
        'gdp_growth_q1': [0.025, -0.01, -0.04],
        'gdp_growth_q2': [0.028, -0.015, -0.05],
        'gdp_growth_q3': [0.030, -0.02, -0.06],
        'gdp_growth_q4': [0.032, -0.025, -0.07],
        'unemployment_rate': [0.04, 0.08, 0.12]
    }), name="economic_scenarios")
    print(scenarios)

    # =========================================================================
    # INPUT 3: Risk Parameters by Rating
    # =========================================================================
    print("\n[INPUT 3] Loading Risk Parameters...")
    risk_params = TracedDataFrame(pd.DataFrame({
        'risk_rating': ['AA', 'A', 'BBB', 'BB'],
        'base_pd': [0.001, 0.003, 0.01, 0.03],  # Probability of Default
        'lgd': [0.20, 0.30, 0.40, 0.50]  # Loss Given Default
    }), name="risk_parameters")
    print(risk_params)

    # =========================================================================
    # STEP 1: Merge Loans with Risk Parameters
    # =========================================================================
    print("\n[STEP 1] Merging loans with risk parameters...")
    loans_with_risk = loan_portfolio.merge(risk_params, on='risk_rating', how='left')
    print(loans_with_risk)

    # =========================================================================
    # STEP 2: Calculate Annual Interest Income per Loan
    # =========================================================================
    print("\n[STEP 2] Calculating annual interest income...")
    loans_with_risk['annual_interest_income'] = loans_with_risk['loan_amount'] * loans_with_risk['interest_rate']
    print(loans_with_risk[['loan_id', 'loan_amount', 'interest_rate', 'annual_interest_income']])

    # =========================================================================
    # STEP 3: Cross Join with Scenarios to Create All Combinations
    # =========================================================================
    print("\n[STEP 3] Creating loan-scenario combinations...")
    # Add dummy column for cross join
    loans_with_risk['_merge_key'] = 1
    scenarios['_merge_key'] = 1

    loan_scenarios = loans_with_risk.merge(scenarios, on='_merge_key', how='outer')
    loan_scenarios = loan_scenarios.drop('_merge_key', axis=1)
    print(f"Created {len(loan_scenarios)} loan-scenario combinations")
    print(loan_scenarios.head(10))

    # =========================================================================
    # STEP 4: Calculate Quarterly Interest Income (with GDP adjustments)
    # =========================================================================
    print("\n[STEP 4] Calculating quarterly interest income with GDP adjustments...")

    # Q1 Interest = Annual Interest / 4 * (1 + GDP_Growth_Q1)
    loan_scenarios['interest_income_q1'] = (loan_scenarios['annual_interest_income'] / 4) * (1 + loan_scenarios['gdp_growth_q1'])
    loan_scenarios['interest_income_q2'] = (loan_scenarios['annual_interest_income'] / 4) * (1 + loan_scenarios['gdp_growth_q2'])
    loan_scenarios['interest_income_q3'] = (loan_scenarios['annual_interest_income'] / 4) * (1 + loan_scenarios['gdp_growth_q3'])
    loan_scenarios['interest_income_q4'] = (loan_scenarios['annual_interest_income'] / 4) * (1 + loan_scenarios['gdp_growth_q4'])

    print(loan_scenarios[['loan_id', 'scenario', 'interest_income_q1', 'interest_income_q2', 'interest_income_q3', 'interest_income_q4']].head(10))

    # =========================================================================
    # STEP 5: Calculate Total Annual Interest Income
    # =========================================================================
    print("\n[STEP 5] Calculating total annual interest income...")
    loan_scenarios['total_interest_income'] = (
        loan_scenarios['interest_income_q1'] +
        loan_scenarios['interest_income_q2'] +
        loan_scenarios['interest_income_q3'] +
        loan_scenarios['interest_income_q4']
    )
    print(loan_scenarios[['loan_id', 'scenario', 'total_interest_income']].head(10))

    # =========================================================================
    # STEP 6: Calculate Fee Income (0.5% of loan amount)
    # =========================================================================
    print("\n[STEP 6] Calculating fee income...")
    loan_scenarios['fee_income'] = loan_scenarios['loan_amount'] * 0.005
    print(loan_scenarios[['loan_id', 'scenario', 'fee_income']].head(10))

    # =========================================================================
    # STEP 7: Calculate Total Revenue
    # =========================================================================
    print("\n[STEP 7] Calculating total revenue...")
    loan_scenarios['total_revenue'] = loan_scenarios['total_interest_income'] + loan_scenarios['fee_income']
    print(loan_scenarios[['loan_id', 'scenario', 'total_revenue']].head(10))

    # =========================================================================
    # STEP 8: Calculate Stressed PD (Probability of Default)
    # =========================================================================
    print("\n[STEP 8] Calculating stressed probability of default...")
    # Stressed PD = Base PD * (1 + Unemployment Rate * 20)
    loan_scenarios['stressed_pd'] = loan_scenarios['base_pd'] * (1 + loan_scenarios['unemployment_rate'] * 20)
    print(loan_scenarios[['loan_id', 'scenario', 'base_pd', 'unemployment_rate', 'stressed_pd']].head(10))

    # =========================================================================
    # STEP 9: Calculate Expected Loss
    # =========================================================================
    print("\n[STEP 9] Calculating expected loss...")
    # Expected Loss = Loan Amount * Stressed PD * LGD
    loan_scenarios['expected_loss'] = loan_scenarios['loan_amount'] * loan_scenarios['stressed_pd'] * loan_scenarios['lgd']
    print(loan_scenarios[['loan_id', 'scenario', 'expected_loss']].head(10))

    # =========================================================================
    # STEP 10: Calculate Net Revenue (PPNR)
    # =========================================================================
    print("\n[STEP 10] Calculating net revenue (PPNR)...")
    loan_scenarios['net_revenue'] = loan_scenarios['total_revenue'] - loan_scenarios['expected_loss']
    print(loan_scenarios[['loan_id', 'scenario', 'total_revenue', 'expected_loss', 'net_revenue']].head(10))

    # =========================================================================
    # STEP 11: Aggregate by Scenario and Quarter
    # =========================================================================
    print("\n[STEP 11] Aggregating results by scenario...")
    scenario_summary = loan_scenarios.groupby('scenario').agg({
        'interest_income_q1': 'sum',
        'interest_income_q2': 'sum',
        'interest_income_q3': 'sum',
        'interest_income_q4': 'sum',
        'total_interest_income': 'sum',
        'fee_income': 'sum',
        'total_revenue': 'sum',
        'expected_loss': 'sum',
        'net_revenue': 'sum'
    }).reset_index()

    # Make it a TracedDataFrame to track aggregation
    scenario_summary = TracedDataFrame(scenario_summary, name="scenario_summary")

    print(scenario_summary)

    # =========================================================================
    # STEP 12: Calculate Key Performance Metrics
    # =========================================================================
    print("\n[STEP 12] Calculating key performance metrics...")
    scenario_summary['loss_rate'] = scenario_summary['expected_loss'] / scenario_summary['total_revenue']
    scenario_summary['net_margin'] = scenario_summary['net_revenue'] / scenario_summary['total_revenue']

    print(scenario_summary)

    print("\n" + "="*80)
    print("PPNR MODEL COMPLETE")
    print("="*80)

    return loan_scenarios, scenario_summary


if __name__ == "__main__":
    # Start tracing
    start_tracing()

    # Run the model
    loan_level_results, summary_results = run_ccar_ppnr_model()

    # Stop tracing and save
    stop_tracing()
    save_trace('ccar_trace.pkl')

    print("\n✓ Trace saved to 'ccar_trace.pkl'")
    print("✓ Run: streamlit run ccar_visualizer.py")
