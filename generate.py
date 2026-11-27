import os, json, io
import numpy as np
import psycopg2

def run(n=100000):
    r=np.random.default_rng(42)
    users=r.integers(1,10001,n); days=r.integers(0,60,n)
    assignment=r.random(10001)<.5
    variants=np.where(assignment[users],'B','A')
    baseline=r.beta(3,22,10001)[users]
    clicks=r.random(n)<np.clip(baseline+np.where(variants=='B',.02,0),0,1)
    saves=clicks & (r.random(n)<.3)
    categories=r.choice(['Fashion','Food','Home','Travel','Art'],n)
    sources=r.choice(['feed','search','related'],n)
    devices=r.choice(['mobile','desktop'],n)
    latency=r.lognormal(5.4,.45,n).astype(int)
    import csv, datetime
    buf=io.StringIO(); w=csv.writer(buf)
    for i in range(n):
        w.writerow([i,int(users[i]),variants[i],datetime.date(2026,1,1)+datetime.timedelta(days=int(days[i])),categories[i],bool(clicks[i]),bool(saves[i]),json.dumps({'source':str(sources[i]),'device':{'type':str(devices[i])},'latency_ms':int(latency[i]),'query':str(categories[i]).lower() if sources[i]=='search' else None})])
    buf.seek(0)
    with psycopg2.connect(os.environ['DATABASE_URL']) as conn, conn.cursor() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS events (event_id bigint, user_id bigint, variant text, day timestamp, category text, clicked boolean, saved boolean, metadata jsonb) PARTITION BY RANGE(day)''')
        for name,start,end in [('jan','2026-01-01','2026-02-01'),('feb','2026-02-01','2026-03-01'),('mar','2026-03-01','2026-04-01')]:
            c.execute(f"CREATE TABLE IF NOT EXISTS events_{name} PARTITION OF events FOR VALUES FROM ('{start}') TO ('{end}')")
        c.execute('CREATE INDEX IF NOT EXISTS events_user_day ON events(user_id,day)')
        c.execute('TRUNCATE events'); c.copy_expert('COPY events FROM STDIN WITH CSV',buf)
        c.execute('ANALYZE events')
if __name__=='__main__': run()
