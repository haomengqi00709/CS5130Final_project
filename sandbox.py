"""
Secure sandbox for executing pandas code
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import StringIO
import sys


class SecureSandbox:
    """Secure environment for executing generated pandas code"""

    def __init__(self, df):
        """
        Initialize sandbox with a DataFrame.

        Args:
            df: pandas DataFrame to make available in sandbox
        """
        self.df = df.copy()  # Work with a copy to prevent modifications

    def execute(self, code):
        """
        Execute pandas code in a restricted environment.

        Args:
            code: String of Python/pandas code to execute

        Returns:
            tuple: (success: bool, result: any, error: str)
        """
        # Security checks
        if not self._is_code_safe(code):
            return False, None, "Code contains potentially unsafe operations"

        try:
            # Create restricted namespace
            namespace = {
                'df': self.df,
                'pd': pd,
                'np': np,
                'plt': plt,
                '__builtins__': {
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'list': list,
                    'dict': dict,
                    'range': range,
                    'enumerate': enumerate,
                    'zip': zip,
                    'sum': sum,
                    'min': min,
                    'max': max,
                    'sorted': sorted,
                    'abs': abs,
                    'round': round,
                    'print': print,
                    'True': True,
                    'False': False,
                    'None': None
                }
            }

            # Capture output
            old_stdout = sys.stdout
            sys.stdout = StringIO()

            # Execute code
            exec(code, namespace)

            # Get output
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout

            # Try to get result from 'result' variable if defined
            result = namespace.get('result', None)

            # If result is a DataFrame or Series, return it
            if result is not None:
                return True, result, None
            # If there's printed output, return that
            elif output:
                return True, output, None
            # Otherwise check if df was modified (for operations like df.head())
            else:
                return True, "Code executed successfully", None

        except Exception as e:
            sys.stdout = old_stdout
            return False, None, f"Execution error: {str(e)}"

    def _is_code_safe(self, code):
        """
        Check if code is safe to execute.

        Args:
            code: String of code to check

        Returns:
            bool: True if code appears safe, False otherwise
        """
        # List of dangerous keywords/operations
        dangerous_patterns = [
            'import ',
            'from ',
            '__',
            'exec',
            'eval',
            'compile',
            'open',
            'file',
            'input',
            'raw_input',
            'os.',
            'sys.',
            'subprocess',
            'pickle',
            'shelve',
            'globals',
            'locals',
            'vars',
            'dir',
            'getattr',
            'setattr',
            'delattr',
            'hasattr'
        ]

        code_lower = code.lower()

        for pattern in dangerous_patterns:
            if pattern in code_lower:
                return False

        return True

    def execute_with_plot(self, code):
        """
        Execute code that may generate a plot.

        Args:
            code: String of Python/pandas code to execute

        Returns:
            tuple: (success: bool, result: any, figure: matplotlib.Figure, error: str)
        """
        if not self._is_code_safe(code):
            return False, None, None, "Code contains potentially unsafe operations"

        try:
            # Create restricted namespace
            namespace = {
                'df': self.df,
                'pd': pd,
                'np': np,
                'plt': plt,
                '__builtins__': {
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'list': list,
                    'dict': dict,
                    'range': range,
                    'enumerate': enumerate,
                    'zip': zip,
                    'sum': sum,
                    'min': min,
                    'max': max,
                    'sorted': sorted,
                    'abs': abs,
                    'round': round,
                    'print': print,
                    'True': True,
                    'False': False,
                    'None': None
                }
            }

            # Execute code
            exec(code, namespace)

            # Get result
            result = namespace.get('result', None)

            # Check if a plot was created
            fig = None
            if plt.get_fignums():
                fig = plt.gcf()

            return True, result, fig, None

        except Exception as e:
            return False, None, None, f"Execution error: {str(e)}"


def test_sandbox():
    """Test the sandbox with sample operations"""
    # Create sample data
    df = pd.DataFrame({
        'Category': ['A', 'B', 'A', 'C', 'B', 'A'],
        'Sales': [100, 200, 150, 300, 250, 175],
        'Region': ['East', 'West', 'East', 'North', 'West', 'East']
    })

    sandbox = SecureSandbox(df)

    # Test 1: Basic aggregation
    print("Test 1: Top categories by sales")
    code1 = "result = df.groupby('Category')['Sales'].sum().sort_values(ascending=False)"
    success, result, error = sandbox.execute(code1)
    print(f"Success: {success}")
    if success:
        print(result)
    else:
        print(f"Error: {error}")
    print()

    # Test 2: Filtering
    print("Test 2: Filter high sales")
    code2 = "result = df[df['Sales'] > 150]"
    success, result, error = sandbox.execute(code2)
    print(f"Success: {success}")
    if success:
        print(result)
    else:
        print(f"Error: {error}")
    print()

    # Test 3: Unsafe operation (should fail)
    print("Test 3: Unsafe operation")
    code3 = "import os; result = os.listdir()"
    success, result, error = sandbox.execute(code3)
    print(f"Success: {success}")
    if not success:
        print(f"Error (expected): {error}")
    print()


if __name__ == "__main__":
    test_sandbox()
