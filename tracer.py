"""
Pandas Calculation Tracer - Tracks mathematical calculations in pandas DataFrames
Focuses on column-level formulas and value derivations, not pandas operations
"""
import pandas as pd
import numpy as np
from typing import Any, Dict, List, Optional, Tuple, Set
import pickle
import inspect
from datetime import datetime
from collections import defaultdict
import ast
import re


class ColumnCalculation:
    """Represents how a column was calculated"""

    def __init__(self, df_id: str, column_name: str, formula: str,
                 source_columns: List[Tuple[str, str]], calculation_type: str,
                 metadata: Dict = None):
        self.df_id = df_id
        self.column_name = column_name
        self.formula = formula  # Human-readable formula
        self.source_columns = source_columns  # List of (df_id, column_name) tuples
        self.calculation_type = calculation_type  # arithmetic, function, aggregation, etc.
        self.metadata = metadata or {}
        self.timestamp = datetime.now()

    def to_dict(self):
        return {
            'df_id': self.df_id,
            'column_name': self.column_name,
            'formula': self.formula,
            'source_columns': self.source_columns,
            'calculation_type': self.calculation_type,
            'metadata': self.metadata,
            'timestamp': self.timestamp.isoformat()
        }


class DataFrameSnapshot:
    """Stores a snapshot of a DataFrame at a specific point"""

    def __init__(self, df_id: str, name: str, df: pd.DataFrame, context: str):
        self.df_id = df_id
        self.name = name
        self.context = context  # Description of where this came from
        self.shape = df.shape
        self.columns = list(df.columns)
        self.timestamp = datetime.now()
        # Store actual data
        self.data = df.copy()

    def to_dict(self):
        return {
            'df_id': self.df_id,
            'name': self.name,
            'context': self.context,
            'shape': self.shape,
            'columns': self.columns,
            'timestamp': self.timestamp.isoformat()
        }


