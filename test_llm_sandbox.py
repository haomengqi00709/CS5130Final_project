"""
Testing script to compare Rule-Based vs LLM-Based NL2Pandas
Tests how well Qwen 3.0 8B performs as a pandas expert in the sandbox
"""
import pandas as pd
from data_processor import DataProcessor
from nl2pandas import NL2PandasInterpreter
from nl2pandas_llm import NL2PandasLLM, compare_with_rule_based
from sandbox import SecureSandbox
import time


def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_result(label, data, max_lines=10):
    """Print results in a formatted way"""
    print(f"\n{label}:")
    print("-" * 80)
    if isinstance(data, pd.DataFrame):
        print(data.head(max_lines).to_string())
        if len(data) > max_lines:
            print(f"\n... ({len(data)} total rows)")
    elif isinstance(data, pd.Series):
        print(data.head(max_lines).to_string())
        if len(data) > max_lines:
            print(f"\n... ({len(data)} total items)")
    else:
        print(data)


def test_single_query(df, query, verbose=True):
    """
    Test a single query with both approaches.

    Args:
        df: DataFrame to analyze
        query: Natural language query
        verbose: If True, print detailed output

    Returns:
        dict: Comparison results
    """
    if verbose:
        print_header(f"QUERY: {query}")

    # Rule-based approach
    if verbose:
        print("\n🔧 RULE-BASED APPROACH")
        print("-" * 80)

    start_time = time.time()
    rule_interpreter = NL2PandasInterpreter(df)
    rule_code, rule_desc, rule_plot = rule_interpreter.parse_query(query)
    rule_parse_time = time.time() - start_time

    if verbose:
        print(f"Parse Time: {rule_parse_time:.4f}s")
        print(f"Description: {rule_desc}")
        print(f"\nGenerated Code:\n{rule_code}")

    # Execute rule-based code
    start_time = time.time()
    sandbox = SecureSandbox(df)
    rule_success, rule_result, rule_error = sandbox.execute(rule_code)
    rule_exec_time = time.time() - start_time

    if verbose:
        print(f"\nExecution Time: {rule_exec_time:.4f}s")
        print(f"Success: {rule_success}")
        if rule_success:
            print_result("Result", rule_result, max_lines=5)
        else:
            print(f"Error: {rule_error}")

    # LLM-based approach
    if verbose:
        print("\n\n🤖 LLM-BASED APPROACH (Qwen 3.0 8B)")
        print("-" * 80)

    start_time = time.time()
    llm_interpreter = NL2PandasLLM(df)

    # Check connection first
    conn_success, conn_msg = llm_interpreter.test_connection()
    if not conn_success:
        if verbose:
            print(f"❌ {conn_msg}")
        return {
            'query': query,
            'rule_based': {'success': rule_success, 'time': rule_parse_time + rule_exec_time},
            'llm_based': {'success': False, 'error': conn_msg, 'time': 0}
        }

    llm_code, llm_desc, llm_plot, raw_output = llm_interpreter.parse_query(query)
    llm_parse_time = time.time() - start_time

    if verbose:
        print(f"Parse Time: {llm_parse_time:.4f}s")
        print(f"Description: {llm_desc}")
        print(f"\nGenerated Code:\n{llm_code}")

    # Execute LLM-generated code
    start_time = time.time()
    llm_success, llm_result, llm_error = sandbox.execute(llm_code)
    llm_exec_time = time.time() - start_time

    if verbose:
        print(f"\nExecution Time: {llm_exec_time:.4f}s")
        print(f"Success: {llm_success}")
        if llm_success:
            print_result("Result", llm_result, max_lines=5)
        else:
            print(f"Error: {llm_error}")

        # Show raw LLM output if there was an error
        if not llm_success:
            print(f"\nRaw LLM Output:\n{raw_output[:500]}...")

    # Comparison summary
    if verbose:
        print("\n\n📊 COMPARISON SUMMARY")
        print("-" * 80)
        print(f"Rule-Based: {'✅ SUCCESS' if rule_success else '❌ FAILED'} | "
              f"Total Time: {rule_parse_time + rule_exec_time:.4f}s")
        print(f"LLM-Based:  {'✅ SUCCESS' if llm_success else '❌ FAILED'} | "
              f"Total Time: {llm_parse_time + llm_exec_time:.4f}s")

        if rule_success and llm_success:
            # Try to compare results
            if isinstance(rule_result, type(llm_result)):
                print("\n🔍 Results Match: Checking...")
                try:
                    if isinstance(rule_result, pd.DataFrame):
                        if rule_result.equals(llm_result):
                            print("✅ Results are identical!")
                        else:
                            print("⚠️  Results differ slightly")
                    elif isinstance(rule_result, pd.Series):
                        if rule_result.equals(llm_result):
                            print("✅ Results are identical!")
                        else:
                            print("⚠️  Results differ slightly")
                except Exception:
                    print("❓ Could not compare results")

    return {
        'query': query,
        'rule_based': {
            'success': rule_success,
            'code': rule_code,
            'parse_time': rule_parse_time,
            'exec_time': rule_exec_time,
            'total_time': rule_parse_time + rule_exec_time,
            'result': rule_result if rule_success else rule_error
        },
        'llm_based': {
            'success': llm_success,
            'code': llm_code,
            'parse_time': llm_parse_time,
            'exec_time': llm_exec_time,
            'total_time': llm_parse_time + llm_exec_time,
            'result': llm_result if llm_success else llm_error,
            'raw_output': raw_output
        }
    }


