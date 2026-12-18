
terraform {
  backend "s3" {
    bucket       = "employee-management-tfstate-617908174456-ap-south-1"
    key          = "employee-management/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

provider "aws" {
  region = "ap-south-1"
}

# Security Group
resource "aws_security_group" "employee_app_sg" {
  name        = "employee-management-sg"
  description = "Allow SSH from my public IP only"
  vpc_id      = "vpc-09e4b41945c98c50a"

  # Allow SSH only from my public IP
  ingress {
    description = "SSH access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["139.5.250.76/32"]
  }

  # Allow outbound traffic
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "employee-management-sg"
  }
}

# EC2 Instance
resource "aws_instance" "employee_app_server" {
  ami                         = "ami-07a348a62693d5f3f"
  instance_type               = "t3.micro"
  subnet_id                   = "subnet-0612ac2f26fbce985"
  key_name                    = "employee-management-key"
  associate_public_ip_address = true

  metadata_options {
    http_tokens = "required"
  }

  root_block_device {
    volume_size           = 8
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  vpc_security_group_ids = [
    aws_security_group.employee_app_sg.id
  ]

  tags = {
    Name = "employee-management-server"
  }
}

output "instance_id" {
  description = "EC2 Instance ID"
  value       = aws_instance.employee_app_server.id
}

output "public_ip" {
  description = "EC2 Public IP"
  value       = aws_instance.employee_app_server.public_ip
}

output "private_ip" {
  description = "EC2 Private IP"
  value       = aws_instance.employee_app_server.private_ip
}
