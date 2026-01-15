#!/usr/bin/env python3
"""
Arbitrage Calculator - Finds arbitrage opportunities across multiple bookmakers.

This tool helps identify profitable arbitrage opportunities (or losses) across
different bookmakers on 3-way outcomes (1-X-2), such as in soccer betting.
"""

import sys


def validate_odds(odds, label="Odds"):
    """Validate that odds value is greater than 1."""
    if odds <= 1:
        raise ValueError(f"{label} must be greater than 1 (received: {odds})")
    return odds


def validate_stake(stake, label="Stake"):
    """Validate that stake value is positive."""
    if stake <= 0:
        raise ValueError(f"{label} must be greater than 0 (received: {stake})")
    return stake


def calculate_arbitrage(total_stake, bookmakers):
    """
    Calculate arbitrage opportunity across multiple bookmakers.
    
    Args:
        total_stake: Total amount to distribute across bets
        bookmakers: List of tuples (name, odds_1, odds_X, odds_2)
    
    Returns:
        Dictionary with arbitrage results
    """
    # Find best odds for each outcome and which bookie offers them
    best_odds_1 = max(b[1] for b in bookmakers)
    best_bookie_1 = next(b[0] for b in bookmakers if b[1] == best_odds_1)
    
    best_odds_X = max(b[2] for b in bookmakers)
    best_bookie_X = next(b[0] for b in bookmakers if b[2] == best_odds_X)
    
    best_odds_2 = max(b[3] for b in bookmakers)
    best_bookie_2 = next(b[0] for b in bookmakers if b[3] == best_odds_2)
    
    # Calculate overround (sum of inverse odds)
    overround = 1 / best_odds_1 + 1 / best_odds_X + 1 / best_odds_2
    
    # Calculate stakes for each outcome
    stake_1 = (total_stake / best_odds_1) / overround
    stake_X = (total_stake / best_odds_X) / overround
    stake_2 = (total_stake / best_odds_2) / overround
    
    # Calculate profit/loss for each outcome
    profit_1 = stake_1 * best_odds_1 - total_stake
    profit_X = stake_X * best_odds_X - total_stake
    profit_2 = stake_2 * best_odds_2 - total_stake
    
    # Calculate net profit percentage
    net_profit_pct = (profit_1 / total_stake) * 100
    
    return {
        "overround": overround,
        "best_odds_1": best_odds_1,
        "best_bookie_1": best_bookie_1,
        "best_odds_X": best_odds_X,
        "best_bookie_X": best_bookie_X,
        "best_odds_2": best_odds_2,
        "best_bookie_2": best_bookie_2,
        "stake_1": stake_1,
        "stake_X": stake_X,
        "stake_2": stake_2,
        "profit_1": profit_1,
        "profit_X": profit_X,
        "profit_2": profit_2,
        "total_stake": total_stake,
        "net_profit_pct": net_profit_pct,
    }


def print_help():
    """Print help message and usage information."""
    print("""
Arbitrage Calculator

DESCRIPTION:
    Identifies arbitrage opportunities (or losses) across multiple bookmakers
    on 3-way outcomes (1-X-2).

USAGE:
    python arb.py <total_stake> <bookie1> <o1> <oX> <o2> 
                   [<bookie2> <o1> <oX> <o2> ...]

ARGUMENTS:
    total_stake         Total amount to distribute (must be > 0)
    bookyN              Name of the bookmaker
    o1, oX, o2          Odds for outcomes 1, X, and 2 (all must be > 1)

EXAMPLE:
    python arb.py 100 winbet 2.43 3.80 3.05 betano 2.32 3.30 3.15 \\
                      efbet 2.50 3.52 2.98 pinnacle 2.35 3.34 3.19

    Shows arbitrage across 4 bookmakers with 100 total stake.
    
    Positive profit = arbitrage opportunity
    Negative profit = no arbitrage opportunity

OPTIONS:
    -h, --help          Show this help message and exit
""")


def main():
    """Main entry point for the arbitrage calculator."""
    print("Arbitrage Calculator")
    print("--------------------")

    # Check for help flag
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print_help()
        return

    # Validate minimum arguments
    if len(sys.argv) < 7:
        print("Error: Minimum arguments required: <total_stake> <bookie> <o1> <oX> <o2>")
        print("Use --help for more information")
        return

    try:
        total_stake = validate_stake(float(sys.argv[1]), "Total stake")
        
        # Parse bookmakers and odds
        bookmakers = []
        i = 2
        while i < len(sys.argv):
            if i + 3 > len(sys.argv):
                raise ValueError(f"Incomplete bookmaker data at position {i}")
            
            bookie_name = sys.argv[i]
            odds_1 = validate_odds(float(sys.argv[i + 1]), f"{bookie_name} odds (1)")
            odds_X = validate_odds(float(sys.argv[i + 2]), f"{bookie_name} odds (X)")
            odds_2 = validate_odds(float(sys.argv[i + 3]), f"{bookie_name} odds (2)")
            
            bookmakers.append((bookie_name, odds_1, odds_X, odds_2))
            i += 4

    except ValueError as e:
        print(f"Error: {e}")
        print("Use --help for more information")
        return

    # Calculate arbitrage
    try:
        result = calculate_arbitrage(total_stake, bookmakers)
    except ValueError as e:
        print(f"Error: {e}")
        return

    # Display results
    print("\nBOOKMAKERS")
    for bookie, o1, oX, o2 in bookmakers:
        print(f"  {bookie:<12} 1: {o1:>6.2f}  X: {oX:>6.2f}  2: {o2:>6.2f}")

    print("\nBEST ODDS")
    print(f"  Outcome 1:\t\t{result['best_odds_1']:>10.2f}")
    print(f"  Outcome X:\t\t{result['best_odds_X']:>10.2f}")
    print(f"  Outcome 2:\t\t{result['best_odds_2']:>10.2f}")

    print("\nANALYSIS")
    print(f"  Overround:\t\t{result['overround']:>10.4f}")
    if result['overround'] > 1:
        margin = (result['overround'] - 1) * 100
        print(f"  Margin (vs. fair):\t{margin:>10.2f}%")
    else:
        advantage = (1 - result['overround']) * 100
        print(f"  Advantage:\t\t{advantage:>10.2f}%")

    print("\nSTAKES")
    print(f"  Total stake:\t\t{result['total_stake']:>10.2f}")
    print(f"  Stake on 1 at {result['best_bookie_1']:<9} {result['stake_1']:>10.2f}")
    print(f"  Stake on X at {result['best_bookie_X']:<9} {result['stake_X']:>10.2f}")
    print(f"  Stake on 2 at {result['best_bookie_2']:<9} {result['stake_2']:>10.2f}")

    print("\nPROFIT/LOSS")
    print(f"  If 1 wins:\t\t{result['profit_1']:>10.2f}")
    print(f"  If X wins:\t\t{result['profit_X']:>10.2f}")
    print(f"  If 2 wins:\t\t{result['profit_2']:>10.2f}")
    print(f"  Net profit %:\t\t{result['net_profit_pct']:>10.2f}%")


if __name__ == "__main__":
    main()
