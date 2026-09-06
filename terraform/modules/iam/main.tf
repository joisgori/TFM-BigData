# ──────────────────────────────────────────
# MÓDULO IAM — Roles y políticas
# Principio de mínimo privilegio
# ──────────────────────────────────────────

# Rol para EMR (Spark)
resource "aws_iam_role" "emr_service" {
  name = "${var.project_name}-emr-service-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "elasticmapreduce.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "emr_service" {
  role       = aws_iam_role.emr_service.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonElasticMapReduceRole"
}

# Rol para instancias EC2 del clúster EMR
resource "aws_iam_role" "emr_ec2" {
  name = "${var.project_name}-emr-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "emr_ec2" {
  role       = aws_iam_role.emr_ec2.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonElasticMapReduceforEC2Role"
}

# Política de acceso a S3 para EMR
resource "aws_iam_policy" "emr_s3_access" {
  name        = "${var.project_name}-emr-s3-access"
  description = "Acceso de EMR a los buckets S3 del data lake"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject", "s3:PutObject",
          "s3:DeleteObject", "s3:ListBucket"
        ]
        Resource = var.s3_bucket_arns
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "emr_s3" {
  role       = aws_iam_role.emr_ec2.name
  policy_arn = aws_iam_policy.emr_s3_access.arn
}

resource "aws_iam_instance_profile" "emr_ec2" {
  name = "${var.project_name}-emr-ec2-profile"
  role = aws_iam_role.emr_ec2.name
}
