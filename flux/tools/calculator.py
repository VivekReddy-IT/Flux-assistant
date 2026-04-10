"""Smart Calculator Tool."""
import math

def register(mcp):
    @mcp.tool()
    def evaluate_math(expression: str) -> str:
        """Evaluate a mathematical expression safely.
        
        Supports basic arithmetic (+, -, *, /, **, %) and common math functions
        (sin, cos, tan, sqrt, log, pi, e).
        
        Args:
            expression: The mathematical expression to evaluate (e.g., '2 + 2', 'math.sin(math.pi/2)' or '3**2').
        """
        try:
            # Provide a safe namespace with math functions
            safe_names = {
                'math': math,
                'min': min,
                'max': max,
                'abs': abs,
                'round': round,
            }
            # Remove builtins to prevent arbitrary code execution
            safe_env = {"__builtins__": {}}
            safe_env.update(safe_names)
            
            result = eval(expression, safe_env)
            return str(result)
        except Exception as e:
            return f"Error evaluating expression: {str(e)}"
