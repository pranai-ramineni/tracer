# Usage Examples

## Example 1: Basic Tracing

```python
from tracer import start_tracing, stop_tracing, save_trace
import pandas as pd

start_tracing()

# Your code here
df1 = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
df2 = df1.copy()
df2['c'] = df2['a'] + df2['b']

stop_tracing()
save_trace('basic.pkl')
```

## Example 2: PPNR Model (Full)

```python
from tracer import start_tracing, stop_tracing, save_trace
from sample_ppnr_model import run_ppnr_model

start_tracing()
results = run_ppnr_model()
stop_tracing()
save_trace('ppnr_trace.pkl')
```

## Example 3: Selective Tracing

```python
from tracer import start_tracing, stop_tracing, save_trace

# Only trace the critical section
df = load_data()  # Not traced

start_tracing()
# Only trace these operations
result = complex_calculation(df)
aggregated = result.groupby('key').sum()
stop_tracing()

save_trace('critical_section.pkl')
```

## Example 4: Multiple Trace Sessions

```python
from tracer import start_tracing, stop_tracing, save_trace

# Session 1: Data loading
start_tracing()
raw_data = load_and_clean_data()
stop_tracing()
save_trace('session1_loading.pkl')

# Session 2: Calculations
start_tracing()
results = perform_calculations(raw_data)
stop_tracing()
save_trace('session2_calcs.pkl')

# Visualize each session separately
```

## Example 5: Programmatic Analysis

```python
from tracer import get_tracer, start_tracing, stop_tracing

start_tracing()
# ... your code ...
stop_tracing()

# Access tracer programmatically
tracer = get_tracer()

# Find all merge operations
merges = [
    (node_id, node)
    for node_id, node in tracer.nodes.items()
    if 'merge' in node.operation
]

print(f"Found {len(merges)} merge operations:")
for node_id, node in merges:
    print(f"  {node.name}: {node.shape}")

# Get a specific DataFrame
df = tracer.dataframes['df_0005_merge']
print(df.head())

# Trace a value
lineage = tracer.trace_value_backwards('df_0010', row_idx=5, column='amount')
for step in lineage:
    print(f"{step['operation']}: {step['value']}")
```

## Example 6: Debug a Specific Calculation

```python
from tracer import start_tracing, stop_tracing, save_trace, get_tracer
import pandas as pd

# Your problematic calculation
start_tracing()

loans = pd.DataFrame({
    'loan_id': [1, 2, 3],
    'amount': [100000, 200000, 150000],
    'rate': [0.05, 0.06, 0.055]
})

# Multi-step calculation
loans['interest'] = loans['amount'] * loans['rate']
loans['fee'] = loans['amount'] * 0.01
loans['total'] = loans['interest'] + loans['fee']

# Grouping
summary = loans.groupby('rate').agg({
    'amount': 'sum',
    'interest': 'sum',
    'total': 'sum'
}).reset_index()

stop_tracing()
save_trace('debug.pkl')

# Now visualize to see where the calculation went wrong
# streamlit run visualizer.py
```

## Example 7: Audit Trail for Compliance

```python
from tracer import start_tracing, stop_tracing, save_trace, get_tracer
import json

start_tracing()

# Run your regulated calculation
result = regulatory_calculation(input_data)

stop_tracing()
save_trace('audit_trail.pkl')

# Generate audit report
tracer = get_tracer()

audit_report = {
    'timestamp': str(datetime.now()),
    'operations': [
        {
            'step': i,
            'operation': node.operation,
            'shape': node.shape,
            'columns': node.columns
        }
        for i, node in enumerate(tracer.nodes.values(), 1)
    ]
}

with open('audit_report.json', 'w') as f:
    json.dump(audit_report, f, indent=2)
```

## Example 8: Compare Two Runs

```python
from tracer import start_tracing, stop_tracing, save_trace

# Run 1: Before changes
start_tracing()
result1 = model_v1(data)
stop_tracing()
save_trace('before.pkl')

# Run 2: After changes
start_tracing()
result2 = model_v2(data)
stop_tracing()
save_trace('after.pkl')

# Load and compare in visualizer
# Or programmatically:
from tracer import load_trace, get_tracer

load_trace('before.pkl')
tracer1 = get_tracer()
ops1 = len(tracer1.nodes)

load_trace('after.pkl')
tracer2 = get_tracer()
ops2 = len(tracer2.nodes)

print(f"Operations before: {ops1}")
print(f"Operations after: {ops2}")
print(f"Difference: {ops2 - ops1}")
```

## Example 9: Row-Level Debugging

