import pandas as pd
from tracer import TracedDataFrame, trace_dataframe

# ============================================================================
# MULTI-STEP CALCULATION PIPELINE
# Scenario: E-commerce order pricing with discounts, taxes, and shipping
# ============================================================================

# Input DataFrame 1: Products
products_df = TracedDataFrame(pd.DataFrame({
    'product_id': ['P001', 'P002', 'P003', 'P004'],
    'product_name': ['Laptop', 'Mouse', 'Keyboard', 'Monitor'],
    'base_price': [1000.0, 25.0, 75.0, 300.0],
    'category': ['Electronics', 'Accessories', 'Accessories', 'Electronics']
}), name="products")

# Input DataFrame 2: Category discounts
discounts_df = TracedDataFrame(pd.DataFrame({
    'category': ['Electronics', 'Accessories'],
    'discount_rate': [0.10, 0.15]  # 10% and 15% off
}), name="category_discounts")

# Input DataFrame 3: Regional tax rates
tax_df = TracedDataFrame(pd.DataFrame({
    'region': ['North', 'South', 'East', 'West'],
    'tax_rate': [0.08, 0.06, 0.10, 0.07]
}), name="regional_taxes")

# Input DataFrame 4: Order details
orders_df = TracedDataFrame(pd.DataFrame({
    'order_id': ['ORD001', 'ORD002', 'ORD003', 'ORD004'],
    'product_id': ['P001', 'P002', 'P003', 'P004'],
    'quantity': [2, 5, 3, 1],
    'region': ['North', 'South', 'East', 'West']
}), name="orders")

print("=" * 80)
print("MULTI-STEP CALCULATION PIPELINE")
print("=" * 80)

# ============================================================================
# STEP 1: Merge orders with products
# ============================================================================
print("\n[STEP 1] Merging orders with products...")
step1_df = orders_df.merge(products_df, on='product_id', how='left')
print(step1_df)

# ============================================================================
# STEP 2: Calculate subtotal (base_price * quantity)
# ============================================================================
print("\n[STEP 2] Calculating subtotal (base_price × quantity)...")
step1_df['subtotal'] = step1_df['base_price'] * step1_df['quantity']
step2_df = step1_df
print(step2_df)

# ============================================================================
# STEP 3: Merge with category discounts
# ============================================================================
print("\n[STEP 3] Merging with category discounts...")
step3_df = step2_df.merge(discounts_df, on='category', how='left')
print(step3_df)

# ============================================================================
# STEP 4: Calculate discount amount and discounted price
# ============================================================================
print("\n[STEP 4] Calculating discount amount and discounted price...")
step3_df['discount_amount'] = step3_df['subtotal'] * step3_df['discount_rate']
step3_df['discounted_price'] = step3_df['subtotal'] - step3_df['discount_amount']
step4_df = step3_df
print(step4_df)

# ============================================================================
# STEP 5: Merge with regional tax rates
# ============================================================================
print("\n[STEP 5] Merging with regional tax rates...")
step5_df = step4_df.merge(tax_df, on='region', how='left')
print(step5_df)

# ============================================================================
# STEP 6: Calculate tax amount and final total
# ============================================================================
print("\n[STEP 6] Calculating tax amount and final total...")
step5_df['tax_amount'] = step5_df['discounted_price'] * step5_df['tax_rate']
step5_df['final_total'] = step5_df['discounted_price'] + step5_df['tax_amount']
final_df = step5_df
print(final_df)

# ============================================================================
# TRACING: Select a specific output row and trace it back
# ============================================================================
print("\n" + "=" * 80)
print("TRACING OUTPUT ROW BACK TO INPUTS")
print("=" * 80)

# Trace row 0 (ORD001)
print("\nTracing row 0 (order_id='ORD001')...")
print("\n>>> ROW DATA:")
print(final_df.iloc[0])

print("\n>>> COMPLETE CALCULATION TRACE:")
print(trace_dataframe(final_df, row_idx=0))

# ============================================================================
# TRACE ANOTHER ROW
# ============================================================================
print("\n" + "=" * 80)
print("TRACING ANOTHER OUTPUT ROW")
print("=" * 80)

# Trace row 2 (ORD003)
print("\nTracing row 2 (order_id='ORD003')...")
print("\n>>> ROW DATA:")
print(final_df.iloc[2])

print("\n>>> COMPLETE CALCULATION TRACE:")
print(trace_dataframe(final_df, row_idx=2))
