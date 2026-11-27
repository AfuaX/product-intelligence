import os, zipfile, urllib.request
from pathlib import Path
import pandas as pd
ROOT=Path(os.getenv('DATA_DIR','datasets'))
URL='https://mind201910small.blob.core.windows.net/release/MINDsmall_train.zip'
def download_mind():
    ROOT.mkdir(parents=True,exist_ok=True)
    dest=ROOT/'MINDsmall_train.zip'; tmp=dest.with_suffix('.part')
    urllib.request.urlretrieve(URL,tmp)
    with zipfile.ZipFile(tmp) as z: z.getinfo('behaviors.tsv'); z.getinfo('news.tsv')
    tmp.replace(dest)

def mind(path):
    with zipfile.ZipFile(path) as z:
        news=pd.read_csv(z.open('news.tsv'),sep='\t',header=None,usecols=[0,1],names=['item','category']).drop_duplicates('item')
        b=pd.read_csv(z.open('behaviors.tsv'),sep='\t',header=None,names=['session','user_id','time','history','items'],usecols=[0,1,2,4])
    b=b.assign(item=b['items'].str.split()).explode('item').dropna(subset=['item']); parts=b.item.str.rsplit('-',n=1,expand=True)
    b['item']=parts[0]; b['clicked']=parts[1].eq('1'); b['day']=pd.to_datetime(b.time,format='%m/%d/%Y %I:%M:%S %p').dt.normalize(); b=b.merge(news,on='item',how='left'); b['category']=b.category.fillna('Unknown'); b['event_id']=range(len(b)); return b[['event_id','user_id','day','category','clicked','session','item']]

def retail(path):
    d=pd.read_csv(path,usecols=['timestamp','visitorid','event','itemid']); d['day']=pd.to_datetime(d.timestamp,unit='ms',utc=True).dt.tz_localize(None).dt.normalize(); return d.rename(columns={'visitorid':'user_id','itemid':'item'})
