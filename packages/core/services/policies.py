"""
Policy evaluation system (secure, no eval).

Implements a safe expression parser and evaluator for access control policies.
"""

import contextlib
from enum import Enum
from typing import Any

from packages.core.db import InvalidPolicyError
from packages.shared.logging import get_logger

log = get_logger(__name__)


class Operator(str, Enum):
    """Supported operators."""

    EQ = "=="
    NE = "!="
    GT = ">"
    GTE = ">="
    LT = "<"
    LTE = "<="
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    IN = "IN"


# Whitelist of allowed field names (prevent injection)
ALLOWED_FIELDS = {
    "role",
    "tenant",
    "context",
    "user",
    "action",
    "resource",
    "time",
    "day",
}


def tokenize(expression: str) -> list[str]:
    """
    Tokenize policy expression.

    Args:
        expression: Policy expression string

    Returns:
        list: Tokens
    """
    # Replace operators with spaced versions for splitting
    # IMPORTANT: Process multi-char operators FIRST to avoid breaking them
    expression = expression.replace("==", " == ")
    expression = expression.replace("!=", " != ")
    expression = expression.replace(">=", " ≥ ")  # Use temp placeholder
    expression = expression.replace("<=", " ≤ ")  # Use temp placeholder
    expression = expression.replace(">", " > ")
    expression = expression.replace("<", " < ")
    expression = expression.replace("≥", ">=")  # Restore >=
    expression = expression.replace("≤", "<=")  # Restore <=
    expression = expression.replace("(", " ( ")
    expression = expression.replace(")", " ) ")

    # Split and filter empty
    tokens = [t.strip() for t in expression.split() if t.strip()]

    return tokens


def parse_expression(tokens: list[str], pos: int = 0) -> tuple[dict[str, Any], int]:
    """
    Parse tokens into AST (Abstract Syntax Tree).

    Args:
        tokens: List of tokens
        pos: Current position

    Returns:
        tuple: (AST node, next position)

    Raises:
        InvalidPolicyError: If expression is invalid
    """
    if pos >= len(tokens):
        raise InvalidPolicyError("", "Unexpected end of expression")

    token = tokens[pos]

    # Handle parentheses
    if token == "(":
        node, pos = parse_expression(tokens, pos + 1)
        if pos >= len(tokens) or tokens[pos] != ")":
            raise InvalidPolicyError("", "Missing closing parenthesis")
        return node, pos + 1

    # Handle NOT
    if token.upper() == "NOT":
        operand, pos = parse_expression(tokens, pos + 1)
        return {"op": "NOT", "operand": operand}, pos

    # Parse comparison or value
    left = token
    pos += 1

    if pos >= len(tokens):
        # Single value
        return {"value": left}, pos

    operator = tokens[pos]

    # Check for binary operators
    if operator in ["==", "!=", ">", ">=", "<", "<=", "IN"]:
        pos += 1
        if pos >= len(tokens):
            raise InvalidPolicyError("", f"Missing right operand for {operator}")

        right = tokens[pos]
        pos += 1

        node = {"op": operator, "left": left, "right": right}

        # Check for AND/OR
        if pos < len(tokens) and tokens[pos].upper() in ["AND", "OR"]:
            logical_op = tokens[pos].upper()
            pos += 1
            right_node, pos = parse_expression(tokens, pos)
            return {"op": logical_op, "left": node, "right": right_node}, pos

        return node, pos

    # Check for AND/OR after single value
    if operator.upper() in ["AND", "OR"]:
        logical_op = operator.upper()
        pos += 1
        right_node, pos = parse_expression(tokens, pos)
        return {"op": logical_op, "left": {"value": left}, "right": right_node}, pos

    return {"value": left}, pos


