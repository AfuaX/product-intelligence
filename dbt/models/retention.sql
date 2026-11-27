with first_seen as (select user_id,min(day) as cohort from {{ ref('stg_events') }} group by 1), activity as (select distinct user_id,day from {{ ref('stg_events') }})
select cohort,count(distinct f.user_id) as cohort_size,count(distinct a.user_id) filter(where a.day=f.cohort+7) as retained_d7
from first_seen f left join activity a on f.user_id=a.user_id group by 1
