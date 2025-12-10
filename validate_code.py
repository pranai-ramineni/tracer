"""
Validate the code structure without running full demo
"""
import ast
import sys


def validate_python_file(filename):
    """Check if a Python file has valid syntax"""
    try:
        with open(filename, 'r') as f:
            code = f.read()
        ast.parse(code)
        print(f"✅ {filename}: Valid Python syntax")
        return True
    except SyntaxError as e:
        print(f"❌ {filename}: Syntax error at line {e.lineno}: {e.msg}")
        return False
    except Exception as e:
        print(f"❌ {filename}: Error - {e}")
        return False


def main():
    """Validate all Python files"""
    files = [
        'sample_ppnr_model.py',
        'tracer.py',
        'visualizer.py',
        'run_traced_model.py',
        'simple_demo.py'
    ]

    print("="*60)
    print("VALIDATING CODE STRUCTURE")
    print("="*60)
    print()

    all_valid = True
    for filename in files:
        if not validate_python_file(filename):
            all_valid = False

    print()
    print("="*60)
    if all_valid:
        print("✅ All files have valid Python syntax!")
        print()
        print("Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run demo: python simple_demo.py")
        print("3. Visualize: streamlit run visualizer.py")
    else:
        print("❌ Some files have errors - please fix them")
        sys.exit(1)
    print("="*60)


if __name__ == "__main__":
    main()
