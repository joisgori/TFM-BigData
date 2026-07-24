# TFM BigData — Hotel Analytics Pipeline

Proyecto de fin de máster que implementa una arquitectura **Big Data Lakehouse** end-to-end automatizada, orientada al análisis del comportamiento de usuarios en el sector turístico.

## Dataset
[Expedia Hotel Recommendations](https://www.kaggle.com/competitions/expedia-hotel-recommendations/data) (~37M registros)

## Arquitectura
RAW (CSV) → [Spark] → Bronze → Silver → [dbt] → Gold/Marts → Dashboards
↑
[Airflow DAG]
[Terraform AWS]

## Stack Tecnológico

| Capa | Herramienta |
|------|------------|
| Infraestructura | Terraform / OpenTofu |
| Procesamiento | Apache Spark (PySpark) |
| Orquestación | Apache Airflow |
| Transformación | dbt Core |
| Almacenamiento local | Parquet por capas |
| Almacenamiento cloud | AWS S3 + Redshift/RDS |
| CI/CD | GitHub Actions |
| Dashboards | Power BI |

## Estructura del Proyecto
TFM-BigData/
├── terraform/ # Infraestructura como código (AWS)
├── spark/ # Jobs PySpark (ingesta, limpieza, transformación)
├── dbt/ # Modelos analíticos y KPIs
├── airflow/ # DAGs de orquestación
├── docker/ # Docker Compose para entorno local
├── data/ # Capas locales (ignoradas en Git)
│ ├── raw/
│ ├── bronze/
│ ├── silver/
│ └── gold/
├── notebooks/ # Exploración inicial
└── reports/ # Reportes generados
## Cómo levantar el entorno local

```bash
# 1. Clonar el repo
git clone git@github.com:joisgori/TFM-BigData.git

# 2. Levantar Airflow local
cd docker
docker compose up -d

# 3. Acceder a Airflow UI
# http://localhost:8080 (user: airflow / pass: airflow)
```

## KPIs Principales

- Tasa de conversión búsqueda → reserva
- Booking window promedio por mercado
- Duración media de estancia por segmento
- Top destinos por volumen y conversión
- Comportamiento por dispositivo (mobile vs desktop)
- Estacionalidad de la demanda hotelera

## Autor
Josu — Máster en Análisis de Datos Masivos, UEM