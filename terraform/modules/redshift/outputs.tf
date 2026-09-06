output "redshift_endpoint" {
  value = aws_redshiftserverless_workgroup.main.endpoint
}
output "redshift_db_name" {
  value = aws_redshiftserverless_namespace.main.db_name
}
output "workgroup_name" {
  value = aws_redshiftserverless_workgroup.main.workgroup_name
}