def run_benchmark_suite(df):
    """
    Run a comprehensive benchmark of queries.

    Args:
        df: DataFrame to test with

    Returns:
        list: Results for all queries
    """
    print_header("LLM SANDBOX BENCHMARK SUITE")
    print("Testing Qwen 3.0 8B as a Pandas Expert")
    print(f"Dataset: {df.shape[0]} rows, {df.shape[1]} columns")

    # Define test queries
    queries = [
        # Simple queries (rule-based should handle these)
        "Show me top 5 categories by sales",
        "What is the average sales by region?",
        "Count the number of orders by segment",
        "Show me the distribution of sales",

        # Medium complexity (where LLM might shine)
        "Show me categories with sales above the median",
        "What are the top 3 regions by average sales?",
        "Find products with sales in the top 10%",

        # Complex queries (rule-based will likely fail)
        "Show me the difference between max and min sales for each category",
        "Calculate the coefficient of variation for sales by region",
        "Find categories where the sales range is greater than 1000",
    ]

    results = []

    for i, query in enumerate(queries, 1):
        print(f"\n\n{'#' * 80}")
        print(f"TEST {i}/{len(queries)}")
        result = test_single_query(df, query, verbose=True)
        results.append(result)

        # Pause between queries to avoid overwhelming the LLM
        if i < len(queries):
            print("\n⏳ Waiting 2 seconds before next query...")
            time.sleep(2)

    # Final summary
    print_header("FINAL BENCHMARK SUMMARY")

    rule_success = sum(1 for r in results if r['rule_based']['success'])
    llm_success = sum(1 for r in results if r['llm_based']['success'])

    rule_avg_time = sum(r['rule_based']['total_time'] for r in results) / len(results)
    llm_avg_time = sum(r['llm_based']['total_time'] for r in results if r['llm_based']['success']) / max(llm_success, 1)

    print(f"\nTotal Queries: {len(queries)}")
    print(f"\nRule-Based Approach:")
    print(f"  Success Rate: {rule_success}/{len(queries)} ({rule_success/len(queries)*100:.1f}%)")
    print(f"  Avg Time: {rule_avg_time:.4f}s")

    print(f"\nLLM-Based Approach:")
    print(f"  Success Rate: {llm_success}/{len(queries)} ({llm_success/len(queries)*100:.1f}%)")
    print(f"  Avg Time: {llm_avg_time:.4f}s")

    print(f"\n🏆 Winner: ", end="")
    if llm_success > rule_success:
        print("LLM (handles more complex queries)")
    elif rule_success > llm_success:
        print("Rule-Based (more reliable)")
    else:
        print("TIE (equal success rate)")

    if llm_success > 0:
        print(f"\n💡 Insight: LLM added {llm_success - rule_success} successful queries beyond rule-based")

    return results


def interactive_mode(df):
    """
    Interactive testing mode - keep asking queries.

    Args:
        df: DataFrame to analyze
    """
    print_header("INTERACTIVE LLM TESTING MODE")
    print("Compare Rule-Based vs LLM approaches in real-time")
    print("Type 'quit' to exit\n")

    # Test connection first
    llm = NL2PandasLLM(df)
    success, msg = llm.test_connection()
    print(f"Connection Status: {msg}\n")

    if not success:
        print("❌ Cannot proceed without Ollama connection")
        return

    while True:
        query = input("\n💬 Enter your query: ").strip()

        if query.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break

        if not query:
            continue

        test_single_query(df, query, verbose=True)


if __name__ == "__main__":
    print_header("LLM SANDBOX TESTING TOOL")
    print("Test Qwen 3.0 8B as a Pandas Expert")
    print("\nMake sure Ollama is running:")
    print("  1. Start Ollama: ollama serve")
    print("  2. Pull model: ollama pull qwen2.5:8b")

    # Load data
    print("\n📁 Loading dataset...")
    dp = DataProcessor()
    success, msg, info = dp.load_data('data/sample1.csv')

    if not success:
        print(f"❌ Error loading data: {msg}")
        exit(1)

    print(f"✅ Loaded: {info['shape'][0]} rows, {info['shape'][1]} columns")

    # Menu
    while True:
        print("\n" + "=" * 80)
        print("Choose a testing mode:")
        print("  1. Run full benchmark suite (10 queries)")
        print("  2. Interactive mode (ask your own queries)")
        print("  3. Quick single test")
        print("  4. Quit")
        print("=" * 80)

        choice = input("\nYour choice (1-4): ").strip()

        if choice == '1':
            run_benchmark_suite(dp.df)

        elif choice == '2':
            interactive_mode(dp.df)

        elif choice == '3':
            query = input("\nEnter a query: ").strip()
            if query:
                test_single_query(dp.df, query, verbose=True)

        elif choice == '4':
            print("\n👋 Goodbye!")
            break

        else:
            print("❌ Invalid choice")
