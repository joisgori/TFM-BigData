# ──────────────────────────────────────────
# VARIABLES GLOBALES
# ──────────────────────────────────────────

variable "aws_region" {
  description = "Región AWS donde se despliegan los recursos"
  type        = string
  default     = "eu-west-1"
}

variable "environment" {
  description = "Entorno de despliegue"
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "El entorno debe ser dev, staging o prod."
  }
}

variable "project_name" {
  description = "Nombre del proyecto, usado como prefijo en recursos"
  type        = string
  default     = "tfm-bigdata"
}

# ──────────────────────────────────────────
# VARIABLES DE RED
# ──────────────────────────────────────────

variable "vpc_cidr" {
  description = "CIDR block para la VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "availability_zones" {
  description = "Zonas de disponibilidad a usar"
  type        = list(string)
  default     = ["eu-west-1a", "eu-west-1b"]
}

# ──────────────────────────────────────────
# VARIABLES DE CÓMPUTO (EMR)
# ──────────────────────────────────────────

variable "emr_master_instance_type" {
  description = "Tipo de instancia para el nodo master de EMR"
  type        = string
  default     = "m5.xlarge"
}

variable "emr_core_instance_type" {
  description = "Tipo de instancia para los nodos core de EMR"
  type        = string
  default     = "m5.xlarge"
}

variable "emr_core_instance_count" {
  description = "Número de nodos core en el clúster EMR"
  type        = number
  default     = 2
}

# ──────────────────────────────────────────
# VARIABLES DE BASE DE DATOS (RDS)
# ──────────────────────────────────────────

variable "rds_instance_class" {
  description = "Tipo de instancia RDS para PostgreSQL"
  type        = string
  default     = "db.t3.medium"
}

variable "rds_db_name" {
  description = "Nombre de la base de datos de Airflow"
  type        = string
  default     = "airflow"
}

variable "rds_username" {
  description = "Usuario administrador de RDS"
  type        = string
  default     = "airflow"
  sensitive   = true
}

variable "rds_password" {
  description = "Contraseña del usuario administrador de RDS"
  type        = string
  sensitive   = true
}

# ──────────────────────────────────────────
# VARIABLES DE REDSHIFT SERVERLESS
# ──────────────────────────────────────────

variable "redshift_username" {
  description = "Usuario administrador de Redshift"
  type        = string
  default     = "admin"
  sensitive   = true
}

variable "redshift_password" {
  description = "Contraseña administrador de Redshift"
  type        = string
  sensitive   = true
}
