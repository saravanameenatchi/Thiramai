# Pre-registered EARLIER-EXIT candidates (after NVDA Oct-Nov 2026 case), written before testing.
from variants import BASE
V={'cur':{},
   'exit_1close':dict(tbuf=0.0,tdays=1),          # sell on first close below SMA200
   'exit_2pct_2d':dict(tbuf=0.02,tdays=2),
   'exit_markdown':dict(dexit='mkdn'),            # also sell when Wyckoff turns Markdown (incl. SOW)
   'exit_dist50':dict(dexit='dist50'),            # also sell in Distribution/Markdown once close < SMA50
   'exit_dist':dict(dexit='dist'),                # sell as soon as Wyckoff = Distribution
   'trail6':dict(trail=6.0),                      # tighter ATR trail
   'trail8':dict(trail=8.0)}
