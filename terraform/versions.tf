terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # ☁️ local→cloud:
  # En producción, habilitar este backend para guardar
  # el state en S3 en lugar de localmente:
  # backend "s3" {
  #   bucket         = "tfm-bigdata-terraform-state"
  #   key            = "prod/terraform.tfstate"
  #   region         = "eu-west-1"
  #   encrypt        = true
  #   dynamodb_table = "tfm-terraform-locks"
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "TFM-BigData"
      Environment = var.environment
      ManagedBy   = "Terraform"
      Owner       = "jois-dev"
    }
  }
}
