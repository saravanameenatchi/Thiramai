import json,pandas as pd,numpy as np,glob,os,itertools,sys
ADJ=os.environ.get('LTI_ADJ','1')=='1'
def load(p):
    r=json.load(open(p))['chart']['result'][0]; q=r['indicators']['quote'][0]
    df=pd.DataFrame(q,index=pd.to_datetime(r['timestamp'],unit='s').normalize())
    if ADJ and 'adjclose' in r['indicators']:
        df['adj']=r['indicators']['adjclose'][0]['adjclose']; df=df.dropna()
        f=df.adj/df.close
        for k in ['open','high','low','close']: df[k]=df[k]*f
        df=df.drop(columns='adj')
    df=df.dropna(); df=df[(df.close>0)&(df.volume>=0)]
    return df[~df.index.duplicated(keep='last')]
def rsi(c,n):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); return 100-100/(1+u/l)
import os as _o; spy=load(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'data/SPY.json'))
def prep(b):
    c=b.close;h=b.high;l=b.low;v=b.volume;o=b.open
    D={}
    s200=c.rolling(200).mean(); s50=c.rolling(50).mean(); hi52=h.rolling(252).max(); lo52=l.rolling(252).min()
    sp=spy.close.reindex(b.index).ffill(); ss=sp.rolling(200).mean()
    # regime hysteresis
    reg=[];on=True;cnt=0
    for a,s_ in zip(sp.values,ss.values):
        if not np.isnan(s_):
            cnt=cnt+1 if a<s_*0.98 else 0
            if cnt>=3: on=False
            elif a>s_: on=True
        reg.append(on)
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1); atr=tr.ewm(alpha=1/20,adjust=False).mean()
    mom=(c.shift(21)/c.shift(252))>(sp.shift(21)/sp.shift(252))
    r2=rsi(c,2);r4=rsi(c,4);ibs=((c-l)/(h-l)).fillna(0.5)
    d7=c<=c.rolling(7).min(); gap=(o/c.shift()-1).abs()>0.05
    zone=(c>s200)&((r2<=10)|(r4<25)|d7); trig=zone&(ibs<=0.25)&~gap
    trend=(c>s200)&(s50>s200)&(s200>s200.shift(20))&(c>=0.75*hi52)
    va=v.rolling(50).mean(); rh=h.rolling(40).max().shift(1); rl=l.rolling(40).min().shift(1)
    up=(v*(c>c.shift())).rolling(20).sum(); dn=(v*(c<c.shift())).rolling(20).sum()
    s200u=s200>s200.shift(20); wu=(c>s200)&(s50>s200)&s200u; wd=(c<s200)&(s50<s200)&~s200u
    newhi=(h>=hi52).values; last=-9999; wy=0; W=[]
    for i in range(len(b)):
        if newhi[i]: last=i
        if np.isnan(s200.iloc[i]): W.append(0); continue
        C=c.iloc[i]; big=v.iloc[i]>va.iloc[i]*1.5; near=i-last<=120
        if wy==0: wy=2 if wu.iloc[i] else 4 if wd.iloc[i] else (3 if C>(hi52.iloc[i]+lo52.iloc[i])/2 else 1)
        elif wy==1:
            if (C>rh.iloc[i] and big and C>s200.iloc[i]) or wu.iloc[i]: wy=2
            elif wd.iloc[i] and C<rl.iloc[i]: wy=4
        elif wy==2:
            if wd.iloc[i]: wy=4
            elif C<s200.iloc[i] or (C<s50.iloc[i] and dn.iloc[i]>up.iloc[i]*1.3 and near): wy=3
        elif wy==3:
            if (C<rl.iloc[i] and big) or wd.iloc[i]: wy=4
            elif wu.iloc[i] and C>rh.iloc[i]: wy=2
        elif wy==4:
            if not wd.iloc[i] and C>s50.iloc[i]: wy=2 if wu.iloc[i] else 1  # round 24 fix
        W.append(wy)
    W=np.array(W)
    D.update(c=c.values,o=o.values,s200=s200.values,s50=s50.values,atr=atr.values,reg=np.array(reg),trig=trig.values,trend=trend.values,
      lead=(mom&(c>=0.9*hi52)).values,block=np.isin(W,[3,4]),wy=W,vr=(v/va).values,hi52p=h.rolling(252).max().shift(1).values,
      chi52p=c.rolling(252).max().shift(1).values,hi40p=rh.values,idx=b.index)
    return D
