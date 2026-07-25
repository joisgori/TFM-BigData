-- ============================================
-- stg_destinations.sql
-- Staging de destinos hoteleros desde Bronze
-- Nota: usamos Bronze aquí porque destinations
-- no pasa por transformación Silver (es referencia)
-- ============================================

with source as (

    select * from read_parquet('../data/bronze/destinations/**/*.parquet')

),

renamed as (

    select
        srch_destination_id,
        -- Las columnas d1-d149 son features PCA (uso futuro ML)
        -- De momento solo trackeamos el id para joins
        ingested_at

    from source

)

select * from renamed
