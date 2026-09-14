"""
Job 01 EMR: Ingesta Raw → Bronze
Versión adaptada para ejecución en Amazon EMR
Lee desde S3 y escribe en S3
"""

import logging
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField,
    StringType, IntegerType, FloatType
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ☁️ Rutas S3 en lugar de rutas locales
RAW_PATH    = "s3://tfm-bigdata-raw-dev/raw"
BRONZE_PATH = "s3://tfm-bigdata-bronze-dev"

train_schema = StructType([
    StructField("date_time",                StringType(),  True),
    StructField("site_name",                IntegerType(), True),
    StructField("posa_continent",           IntegerType(), True),
    StructField("user_location_country",    IntegerType(), True),
    StructField("user_location_region",     IntegerType(), True),
    StructField("user_location_city",       IntegerType(), True),
    StructField("orig_destination_distance",FloatType(),   True),
    StructField("user_id",                  IntegerType(), True),
    StructField("is_mobile",                IntegerType(), True),
    StructField("is_package",               IntegerType(), True),
    StructField("channel",                  IntegerType(), True),
    StructField("srch_ci",                  StringType(),  True),
    StructField("srch_co",                  StringType(),  True),
    StructField("srch_adults_cnt",          IntegerType(), True),
    StructField("srch_children_cnt",        IntegerType(), True),
    StructField("srch_rm_cnt",              IntegerType(), True),
    StructField("srch_destination_id",      IntegerType(), True),
    StructField("srch_destination_type_id", IntegerType(), True),
    StructField("is_booking",               IntegerType(), True),
    StructField("cnt",                      IntegerType(), True),
    StructField("hotel_continent",          IntegerType(), True),
    StructField("hotel_country",            IntegerType(), True),
    StructField("hotel_market",             IntegerType(), True),
    StructField("hotel_cluster",            IntegerType(), True),
])

def create_spark_session():
    return (
        SparkSession.builder
        .appName("TFM_BigData_01_Ingest_Bronze_EMR")
        .config("spark.sql.shuffle.partitions", "32")
        .getOrCreate()
    )

def main():
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    logger.info(f"Leyendo train.csv desde {RAW_PATH}...")
    train_df = (
        spark.read
        .option("header", "true")
        .option("nullValue", "NULL")
        .schema(train_schema)
        .csv(f"{RAW_PATH}/train.csv")
    )

    train_df = (
        train_df
        .withColumn("date_time",   F.to_timestamp("date_time", "yyyy-MM-dd HH:mm:ss"))
        .withColumn("srch_ci",     F.to_date("srch_ci", "yyyy-MM-dd"))
        .withColumn("srch_co",     F.to_date("srch_co", "yyyy-MM-dd"))
        .withColumn("year",        F.year("date_time"))
        .withColumn("month",       F.month("date_time"))
        .withColumn("ingested_at", F.current_timestamp())
    )

    total = train_df.count()
    logger.info(f"Total filas train: {total:,}")

    logger.info(f"Escribiendo Bronze en {BRONZE_PATH}/train...")
    (
        train_df.write
        .mode("overwrite")
        .partitionBy("year", "month")
        .parquet(f"{BRONZE_PATH}/train")
    )
    logger.info("✅ Bronze/train escrito en S3")

    logger.info(f"Leyendo destinations.csv...")
    dest_df = (
        spark.read
        .option("header", "true")
        .option("inferSchema", "true")
        .csv(f"{RAW_PATH}/destinations.csv")
        .withColumn("ingested_at", F.current_timestamp())
    )
    logger.info(f"Destinations: {dest_df.count():,} filas")

    (
        dest_df.write
        .mode("overwrite")
        .parquet(f"{BRONZE_PATH}/destinations")
    )
    logger.info("✅ Bronze/destinations escrito en S3")

    spark.stop()
    logger.info("🏁 Job 01 EMR completado")

if __name__ == "__main__":
    main()
