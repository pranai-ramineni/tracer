# CCAR PPNR Model - Step-by-Step Calculation Visualization

This example demonstrates a **Comprehensive Capital Analysis and Review (CCAR) Pre-Provision Net Revenue (PPNR)** model with full calculation traceability.

## Overview

The model projects quarterly revenue under different economic scenarios (Baseline, Adverse, Severely Adverse) with complete step-by-step calculation tracking.

## Features

✅ **3 Input DataFrames:**
- Loan Portfolio (5 loans with varying amounts, rates, and risk ratings)
- Economic Scenarios (3 scenarios with quarterly GDP growth and unemployment rates)
- Risk Parameters (Probability of Default and Loss Given Default by risk rating)

✅ **12 Calculation Steps:**
1. Merge loans with risk parameters
2. Calculate annual interest income
3. Create loan-scenario combinations
4. Calculate quarterly interest income (GDP-adjusted)
5. Calculate total annual interest income
6. Calculate fee income
7. Calculate total revenue
8. Calculate stressed probability of default
9. Calculate expected loss
10. Calculate net revenue (PPNR)
11. Aggregate by scenario
12. Calculate key performance metrics

✅ **2-Tab Visualizer:**
- **📈 Graphs Tab:** Visual charts showing quarterly revenue, revenue components, and loss rates
- **🧮 Calculations Tab:** Step-by-step calculation trace for any output value

## Quick Start

### 1. Run the Model

```bash
python3 ccar_ppnr_comprehensive.py
```

This will:
- Execute the complete PPNR model
- Track all calculations step-by-step
- Save the trace to `ccar_trace.pkl`

**Expected Output:**
```
CCAR PPNR MODEL - QUARTERLY REVENUE PROJECTIONS
[INPUT 1] Loading Loan Portfolio...
[INPUT 2] Loading Economic Scenarios...
[INPUT 3] Loading Risk Parameters...
[STEP 1] Merging loans with risk parameters...
...
✓ Trace saved to 'ccar_trace.pkl'
```

### 2. Launch the Visualizer

```bash
streamlit run ccar_visualizer.py
```

This will open an interactive dashboard in your browser.

## Using the Visualizer

### 📈 Graphs Tab

View comprehensive visualizations:

1. **Quarterly Interest Income by Scenario**
   - Grouped bar chart showing Q1-Q4 revenue
   - Color-coded by scenario (Green=Baseline, Orange=Adverse, Red=Severely Adverse)

2. **Revenue Components by Scenario**
   - Breakdown of interest income, fees, losses, and net revenue
   - Compare across all three scenarios

3. **Loss Rate by Risk Rating**
   - Risk-adjusted loss rates
   - Grouped by scenario to see stress impact

### 🧮 Calculations Tab

Trace any output value back to its sources:

1. **Select an Output Row:**
   - Choose a Loan ID (e.g., L001)
   - Choose a Scenario (e.g., Baseline)

2. **View Output Data:**
   - See all calculated values for that row
   - Includes quarterly revenue, total revenue, expected loss, net revenue

3. **Trace a Specific Calculation:**
   - Select an output column (e.g., `net_revenue`)
   - Click "Show Calculation Steps"

4. **See Complete Calculation Path:**
   - Formula for each step
   - Source values used
   - Type of calculation (arithmetic, aggregation, etc.)
   - Full chain from output back to input data

### Example Trace

When you trace `net_revenue` for Loan L001 in Baseline scenario:

```
net_revenue = $28,038.75
├─ Formula: total_revenue - expected_loss
├─ total_revenue = $28,218.75
│  ├─ Formula: total_interest_income + fee_income
│  ├─ total_interest_income = $25,718.75
│  │  └─ Formula: interest_income_q1 + interest_income_q2 + interest_income_q3 + interest_income_q4
│  │     ├─ interest_income_q1 = $6,406.25
│  │     │  └─ Formula: (annual_interest_income / 4) * (1 + gdp_growth_q1)
│  │     │     ├─ annual_interest_income = $25,000
│  │     │     │  └─ Formula: loan_amount * interest_rate
│  │     │     │     ├─ loan_amount = $500,000 [INPUT]
│  │     │     │     └─ interest_rate = 0.05 [INPUT]
│  │     │     └─ gdp_growth_q1 = 0.025 [INPUT]
│  │     └─ ... (Q2, Q3, Q4 similar)
│  └─ fee_income = $2,500
│     └─ Formula: loan_amount * 0.005
└─ expected_loss = $180.00
   └─ Formula: loan_amount * stressed_pd * lgd
      ├─ loan_amount = $500,000 [INPUT]
      ├─ stressed_pd = 0.0018
      │  └─ Formula: base_pd * (1 + unemployment_rate * 20)
      │     ├─ base_pd = 0.001 [INPUT]
      │     └─ unemployment_rate = 0.04 [INPUT]
      └─ lgd = 0.2 [INPUT]
```

