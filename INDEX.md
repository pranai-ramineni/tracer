# Pandas Tracer - Navigation Index

## 🚀 Getting Started

**New to Pandas Tracer?** Start here:

1. **[QUICKSTART.md](QUICKSTART.md)** ⚡ (5 minutes)
   - Installation in 30 seconds
   - Run demo in 1 minute
   - Basic usage in 2 minutes

2. **[README.md](README.md)** 📖 (15 minutes)
   - What is Pandas Tracer?
   - How does it work?
   - Complete feature overview
   - Detailed examples

3. **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** 🏗️ (10 minutes)
   - Technical architecture
   - Design decisions
   - Implementation details

## 📚 Documentation

### Quick Reference
- **Installation**: See [QUICKSTART.md](QUICKSTART.md#installation-30-seconds)
- **Basic Usage**: See [README.md](README.md#usage)
- **API Reference**: See [README.md](README.md#advanced-usage)

### Detailed Guides
- **12 Usage Examples**: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)
- **Troubleshooting**: [README.md](README.md#troubleshooting)
- **Advanced Features**: [README.md](README.md#advanced-usage)

## 💻 Code Files

### Core Components
| File | Description | Use When |
|------|-------------|----------|
| `tracer.py` | Core tracing engine | Extending functionality |
| `visualizer.py` | Streamlit UI | Customizing visualization |
| `sample_ppnr_model.py` | Example PPNR model | Learning from example |

### Runnable Scripts
| File | Description | Command |
|------|-------------|---------|
| `simple_demo.py` | Quick demo | `python3 simple_demo.py` |
| `run_traced_model.py` | Full PPNR demo | `python3 run_traced_model.py` |
| `validate_code.py` | Code validator | `python3 validate_code.py` |

### Configuration
| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies |
| `.gitignore` | Git ignore rules |

## 🎯 Common Tasks

### I want to...

#### ...get started quickly
→ [QUICKSTART.md](QUICKSTART.md)

#### ...understand what Pandas Tracer does
→ [README.md](README.md#what-problem-does-this-solve)

#### ...see examples
→ [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)

#### ...use it with my code
→ [README.md](README.md#usage) or [QUICKSTART.md](QUICKSTART.md#use-with-your-own-code-2-minutes)

#### ...understand how it works
→ [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#technical-architecture)

#### ...customize the visualization
→ Edit `visualizer.py`, see [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#2-visualizer-visualizerpy)

#### ...extend the tracer
→ See `tracer.py`, look at `_patch_*` methods

#### ...debug a specific calculation
→ [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-6-debug-a-specific-calculation)

#### ...trace row-level lineage
→ [README.md](README.md#row-level-lineage) or [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-9-row-level-debugging)

#### ...create an audit trail
→ [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-7-audit-trail-for-compliance)

#### ...troubleshoot issues
→ [README.md](README.md#troubleshooting)

## 📖 Learning Path

### Beginner Path
1. Read [QUICKSTART.md](QUICKSTART.md)
2. Run `simple_demo.py`
3. Explore visualizer
4. Try with your own code
5. Read [README.md](README.md)

### Intermediate Path
1. Complete Beginner Path
2. Read [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)
3. Try examples 1-6
4. Customize `visualizer.py`
5. Read [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)

### Advanced Path
1. Complete Intermediate Path
2. Read `tracer.py` source code
3. Try examples 7-12
4. Extend tracer with custom operations
5. Integrate with your workflow

## 🔍 By Topic

### Tracing
- Basic tracing: [QUICKSTART.md](QUICKSTART.md#use-with-your-own-code-2-minutes)
- Selective tracing: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-3-selective-tracing)
- Programmatic access: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-5-programmatic-analysis)

### Visualization
- Using the visualizer: [README.md](README.md#the-visualizer-visualizerpy)
- Computation graph: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#the-visualization-flow)
- Customization: `visualizer.py`

### Debugging
- Debug calculations: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-6-debug-a-specific-calculation)
- Row-level tracing: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-9-row-level-debugging)
- Value lineage: [README.md](README.md#row-level-lineage)

### Integration
- Existing code: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-10-integration-with-existing-code)
- Multiple sessions: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-4-multiple-trace-sessions)
- Export: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-12-export-to-documentation)

## 📊 Examples by Use Case

### Financial Modeling
- PPNR Model: `sample_ppnr_model.py`
- Stress Testing: [README.md](README.md#financial-modeling)
- Compliance: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-7-audit-trail-for-compliance)

### Data Pipelines
- ETL debugging: [README.md](README.md#data-pipeline-debugging)
- Multi-step processing: `sample_ppnr_model.py`

### Model Validation
- Audit trails: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-7-audit-trail-for-compliance)
- Comparison: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-8-compare-two-runs)

## 🛠️ Technical Reference

### Architecture
- Overview: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#technical-architecture)
- Tracer design: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#1-tracer-tracerpy)
- Visualizer design: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#2-visualizer-visualizerpy)

### Implementation
- Monkey patching: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#monkey-patching-strategy)
- Row lineage: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#row-lineage-tracking)
- Graph visualization: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#graph-visualization)

### Performance
- Characteristics: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#performance-characteristics)
- Best practices: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#performance-considerations)

## 🎓 Tutorials

### Tutorial 1: First Trace (5 min)
1. Install: `pip install -r requirements.txt`
2. Run: `python3 simple_demo.py`
3. Visualize: `streamlit run visualizer.py`
4. Explore the graph

### Tutorial 2: Trace Your Code (10 min)
1. Add tracing to your code (see [QUICKSTART.md](QUICKSTART.md))
2. Run your code
3. Open visualizer
4. Find an operation
5. Trace a value

### Tutorial 3: Debug a Bug (15 min)
1. Create test case with bug
2. Add tracing
3. Run and save trace
4. Open visualizer
5. Identify incorrect value
6. Trace backwards
7. Find source of error

### Tutorial 4: Create Audit Trail (20 min)
1. Trace your model
2. Use programmatic access
3. Export to JSON/Markdown
4. Generate report
5. See [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md#example-12-export-to-documentation)

## 🔗 Quick Links

### Most Useful
- [Quick Start](QUICKSTART.md)
- [Usage Examples](USAGE_EXAMPLES.md)
- [Troubleshooting](README.md#troubleshooting)

### Most Popular Examples
- [Example 1: Basic Tracing](USAGE_EXAMPLES.md#example-1-basic-tracing)
- [Example 6: Debug Calculation](USAGE_EXAMPLES.md#example-6-debug-a-specific-calculation)
- [Example 9: Row-Level Debug](USAGE_EXAMPLES.md#example-9-row-level-debugging)

### Documentation
- [README.md](README.md) - Main documentation
- [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) - Technical details
- [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) - 12 examples

## 📞 Help & Support

### Having issues?
1. Check [Troubleshooting](README.md#troubleshooting)
2. Validate code: `python3 validate_code.py`
3. Try simple demo first
4. Check error messages

### Want to contribute?
- See [README.md](README.md#contributing)
- Read source code
- Submit pull requests

### Want to extend?
- See [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md#potential-enhancements)
- Study `tracer.py`
- Add custom operations

## 📄 File Summary

| File | Lines | Purpose | Read When |
|------|-------|---------|-----------|
| INDEX.md | ~200 | Navigation | Starting |
| QUICKSTART.md | ~150 | Quick start | First time |
| README.md | ~400 | Main docs | Learning |
| PROJECT_OVERVIEW.md | ~400 | Tech details | Understanding |
| USAGE_EXAMPLES.md | ~400 | Examples | Using |
| tracer.py | ~600 | Core engine | Extending |
| visualizer.py | ~500 | UI | Customizing |
| sample_ppnr_model.py | ~150 | Example | Learning |

## 🎯 Your Current Goal?

**Choose your path:**

- [ ] **Just starting?** → [QUICKSTART.md](QUICKSTART.md)
- [ ] **Want to learn?** → [README.md](README.md)
- [ ] **Need examples?** → [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)
- [ ] **Want details?** → [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
- [ ] **Ready to code?** → Run `simple_demo.py`

---

**Welcome to Pandas Tracer! Pick a link above and get started.** 🚀
