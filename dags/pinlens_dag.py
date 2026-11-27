from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime,timedelta
import sys
sys.path.insert(0,'/opt/pinlens')
from pipeline import stage
with DAG('product_intelligence_daily',start_date=datetime(2026,1,1),schedule='@daily',catchup=False,max_active_runs=1,default_args={'retries':2,'retry_delay':timedelta(minutes=2)}) as dag:
    ingest=PythonOperator(task_id='ingest',python_callable=stage,op_args=['ingest'])
    transform=PythonOperator(task_id='transform',python_callable=stage,op_args=['run'])
    validate=PythonOperator(task_id='validate',python_callable=stage,op_args=['test'])
    ingest >> transform >> validate
