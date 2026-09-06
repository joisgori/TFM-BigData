variable "project_name"       { type = string }
variable "vpc_id"             { type = string }
variable "vpc_cidr"           { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "rds_instance_class" { type = string }
variable "rds_db_name"        { type = string }
variable "rds_username" {
  type      = string
  sensitive = true
}
variable "rds_password" {
  type      = string
  sensitive = true
}
