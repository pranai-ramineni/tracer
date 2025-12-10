"""
Simple demo showing basic pandas tracer usage
"""
import pandas as pd
import numpy as np
from tracer import start_tracing, stop_tracing, save_trace, get_tracer


def simple_calculation():
    """Simple example with a few DataFrame operations"""

    # Create initial data
    sales = pd.DataFrame({
        'product': ['A', 'B', 'C', 'A', 'B', 'C'],
        'region': ['North', 'North', 'North', 'South', 'South', 'South'],
        'units': [100, 150, 200, 120, 180, 220],
        'price': [10, 15, 20, 10, 15, 20]
    })

    # Calculate revenue
    sales['revenue'] = sales['units'] * sales['price']

    # Apply discount
    sales['discount'] = sales['revenue'] * 0.1
    sales['net_revenue'] = sales['revenue'] - sales['discount']

    # Aggregate by product
    product_summary = sales.groupby('product').agg({
        'units': 'sum',
        'revenue': 'sum',
        'net_revenue': 'sum'
    }).reset_index()

    # Calculate average price
    product_summary['avg_price'] = product_summary['revenue'] / product_summary['units']

    # Aggregate by region
    region_summary = sales.groupby('region').agg({
        'units': 'sum',
        'revenue': 'sum',
        'net_revenue': 'sum'
    }).reset_index()

    # Merge summaries
    sales_with_product_totals = sales.merge(
        product_summary[['product', 'avg_price']],
        on='product',
        how='left'
    )

    # Calculate contribution
    sales_with_product_totals['contribution'] = (
        sales_with_product_totals['net_revenue'] /
        sales_with_product_totals['revenue']
    )

    print("\n" + "="*60)
    print("FINAL RESULTS")
    print("="*60)
    print("\nSales with Product Totals:")
    print(sales_with_product_totals)

    print("\nProduct Summary:")
    print(product_summary)

    print("\nRegion Summary:")
    print(region_summary)

    return sales_with_product_totals, product_summary, region_summary


if __name__ == "__main__":
    print("="*60)
    print("SIMPLE PANDAS TRACER DEMO")
    print("="*60)

    # Enable tracing
    print("\n🔍 Starting tracer...\n")
    start_tracing()

    # Run calculations
    final, products, regions = simple_calculation()

    # Stop tracing
    print("\n⏹️  Stopping tracer...")
    stop_tracing()

    # Save trace
    save_trace('simple_trace.pkl')

    # Show summary
    tracer = get_tracer()
    print("\n" + "="*60)
    print("TRACE SUMMARY")
    print("="*60)
    print(f"Total operations tracked: {len(tracer.nodes)}")
    print(f"DataFrames captured: {len(tracer.dataframes)}")

    print("\nOperations:")
    for i, (node_id, node) in enumerate(tracer.nodes.items(), 1):
        print(f"  {i}. {node.name:20s} - {node.operation:30s} - Shape: {node.shape}")

    print("\n" + "="*60)
    print("To visualize:")
    print("  streamlit run visualizer.py")
    print("Then change trace file to: simple_trace.pkl")
    print("="*60)
