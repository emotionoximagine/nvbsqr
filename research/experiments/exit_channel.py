# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
Experiment: is the Turtle 10-day exit channel really 10 days?

Hand-made prices for a LONG position (System 1: exit on a 10-day low close):

    index:  0    1    2   3   4   5   6   7   8   9   10   11
    close: 100   95   97  97  97  97  97  97  97  97  97   96   <- today = 96

The 10 closes BEFORE today are indexes 1..10 -> lowest = 95.
Today's close (96) is above 95, so a true 10-day exit must NOT fire.
The 9 closes before today (2..10) have lowest 97, so a 9-day exit WOULD fire.

Run from the repo root:
    python3 research/experiments/exit_channel.py
"""

from engine_snapshot import exit_channel_low, set_implied_stop_long   # as fixed in the audit

DAY_PERIOD = 20   # System 1 -> 10-bar exit channel

closes = [100, 95, 97, 97, 97, 97, 97, 97, 97, 97, 97, 96]
history = [{"close": c} for c in closes]
today = history[-1]["close"]

# Old rule: lowest of the last 10 closes INCLUDING today (what the code did before the fix)
old_level = min(b["close"] for b in history[-10:])
# New rule: lowest of the 10 closes BEFORE today
new_level = exit_channel_low(history, DAY_PERIOD)

print(f"today's close          : {today}")
print(f"old level (incl today) : {old_level}  -> exit? {today <= old_level}")
print(f"new level (10 before)  : {new_level}  -> exit? {today <= new_level}")

# The level shown to subscribers must be tomorrow's: the 10 closes before tomorrow
# are indexes 2..11 (today included) -> lowest = 96.
print(f"shown for tomorrow     : {set_implied_stop_long(history, DAY_PERIOD)}  (expected 96)")
