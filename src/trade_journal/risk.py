"""Position sizing, Kelly, and risk of ruin.

Sizing is arithmetic: risk a fixed share of the account on each
trade, and let the stop decide the shares. Kelly and risk of ruin
are guides, not prescriptions — full Kelly is far too aggressive
for day trading, and a risk-of-ruin number is an approximation
built on the assumption that the next 100 trades look like the
last 100, which they will not.
"""

from __future__ import annotations

import math


def position_size(
    account: float, risk_pct: float, entry: float, stop: float
) -> dict:
    """Shares to buy so a stop-out loses risk_pct of the account.

    Shares are rounded down to whole shares. A stop at or beyond
    the entry (no risk per share) sizes zero shares.
    """
    risk_per_share = abs(entry - stop)
    dollars_at_risk = account * risk_pct
    if risk_per_share <= 0 or dollars_at_risk <= 0:
        shares = 0
    else:
        shares = int(dollars_at_risk // risk_per_share)
    return {
        "shares": shares,
        "risk_per_share": round(risk_per_share, 4),
        "dollars_at_risk": round(shares * risk_per_share, 2),
        "risk_pct_of_account": (
            round(shares * risk_per_share / account * 100, 4)
            if account > 0
            else None
        ),
    }


def kelly_fraction(win_rate: float, payoff_ratio: float) -> dict:
    """Kelly fraction and its quarter — the sane version.

    f* = (p * (b + 1) - 1) / b, where p is the win rate and b is
    the payoff ratio (average win / average loss). A negative edge
    gives a fraction of zero: the Kelly answer to a losing system
    is to not bet. Full Kelly assumes identical repeated bets and
    no drawdown limit; in practice traders use a fraction of it,
    and quarter-Kelly is the usual starting point.
    """
    if payoff_ratio is None or payoff_ratio <= 0:
        return {"kelly": 0.0, "quarter_kelly": 0.0}
    f_star = (win_rate * (payoff_ratio + 1) - 1) / payoff_ratio
    if f_star <= 0:
        f_star = 0.0
    return {
        "kelly": round(f_star, 4),
        "quarter_kelly": round(f_star / 4, 4),
    }


def risk_of_ruin(
    win_rate: float,
    avg_win: float,
    avg_loss: float,
    risk_pct: float,
    ruin_pct: float,
) -> dict:
    """Approximate chance of ever losing ruin_pct of the account.

    Uses the gambler's-ruin approximation
    R = ((1 - A) / (1 + A)) ** U, where the advantage A is the
    expectancy per trade divided by the average win plus the
    average loss, and U is the number of risk units to ruin
    (ruin_pct / risk_pct). A system with no edge returns 1.0:
    ruin is certain, eventually. This is an approximation — it
    assumes every trade is an independent draw from the same
    distribution, which real trading is not.
    """
    if avg_win is None or avg_loss is None or avg_loss <= 0:
        return {"risk_of_ruin": None, "advantage": None, "units_to_ruin": None}
    expectancy = win_rate * avg_win - (1 - win_rate) * avg_loss
    if expectancy <= 0:
        return {"risk_of_ruin": 1.0, "advantage": 0.0, "units_to_ruin": None}
    advantage = expectancy / (avg_win + avg_loss)
    units = ruin_pct / risk_pct if risk_pct > 0 else None
    if units is None:
        return {"risk_of_ruin": None, "advantage": round(advantage, 4), "units_to_ruin": None}
    ruin = ((1 - advantage) / (1 + advantage)) ** units
    return {
        "risk_of_ruin": round(ruin, 8),
        "advantage": round(advantage, 4),
        "units_to_ruin": units,
    }
