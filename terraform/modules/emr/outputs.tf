output "cluster_id"  { value = aws_emr_cluster.spark.id }
output "master_dns"  { value = aws_emr_cluster.spark.master_public_dns }
