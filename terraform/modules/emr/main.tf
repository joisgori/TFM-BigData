# ──────────────────────────────────────────
# MÓDULO EMR — Clúster Spark
# ☁️ local→cloud: reemplaza el Spark local
# Los mismos jobs PySpark corren aquí sin cambios
# ──────────────────────────────────────────

resource "aws_security_group" "emr_master" {
  name        = "${var.project_name}-emr-master-sg"
  description = "Security group nodo master EMR"
  vpc_id      = var.vpc_id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-emr-master-sg" }
}

resource "aws_security_group" "emr_core" {
  name        = "${var.project_name}-emr-core-sg"
  description = "Security group nodos core EMR"
  vpc_id      = var.vpc_id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-emr-core-sg" }
}

resource "aws_emr_cluster" "spark" {
  name          = "${var.project_name}-spark-cluster"
  release_label = "emr-6.15.0"
  applications  = ["Spark", "Hadoop"]

  service_role     = var.emr_service_role_arn
  log_uri          = "s3://${var.log_bucket_id}/emr-logs/"

  ec2_attributes {
    subnet_id                         = var.private_subnet_ids[0]
    instance_profile                  = var.emr_ec2_instance_profile
    emr_managed_master_security_group = aws_security_group.emr_master.id
    emr_managed_slave_security_group  = aws_security_group.emr_core.id
    service_access_security_group     = aws_security_group.emr_service_access.id
  }

  master_instance_group {
    instance_type = var.master_instance_type
  }

  core_instance_group {
    instance_type  = var.core_instance_type
    instance_count = var.core_instance_count
  }

  # Configuración de Spark optimizada para el dataset
  configurations_json = jsonencode([
    {
      Classification = "spark-defaults"
      Properties = {
        "spark.sql.shuffle.partitions" = "8"
        "spark.driver.memory"          = "4g"
        "spark.executor.memory"        = "4g"
      }
    }
  ])

  # Auto-terminar tras inactividad (ahorro de costes)
  auto_termination_policy {
    idle_timeout = 3600
  }

  tags = {
    Name = "${var.project_name}-spark-cluster"
  }
}

resource "aws_security_group" "emr_service_access" {
  name        = "${var.project_name}-emr-service-access-sg"
  description = "Security group service access EMR"
  vpc_id      = var.vpc_id

  ingress {
    from_port       = 9443
    to_port         = 9443
    protocol        = "tcp"
    security_groups = [aws_security_group.emr_master.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-emr-service-access-sg" }
}
