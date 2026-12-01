"""Tests for trade-journal v0.1.0."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from trade_journal import (
    Trade,
    check_journal,
    draft_summary,
    equity_curve,
    kelly_fraction,
    load_trades_csv,
    max_drawdown,
    position_size,
    risk_of_ruin,
    segment,
    summarize,
    trade_numbers,
)
from trade_journal.cli import EXAMPLE_TRADES, main

EXAMPLE_CSV = Path(__file__).resolve().parents[1] / "examples" / "sample_trades.csv"


def test_trade_numbers_long_winner():
    n = trade_numbers(EXAMPLE_TRADES[0])
    assert n["gross"] == 1000
    assert n["net"] == 998
    assert n["risk"] == 500
    assert n["r_multiple"] == 1.996
    assert n["return_pct"] == 4.99


def test_trade_numbers_short_loser():
    n = trade_numbers(EXAMPLE_TRADES[3])
    assert n["gross"] == -750
    assert n["net"] == -752
    assert n["risk"] == 500
    assert n["r_multiple"] == -1.504


def test_trade_numbers_breakeven_is_a_loser_after_fees():
    n = trade_numbers(EXAMPLE_TRADES[4])
    assert n["gross"] == 0
    assert n["net"] == -2
    assert n["r_multiple"] == -0.002


def test_trade_numbers_no_stop_means_no_r():
    t = Trade("AAPL", "long", 200, 210, 100, fees=2)
    n = trade_numbers(t)
    assert n["risk"] is None
    assert n["r_multiple"] is None


def test_example_summary_numbers():
    s = summarize(EXAMPLE_TRADES, account=100000)
    assert s["n_trades"] == 10
    assert s["winners"] == 6
    assert s["losers"] == 4
    assert s["breakeven"] == 0
    assert s["win_rate"] == 0.6
    assert s["net_pnl"] == 7130
    assert s["gross_profit"] == 9488
    assert s["gross_loss"] == 2358
    assert round(s["profit_factor"], 3) == 4.024
    assert s["expectancy"] == 713.0
    assert s["avg_win"] == 1581.33
    assert s["avg_loss"] == 589.5
    assert round(s["payoff_ratio"], 4) == 2.6825
    assert s["largest_win"] == 3498
    assert s["largest_loss"] == -1002
    assert s["total_r"] == 8.268
    assert s["avg_r"] == 0.8268
    assert s["max_drawdown"] == 1002
    assert s["max_drawdown_pct_of_account"] == 1.0
    assert s["max_win_streak"] == 3
    assert s["max_loss_streak"] == 2
    assert s["current_streak"] == 3
    assert s["total_fees"] == 20
    assert s["fees_pct_of_gross_profit"] == 0.21


def test_equity_curve_and_drawdown():
    curve = equity_curve(EXAMPLE_TRADES)
    assert curve == [998, 396, 1894, 1142, 1140, 2638, 1636, 2634, 3632, 7130]
    dd = max_drawdown(curve)
    assert dd["dollars"] == 1002
    assert dd["peak"] == 2638
    assert dd["peak_trade"] == 6
    assert dd["trough_trade"] == 7


def test_segment_by_symbol():
    seg = segment(EXAMPLE_TRADES, "symbol")
    assert seg["AAPL"]["net_pnl"] == 2892
    assert seg["AAPL"]["win_rate"] == 0.75
    assert seg["TSLA"]["net_pnl"] == 1744
    assert seg["NVDA"]["net_pnl"] == 2494


def test_segment_by_side():
    seg = segment(EXAMPLE_TRADES, "side")
    assert seg["long"]["net_pnl"] == 6884
    assert seg["long"]["win_rate"] == 0.625
    assert seg["short"]["net_pnl"] == 246
    assert seg["short"]["win_rate"] == 0.5


def test_segment_by_setup():
    seg = segment(EXAMPLE_TRADES, "setup")
    assert seg["breakout"]["net_pnl"] == 5388
    assert seg["pullback"]["net_pnl"] == 1742


def test_segment_by_weekday():
    seg = segment(EXAMPLE_TRADES, "weekday")
    assert seg["Monday"]["net_pnl"] == 2496
    assert seg["Tuesday"]["net_pnl"] == -1604
    assert seg["Wednesday"]["net_pnl"] == 2496
    assert seg["Thursday"]["net_pnl"] == 246
    assert seg["Friday"]["net_pnl"] == 3496


def test_position_size_one_percent_risk():
    s = position_size(100000, 0.01, 200, 195)
    assert s["shares"] == 200
    assert s["dollars_at_risk"] == 1000
    assert s["risk_pct_of_account"] == 1.0


def test_position_size_zero_when_no_risk_per_share():
    assert position_size(100000, 0.01, 200, 200)["shares"] == 0


def test_kelly_fraction_example():
    k = kelly_fraction(0.6, 2.6825)
    assert k["kelly"] == 0.4509
    assert k["quarter_kelly"] == 0.1127


def test_kelly_is_zero_for_losing_system():
    assert kelly_fraction(0.4, 1.0)["kelly"] == 0.0


def test_risk_of_ruin_example_is_tiny():
    r = risk_of_ruin(0.6, 1581.33, 589.5, 0.01, 0.20)
    assert r["advantage"] == 0.3284
    assert 0 < r["risk_of_ruin"] < 1e-5
    assert r["units_to_ruin"] == 20


def test_risk_of_ruin_is_certain_without_edge():
    assert risk_of_ruin(0.4, 100, 100, 0.01, 0.20)["risk_of_ruin"] == 1.0
    assert risk_of_ruin(0.5, 100, 100, 0.01, 0.20)["risk_of_ruin"] == 1.0


def test_checks_flag_small_sample_and_one_big_trade():
    s = summarize(EXAMPLE_TRADES, account=100000)
    warnings = check_journal(s, EXAMPLE_TRADES, account=100000)
    assert any("Only 10 trades" in w for w in warnings)
    assert any("49.1% of net P&L" in w for w in warnings)
    assert not any("no stop" in w for w in warnings)


def test_checks_flag_missing_stop():
    trades = [Trade("AAPL", "long", 200, 210, 100, fees=2)]
    s = summarize(trades)
    warnings = check_journal(s, trades)
    assert any("no stop" in w for w in warnings)


def test_commentary_repeats_real_numbers_and_warns():
    s = summarize(EXAMPLE_TRADES, account=100000)
    text = draft_summary(s)
    assert "$7,130" in text
    assert "60.0%" in text
    assert "does not predict future results" in text
    assert "Human review required" in text


def test_csv_mode_matches_example():
    trades = load_trades_csv(str(EXAMPLE_CSV))
    assert len(trades) == 10
    s = summarize(trades, account=100000)
    assert s["net_pnl"] == 7130
    assert s["win_rate"] == 0.6


def test_validation_errors():
    with pytest.raises(ValueError):
        Trade("AAPL", "sideways", 200, 210, 100)
    with pytest.raises(ValueError):
        summarize([])
    with pytest.raises(ValueError):
        segment(EXAMPLE_TRADES, "hour")


def test_cli_example_runs():
    assert main(["--example"]) == 0
    assert main(["--csv", str(EXAMPLE_CSV)]) == 0
