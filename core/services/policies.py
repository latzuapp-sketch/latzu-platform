"""
Policy evaluation engine - Secure policy expression evaluator.

This module provides a safe policy evaluation system without using eval().
"""

import operator
from typing import Any

import structlog

from core.db.exceptions import InvalidPolicyError

logger = structlog.get_logger(__name__)

# Safe operators mapping
OPERATORS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    "<": operator.lt,
    ">=": operator.ge,
    "<=": operator.le,
    "AND": operator.and_,
    "OR": operator.or_,
    "NOT": operator.not_,
}


def tokenize(expression: str) -> list[str]:
    """
    Tokenize a policy expression into components.

    Args:
        expression: Policy expression string

    Returns:
        List of tokens
    """
    # Replace multi-character operators with placeholders first
    expression = expression.replace(">=", "___GTE___")
    expression = expression.replace("<=", "___LTE___")
    expression = expression.replace("==", "___EQ___")
    expression = expression.replace("!=", "___NE___")

    # Now replace single-character operators with spaces
    expression = expression.replace(">", " > ")
    expression = expression.replace("<", " < ")

    # Restore multi-character operators
    expression = expression.replace("___GTE___", " >= ")
    expression = expression.replace("___LTE___", " <= ")
    expression = expression.replace("___EQ___", " == ")
    expression = expression.replace("___NE___", " != ")

    # Replace logical operators
    expression = expression.replace(" AND ", " AND ")
    expression = expression.replace(" OR ", " OR ")
    expression = expression.replace(" NOT ", " NOT ")
    expression = expression.replace("(", " ( ")
    expression = expression.replace(")", " ) ")

    # Split and filter
    tokens = [t.strip() for t in expression.split() if t.strip()]
    return tokens


def parse(tokens: list[str]) -> dict[str, Any]:
    """
    Parse tokens into an AST-like structure.

    Args:
        tokens: List of expression tokens

    Returns:
        Parsed expression tree
    """
    if not tokens:
        raise ValueError("Empty expression")

    # Handle parentheses
    if tokens[0] == "(":
        depth = 0
        for i, token in enumerate(tokens):
            if token == "(":
                depth += 1
            elif token == ")":
                depth -= 1
                if depth == 0:
                    inner = parse(tokens[1:i])
                    if i + 1 < len(tokens):
                        # There's more after the parentheses
                        op = tokens[i + 1] if i + 1 < len(tokens) else None
                        if op in ("AND", "OR"):
                            right = parse(tokens[i + 2 :])
                            return {"op": op, "left": inner, "right": right}
                    return inner

    # Handle NOT operator
    if tokens[0] == "NOT":
        operand = parse(tokens[1:])
        return {"op": "NOT", "operand": operand}

    # Find binary operators (lowest precedence first: OR, then AND, then comparisons)
    for op in ["OR", "AND"]:
        if op in tokens:
            idx = tokens.index(op)
            left = parse(tokens[:idx])
            right = parse(tokens[idx + 1 :])
            return {"op": op, "left": left, "right": right}

    # Find comparison operators
    for op in [">=", "<=", "==", "!=", ">", "<"]:
        if op in tokens:
            idx = tokens.index(op)
            left = tokens[:idx]
            right = tokens[idx + 1 :]
            if len(left) != 1 or len(right) != 1:
                raise ValueError(f"Invalid comparison: {' '.join(tokens)}")
            return {"op": op, "left": left[0], "right": right[0]}

    # Single value (variable or literal)
    if len(tokens) == 1:
        return {"value": tokens[0]}

    raise ValueError(f"Unable to parse: {' '.join(tokens)}")


def evaluate_ast(ast: dict[str, Any], context: dict[str, Any]) -> Any:
    """
    Evaluate the parsed AST with given context.

    Args:
        ast: Parsed expression tree
        context: Variable context dictionary

    Returns:
        Evaluation result
    """
    if "value" in ast:
        value = ast["value"]
        # Check if it's a variable from context
        if value in context:
            return context[value]
        # Check if it's a string literal (quoted)
        if value.startswith("'") and value.endswith("'"):
            return value[1:-1]
        if value.startswith('"') and value.endswith('"'):
            return value[1:-1]
        # Try to convert to number
        try:
            if "." in value:
                return float(value)
            return int(value)
        except ValueError:
            # Return as is (might be undefined variable)
            return value

    op = ast["op"]

    if op == "NOT":
        operand = evaluate_ast(ast["operand"], context)
        return not operand

    if op in ("AND", "OR"):
        left = evaluate_ast(ast["left"], context)
        right = evaluate_ast(ast["right"], context)
        return OPERATORS[op](left, right)

    if op in ("==", "!=", ">", "<", ">=", "<="):
        left = evaluate_ast(ast["left"], context) if isinstance(ast["left"], dict) else ast["left"]
        right = (
            evaluate_ast(ast["right"], context) if isinstance(ast["right"], dict) else ast["right"]
        )

        # Resolve variables
        if isinstance(left, str) and left in context:
            left = context[left]
        if isinstance(right, str) and right in context:
            right = context[right]

        # Remove quotes from string literals
        if isinstance(left, str) and left.startswith("'") and left.endswith("'"):
            left = left[1:-1]
        if isinstance(right, str) and right.startswith("'") and right.endswith("'"):
            right = right[1:-1]
        if isinstance(left, str) and left.startswith('"') and left.endswith('"'):
            left = left[1:-1]
        if isinstance(right, str) and right.startswith('"') and right.endswith('"'):
            right = right[1:-1]

        # For numeric comparisons, try to convert strings to numbers
        if op in (">", "<", ">=", "<="):
            # If one side is numeric and the other is a string, try to convert the string
            if isinstance(left, (int, float)) and isinstance(right, str):
                try:
                    if "." in right:
                        right = float(right)
                    else:
                        right = int(right)
                except ValueError:
                    pass
            elif isinstance(right, (int, float)) and isinstance(left, str):
                try:
                    if "." in left:
                        left = float(left)
                    else:
                        left = int(left)
                except ValueError:
                    pass

        return OPERATORS[op](left, right)

    raise ValueError(f"Unknown operator: {op}")


def evaluate_policy(expression: str, context: dict[str, Any]) -> bool:
    """
    Evaluate a policy expression safely.

    Args:
        expression: Policy expression string (e.g., "role == 'admin' AND age > 18")
        context: Dictionary of variables available in the expression

    Returns:
        Boolean result of the evaluation

    Raises:
        InvalidPolicyError: If the expression is invalid or evaluation fails
    """
    try:
        tokens = tokenize(expression)
        ast = parse(tokens)
        result = evaluate_ast(ast, context)

        logger.debug(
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


def get_common_policy(policy_name: str) -> str:
    """
    Get a common policy expression by name.

    Args:
        policy_name: Name of the policy

    Returns:
        Policy expression string

    Raises:
        ValueError: If policy name not found
    """
    policies = {
        "admin_only": "role == 'admin'",
        "teacher_or_admin": "role == 'teacher' OR role == 'admin'",
        "authenticated": "user_id != ''",
        "owner_only": "user_id == owner_id",
        "tenant_member": "tenant_id == user_tenant_id",
    }

    if policy_name not in policies:
        raise ValueError(f"Unknown policy: {policy_name}")

    return policies[policy_name]


def check_permission(
    user_context: dict[str, Any],
    tenant_key: str,
    entity_key: str,
    action: str,
    permissions: dict[str, list[str]],
) -> bool:
    """Check if user has permission for action."""
    # TODO: Implement full policy checking
    # For now, allow all
    return True
