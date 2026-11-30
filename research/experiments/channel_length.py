"""
Experiment: how many bars does the Turtle "20-day" entry channel really use?

Two tests with fake bars:

  Test A - rising prices (bar k has close k).
      The highest close is the NEWEST bar in the channel.
      Tells us: is today excluded?

  Test B - falling prices (bar k has close 100 - k).
      The highest close is the OLDEST bar in the channel.
      Tells us: where does the channel start, i.e. how many bars long is it?

Run from the repo root:
    python3 research/experiments/channel_length.py
"""

from engine_snapshot import get_highest_price      # the engine's channel function, as fixed in the audit

DAY_PERIOD = 20
i = 24                                  # "today" is bar 24

# Like runner.py: the engine gets every bar up to and including today.

# ---- Test A: rising prices -> max = newest channel bar ----
rising = [{"close": k} for k in range(25)]
high = get_highest_price(rising[:i + 1], DAY_PERIOD)
print(f"Test A (rising):  channel high = {high}  -> newest bar used is {high}, today (24) excluded: {high != 24}")

# ---- Test B: falling prices -> max = oldest channel bar ----
falling = [{"close": 100 - k} for k in range(25)]
high = get_highest_price(falling[:i + 1], DAY_PERIOD)
oldest_bar = 100 - high
print(f"Test B (falling): channel high = {high}  -> oldest bar used is {oldest_bar}")

print(f"Channel = bars {oldest_bar}..23 = {23 - oldest_bar + 1} bars (a true {DAY_PERIOD}-day channel is 20 bars: 4..23)")
