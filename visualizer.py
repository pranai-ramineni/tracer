"""
Interactive Calculation Tracer Visualizer
Shows mathematical calculations and formulas, not pandas operations
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import networkx as nx
from typing import Dict, List
import pickle


st.set_page_config(
    page_title="Calculation Tracer",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)


def load_trace_data(filename: str = 'trace_data.pkl'):
    """Load calculation trace from file"""
    try:
        with open(filename, 'rb') as f:
            trace_data = pickle.load(f)
        return trace_data
    except FileNotFoundError:
        st.error(f"Trace file '{filename}' not found. Run your model with tracing enabled first.")
        return None
    except Exception as e:
        st.error(f"Error loading trace: {str(e)}")
        return None


def create_calculation_flow_graph(trace_data: Dict):
    """Create a calculation dependency graph"""

    calculations = trace_data['calculations']
    dataframes = trace_data['dataframes']

    # Build nodes and edges
    nodes = {}
    edges = []

    for (df_id, col_name), calc_dict in calculations.items():
        node_id = f"{df_id}_{col_name}"

        # Get dataframe info
        df_info = dataframes.get(df_id, {})
        df_snapshot = df_info.get('snapshot', {}) if df_info else {}

        nodes[node_id] = {
            'id': node_id,
            'df_id': df_id,
            'df_name': df_snapshot.get('name', df_id),
            'column': col_name,
            'formula': calc_dict['formula'],
            'type': calc_dict['calculation_type']
        }

        # Add edges from source columns
        for source_df_id, source_col in calc_dict['source_columns']:
            if source_df_id:
                source_node_id = f"{source_df_id}_{source_col}"
                edges.append({'source': source_node_id, 'target': node_id})

    # Create NetworkX graph for layout
    G = nx.DiGraph()

    for node_id, node_data in nodes.items():
        G.add_node(node_id, **node_data)

    for edge in edges:
        if edge['source'] in nodes and edge['target'] in nodes:
            G.add_edge(edge['source'], edge['target'])

    # Calculate layout
    try:
        pos = nx.spring_layout(G, k=3, iterations=50, seed=42)
    except:
        pos = {}

    # Create Plotly figure
    edge_x = []
    edge_y = []

    for edge in G.edges():
        if edge[0] in pos and edge[1] in pos:
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1.5, color='#888'),
        hoverinfo='none',
        mode='lines',
        name='Dependencies'
    )

    # Node colors by calculation type
    type_colors = {
        'arithmetic': '#4ECDC4',
        'aggregation': '#FF6B6B',
        'merge_left': '#FFA07A',
        'merge_right': '#FFD93D',
        'apply_row': '#98D8C8',
        'constant': '#95A5A6',
        'source': '#A8E6CF'
    }

    node_x = []
    node_y = []
    node_text = []
    node_color = []
    node_hover = []

    for node_id, node_data in nodes.items():
        if node_id in pos:
            x, y = pos[node_id]
            node_x.append(x)
            node_y.append(y)

            # Label
            label = f"{node_data['column']}"
            node_text.append(label)

            # Color
            color = type_colors.get(node_data['type'], '#95A5A6')
            node_color.append(color)

            # Hover
            hover = f"<b>{node_data['column']}</b><br>"
            hover += f"Formula: {node_data['formula']}<br>"
            hover += f"Type: {node_data['type']}<br>"
            hover += f"DataFrame: {node_data['df_name']}"
            node_hover.append(hover)

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        hoverinfo='text',
        hovertext=node_hover,
        text=node_text,
        textposition="top center",
        textfont=dict(size=10),
        marker=dict(
            size=25,
            color=node_color,
            line=dict(width=2, color='white'),
            opacity=0.9
        ),
        name='Columns'
    )

    fig = go.Figure(data=[edge_trace, node_trace],
                   layout=go.Layout(
                       title='<b>Calculation Flow Graph</b>',
                       title_font_size=20,
                       showlegend=False,
                       hovermode='closest',
                       margin=dict(b=20, l=5, r=5, t=40),
                       xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                       yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                       height=700,
                       plot_bgcolor='#F8F9FA'
                   ))

    return fig, nodes


def display_calculation_details(df_id: str, column: str, trace_data: Dict):
    """Display detailed information about a column calculation"""

    calculations = trace_data['calculations']
    dataframes = trace_data['dataframes']

    calc_key = (df_id, column)

    if calc_key not in calculations:
        st.warning(f"No calculation found for {column} in {df_id}")
        return

    calc_dict = calculations[calc_key]
    df_info = dataframes.get(df_id, {})
    df_data = df_info.get('data') if df_info else None

    st.subheader(f"🧮 Calculation: {column}")

    # Formula display
    st.markdown("### Formula")
    st.code(calc_dict['formula'], language='python')

    # Metadata
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Calculation Type", calc_dict['calculation_type'])

    with col2:
        st.metric("Source Columns", len(calc_dict['source_columns']))

    # Source columns
    if calc_dict['source_columns']:
        st.markdown("### Source Columns")
        for source_df_id, source_col in calc_dict['source_columns']:
            if source_df_id:
                st.write(f"- **{source_col}** (from {source_df_id})")
            else:
                st.write(f"- **{source_col}**")

    # Show actual data
    if df_data is not None:
        st.markdown("---")
        st.markdown("### Data Preview")

        # Show the calculated column
        if column in df_data.columns:
            preview_df = pd.DataFrame()

            # Include source columns
            for source_df_id, source_col in calc_dict['source_columns']:
                source_data = dataframes.get(source_df_id, {}).get('data')
                if source_data is not None and source_col in source_data.columns:
                    preview_df[f"{source_col}"] = source_data[source_col].head(10)

            # Include calculated column
            preview_df[f"➜ {column}"] = df_data[column].head(10)

            st.dataframe(preview_df, use_container_width=True)

    # Value tracing
    if df_data is not None and len(df_data) > 0:
        st.markdown("---")
        st.markdown("### 🔬 Trace Specific Value")

        row_idx = st.number_input(
            "Select row index to trace:",
            min_value=0,
            max_value=len(df_data) - 1,
            value=0
        )

        if st.button("🔍 Trace This Value"):
            trace_value_backwards(df_id, row_idx, column, trace_data)


def trace_value_backwards(df_id: str, row_idx: int, column: str, trace_data: Dict):
    """Trace a specific value backwards through calculations"""

    calculations = trace_data['calculations']
    dataframes = trace_data['dataframes']

    st.markdown(f"### 🎯 Trace: Row {row_idx}, Column '{column}'")

    # Build trace path
    trace_path = []
    visited = set()

    def traverse(current_df_id, current_col, depth=0):
        if depth > 15 or (current_df_id, current_col) in visited:
            return

        visited.add((current_df_id, current_col))

        # Get calculation
        calc_dict = calculations.get((current_df_id, current_col))

        # Get value
        value = None
        df_info = dataframes.get(current_df_id, {})
        df_data = df_info.get('data')
        if df_data is not None and current_col in df_data.columns and row_idx < len(df_data):
            value = df_data.iloc[row_idx][current_col]

        trace_path.append({
            'depth': depth,
            'df_id': current_df_id,
            'column': current_col,
            'value': value,
            'formula': calc_dict['formula'] if calc_dict else "<source data>",
            'type': calc_dict['calculation_type'] if calc_dict else "input"
        })

        # Traverse sources
        if calc_dict:
            for source_df_id, source_col in calc_dict['source_columns']:
                if source_df_id:
                    traverse(source_df_id, source_col, depth + 1)

    traverse(df_id, column)

    # Display trace
    if trace_path:
        st.markdown("#### Calculation Path (from result to sources)")

        for i, step in enumerate(trace_path):
            indent = "  " * step['depth']
            icon = "🎯" if i == 0 else "📍"

            with st.expander(f"{icon} {step['column']} = {step['value']}", expanded=(i == 0)):
                st.markdown(f"**Formula:** `{step['formula']}`")
                st.markdown(f"**Type:** {step['type']}")
                st.markdown(f"**Value:** `{step['value']}`")
                st.markdown(f"**Depth:** {step['depth']}")


def display_all_calculations(trace_data: Dict):
    """Display a table of all calculations"""

    calculations = trace_data['calculations']
    dataframes = trace_data['dataframes']

    calc_list = []
    for (df_id, col_name), calc_dict in calculations.items():
        df_info = dataframes.get(df_id, {})
        df_snapshot = df_info.get('snapshot', {})

        calc_list.append({
            'DataFrame': df_snapshot.get('name', df_id),
            'Column': col_name,
            'Formula': calc_dict['formula'],
            'Type': calc_dict['calculation_type'],
            'Sources': len(calc_dict['source_columns'])
        })

    df = pd.DataFrame(calc_list)
    st.dataframe(df, use_container_width=True, height=600)


def display_dataframes(trace_data: Dict):
    """Display all captured DataFrames"""

    dataframes = trace_data['dataframes']

    df_list = []
    for df_id, df_info in dataframes.items():
        snapshot = df_info.get('snapshot', {})
        df_list.append({
            'ID': df_id,
            'Name': snapshot.get('name', df_id),
            'Context': snapshot.get('context', ''),
            'Shape': str(snapshot.get('shape', '')),
            'Columns': len(snapshot.get('columns', []))
        })

    summary_df = pd.DataFrame(df_list)
    st.dataframe(summary_df, use_container_width=True)

    # Allow selecting a DataFrame to view
    st.markdown("---")
    selected_df_id = st.selectbox(
        "Select DataFrame to view:",
        [df_id for df_id in dataframes.keys()],
        format_func=lambda x: f"{dataframes[x].get('snapshot', {}).get('name', x)} ({x})"
    )

    if selected_df_id:
        df_info = dataframes[selected_df_id]
        df_data = df_info.get('data')

        if df_data is not None:
            st.markdown(f"### DataFrame: {selected_df_id}")
            st.dataframe(df_data.head(20), use_container_width=True)


def main():
    """Main application"""

    st.title("🧮 Pandas Calculation Tracer")
    st.markdown("*Trace mathematical calculations in your pandas code*")

    # Sidebar
    st.sidebar.title("⚙️ Settings")

    trace_file = st.sidebar.text_input(
        "Trace file",
        value="trace_data.pkl",
        help="Path to the calculation trace file"
    )

    if st.sidebar.button("🔄 Load Trace"):
        st.session_state['trace_data'] = load_trace_data(trace_file)

    # Load on startup
    if 'trace_data' not in st.session_state:
        st.session_state['trace_data'] = load_trace_data(trace_file)

    trace_data = st.session_state.get('trace_data')

    if trace_data is None:
        st.warning("No trace data loaded. Run your model with tracing enabled:")
        st.code("""
