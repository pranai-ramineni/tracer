# Multi-Step Calculation Tracing Demo

## Overview

This demo shows how to trace calculations through a **multi-step pipeline** where:
- Multiple input DataFrames are combined
- Multiple intermediate calculations are performed
- Final output values can be traced back to their origins

## The Pipeline

### Input DataFrames
1. **products** - Product catalog with prices and categories
2. **orders** - Customer orders with quantities
3. **category_discounts** - Discount rates by category
4. **regional_taxes** - Tax rates by region

### Calculation Steps

1. **Merge orders with products** → Get product details for each order
2. **Calculate subtotal** → `base_price × quantity`
3. **Merge with discounts** → Get discount rate for product category
4. **Calculate discount** → `subtotal × discount_rate`
5. **Calculate discounted price** → `subtotal - discount_amount`
6. **Merge with tax rates** → Get tax rate for region
7. **Calculate tax** → `discounted_price × tax_rate`
8. **Calculate final total** → `discounted_price + tax_amount`

## Example Trace Output

When you select a row from the final output (e.g., Order ORD003 - Keyboard):

```
>>> Tracing column: final_total
--------------------------------------------------------------------------------
[merged].final_total = 210.375
  Formula: [discounted_price] + [tax_amount]
  Type: arithmetic

>>> Tracing column: tax_amount
--------------------------------------------------------------------------------
[merged].tax_amount = 19.125
  Formula: [discounted_price] * [tax_rate]
  Type: arithmetic

>>> Tracing column: discounted_price
--------------------------------------------------------------------------------
[merged].discounted_price = 191.25
  Formula: [subtotal] - [discount_amount]
  Type: arithmetic

>>> Tracing column: discount_amount
--------------------------------------------------------------------------------
[merged].discount_amount = 33.75
  Formula: [subtotal] * [discount_rate]
  Type: arithmetic

>>> Tracing column: subtotal
--------------------------------------------------------------------------------
[merged].subtotal = 225.0
  Formula: [base_price] * [quantity]
  Type: arithmetic
```

## How It Works

The tracer shows you:

1. **The calculation chain**: How each value was computed from other values
2. **The formulas**: Exact operations performed (multiplication, addition, etc.)
3. **The source data**: Traces back to original input DataFrames
4. **The values**: Actual values at each step for the selected row

## Key Features

- ✅ Multi-step calculations (not just one operation)
- ✅ Multiple input DataFrames combined through merges
- ✅ Complete trace from output back to inputs
- ✅ Shows formulas for each calculation step
- ✅ Row-level tracing (select specific rows to trace)

## Usage

```python
from tracer import TracedDataFrame, trace_dataframe

# Create traced input DataFrames
df1 = TracedDataFrame(data, name="df1")
df2 = TracedDataFrame(data, name="df2")

# Perform operations (merges, calculations, etc.)
result = df1.merge(df2, on='key')
result['calculated'] = result['col1'] * result['col2']

# Trace a specific row
print(trace_dataframe(result, row_idx=0))
```

## Running the Demo

```bash
python3 multi_step_demo.py
```

The demo will:
1. Show each step of the pipeline
2. Display the data at each stage
3. Trace specific rows showing the complete calculation history