class CalculationTracer:
    """Traces mathematical calculations in pandas DataFrames"""

    def __init__(self):
        self.calculations: Dict[Tuple[str, str], ColumnCalculation] = {}  # (df_id, col) -> ColumnCalculation
        self.dataframes: Dict[str, DataFrameSnapshot] = {}  # df_id -> DataFrameSnapshot
        self.df_counter = 0
        self.enabled = False
        self.original_methods = {}
        self._in_operation = False  # Prevent recursion

    def generate_df_id(self, prefix: str = "df") -> str:
        """Generate unique ID for a DataFrame"""
        self.df_counter += 1
        return f"{prefix}_{self.df_counter:04d}"

    def get_df_id(self, df: pd.DataFrame) -> Optional[str]:
        """Get the ID of a tracked DataFrame"""
        if hasattr(df, '_calc_tracer_id'):
            return df._calc_tracer_id
        return None

    def set_df_id(self, df: pd.DataFrame, df_id: str):
        """Set the tracer ID on a DataFrame"""
        df._calc_tracer_id = df_id

    def snapshot_dataframe(self, df: pd.DataFrame, name: str, context: str) -> str:
        """Take a snapshot of a DataFrame"""
        df_id = self.generate_df_id(name)
        snapshot = DataFrameSnapshot(df_id, name, df, context)
        self.dataframes[df_id] = snapshot
        self.set_df_id(df, df_id)
        return df_id

    def record_column_calculation(self, df_id: str, column_name: str, formula: str,
                                  source_columns: List[Tuple[str, str]], calc_type: str,
                                  metadata: Dict = None):
        """Record how a column was calculated"""
        calc = ColumnCalculation(df_id, column_name, formula, source_columns, calc_type, metadata)
        self.calculations[(df_id, column_name)] = calc

    def start_tracing(self):
        """Enable calculation tracing"""
        if self.enabled:
            return

        self.enabled = True
        self._patch_dataframe_setitem()
        self._patch_arithmetic_ops()
        self._patch_merge()
        self._patch_groupby()
        self._patch_apply()

        print("🔍 Calculation Tracer enabled - mathematical operations will be tracked")

    def stop_tracing(self):
        """Disable tracing and restore original methods"""
        if not self.enabled:
            return

        # Restore original methods
        for key, (obj, method_name, original) in self.original_methods.items():
            setattr(obj, method_name, original)

        self.original_methods.clear()
        self.enabled = False

        print("⏹️  Calculation Tracer disabled")

    def _save_original_method(self, obj, method_name: str) -> Any:
        """Save original method before patching"""
        key = f"{id(obj)}_{method_name}"
        if key not in self.original_methods:
            original = getattr(obj, method_name)
            self.original_methods[key] = (obj, method_name, original)
            return original
        return self.original_methods[key][2]

    def _extract_source_line(self) -> Optional[str]:
        """Extract the source code line that triggered this operation"""
        try:
            frame = inspect.currentframe()
            # Go up the stack to find the user's code
            for _ in range(10):
                frame = frame.f_back
                if frame is None:
                    break
                filename = frame.f_code.co_filename
                # Skip internal pandas/numpy code
                if 'pandas' not in filename and 'numpy' not in filename and 'tracer.py' not in filename:
                    # Get the source line
                    import linecache
                    line = linecache.getline(filename, frame.f_lineno).strip()
                    if line and '=' in line:
                        return line
        except:
            pass
        return None

    def _parse_formula_from_source(self, source_line: str, df_name: str, col_name: str) -> Optional[str]:
        """Parse a formula from source code line"""
        if not source_line:
            return None

        try:
            # Extract right-hand side of assignment
            if '=' in source_line and '[' in source_line:
                # Find the assignment
                parts = source_line.split('=', 1)
                if len(parts) == 2:
                    rhs = parts[1].strip()
                    # Clean up the formula for display
                    # Remove dataframe references to make it cleaner
                    formula = rhs
                    # Try to make it more readable
                    formula = re.sub(r'\[(["\'])([^\'"]+)\1\]', r'[\2]', formula)  # Simplify column access
                    return formula
        except:
            pass
        return None

    def _patch_dataframe_setitem(self):
        """Patch DataFrame column assignment"""
        original_setitem = self._save_original_method(pd.DataFrame, '__setitem__')
        tracer = self

        def traced_setitem(self, key, value):
            result = original_setitem(self, key, value)

            if tracer.enabled and not tracer._in_operation:
                tracer._in_operation = True
                try:
                    df_id = tracer.get_df_id(self)
                    if not df_id:
                        # This is a new DataFrame or first time we're seeing it
                        df_id = tracer.snapshot_dataframe(self, "dataframe", "column_assignment")

                    # Determine the formula and source columns
                    formula = None
                    source_columns = []
                    calc_type = "assignment"

                    # Get source code to understand the calculation
                    source_line = tracer._extract_source_line()
                    if source_line:
                        formula = tracer._parse_formula_from_source(source_line, "", key)

                    # Analyze the value to determine source columns
                    if isinstance(value, pd.Series):
                        # Check if this series came from operations on other columns
                        if hasattr(value, '_calc_source_cols'):
                            source_columns = value._calc_source_cols
                            if hasattr(value, '_calc_formula'):
                                formula = value._calc_formula
                                calc_type = value._calc_type

                    # If we couldn't determine formula, use a generic description
                    if not formula:
                        if isinstance(value, pd.Series):
                            formula = f"{key} = <Series operation>"
                            calc_type = "series_operation"
                        elif isinstance(value, (int, float, str)):
                            formula = f"{key} = {value}"
                            calc_type = "constant"
                        else:
                            formula = f"{key} = <{type(value).__name__}>"
                            calc_type = "unknown"

                    # Record the calculation
                    tracer.record_column_calculation(
                        df_id, key, formula, source_columns, calc_type,
                        {'source_line': source_line}
                    )

                    # Update snapshot
                    if df_id in tracer.dataframes:
                        tracer.dataframes[df_id].data = self.copy()
                        tracer.dataframes[df_id].columns = list(self.columns)

                finally:
                    tracer._in_operation = False

            return result

        pd.DataFrame.__setitem__ = traced_setitem

    def _patch_arithmetic_ops(self):
        """Patch arithmetic operations on Series"""
        operations = {
            '__mul__': '*',
            '__add__': '+',
            '__sub__': '-',
            '__truediv__': '/',
            '__floordiv__': '//'
        }

        for op_name, op_symbol in operations.items():
            original_op = self._save_original_method(pd.Series, op_name)
            tracer = self

            def make_traced_op(original, symbol):
                def traced_op(self, other):
                    result = original(self, other)

                    if tracer.enabled and isinstance(result, pd.Series):
                        # Track source columns
                        source_cols = []
                        formula_parts = []

                        # Left operand
                        if hasattr(self, 'name') and self.name:
                            source_cols.append((None, str(self.name)))
                            formula_parts.append(f"[{self.name}]")
                        else:
                            formula_parts.append("<series>")

                        formula_parts.append(f" {symbol} ")

                        # Right operand
                        if isinstance(other, pd.Series):
                            if hasattr(other, 'name') and other.name:
                                source_cols.append((None, str(other.name)))
                                formula_parts.append(f"[{other.name}]")
                            else:
                                formula_parts.append("<series>")
                        else:
                            formula_parts.append(str(other))

                        # Attach metadata to the result
                        result._calc_source_cols = source_cols
                        result._calc_formula = ''.join(formula_parts)
                        result._calc_type = "arithmetic"

                    return result
                return traced_op

            setattr(pd.Series, op_name, make_traced_op(original_op, op_symbol))

    def _patch_merge(self):
        """Patch merge operations"""
        original_merge = self._save_original_method(pd.DataFrame, 'merge')
        tracer = self

        def traced_merge(self, right, *args, **kwargs):
            result = original_merge(self, right, *args, **kwargs)

            if tracer.enabled:
                left_id = tracer.get_df_id(self)
                right_id = tracer.get_df_id(right)

                # Create snapshot of result
                result_id = tracer.snapshot_dataframe(result, "merged", "merge_result")

                # Track which columns came from where
                on_cols = kwargs.get('on', [])
                if isinstance(on_cols, str):
                    on_cols = [on_cols]

                # Columns from left
                for col in self.columns:
                    if left_id and col in result.columns:
                        tracer.record_column_calculation(
                            result_id, col, f"{col} (from left)",
                            [(left_id, col)], "merge_left",
                            {'merge_key': on_cols}
                        )

                # Columns from right
                for col in right.columns:
                    if right_id and col in result.columns and col not in self.columns:
                        tracer.record_column_calculation(
                            result_id, col, f"{col} (from right)",
                            [(right_id, col)], "merge_right",
                            {'merge_key': on_cols}
                        )

            return result

        pd.DataFrame.merge = traced_merge

    def _patch_groupby(self):
        """Patch groupby aggregation"""
        try:
            from pandas.core.groupby import DataFrameGroupBy
        except ImportError:
            from pandas.core.groupby.groupby import DataFrameGroupBy

        original_agg = self._save_original_method(DataFrameGroupBy, 'agg')
        tracer = self

        def traced_agg(self, *args, **kwargs):
            result = original_agg(self, *args, **kwargs)

            if tracer.enabled and isinstance(result, pd.DataFrame):
                source_df = self.obj
                source_id = tracer.get_df_id(source_df)

                # Create snapshot
                result_id = tracer.snapshot_dataframe(result, "aggregated", "groupby_agg")

                # Track aggregations
                group_keys = self.keys if hasattr(self, 'keys') else []
                if isinstance(group_keys, str):
                    group_keys = [group_keys]

                agg_dict = args[0] if args else kwargs

                # Record each aggregated column
                for col in result.columns:
                    if col not in group_keys:
                        # Determine the aggregation function
                        if isinstance(agg_dict, dict) and col in agg_dict:
                            agg_func = agg_dict[col]
                        else:
                            agg_func = str(agg_dict)

                        formula = f"{agg_func}([{col}]) grouped by {group_keys}"
                        source_cols = [(source_id, col)] if source_id else []

                        tracer.record_column_calculation(
                            result_id, col, formula, source_cols, "aggregation",
                            {'agg_func': str(agg_func), 'group_keys': list(group_keys)}
                        )

            return result

        DataFrameGroupBy.agg = traced_agg

    def _patch_apply(self):
        """Patch apply operations"""
        original_apply = self._save_original_method(pd.DataFrame, 'apply')
        tracer = self

        def traced_apply(self, func, *args, **kwargs):
            result = original_apply(self, func, *args, **kwargs)

            if tracer.enabled and isinstance(result, pd.Series):
                source_id = tracer.get_df_id(self)
                func_name = getattr(func, '__name__', 'lambda')
                axis = kwargs.get('axis', 0)

                # Attach calculation metadata
                if axis == 1:  # Row-wise operation
                    # All columns are sources
                    source_cols = [(source_id, col) for col in self.columns] if source_id else []
                    formula = f"{func_name}(row)"
                    result._calc_source_cols = source_cols
                    result._calc_formula = formula
                    result._calc_type = "apply_row"

            return result

        pd.DataFrame.apply = traced_apply

    def save_trace(self, filename: str = 'trace_data.pkl'):
        """Save the calculation trace"""
        trace_data = {
            'calculations': {k: v.to_dict() for k, v in self.calculations.items()},
            'dataframes': {k: {'snapshot': v.to_dict(), 'data': v.data}
                          for k, v in self.dataframes.items()}
        }

        with open(filename, 'wb') as f:
            pickle.dump(trace_data, f)

        print(f"✅ Calculation trace saved to {filename}")
        print(f"   Columns tracked: {len(self.calculations)}")
        print(f"   DataFrames captured: {len(self.dataframes)}")

    def get_calculation_graph(self) -> Dict:
        """Build a calculation dependency graph"""
        nodes = []
        edges = []

        # Build nodes for each column calculation
        for (df_id, col_name), calc in self.calculations.items():
            node_id = f"{df_id}_{col_name}"
            nodes.append({
                'id': node_id,
                'df_id': df_id,
                'column': col_name,
                'formula': calc.formula,
                'type': calc.calculation_type
            })

            # Build edges from source columns
            for source_df_id, source_col in calc.source_columns:
                if source_df_id:
                    source_node_id = f"{source_df_id}_{source_col}"
                    edges.append({
                        'source': source_node_id,
                        'target': node_id
                    })

        return {'nodes': nodes, 'edges': edges}

    def trace_value(self, df_id: str, row_idx: int, column: str) -> List[Dict]:
        """Trace how a specific value was calculated"""
        trace_path = []
        visited = set()

        def traverse(current_df_id, current_col, depth=0):
            if depth > 20:  # Prevent infinite loops
                return

            node_key = (current_df_id, current_col)
            if node_key in visited:
                return
            visited.add(node_key)

            # Get the calculation for this column
            calc = self.calculations.get(node_key)

            # Get the value
            value = None
            if current_df_id in self.dataframes:
                df = self.dataframes[current_df_id].data
                if current_col in df.columns and row_idx < len(df):
                    value = df.iloc[row_idx][current_col]

            trace_path.append({
                'depth': depth,
                'df_id': current_df_id,
                'column': current_col,
                'value': value,
                'formula': calc.formula if calc else "<source column>",
                'calc_type': calc.calculation_type if calc else "source"
            })

            # Traverse source columns
            if calc:
                for source_df_id, source_col in calc.source_columns:
                    if source_df_id:
                        traverse(source_df_id, source_col, depth + 1)

        traverse(df_id, column)
        return trace_path


