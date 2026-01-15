#!/usr/bin/env python3
"""
Cashout Hedge Calculator - Calculates optimal hedge odds and stakes for back bets.

This tool helps bettors determine the right odds and stake to hedge a back bet,
ensuring a guaranteed minimum profit regardless of which outcome occurs.
"""

import sys


def validate_odds(odds, label="Back odds"):
    """Validate that odds value is greater than 1."""
    if odds <= 1:
        raise ValueError(f"{label} must be greater than 1 (received: {odds})")
    return odds


def validate_stake(stake, label="Stake"):
    """Validate that stake value is positive."""
    if stake <= 0:
        raise ValueError(f"{label} must be greater than 0 (received: {stake})")
    return stake


def validate_profit(profit, label="Target profit"):
    """Validate that profit percentage is reasonable (0-99)."""
    if profit < 0 or profit >= 100:
        raise ValueError(f"{label} must be between 0 and 99 (received: {profit})")
    return profit


def calculate_hedge(back_odds, back_stake, profit_pct):
    """
    Calculate hedge odds and stake needed to guarantee a minimum profit.
    
    Args:
        back_odds: The odds on the back bet (must be > 1)
        back_stake: The amount staked on the back bet (must be > 0)
        profit_pct: The target profit percentage (0-99)
    
    Returns:
        Tuple of (hedge_odds, hedge_stake)
    """
    k = profit_pct / 100.0

    # Validate that the expression is meaningful
    base = back_odds - 1 - k
    if base <= 0:
        raise ValueError(
            "Target profit is too high for the given odds. "
            "Ensure (odds - 1 - profit%) is positive."
        )

    hedge_odds = 1 + (1 / base)
    hedge_stake = base * back_stake
    return hedge_odds, hedge_stake


def print_help():
    """Print help message and usage information."""
    print("""
Cashout Hedge Calculator

DESCRIPTION:
    Calculates the optimal hedge odds and stake needed to guarantee a 
    minimum profit on a back bet.

USAGE:
    python cashout.py [OPTIONS] [back_odds] [back_stake] [target_profit_%]

OPTIONS:
    -h, --help          Show this help message and exit

ARGUMENTS:
    back_odds           Odds for the back bet (required, must be > 1)
    back_stake          Amount staked (optional, defaults to 1)
    target_profit_%     Desired profit percentage (optional, defaults to 0)

EXAMPLES:
    # Interactive mode
    python cashout.py
    
    # Just calculate hedge odds for 2.5 odds
    python cashout.py 2.5
    
    # Calculate with odds and stake (0% profit)
    python cashout.py 2.5 100
    
    # Calculate with stake and profit target
    python cashout.py 2.5 100 10
    
    # Show this help
    python cashout.py --help
""")


def get_float_input(prompt, validator=None):
    """
    Get float input from user with validation.
    
    Args:
        prompt: The input prompt to display
        validator: Optional function to validate the input
    
    Returns:
        The validated float value
    """
    while True:
        try:
            value = float(input(prompt))
            if validator:
                validator(value)
            return value
        except ValueError as e:
            print(f"Invalid input: {e}")


def main():
    """Main entry point for the calculator."""
    print("Cashout Hedge Calculator")
    print("------------------------")

    # Check for help flag
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print_help()
        return

    # Check if arguments are provided
    args_provided = False
    print_stake_profit = True
    if len(sys.argv) >= 2:
        try:
            X = validate_odds(float(sys.argv[1]), "Back odds")
            if len(sys.argv) >= 3:
                M = validate_stake(float(sys.argv[2]), "Back stake")
                p = validate_profit(float(sys.argv[3]) if len(sys.argv) == 4 else 0.0, "Target profit %")
            else:
                # Only odds provided, assume stake is 1
                M = 1.0
                p = 0.0
                print_stake_profit = False
            args_provided = True
        except ValueError as e:
            print(f"Error: {e}")
            print("Usage: python cashout.py <back_odds> [back_stake] [target_profit_%]")
            print("Use --help for more information")
            return
    elif len(sys.argv) == 1:
        # Interactive mode
        print()
        X = get_float_input("Back odds: ", validate_odds)
        M = get_float_input("Back stake: ", validate_stake)
        p = get_float_input("Target profit % (0-99): ", validate_profit)
    else:
        print("Error: Invalid number of arguments")
        print("Usage: python cashout.py <back_odds> [back_stake] [target_profit_%]")
        print("Use --help for more information")
        return

    # Print inputs if provided via command line
    if args_provided:
        print("\nINPUTS")
        print(f"Back odds:\t\t{X:>10}")
        if print_stake_profit:
            print(f"Back stake:\t\t{M:>10}")
            print(f"Target profit %:\t{p:>10}")

    try:
        Y, S = calculate_hedge(X, M, p)
    except ValueError as e:
        print("\nError:", e)
        return

    # Calculate net profit
    net_profit = (p / 100.0) * M

    print("\nRESULTS")
    print(f"Hedge odds:\t\t{Y:>10.2f}")
    if print_stake_profit:
        print(f"Hedge stake:\t\t{S:>10.2f}")
        print(f"Net profit:\t\t{net_profit:>10.2f}")


if __name__ == "__main__":
    main()
