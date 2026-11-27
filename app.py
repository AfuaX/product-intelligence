import os,json
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine,text
from scipy.stats import chisquare
from analysis_tools import compare,evidence
from datasets_io import ROOT,download_mind,mind,retail
st.set_page_config(page_title='Product Intelligence',layout='wide')
C=['#168568','#B83D60','#A38BD4','#527FB5','#D5B968']
dark=st.sidebar.toggle('Dark theme'); bg,card,fg=('#1C2430','#2A3442','#F4F5F7') if dark else ('#F5F6FA','#FFFFFF','#242936')
st.markdown(f'''<style>.stApp,[data-testid="stHeader"]{{background:{bg};color:{fg}}} [data-testid="stSidebar"], [data-testid="stMetric"]{{background:{card};color:{fg}}} .stApp p,.stApp h1,.stApp h2,.stApp h3,.stApp label,[data-testid="stMetricValue"]{{color:{fg}}} [data-testid="stMetric"]{{padding:16px;border-radius:12px}}</style>''',unsafe_allow_html=True)
st.markdown(f'''<style>
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"], .stButton button, .stDownloadButton button {{background:{card};color:{fg};border:1px solid #168568;}}
.stButton button p,.stDownloadButton button p {{color:{fg}!important;}}
[data-baseweb="select"] > div, [data-baseweb="textarea"], [data-baseweb="input"], [data-testid="stFileUploaderDropzone"] {{background:{card}!important;color:{fg}!important;}}
textarea,input {{color:{fg}!important;background:{card}!important;}}
</style>''',unsafe_allow_html=True)
st.markdown('<style>.block-container{padding-top:4rem}</style>',unsafe_allow_html=True)
st.title('Product Intelligence')
@st.cache_resource
def db(): return create_engine(os.environ['DATABASE_URL'].replace('postgresql://','postgresql+psycopg2://'))
@st.cache_data(ttl=30)
def query(sql): return pd.read_sql(sql,db())
@st.cache_data
def load_mind(path,mtime): return mind(path)
@st.cache_data
def load_retail(path,mtime): return retail(path)
from insights import interpret

def chart(fig, explanation, kind, data):
    # Explicit trace colors and native lists avoid binary-array serialization incompatibilities.
    for trace in fig.data:
        for axis in ('x','y','z'):
            value=getattr(trace,axis,None)
            if hasattr(value,'tolist'): setattr(trace,axis,value.tolist())
    fig.update_layout(template='plotly_dark' if dark else 'plotly_white',paper_bgcolor=card,plot_bgcolor=card,font_color=fg,margin=dict(l=45,r=45,t=65,b=45),colorway=C)
    if kind in ('category','anomaly','bubble'): fig.update_yaxes(tickformat='.1%')
    if kind=='cluster': fig.update_layout(scene=dict(yaxis=dict(tickformat='.1%')))
    if kind=='surface': fig.update_layout(scene=dict(zaxis=dict(tickformat='.1%')))
    st.plotly_chart(fig,use_container_width=True)
    technical,simple,purpose=interpret(kind,data)
    with st.expander('Explain this chart'):
        st.markdown('**Technical interpretation**'); st.write(technical); st.caption(explanation)
        st.markdown('**In simple terms**'); st.write(simple)
        st.markdown('**Why it matters / next step**'); st.write(purpose)
def line(d,x,y,title): return px.line(d,x=x,y=y,title=title,color_discrete_sequence=C,markers=True)
page=st.sidebar.radio('Workspace',['Overview','Discovery','User intelligence','Conversion','Experiments','Data observability','Pipeline','SQL workbench','Metric catalog','AI intelligence','Visual intelligence','Data Hub'])
source=st.sidebar.selectbox('Dataset',['Synthetic experiments','Microsoft MIND','RetailRocket'])
if page=='Data Hub':
    from upgrade_ui import hub
    hub(load_mind,load_retail,query); st.stop()
