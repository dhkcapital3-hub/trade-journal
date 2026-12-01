"""Trade journal: closed-trade performance, R-multiples, segments.

A trading journal answers one question: are you actually good, or
did one trade make the month? Feed it closed trades and it returns
the numbers a trader needs — win rate, expectancy, profit factor,
R-multiples, drawdown, and the breakdowns by symbol, side, setup,
and day of the week.

Every number traces back to the trades. No prices are fetched, no
broker is contacted, no trade is placed. Profit factor here is
computed on net P&L (after fees), because fees are real money.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class Trade:
    """One closed trade."""

    symbol: str
    side: str  # "long" or "short"
    entry: float
    exit: float
    shares: float
    stop: float | None = None
    fees: float = 0.0
    entry_date: str | None = None  # "YYYY-MM-DD"
    exit_date: str | None = None  # "YYYY-MM-DD"
    setup: str | None = None

    def __post_init__(self):
        if self.side not in ("long", "short"):
            raise ValueError("side must be 'long' or 'short'")
        if self.shares <= 0:
            raise ValueError("shares must be positive")


def trade_numbers(t: Trade) -> dict:
    """Per-trade numbers: gross and net P&L, risk, R-multiple."""
    direction = 1 if t.side == "long" else -1
    gross = direction * (t.exit - t.entry) * t.shares
    net = gross - t.fees
    risk = None
    r_multiple = None
    if t.stop is not None:
        risk = abs(t.entry - t.stop) * t.shares
        if risk > 0:
            r_multiple = net / risk
    cost = t.entry * t.shares
    return {
        "symbol": t.symbol,
        "side": t.side,
        "setup": t.setup,
        "exit_date": t.exit_date,
        "gross": round(gross, 2),
        "fees": round(t.fees, 2),
        "net": round(net, 2),
        "risk": round(risk, 2) if risk is not None else None,
        "r_multiple": round(r_multiple, 4) if r_multiple is not None else None,
        "return_pct": round(net / cost * 100, 4) if cost else None,
    }


def equity_curve(trades: list[Trade]) -> list[float]:
    """Cumulative net P&L after each closed trade, in trade order."""
    total = 0.0
    curve = []
    for t in trades:
        total += trade_numbers(t)["net"]
        curve.append(round(total, 2))
    return curve


def max_drawdown(curve: list[float]) -> dict:
    """Largest peak-to-trough fall on an equity curve, in dollars."""
    peak = 0.0
    peak_at = 0
    worst = 0.0
    worst_peak = 0.0
    worst_peak_at = 0
    trough_at = 0
    for i, value in enumerate(curve):
        if value > peak:
            peak = value
            peak_at = i
        fall = peak - value
        if fall > worst:
            worst = fall
            worst_peak = peak
            worst_peak_at = peak_at
            trough_at = i
    return {
        "dollars": round(worst, 2),
        "peak": round(worst_peak, 2),
        "peak_trade": worst_peak_at + 1,
        "trough_trade": trough_at + 1,
    }


def _streaks(results: list[str]) -> tuple[int, int, int]:
    """Longest win streak, longest loss streak, current streak.

    Current streak is positive for wins, negative for losses, 0 when
    there are no trades. Breakeven trades break a streak.
    """
    best_win = best_loss = 0
    run_win = run_loss = 0
    current = 0
    for r in results:
        if r == "W":
            run_win += 1
            run_loss = 0
            current = run_win if current >= 0 else 1
            best_win = max(best_win, run_win)
        elif r == "L":
            run_loss += 1
            run_win = 0
            current = -run_loss if current <= 0 else -1
            best_loss = max(best_loss, run_loss)
        else:
            run_win = run_loss = 0
            current = 0
    return best_win, best_loss, current


def summarize(trades: list[Trade], account: float | None = None) -> dict:
    """Whole-journal performance summary."""
    if not trades:
        raise ValueError("no trades to summarize")
    nums = [trade_numbers(t) for t in trades]
    nets = [n["net"] for n in nums]
    wins = [n for n in nets if n > 0]
    losses = [n for n in nets if n < 0]
    breakeven = [n for n in nets if n == 0]
    net_pnl = round(sum(nets), 2)
    gross_profit = round(sum(wins), 2)
    gross_loss = round(-sum(losses), 2)
    profit_factor = (
        round(gross_profit / gross_loss, 4) if gross_loss > 0 else None
    )
    avg_win = round(sum(wins) / len(wins), 2) if wins else None
    avg_loss = round(-sum(losses) / len(losses), 2) if losses else None
    payoff = (
        round(avg_win / avg_loss, 4)
        if avg_win is not None and avg_loss
        else None
    )
    r_values = [n["r_multiple"] for n in nums if n["r_multiple"] is not None]
    curve = equity_curve(trades)
    dd = max_drawdown(curve)
    results = ["W" if n > 0 else ("L" if n < 0 else "B") for n in nets]
    best_win, best_loss, current = _streaks(results)
    summary = {
        "n_trades": len(trades),
        "winners": len(wins),
        "losers": len(losses),
        "breakeven": len(breakeven),
        "win_rate": round(len(wins) / len(trades), 4),
        "net_pnl": net_pnl,
        "gross_profit": gross_profit,
        "gross_loss": gross_loss,
        "profit_factor": profit_factor,
        "expectancy": round(net_pnl / len(trades), 2),
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "payoff_ratio": payoff,
        "largest_win": round(max(nets), 2),
        "largest_loss": round(min(nets), 2),
        "total_r": round(sum(r_values), 4) if r_values else None,
        "avg_r": round(sum(r_values) / len(r_values), 4) if r_values else None,
        "max_drawdown": dd["dollars"],
        "max_drawdown_peak": dd["peak"],
        "max_win_streak": best_win,
        "max_loss_streak": best_loss,
        "current_streak": current,
        "total_fees": round(sum(n["fees"] for n in nums), 2),
        "fees_pct_of_gross_profit": (
            round(sum(n["fees"] for n in nums) / gross_profit * 100, 2)
            if gross_profit > 0
            else None
        ),
    }
    if account:
        summary["max_drawdown_pct_of_account"] = round(
            dd["dollars"] / account * 100, 2
        )
    return summary


def _weekday(exit_date: str | None) -> str | None:
    if not exit_date:
        return None
    try:
        return date.fromisoformat(exit_date).strftime("%A")
    except ValueError:
        return None


def segment(trades: list[Trade], by: str) -> dict:
    """Break performance down by symbol, side, setup, weekday, or month.

    Each group reports trade count, win rate, net P&L, expectancy,
    and profit factor (None when the group has no losing trades).
    """
    if by not in ("symbol", "side", "setup", "weekday", "month"):
        raise ValueError("by must be symbol, side, setup, weekday, or month")
    groups: dict[str, list[Trade]] = {}
    for t in trades:
        if by == "symbol":
            key = t.symbol
        elif by == "side":
            key = t.side
        elif by == "setup":
            key = t.setup or "unstated"
        elif by == "weekday":
            key = _weekday(t.exit_date) or "unknown"
        else:
            key = (t.exit_date or "unknown")[:7]
        groups.setdefault(key, []).append(t)
    out = {}
    for key in sorted(groups):
        sub = summarize(groups[key])
        out[key] = {
            "n_trades": sub["n_trades"],
            "win_rate": sub["win_rate"],
            "net_pnl": sub["net_pnl"],
            "expectancy": sub["expectancy"],
            "profit_factor": sub["profit_factor"],
        }
    return out


def check_journal(
    summary: dict, trades: list[Trade], account: float | None = None
) -> list[str]:
    """Warnings about the journal itself — facts only, no advice.

    A warning is not a verdict. A 10-trade journal can look great
    and still prove nothing, and one great trade can carry a month.
    """
    warnings = []
    if summary["n_trades"] < 20:
        warnings.append(
            f"Only {summary['n_trades']} trades — treat every statistic "
            "as provisional until you have at least 20."
        )
    missing_stops = sum(1 for t in trades if t.stop is None)
    if missing_stops:
        warnings.append(
            f"{missing_stops} trade(s) have no stop recorded — "
            "R-multiples cannot be computed for them."
        )
    if summary["net_pnl"] > 0 and summary["largest_win"] > 0:
        share = summary["largest_win"] / summary["net_pnl"] * 100
        if share > 25:
            warnings.append(
                f"Largest win (${summary['largest_win']:,.0f}) is "
                f"{share:.1f}% of net P&L — results depend on one trade."
            )
    if summary["fees_pct_of_gross_profit"] is not None and (
        summary["fees_pct_of_gross_profit"] > 10
    ):
        warnings.append(
            f"Fees are {summary['fees_pct_of_gross_profit']:.1f}% of gross "
            "profit — fees are eating the edge."
        )
    if summary["profit_factor"] is not None and summary["profit_factor"] < 1:
        warnings.append(
            f"Profit factor {summary['profit_factor']:.2f} is below 1 — "
            "losers outweigh winners after fees."
        )
    if (
        summary["win_rate"] < 0.4
        and summary["payoff_ratio"] is not None
        and summary["payoff_ratio"] < 1
    ):
        warnings.append(
            f"Win rate {summary['win_rate'] * 100:.1f}% with a payoff ratio "
            f"of {summary['payoff_ratio']:.2f} — wins are rarer and smaller "
            "than losses."
        )
    if account:
        if summary["max_drawdown"] / account * 100 > 20:
            warnings.append(
                f"Max drawdown ${summary['max_drawdown']:,.0f} is more than "
                "20% of the account."
            )
        over_risked = [
            t
            for t in trades
            if t.stop is not None
            and abs(t.entry - t.stop) * t.shares / account > 0.02
        ]
        if over_risked:
            warnings.append(
                f"{len(over_risked)} trade(s) risked more than 2% of the "
                "account on a single trade."
            )
    return warnings


def load_trades_csv(path: str) -> list[Trade]:
    """Load closed trades from a CSV.

    Columns: symbol,side,entry,exit,shares,stop,fees,entry_date,
    exit_date,setup. Only symbol, side, entry, exit, and shares are
    required; stop, fees, dates, and setup may be left blank.
    """
    import csv

    trades = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            stop = row.get("stop") or ""
            fees = row.get("fees") or ""
            trades.append(
                Trade(
                    symbol=row["symbol"],
                    side=row["side"].strip().lower(),
                    entry=float(row["entry"]),
                    exit=float(row["exit"]),
                    shares=float(row["shares"]),
                    stop=float(stop) if stop.strip() else None,
                    fees=float(fees) if fees.strip() else 0.0,
                    entry_date=row.get("entry_date") or None,
                    exit_date=row.get("exit_date") or None,
                    setup=row.get("setup") or None,
                )
            )
    return trades
