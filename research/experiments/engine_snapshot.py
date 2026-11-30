# free signals: https://194-242-56-10.sslip.io/m/gh
"""
A frozen copy of the Turtle engine's channel functions, as fixed during the audit (research/docs/AUDIT.md,
findings 1 and 3), so the two channel experiments run on their own.

Copied unchanged from the engine's trading.py. Every function receives ``history``: all bars up to and
including today, oldest first (history[-1] is today). A Python slice stops BEFORE its end index, so
history[a:-1] never includes today.
"""


def implied_stop_lookback_bars(day_period: int) -> int:
    """Trailing exit channel length (prior closes, today excluded).

    Classic Turtle: System 1 (20d) → 10 closes; System 2 (55d) → 20 closes (not half).
    For other ``day_period``, use half rounded, at least 1 bar.
    """
    dp = max(1, int(day_period))
    if dp >= 55:
        return 20
    return max(1, round(dp / 2))


def get_highest_price(history, day_period: int):
    """Highest close of the ``day_period`` bars before today (entry channel for longs).

    history[-(n + 1):-1] = the n bars before today, e.g. n = 20 -> 20 bars, today excluded.
    """
    n = max(1, int(day_period))
    lookback = history[-(n + 1):-1]
    if not lookback:
        return float("inf")
    return max(b["close"] for b in lookback)


def exit_channel_low(history, day_period):
    """Exit level for TODAY's check (longs): lowest close of the n bars before today.

    history[-(n + 1):-1] excludes today. Including today would compare today's close
    against itself, which silently shrinks a 10-day exit to 9 days.
    """
    n = implied_stop_lookback_bars(day_period)
    lookback = history[-(n + 1):-1]
    if not lookback:
        return 0
    return min(b["close"] for b in lookback)


def set_implied_stop_long(history, day_period):
    """Exit level for TOMORROW's check (longs): lowest of the last n closes, today included.

    Tomorrow, today becomes one of "the n bars before", so this is the level tomorrow's
    close will be checked against. Stored in state and shown to subscribers.
    """
    n = implied_stop_lookback_bars(day_period)
    lookback = history[-n:]
    if not lookback:
        return 0
    return min(b["close"] for b in lookback)
