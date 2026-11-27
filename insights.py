"""Deterministic interpretations of the exact aggregates passed to charts."""
import numpy as np
import pandas as pd

def rate(x): return f'{x:.2%}'
def num(x): return f'{x:,.0f}'
def interpret(kind, data):
    if kind == 'daily':
        g=data.sort_values('day'); n=g.Impressions.sum(); c=g.Clicks.sum()
        if not n: return empty()
        peak=g.loc[g.Impressions.idxmax()]; first,last=g.iloc[0],g.iloc[-1]
        return (f'{num(n)} impressions and {num(c)} clicks across {len(g)} observed days; weighted CTR {rate(c/n)}. Peak exposure: {peak.day:%Y-%m-%d} ({num(peak.Impressions)}). First to last observed day: {num(first.Clicks)} to {num(last.Clicks)} clicks.', f'For every 100 showings, about {100*c/n:.1f} got a click. The busiest day was {peak.day:%b %d}.', 'Compare daily CTR and exposure separately before attributing changes to content quality.')
    if kind in ('category','treemap','bubble','surface'):
        g=data.copy(); g=g.dropna(subset=['CTR']);
        if g.empty: return empty()
        hi=g.loc[g.CTR.idxmax()]; lo=g.loc[g.CTR.idxmin()]; reach=g.loc[g.Impressions.idxmax()]; label=lambda r: str(r.category)+(f' on {r.day:%Y-%m-%d}' if 'day' in g else '')
        return (f'Highest observed CTR: {label(hi)} ({rate(hi.CTR)}, {num(hi.Impressions)} impressions); lowest: {label(lo)} ({rate(lo.CTR)}, {num(lo.Impressions)} impressions). Largest exposure: {label(reach)} ({num(reach.Impressions)}).', f'{label(hi)} got about {100*hi.CTR:.1f} clicks per 100 showings, compared with {100*lo.CTR:.1f} for {label(lo)}.', 'Inspect sample sizes and audience mix before changing recommendations; these are descriptive comparisons.')
    if kind in ('events','funnel','overlap','checks'):
        labels,values=data; pairs=', '.join(f'{a}: {num(b)}' for a,b in zip(labels,values)); total=values[0] if len(values) else 0
        if kind=='checks': return (pairs+'.', f'These checks found {num(sum(values))} violations in total.', 'Investigate nonzero checks; passing these checks does not establish overall correctness.')
        if kind=='events':
            i=int(np.argmax(values)); return (pairs+'.', f'{labels[i]} was the most common action ({num(values[i])}).', 'Compare event volumes, not unique people or ordered journeys.')
        if not total: return empty()
        return (pairs+f'. Final-to-first ratio: {rate(values[-1]/total)}.', f'Out of every 100 counted at the first stage, about {100*values[-1]/total:.1f} are counted at the last stage.', 'Investigate the largest stage difference; counts alone do not establish event order.')
    if kind=='retention':
        m=data; observed=m[7].dropna() if 7 in m else pd.Series(dtype=float)
        if observed.empty: return (f'{len(m)} cohorts; none has an observable day 7.', 'We have not watched any group for a full seven days yet.', 'Collect more history before comparing day-7 return rates.')
        return (f'{len(observed)} of {len(m)} cohorts have observable day 7; unweighted cohort D7 rates range from {rate(observed.min())} to {rate(observed.max())}.', f'Among groups watched for seven days, between {100*observed.min():.1f} and {100*observed.max():.1f} out of 100 returned on day seven.', 'Compare cohort sizes and acquisition mix before interpreting differences.')
    if kind=='cluster':
        g=data.groupby('cluster').agg(users=('ctr','size'),ctr=('ctr','mean'),impressions=('impressions','mean'),days=('days','mean')); big=g.users.idxmax(); high=g.ctr.idxmax()
        return (f'{len(data):,} sampled users in {len(g)} clusters. Largest cluster {big}: {g.loc[big,"users"]:,} users. Highest mean user CTR: cluster {high} ({rate(g.loc[high,"ctr"])}).', f'Group {big} has the most people; group {high} clicks most often on average.', 'Profile groups before targeting; cluster labels are arbitrary and not predictive.')
    if kind=='anomaly':
        daily,sd,flag=data; eligible=int((sd.notna() & (sd>0)).sum()); n=int(flag.sum())
        return (f'{len(daily)} observed days; {eligible} evaluable against a nonzero-variance baseline; {n} flagged.', f'We could check {eligible} days for unusual behavior and found {n} unusual days.' if eligible else 'There is not enough usable history to decide what is unusual.', 'Inspect flagged dates and data completeness.' if eligible else 'Collect more observed days with varying CTR before interpreting anomaly counts.')
    if kind=='experiment':
        name,q,scale,unit=data; e,l,h=[q[k]*scale for k in ('effect','low','high')]; crosses=l<=0<=h
        return (f'{name}: B minus A = {e:.3f} {unit}; 95% Welch interval [{l:.3f}, {h:.3f}].', f'Group B differs by {e:.3f} {unit}. '+('No difference is still plausible.' if crosses else 'The interval excludes zero.'), 'Use assignment checks, multiplicity correction and guardrails before deciding; this is simulated data.')
    raise ValueError(kind)

def empty(): return ('No usable observations for this chart.', 'There are no numbers to compare.', 'Check filters and data availability before drawing conclusions.')
