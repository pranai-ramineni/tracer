#!/bin/bash

echo "============================================================"
echo "PANDAS TRACER - INSTALLATION AND TEST"
echo "============================================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python3 first."
    exit 1
fi

echo "✅ Python3 found: $(python3 --version)"
echo ""

# Test syntax first
echo "Step 1: Testing code syntax..."
python3 test_tracer_basic.py
if [ $? -ne 0 ]; then
    echo "❌ Syntax tests failed"
    exit 1
fi
echo ""

# Install dependencies
echo "Step 2: Installing dependencies..."
echo "Running: pip install -r requirements.txt"
echo ""

pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Installation failed. Please check the error messages above."
    echo ""
    echo "You may need to:"
    echo "  - Upgrade pip: python3 -m pip install --upgrade pip"
    echo "  - Use a virtual environment"
    echo "  - Install system dependencies"
    exit 1
fi

echo ""
echo "✅ Dependencies installed successfully"
echo ""

# Verify imports
echo "Step 3: Verifying imports..."
python3 -c "import pandas, numpy, streamlit, plotly, networkx; print('✅ All imports work')"

if [ $? -ne 0 ]; then
    echo "❌ Import verification failed"
    exit 1
fi

echo ""

# Run simple demo
echo "Step 4: Running simple demo..."
echo "============================================================"
echo ""

python3 simple_demo.py

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Simple demo failed"
    exit 1
fi

echo ""
echo "============================================================"
echo "✅ INSTALLATION AND TESTING COMPLETE!"
echo "============================================================"
echo ""
echo "Next steps:"
echo "  1. Check the trace file created: ls -lh simple_trace.pkl"
echo "  2. Run the visualizer: streamlit run visualizer.py"
echo "  3. Open browser to: http://localhost:8501"
echo "  4. Change trace file to: simple_trace.pkl (if needed)"
echo ""
echo "To run the full PPNR model:"
echo "  python3 run_traced_model.py"
echo ""
echo "Happy tracing! 🔍"
echo ""
