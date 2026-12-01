# trade-journal

[![Tests](https://github.com/dhkcapital3-hub/trade-journal/actions/workflows/tests.yml/badge.svg)](https://github.com/dhkcapital3-hub/trade-journal/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A small, auditable day-trading journal. Feed it closed trades and it
tells you whether you are actually good — win rate, expectancy,
profit factor, R-multiples, drawdown, and the breakdowns by symbol,
side, setup, and day of the week — plus honest position sizing,
Kelly, and risk of ruin.

No API keys. No network calls. No broker connection. No trades
placed. Every number traces back to the trades you entered, and
every draft summary is marked for human review before it goes
anywhere.

## Who it's for

Day traders who keep a journal in a spreadsheet and want the real
answers without building the math: am I profitable after fees, which
setups work, which days bleed money, and how much can I risk per
trade without a realistic chance of blowing up the account.

## Install

```bash
pip install trade-journal
```

Or from source:

```bash
git clone https://github.com/dhkcapital3-hub/trade-journal.git
cd trade-journal
pip install -e ".[dev]"
```

## Quick start

```bash
trade-journal --example
trade-journal --csv examples/sample_trades.csv --account 100000
```

## Example (verified)

10 closed trades, Nov 2–13, 2026, $100,000 account:

- Net P&L: **$7,130** after $20 in fees
- Win rate: **60.0%** (6 winners, 4 losers)
- Profit factor: **4.02** (net basis — after fees)
- Expectancy: **$713** per trade; average win $1,581, average loss $590
- R: **0.83R** average, **8.27R** total
- Largest win $3,498 (NVDA), largest loss −$1,002 (NVDA)
- Max drawdown: **$1,002** (1.0% of the account)
- Streaks: longest win 3, longest loss 2, current +3 wins

By symbol: AAPL +$2,892 (75% win), TSLA +$1,744 (67%), NVDA +$2,494 (33%).
By side: long +$6,884 (62.5% win), short +$246 (50%).
By setup: breakout +$5,388 (67% win), pullback +$1,742 (50%).
By weekday: Monday +$2,496, Tuesday −$1,604, Wednesday +$2,496, Thursday +$246, Friday +$3,496.

Risk at 1% per trade, 20% ruin threshold: position size at a $200
entry with a $195 stop is **200 shares** ($1,000 at risk); Kelly
**45.1%** of the account (quarter-Kelly 11.3% — full Kelly is far
too aggressive for day trading); chance of ever losing 20% of the
account **≈ 0.0001%** — with the caveat that this assumes the next
100 trades look like the last 10, which they will not.

The journal itself flags two things in this example: only 10 trades,
so every statistic is provisional; and the largest win is 49.1% of
net P&L, so the results depend on one trade.

## CSV format

`symbol,side,entry,exit,shares,stop,fees,entry_date,exit_date,setup`

Only `symbol`, `side`, `entry`, `exit`, and `shares` are required.
`stop` may be blank (R-multiples are skipped for that trade),
`fees` defaults to 0, dates use `YYYY-MM-DD`, `setup` is a free-text
label like `breakout` or `pullback`.

## Definitions

- **Profit factor** is gross profit / gross loss on a net basis
  (after fees). Below 1 means losers outweigh winners.
- **Expectancy** is net P&L divided by the number of trades — what
  one more average trade is worth.
- **R-multiple** is a trade's net P&L divided by what it risked
  (entry minus stop, times shares). 1R means the trade made exactly
  what it risked.
- **Max drawdown** is the largest peak-to-trough fall on the
  closed-trade equity curve, in dollars.
- **Kelly fraction** is `(p × (b + 1) − 1) / b`, where `p` is the win
  rate and `b` is the payoff ratio (average win / average loss). A
  losing system returns 0: the Kelly answer is to not bet.
- **Risk of ruin** uses the gambler's-ruin approximation
  `((1 − A) / (1 + A)) ^ U`, where the advantage `A` is expectancy
  divided by average win plus average loss, and `U` is the number
  of risk units to ruin (ruin threshold / risk per trade). A system
  with no edge returns 1.0: ruin is certain, eventually. It is an
  approximation — it assumes every trade is an independent draw
  from the same distribution, which real trading is not.

## Companion tools

- [monte-carlo-simulator](https://github.com/dhkcapital3-hub/monte-carlo-simulator) — feed this journal's win rate in and simulate the account's future paths and runway.
- [ai-cfo-toolkit](https://github.com/dhkcapital3-hub/ai-cfo-toolkit) — variance analysis, run-rate forecasts, cash runway, and a monthly CFO pack for a small business.
- [mini-treasurer](https://github.com/dhkcapital3-hub/mini-treasurer) — idle-cash yield ladder for cash sitting outside the trading account.
- [pricing-and-break-even-calculator](https://github.com/dhkcapital3-hub/pricing-and-break-even-calculator) — break-even, margin of safety, and discount impact for a small business.

## License

MIT. See [LICENSE](LICENSE).
