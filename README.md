# 🔍 Pandas Tracer

A powerful, non-invasive pandas operation tracer that captures DataFrame operations and provides interactive visualization of data lineage - perfect for debugging complex financial models, PPNR calculations, and data pipelines.

## 🎯 What Problem Does This Solve?

When working with complex pandas-based models (like PPNR stress testing models), you often face:

- **Hundreds of intermediate calculations** across multiple DataFrames
- **Difficulty tracking where values come from** when outputs are incorrect
- **Manual debugging** by adding print statements throughout code
- **Time wasted** searching through functions and files to understand data flow

**Pandas Tracer solves this** by:
- ✅ Capturing ALL pandas operations without modifying your code
- ✅ Building a complete computation graph automatically
- ✅ Tracking row-level lineage from output back to source
- ✅ Providing an interactive visual interface to explore calculations

## 🚀 Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Usage

#### 1. Run Your Model with Tracing

```python
from tracer import start_tracing, stop_tracing, save_trace
from your_model import run_your_model

# Enable tracing
start_tracing()

# Run your model (no changes needed!)
results = run_your_model()

# Stop and save
stop_tracing()
save_trace('trace_data.pkl')
```

#### 2. Visualize the Results

```bash
streamlit run visualizer.py
```

Then open http://localhost:8501 in your browser.

### Example with Included Sample Model

```bash
# Run the sample PPNR model with tracing
python run_traced_model.py

# Visualize the results
streamlit run visualizer.py
```

## 📁 Project Structure

```
Tracer/
├── sample_ppnr_model.py    # Sample bank loans PPNR model
├── tracer.py               # Core monkey-patching tracer
├── visualizer.py           # Streamlit visualization app
├── run_traced_model.py     # Example runner script
├── requirements.txt        # Dependencies
└── README.md              # This file
```

## 🔧 How It Works

### The Tracer (`tracer.py`)

The tracer uses **monkey patching** to intercept pandas operations:

- **DataFrame creation** - Tracks new DataFrames
- **Merge/Join operations** - Captures relationships between DataFrames
- **GroupBy operations** - Records aggregations
- **Arithmetic operations** - Tracks calculations (+, -, *, /)
- **Apply/Lambda functions** - Captures transformations
- **Column assignments** - Records new column creation
- **Concat operations** - Tracks DataFrame combinations

For each operation, it records:
- Operation type and parameters
- Input DataFrames (parents)
- Output DataFrame shape and columns
- Row-level lineage (where possible)
- Complete DataFrame snapshot

### The Visualizer (`visualizer.py`)

The Streamlit app provides:

1. **🕸️ Computation Graph**
   - Interactive network visualization
   - Color-coded by operation type
   - Hover for details
   - Shows data flow dependencies

2. **📋 Operation Details**
   - Drill down into any operation
   - View DataFrame snapshots
   - Explore metadata
   - **Row-level lineage tracing**

3. **📊 Statistics**
   - Operation breakdown
   - Data volume metrics
   - Processing patterns

4. **📈 Timeline**
   - Chronological operation sequence
   - Visual operation flow

## 🎓 Key Features

### 1. Non-Invasive Tracking

No need to modify your existing code:

```python
# Your original code - NO CHANGES NEEDED
df1 = pd.DataFrame({'a': [1, 2, 3]})
df2 = pd.DataFrame({'b': [4, 5, 6]})
result = df1.merge(df2, ...)

# Tracer captures everything automatically!
```

### 2. Complete Operation History

Every operation is recorded:

```python
# All of these are tracked:
df['new_col'] = df['old_col'] * 2
df.groupby('category').sum()
df.apply(lambda x: x * 2)
df.merge(other_df, on='key')
pd.concat([df1, df2])
```

### 3. Row-Level Lineage

Trace any output value back to its source:

1. Select a DataFrame
2. Pick a row and column
3. Click "Trace This Value"
4. See the complete lineage path

### 4. Visual Debugging

Instead of scattered print statements, get:
- Complete data flow visualization
- Interactive exploration
- Quick access to intermediate results

## 💡 Use Cases

### Financial Modeling
```python
# Complex PPNR stress testing with multiple scenarios
start_tracing()
ppnr_results = run_stress_test(loan_portfolio, scenarios)
stop_tracing()
save_trace('ppnr_trace.pkl')

# Now visually explore:
# - Where did this loss rate come from?
# - Which loans contributed to this scenario?
# - What operations affected this value?
```

### Data Pipeline Debugging
```python
# Multi-step ETL pipeline
start_tracing()
clean_data = clean_pipeline(raw_data)
transformed = transform_pipeline(clean_data)
final = aggregate_pipeline(transformed)
stop_tracing()

# Trace any final value back to raw input
```

### Model Validation
```python
# Validate complex calculations
start_tracing()
model_output = run_model(inputs)
stop_tracing()

# Audit trail for compliance
# Verify each calculation step
# Document data transformations
```

## 🎨 Visualizer Features

### Computation Graph

