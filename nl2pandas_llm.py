"""
Natural Language to Pandas Code Interpreter using Local LLM
This is an OPTIONAL module that uses Qwen 3.0 8B (or other local models via Ollama)
to generate pandas code from natural language queries.

Requirements:
- Ollama installed and running (https://ollama.ai)
- qwen2.5:8b model pulled: ollama pull qwen2.5:8b
"""
import requests
import json
import re
import pandas as pd


class NL2PandasLLM:
    """Converts natural language queries to pandas code using local LLM"""

    def __init__(self, df, model_name="qwen2.5:8b", ollama_url="http://localhost:11434"):
        """
        Initialize LLM-based interpreter.

        Args:
            df: pandas DataFrame to analyze
            model_name: Name of the Ollama model to use
            ollama_url: URL of the Ollama API server
        """
        self.df = df
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.api_endpoint = f"{ollama_url}/api/generate"

        # Get DataFrame metadata for context
        self.columns = list(df.columns)
        self.numeric_columns = list(df.select_dtypes(include=['number']).columns)
        self.categorical_columns = list(df.select_dtypes(include=['object', 'category']).columns)
        self.date_columns = list(df.select_dtypes(include=['datetime64']).columns)

        # Sample data for context
        self.sample_data = df.head(3).to_dict('records')

    def _build_prompt(self, query):
        """
        Build a detailed prompt for the LLM.

        Args:
            query: User's natural language query

        Returns:
            str: Formatted prompt for the LLM
        """
        prompt = f"""You are a pandas expert. Generate ONLY executable Python pandas code to answer the user's question.

DATAFRAME INFORMATION:
- Variable name: df
- Shape: {self.df.shape[0]} rows, {self.df.shape[1]} columns
- Numeric columns: {', '.join(self.numeric_columns)}
- Categorical columns: {', '.join(self.categorical_columns)}
- Date columns: {', '.join(self.date_columns)}

SAMPLE DATA (first 3 rows):
{json.dumps(self.sample_data, indent=2, default=str)}

RULES:
1. Output ONLY Python code, no explanations or markdown
2. Store the result in a variable called 'result'
3. Use only pandas (pd) and numpy (np) - NO imports
4. The DataFrame variable is 'df'
5. For aggregations, use groupby() and appropriate aggregation functions
6. For time-based analysis, use dt accessor for datetime columns
7. Keep code simple and efficient
8. Do NOT include print statements
9. Do NOT include comments

USER QUERY: {query}

Generate pandas code:"""

        return prompt

    def _extract_code(self, llm_response):
        """
        Extract clean Python code from LLM response.

        Args:
            llm_response: Raw response from LLM

        Returns:
            str: Cleaned Python code
        """
        # Remove markdown code blocks if present
        code = llm_response.strip()

        # Remove ```python and ``` markers
        code = re.sub(r'^```python\s*', '', code)
        code = re.sub(r'^```\s*', '', code)
        code = re.sub(r'\s*```$', '', code)

        # Remove any explanatory text before/after code
        lines = code.split('\n')
        code_lines = []
        in_code = False

        for line in lines:
            stripped = line.strip()
            # Skip empty lines at the beginning
            if not in_code and not stripped:
                continue
            # Start collecting code
            if not in_code and (stripped.startswith(('result', 'df', 'import', 'pd.', 'np.'))):
                in_code = True
            if in_code:
                code_lines.append(line)

        code = '\n'.join(code_lines)

        # Ensure 'result' is assigned
        if 'result' not in code:
            code = f"result = {code}"

        return code.strip()

    def parse_query(self, query, temperature=0.1, max_tokens=500):
        """
        Parse natural language query using LLM and generate pandas code.

        Args:
            query: Natural language query string
            temperature: LLM temperature (0.0-1.0, lower is more deterministic)
            max_tokens: Maximum tokens in response

        Returns:
            tuple: (code: str, description: str, plot_type: str or None, raw_response: str)
        """
        try:
            # Build prompt
            prompt = self._build_prompt(query)

            # Call Ollama API
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }

            response = requests.post(
                self.api_endpoint,
                json=payload,
                timeout=30
            )

            if response.status_code != 200:
                return (
                    "result = df.head(10)",
                    f"LLM API Error: {response.status_code}",
                    None,
                    f"Error: {response.text}"
                )

            # Extract response
            llm_output = response.json().get('response', '')

            # Extract and clean code
            code = self._extract_code(llm_output)

            # Determine plot type (simple heuristic)
            plot_type = None
            query_lower = query.lower()
            if 'trend' in query_lower or 'over time' in query_lower:
                plot_type = 'line'
            elif 'distribution' in query_lower or 'histogram' in query_lower:
                plot_type = 'histogram'
            elif any(word in query_lower for word in ['top', 'bottom', 'count', 'category']):
                plot_type = 'bar'

            description = f"LLM-generated analysis: {query}"

            return code, description, plot_type, llm_output

        except requests.exceptions.ConnectionError:
            return (
                "result = df.head(10)",
                "Error: Cannot connect to Ollama. Is it running? Try: ollama serve",
                None,
                "Connection Error"
            )
        except Exception as e:
            return (
                "result = df.head(10)",
                f"Error: {str(e)}",
                None,
                str(e)
            )

    def test_connection(self):
        """
        Test connection to Ollama and check if model is available.

        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            # Test API connection
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)

            if response.status_code != 200:
                return False, f"Ollama API returned status {response.status_code}"

            # Check if our model is available
            models = response.json().get('models', [])
            model_names = [m.get('name', '') for m in models]

            if self.model_name not in model_names:
                available = ', '.join(model_names) if model_names else 'None'
                return False, f"Model '{self.model_name}' not found. Available models: {available}"

            return True, f"Successfully connected to Ollama. Model '{self.model_name}' is ready."

        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to Ollama. Make sure it's running: ollama serve"
        except Exception as e:
            return False, f"Error: {str(e)}"

    def get_model_info(self):
        """Get information about the current model"""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/show",
                json={"name": self.model_name},
                timeout=5
            )

            if response.status_code == 200:
                return response.json()
            return None
        except Exception:
            return None


def compare_with_rule_based(df, query):
    """
    Compare LLM-based and rule-based approaches side by side.

    Args:
        df: DataFrame to analyze
        query: Natural language query

    Returns:
        dict: Comparison results
    """
    from nl2pandas import NL2PandasInterpreter
    from sandbox import SecureSandbox
    import time

    results = {
        'query': query,
        'rule_based': {},
        'llm_based': {}
    }

    # Test rule-based
    start_time = time.time()
    rule_interpreter = NL2PandasInterpreter(df)
    rule_code, rule_desc, rule_plot = rule_interpreter.parse_query(query)
    rule_time = time.time() - start_time

    sandbox = SecureSandbox(df)
    rule_success, rule_result, rule_error = sandbox.execute(rule_code)

    results['rule_based'] = {
        'code': rule_code,
        'description': rule_desc,
        'execution_time': rule_time,
        'success': rule_success,
        'result': rule_result if rule_success else rule_error
    }

    # Test LLM-based
    start_time = time.time()
    llm_interpreter = NL2PandasLLM(df)

    # First check connection
    conn_success, conn_msg = llm_interpreter.test_connection()
    if not conn_success:
        results['llm_based'] = {
            'code': None,
            'description': conn_msg,
            'execution_time': 0,
            'success': False,
            'result': 'Ollama not available'
        }
        return results

    llm_code, llm_desc, llm_plot, raw = llm_interpreter.parse_query(query)
    llm_time = time.time() - start_time

    llm_success, llm_result, llm_error = sandbox.execute(llm_code)

    results['llm_based'] = {
        'code': llm_code,
        'description': llm_desc,
        'execution_time': llm_time,
        'success': llm_success,
        'result': llm_result if llm_success else llm_error,
        'raw_llm_output': raw
    }

    return results


if __name__ == "__main__":
    # Quick test
    print("Testing LLM-based NL2Pandas...")
    print("=" * 60)

    # Create sample data
    df = pd.DataFrame({
        'Category': ['A', 'B', 'C'] * 10,
        'Sales': range(100, 130),
        'Region': ['East', 'West'] * 15,
        'Date': pd.date_range('2020-01-01', periods=30)
    })

    llm = NL2PandasLLM(df)

    # Test connection
    success, message = llm.test_connection()
    print(f"Connection test: {message}")
    print()

    if success:
        # Test query
        query = "Show me top 5 categories by sales"
        print(f"Query: {query}")
        print("-" * 60)

        code, desc, plot_type, raw = llm.parse_query(query)

        print(f"Description: {desc}")
        print(f"\nGenerated Code:\n{code}")
        print(f"\nPlot Type: {plot_type}")
        print(f"\nRaw LLM Output:\n{raw[:200]}...")
