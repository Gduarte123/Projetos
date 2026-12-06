terraform {
  required_version = ">= 1.6"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Remote state (recommended for teams). Create the bucket once, then uncomment:
  # backend "s3" {
  #   bucket       = "my-terraform-state-bucket"
  #   key          = "portfolio/aws-terraform-k8s/terraform.tfstate"
  #   region       = "us-east-1"
  #   encrypt      = true
  #   use_lockfile = true # Terraform >= 1.10: native S3 state locking
  # }
}

provider "aws" {
  region = var.aws_region

  # Every resource gets these tags: makes cost and ownership easy to track.
  default_tags {
    tags = {
      Project   = var.project_name
      ManagedBy = "terraform"
    }
  }
}
