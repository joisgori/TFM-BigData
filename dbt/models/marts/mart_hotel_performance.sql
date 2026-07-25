-- ============================================
-- mart_hotel_performance.sql
-- Rendimiento por mercado hotelero y destino
-- Alimenta: dashboard de mercados y geografía
-- ============================================

with base as (
    select * from {{ ref('stg_searches') }}
),

hotel_metrics as (
    select
        hotel_continent,
        hotel_country,
        hotel_market,
        hotel_cluster,
        travel_segment,
        season,

        count(*)                                        as total_searches,
        sum(is_booking)                                 as total_bookings,
        round(sum(is_booking) * 100.0 / count(*), 2)   as conversion_rate_pct,

        round(avg(case when is_booking = 1
            then length_of_stay end), 2)                as avg_length_of_stay,
        round(avg(case when is_booking = 1
            then booking_window end), 2)                as avg_booking_window,

        -- Demanda por segmento
        sum(case when travel_segment = 'family'
            then is_booking else 0 end)                 as family_bookings,
        sum(case when travel_segment = 'couple'
            then is_booking else 0 end)                 as couple_bookings,
        sum(case when travel_segment = 'solo'
            then is_booking else 0 end)                 as solo_bookings,
        sum(case when travel_segment = 'group'
            then is_booking else 0 end)                 as group_bookings,

        -- Preferencia de dispositivo
        round(sum(case when device_type = 'mobile'
            then is_booking else 0 end) * 100.0
            / nullif(sum(is_booking), 0), 2)            as mobile_booking_pct,

        current_timestamp                               as generated_at

    from base
    group by
        hotel_continent,
        hotel_country,
        hotel_market,
        hotel_cluster,
        travel_segment,
        season
)

select * from hotel_metrics
order by total_bookings desc
