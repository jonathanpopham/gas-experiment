#!/usr/bin/env python3
"""
CLI Calculator - Gas Town Experiment
A simple command-line calculator with history and JSON export.
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

HISTORY_FILE = Path.home() / ".calc_history.json"


def load_history() -> list[dict]:
    """Load calculation history from file."""
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_history(history: list[dict]) -> None:
    """Save calculation history to file."""
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


def add_to_history(operation: str, a: float, b: float, result: float) -> None:
    """Add a calculation to history."""
    history = load_history()
    history.append({
        "timestamp": datetime.now().isoformat(),
        "operation": operation,
        "operands": [a, b],
        "result": result
    })
    save_history(history)


def add(a: float, b: float) -> float:
    """Add two numbers."""
    result = a + b
    add_to_history("add", a, b, result)
    return result


def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    result = a - b
    add_to_history("subtract", a, b, result)
    return result


def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    result = a * b
    add_to_history("multiply", a, b, result)
    return result


def divide(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    result = a / b
    add_to_history("divide", a, b, result)
    return result


def show_history(limit: Optional[int] = None) -> None:
    """Display calculation history."""
    history = load_history()
    if not history:
        print("No calculation history.")
        return

    if limit:
        history = history[-limit:]

    print(f"{'Timestamp':<25} {'Operation':<10} {'Expression':<20} {'Result':<15}")
    print("-" * 70)
    for entry in history:
        ts = entry["timestamp"][:19].replace("T", " ")
        op = entry["operation"]
        a, b = entry["operands"]
        result = entry["result"]

        op_symbols = {"add": "+", "subtract": "-", "multiply": "*", "divide": "/"}
        expr = f"{a} {op_symbols.get(op, '?')} {b}"
        print(f"{ts:<25} {op:<10} {expr:<20} {result:<15.6g}")


def export_history(output_file: str) -> None:
    """Export history to JSON file."""
    history = load_history()
    with open(output_file, "w") as f:
        json.dump(history, f, indent=2)
    print(f"Exported {len(history)} entries to {output_file}")


def clear_history() -> None:
    """Clear all calculation history."""
    if HISTORY_FILE.exists():
        HISTORY_FILE.unlink()
    print("History cleared.")


def main():
    parser = argparse.ArgumentParser(
        description="CLI Calculator with history tracking",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  calc add 5 3          # Add: 5 + 3 = 8
  calc subtract 10 4    # Subtract: 10 - 4 = 6
  calc multiply 6 7     # Multiply: 6 * 7 = 42
  calc divide 20 4      # Divide: 20 / 4 = 5
  calc --history        # Show calculation history
  calc --export out.json # Export history to JSON
  calc --clear          # Clear history
        """
    )

    subparsers = parser.add_subparsers(dest="operation", help="Operation to perform")

    # Math operations
    for op in ["add", "subtract", "multiply", "divide"]:
        sub = subparsers.add_parser(op, help=f"{op.capitalize()} two numbers")
        sub.add_argument("a", type=float, help="First number")
        sub.add_argument("b", type=float, help="Second number")

    # History operations
    parser.add_argument("--history", "-H", action="store_true",
                        help="Show calculation history")
    parser.add_argument("--limit", "-n", type=int,
                        help="Limit history entries shown")
    parser.add_argument("--export", "-e", metavar="FILE",
                        help="Export history to JSON file")
    parser.add_argument("--clear", "-c", action="store_true",
                        help="Clear calculation history")

    args = parser.parse_args()

    # Handle history operations
    if args.clear:
        clear_history()
        return

    if args.export:
        export_history(args.export)
        return

    if args.history:
        show_history(args.limit)
        return

    # Handle math operations
    if args.operation:
        operations = {
            "add": add,
            "subtract": subtract,
            "multiply": multiply,
            "divide": divide
        }

        try:
            result = operations[args.operation](args.a, args.b)
            print(f"{result}")
        except ValueError as e:
            print(f"Error: {e}")
            return 1
    else:
        parser.print_help()

    return 0


if __name__ == "__main__":
    exit(main() or 0)
