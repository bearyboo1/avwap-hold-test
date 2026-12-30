import sys, numpy as np, pandas as pd
df = pd.read_pickle(sys.argv[1])
def rate(vals, hz):
    v = [x for x in vals]
    return np.mean([(x is not None and not (isinstance(x,float) and np.isnan(x)) and x < hz) for x in v])
for lab, sub in [("all gaps", df), ("gap >=0.5%", df[df.gap_pct.abs()>=0.5]), ("gap >=1%", df[df.gap_pct.abs()>=1]), ("gap >=2%", df[df.gap_pct.abs()>=2]), ("gap >=3%", df[df.gap_pct.abs()>=3])]:
    print(f"== {lab}: n={len(sub)}")
    for hz, name in [(24,"1 day"),(24*7,"1 week"),(24*28,"4 weeks"),(24*90,"90 days")]:
        s = sub[sub.hours_left > hz]
        real = rate(s.real_h, hz); mir = rate(s.mirror_h, hz)
        rnd = np.mean([rate([r[k] for r in s.rand_h], hz) for k in range(5)])
        print(f"  {name:8s} n={len(s):3d} real {real*100:5.1f}%  fake {mir*100:5.1f}%  random-time {rnd*100:5.1f}%")
    s = sub
    ever = np.mean([x is not None and not (isinstance(x,float) and np.isnan(x)) for x in s.real_h])
    evm = np.mean([x is not None and not (isinstance(x,float) and np.isnan(x)) for x in s.mirror_h])
    print(f"  ever (to Dec 29 2026): real {ever*100:.1f}% fake {evm*100:.1f}%")
# median hours to fill
r = df.real_h.dropna().astype(float); mm = df.mirror_h.dropna().astype(float)
print("median hours to touch: real", r.median(), "fake", mm.median())
# up vs down gaps
for sgn,name in [(1,"gap up"),(-1,"gap down")]:
    s = df[np.sign(df.gap_pct)==sgn]; s=s[s.hours_left>24*7]
    print(name, len(s), "1wk real", round(rate(s.real_h,168)*100,1), "fake", round(rate(s.mirror_h,168)*100,1))
print("median abs gap %", df.gap_pct.abs().median())
open_ = df[df.real_h.isna()]
print("unfilled:", len(open_)); print(open_[["fri","fri_close","sun_open","gap_pct"]].tail(15).to_string())
# bootstrap CI for 1wk real-mirror difference
s = df[df.hours_left>168]
a = np.array([x is not None and not (isinstance(x,float) and np.isnan(x)) and x<168 for x in s.real_h], float)
b = np.array([x is not None and not (isinstance(x,float) and np.isnan(x)) and x<168 for x in s.mirror_h], float)
rng=np.random.default_rng(1); d=[]
for _ in range(5000):
    i=rng.integers(0,len(a),len(a)); d.append(a[i].mean()-b[i].mean())
print("1wk real-mirror diff", round((a.mean()-b.mean())*100,1), "95% CI", np.round(np.percentile(d,[2.5,97.5])*100,1))
