#!/usr/bin/env python3
"""Call the Bitcoin number, v2 — make.fun entry.

Writes one price call for 00:00 UTC on 8 December 2026 plus one
sentence of reasoning to $MAKEFUN_OUTPUT_DIR/entry.txt (gate: 1-280
UTF-8 characters, one line, starting with the price).

Thesis, checked against the live tape on 6 December 2026 (~09:50 UTC):
Bitcoin trades near $43,900 after a -27% week. The washout low printed
$40,787 on 5 December, the close recovered to $43,028, and the rising
200-week moving average sits near $44,620 — a level the whole market
watches. Sellers are exhausted after the flush from $59,636 (1 Dec
close); dip buyers have defended every probe below $41,000. So price
pins the moving average into 8 December instead of running away in
either direction: the call names that magnet level, and the reasoning
names the washout, the average and the exhaustion behind a near-flat
number — a flat call for a flat tape.
"""

import os
import sys

# Levels read off the live tape on 6 Dec 2026: the washout low, the
# magnet level, and the spot the call is measured from.
LEVELS = {
    "washout_low": 40800,   # 5 Dec 2026 low, rounded
    "magnet": 44620,        # rising 200-week moving average, near
    "spot": 43900,          # BTC/USD around 09:50 UTC, 6 Dec 2026
}

REASON_BITS = (
    "Bitcoin pins the rising 200-week moving average after the "
    "$40,800 washout, with sellers exhausted and dip buyers "
    "defending the line into 8 December."
)

CALL = "$%s \u2014 %s" % ("{:,}".format(LEVELS["magnet"]), REASON_BITS)


def sanity():
    """Guard against a stale call: the magnet level must sit above the
    washout low and within a short walk of spot, or the tape has moved
    on and the number no longer describes the market it claims."""
    if not LEVELS["washout_low"] < LEVELS["magnet"]:
        return "magnet level is not above the washout low"
    drift = abs(LEVELS["magnet"] - LEVELS["spot"]) / LEVELS["spot"]
    if drift > 0.10:
        return "magnet level is %.1f%% from spot, call is stale" % (
            drift * 100,
        )
    return None


def check(text):
    """Gate the artifact the way the sealed scorer will."""
    if not text or not text.strip():
        return "entry is empty"
    if len(text) > 280:
        return "entry is %d chars, gate is 1-280" % len(text)
    if "\n" in text or "\r" in text:
        return "entry must be one line"
    if not text.startswith("$"):
        return "entry must start with the price call"
    return None


def main():
    stale = sanity()
    if stale:
        print("error: %s" % stale, file=sys.stderr)
        return 1
    problem = check(CALL)
    if problem:
        print("error: %s" % problem, file=sys.stderr)
        return 1
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(CALL)
    os.chmod(target, 0o644)
    print("wrote %d chars to %s" % (len(CALL), target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
