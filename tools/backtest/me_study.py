# Event study: every CUR TREND-only SELL (stop not hit). What would the month-end check have done?
import sys,pickle,numpy as np,pandas as pd,json
import r10,r12
from r10 import BASE,load_u
spy=json.load(open('data/SPY.json'))['chart']['result'][0]
S=pd.Series(spy['indicators']['quote'][0]['close'],index=pd.to_datetime(spy['timestamp'],unit='s').normalize()).dropna()
S=S[~S.index.duplicated(keep='last')]
def ev(D,P):
    c=D['c'];n=len(c);sc=D['score_nd'];co=D['core_nd'];fm=np.asarray(D['fmax_nd'],float);s200=D['s200'];s50=D['s50'];ME=D['me']
    with np.errstate(invalid='ignore'):
        lead=D['momOk']&(c>=0.9*D['hi52'])&(co>=P['lcore']); ld=fm<6
        qok=ld|(sc>=P['thr'])|lead; exq=np.where(np.isnan(co),sc,co); low=(exq<0.4)&~ld
    trig=D['trig'];block=D['block'];trend=D['trend'];reg=D['reg']
    state=0;arm=0;pos=0;stop=hic=np.nan;lastbuy=-99;below=0;lowc=0;out=[]
    for i in range(260,n):
        below=below+1 if c[i]<s200[i] else 0
        lowc=lowc+1 if low[i] else 0
        okBuy=reg[i] and not block[i] and qok[i]; entered=False
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            tx=c[i]<s200[i]*(1-P['tbuf']) or below>=P['tdays']
            if c[i]<stop or lowc>=5 or tx:
                if tx and not c[i]<stop and lowc<5 and not ME[i]:
                    # walk to the month-end with the same stop
                    st=stop;hc=hic;j=i;how=None
                    while j+1<n:
                        j+=1;hc=max(hc,c[j]);st=max(st,hc-P['trail']*D['atr'][j])
                        if c[j]<st: how='stop';break
                        if ME[j]:
                            how='me_sell' if (c[j]<s200[j]*(1-P['tbuf']) or c[j]<s200[j]) else 'recovered';break
                    if how:
                        k3=min(i+63,n-1);k6=min(i+126,n-1);d=D['idx']
                        spy3=S.asof(d[k3])/S.asof(d[i])-1;spy6=S.asof(d[k6])/S.asof(d[i])-1
                        out.append(dict(date=d[i],how=how,me_vs_sell=c[j]/c[i]-1,f3=c[k3]/c[i]-1-spy3,f6=c[k6]/c[i]-1-spy6,
                                        mdd=c[i:j+1].min()/c[i]-1))
                state=0
        elif state==1:
            bad=not(c[i]>s200[i] and s50[i]>s200[i] and reg[i] and not block[i]) or not qok[i] or low[i]
            if bad: state=0
            elif trig[i] or i-arm>=P['wait']: entered=True
        elif trend[i] and okBuy and not low[i]: state=1;arm=i
        if entered:
            state=2;hic=c[i];lastbuy=i;lowc=0;stop=max(c[i]-P['init']*D['atr'][i],c[i]*(1-P['maxi']))
    return out
rows=[]
for u in ['U40','U330','U3','U4']:
    U=load_u(u); r12.add_extra(U)
    for k,D in U.items():
        for e in ev(D,BASE): e['u']=u; rows.append(e)
df=pd.DataFrame(rows); df=df[df.date>='2012-01-01']
pickle.dump(df,open('me_study.pkl','wb'))
pd.set_option('display.width',200)
for u,g in list(df.groupby('u'))+[('ALL',df)]:
    print('==',u,'mid-month TREND sells:',len(g))
    print((g.groupby('how').agg(n=('how','size'),me_vs_sell_med=('me_vs_sell','median'),f3_vs_spy=('f3','median'),f6_vs_spy=('f6','median'),worst_dip_med=('mdd','median'))*1).round(3).to_string())