```python
from tracer import start_tracing, stop_tracing, get_tracer

start_tracing()

# Your calculation
df = pd.DataFrame({
    'id': [1, 2, 3],
    'value': [100, 200, 300]
})

df['double'] = df['value'] * 2
df['triple'] = df['value'] * 3
df['sum'] = df['double'] + df['triple']

stop_tracing()

# Find where row 1's 'sum' value came from
tracer = get_tracer()

# Get the final DataFrame ID
final_id = list(tracer.nodes.keys())[-1]

# Trace row 1, column 'sum'
lineage = tracer.trace_value_backwards(final_id, row_idx=1, column='sum')

print("Lineage for row 1, column 'sum':")
for step in lineage:
    print(f"  {step['operation']}: row {step['row']}, value = {step['value']}")
```

## Example 10: Integration with Existing Code

### Before (Original Code)
```python
def calculate_metrics(loan_data):
    # Load data
    loans = pd.read_csv('loans.csv')

    # Process
    loans['revenue'] = loans['amount'] * loans['rate']
    summary = loans.groupby('category').sum()

    return summary
```

### After (With Tracer)
```python
from tracer import start_tracing, stop_tracing, save_trace

def calculate_metrics(loan_data):
    # Load data
    loans = pd.read_csv('loans.csv')

    # Process
    loans['revenue'] = loans['amount'] * loans['rate']
    summary = loans.groupby('category').sum()

    return summary

# Wrapper - NO CHANGES to original function!
start_tracing()
result = calculate_metrics('loans.csv')
stop_tracing()
save_trace('metrics.pkl')
```

## Example 11: Custom Analysis of Trace

```python
from tracer import load_trace, get_tracer
import pandas as pd

load_trace('trace_data.pkl')
tracer = get_tracer()

# Analyze memory usage
memory_by_operation = {}
for node_id, node in tracer.nodes.items():
    op_type = node.operation.split('(')[0]
    memory = node.metadata.get('memory_usage', 0)
    memory_by_operation[op_type] = memory_by_operation.get(op_type, 0) + memory

print("Memory usage by operation type:")
for op, mem in sorted(memory_by_operation.items(), key=lambda x: x[1], reverse=True):
    print(f"  {op:20s}: {mem / 1024 / 1024:.2f} MB")

# Find largest DataFrames
largest = sorted(
    tracer.nodes.items(),
    key=lambda x: x[1].shape[0] * x[1].shape[1],
    reverse=True
)[:5]

print("\nLargest DataFrames:")
for node_id, node in largest:
    print(f"  {node.name:20s}: {node.shape}")
```

## Example 12: Export to Documentation

```python
from tracer import get_tracer, load_trace
import json

load_trace('trace_data.pkl')
tracer = get_tracer()

# Generate markdown documentation
with open('calculation_docs.md', 'w') as f:
    f.write("# Calculation Documentation\n\n")

    f.write("## Data Flow\n\n")

    for i, (node_id, node) in enumerate(tracer.nodes.items(), 1):
        f.write(f"### Step {i}: {node.name}\n\n")
        f.write(f"**Operation**: `{node.operation}`\n\n")
        f.write(f"**Shape**: {node.shape[0]} rows × {node.shape[1]} columns\n\n")

        if node.parent_ids:
            f.write("**Inputs**:\n")
            for pid in node.parent_ids:
                parent = tracer.nodes[pid]
                f.write(f"- {parent.name}\n")
            f.write("\n")

        f.write(f"**Columns**: {', '.join(node.columns)}\n\n")
        f.write("---\n\n")

print("Documentation generated: calculation_docs.md")
```

## Tips for Effective Tracing

### ✅ Do:
- Trace specific sections of complex code
- Use descriptive variable names (they appear in the graph!)
- Save traces with meaningful filenames
- Use the visualizer to explore interactively
- Trace when debugging or validating

### ❌ Don't:
- Trace entire applications (too much data)
- Use in production (performance overhead)
- Trace with very large DataFrames (memory issues)
- Forget to stop tracing (keeps recording)

## Performance Considerations

```python
# Good: Trace only critical section
load_data()  # Not traced
prepare_data()  # Not traced

start_tracing()
critical_calculation()  # Traced
stop_tracing()

finalize()  # Not traced
```

```python
# Bad: Trace everything
start_tracing()
entire_application()  # Too much!
stop_tracing()
```

## Visualization Tips

1. **Start with the Graph**: Understand overall flow
2. **Drill into Details**: Click specific operations
3. **Trace Values**: Use row-level tracing for debugging
4. **Check Statistics**: Identify bottlenecks and patterns

---

**More examples in the GitHub repository!**
