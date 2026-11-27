select user_id,variant,count(*) as impressions,avg(clicked::int) as ctr,avg(saved::int) as save_rate,avg(latency_ms) as latency_ms
from {{ ref('stg_events') }} group by 1,2
