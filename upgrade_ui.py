import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy.stats import chisquare, norm
from experiments import simulate,SCENARIOS,holm
from analysis_tools import compare
from datasets_io import ROOT

def lab(chart,C):
 st.subheader('Experiment scenario lab'); scenario=st.selectbox('Scenario',list(SCENARIOS)); n=st.slider('Users',200,20000,5000,200); seed=st.number_input('Random seed',0,999999,42); b,segment,*metrics=simulate(scenario,n,int(seed)); p_srm=chisquare([sum(~b),sum(b)]).pvalue; st.metric('Assignment balance p-value',f'{p_srm:.3g}'); rows=[]
 for name,x,scale,unit in zip(['CTR','Save rate','Latency'],metrics,[100,100,1],['percentage points','percentage points','ms']):
  q=compare(x[~b],x[b]); rows.append(dict(metric=name,unit=unit,effect=q['effect']*scale,low=q['low']*scale,high=q['high']*scale,p=q['p']));
  fig=go.Figure(go.Scatter(x=[q['effect']*scale],y=[name],mode='markers',name='Treatment effect',error_x=dict(type='data',symmetric=False,array=[(q['high']-q['effect'])*scale],arrayminus=[(q['effect']-q['low'])*scale]),marker_color=C[0])); fig.add_vline(x=0,line_dash='dash',line_color=C[1]); fig.update_layout(height=230,xaxis_title=unit); chart(fig,'User-level Welch interval; B minus A.','experiment',(name,q,scale,unit))
 df=pd.DataFrame(rows); df['Holm p']=holm(df.p.fillna(1)); st.dataframe(df.style.format({'p':'{:.3e}','Holm p':'{:.3e}'}),use_container_width=True); st.caption('Synthetic randomized users; primary hypothesis CTR improvement. Exploratory secondary metrics use Holm correction. Latency guardrail: upper confidence bound below +10 ms.')
 st.write('Decision:', 'Investigate assignment' if p_srm<.05 else 'Reject or investigate latency' if df.iloc[2].high>=10 else 'Candidate for launch' if df.iloc[0].low>0 and df.iloc[0]['Holm p']<.05 else 'Reject' if df.iloc[0].high<0 else 'Inconclusive')
 mde=st.slider('Target CTR lift (percentage points)',0.2,5.,2.); sd=np.std(metrics[0],ddof=1); required=2*((norm.ppf(.975)+norm.ppf(.8))*sd/(mde/100))**2; st.metric('Approximate users per arm for 80% power',f'{required:,.0f}'); st.caption('Normal approximation using simulated user-level variance.')
 if st.button('Run 100 A/A replications'):
  ps=[]
  for i in range(100):
   a,_,x,*_=simulate('No effect / A/A',n,i); ps.append(compare(x[~a],x[a])['p'])
  st.metric('False positive rate',f'{np.mean(np.array(ps)<.05):.1%}')

def hub(load_mind,load_retail,query):
 st.subheader('Data Hub'); st.caption('Inventory, schema, provenance and quality');
 for name,file,link,loader in [('Microsoft MIND','MINDsmall_train.zip','https://msnews.github.io/',load_mind),('RetailRocket','events.csv','https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset',load_retail),('Synthetic experiments',None,None,None)]:
  with st.expander(name,expanded=True):
   path=ROOT/file if file else None; st.write('Available' if not path or path.exists() else 'Not installed');
   if link: st.markdown(f'[Source and terms]({link})')
   if path and path.exists(): st.write(f'{path.stat().st_size/1e6:.1f} MB')
   if st.button('Profile dataset',key=name):
    try:
     d=loader(str(path),path.stat().st_mtime) if path else query('select * from analytics.stg_events'); st.metric('Rows',f'{len(d):,}'); st.write('Date range',str(d.day.min()),str(d.day.max())); st.dataframe(pd.DataFrame({'type':d.dtypes.astype(str),'missing':d.isna().sum()})); st.dataframe(d.head(20)); st.write('Exact duplicate rows',int(d.duplicated().sum()))
    except Exception as e: st.error(str(e))
 st.caption('For large files, copy the extracted events.csv or MINDsmall_train.zip directly into datasets/ on the host.')
 upload=st.file_uploader('Add supported dataset',type=['csv','zip']);
 if upload and st.button('Store dataset'):
  import zipfile
  if upload.name.endswith('.zip'):
   with zipfile.ZipFile(upload) as z:
    if not {'news.tsv','behaviors.tsv'}.issubset(z.namelist()): st.error('Invalid MIND archive'); return
   name='MINDsmall_train.zip'
  else:
   if not {'timestamp','visitorid','event','itemid'}.issubset(pd.read_csv(upload,nrows=0).columns): st.error('Invalid RetailRocket schema'); return
   name='events.csv'
  ROOT.mkdir(exist_ok=True,parents=True); (ROOT/name).write_bytes(upload.getbuffer()); st.cache_data.clear(); st.success('Saved')
