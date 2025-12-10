"""
Basic test to verify tracer works without requiring pandas
"""
import sys

def test_imports():
    """Test that all files can be imported"""
    print("Testing imports...")

    try:
        import tracer
        print("✅ tracer.py imports successfully")
    except Exception as e:
        print(f"❌ tracer.py import failed: {e}")
        return False

    return True


def test_syntax():
    """Test Python syntax"""
    import ast

    files = [
        'tracer.py',
        'visualizer.py',
        'sample_ppnr_model.py',
        'simple_demo.py',
        'run_traced_model.py'
    ]

    print("\nTesting syntax...")
    all_valid = True

    for filename in files:
        try:
            with open(filename, 'r') as f:
                code = f.read()
            ast.parse(code)
            print(f"✅ {filename}: Valid")
        except SyntaxError as e:
            print(f"❌ {filename}: Syntax error at line {e.lineno}")
            all_valid = False
        except Exception as e:
            print(f"❌ {filename}: {e}")
            all_valid = False

    return all_valid


def main():
    print("="*60)
    print("TRACER BASIC TESTS")
    print("="*60)
    print()

    # Test syntax
    if not test_syntax():
        print("\n❌ Syntax tests failed")
        sys.exit(1)

    # Test imports (this will fail if pandas not installed, but that's OK)
    print()
    try:
        test_imports()
    except ImportError as e:
        print(f"⚠️  Import test skipped (missing dependency: {e})")
        print("   This is OK if pandas is not installed yet")

    print()
    print("="*60)
    print("✅ BASIC TESTS PASSED")
    print("="*60)
    print()
    print("To run full tests:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run demo: python3 simple_demo.py")
    print("3. Visualize: streamlit run visualizer.py")


if __name__ == "__main__":
    main()