def run(D,P,start=None,end=None):
    c=D['c'];n=len(c); idx=D['idx']
    i0=0 if start is None else np.searchsorted(idx,pd.Timestamp(start)); i1=n if end is None else np.searchsorted(idx,pd.Timestamp(end))
    qual=D['lead'] if P['qual']=='leader' else np.ones(n,bool)
    state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0
    eq=1.0;E=[];EXP=[];POS=[];trades=[];entry=None
    for i in range(max(i0,260),i1):
        # mark to market on close (orders on close, approximates next open)
        if i>max(i0,260) and pos>0: eq*=1+pos*(c[i]/c[i-1]-1)
        E.append(eq); EXP.append(pos>0)
        below=below+1 if c[i]<D['s200'][i] else 0
        okBuy=(D['reg'][i] or not P.get('useReg',True)) and (not D['block'][i] or not P.get('useWy',True)) and qual[i]
        if P['brk']=='52c': brk=c[i]>D['chi52p'][i] and D['vr'][i]>P['bv']
        elif P['brk']=='52h': brk=c[i]>D['hi52p'][i] and D['vr'][i]>P['bv']
        elif P['brk']=='40h': brk=c[i]>D['hi40p'][i] and D['vr'][i]>P['bv']
        else: brk=False
        newpos=pos;entered=False
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            tx=(D['s50'][i]<D['s200'][i]) if P.get('tex')=='cross' else (c[i]<D['s200'][i]*(1-P.get('tbuf',0.02)) or below>=P.get('tdays',2))
            dx=P.get('dexit')
            if dx=='mkdn': tx=tx or D['wy'][i]==4
            elif dx=='dist50': tx=tx or (D['wy'][i] in (3,4) and c[i]<D['s50'][i])
            elif dx=='dist': tx=tx or D['wy'][i] in (3,4)
            if c[i]<stop or tx:
                newpos=0;state=0; trades.append(eq/entry-1)
            elif ((D['trig'][i]) or (P['brkAdd'] and brk)) and okBuy and c[i]>D['s50'][i] and i-lastbuy>=10 and pos<1:
                newpos=1.0;lastbuy=i
        elif state==1:
            if not(c[i]>D['s200'][i] and D['s50'][i]>D['s200'][i] and (D['reg'][i] or not P.get('useReg',True)) and (not D['block'][i] or not P.get('useWy',True))):
                state=0
            elif D['trig'][i] or brk: newpos=1.0;entered=True
            elif i-arm>=P['wait']: newpos=P.get('starter',0.5);entered=True
        else:
            if D['trend'][i] and okBuy:
                state=1;arm=i
                if P['brkArm'] and brk: newpos=1.0;entered=True
        if entered:
            state=2;hic=c[i];stop=max(c[i]-P.get('init',3)*D['atr'][i],c[i]*(1-P.get('maxi',0.15)));lastbuy=i;entry=eq
        if newpos!=pos: eq*=1-0.0007*abs(newpos-pos)
        pos=newpos
        POS.append(pos)
    if P.get('series'): return pd.Series(POS,index=D['idx'][max(i0,260):i1])
    E=np.array(E); yrs=len(E)/252
    if len(E)<300: return None
    cagr=E[-1]**(1/yrs)-1; dd=(E/np.maximum.accumulate(E)-1).min()
    bh=c[i1-1]/c[max(i0,260)]; bhc=bh**(1/yrs)-1
    return dict(exp=np.mean(EXP),cagr=cagr,dd=dd,bh=bhc,ntr=len(trades),win=np.mean([t>0 for t in trades]) if trades else np.nan)
if __name__=='__main__':
    data={os.path.basename(p)[:-5]:prep(load(p)) for p in sorted(glob.glob('data/*.json')) if 'SPY' not in p}
    import pickle; pickle.dump(data,open('prep.pkl','wb')); print('prepped',len(data))
