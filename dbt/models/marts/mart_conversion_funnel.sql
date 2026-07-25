-- ============================================
-- mart_conversion_funnel.sql
-- KPI estrella: tasa de conversión búsqueda→reserva
-- Dimensiones: dispositivo, canal, paquete, segmento
-- ============================================

with base as (
    select * from {{ ref('stg_searches') }}
),

by_device as (
    select
        'device_type'           as dimension,
        device_type             as dimension_value,
        count(*)                as total_searches,
        sum(is_booking)         as total_bookings,
        round(sum(is_booking) * 100.0 / count(*), 2) as conversion_rate_pct
    from base
    group by device_type
),

by_segment as (
    select
        'travel_segment'        as dimension,
        travel_segment          as dimension_value,
        count(*)                as total_searches,
        sum(is_booking)         as total_bookings,
        round(sum(is_booking) * 100.0 / count(*), 2) as conversion_rate_pct
    from base
    group by travel_segment
),

by_package as (
    select
        'is_package'            as dimension,
        is_package_label        as dimension_value,
        count(*)                as total_searches,
        sum(is_booking)         as total_bookings,
        round(sum(is_booking) * 100.0 / count(*), 2) as conversion_rate_pct
    from base
    group by is_package_label
),

by_season as (
    select
        'season'                as dimension,
        season                  as dimension_value,
        count(*)                as total_searches,
        sum(is_booking)         as total_bookings,
        round(sum(is_booking) * 100.0 / count(*), 2) as conversion_rate_pct
    from base
    group by season
),

combined as (
    select * from by_device
    union all
    select * from by_segment
    union all
    select * from by_package
    union all
    select * from by_season
)

select
    dimension,
    dimension_value,
    total_searches,
    total_bookings,
    total_searches - total_bookings     as total_no_bookings,
    conversion_rate_pct,
    current_timestamp                   as generated_at
from combined
order by dimension, conversion_rate_pct desc
