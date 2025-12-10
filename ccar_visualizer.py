"""
CCAR PPNR Visualizer - 2 Tab Interface
Tab 1: Graphs - Visual representation of results
Tab 2: Calculations - Step-by-step calculations for any output value
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import pickle
from typing import Dict, List, Tuple

st.set_page_config(
    page_title="CCAR PPNR Visualizer",
    page_icon="📊",
    layout="wide"
)


def load_trace_data(filename: str = 'ccar_trace.pkl'):
    """Load calculation trace from file"""
    try:
        with open(filename, 'rb') as f:
            trace_data = pickle.load(f)
        return trace_data
    except FileNotFoundError:
        st.error(f"Trace file '{filename}' not found. Run ccar_ppnr_comprehensive.py first.")
        return None
    except Exception as e:
        st.error(f"Error loading trace: {str(e)}")
        return None


def get_dataframe_by_name(trace_data: Dict, name: str) -> pd.DataFrame:
    """Get a dataframe by its name from trace data"""
    for df_id, df_info in trace_data['dataframes'].items():
        snapshot = df_info.get('snapshot', {})
        if snapshot.get('name') == name:
            return df_info.get('data')
    return None


def trace_value_calculation(trace_data: Dict, df_name: str, row_idx: int, column: str) -> List[Dict]:
    """
    Trace a specific value backwards through all calculations
    Returns a list of calculation steps
    """
    calculations = trace_data['calculations']
    dataframes = trace_data['dataframes']

    # Find the dataframe ID by name
    target_df_id = None
    for df_id, df_info in dataframes.items():
        if df_info.get('snapshot', {}).get('name') == df_name:
            target_df_id = df_id
            break

    if not target_df_id:
        return []

    steps = []
    visited = set()

    def traverse(current_df_id, current_col, depth=0):
        """Recursively traverse calculation dependencies"""
        if depth > 20 or (current_df_id, current_col) in visited:
            return

        visited.add((current_df_id, current_col))

        # Get the dataframe
        df_info = dataframes.get(current_df_id, {})
        df_data = df_info.get('data')
        df_name_local = df_info.get('snapshot', {}).get('name', current_df_id)

        # Get the value
        value = None
        if df_data is not None and current_col in df_data.columns and row_idx < len(df_data):
            value = df_data.iloc[row_idx][current_col]

        # Get calculation info
        calc_dict = calculations.get((current_df_id, current_col))

        if calc_dict:
            formula = calc_dict['formula']
            calc_type = calc_dict['calculation_type']
            source_columns = calc_dict['source_columns']

            # Collect source values
            source_values = {}
            for source_df_id, source_col in source_columns:
                if source_df_id:
                    source_df_info = dataframes.get(source_df_id, {})
                    source_df_data = source_df_info.get('data')
                    if source_df_data is not None and source_col in source_df_data.columns and row_idx < len(source_df_data):
                        source_values[source_col] = source_df_data.iloc[row_idx][source_col]

            steps.append({
                'depth': depth,
                'dataframe': df_name_local,
                'column': current_col,
                'value': value,
                'formula': formula,
                'type': calc_type,
                'source_values': source_values
            })

            # Recursively trace sources
            for source_df_id, source_col in source_columns:
                if source_df_id:
                    traverse(source_df_id, source_col, depth + 1)
        else:
            # This is a source/input column
            steps.append({
                'depth': depth,
                'dataframe': df_name_local,
                'column': current_col,
                'value': value,
                'formula': '<input data>',
                'type': 'input',
                'source_values': {}
            })

    traverse(target_df_id, column)

    # Sort by depth for better display
    steps.sort(key=lambda x: x['depth'])

    return steps


def create_quarterly_revenue_chart(df: pd.DataFrame) -> go.Figure:
    """Create a grouped bar chart for quarterly revenue by scenario"""
    if df is None or len(df) == 0:
        return go.Figure()

    # Extract quarterly data
    quarters = ['interest_income_q1', 'interest_income_q2', 'interest_income_q3', 'interest_income_q4']

    fig = go.Figure()

    scenarios = df['scenario'].unique()
    colors = {'Baseline': '#2ECC71', 'Adverse': '#F39C12', 'Severely_Adverse': '#E74C3C'}

    for scenario in scenarios:
        scenario_data = df[df['scenario'] == scenario]
        values = [scenario_data[q].sum() for q in quarters]

        fig.add_trace(go.Bar(
            name=scenario,
            x=['Q1', 'Q2', 'Q3', 'Q4'],
            y=values,
            marker_color=colors.get(scenario, '#3498DB'),
            text=[f'${v:,.0f}' for v in values],
            textposition='outside'
        ))

    fig.update_layout(
        title='<b>Quarterly Interest Income by Scenario</b>',
        xaxis_title='Quarter',
        yaxis_title='Interest Income ($)',
        barmode='group',
        height=500,
        template='plotly_white',
        font=dict(size=12),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    return fig


def create_net_revenue_chart(df: pd.DataFrame) -> go.Figure:
    """Create a waterfall chart showing revenue components"""
    if df is None or len(df) == 0:
        return go.Figure()

    # Group by scenario
    summary = df.groupby('scenario').agg({
        'total_interest_income': 'sum',
        'fee_income': 'sum',
        'expected_loss': 'sum',
        'net_revenue': 'sum'
    }).reset_index()

    fig = go.Figure()

    scenarios = summary['scenario'].unique()
    colors = {'Baseline': '#2ECC71', 'Adverse': '#F39C12', 'Severely_Adverse': '#E74C3C'}

    x_labels = []
    y_values = []
    marker_colors = []

    for scenario in scenarios:
        row = summary[summary['scenario'] == scenario].iloc[0]

        x_labels.extend([
            f'{scenario}<br>Interest',
            f'{scenario}<br>Fees',
            f'{scenario}<br>Loss',
            f'{scenario}<br>Net'
        ])

        y_values.extend([
            row['total_interest_income'],
            row['fee_income'],
            -row['expected_loss'],
            row['net_revenue']
        ])

        base_color = colors.get(scenario, '#3498DB')
        marker_colors.extend([base_color, base_color, '#E74C3C', '#2ECC71'])

    fig.add_trace(go.Bar(
        x=x_labels,
        y=y_values,
        marker_color=marker_colors,
        text=[f'${v:,.0f}' for v in y_values],
        textposition='outside'
    ))

    fig.update_layout(
        title='<b>Revenue Components by Scenario</b>',
        xaxis_title='',
        yaxis_title='Amount ($)',
        height=500,
        template='plotly_white',
        showlegend=False
    )

    return fig


def create_loss_rate_chart(df: pd.DataFrame) -> go.Figure:
    """Create a chart showing loss rates by scenario and risk rating"""
    if df is None or len(df) == 0:
        return go.Figure()

    # Group by scenario and risk rating
    summary = df.groupby(['scenario', 'risk_rating']).agg({
        'expected_loss': 'sum',
        'total_revenue': 'sum'
    }).reset_index()

    summary['loss_rate'] = (summary['expected_loss'] / summary['total_revenue']) * 100

    fig = px.bar(
        summary,
        x='risk_rating',
        y='loss_rate',
        color='scenario',
        barmode='group',
        title='<b>Loss Rate by Risk Rating and Scenario</b>',
        labels={'loss_rate': 'Loss Rate (%)', 'risk_rating': 'Risk Rating'},
        color_discrete_map={'Baseline': '#2ECC71', 'Adverse': '#F39C12', 'Severely_Adverse': '#E74C3C'},
        height=500
    )

    fig.update_layout(
        template='plotly_white',
        font=dict(size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    return fig


def main():
    """Main application"""

    st.title("📊 CCAR PPNR Analysis Dashboard")
    st.markdown("*Interactive visualization of Pre-Provision Net Revenue calculations*")

    # Load trace data
    if 'trace_data' not in st.session_state:
        st.session_state['trace_data'] = load_trace_data('ccar_trace.pkl')

    trace_data = st.session_state.get('trace_data')

    if trace_data is None:
        st.warning("⚠️ No trace data found. Please run the model first:")
        st.code("python ccar_ppnr_comprehensive.py", language='bash')
        return

    # Load the main dataframes
    loan_level = get_dataframe_by_name(trace_data, 'loan_portfolio')
    scenario_summary = get_dataframe_by_name(trace_data, 'scenario_summary')

    # Find the loan_scenarios dataframe (it won't have a name, but we can identify it)
    loan_scenarios = None
    for df_id, df_info in trace_data['dataframes'].items():
        df = df_info.get('data')
        if df is not None and 'scenario' in df.columns and 'net_revenue' in df.columns and 'loan_id' in df.columns:
            loan_scenarios = df
            break

    # Display summary metrics
    if loan_scenarios is not None:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_loans = loan_scenarios['loan_id'].nunique()
            st.metric("Total Loans", f"{total_loans}")

        with col2:
            baseline_revenue = loan_scenarios[loan_scenarios['scenario'] == 'Baseline']['net_revenue'].sum()
            st.metric("Baseline Net Revenue", f"${baseline_revenue:,.0f}")

        with col3:
            adverse_revenue = loan_scenarios[loan_scenarios['scenario'] == 'Adverse']['net_revenue'].sum()
            st.metric("Adverse Net Revenue", f"${adverse_revenue:,.0f}")

        with col4:
            severe_revenue = loan_scenarios[loan_scenarios['scenario'] == 'Severely_Adverse']['net_revenue'].sum()
            st.metric("Severely Adverse Net Revenue", f"${severe_revenue:,.0f}")

    st.markdown("---")

    # Create the 2 tabs
    tab1, tab2 = st.tabs(["📈 Graphs", "🧮 Calculations"])

    # =========================================================================
    # TAB 1: GRAPHS
    # =========================================================================
    with tab1:
        st.markdown("## Visual Analysis")

        if loan_scenarios is not None:
            # Chart 1: Quarterly Revenue
            st.plotly_chart(
                create_quarterly_revenue_chart(loan_scenarios),
                use_container_width=True
            )

            # Chart 2: Revenue Components
            st.plotly_chart(
                create_net_revenue_chart(loan_scenarios),
                use_container_width=True
            )

            # Chart 3: Loss Rates
            st.plotly_chart(
                create_loss_rate_chart(loan_scenarios),
                use_container_width=True
            )

        else:
            st.warning("No loan-level data available for visualization")

    # =========================================================================
    # TAB 2: CALCULATIONS
    # =========================================================================
    with tab2:
        st.markdown("## Step-by-Step Calculations")
        st.markdown("*Select an output value to see all the calculations that contributed to it*")

        if loan_scenarios is not None:
            # Let user select a row
            st.markdown("### Select Output Row")

            col1, col2 = st.columns(2)

            with col1:
                selected_loan = st.selectbox(
                    "Loan ID",
                    options=loan_scenarios['loan_id'].unique(),
                    index=0
                )

            with col2:
                selected_scenario = st.selectbox(
                    "Scenario",
                    options=loan_scenarios['scenario'].unique(),
                    index=0
                )

            # Get the row index
            selected_row = loan_scenarios[
                (loan_scenarios['loan_id'] == selected_loan) &
                (loan_scenarios['scenario'] == selected_scenario)
            ]

            if len(selected_row) > 0:
                row_idx = selected_row.index[0]

                # Display the output row data
                st.markdown("### 📊 Output Row Data")

                display_cols = [
                    'loan_id', 'scenario', 'loan_amount',
                    'interest_income_q1', 'interest_income_q2',
                    'interest_income_q3', 'interest_income_q4',
                    'total_revenue', 'expected_loss', 'net_revenue'
                ]

                available_cols = [col for col in display_cols if col in selected_row.columns]
                st.dataframe(
                    selected_row[available_cols].T.rename(columns={row_idx: 'Value'}),
                    use_container_width=True
                )

                # Let user select which output column to trace
                st.markdown("---")
                st.markdown("### 🔍 Trace Calculation")

                trace_columns = [
                    'net_revenue',
                    'total_revenue',
                    'expected_loss',
                    'total_interest_income',
                    'interest_income_q1',
                    'interest_income_q2',
                    'interest_income_q3',
                    'interest_income_q4',
                    'fee_income',
                    'stressed_pd'
                ]

                available_trace_cols = [col for col in trace_columns if col in selected_row.columns]

                selected_column = st.selectbox(
                    "Select output column to trace:",
                    options=available_trace_cols,
                    index=0
                )

                if st.button("🔍 Show Calculation Steps", type="primary"):
                    # Find the dataframe name
                    df_name = None
                    for df_id, df_info in trace_data['dataframes'].items():
                        df = df_info.get('data')
                        if df is not None and df.equals(loan_scenarios):
                            df_name = df_info.get('snapshot', {}).get('name', df_id)
                            if not df_name or df_name == df_id:
                                # It doesn't have a name, use the ID
                                df_name = df_id
                            break

                    if df_name:
                        steps = trace_value_calculation(trace_data, df_name, row_idx, selected_column)

                        if steps:
                            st.markdown("---")
                            st.markdown(f"### 📝 Complete Calculation for `{selected_column}`")
                            st.markdown(f"**Value:** `{selected_row[selected_column].iloc[0]}`")

                            st.markdown("#### Calculation Steps (from output to inputs)")

                            for i, step in enumerate(steps):
                                depth_indent = "  " * step['depth']

                                # Create a clean display
                                with st.expander(
                                    f"{'🎯' if i == 0 else '📍'} {step['column']} = {step['value']}",
                                    expanded=(i < 3)
                                ):
                                    st.markdown(f"**DataFrame:** `{step['dataframe']}`")
                                    st.markdown(f"**Column:** `{step['column']}`")
                                    st.markdown(f"**Value:** `{step['value']}`")
                                    st.markdown(f"**Type:** `{step['type']}`")

                                    if step['formula'] != '<input data>':
                                        st.markdown("**Formula:**")
                                        st.code(step['formula'], language='python')

                                    if step['source_values']:
                                        st.markdown("**Source Values:**")
                                        source_df = pd.DataFrame([
                                            {'Column': col, 'Value': val}
                                            for col, val in step['source_values'].items()
                                        ])
                                        st.dataframe(source_df, use_container_width=True, hide_index=True)
                        else:
                            st.info("No calculation trace available for this column")
                    else:
                        st.error("Could not find dataframe information")

        else:
            st.warning("No data available for calculation tracing")

    # Sidebar info
    st.sidebar.title("ℹ️ About")
    st.sidebar.markdown("""
    This dashboard visualizes CCAR PPNR model results with:

    **📈 Graphs Tab:**
    - Quarterly revenue projections
    - Revenue component breakdown
    - Loss rates by risk rating

    **🧮 Calculations Tab:**
    - Step-by-step calculation trace
    - Source value tracking
    - Formula inspection

    **Model Components:**
    - 3 economic scenarios
    - 5 sample loans
    - Quarterly projections
    - Risk-adjusted calculations
    """)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔄 Refresh Data")
    if st.sidebar.button("Reload Trace Data"):
        st.session_state['trace_data'] = load_trace_data('ccar_trace.pkl')
        st.rerun()


if __name__ == "__main__":
    main()