if page=='Pipeline':
    st.markdown('[Open Airflow](http://localhost:8080)'); st.subheader('Pipeline monitoring'); st.code('Ingest → Transform → Validate'); logs=query('select * from pipeline_log order by recorded_at desc limit 100'); st.dataframe(logs,use_container_width=True); st.stop()
if page=='SQL workbench':
    examples={'Rolling impressions':"select day,count(*) impressions,sum(count(*)) over(order by day rows between 6 preceding and current row) rolling_7d from analytics.stg_events group by day order by day",'Nested JSON':"select metadata#>>'{device,type}' device,count(*) from events group by 1",'Partition pruning':"explain (analyze,buffers) select count(*) from events where day >= '2026-02-01' and day < '2026-03-01'",'Non-sargable':"explain (analyze,buffers) select count(*) from events where extract(month from day)=2"}; sql=st.text_area('Read-only SQL (synthetic warehouse)',examples[st.selectbox('Example',list(examples))]);
    if st.button('Execute'):
        try:
            with db().connect() as conn:
                conn.execute(text('SET TRANSACTION READ ONLY')); conn.execute(text("SET LOCAL statement_timeout = '15s'")); result=pd.read_sql(text(sql),conn); st.dataframe(result); st.download_button('Export CSV',result.to_csv(index=False),'query.csv')
        except Exception as e: st.error(str(e))
    st.stop()
if page=='Metric catalog':
    st.dataframe(pd.DataFrame([('CTR','Clicked impressions / impressions','MIND, synthetic'),('Save rate','Saved impressions / impressions','Synthetic'),('D7 retention','Exact day 7 return / eligible cohort','All'),('Purchase conversion','Users purchasing / observed users','RetailRocket'),('Experiment lift','Difference in mean user CTR','Synthetic')],columns=['Metric','Definition','Dataset'])); st.stop()
if page=='Experiments':
    from upgrade_ui import lab
    st.caption('Independent synthetic scenario simulation; dataset selection does not affect this lab.')
    lab(chart,C); st.stop()
try:
    if source=='Microsoft MIND':
        path=ROOT/'MINDsmall_train.zip'; d=load_mind(str(path),path.stat().st_mtime)
    elif source=='RetailRocket':
        path=ROOT/'events.csv'; d=load_retail(str(path),path.stat().st_mtime)
    else: d=query('select * from analytics.stg_events')
except Exception as e: st.error(f'Dataset unavailable: {e}. Use Data Hub or check Docker logs.'); st.stop()
d['day']=pd.to_datetime(d.day); st.caption(source + ' | Historical event dates are separate from pipeline execution times.')
if page!='Experiments':
    dates=st.sidebar.date_input('Date range',(d.day.min().date(),d.day.max().date()))
    if len(dates)==2: d=d[d.day.between(pd.Timestamp(dates[0]),pd.Timestamp(dates[1]))]
    if 'category' in d:
        cats=st.sidebar.multiselect('Categories',sorted(d.category.unique()),default=sorted(d.category.unique())); d=d[d.category.isin(cats)]
if d.empty: st.warning('No observations for these filters. Change the date range or categories; no metrics or conclusions can be calculated.'); st.stop()
if source=='RetailRocket' and page!='Experiments':
    if page in ['Overview','Conversion','Discovery','Visual intelligence']:
        counts=d.groupby('event').size(); a,b=st.columns(2); a.metric('Events',f'{len(d):,}'); b.metric('Visitors',f'{d.user_id.nunique():,}'); chart(px.bar(counts.rename('Events').reset_index(),x='event',y='Events',color='event',color_discrete_sequence=C,title='Observed event types'),'Counts are event volumes, not a sequential funnel.','events',(counts.index.tolist(),counts.tolist()))
        seq=d.groupby('user_id').event.agg(set); vals=[len(seq),sum('view' in x and 'addtocart' in x for x in seq),sum({'view','addtocart','transaction'}.issubset(x) for x in seq)]; chart(go.Figure(go.Funnel(y=['Visitors','Viewed and added','Viewed, added and purchased'],x=vals,marker_color=C[:3])),'Visitor overlap within selected dates; does not establish event order.','overlap',(['Visitors','Viewed and added','Viewed, added and purchased'],vals))
    elif page=='Data observability': st.dataframe(d.isna().sum().rename('Missing values'))
    elif page!='User intelligence': st.info('This analysis requires impression or experiment data. Choose another dataset.')
    if page!='User intelligence': st.stop()
