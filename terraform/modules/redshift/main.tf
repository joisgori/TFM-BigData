# ──────────────────────────────────────────
# MÓDULO REDSHIFT SERVERLESS
# Data warehouse analítico para dbt
# ☁️ local→cloud: reemplaza DuckDB local
# ──────────────────────────────────────────

# Namespace — contenedor lógico del warehouse
resource "aws_redshiftserverless_namespace" "main" {
  namespace_name      = "${var.project_name}-namespace"
  db_name             = "expedia_dw"
  admin_username      = var.redshift_username
  admin_user_password = var.redshift_password

  tags = {
    Name = "${var.project_name}-redshift-namespace"
  }
}

# Workgroup — cómputo del warehouse
resource "aws_redshiftserverless_workgroup" "main" {
  namespace_name = aws_redshiftserverless_namespace.main.namespace_name
  workgroup_name = "${var.project_name}-workgroup"
  base_capacity  = 8

  subnet_ids         = var.private_subnet_ids
  security_group_ids = [aws_security_group.redshift.id]

  publicly_accessible = false

  tags = {
    Name = "${var.project_name}-redshift-workgroup"
  }
}

# Security group para Redshift
resource "aws_security_group" "redshift" {
  name        = "${var.project_name}-redshift-sg"
  description = "Security group para Redshift Serverless"
  vpc_id      = var.vpc_id

  ingress {
    from_port   = 5439
    to_port     = 5439
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
    description = "Redshift desde dentro de la VPC"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-redshift-sg"
  }
}
