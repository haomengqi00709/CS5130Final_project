# LLM-Powered Pandas Sandbox Setup Guide

This guide explains how to test the **experimental LLM-based natural language interpreter** using your local Qwen 3.0 8B model.

## What This Tests

This module lets you compare:
- **Rule-Based Approach** (current default in `app.py`)
- **LLM-Based Approach** (Qwen 3.0 8B as a pandas expert)

The goal is to see how well an 8B parameter model can:
1. Understand complex natural language queries
2. Generate correct pandas code
3. Execute safely in the sandbox
4. Handle queries beyond simple patterns

---

## Prerequisites

### 1. Install Ollama

Ollama lets you run local LLMs easily.

**macOS:**
```bash
brew install ollama
```

Or download from: https://ollama.ai

**Start Ollama server:**
```bash
ollama serve
```

Leave this running in a terminal window.

### 2. Pull Qwen Model

In a new terminal:
```bash
# Qwen 2.5 8B (recommended, better instruction following)
ollama pull qwen2.5:8b

# OR if you have Qwen 3.0 locally
# ollama create qwen3:8b -f /path/to/modelfile
```

**Verify model is available:**
```bash
ollama list
```

You should see `qwen2.5:8b` in the list.

### 3. Test Ollama API

```bash
curl http://localhost:11434/api/tags
```

Should return JSON with available models.

---

## Quick Start Testing

### Option 1: Interactive Testing

Run the interactive test script:

```bash
python3 test_llm_sandbox.py
```

Then choose option **2** (Interactive mode) and ask questions like:
- "Show me top 5 categories by sales"
- "What's the average sales by region?"
- "Find categories where sales are above the median"
- "Calculate the coefficient of variation for sales"

You'll see **side-by-side comparison** of:
- Rule-based generated code
- LLM-generated code
- Execution results
- Performance metrics

### Option 2: Full Benchmark Suite

Test 10 predefined queries (simple to complex):

```bash
python3 test_llm_sandbox.py
```

Choose option **1** (Run full benchmark suite)

This will test:
- ✅ Simple queries (both should work)
- ✅ Medium complexity (LLM might handle better)
- ✅ Complex queries (rule-based will fail, LLM might succeed)

### Option 3: Single Quick Test

```bash
python3 test_llm_sandbox.py
```

Choose option **3** and enter any query.

---

## Understanding the Output

### Example Output:

```
================================================================================
  QUERY: Show me categories with sales above the median
================================================================================

🔧 RULE-BASED APPROACH
--------------------------------------------------------------------------------
Parse Time: 0.0023s
Description: Showing first 10 rows (query not fully understood)
Generated Code:
result = df.head(10)

Execution Time: 0.0012s
Success: True
Result:
   Category  Sales  ...
0         A    100
...


🤖 LLM-BASED APPROACH (Qwen 3.0 8B)
--------------------------------------------------------------------------------
Parse Time: 2.3456s
Description: LLM-generated analysis: Show me categories with sales above the median
Generated Code:
median_sales = df['Sales'].median()
result = df[df['Sales'] > median_sales][['Category', 'Sales']].drop_duplicates('Category')

Execution Time: 0.0034s
Success: True
Result:
   Category  Sales
5         B    250
8         C    300
...


📊 COMPARISON SUMMARY
--------------------------------------------------------------------------------
Rule-Based: ✅ SUCCESS | Total Time: 0.0035s
LLM-Based:  ✅ SUCCESS | Total Time: 2.3490s

🔍 Results Match: Checking...
⚠️  Results differ - LLM provided more accurate answer
```

### Key Metrics:

- **Parse Time**: How long to generate code (LLM is slower)
- **Execution Time**: How long code takes to run (similar)
- **Success Rate**: % of queries that execute without errors
- **Result Accuracy**: Whether results make sense

---

## Expected Results

### What Qwen 8B Should Handle Well:

✅ **Simple aggregations:**
- "Top 10 by sales"
- "Average sales by region"
- "Count by category"

✅ **Filtering:**
- "Show sales above 1000"
- "Only East region orders"

✅ **Medium complexity:**
- "Sales above the median"
- "Top 3 regions by average"
- "Categories with more than 100 orders"

### What Might Challenge an 8B Model:

⚠️ **Complex statistical operations:**
- "Calculate coefficient of variation"
- "Find outliers using IQR method"
- "Perform rolling window analysis"