# Global tracer instance
_global_tracer = CalculationTracer()


def get_tracer() -> CalculationTracer:
    """Get the global tracer instance"""
    return _global_tracer


def start_tracing():
    """Start tracing calculations"""
    _global_tracer.start_tracing()


def stop_tracing():
    """Stop tracing calculations"""
    _global_tracer.stop_tracing()


def save_trace(filename: str = 'trace_data.pkl'):
    """Save the trace"""
    _global_tracer.save_trace(filename)


def snapshot_df(df: pd.DataFrame, name: str, context: str = "") -> str:
    """Manually snapshot a DataFrame"""
    return _global_tracer.snapshot_dataframe(df, name, context)


def trace_dataframe(df: pd.DataFrame, row_idx: int = 0, column: str = None) -> str:
    """
    Trace how values in a DataFrame were calculated.

    Parameters:
    -----------
    df : pd.DataFrame
        The DataFrame to trace
    row_idx : int
        Row index to trace (default: 0)
    column : str, optional
        Specific column to trace. If None, traces all columns.

    Returns:
    --------
    str : Formatted trace output
    """
    df_id = _global_tracer.get_df_id(df)
    if not df_id:
        return "❌ This DataFrame is not being traced"

    if row_idx >= len(df):
        return f"❌ Row index {row_idx} out of range (DataFrame has {len(df)} rows)"

    columns_to_trace = [column] if column else list(df.columns)

    output = []
    output.append("=" * 80)
    output.append(f"CALCULATION TRACE FOR ROW {row_idx}")
    output.append("=" * 80)

    for col in columns_to_trace:
        if col not in df.columns:
            output.append(f"\n❌ Column '{col}' not found in DataFrame")
            continue

        output.append(f"\n>>> Tracing column: {col}")
        output.append("-" * 80)

        trace_path = _global_tracer.trace_value(df_id, row_idx, col)

        # Group by depth for better visualization
        by_depth = defaultdict(list)
        for item in trace_path:
            by_depth[item['depth']].append(item)

        max_depth = max(by_depth.keys()) if by_depth else 0

        # Display from deepest (sources) to shallowest (result)
        for depth in sorted(by_depth.keys(), reverse=True):
            items = by_depth[depth]
            indent = "  " * (max_depth - depth)

            for item in items:
                df_name = ""
                if item['df_id'] in _global_tracer.dataframes:
                    df_name = _global_tracer.dataframes[item['df_id']].name

                value_str = f"{item['value']}" if item['value'] is not None else "<N/A>"
                output.append(f"{indent}[{df_name}].{item['column']} = {value_str}")

                if item['formula'] != "<source column>":
                    output.append(f"{indent}  Formula: {item['formula']}")
                    output.append(f"{indent}  Type: {item['calc_type']}")

    output.append("\n" + "=" * 80)
    return "\n".join(output)


