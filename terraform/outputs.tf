output "vpc_id" {
  description = "ID de la VPC principal"
  value       = module.vpc.vpc_id
}

output "s3_buckets" {
  description = "IDs de los buckets S3 por capa"
  value       = module.s3.bucket_ids
}

output "rds_endpoint" {
  description = "Endpoint de conexión a PostgreSQL (Airflow)"
  value       = module.rds.rds_endpoint
}

output "emr_cluster_id" {
  description = "ID del clúster EMR Spark"
  value       = module.emr.cluster_id
}

output "redshift_endpoint" {
  description = "Endpoint de conexión a Redshift Serverless"
  value       = module.redshift.redshift_endpoint
}

output "redshift_db_name" {
  description = "Nombre de la base de datos en Redshift"
  value       = module.redshift.redshift_db_name
}
