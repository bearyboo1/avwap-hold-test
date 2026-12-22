#!/usr/bin/env python3
"""
avwap_hold_test.py: do anchored VWAPs from real swing pivots hold more often
than anchored VWAPs started at random bars of the same age?

Standalone. Python 3.8+, standard library only. Bring your own 5-minute
OHLCV CSV with a header row: time,open,high,low,close,volume
(time may be a unix timestamp or ISO-8601; rows must be in time order).

Test, per line:
  1. Wait until the close is more than 1 ATR away from the line ("armed").
  2. A touch is the first later bar that comes within 0.1 ATR of the line.
  3. Within the next 30 bars, a HOLD is a close 1 ATR back on the original
     side; a BREAK is a close 1 ATR through. Neither: not counted.
  4. Re-arm and repeat until the line's window ends.
Real lines start at swing pivots. Each real line gets one fake twin anchored
at a random bar whose age is 0.5x-1.5x the real pivot's age at the moment the
pivot is confirmed, tested over the same window.

Usage:
  python3 avwap_hold_test.py bars.csv --bars-per-day 288   # crypto, 24h
  python3 avwap_hold_test.py bars.csv --bars-per-day 78    # US stocks, RTH
"""
import argparse, csv, math, random
from datetime import datetime


def load(path):
    t, o, h, l, c, v = [], [], [], [], [], []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            ts = r["time"]
            try:
                ts = float(ts)
            except ValueError:
                ts = datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
            t.append(ts); o.append(float(r["open"])); h.append(float(r["high"]))
            l.append(float(r["low"])); c.append(float(r["close"])); v.append(float(r["volume"]))
    return t, o, h, l, c, v


def atr(h, l, c, n=14):
    out, tr_sum, trs = [], 0.0, []
    for i in range(len(c)):
        tr = h[i] - l[i] if i == 0 else max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
        trs.append(tr); tr_sum += tr
        if len(trs) > n:
            tr_sum -= trs[-n - 1]
        out.append(tr_sum / min(len(trs), n))
    return out


def pivots(h, l, strengths):
    """Swing highs/lows. Strength k = extreme over k bars each side.
    Returns (bar, kind, k) with the largest k each pivot qualifies for."""
    found = {}
    n = len(h)
    for k in sorted(strengths):
        for i in range(k, n - k):
            win_h = h[i - k:i + k + 1]
            win_l = l[i - k:i + k + 1]
            if h[i] == max(win_h):
                found[(i, "H")] = k
            if l[i] == min(win_l):
                found[(i, "L")] = k
    return sorted((i, kind, k) for (i, kind), k in found.items())


def avwap(start, h, l, c, v):
    """Anchored VWAP from bar `start` using typical price; NaN before start."""
    line = [math.nan] * len(c)
    pv = vol = 0.0
    for k in range(start, len(c)):
        tp = (h[k] + l[k] + c[k]) / 3.0
        pv += tp * v[k]; vol += v[k]
        line[k] = pv / vol if vol > 0 else tp
    return line


def test_line(A, h, l, c, ATR, k0, k1, horizon=30):
    holds = breaks = 0
    armed = 0
    for t in range(k0 + 1, min(k1, len(c) - 1)):
        a, at = A[t], ATR[t]
        if math.isnan(a) or at <= 0:
            continue
        d = c[t] - a
        if not armed:
            if abs(d) > at:
                armed = 1 if d > 0 else -1
            continue
        touched = l[t] <= a + 0.1 * at if armed > 0 else h[t] >= a - 0.1 * at
        if not touched:
            continue
        side, armed = armed, 0
        for u in range(t + 1, min(t + horizon, len(c) - 1) + 1):
            du = (c[u] - A[u]) * side
            if du >= at:
                holds += 1; break
            if du <= -at:
                breaks += 1; break
    return holds, breaks


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--bars-per-day", type=int, default=288)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--horizon", type=int, default=30, help="bars to wait for hold/break after a touch")
    args = ap.parse_args()

    t, o, h, l, c, v = load(args.csv)
    ATR = atr(h, l, c)
    rng = random.Random(args.seed)
    bpd = args.bars_per_day
    groups = {"1h-4h": (12, 24, 48), "Daily+": (bpd,)}
    strengths = sorted({k for ks in groups.values() for k in ks})
    group_of = {k: g for g, ks in groups.items() for k in ks}
    P = pivots(h, l, strengths)

    acc = {}
    def add(key, hb):
        x = acc.setdefault(key, [0, 0]); x[0] += hb[0]; x[1] += hb[1]

    for i, kind, k in P:
        conf = i + k                          # pivot is only known k bars later
        if conf >= len(c) - 40:
            continue
        later = [q for q in P if q[1] == kind and q[2] >= k and q[0] + q[2] > conf]
        later.sort(key=lambda q: q[0] + q[2])
        end = later[2][0] + later[2][2] if len(later) > 2 else len(c)
        if end <= conf + 10:
            continue
        g = group_of[k]
        add(g + "|real", test_line(avwap(i, h, l, c, v), h, l, c, ATR, conf, end, args.horizon))
        age = conf - i
        fake = max(0, conf - int(age * (0.5 + rng.random())))
        if abs(fake - i) > 3:
            add(g + "|fake", test_line(avwap(fake, h, l, c, v), h, l, c, ATR, conf, end, args.horizon))

    print(f"{len(c)} bars, {len(P)} pivots")
    print(f"{'Strength':<8} {'Real hold %':>12} {'n':>6} {'Fake hold %':>12} {'n':>6}  Verdict")
    for g in groups:
        r, f = acc.get(g + "|real"), acc.get(g + "|fake")
        if not r or sum(r) == 0:
            print(f"{g:<8} not enough touches"); continue
        nr, pr = sum(r), r[0] / sum(r)
        if f and sum(f):
            nf, pf = sum(f), f[0] / sum(f)
            se = math.sqrt(pr * (1 - pr) / nr + pf * (1 - pf) / nf)
            diff = pr - pf
            verdict = ("too few touches" if nr < 40 else
                       "no measurable difference" if abs(diff) < 2 * se else
                       f"real {'higher' if diff > 0 else 'lower'} by {abs(diff) * 100:.1f} pts")
            print(f"{g:<8} {pr * 100:>11.1f}% {nr:>6} {pf * 100:>11.1f}% {nf:>6}  {verdict}")
        else:
            print(f"{g:<8} {pr * 100:>11.1f}% {nr:>6} {'-':>12} {'-':>6}")


if __name__ == "__main__":
    main()
