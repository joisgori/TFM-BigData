"""
Job 02 EMR: Bronze → Silver
Versión adaptada para ejecución en Amazon EMR
Lee desde S3 Bronze y escribe en S3 Silver
"""

import logging
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ☁️ Rutas S3
BRONZE_PATH = "s3://tfm-bigdata-bronze-dev"
SILVER_PATH = "s3://tfm-bigdata-silver-dev"

def create_spark_session():
    return (
        SparkSession.builder
        .appName("TFM_BigData_02_Transform_Silver_EMR")
        .config("spark.sql.shuffle.partitions", "32")
        .getOrCreate()
    )

def treat_nulls(df):
    return (
        df
        .withColumn("orig_destination_distance",
            F.when(F.col("orig_destination_distance").isNull(), -1.0)
            .otherwise(F.col("orig_destination_distance")))
        .filter(F.col("srch_ci").isNotNull())
        .filter(F.col("srch_co").isNotNull())
    )

def add_derived_features(df):
    return (
        df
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
        .withColumn("travel_segment",
            F.when(F.col("srch_children_cnt") > 0, "family")
            .when(F.col("srch_adults_cnt") > 2,    "group")
            .when(F.col("srch_adults_cnt") == 1,   "solo")
            .otherwise("couple"))
        .withColumn("device_type",
            F.when(F.col("is_mobile") == 1, "mobile").otherwise("desktop"))
        .withColumn("is_package_label",
            F.when(F.col("is_package") == 1, "package").otherwise("standalone"))
        .withColumn("booking_window_segment",
            F.when(F.col("booking_window") < 0,   "invalid")
            .when(F.col("booking_window") == 0,   "same_day")
            .when(F.col("booking_window") <= 7,   "last_minute")
            .when(F.col("booking_window") <= 30,  "short_term")
            .when(F.col("booking_window") <= 90,  "medium_term")
            .otherwise("long_term"))
        .withColumn("stay_segment",
            F.when(F.col("length_of_stay") <= 0,  "invalid")
            .when(F.col("length_of_stay") == 1,   "one_night")
            .when(F.col("length_of_stay") <= 3,   "short_stay")
            .when(F.col("length_of_stay") <= 7,   "week_stay")
            .otherwise("long_stay"))
        .withColumn("transformed_at", F.current_timestamp())
    )

def main():
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    logger.info(f"Leyendo Bronze desde {BRONZE_PATH}...")
    train_df = spark.read.parquet(f"{BRONZE_PATH}/train")
    dest_df  = spark.read.parquet(f"{BRONZE_PATH}/destinations")

    train_df = treat_nulls(train_df)
    train_df = add_derived_features(train_df)

    dest_slim = dest_df.select("srch_destination_id")
    train_df = train_df.join(dest_slim, on="srch_destination_id", how="left")

    total = train_df.count()
    logger.info(f"Total filas Silver: {total:,}")

    logger.info(f"Escribiendo Silver en {SILVER_PATH}/train...")
    (
        train_df.write
        .mode("overwrite")
        .partitionBy("year", "month")
        .parquet(f"{SILVER_PATH}/train")
    )
    logger.info("✅ Silver/train escrito en S3")

    spark.stop()
    logger.info("🏁 Job 02 EMR completado")

if __name__ == "__main__":
    main()
