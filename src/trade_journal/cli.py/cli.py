"""Command line: summarize a trade journal and print the report.

Usage:
    python -m trade_journal.cli --example
    python -m trade_journal.cli --csv examples/sample_trades.csv --account 100000
"""

from __future__ import annotations

import argparse
import json
import sys

from .commentary import draft_summary
from .journal import (
    Trade,
    check_journal,
    load_trades_csv,
    segment,
    summarize,
)
from .risk import kelly_fraction, position_size, risk_of_ruin

EXAMPLE_TRADES = [
    Trade("AAPL", "long", 200, 210, 100, stop=195, fees=2,
          entry_date="2026-11-02", exit_date="2026-11-02", setup="breakout"),
    Trade("AAPL", "long", 200, 194, 100, stop=195, fees=2,
          entry_date="2026-11-03", exit_date="2026-11-03", setup="breakout"),
    Trade("TSLA", "long", 300, 330, 50, stop=290, fees=2,
          entry_date="2026-11-04", exit_date="2026-11-04", setup="breakout"),
    Trade("TSLA", "short", 300, 315, 50, stop=310, fees=2,
          entry_date="2026-11-05", exit_date="2026-11-05", setup="pullback"),
    Trade("NVDA", "long", 150, 150, 100, stop=140, fees=2,
          entry_date="2026-11-06", exit_date="2026-11-06", setup="pullback"),
    Trade("AAPL", "long", 210, 225, 100, stop=200, fees=2,
          entry_date="2026-11-09", exit_date="2026-11-09", setup="pullback"),
    Trade("NVDA", "long", 160, 140, 50, stop=150, fees=2,
          entry_date="2026-11-10", exit_date="2026-11-10", setup="breakout"),
    Trade("TSLA", "long", 320, 340, 50, stop=310, fees=2,
          entry_date="2026-11-11", exit_date="2026-11-11", setup="pullback"),
    Trade("AAPL", "short", 220, 210, 100, stop=230, fees=2,
          entry_date="2026-11-12", exit_date="2026-11-12", setup="breakout"),
    Trade("NVDA", "long", 140, 175, 100, stop=130, fees=2,
          entry_date="2026-11-13", exit_date="2026-11-13", setup="breakout"),
]

EXAMPLE_ACCOUNT = 100000.0


def _print_report(trades, account, risk_pct, ruin_pct):
    summary = summarize(trades, account=account)
    print(f"Trade journal: {summary['n_trades']} closed trades")
    print(f"Net P&L: ${summary['net_pnl']:,.0f} after "
          f"${summary['total_fees']:,.0f} in fees")
    print(f"Win rate: {summary['win_rate'] * 100:.1f}% "
          f"({summary['winners']}W / {summary['losers']}L / "
          f"{summary['breakeven']} breakeven)")
    if summary["profit_factor"] is not None:
        print(f"Profit factor: {summary['profit_factor']:.2f}")
    print(f"Expectancy: ${summary['expectancy']:,.0f} per trade; "
          f"avg win ${summary['avg_win']:,.0f}, "
          f"avg loss ${summary['avg_loss']:,.0f}")
    if summary["avg_r"] is not None:
        print(f"R: {summary['avg_r']:.2f}R average, "
              f"{summary['total_r']:.2f}R total")
    print(f"Largest win: ${summary['largest_win']:,.0f}; "
          f"largest loss: ${summary['largest_loss']:,.0f}")
    print(f"Max drawdown: ${summary['max_drawdown']:,.0f}"
          + (f" ({summary['max_drawdown_pct_of_account']:.2f}% of account)"
             if "max_drawdown_pct_of_account" in summary else ""))
    print(f"Streaks: longest win {summary['max_win_streak']}, "
          f"longest loss {summary['max_loss_streak']}, "
          f"current {summary['current_streak']:+d}")
    print("\nBy symbol:")
    for key, v in segment(trades, "symbol").items():
        print(f"  {key}: {v['n_trades']} trades, "
              f"{v['win_rate'] * 100:.0f}% win, "
              f"${v['net_pnl']:,.0f} net")
    print("By side:")
    for key, v in segment(trades, "side").items():
        print(f"  {key}: {v['n_trades']} trades, "
              f"{v['win_rate'] * 100:.0f}% win, "
              f"${v['net_pnl']:,.0f} net")
    print("By setup:")
    for key, v in segment(trades, "setup").items():
        print(f"  {key}: {v['n_trades']} trades, "
              f"{v['win_rate'] * 100:.0f}% win, "
              f"${v['net_pnl']:,.0f} net")
    print("By weekday:")
    for key, v in segment(trades, "weekday").items():
        print(f"  {key}: {v['n_trades']} trades, "
              f"{v['win_rate'] * 100:.0f}% win, "
              f"${v['net_pnl']:,.0f} net")
    sizing = position_size(account, risk_pct, 200, 195)
    kelly = kelly_fraction(summary["win_rate"], summary["payoff_ratio"])
    ror = risk_of_ruin(summary["win_rate"], summary["avg_win"],
                       summary["avg_loss"], risk_pct, ruin_pct)
    print(f"\nRisk (account ${account:,.0f}, {risk_pct * 100:.0f}% per trade):")
    print(f"  Position size at $200 entry, $195 stop: "
          f"{sizing['shares']} shares "
          f"(${sizing['dollars_at_risk']:,.0f} at risk)")
    print(f"  Kelly: {kelly['kelly'] * 100:.1f}% of account; "
          f"quarter-Kelly: {kelly['quarter_kelly'] * 100:.1f}%")
    if ror["risk_of_ruin"] is not None:
        print(f"  Chance of ever losing {ruin_pct * 100:.0f}% of the "
              f"account: {ror['risk_of_ruin'] * 100:.4f}%")
    warnings = check_journal(summary, trades, account=account)
    if warnings:
        print("\nJournal warnings:")
        for w in warnings:
            print(f"  - {w}")
    print("\n" + draft_summary(summary))


def _from_csv(path, account, risk_pct, ruin_pct):
    trades = load_trades_csv(path)
    _print_report(trades, account, risk_pct, ruin_pct)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Trade Journal")
    p.add_argument("--example", action="store_true",
                   help="Run the built-in example")
    p.add_argument("--csv", help="Path to a closed-trades CSV "
                   "(symbol,side,entry,exit,shares,stop,fees,entry_date,exit_date,setup)")
    p.add_argument("--account", type=float, default=EXAMPLE_ACCOUNT,
                   help="Account size in dollars")
    p.add_argument("--risk-pct", type=float, default=0.01,
                   help="Risk per trade as a fraction (default 0.01)")
    p.add_argument("--ruin-pct", type=float, default=0.20,
                   help="Ruin threshold as a fraction of the account (default 0.20)")
    args = p.parse_args(argv)
    if args.example:
        _print_report(EXAMPLE_TRADES, args.account,
                      args.risk_pct, args.ruin_pct)
        return 0
    if args.csv:
        return _from_csv(args.csv, args.account,
                         args.risk_pct, args.ruin_pct)
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