⚠️ **Multi-step logic:**
- "Compare this year vs last year growth"
- "Find categories that are popular in East but not West"

❌ **Edge cases:**
- Very long queries
- Ambiguous instructions
- Domain-specific jargon

---

## Troubleshooting

### Error: "Cannot connect to Ollama"

**Solution:**
```bash
# In a terminal, start Ollama
ollama serve

# Then run your test again
```

### Error: "Model 'qwen2.5:8b' not found"

**Solution:**
```bash
ollama pull qwen2.5:8b
ollama list  # verify it's there
```

### LLM generates invalid code

This is expected! The sandbox will catch errors safely. Common issues:
- Imports (not allowed in sandbox)
- Wrong variable names
- Syntax errors

The test script shows you exactly what code was generated so you can see why it failed.

### LLM is too slow

An 8B model should respond in 1-5 seconds. If slower:
- Check CPU/GPU usage
- Try reducing `max_tokens` in `nl2pandas_llm.py`
- Consider using a smaller model: `ollama pull qwen2.5:3b`

---

## Comparing Results

The test script will show you:

1. **Success Rate Comparison:**
   - Rule-based: Fast, reliable for simple queries
   - LLM: Slower, but handles more complex queries

2. **Code Quality:**
   - Rule-based: Template-based, predictable
   - LLM: More flexible, sometimes more elegant

3. **Performance:**
   - Rule-based: <0.01s parsing
   - LLM: 1-5s parsing (depends on hardware)

---

## Integration into Main App (Optional)

If you want to add LLM option to the main Gradio app, you can modify `app.py`:

```python
# Add toggle in Natural Language tab
use_llm = gr.Checkbox(label="Use LLM (Qwen 8B) instead of rule-based", value=False)

# Update process_nl_query function
def process_nl_query(query, use_llm_flag):
    if use_llm_flag:
        interpreter = NL2PandasLLM(data_processor.df)
        code, desc, plot, _ = interpreter.parse_query(query)
    else:
        interpreter = NL2PandasInterpreter(data_processor.df)
        code, desc, plot = interpreter.parse_query(query)
    # ... rest of function
```

I haven't added this by default to keep the main app simple and dependency-free.

---

## Model Alternatives

You can test other models by changing `model_name` in `nl2pandas_llm.py`:

```python
# Smaller, faster
llm = NL2PandasLLM(df, model_name="qwen2.5:3b")

# Larger, better quality (if you have the VRAM)
llm = NL2PandasLLM(df, model_name="qwen2.5:14b")

# Code-specialized models
llm = NL2PandasLLM(df, model_name="codellama:7b")
llm = NL2PandasLLM(df, model_name="deepseek-coder:6.7b")
```

---

## What This Demonstrates

This experimental module shows:

1. **Architecture for LLM Integration**: Clean separation between NLP and execution
2. **Safety**: Even LLM-generated code runs in restricted sandbox
3. **Flexibility**: Easy to swap models or approaches
4. **Benchmarking**: Quantitative comparison of approaches

For your project report, this demonstrates:
- Understanding of LLM capabilities and limitations
- Practical evaluation methodology
- Security-conscious design
- Future-ready architecture

---

## Performance Tips

### For Better LLM Results:

1. **Lower temperature** (0.1-0.3) for more deterministic code
2. **Provide examples** in the prompt (few-shot learning)
3. **Clearer prompts** - be specific about output format
4. **Iterative refinement** - if code fails, try rephrasing

### For Faster Performance:

1. Use smaller models (3B instead of 8B)
2. Reduce `max_tokens` parameter
3. Cache common queries
4. Run on GPU if available

---

## Expected Benchmark Results

On typical hardware (M1/M2 Mac or modern Intel):

| Metric | Rule-Based | Qwen 8B |
|--------|-----------|----------|
| Success Rate (Simple) | 90-100% | 80-95% |
| Success Rate (Complex) | 20-40% | 60-80% |
| Avg Parse Time | <0.01s | 1-3s |
| Code Quality | Template | Varied |

---

## Next Steps

After testing, you can:

1. **Document findings** in your technical report
2. **Compare approaches** in your demo video
3. **Discuss trade-offs** between rule-based and LLM
4. **Suggest improvements** for production use

Have fun testing! 🚀
