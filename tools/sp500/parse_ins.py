# Parse SEC Insider Transactions Data Sets (Form 4 only, open-market purchases P and sales S of non-derivative securities).
# One row per (filing, transaction code): shares, dollar value, insider role, 10b5-1 plan flag (footnote text or 2023+ checkbox).
# Run from the work folder that holds ins/*.zip. Writes insider_all.pkl and cik_sym.pkl (issuer CIK <-> trading symbol by date).
import zipfile, glob, os, pandas as pd, numpy as np
from multiprocessing import Pool
def one(z):
    o = 'ins_p/' + os.path.basename(z)[:6] + '.pkl'
    if os.path.exists(o): return o
    Z = zipfile.ZipFile(z)
    rd = lambda n, **k: pd.read_csv(Z.open(n + '.tsv'), sep='\t', dtype=str, on_bad_lines='skip', **k)
    S = rd('SUBMISSION'); S = S[S.DOCUMENT_TYPE == '4']
    S['filed'] = pd.to_datetime(S.FILING_DATE, format='%d-%b-%Y', errors='coerce')
    M = S[['ISSUERCIK', 'ISSUERTRADINGSYMBOL', 'filed']].dropna()
    T = rd('NONDERIV_TRANS', usecols=['ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES', 'TRANS_PRICEPERSHARE', 'SHRS_OWND_FOLWNG_TRANS'])
    T = T[T.TRANS_CODE.isin(['P', 'S'])]
    T['sh'] = pd.to_numeric(T.TRANS_SHARES, errors='coerce'); T['px'] = pd.to_numeric(T.TRANS_PRICEPERSHARE, errors='coerce')
    T['own'] = pd.to_numeric(T.SHRS_OWND_FOLWNG_TRANS, errors='coerce'); T['td'] = pd.to_datetime(T.TRANS_DATE, format='%d-%b-%Y', errors='coerce')
    T = T[(T.sh > 0) & (T.px > 0)]; T['val'] = T.sh * T.px
    G = T.groupby(['ACCESSION_NUMBER', 'TRANS_CODE']).agg(sh=('sh', 'sum'), val=('val', 'sum'), td=('td', 'max'), own=('own', 'last')).reset_index()
    O = rd('REPORTINGOWNER', usecols=['ACCESSION_NUMBER', 'RPTOWNERCIK', 'RPTOWNER_RELATIONSHIP', 'RPTOWNER_TITLE'])
    O = O[O.ACCESSION_NUMBER.isin(set(G.ACCESSION_NUMBER))].fillna('')
    O = O.groupby('ACCESSION_NUMBER').agg(owner=('RPTOWNERCIK', 'first'), rel=('RPTOWNER_RELATIONSHIP', ','.join), title=('RPTOWNER_TITLE', ' '.join)).reset_index()
    F = rd('FOOTNOTES', usecols=['ACCESSION_NUMBER', 'FOOTNOTE_TXT'])
    F = F[F.ACCESSION_NUMBER.isin(set(G.ACCESSION_NUMBER))]
    plan = set(F[F.FOOTNOTE_TXT.fillna('').str.contains('10b5', case=False, regex=False)].ACCESSION_NUMBER)
    if 'AFF10B5ONE' in S.columns: plan |= set(S[S.AFF10B5ONE.isin(['1', 'true', 'TRUE'])].ACCESSION_NUMBER)
    G = G.merge(S[['ACCESSION_NUMBER', 'filed', 'ISSUERCIK', 'ISSUERTRADINGSYMBOL']], on='ACCESSION_NUMBER').merge(O, on='ACCESSION_NUMBER', how='left')
    G['plan'] = G.ACCESSION_NUMBER.isin(plan)
    pd.to_pickle((G, M), o); print(z, len(G), flush=True); return o
if __name__ == '__main__':
    L = Pool(3).map(one, sorted(glob.glob('ins/*.zip')), chunksize=1)
    P = [pd.read_pickle(o) for o in L]
    D = pd.concat([p[0] for p in P], ignore_index=True)
    D = D.rename(columns={'ACCESSION_NUMBER': 'acc', 'TRANS_CODE': 'code', 'ISSUERCIK': 'cik', 'ISSUERTRADINGSYMBOL': 'sym'})
    D = D.dropna(subset=['cik']); D['cik'] = D.cik.astype(int); D['sym'] = D.sym.fillna('').str.upper().str.strip()
    D.to_pickle('insider_all.pkl')
    M = pd.concat([p[1] for p in P]); M['sym'] = M.ISSUERTRADINGSYMBOL.str.upper().str.strip(); M['cik'] = M.ISSUERCIK.astype(int)
    M = M.groupby(['cik', 'sym']).filed.agg(['min', 'max', 'count']).reset_index()
    M.to_pickle('cik_sym.pkl'); print('DONE', len(D), D.code.value_counts().to_dict(), len(M))