The graph shows:
- **Nodes**: DataFrame operations
- **Edges**: Data dependencies
- **Colors**: Operation types
- **Size**: Number of rows

### Row-Level Tracing

For a specific output value, see:
```
🎯 final_result (Row 5, Column 'net_revenue')
   Value: 125,432.50
   ↓
⬅️ total_revenue (Row 5, Column 'revenue')
   Value: 150,000.00
   ↓
⬅️ interest_income (Row 5, Column 'interest')
   Value: 140,000.00
   ↓
⬅️ loan_portfolio (Row 3, Column 'rate')
   Value: 0.05
```

## ⚙️ Advanced Usage

### Programmatic Access

```python
from tracer import get_tracer

# Access the tracer
tracer = get_tracer()

# Get all nodes
nodes = tracer.nodes

# Get specific DataFrame
df = tracer.dataframes['df_0001_merge']

# Get computation graph
graph = tracer.get_computation_graph()

# Trace a value
lineage = tracer.trace_value_backwards('df_0050', row_idx=10, column='amount')
```

### Custom Analysis

```python
# Load saved trace
from tracer import load_trace
load_trace('trace_data.pkl')

tracer = get_tracer()

# Analyze operations
for node_id, node in tracer.nodes.items():
    if 'merge' in node.operation:
        print(f"Merge: {node.name}, Shape: {node.shape}")
```

### Filtering Operations

```python
# In visualizer, you can filter by:
# - Operation type
# - DataFrame size
# - Time range
# - Specific columns
```

## 🔍 Sample PPNR Model

The included `sample_ppnr_model.py` demonstrates a realistic bank loans PPNR model with:

1. **Loan Portfolio** - 100 loans with various attributes
2. **Risk Parameters** - PD and LGD by rating
3. **Economic Scenarios** - Baseline, adverse, severely adverse
4. **Calculations**:
   - Interest income
   - Fee income
   - Expected losses
   - Stress adjustments
   - Scenario analysis
   - Performance ratios

Run it to see the tracer in action:

```bash
python run_traced_model.py
```

## 📊 Example Output

When you run the traced model, you'll see:

```
🔍 Starting tracer...

▶️  Running PPNR model...
Step 1: Loading loan portfolio data...
Step 2: Loading economic scenarios...
Step 3: Loading risk parameters...
...

⏹️  Stopping tracer...
✅ Trace saved to trace_data.pkl
   Total operations tracked: 45
   DataFrames stored: 45

📋 Operation Breakdown:
   assign              : 20
   merge               : 3
   groupby             : 4
   DataFrame()         : 5
   ...
```

## 🐛 Troubleshooting

### Issue: Tracer not capturing operations

**Solution**: Make sure `start_tracing()` is called before any DataFrame operations.

### Issue: Streamlit app shows "No trace data"

**Solution**: Run your model with tracing first:
```bash
python run_traced_model.py
```

### Issue: Row lineage not showing

**Solution**: Row lineage is available for:
- Direct transformations
- Copy operations
- Some merge operations

Complex operations may not have complete row-level lineage.

### Issue: Memory usage too high

**Solution**: The tracer stores DataFrame snapshots. For very large DataFrames:

```python
# Option 1: Trace only specific sections
start_tracing()
critical_calculations()
stop_tracing()

# Option 2: Sample large DataFrames before tracing
df = df.sample(n=1000)
```

## 🚀 Performance Considerations

- **Overhead**: ~10-30% slowdown due to operation interception
- **Memory**: Stores snapshot of each DataFrame (can be significant)
- **Recommended**: Use on development/debugging, not production

## 📝 Limitations

1. **Row lineage**: Not complete for all operations (e.g., complex merges)
2. **Memory**: Stores all intermediate DataFrames
3. **Performance**: Adds overhead to operations
4. **Scope**: Only tracks pandas operations (not numpy arrays directly)

## 🔮 Future Enhancements

Potential additions:
- [ ] Selective tracing (only specific DataFrames)
- [ ] Sampling mode (trace subset of rows)
- [ ] SQL export (lineage as SQL)
- [ ] Diff mode (compare two traces)
- [ ] Performance profiling
- [ ] Custom operation hooks
- [ ] Export to other visualization tools

## 🤝 Contributing

Feel free to extend this tool for your needs! Some ideas:

- Add support for more pandas operations
- Improve row-level lineage tracking
- Add export formats (JSON, GraphML, etc.)
- Create custom visualizations
- Add testing framework

## 📄 License

This is a development tool for debugging and analysis. Use at your own discretion.

## 🎯 Summary

**Pandas Tracer** gives you X-ray vision into your DataFrame operations:

✨ **Zero code changes** - Just wrap your existing code
✨ **Complete visibility** - Every operation tracked automatically
✨ **Visual debugging** - Interactive graph exploration
✨ **Value tracing** - Track outputs back to inputs
✨ **Easy to use** - Start tracing in 3 lines of code

Perfect for debugging complex financial models, data pipelines, and any pandas-heavy workflow!

---

**Made for data scientists and financial engineers who are tired of debugging with print statements!** 🎉
