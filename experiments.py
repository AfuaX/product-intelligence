import numpy as np
from scipy.stats import ttest_ind, chisquare
SCENARIOS={'Successful':(.02,0,.5),'No effect / A/A':(0,0,.5),'Latency trade-off':(.02,25,.5),'Negative impact':(-.02,0,.5),'Assignment failure':(.02,0,.65),'Underpowered':(.005,0,.5),'Mixed segments':(.02,0,.5)}
def simulate(scenario,n=5000,seed=42):
 r=np.random.default_rng(seed); lift,delay,allocation=SCENARIOS[scenario]; n=min(n,200) if scenario=='Underpowered' else n
 b=r.random(n)<allocation; segment=r.integers(0,2,n); exposure=r.poisson(15,n)+1; base=r.beta(3,22,n); effect=np.where(segment==0,lift,-lift) if scenario=='Mixed segments' else lift
 clicks=r.binomial(exposure,np.clip(base+b*effect,0,1)); saves=r.binomial(clicks,.3); latency=r.lognormal(5.4,.35,n)+b*delay
 return b,segment,clicks/exposure,saves/exposure,latency

def holm(p):
 p=np.asarray(p); order=np.argsort(p); out=np.empty(len(p)); out[order]=np.minimum(1,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p))))); return out
