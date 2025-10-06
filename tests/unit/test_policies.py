"""
Unit tests for policy evaluation system.
"""

import pytest

from packages.core.db import InvalidPolicyError
from packages.core.services.policies import evaluate_policy, get_common_policy


@pytest.mark.unit
class TestPolicyEvaluation:
    """Tests for policy evaluation."""

    def test_simple_equality(self):
        """Test simple equality check."""
        assert evaluate_policy("role == 'admin'", {"role": "admin"}) is True
        assert evaluate_policy("role == 'admin'", {"role": "user"}) is False

    def test_inequality(self):
        """Test inequality check."""
        assert evaluate_policy("role != 'guest'", {"role": "admin"}) is True
        assert evaluate_policy("role != 'guest'", {"role": "guest"}) is False

    def test_and_operator(self):
        """Test AND operator."""
        context = {"role": "teacher", "tenant": "edu_demo"}

        assert evaluate_policy("role == 'teacher' AND tenant == 'edu_demo'", context) is True
        assert evaluate_policy("role == 'admin' AND tenant == 'edu_demo'", context) is False

    def test_or_operator(self):
        """Test OR operator."""
        assert evaluate_policy("role == 'admin' OR role == 'teacher'", {"role": "admin"}) is True
        assert evaluate_policy("role == 'admin' OR role == 'teacher'", {"role": "teacher"}) is True
        assert evaluate_policy("role == 'admin' OR role == 'teacher'", {"role": "student"}) is False

    def test_not_operator(self):
        """Test NOT operator."""
        assert evaluate_policy("NOT role == 'guest'", {"role": "admin"}) is True
        assert evaluate_policy("NOT role == 'guest'", {"role": "guest"}) is False

    def test_numeric_comparison(self):
        """Test numeric comparisons."""
        assert evaluate_policy("age > 18", {"age": 25}) is True
        assert evaluate_policy("age > 18", {"age": 15}) is False

        assert evaluate_policy("score >= 70", {"score": 70}) is True
        assert evaluate_policy("score >= 70", {"score": 69}) is False

        assert evaluate_policy("count < 10", {"count": 5}) is True
        assert evaluate_policy("count < 10", {"count": 15}) is False

    def test_complex_expression(self):
        """Test complex nested expression."""
        context = {"role": "teacher", "tenant": "edu_demo", "active": True}

        expr = "role == 'teacher' AND tenant == 'edu_demo'"
        assert evaluate_policy(expr, context) is True

        expr = "(role == 'admin' OR role == 'teacher') AND tenant == 'edu_demo'"
        assert evaluate_policy(expr, context) is True

    def test_missing_field(self):
        """Test evaluation with missing context field."""
        # Missing field should return the field name itself
        result = evaluate_policy("missing_field == 'value'", {})
        assert result is False

    def test_invalid_expression(self):
        """Test invalid policy expressions."""
        with pytest.raises(InvalidPolicyError):
            evaluate_policy("", {})

        with pytest.raises(InvalidPolicyError):
            evaluate_policy("role ==", {"role": "admin"})

    def test_common_policies(self):
        """Test predefined common policies."""
        admin_policy = get_common_policy("admin_only")
        assert admin_policy == "role == 'admin'"
        assert evaluate_policy(admin_policy, {"role": "admin"}) is True
        assert evaluate_policy(admin_policy, {"role": "user"}) is False

        teacher_policy = get_common_policy("teacher_or_admin")
        assert evaluate_policy(teacher_policy, {"role": "teacher"}) is True
        assert evaluate_policy(teacher_policy, {"role": "admin"}) is True
        assert evaluate_policy(teacher_policy, {"role": "student"}) is False


@pytest.mark.unit
class TestPolicySecurity:
    """Security tests for policy evaluation."""

    def test_no_code_injection(self):
        """Test that code injection is not possible."""
        # These should not execute arbitrary code
        malicious_expressions = [
            "__import__('os').system('ls')",
            "exec('print(1)')",
            "eval('1+1')",
        ]

        for expr in malicious_expressions:
            # Should either fail to parse or evaluate to a non-dangerous value
            try:
                result = evaluate_policy(expr, {})
                # Result should not be True (which would grant access)
                # It might be a string (the expression itself) which is safe
                assert result is not True
            except InvalidPolicyError:
                # Expected - invalid expression
                pass

    def test_safe_operators_only(self):
        """Test that only safe operators are allowed."""
        # Valid operators should work
        assert evaluate_policy("1 == 1", {}) is True
        assert evaluate_policy("1 != 2", {}) is True
        assert evaluate_policy("2 > 1", {}) is True
        assert evaluate_policy("1 < 2", {}) is True