## Model Details

### Input Data

**Loan Portfolio:**
| Loan ID | Loan Amount | Interest Rate | Risk Rating | Quarter |
|---------|-------------|---------------|-------------|---------|
| L001 | $500,000 | 5.0% | AA | Q1 |
| L002 | $750,000 | 6.0% | A | Q1 |
| L003 | $1,000,000 | 5.5% | BBB | Q2 |
| L004 | $250,000 | 7.0% | BB | Q2 |
| L005 | $600,000 | 6.5% | A | Q3 |

**Economic Scenarios:**
| Scenario | Q1 GDP | Q2 GDP | Q3 GDP | Q4 GDP | Unemployment |
|----------|--------|--------|--------|--------|--------------|
| Baseline | +2.5% | +2.8% | +3.0% | +3.2% | 4% |
| Adverse | -1.0% | -1.5% | -2.0% | -2.5% | 8% |
| Severely Adverse | -4.0% | -5.0% | -6.0% | -7.0% | 12% |

**Risk Parameters:**
| Risk Rating | Base PD | LGD |
|-------------|---------|-----|
| AA | 0.1% | 20% |
| A | 0.3% | 30% |
| BBB | 1.0% | 40% |
| BB | 3.0% | 50% |

### Key Calculations

1. **Annual Interest Income** = Loan Amount × Interest Rate

2. **Quarterly Interest Income** = (Annual Interest Income ÷ 4) × (1 + GDP Growth)

3. **Fee Income** = Loan Amount × 0.5%

4. **Total Revenue** = Total Interest Income + Fee Income

5. **Stressed PD** = Base PD × (1 + Unemployment Rate × 20)

6. **Expected Loss** = Loan Amount × Stressed PD × LGD

7. **Net Revenue (PPNR)** = Total Revenue - Expected Loss

## Sample Results

**Scenario Summary:**
| Scenario | Total Revenue | Expected Loss | Net Revenue | Loss Rate | Net Margin |
|----------|---------------|---------------|-------------|-----------|------------|
| Baseline | $202,218.13 | $16,317.00 | $185,901.13 | 8.07% | 91.93% |
| Adverse | $193,823.75 | $23,569.00 | $170,254.75 | 12.16% | 87.84% |
| Severely Adverse | $187,017.50 | $30,821.00 | $156,196.50 | 16.48% | 83.52% |

## Key Insights

1. **Stress Impact:** Net revenue decreases by ~16% from Baseline to Severely Adverse scenario
2. **Loss Rates:** Expected losses more than double under severe stress (8% → 16%)
3. **Quarterly Patterns:** Revenue follows GDP adjustments across quarters
4. **Risk Concentration:** Higher-risk loans (BB, BBB) show greater stress sensitivity

## Technical Details

- **Tracer Engine:** Uses `TracedDataFrame` wrapper to capture all pandas operations
- **Calculation Graph:** Builds dependency graph automatically
- **Formula Extraction:** Captures exact mathematical operations
- **Source Tracking:** Maintains lineage from output to input

## Files

- `ccar_ppnr_comprehensive.py` - Main model with step-by-step calculations
- `ccar_visualizer.py` - 2-tab Streamlit dashboard
- `ccar_trace.pkl` - Serialized calculation trace (generated when you run the model)

## Requirements

```
pandas
numpy
streamlit
plotly
```

Install with:
```bash
pip install pandas numpy streamlit plotly
```

## Next Steps

- Modify loan portfolio in the model to test different scenarios
- Add more economic factors (interest rate shocks, FX rates, etc.)
- Extend to multi-year projections
- Include non-interest income components
- Add operational risk calculations

---

**Note:** This is a simplified educational example. Production CCAR models include many additional factors like balance sheet projections, capital ratios, and detailed stress scenario paths.
