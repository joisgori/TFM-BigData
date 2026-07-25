-- ============================================
-- stg_searches.sql
-- Staging de búsquedas hoteleras desde Silver
-- Fuente: data/silver/train (Parquet)
-- ============================================

with source as (

    select * from read_parquet('../data/silver/train/**/*.parquet')

),

renamed as (

    select
        -- Identificadores
        user_id,
        srch_destination_id,
        hotel_cluster,
        hotel_continent,
        hotel_country,
        hotel_market,

        -- Evento
        date_time                   as search_datetime,
        year                        as search_year,
        month                       as search_month,
        is_booking,

        -- Fechas de viaje
        srch_ci                     as checkin_date,
        srch_co                     as checkout_date,

        -- Variables derivadas (vienen de Spark Silver)
        booking_window,
        booking_window_segment,
        length_of_stay,
        stay_segment,
        season,
        checkin_dayofweek,
        is_weekend_checkin,

        -- Composición del viaje
        srch_adults_cnt             as adults_count,
        srch_children_cnt           as children_count,
        srch_rm_cnt                 as rooms_count,
        travel_segment,

        -- Canal y dispositivo
        is_mobile,
        device_type,
        is_package,
        is_package_label,
        channel,
        site_name,

        -- Geografía del usuario
        posa_continent,
        user_location_country,
        user_location_region,
        user_location_city,
        orig_destination_distance,

        -- Metadata
        transformed_at

    from source

)

select * from renamed
