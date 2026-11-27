import os, subprocess, shutil, logging, time
from pathlib import Path
import psycopg2
from generate import run
ROOT=Path(__file__).resolve().parent

def stage(name):
    with psycopg2.connect(os.environ['DATABASE_URL']) as conn, conn.cursor() as c:
        c.execute('create table if not exists pipeline_log (stage text,status text, recorded_at timestamptz default now())')
        c.execute('insert into pipeline_log(stage,status) values (%s,%s)',(name,'running'))
    start=time.monotonic(); logging.info("Starting stage %s",name)
    try:
        if name=='ingest': run()
        else:
            dbt=os.getenv('DBT_BIN') or shutil.which('dbt') or '/opt/airflow/dbtvenv/bin/dbt'
            subprocess.run([dbt,name,'--project-dir',str(ROOT/'dbt'),'--profiles-dir',str(ROOT/'dbt')],check=True)
    except Exception:
        log(name,'failed'); raise
    logging.info('Stage %s succeeded in %.2f seconds',name,time.monotonic()-start)
    log(name,'success')

def log(name,status):
    with psycopg2.connect(os.environ['DATABASE_URL']) as conn, conn.cursor() as c:
        c.execute('insert into pipeline_log(stage,status) values (%s,%s)',(name,status))
if __name__=='__main__':
    for name in ['ingest','run','test']: stage(name)
