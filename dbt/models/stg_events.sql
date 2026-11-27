select event_id,user_id,variant,day::date as day,category,clicked,saved,
metadata->>'source' as source,metadata#>>'{device,type}' as device,
(metadata->>'latency_ms')::integer as latency_ms,metadata->>'query' as search_query
from {{ source('raw','events') }}