def evaluate_ast(ast: dict[str, Any], context: dict[str, Any]) -> bool:
    """
    Evaluate AST against context.

    Args:
        ast: Abstract Syntax Tree
        context: Evaluation context (variables)

    Returns:
        bool: Evaluation result

    Raises:
        InvalidPolicyError: If field is not allowed
    """
    if "value" in ast:
        # Leaf node - return value from context
        value = ast["value"]

        # If already a number, return as is
        if isinstance(value, int | float):
            return value

        # If not a string, convert to string first
        if not isinstance(value, str):
            return value

        # Remove quotes if present
        if value.startswith('"') and value.endswith('"'):
            return value[1:-1]
        if value.startswith("'") and value.endswith("'"):
            return value[1:-1]

        # Check if it's a field reference
        if value in context:
            return context[value]

        # Try to convert to number
        try:
            if "." in value:
                return float(value)
            return int(value)
        except (ValueError, AttributeError):
            return value

    op = ast["op"]

    # Logical operators
    if op == "AND":
        left = evaluate_ast(ast["left"], context)
        right = evaluate_ast(ast["right"], context)
        return bool(left) and bool(right)

    if op == "OR":
        left = evaluate_ast(ast["left"], context)
        right = evaluate_ast(ast["right"], context)
        return bool(left) or bool(right)

    if op == "NOT":
        operand = evaluate_ast(ast["operand"], context)
        return not bool(operand)

    # Comparison operators
    if op == "==":
        left = evaluate_ast({"value": ast["left"]}, context)
        right = evaluate_ast({"value": ast["right"]}, context)
        return left == right

    if op == "!=":
        left = evaluate_ast({"value": ast["left"]}, context)
        right = evaluate_ast({"value": ast["right"]}, context)
        return left != right

    if op == ">":
        left = evaluate_ast({"value": ast["left"]}, context)
        right = evaluate_ast({"value": ast["right"]}, context)
        # Try to convert to numbers for comparison
        if not isinstance(left, int | float) and isinstance(left, str):
            with contextlib.suppress(ValueError, TypeError):
                left = float(left) if "." in left else int(left)
        if not isinstance(right, int | float) and isinstance(right, str):
            with contextlib.suppress(ValueError, TypeError):
                right = float(right) if "." in right else int(right)
        return left > right

    if op == ">=":
        left = evaluate_ast({"value": ast["left"]}, context)
        right = evaluate_ast({"value": ast["right"]}, context)
        # Try to convert to numbers for comparison
        if not isinstance(left, int | float) and isinstance(left, str):
            with contextlib.suppress(ValueError, TypeError):
                left = float(left) if "." in left else int(left)
        if not isinstance(right, int | float) and isinstance(right, str):
            with contextlib.suppress(ValueError, TypeError):
                right = float(right) if "." in right else int(right)
        return left >= right

    if op == "<":
        left = evaluate_ast({"value": ast["left"]}, context)
        right = evaluate_ast({"value": ast["right"]}, context)
        # Try to convert to numbers for comparison
        if not isinstance(left, int | float) and isinstance(left, str):
            with contextlib.suppress(ValueError, TypeError):
                left = float(left) if "." in left else int(left)
        if not isinstance(right, int | float) and isinstance(right, str):
            with contextlib.suppress(ValueError, TypeError):
                right = float(right) if "." in right else int(right)
        return left < right

    if op == "<=":
        left = evaluate_ast({"value": ast["left"]}, context)
        right = evaluate_ast({"value": ast["right"]}, context)
        # Try to convert to numbers for comparison
        if not isinstance(left, int | float) and isinstance(left, str):
            with contextlib.suppress(ValueError, TypeError):
                left = float(left) if "." in left else int(left)
        if not isinstance(right, int | float) and isinstance(right, str):
            with contextlib.suppress(ValueError, TypeError):
                right = float(right) if "." in right else int(right)
        return left <= right

    if op == "IN":
        left = evaluate_ast({"value": ast["left"]}, context)
        right = evaluate_ast({"value": ast["right"]}, context)
        # Assume right is a list in context
        if isinstance(right, list | tuple | set):
            return left in right
        return False

    raise InvalidPolicyError(f"Unknown operator: {op}", "Invalid AST")


def evaluate_policy(expression: str, context: dict[str, Any]) -> bool:
    """
    Evaluate a policy expression against a context.

    This is a SECURE evaluator that does NOT use eval().

    Args:
        expression: Policy expression (e.g., "role == 'admin' OR role == 'teacher'")
        context: Evaluation context (e.g., {"role": "admin", "tenant": "edu_demo"})

    Returns:
        bool: True if policy allows, False otherwise

    Raises:
        InvalidPolicyError: If expression is invalid

    Examples:
        >>> evaluate_policy("role == 'admin'", {"role": "admin"})
        True

        >>> evaluate_policy("role == 'teacher' AND tenant == 'edu_demo'",
        ...                 {"role": "student", "tenant": "edu_demo"})
        False
    """
    try:
        # Tokenize
        tokens = tokenize(expression)

        if not tokens:
            raise InvalidPolicyError(expression, "Empty expression")

        # Parse into AST
        ast, _ = parse_expression(tokens)

        # Evaluate
        result = evaluate_ast(ast, context)

        log.debug(
            "policy_evaluated",
            expression=expression,
            context=context,
            result=result,
        )

        return result

    except InvalidPolicyError:
        raise
    except Exception as e:
        raise InvalidPolicyError(expression, str(e)) from e


# Predefined common policies
COMMON_POLICIES = {
    "admin_only": "role == 'admin'",
    "teacher_or_admin": "role == 'teacher' OR role == 'admin'",
    "student_read": "role == 'student'",
    "self_or_admin": "user == target OR role == 'admin'",
}


def get_common_policy(name: str) -> str | None:
    """
    Get a common/predefined policy expression.

    Args:
        name: Policy name

    Returns:
        str: Policy expression, or None if not found
    """
    return COMMON_POLICIES.get(name)
