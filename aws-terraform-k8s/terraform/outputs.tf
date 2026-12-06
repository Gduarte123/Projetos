output "app_url" {
  description = "Open this in the browser after ~2 minutes"
  value       = "http://${aws_instance.web.public_ip}/api/info"
}

output "instance_id" {
  description = "Connect with: aws ssm start-session --target <id>"
  value       = aws_instance.web.id
}

output "vpc_id" {
  value = aws_vpc.main.id
}
