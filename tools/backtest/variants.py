# Pre-registered before seeing round-3 data. 'cur' = current published defaults.
BASE=dict(qual='all',brk='none',bv=2.0,brkAdd=False,brkArm=False,wait=20,starter=0.5,trail=10.0,tbuf=0.02,tdays=2)
V={'cur':{},
   'starter1':dict(starter=1.0),            # full position (not half) when no pullback trigger comes within 20 bars
   'fastarm':dict(wait=10,starter=1.0),     # buy full after 10 bars
   'noWy':dict(useWy=False),                # drop Wyckoff veto
   'noReg':dict(useReg=False),              # drop SPY regime filter
   'leader':dict(qual='leader'),            # relative-strength leaders only
   'trail15':dict(trail=15.0),
   'noTrail':dict(trail=99.0),              # trend exit only
   'crossExit':dict(tex='cross'),           # exit on 50/200 death cross instead of close<200
   'slowExit':dict(tbuf=0.05,tdays=5),
   'brk':dict(brk='52h',brkAdd=True,brkArm=True)}
