"""
Sample PPNR (Pre-Provision Net Revenue) Model for Bank Loans
This simulates a realistic loan portfolio stress testing model
"""
import pandas as pd
import numpy as np
from datetime import datetime


def run_ppnr_model():
    """Run the complete PPNR model with multiple calculation steps"""

    # Step 1: Load loan portfolio data
    print("Step 1: Loading loan portfolio data...")
    loan_portfolio = pd.DataFrame({
        'loan_id': [f'L{i:05d}' for i in range(1, 101)],
        'customer_id': [f'C{i:04d}' for i in np.random.randint(1, 50, 100)],
        'loan_amount': np.random.uniform(10000, 500000, 100),
        'interest_rate': np.random.uniform(0.03, 0.08, 100),
        'term_months': np.random.choice([12, 24, 36, 48, 60], 100),
        'risk_rating': np.random.choice(['AAA', 'AA', 'A', 'BBB', 'BB', 'B'], 100),
        'origination_date': pd.date_range('2023-01-01', periods=100, freq='3D')
    })

    # Step 2: Load economic scenarios
    print("Step 2: Loading economic scenarios...")
    scenarios = pd.DataFrame({
        'scenario': ['baseline', 'adverse', 'severely_adverse'],
        'gdp_growth': [0.025, -0.01, -0.04],
        'unemployment_rate': [0.04, 0.07, 0.10],
        'market_volatility': [0.15, 0.25, 0.40]
    })

    # Step 3: Load risk rating parameters
    print("Step 3: Loading risk parameters...")
    risk_params = pd.DataFrame({
        'risk_rating': ['AAA', 'AA', 'A', 'BBB', 'BB', 'B'],
        'base_pd': [0.0001, 0.0005, 0.001, 0.005, 0.02, 0.05],
        'lgd': [0.10, 0.15, 0.25, 0.35, 0.45, 0.55]
    })

    # Step 4: Merge loan portfolio with risk parameters
    print("Step 4: Merging loan data with risk parameters...")
    loans_with_risk = loan_portfolio.merge(risk_params, on='risk_rating', how='left')

    # Step 5: Calculate monthly interest income per loan
    print("Step 5: Calculating monthly interest income...")
    loans_with_risk['monthly_rate'] = loans_with_risk['interest_rate'] / 12
    loans_with_risk['monthly_interest_income'] = loans_with_risk.apply(
        lambda row: row['loan_amount'] * row['monthly_rate'], axis=1
    )

    # Step 6: Calculate total exposure by customer
    print("Step 6: Aggregating exposure by customer...")
    customer_exposure = loans_with_risk.groupby('customer_id').agg({
        'loan_amount': 'sum',
        'monthly_interest_income': 'sum',
        'loan_id': 'count'
    }).rename(columns={'loan_id': 'num_loans'}).reset_index()

    # Step 7: Calculate scenario-based stress factors
    print("Step 7: Applying scenario-based stress factors...")
    results = []

    for _, scenario in scenarios.iterrows():
        scenario_name = scenario['scenario']

        # Create a copy for this scenario
        scenario_data = loans_with_risk.copy()
        scenario_data['scenario'] = scenario_name

        # Step 7a: Adjust PD based on economic conditions
        stress_multiplier = 1 + (scenario['unemployment_rate'] * 10) + (scenario['market_volatility'] * 5)
        scenario_data['stressed_pd'] = scenario_data['base_pd'] * stress_multiplier

        # Step 7b: Calculate expected loss
        scenario_data['expected_loss'] = (
            scenario_data['loan_amount'] *
            scenario_data['stressed_pd'] *
            scenario_data['lgd']
        )

        # Step 7c: Adjust interest income based on GDP
        gdp_factor = 1 + scenario['gdp_growth']
        scenario_data['adjusted_interest_income'] = (
            scenario_data['monthly_interest_income'] * gdp_factor * scenario_data['term_months']
        )

        results.append(scenario_data)

    # Step 8: Combine all scenarios
    print("Step 8: Combining all scenarios...")
    all_scenarios = pd.concat(results, ignore_index=True)

    # Step 9: Calculate fees and other income using numpy operations
    print("Step 9: Calculating fees and other income...")
    all_scenarios['origination_fee'] = np.where(
        all_scenarios['loan_amount'] > 100000,
        all_scenarios['loan_amount'] * 0.01,
        all_scenarios['loan_amount'] * 0.005
    )

    all_scenarios['servicing_fee'] = all_scenarios['loan_amount'] * 0.001 * all_scenarios['term_months']

    # Step 10: Calculate final PPNR metrics by scenario and risk rating
    print("Step 10: Calculating final PPNR metrics...")
    ppnr_summary = all_scenarios.groupby(['scenario', 'risk_rating']).agg({
        'adjusted_interest_income': 'sum',
        'origination_fee': 'sum',
        'servicing_fee': 'sum',
        'expected_loss': 'sum',
        'loan_amount': 'sum',
        'loan_id': 'count'
    }).reset_index()

    ppnr_summary.rename(columns={'loan_id': 'num_loans'}, inplace=True)

    # Calculate net revenue
    ppnr_summary['total_revenue'] = (
        ppnr_summary['adjusted_interest_income'] +
        ppnr_summary['origination_fee'] +
        ppnr_summary['servicing_fee']
    )

    ppnr_summary['net_revenue'] = ppnr_summary['total_revenue'] - ppnr_summary['expected_loss']

    # Step 11: Calculate key ratios
    print("Step 11: Calculating key performance ratios...")
    ppnr_summary['loss_rate'] = ppnr_summary['expected_loss'] / ppnr_summary['loan_amount']
    ppnr_summary['revenue_per_loan'] = ppnr_summary['total_revenue'] / ppnr_summary['num_loans']
    ppnr_summary['net_margin'] = ppnr_summary['net_revenue'] / ppnr_summary['total_revenue']

    # Final output
    print("\n" + "="*80)
    print("PPNR MODEL RESULTS")
    print("="*80)
    print(ppnr_summary.to_string())
    print("\n")

    # Summary by scenario
    scenario_summary = ppnr_summary.groupby('scenario').agg({
        'total_revenue': 'sum',
        'expected_loss': 'sum',
        'net_revenue': 'sum',
        'num_loans': 'sum'
    }).reset_index()

    print("="*80)
    print("SCENARIO SUMMARY")
    print("="*80)
    print(scenario_summary.to_string())

    return ppnr_summary, scenario_summary


if __name__ == "__main__":
    final_results, scenario_results = run_ppnr_model()