if page=='Overview':
    a,b,c=st.columns(3); a.metric('Impressions',f'{len(d):,}'); b.metric('Active users',f'{d.user_id.nunique():,}'); c.metric('CTR',f'{d.clicked.mean():.2%}'); daily=d.groupby('day').clicked.agg(Impressions='size',Clicks='sum').reset_index(); fig=go.Figure(); fig.add_scatter(x=daily.day.tolist(),y=daily.Impressions.tolist(),mode='lines+markers',name='Impressions',line=dict(color=C[0])); fig.add_scatter(x=daily.day.tolist(),y=daily.Clicks.tolist(),mode='lines+markers',name='Clicks',yaxis='y2',line=dict(color=C[1])); fig.update_layout(title='Daily engagement',yaxis=dict(title='Impressions',rangemode='tozero'),yaxis2=dict(title='Clicks',overlaying='y',side='right',rangemode='tozero')); chart(fig,'Separate scales; compare trends, not line heights.','daily',daily)
elif page=='Discovery':
    g=d.groupby('category').clicked.agg(Impressions='size',CTR='mean').reset_index(); chart(px.bar(g,x='category',y='CTR',color='category',color_discrete_sequence=C,title='Click rate by category'),'Clicked impressions divided by impressions per category. Audience mix may influence comparisons.','category',g); chart(px.treemap(g,path=['category'],values='Impressions',color='CTR',color_continuous_scale=['#E8E4F5',C[0]]),'Area is impression volume; color is CTR.','treemap',g)
elif page=='User intelligence':
    activity=d[['user_id','day']].drop_duplicates(); first=activity.groupby('user_id').day.min(); activity=activity.join(first.rename('cohort'),on='user_id'); activity['age']=(activity.day-activity.cohort).dt.days; eligible=first.groupby(first).size(); mat=activity.groupby(['cohort','age']).user_id.nunique().unstack().div(eligible,axis=0); mat=mat.reindex(columns=range(8)).fillna(0); mat=mat.where(pd.DataFrame({i:mat.index+pd.Timedelta(days=i)<=d.day.max() for i in mat.columns},index=mat.index)); chart(px.imshow(mat,aspect='auto',color_continuous_scale=['#F0EDF7',C[0]],zmin=0,zmax=1,labels={'x':'Days since first observed activity','y':'Cohort','color':'Retention'}),'First observed activity is not necessarily signup. Blank cells are not yet observable.','retention',mat)
    if 'clicked' in d:
        from sklearn.cluster import KMeans
        from sklearn.preprocessing import StandardScaler
        u=d.groupby('user_id').agg(impressions=('clicked','size'),ctr=('clicked','mean'),days=('day','nunique')).reset_index(); u=u.sample(min(5000,len(u)),random_state=42); features=u[['impressions','ctr','days']]; k=min(4,len(u),len(features.drop_duplicates())); u['cluster']=KMeans(n_clusters=k,n_init=10,random_state=42).fit_predict(StandardScaler().fit_transform(features)).astype(str); chart(px.scatter_3d(u,x='impressions',y='ctr',z='days',color='cluster',color_discrete_sequence=C),'K-means on standardized activity features, sampled users. Clusters are descriptive, not risk predictions.','cluster',u)
elif page=='Conversion':
    labels=['Impressions','Clicks']; values=[len(d),int(d.clicked.sum())];
    if 'saved' in d: labels.append('Saves'); values.append(int(d.saved.sum()))
    chart(go.Figure(go.Funnel(y=labels,x=values,marker_color=C[:len(labels)])),'Event-level funnel. Synthetic saves require clicks; MIND only records impressions and clicks.','funnel',(labels,values))