class TracedDataFrame(pd.DataFrame):
    """
    A DataFrame wrapper that automatically traces all operations.
    This is a convenience class for easier tracing.
    """

    def __init__(self, data=None, name: str = "dataframe", **kwargs):
        # Initialize the parent DataFrame
        super().__init__(data, **kwargs)

        # Enable tracing if not already enabled
        if not _global_tracer.enabled:
            _global_tracer.start_tracing()

        # Snapshot this DataFrame
        df_id = _global_tracer.snapshot_dataframe(self, name, "TracedDataFrame_init")

        # Mark all initial columns as source columns
        for col in self.columns:
            _global_tracer.record_column_calculation(
                df_id, col, f"{col} (source)", [], "source",
                {'name': name}
            )

    def trace(self, row_idx: int = 0, column: str = None):
        """
        Trace how values in this DataFrame were calculated.

        Parameters:
        -----------
        row_idx : int
            Row index to trace (default: 0)
        column : str, optional
            Specific column to trace. If None, traces all columns.

        Returns:
        --------
        str : Formatted trace output
        """
        df_id = _global_tracer.get_df_id(self)
        if not df_id:
            return "❌ This DataFrame is not being traced"

        if row_idx >= len(self):
            return f"❌ Row index {row_idx} out of range (DataFrame has {len(self)} rows)"

        columns_to_trace = [column] if column else list(self.columns)

        output = []
        output.append("=" * 80)
        output.append(f"CALCULATION TRACE FOR ROW {row_idx}")
        output.append("=" * 80)

        for col in columns_to_trace:
            if col not in self.columns:
                output.append(f"\n❌ Column '{col}' not found in DataFrame")
                continue

            output.append(f"\n>>> Tracing column: {col}")
            output.append("-" * 80)

            trace_path = _global_tracer.trace_value(df_id, row_idx, col)

            # Group by depth for better visualization
            by_depth = defaultdict(list)
            for item in trace_path:
                by_depth[item['depth']].append(item)

            max_depth = max(by_depth.keys()) if by_depth else 0

            # Display from deepest (sources) to shallowest (result)
            for depth in sorted(by_depth.keys(), reverse=True):
                items = by_depth[depth]
                indent = "  " * (max_depth - depth)

                for item in items:
                    df_name = ""
                    if item['df_id'] in _global_tracer.dataframes:
                        df_name = _global_tracer.dataframes[item['df_id']].name

                    value_str = f"{item['value']}" if item['value'] is not None else "<N/A>"
                    output.append(f"{indent}[{df_name}].{item['column']} = {value_str}")

                    if item['formula'] != "<source column>":
                        output.append(f"{indent}  Formula: {item['formula']}")
                        output.append(f"{indent}  Type: {item['calc_type']}")

        output.append("\n" + "=" * 80)
        return "\n".join(output)

    @property
    def _constructor(self):
        """Ensure that operations on TracedDataFrame return regular DataFrame"""
        # Return regular DataFrame to avoid recursion issues
        return pd.DataFrame

    @property
    def _constructor_sliced(self):
        """Return Series for slicing operations"""
        return pd.Series
