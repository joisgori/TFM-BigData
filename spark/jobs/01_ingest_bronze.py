"""
Job 01: Ingesta Raw → Bronze
- Lee train.csv y destinations.csv desde data/raw/
- Aplica schema explícito (evita inferencia costosa en 37M filas)
- Valida nulos en columnas críticas
- Escribe en formato Parquet particionado por año/mes
- Destino: data/bronze/
"""

import logging
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField,
    StringType, IntegerType, FloatType, TimestampType
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ──────────────────────────────────────────
# CONFIGURACIÓN
# ──────────────────────────────────────────
RAW_PATH      = "data/raw"
BRONZE_PATH   = "data/bronze"

# ──────────────────────────────────────────
# SCHEMA EXPLÍCITO — train.csv
# ──────────────────────────────────────────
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

# ──────────────────────────────────────────
# SPARK SESSION
# ──────────────────────────────────────────
def create_spark_session():
    return (
        SparkSession.builder
        .appName("TFM_BigData_01_Ingest_Bronze")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.driver.memory", "4g")
        .config("spark.executor.memory", "4g")
        .getOrCreate()
    )

# ──────────────────────────────────────────
# VALIDACIONES
# ──────────────────────────────────────────
def log_null_counts(df, name):
    logger.info(f"\n{'='*40}\nNullos en {name}:")
    null_counts = df.select([
        F.count(F.when(F.col(c).isNull(), c)).alias(c)
        for c in df.columns
    ]).collect()[0].asDict()
    for col, count in null_counts.items():
        if count > 0:
            logger.info(f"  {col}: {count:,} nulos")

def validate_train(df):
    total = df.count()
    logger.info(f"Total filas train: {total:,}")
    bookings = df.filter(F.col("is_booking") == 1).count()
    logger.info(f"Reservas confirmadas: {bookings:,} ({bookings/total*100:.1f}%)")
    logger.info(f"Solo búsquedas:       {total-bookings:,} ({(total-bookings)/total*100:.1f}%)")
    log_null_counts(df, "train")

# ──────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────
def main():
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    # ── 1. Leer train.csv ──
    logger.info("Leyendo train.csv...")
    train_df = (
        spark.read
        .option("header", "true")
        .option("nullValue", "NULL")
        .schema(train_schema)
        .csv(f"{RAW_PATH}/train.csv")
    )

    # ── 2. Enriquecer con columnas temporales ──
    train_df = (
        train_df
        .withColumn("date_time",  F.to_timestamp("date_time", "yyyy-MM-dd HH:mm:ss"))
        .withColumn("srch_ci",    F.to_date("srch_ci", "yyyy-MM-dd"))
        .withColumn("srch_co",    F.to_date("srch_co", "yyyy-MM-dd"))
        .withColumn("year",       F.year("date_time"))
        .withColumn("month",      F.month("date_time"))
        .withColumn("ingested_at",F.current_timestamp())
    )

    # ── 3. Validaciones ──
    validate_train(train_df)

    # ── 4. Escribir Bronze — train ──
    logger.info("Escribiendo bronze/train...")
    (
        train_df.write
        .mode("overwrite")
        .partitionBy("year", "month")
        .parquet(f"{BRONZE_PATH}/train")
    )
    logger.info("✅ Bronze/train escrito correctamente")

    # ── 5. Leer y escribir destinations.csv ──
    logger.info("Leyendo destinations.csv...")
    dest_df = (
        spark.read
        .option("header", "true")
        .option("inferSchema", "true")
        .csv(f"{RAW_PATH}/destinations.csv")
    )
    logger.info(f"Destinations: {dest_df.count():,} filas, {len(dest_df.columns)} columnas")

    dest_df = dest_df.withColumn("ingested_at", F.current_timestamp())

    logger.info("Escribiendo bronze/destinations...")
    (
        dest_df.write
        .mode("overwrite")
        .parquet(f"{BRONZE_PATH}/destinations")
    )
    logger.info("✅ Bronze/destinations escrito correctamente")

    spark.stop()
    logger.info("🏁 Job 01 completado")

if __name__ == "__main__":
    main()
