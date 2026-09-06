# ──────────────────────────────────────────
# MÓDULO S3 — Data Lake por capas
# ☁️ local→cloud: reemplaza data/raw, data/bronze,
# data/silver, data/gold del entorno local
# ──────────────────────────────────────────

locals {
  layers = ["raw", "bronze", "silver", "gold"]
}

resource "aws_s3_bucket" "layers" {
  for_each = toset(local.layers)
  bucket   = "${var.project_name}-${each.key}-${var.environment}"

  tags = {
    Name  = "${var.project_name}-${each.key}"
    Layer = each.key
  }
}

# Bloquear acceso público en todos los buckets
resource "aws_s3_bucket_public_access_block" "layers" {
  for_each = aws_s3_bucket.layers

  bucket                  = each.value.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Versionado en bucket raw (protección ante borrados accidentales)
resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.layers["raw"].id
  versioning_configuration {
    status = "Enabled"
  }
}

# Lifecycle: mover datos bronze/silver a Glacier tras 90 días
resource "aws_s3_bucket_lifecycle_configuration" "bronze" {
  bucket = aws_s3_bucket.layers["bronze"].id

  rule {
    id     = "archive-old-data"
    status = "Enabled"
    filter { prefix = "" }

    transition {
      days          = 90
      storage_class = "GLACIER"
    }
  }
}
