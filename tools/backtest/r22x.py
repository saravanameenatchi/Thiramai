# Round 22 follow-up: does CUR|WEINV (Wyckoff rule + Weinstein stage 2 entries, both under VOL35F) still hold up when the sample starts in 2008?
# Robustness check only; same code as r22b.py with START = 2008-01-01. Universes are survivors; fundamentals start about 2009.
import sys,pandas as pd,r12,r10,r19,r22b
from r10 import load_u
if __name__=='__main__':
    r19.RV=r19.spy_rv(); r12.START=r10.START='2008-01-01'
    names=['CURV','CUR|WEINV']; r12.V={k:r22b.V[k] for k in names}
    for u in sys.argv[1:]:
        U=load_u(u);r12.add_extra(U);t,PP=r12.evalu(U,names)
        print(f'\n== {u} from 2008-01 ({len(U)} stocks)');print(t[['variant','cagr','dd','sharpe','h1','h2','win','inv']].round(2).to_string(index=False),flush=True)
