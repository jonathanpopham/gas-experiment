#!/usr/bin/env python3
"""
Unit tests for CLI Calculator
"""

import json
import os
import sys
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from calculator import add, subtract, multiply, divide, load_history, save_history


@pytest.fixture
def temp_history_file(tmp_path):
    """Use a temporary history file for tests."""
    history_file = tmp_path / "test_history.json"
    with patch("calculator.HISTORY_FILE", history_file):
        yield history_file


class TestBasicOperations:
    """Test basic math operations."""

    def test_add_positive(self, temp_history_file):
        assert add(2, 3) == 5

    def test_add_negative(self, temp_history_file):
        assert add(-2, -3) == -5

    def test_add_mixed(self, temp_history_file):
        assert add(-5, 10) == 5

    def test_add_floats(self, temp_history_file):
        assert add(1.5, 2.5) == 4.0

    def test_add_zero(self, temp_history_file):
        assert add(0, 5) == 5
        assert add(5, 0) == 5

    def test_subtract_positive(self, temp_history_file):
        assert subtract(10, 4) == 6

    def test_subtract_negative_result(self, temp_history_file):
        assert subtract(4, 10) == -6

    def test_subtract_negative_numbers(self, temp_history_file):
        assert subtract(-5, -3) == -2

    def test_subtract_floats(self, temp_history_file):
        assert subtract(5.5, 2.5) == 3.0

    def test_multiply_positive(self, temp_history_file):
        assert multiply(6, 7) == 42

    def test_multiply_negative(self, temp_history_file):
        assert multiply(-3, 4) == -12

    def test_multiply_both_negative(self, temp_history_file):
        assert multiply(-3, -4) == 12

    def test_multiply_zero(self, temp_history_file):
        assert multiply(100, 0) == 0
        assert multiply(0, 100) == 0

    def test_multiply_floats(self, temp_history_file):
        assert multiply(2.5, 4) == 10.0

    def test_divide_exact(self, temp_history_file):
        assert divide(20, 4) == 5

    def test_divide_float_result(self, temp_history_file):
        assert divide(10, 4) == 2.5

    def test_divide_negative(self, temp_history_file):
        assert divide(-12, 4) == -3

    def test_divide_both_negative(self, temp_history_file):
        assert divide(-12, -4) == 3

    def test_divide_by_zero(self, temp_history_file):
        with pytest.raises(ValueError, match="Cannot divide by zero"):
            divide(10, 0)

    def test_divide_zero_numerator(self, temp_history_file):
        assert divide(0, 5) == 0


class TestHistory:
    """Test history functionality."""

    def test_empty_history(self, temp_history_file):
        history = load_history()
        assert history == []

    def test_history_after_operation(self, temp_history_file):
        add(5, 3)
        history = load_history()
        assert len(history) == 1
        assert history[0]["operation"] == "add"
        assert history[0]["operands"] == [5, 3]
        assert history[0]["result"] == 8

    def test_multiple_operations_history(self, temp_history_file):
        add(1, 2)
        subtract(10, 5)
        multiply(3, 4)

        history = load_history()
        assert len(history) == 3
        assert history[0]["operation"] == "add"
        assert history[1]["operation"] == "subtract"
        assert history[2]["operation"] == "multiply"

    def test_history_persistence(self, temp_history_file):
        # Save some history
        test_history = [
            {"timestamp": "2024-01-01T00:00:00", "operation": "add",
             "operands": [1, 2], "result": 3}
        ]
        save_history(test_history)

        # Load it back
        loaded = load_history()
        assert loaded == test_history

    def test_corrupted_history_file(self, temp_history_file):
        # Write invalid JSON
        with open(temp_history_file, "w") as f:
            f.write("not valid json")

        # Should return empty list, not crash
        history = load_history()
        assert history == []


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_large_numbers(self, temp_history_file):
        result = add(1e15, 1e15)
        assert result == 2e15

    def test_very_small_numbers(self, temp_history_file):
        result = multiply(1e-10, 1e-10)
        assert result == pytest.approx(1e-20)

    def test_precision(self, temp_history_file):
        # Test that we don't lose precision
        result = divide(1, 3)
        assert result == pytest.approx(0.3333333333333333)

    def test_negative_zero(self, temp_history_file):
        result = multiply(-0.0, 5)
        assert result == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
