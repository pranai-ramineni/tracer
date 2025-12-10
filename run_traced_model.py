"""
Runner script to execute the PPNR model with calculation tracing enabled
Demonstrates how to trace mathematical calculations without modifying the model
"""
from tracer import start_tracing, stop_tracing, save_trace, get_tracer, snapshot_df
from sample_ppnr_model import run_ppnr_model
import sys


def main():
    print("="*80)
    print("PPNR MODEL WITH CALCULATION TRACER")
    print("="*80)
    print()

    # Start tracing - this monkey patches pandas
    print("🔍 Starting calculation tracer...")
    start_tracing()

    print()
    print("▶️  Running PPNR model...")
    print("-"*80)

    # Run the model (no changes needed to the model code!)
    try:
        final_results, scenario_results = run_ppnr_model()
    except Exception as e:
        print(f"\n❌ Error running model: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print("-"*80)
    print()

    # Stop tracing
    print("⏹️  Stopping tracer...")
    stop_tracing()

    # Save trace
    print()
    save_trace('trace_data.pkl')

    # Print summary
    print()
    print("="*80)
    print("CALCULATION TRACE SUMMARY")
    print("="*80)

    tracer = get_tracer()

    print(f"\n📊 Trace Statistics:")
    print(f"   Column calculations tracked: {len(tracer.calculations)}")
    print(f"   DataFrames captured: {len(tracer.dataframes)}")

    print(f"\n📋 Calculation Types:")
    calc_types = {}
    for (df_id, col), calc in tracer.calculations.items():
        calc_type = calc.calculation_type
        calc_types[calc_type] = calc_types.get(calc_type, 0) + 1

    for calc_type, count in sorted(calc_types.items(), key=lambda x: x[1], reverse=True):
        print(f"   {calc_type:20s}: {count:3d}")

    print()
    print("="*80)
    print("NEXT STEPS")
    print("="*80)
    print()
    print("To visualize the calculations and trace values, run:")
    print("   streamlit run visualizer.py")
    print()
    print("Then you can:")
    print("  • View the calculation flow graph")
    print("  • See formulas for each column")
    print("  • Trace any output value back to its sources")
    print()


if __name__ == "__main__":
    main()
