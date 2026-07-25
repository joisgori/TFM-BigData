"""
Job 02: Bronze → Silver
- Lee Parquet desde data/bronze/
- Trata nulos en columnas críticas
- Genera variables derivadas para análisis de KPIs
- JOIN con destinations
- Escribe en data/silver/ particionado por year/month
"""

import logging
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BRONZE_PATH = "data/bronze"
SILVER_PATH = "data/silver"

def create_spark_session():
    return (
        SparkSession.builder
        .appName("TFM_BigData_02_Transform_Silver")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.driver.memory", "4g")
        .config("spark.executor.memory", "4g")
        .getOrCreate()
    )

def treat_nulls(df):
    """Tratamiento de nulos por tipo de columna"""
    logger.info("Tratando nulos...")
    df = (
        df
        # distancia: reemplazar con mediana aproximada (imputación simple)
        .withColumn("orig_destination_distance",
            F.when(F.col("orig_destination_distance").isNull(), -1.0)
            .otherwise(F.col("orig_destination_distance")))
        # fechas de check-in/out nulas: descartar esas filas (son minoría)
        .filter(F.col("srch_ci").isNotNull())
        .filter(F.col("srch_co").isNotNull())
    )
    return df

def add_derived_features(df):
    """Variables derivadas para KPIs de negocio"""
    logger.info("Generando variables derivadas...")
    df = (
        df
        # ── Temporales ──
        .withColumn("booking_window",
            F.datediff(F.col("srch_ci"), F.to_date(F.col("date_time"))))

        .withColumn("length_of_stay",
            F.datediff(F.col("srch_co"), F.col("srch_ci")))

        .withColumn("checkin_dayofweek",
            F.dayofweek(F.col("srch_ci")))

        .withColumn("is_weekend_checkin",
            F.when(F.dayofweek(F.col("srch_ci")).isin([6, 7]), 1).otherwise(0))

        .withColumn("season",
            F.when(F.month("srch_ci").isin([12, 1, 2]), "winter")
            .when(F.month("srch_ci").isin([3, 4, 5]),  "spring")
            .when(F.month("srch_ci").isin([6, 7, 8]),  "summer")
            .otherwise("autumn"))

        # ── Segmento de viaje ──
        .withColumn("travel_segment",
            F.when(F.col("srch_children_cnt") > 0, "family")
            .when(F.col("srch_adults_cnt") > 2,    "group")
            .when(F.col("srch_adults_cnt") == 1,   "solo")
            .otherwise("couple"))

        # ── Canal y dispositivo ──
        .withColumn("device_type",
            F.when(F.col("is_mobile") == 1, "mobile").otherwise("desktop"))

        .withColumn("is_package_label",
            F.when(F.col("is_package") == 1, "package").otherwise("standalone"))

        # ── Booking window categorizado ──
        .withColumn("booking_window_segment",
            F.when(F.col("booking_window") < 0,   "invalid")
            .when(F.col("booking_window") == 0,   "same_day")
            .when(F.col("booking_window") <= 7,   "last_minute")
            .when(F.col("booking_window") <= 30,  "short_term")
            .when(F.col("booking_window") <= 90,  "medium_term")
            .otherwise("long_term"))

        # ── Length of stay categorizado ──
        .withColumn("stay_segment",
            F.when(F.col("length_of_stay") <= 0,  "invalid")
            .when(F.col("length_of_stay") == 1,   "one_night")
            .when(F.col("length_of_stay") <= 3,   "short_stay")
            .when(F.col("length_of_stay") <= 7,   "week_stay")
            .otherwise("long_stay"))

        # ── Metadata ──
        .withColumn("transformed_at", F.current_timestamp())
    )
    return df

def log_silver_stats(df):
    """Log de estadísticas post-transformación"""
    total = df.count()
    logger.info(f"\n{'='*40}")
    logger.info(f"Total filas Silver: {total:,}")

    # Distribución por segmento de viaje
    logger.info("\nSegmentos de viaje:")
    df.groupBy("travel_segment").count().orderBy("count", ascending=False).show()

    # Distribución booking window
    logger.info("\nBooking window segments:")
    df.groupBy("booking_window_segment").count().orderBy("count", ascending=False).show()

    # Tasa de conversión por dispositivo
    logger.info("\nConversión por dispositivo:")
    df.groupBy("device_type").agg(
        F.count("*").alias("searches"),
        F.sum("is_booking").alias("bookings"),
        F.round(F.sum("is_booking") / F.count("*") * 100, 2).alias("conversion_pct")
    ).show()

def main():
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    # ── 1. Leer Bronze ──
    logger.info("Leyendo bronze/train...")
    train_df = spark.read.parquet(f"{BRONZE_PATH}/train")

    logger.info("Leyendo bronze/destinations...")
    dest_df = spark.read.parquet(f"{BRONZE_PATH}/destinations")

    # ── 2. Tratar nulos ──
    train_df = treat_nulls(train_df)

    # ── 3. Variables derivadas ──
    train_df = add_derived_features(train_df)

    # ── 4. JOIN con destinations (solo srch_destination_id) ──
    logger.info("JOIN con destinations...")
    # destinations tiene 150 columnas PCA, seleccionamos solo el id para el join
    # Las features PCA las dejamos en bronze para uso futuro (ML)
    dest_slim = dest_df.select("srch_destination_id")

    train_df = train_df.join(
        dest_slim,
        on="srch_destination_id",
        how="left"
    )

    # ── 5. Estadísticas ──
    log_silver_stats(train_df)

    # ── 6. Escribir Silver ──
    logger.info("Escribiendo silver/train...")
    (
        train_df.write
        .mode("overwrite")
        .partitionBy("year", "month")
        .parquet(f"{SILVER_PATH}/train")
    )
    logger.info("✅ Silver/train escrito correctamente")

    spark.stop()
    logger.info("🏁 Job 02 completado")

if __name__ == "__main__":
    main()
