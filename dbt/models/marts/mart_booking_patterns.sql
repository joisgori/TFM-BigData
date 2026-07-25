-- ============================================
-- mart_booking_patterns.sql
-- Patrones temporales de búsqueda y reserva
-- Alimenta: dashboard de tendencias y estacionalidad
-- ============================================

with base as (
    select * from {{ ref('stg_searches') }}
),

monthly_trends as (
    select
        search_year                                     as year,
        search_month                                    as month,
        booking_window_segment,
        stay_segment,
        season,

        count(*)                                        as total_searches,
        sum(is_booking)                                 as total_bookings,
        round(sum(is_booking) * 100.0 / count(*), 2)   as conversion_rate_pct,

        round(avg(case when is_booking = 1
            then booking_window end), 2)                as avg_booking_window_days,
        round(avg(case when is_booking = 1
            then length_of_stay end), 2)                as avg_length_of_stay_days,

        -- Volumen por dispositivo
        sum(case when device_type = 'mobile'
            then 1 else 0 end)                          as mobile_searches,
        sum(case when device_type = 'desktop'
            then 1 else 0 end)                          as desktop_searches,

        -- Last minute vs planificado
        sum(case when booking_window_segment = 'last_minute'
            then 1 else 0 end)                          as last_minute_searches,
        sum(case when booking_window_segment = 'long_term'
            then 1 else 0 end)                          as long_term_searches,

        current_timestamp                               as generated_at

    from base
    group by
        search_year,
        search_month,
        booking_window_segment,
        stay_segment,
        season
)

select * from monthly_trends
order by year, month
