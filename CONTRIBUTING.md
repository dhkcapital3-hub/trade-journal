# Contributing to trade-journal

Thanks for stopping by. A few house rules keep this tool trustworthy.

## What this tool is

A small, auditable day-trading journal. It answers whether a trader
is actually profitable after fees, which setups work, and how much
risk per trade is sane. It never fetches prices, never connects to a
broker, and never places a trade.

## Ground rules

- **No network calls, no API keys.** Every number must trace back
  to trades the user entered.
- **No invented causes.** Draft commentary repeats numbers the
  journal produced and is always marked for human review.
- **Every number in the README must be verified.** If you change a
  calculation, re-run the example and update the README with the
  real output — never hand-edit a number.
- **Tests for every calculation.** Add a test with the expected
  value computed by hand before the code change, not after.

## Workflow

```bash
pip install -e ".[dev]"
python -m pytest tests -q
trade-journal --example
```

Keep pull requests small and focused: one calculation or one
feature per PR, with tests.
