# SEC Form 13F Data Sets -> per (report period, CUSIP): number of different 13F managers holding shares and total shares held.
# Only original 13F-HR filings made within 50 days of the period end (so every quarter is measured the same way and is
# known 50 days after the quarter). Options (PUTCALL set) and bonds (PRN) are ignored. CUSIPs limited to those that map
# to an S&P 500 member ticker in the SEC fails-to-deliver files (cusip_sym.pkl).
import zipfile, glob, os, pandas as pd, numpy as np
from multiprocessing import Pool
def cusips():
    se = pd.read_csv('members.csv'); want = set(se.ticker.str.replace('.', '', regex=False)) | set(se.now.dropna().str.replace('-', '', regex=False)) | set(se.ticker) 
    R = []
    for z in sorted(glob.glob('ftd/*.zip')):
        Z = zipfile.ZipFile(z)
        d = pd.read_csv(Z.open(Z.namelist()[0]), sep='|', dtype=str, encoding='latin1', on_bad_lines='skip', usecols=[0, 1, 2])
        d.columns = ['date', 'cusip', 'sym']; d = d[d.sym.isin(want)].drop_duplicates(['cusip', 'sym']); d['date'] = pd.to_datetime(d.date.str[:8], errors='coerce'); R.append(d)
    M = pd.concat(R).groupby(['cusip', 'sym']).date.agg(['min', 'max']).reset_index(); M.to_pickle('cusip_sym.pkl'); return M
def one(z):
    o = 'f13_p/' + os.path.basename(z)[:-4] + '.pkl'
    if os.path.exists(o): return o
    keep = set(pd.read_pickle('cusip_sym.pkl').cusip); Z = zipfile.ZipFile(z); nm = {os.path.basename(n): n for n in Z.namelist()}
    S = pd.read_csv(Z.open(nm['SUBMISSION.tsv']), sep='\t', dtype=str, usecols=['ACCESSION_NUMBER', 'FILING_DATE', 'SUBMISSIONTYPE', 'CIK', 'PERIODOFREPORT'])
    S = S[S.SUBMISSIONTYPE == '13F-HR']; S['filed'] = pd.to_datetime(S.FILING_DATE, format='%d-%b-%Y', errors='coerce'); S['per'] = pd.to_datetime(S.PERIODOFREPORT, format='%d-%b-%Y', errors='coerce')
    S = S[(S.filed - S.per).dt.days.between(0, 50)].drop_duplicates(['CIK', 'per'])
    parts = []
    for ch in pd.read_csv(Z.open(nm['INFOTABLE.tsv']), sep='\t', dtype=str, usecols=['ACCESSION_NUMBER', 'CUSIP', 'SSHPRNAMT', 'SSHPRNAMTTYPE', 'PUTCALL'], chunksize=2_000_000, on_bad_lines='skip'):
        ch = ch[ch.CUSIP.str.upper().isin(keep) & (ch.SSHPRNAMTTYPE == 'SH') & ch.PUTCALL.isna()]
        ch = ch.merge(S[['ACCESSION_NUMBER', 'CIK', 'per']], on='ACCESSION_NUMBER'); ch['sh'] = pd.to_numeric(ch.SSHPRNAMT, errors='coerce')
        parts.append(ch.groupby(['per', 'CUSIP', 'CIK']).sh.sum().reset_index())
    G = pd.concat(parts).groupby(['per', 'CUSIP', 'CIK']).sh.sum().reset_index()
    G = G[G.sh > 0].groupby(['per', 'CUSIP']).agg(n=('CIK', 'nunique'), sh=('sh', 'sum'), top=('sh', 'max')).reset_index()
    G['nfilers'] = G.per.map(S.groupby('per').CIK.nunique()); G.to_pickle(o); print(z, len(G), flush=True); return o
if __name__ == '__main__':
    M = cusips(); print('cusip map', len(M), M.sym.nunique(), flush=True)
    L = Pool(3).map(one, sorted(glob.glob('f13/*.zip')), chunksize=1)
    D = pd.concat([pd.read_pickle(o) for o in L]).groupby(['per', 'CUSIP']).agg(n=('n', 'sum'), sh=('sh', 'sum'), nfilers=('nfilers', 'sum')).reset_index()
    D.to_pickle('inst_all.pkl'); print('DONE', len(D), D.per.min(), D.per.max())
    print(D.groupby('per').agg(cusips=('CUSIP', 'nunique'), filers=('nfilers', 'first'), med_n=('n', 'median')).to_string())
