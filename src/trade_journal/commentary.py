"""Deterministic draft commentary for a trade journal.

The text only repeats numbers the journal actually produced. A
journal describes the past; it does not predict future results,
and ten trades prove nothing — the draft says so wherever the
sample is small. Always marked for human review.
"""

from __future__ import annotations


def draft_summary(summary: dict) -> str:
    """Write a first-draft, one-paragraph summary of a journal."""
    lines = [
        f"Draft trade journal summary ({summary['n_trades']} closed "
        f"trades): net P&L ${summary['net_pnl']:,.0f} after fees, "
        f"win rate {summary['win_rate'] * 100:.1f}% "
        f"({summary['winners']} winners, {summary['losers']} losers).",
        f"Expectancy ${summary['expectancy']:,.0f} per trade; profit "
        f"factor {summary['profit_factor']:.2f}."
        if summary["profit_factor"] is not None
        else f"Expectancy ${summary['expectancy']:,.0f} per trade; no "
        "losing trades, so no profit factor.",
    ]
    if summary["avg_r"] is not None:
        lines.append(
            f"Average {summary['avg_r']:.2f}R per trade "
            f"({summary['total_r']:.2f}R total); largest win "
            f"${summary['largest_win']:,.0f}, largest loss "
            f"${summary['largest_loss']:,.0f}."
        )
    lines.append(
        f"Max drawdown ${summary['max_drawdown']:,.0f} on the closed-trade "
        f"equity curve; longest win streak {summary['max_win_streak']}, "
        f"longest loss streak {summary['max_loss_streak']}."
    )
    if summary["n_trades"] < 20:
        lines.append(
            f"Only {summary['n_trades']} trades — treat every number here "
            "as provisional."
        )
    lines.append(
        "A journal describes the past; it does not predict future "
        "results. Human review required before sharing."
    )
    return " ".join(lines)