# In your Python code:
from tracer import start_tracing, stop_tracing, save_trace, snapshot_df

# Start tracing
start_tracing()

# ... your pandas code ...

# Stop and save
stop_tracing()
save_trace('trace_data.pkl')
        """, language='python')
        return

    # Display metrics
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Trace Info")
    st.sidebar.metric("Calculations Tracked", len(trace_data['calculations']))
    st.sidebar.metric("DataFrames Captured", len(trace_data['dataframes']))

    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🕸️ Calculation Flow",
        "🔍 Explore Calculations",
        "📋 All Calculations",
        "📊 DataFrames"
    ])

    with tab1:
        st.markdown("### Calculation Dependency Graph")
        st.markdown("*Hover over nodes to see formulas. Each node represents a calculated column.*")

        fig, nodes = create_calculation_flow_graph(trace_data)
        st.plotly_chart(fig, use_container_width=True)

        # Legend
        with st.expander("🎨 Color Legend"):
            st.markdown("""
            - **Teal**: Arithmetic operations
            - **Red**: Aggregations (groupby, sum, etc.)
            - **Orange**: Columns from merge (left)
            - **Yellow**: Columns from merge (right)
            - **Light Green**: Apply/Lambda operations
            - **Gray**: Constants
            - **Mint**: Source/Input columns
            """)

    with tab2:
        st.markdown("### Explore Column Calculations")

        # Select calculation to explore
        calculations = trace_data['calculations']
        calc_keys = list(calculations.keys())

        if calc_keys:
            calc_options = [f"{col} (in {df_id})" for df_id, col in calc_keys]

            selected_idx = st.selectbox(
                "Select a calculation:",
                range(len(calc_keys)),
                format_func=lambda x: calc_options[x]
            )

            if selected_idx is not None:
                selected_df_id, selected_col = calc_keys[selected_idx]
                display_calculation_details(selected_df_id, selected_col, trace_data)

    with tab3:
        st.markdown("### All Tracked Calculations")
        display_all_calculations(trace_data)

    with tab4:
        st.markdown("### Captured DataFrames")
        display_dataframes(trace_data)

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💡 Usage")
    st.sidebar.markdown("""
    1. **Flow Graph** - See how columns depend on each other
    2. **Explore** - Dive into specific calculations
    3. **Value Tracing** - Track a specific cell value back to sources
    4. **All Calcs** - Browse all calculations in a table
    """)


if __name__ == "__main__":
    main()
