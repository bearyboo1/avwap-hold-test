import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
labels=["1 day","1 week","4 weeks","By Dec 29, 2026"]
real=[55.6,80.2,88.9,96.8]; fake=[62.8,81.5,89.9,98.9]
fig,ax=plt.subplots(figsize=(10,5.6),dpi=150)
fig.patch.set_facecolor("#0d1117"); ax.set_facecolor("#0d1117")
x=np.arange(4); w=0.36
b1=ax.bar(x-w/2,real,w,color="#f0a030",label="Real CME gap (Friday close)")
b2=ax.bar(x+w/2,fake,w,color="#5b8def",label="Fake gap (same distance, other side)")
for bars in (b1,b2):
    for b in bars: ax.text(b.get_x()+b.get_width()/2,b.get_height()+1,f"{b.get_height():.1f}%",ha="center",color="white",fontsize=10)
ax.set_xticks(x,labels,color="white",fontsize=11); ax.set_ylim(0,110)
ax.tick_params(colors="#8b949e"); [s.set_visible(False) for s in ax.spines.values()]
ax.set_ylabel("Share of weekends where price touched the level",color="#8b949e")
ax.set_title("Bitcoin CME gaps fill 97% of the time. So do fake ones.",color="white",fontsize=15,loc="left",pad=14)
ax.legend(frameon=False,labelcolor="white",loc="upper left")
fig.text(0.01,0.01,"471 weekends, Dec 2017 to Dec 2026. Bitstamp BTC/USD spot as a stand-in for CME futures prices. vwapmap.live",color="#8b949e",fontsize=8)
plt.tight_layout(rect=(0,0.03,1,1)); plt.savefig(sys.argv[1],facecolor=fig.get_facecolor())
