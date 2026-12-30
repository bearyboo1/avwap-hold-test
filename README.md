# avwap-hold-test

A small, standalone test of one question: do anchored VWAPs started at real swing pivots
hold price more often than anchored VWAPs started at random bars of the same age?

It is the test behind VWAP Map's write-up [Does anchored VWAP work?](https://vwapmap.live/learn/does-anchored-vwap-work).
It contains no VWAP Map product code: no heatmap, zone engine, broker connection or data feed.
It reads a CSV of your own 5-minute bars.

## Run it

    python3 avwap_hold_test.py my_5m_bars.csv --bars-per-day 288   # crypto (24h)
    python3 avwap_hold_test.py my_5m_bars.csv --bars-per-day 78    # US stocks, regular hours

CSV header: `time,open,high,low,close,volume`. Standard library only.

## The rule

- Armed: close more than 1 ATR(14) from the line.
- Touch: a later bar comes within 0.1 ATR of the line.
- Hold: within 30 bars, a close 1 ATR back on the original side. Break: a close 1 ATR through.
- Real lines: swing pivots of strength 12/24/48 bars ("1h-4h") or one day ("Daily+"),
  tested only from the bar the pivot is confirmed (no look-ahead).
- Fake lines: one per real line, anchored at a random bar 0.5x-1.5x as old, same window.

## Example output (computer-generated random walk, 60 days of 5-minute bars)

    Strength  Real hold %      n  Fake hold %      n  Verdict
    1h-4h           51.4%   5735        50.2%   3917  no measurable difference
    Daily+          52.7%    702        53.4%    696  no measurable difference

No data ships with this repo. Bring bars you are licensed to use.

## Note

The published study's main results came from an earlier, fuller version of this test with a
richer pivot-strength rule. This script uses a simpler swing-pivot rule, so its numbers on the
same data won't match exactly. The method (touch, hold, break, fake anchors) is the same.

## More tests

- [cme-gaps/](cme-gaps/): do Bitcoin CME gaps fill more often than fake gaps the same size?
