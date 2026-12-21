# Employee Management System - End-to-End DevOps Project

## Project Overview

This project demonstrates an end-to-end DevOps implementation for an Employee Management System.

A Python Flask application provides REST APIs to manage employee records. PostgreSQL is used as the database. The application is containerized using Docker and deployed to Kubernetes.

The project integrates Jenkins CI/CD, Terraform, Ansible, AWS EC2, Docker Hub, and Kubernetes.

## Technology Stack

| Category | Technology |
|---|---|
| Application | Python, Flask |
| Database | PostgreSQL |
| API | REST API, JSON |
| CI/CD | Jenkins |
| Version Control | Git, GitHub |
| Containerization | Docker |
| Container Registry | Docker Hub |
| Container Orchestration | Kubernetes |
| Local Kubernetes | Kind |
| Kubernetes Networking | Gateway API, Envoy Gateway |
| Infrastructure as Code | Terraform |
| Configuration Management | Ansible |
| Cloud Platform | AWS EC2 |
| Testing | Pytest |
| Operating System | Ubuntu Linux, WSL |

## Project Architecture

Developer
   |
   v
GitHub Repository
   |
   v
Jenkins CI/CD Pipeline
   |
   +------ Automated Tests
   |
   +------ Terraform Validation
   |
   +------ Docker Build & Push
   |
   v
Kubernetes Deployment
   |
   v
Employee Management API
   |
   v
PostgreSQL Database

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Application health check |
| GET | `/db-health` | Database health check |
| POST | `/employees` | Create an employee |
| GET | `/employees` | Get all employees |
| GET | `/employees/<id>` | Get an employee by ID |
| PUT | `/employees/<id>` | Update employee details |
| DELETE | `/employees/<id>` | Delete an employee |

## CI/CD Pipeline

Jenkins automates the application build, testing, and deployment process.

Pipeline stages include:

1. Checkout source code from GitHub.
2. Authenticate with AWS.
3. Initialize and validate Terraform.
4. Generate Terraform execution plan.
5. Install application dependencies.
6. Run automated tests using Pytest.
7. Build the Docker image.
8. Push the image to Docker Hub.
9. Deploy the application to Kubernetes.
10. Deploy using Docker Compose.
11. Perform application health checks.
12. Configure the AWS EC2 server using Ansible.
13. Deploy the application to AWS EC2.

## Kubernetes Deployment

The application is deployed on a local Kubernetes cluster created using Kind.

Kubernetes resources include:

- Employee application Deployment
- PostgreSQL StatefulSet
- Persistent Volume Claim for database storage
- PostgreSQL initialization Job
- Application and database Services
- ConfigMap and Secret
- Horizontal Pod Autoscaler (HPA)
- Gateway API and HTTPRoute
- Jenkins ServiceAccount and RBAC permissions

Apply Kubernetes resources using:

`kubectl apply -k k8s/`

## Terraform Infrastructure

Terraform is used for AWS infrastructure provisioning and management.

The Terraform configuration uses an S3 remote backend to store the Terraform state.

Useful commands:

`terraform init`

`terraform validate`

`terraform plan`

Review the Terraform plan carefully before applying infrastructure changes.

## Docker Deployment

The application is containerized using Docker.

Build the Docker image:

`docker build -t employee-management-app .`

Run the application using Docker Compose:

`docker compose up -d`

Check running containers:

`docker compose ps`

## Ansible Configuration Management

Ansible is used to configure and manage the AWS EC2 server.

Check the Ansible playbook syntax:

`ansible-playbook --syntax-check -i ansible/inventory.ini ansible/playbook.yml`

Ansible automates server configuration and application deployment.

## Testing

Automated tests are executed using Pytest.

The Jenkins pipeline successfully executed two automated tests.

Application API endpoints were also tested for:

- Application health
- Database health
- Employee creation
- Employee listing
- Employee retrieval
- Employee updates
- Employee deletion

## Project Results

The Jenkins CI/CD pipeline completed successfully.

Verified deployment targets:

- Kubernetes cluster using Kind
- Local Docker Compose environment
- AWS EC2 instance

Docker image pushed to Docker Hub:

`reyazesheik/employee-management:28`

The application health checks returned successful responses across the tested environments.

## Security Practices

- Sensitive credentials are stored outside Git.
- Environment files and private keys are excluded using `.gitignore`.
- Kubernetes database credentials are stored in Kubernetes Secrets.
- Jenkins uses dedicated credentials for external services.
- Terraform state is stored in a secured S3 backend.
- Jenkins Kubernetes access is controlled using RBAC permissions.

Never commit passwords, API keys, private SSH keys, Kubernetes tokens, or Terraform state files to the repository.

## Repository

GitHub: https://github.com/reyazesheik/employee-management-devops

## Author

Reyaz Ahamad.Shaik
