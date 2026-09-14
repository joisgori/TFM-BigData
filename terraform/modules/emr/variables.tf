variable "project_name"            { type = string }
variable "vpc_id"                  { type = string }
variable "private_subnet_ids"      { type = list(string) }
variable "emr_service_role_arn"    { type = string }
variable "emr_ec2_instance_profile"{ type = string }
variable "log_bucket_id"           { type = string }
variable "master_instance_type"    { type = string }
variable "core_instance_type"      { type = string }
variable "core_instance_count"     { type = number }

variable "public_subnet_ids" {
  type = list(string)
}
