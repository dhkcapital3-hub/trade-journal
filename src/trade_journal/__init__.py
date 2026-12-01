"""Trade Journal — small, auditable day-trading journal.

Closed-trade performance, R-multiples, drawdown, and risk of ruin,
from a CSV of trades. No API keys, no network calls, no broker
connection, no black box. Every number traces back to the trades,
and every draft summary is marked for human review before it goes
anywhere.
"""

from .commentary import draft_summary
from .journal import (
    Trade,
    check_journal,
    equity_curve,
    load_trades_csv,
    max_drawdown,
    segment,
    summarize,
    trade_numbers,
)
from .risk import kelly_fraction, position_size, risk_of_ruin

__all__ = [
    "Trade",
    "check_journal",
    "draft_summary",
    "equity_curve",
    "kelly_fraction",
    "load_trades_csv",
    "max_drawdown",
    "position_size",
    "risk_of_ruin",
    "segment",
    "summarize",
    "trade_numbers",
]

__version__ = "0.1.0"
