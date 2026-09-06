variable "project_name"       { type = string }
variable "vpc_id"             { type = string }
variable "vpc_cidr"           { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "redshift_username" {
  type      = string
  sensitive = true
}
variable "redshift_password" {
  type      = string
  sensitive = true
}
