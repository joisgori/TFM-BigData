# ──────────────────────────────────────────
# MAIN — Ensamblado de módulos
# TFM BigData — Arquitectura AWS
# ──────────────────────────────────────────

module "vpc" {
  source             = "./modules/vpc"
  project_name       = var.project_name
  vpc_cidr           = var.vpc_cidr
  availability_zones = var.availability_zones
}

module "s3" {
  source       = "./modules/s3"
  project_name = var.project_name
  environment  = var.environment
}

module "iam" {
  source         = "./modules/iam"
  project_name   = var.project_name
  s3_bucket_arns = values(module.s3.bucket_arns)
}

module "rds" {
  source             = "./modules/rds"
  project_name       = var.project_name
  vpc_id             = module.vpc.vpc_id
  vpc_cidr           = var.vpc_cidr
  private_subnet_ids = module.vpc.private_subnet_ids
  rds_instance_class = var.rds_instance_class
  rds_db_name        = var.rds_db_name
  rds_username       = var.rds_username
  rds_password       = var.rds_password
}

module "emr" {
  source                   = "./modules/emr"
  project_name             = var.project_name
  vpc_id                   = module.vpc.vpc_id
  private_subnet_ids       = module.vpc.private_subnet_ids
  public_subnet_ids        = module.vpc.public_subnet_ids
  emr_service_role_arn     = module.iam.emr_service_role_arn
  emr_ec2_instance_profile = module.iam.emr_ec2_instance_profile
  log_bucket_id            = module.s3.bucket_ids["raw"]
  master_instance_type     = var.emr_master_instance_type
  core_instance_type       = var.emr_core_instance_type
  core_instance_count      = var.emr_core_instance_count
}

module "redshift" {
  source             = "./modules/redshift"
  project_name       = var.project_name
  vpc_id             = module.vpc.vpc_id
  vpc_cidr           = var.vpc_cidr
  private_subnet_ids = module.vpc.private_subnet_ids
  redshift_username  = var.redshift_username
  redshift_password  = var.redshift_password
}
