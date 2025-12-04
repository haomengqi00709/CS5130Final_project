# Quick LLM Testing Guide

## Setup (5 minutes)

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Pull model (one-time, ~4.7GB)
ollama pull qwen2.5:8b

# Terminal 3: Run tests
python3 test_llm_sandbox.py
```

## Test Modes

### Mode 1: Full Benchmark
Tests 10 queries from simple to complex. Shows success rates and performance.

**Expected Results:**
- Rule-based: Fast (0.01s), 50-60% success rate
- LLM: Slower (1-3s), 70-80% success rate on complex queries

### Mode 2: Interactive
Ask your own questions in real-time.

**Try these:**
```
Simple:
- Show me top 10 categories by sales
- What is the average sales by region?

Medium:
- Show categories with sales above the median
- Find top 3 regions by average sales

Complex:
- Calculate coefficient of variation for sales
- Show difference between max and min sales per category
```

### Mode 3: Quick Test
Single query test for rapid iteration.

## What Success Looks Like

**✅ Good LLM Response:**
```python
# Query: "Show categories with sales above median"
median_sales = df['Sales'].median()
result = df[df['Sales'] > median_sales][['Category', 'Sales']]
```

**❌ Poor LLM Response:**
```python
# Query: "Show categories with sales above median"
import numpy as np  # ❌ No imports allowed
result = df[df.Sales > df.Sales.median()]  # ❌ Wrong syntax
```

## Key Metrics

| Metric | Rule-Based | LLM (8B) |
|--------|-----------|----------|
| Parse Speed | ⚡ 0.01s | 🐌 1-3s |
| Simple Queries | ✅ 90% | ✅ 85% |
| Complex Queries | ❌ 30% | ✅ 70% |
| Code Quality | 📋 Template | 🎨 Creative |

## Troubleshooting

**"Cannot connect to Ollama"**
→ Run `ollama serve` in another terminal

**"Model not found"**
→ Run `ollama pull qwen2.5:8b`

**LLM generates imports**
→ Expected! Sandbox will block them safely

**Slow responses (>10s)**
→ Normal for first query (model loading)
→ Try smaller model: `qwen2.5:3b`

## Alternative Models

Edit `nl2pandas_llm.py` line 45 to try:

```python
# Faster but less capable
model_name="qwen2.5:3b"

# Better for code
model_name="codellama:7b"
model_name="deepseek-coder:6.7b"

# More capable (needs more VRAM)
model_name="qwen2.5:14b"
```

## Expected Benchmark Results

**Your Qwen 8B should:**
- ✅ Handle 80%+ of simple aggregations correctly
- ✅ Understand median, percentile, groupby operations
- ⚠️  Sometimes struggle with multi-step logic
- ❌ May fail on very complex statistical operations

**Better than rule-based on:**
- Flexible filtering (above/below thresholds)
- Statistical calculations
- Multi-column operations

**Worse than rule-based on:**
- Speed (10-100x slower)
- Consistency (more variability)
- Edge cases (sometimes creative = wrong)

## Recording Results

For your report, capture:
1. Success rate comparison
2. Example complex query that LLM handled
3. Performance metrics
4. Screenshots of side-by-side output

## Quick Commands

```bash
# Test connection only
python3 -c "from nl2pandas_llm import NL2PandasLLM; import pandas as pd; llm = NL2PandasLLM(pd.DataFrame()); print(llm.test_connection())"

# Test single query
python3 test_llm_sandbox.py  # choose option 3

# Full benchmark
python3 test_llm_sandbox.py  # choose option 1

# Interactive exploration
python3 test_llm_sandbox.py  # choose option 2
```

## For Your Report

**What to highlight:**
- 📊 Architecture demonstrates LLM integration best practices
- 🔒 Security maintained even with generated code
- 📈 Quantitative evaluation methodology
- 🎯 Understanding of 8B model capabilities/limits

**Honest assessment:**
- LLM adds flexibility but at cost of speed
- Good for complex queries, overkill for simple ones
- Production system would need hybrid approach
- 8B model is impressive but not perfect

---

**Ready?** Run `python3 test_llm_sandbox.py` and see how well Qwen performs! 🚀
