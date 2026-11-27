select * from {{ ref('stg_events') }} where saved and not clicked
