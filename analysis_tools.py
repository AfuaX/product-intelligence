import numpy as np
from scipy.stats import t,ttest_ind,chisquare

def compare(a,b):
    a=np.asarray(a,dtype=float); b=np.asarray(b,dtype=float)
    va=a.var(ddof=1)/len(a); vb=b.var(ddof=1)/len(b)
    se=np.sqrt(va+vb); diff=b.mean()-a.mean()
    if se==0: return dict(effect=float(diff),low=float(diff),high=float(diff),p=None)
    df=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1))
    margin=t.ppf(.975,df)*se
    return dict(effect=float(diff),low=float(diff-margin),high=float(diff+margin),p=float(ttest_ind(b,a,equal_var=False).pvalue))

def evidence(d):
    daily=d.groupby('day').clicked.mean().sort_index(); baseline=daily.shift(1).rolling(14,min_periods=7).mean(); sd=daily.shift(1).rolling(14,min_periods=7).std(); z=(daily-baseline)/sd.replace(0,np.nan)
    return {'impressions':int(len(d)),'ctr':round(float(d.clicked.mean()),6),'save_rate':round(float(d.saved.mean()),6),'flagged_days':[str(x.date()) for x in z[z.abs()>3].index]}
