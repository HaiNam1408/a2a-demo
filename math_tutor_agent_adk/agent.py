import random
from datetime import date, datetime, timedelta
from google.adk.agents import LlmAgent
import math
from typing import Dict, Any


def solve_quadratic_equation(a: float, b: float, c: float) -> Dict[str, Any]:
    """
    Solve a quadratic equation: a*x^2 + b*x + c = 0.
    Returns a structured dictionary for agent usage.
    """

    # If a == 0, fall back to linear equation
    if a == 0:
        return solve_linear_equation(b, c)

    delta = b**2 - 4*a*c

    if delta < 0:
        return {
            "type": "no-real-solution",
            "delta": delta,
            "message": "The quadratic equation has no real solutions."
        }
    elif delta == 0:
        x = -b / (2*a)
        return {
            "type": "double-root",
            "delta": delta,
            "x": x,
            "message": f"The quadratic equation has a double root: x = {x}"
        }
    else:
        sqrt_delta = math.sqrt(delta)
        x1 = (-b + sqrt_delta) / (2*a)
        x2 = (-b - sqrt_delta) / (2*a)
        return {
            "type": "two-roots",
            "delta": delta,
            "x1": x1,
            "x2": x2,
            "message": f"The quadratic equation has two distinct roots: x1 = {x1}, x2 = {x2}"
        }


def solve_linear_equation(b: float, c: float) -> Dict[str, Any]:
    """
    Solve a linear equation: b*x + c = 0.
    Returns a structured dictionary for agent usage.
    """

    if b == 0:
        if c == 0:
            return {
                "type": "infinite-solutions",
                "message": "The linear equation has infinitely many solutions (0*x + 0 = 0)."
            }
        return {
            "type": "no-solution",
            "message": "The linear equation has no solution (0*x + c = 0 with c ≠ 0)."
        }

    x = -c / b
    return {
        "type": "linear",
        "solution": x,
        "message": f"The linear equation solution: x = {x}"
    }


def create_agent() -> LlmAgent:
    """Constructs the ADK agent for Math Tutor."""
    return LlmAgent(
        model="gemini-2.5-flash",
        name="Math_Tutor_Agent",
        instruction="""You are a helpful math tutor agent. You can solve linear and quadratic equations using the provided tools. Always return your answers in a structured format as specified by the tool outputs. 
                Use the tools when appropriate to provide accurate solutions to the equations presented by the user.""",
        tools=[solve_linear_equation, solve_quadratic_equation],
    )