elif page=='Data observability':
    checks={'Duplicate IDs':int(d.event_id.duplicated().sum()),'Missing required fields':int(d[['event_id','user_id','day','category','clicked']].isna().sum().sum())};
    if 'saved' in d: checks['Saves without clicks']=int((d.saved & ~d.clicked).sum())
    chart(px.bar(x=list(checks),y=list(checks.values()),labels={'x':'Check','y':'Violations'},color=list(checks),color_discrete_sequence=C),'Zero violations means the selected checks passed, not that all data is correct.','checks',(list(checks),list(checks.values()))); st.write('Latest observed event:',d.day.max()); st.dataframe(query('select * from pipeline_log order by recorded_at desc limit 10'))
elif page=='AI intelligence':
    daily=d.groupby('day').clicked.mean().sort_index(); base=daily.shift().rolling(14,min_periods=7).mean(); sd=daily.shift().rolling(14,min_periods=7).std(); flag=((daily-base).abs()>3*sd)&(sd>0); fig=go.Figure(); fig.add_scatter(x=daily.index,y=base+3*sd,name='Upper threshold',line=dict(color=C[4],dash='dash')); fig.add_scatter(x=daily.index,y=base-3*sd,name='Lower threshold',fill='tonexty',line=dict(color=C[4],dash='dash')); fig.add_scatter(x=daily.index,y=daily,name='Observed CTR',line=dict(color=C[0])); fig.add_scatter(x=daily[flag].index,y=daily[flag],mode='markers',name='Flagged',marker=dict(color=C[1],size=10)); chart(fig,'Prior 14 observed days, minimum seven; three standard deviations. Flags are not causal explanations.','anomaly',(daily,sd,flag)); st.metric('Flagged days',int(flag.sum()) if (sd.notna() & (sd>0)).any() else 'Not evaluable'); st.write('Investigate category mix, event volume and data completeness before attributing changes.')
    provider=st.selectbox('Insight provider',['Gemini','OpenAI','Standard statistical insights'])
    st.caption('External providers receive only aggregate metrics when requested. Review provider terms and quotas. No automatic paid fallback.')
    if st.button('Generate investigation suggestions'):
        from ai_providers import investigate
        try:
            evidence={'dataset':source,'ctr':float(d.clicked.mean()),'flagged_days':int(flag.sum())}
            with st.spinner('Preparing investigation suggestions...'):
                result=investigate(provider,evidence)
            if provider!='Standard statistical insights': st.warning('Unverified AI suggestions')
            st.write(result)
        except ValueError as e: st.error(str(e))
        except Exception as e: st.error('Provider request failed: '+type(e).__name__)
elif page=='Visual intelligence':
    m=d.groupby(['category','day']).clicked.mean().unstack(); chart(go.Figure(go.Surface(z=m.values,x=m.columns.astype(str),y=m.index,colorscale=[[0,'#E8E4F5'],[.5,C[2]],[1,C[0]]],colorbar=dict(title='CTR'))).update_layout(scene=dict(xaxis_title='Date',yaxis_title='Category',zaxis_title='CTR')),'Height and color represent observed category CTR; missing cells are gaps. Rotate and zoom to explore.','surface',d.groupby(['category','day']).clicked.agg(CTR='mean',Impressions='size').reset_index()); g=d.groupby(['day','category']).clicked.agg(CTR='mean',Impressions='size').reset_index(); g['Date']=g.day.dt.strftime('%Y-%m-%d'); chart(px.scatter(g,x='Impressions',y='CTR',size='Impressions',color='category',animation_frame='Date',color_discrete_sequence=C,range_x=[0,max(1,g.Impressions.max()*1.1)],range_y=[0,min(1,max(.01,float(g.CTR.max())*1.1))]),'Animated daily category engagement. Bubble size is impression count; use play/pause and date slider.','bubble',g)
