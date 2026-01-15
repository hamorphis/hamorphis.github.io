#!/usr/bin/env python3
"""
Middle Bet Calculator - Calculates balanced stakes for a two-sided middle bet.

Supports fixing:
- total stake (default = 1 if nothing specified)
- over stake
- under stake
"""

import sys


def validate_odds(odds, label="Odds"):
    if odds <= 1:
        raise ValueError(f"{label} must be greater than 1 (received: {odds})")
    return odds


def validate_stake(stake, label="Stake"):
    if stake <= 0:
        raise ValueError(f"{label} must be greater than 0 (received: {stake})")
    return stake


def from_total(over_odds, under_odds, total):
    """Fix total stake."""
    over = total * under_odds / (over_odds + under_odds)
    under = total * over_odds / (over_odds + under_odds)
    return over, under


def from_over(over_odds, under_odds, over):
    """Fix over stake."""
    under = (over_odds / under_odds) * over
    return over, under


def from_under(over_odds, under_odds, under):
    """Fix under stake."""
    over = (under_odds / over_odds) * under
    return over, under


def calculate_pl(over_odds, under_odds, over, under):
    """Calculate P/L scenarios."""
    over_p = over_odds - 1
    under_p = under_odds - 1

    loss_low = under_p * under - over
    loss_high = over_p * over - under
    profit_middle = over_p * over + under_p * under

    return loss_low, loss_high, profit_middle


def get_flag(flag):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        try:
            return float(sys.argv[i + 1])
        except (IndexError, ValueError):
            raise ValueError(f"Invalid value for {flag}")
    return None


def print_help():
    print("""
Middle Bet Calculator

USAGE:
  python middle.py <over_odds> <under_odds>
      [--total-stake T | --over-stake O | --under-stake U]

DEFAULT:
  If no stake flag is provided, total stake = 1

OPTIONS:
  --total-stake T     Fix total exposure
  --over-stake O      Fix Over stake
  --under-stake U     Fix Under stake
  -h, --help          Show this help message
""")


def main():
    print("Middle Bet Calculator")
    print("---------------------")

    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print_help()
        return

    try:
        if len(sys.argv) < 3:
            raise ValueError("Over odds and Under odds are required")

        over_odds = validate_odds(float(sys.argv[1]), "Over odds")
        under_odds = validate_odds(float(sys.argv[2]), "Under odds")

        total = get_flag("--total-stake")
        over = get_flag("--over-stake")
        under = get_flag("--under-stake")

        # Default behavior: assume total stake = 1
        if total is None and over is None and under is None:
            total = 1.0

        if total is not None:
            validate_stake(total, "Total stake")
            over, under = from_total(over_odds, under_odds, total)

        elif over is not None:
            validate_stake(over, "Over stake")
            over, under = from_over(over_odds, under_odds, over)

        elif under is not None:
            validate_stake(under, "Under stake")
            over, under = from_under(over_odds, under_odds, under)

    except ValueError as e:
        print("Error:", e)
        print("Use --help for usage")
        return

    loss_low, loss_high, profit_mid = calculate_pl(
        over_odds, under_odds, over, under
    )

    print("\nINPUTS")
    print(f"Over odds:\t\t{over_odds:>10}")
    print(f"Under odds:\t\t{under_odds:>10}")
    print(f"Over stake:\t\t{over:>10.2f}")
    print(f"Under stake:\t\t{under:>10.2f}")
    print(f"Total stake:\t\t{over + under:>10.2f}")

    print("\nRESULTS")
    print(f"Loss if no middle:\t{loss_low:>10.2f}")
    print(f"Profit if middle:\t{profit_mid:>10.2f}")


if __name__ == "__main__":
    main()
