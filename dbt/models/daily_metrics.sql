select day,category,source,count(*) as impressions,count(distinct user_id) as active_users,
sum(clicked::int) as clicks,sum(saved::int) as saves,avg(clicked::int) as ctr,avg(saved::int) as save_rate
from {{ ref('stg_events') }} group by 1,2,3
