# Quick Start Guide

## Installation (30 seconds)

```bash
pip install -r requirements.txt
```

## Run the Demo (1 minute)

### Option 1: Simple Demo

```bash
# Run simple example
python simple_demo.py

# Visualize
streamlit run visualizer.py
# (Change trace file to: simple_trace.pkl)
```

### Option 2: Full PPNR Model

```bash
# Run full PPNR model
python run_traced_model.py

# Visualize
streamlit run visualizer.py
# (Uses default: trace_data.pkl)
```

## Use with Your Own Code (2 minutes)

### Step 1: Add tracing to your code

```python
from tracer import start_tracing, stop_tracing, save_trace

# Your existing imports
import pandas as pd
from your_module import your_function

# Wrap your code
start_tracing()
result = your_function()  # Your existing code - NO CHANGES!
stop_tracing()
save_trace('my_trace.pkl')
```

### Step 2: Visualize

```bash
streamlit run visualizer.py
```

In the sidebar, enter: `my_trace.pkl`

### Step 3: Explore

- **Computation Graph**: See all operations and data flow
- **Operation Details**: Click any operation to see details
- **Row Tracing**: Select a row/column and click "Trace This Value"

## Key Features to Try

### 1. Computation Graph
- Hover over nodes to see details
- Color = operation type
- Size = number of rows

### 2. Row-Level Tracing
1. Go to "Operation Details" tab
2. Select a DataFrame
3. Choose a row and column
4. Click "🔍 Trace This Value"
5. See complete lineage!

### 3. Statistics
- See operation breakdown
- Analyze data volume
- Understand processing patterns

## Common Use Cases

### Debug a calculation
```python
start_tracing()
result = complex_calculation(data)
stop_tracing()
save_trace('debug.pkl')

# Now visually explore where values come from!
```

### Audit a model
```python
start_tracing()
model_output = run_financial_model(inputs)
stop_tracing()
save_trace('audit_trail.pkl')

# Complete audit trail for compliance
```

### Understand a codebase
```python
start_tracing()
# Run the code you want to understand
process_pipeline(data)
stop_tracing()
save_trace('understand.pkl')

# Visual documentation of data flow
```

## Tips

✅ **DO**:
- Use for debugging and development
- Trace specific sections of code
- Explore intermediate results visually

❌ **DON'T**:
- Use in production (adds overhead)
- Trace very large DataFrames (memory intensive)
- Expect 100% row lineage for complex merges

## Need Help?

See [README.md](README.md) for:
- Detailed documentation
- Advanced usage
- Troubleshooting
- API reference

---

**Happy Tracing! 🔍**
