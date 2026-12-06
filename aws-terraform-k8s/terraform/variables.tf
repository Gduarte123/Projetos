variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Prefix used in resource names and tags"
  type        = string
  default     = "portfolio"
}

variable "vpc_cidr" {
  description = "CIDR block of the VPC"
  type        = string
  default     = "10.20.0.0/16"
}

variable "public_subnet_cidrs" {
  description = "One public subnet per Availability Zone"
  type        = list(string)
  default     = ["10.20.1.0/24", "10.20.2.0/24"]
}

variable "instance_type" {
  description = "EC2 instance type (t3.micro is Free Tier eligible)"
  type        = string
  default     = "t3.micro"
}

variable "allowed_http_cidr" {
  description = "Who may reach the app on port 80. Use your own IP (x.x.x.x/32) to keep it private."
  type        = string
  default     = "0.0.0.0/0"
}

variable "container_image" {
  description = "Image published by the cicd-docker-pipeline project"
  type        = string
  default     = "ghcr.io/gduarte123/status-api:latest"
}
