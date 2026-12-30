"""Bitcoin CME gap test: do real weekend gaps get filled more often than fake ones?

Usage:
    python3 gap_test.py btcusd_bitstamp_1min_2012-2025.csv.gz btcusd_bitstamp_1min_latest.csv results.pkl
    python3 analyze.py results.pkl

Data: Bitstamp BTC/USD 1-minute bars from github.com/ff137/bitstamp-btcusd-minute-data
(not included here). Spot stands in for CME futures prices.

Gap: Friday 4:00 PM Chicago close vs Sunday 5:00 PM Chicago open (CME's weekend break).
Real level: the Friday close. Fake level: the same distance from the Sunday open on the
other side. Random-time check: a level the same % away from price at 5 random weekday hours.
A level is touched when an hourly bar's range includes it, starting with the Sunday-open hour.
Needs pandas and numpy.
"""
import sys, gzip, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
hist, latest, out = sys.argv[1], sys.argv[2], sys.argv[3]
START = 1512000000  # late Nov 2017
cols = ["timestamp","open","high","low","close","volume"]
parts=[]
for chunk in pd.read_csv(hist, compression="gzip", chunksize=2_000_000):
    c = chunk[chunk.timestamp >= START]
    if len(c): parts.append(c)
parts.append(pd.read_csv(latest))
m = pd.concat(parts).drop_duplicates("timestamp").sort_values("timestamp").reset_index(drop=True)
m["dt"] = pd.to_datetime(m.timestamp, unit="s", utc=True)
m = m.set_index("dt")
h = m.resample("1h").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
H = h.high.values; L = h.low.values; T = h.index
def price_at(ts):  # open of minute bar starting at ts
    return m.open.asof(ts)
def close_before(ts):
    return m.close.asof(ts - pd.Timedelta(minutes=1))
def first_hit(i0, level):
    hh = H[i0:]; ll = L[i0:]
    idx = np.flatnonzero((ll <= level) & (hh >= level))
    return None if len(idx) == 0 else idx[0]
CT = ZoneInfo("America/Chicago")
rows=[]
rng = np.random.default_rng(7)
fridays = pd.date_range("2017-12-22", "2026-12-25", freq="W-FRI")
end = T[-1]
for f in fridays:
    fc = pd.Timestamp(f.year, f.month, f.day, 16, 0, tz=CT).tz_convert("UTC")
    so = (pd.Timestamp(f.year, f.month, f.day, 17, 0, tz=CT) + pd.Timedelta(days=2)).tz_convert("UTC")
    if so > end - pd.Timedelta(hours=2): continue
    fcp = close_before(fc); sop = price_at(so)
    if not (fcp>0 and sop>0): continue
    gap = sop - fcp; gp = gap / fcp * 100
    i0 = T.searchsorted(so)
    real = first_hit(i0, fcp)
    mirror = first_hit(i0, sop + gap)
    # random-time control: random weekday hour within 52 weeks around, same pct distance on random side
    rr=[]
    for k in range(5):
        while True:
            j = int(rng.integers(i0 - 24*180, min(i0 + 24*180, len(T)-24*30)))
            if j<0: continue
            if T[j].tz_convert(CT).weekday() < 4: break
        p = h.open.values[j]; side = 1 if rng.random()<0.5 else -1
        rr.append((first_hit(j, p*(1+side*abs(gp)/100)), j))
    rows.append(dict(fri=f.date(), fri_close=fcp, sun_open=sop, gap_pct=gp,
        real_h=None if real is None else real, mirror_h=None if mirror is None else mirror,
        rand_h=[None if a is None else a for a,_ in rr],
        hours_left=len(T)-i0))
df = pd.DataFrame(rows)
df.to_pickle(out)
print(len(df), "weekends", df.fri.min(), df.fri.max())
