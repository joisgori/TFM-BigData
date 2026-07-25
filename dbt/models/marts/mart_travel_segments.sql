-- ============================================
-- mart_travel_segments.sql
-- Comportamiento por tipo de viajero
-- Alimenta: dashboard de segmentación
-- ============================================

with base as (
    select * from {{ ref('stg_searches') }}
    where is_booking = 1  -- solo reservas confirmadas
),

segment_metrics as (
    select
        travel_segment,
        season,
        device_type,

        count(*)                                        as total_bookings,
        round(avg(length_of_stay), 2)                  as avg_length_of_stay,
        round(avg(booking_window), 2)                  as avg_booking_window,
        round(avg(adults_count), 2)                    as avg_adults,
        round(avg(children_count), 2)                  as avg_children,
        round(avg(rooms_count), 2)                     as avg_rooms,

        sum(case when is_weekend_checkin = 1
            then 1 else 0 end)                         as weekend_checkins,
        round(sum(case when is_weekend_checkin = 1
            then 1 else 0 end) * 100.0 / count(*), 2) as weekend_checkin_pct,

        -- Distribución de stay_segment
        sum(case when stay_segment = 'one_night'
            then 1 else 0 end)                         as one_night_stays,
        sum(case when stay_segment = 'short_stay'
            then 1 else 0 end)                         as short_stays,
        sum(case when stay_segment = 'week_stay'
            then 1 else 0 end)                         as week_stays,
        sum(case when stay_segment = 'long_stay'
            then 1 else 0 end)                         as long_stays,

        current_timestamp                              as generated_at

    from base
    group by travel_segment, season, device_type
)

select * from segment_metrics
order by travel_segment, season
