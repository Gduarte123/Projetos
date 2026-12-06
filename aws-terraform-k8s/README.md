# AWS Infrastructure with Terraform + Kubernetes Basics

[![aws-terraform-k8s](https://github.com/Gduarte123/Projetos/actions/workflows/aws-terraform-k8s.yml/badge.svg)](https://github.com/Gduarte123/Projetos/actions/workflows/aws-terraform-k8s.yml)

> 🇧🇷 Guia em português: [docs/GUIA-ENTREVISTA.pt-BR.md](docs/GUIA-ENTREVISTA.pt-BR.md)

Two ways to run the same container (the `status-api` image built by [cicd-docker-pipeline](../cicd-docker-pipeline)):

1. **`terraform/`**: Infrastructure as Code that creates a VPC and a hardened EC2 instance on AWS running the container.
2. **`k8s/`**: Kubernetes manifests that run 3 replicas of the container behind a Service, tested automatically on a throwaway cluster in CI.

## 1. Terraform on AWS

```
                    Internet
                        │  :80 (allowed_http_cidr)
                ┌───────▼────────────────────────────┐
  VPC 10.20.0.0/16      │                            │
  ┌─────────────────────┼──────────┐ ┌──────────────┐│
  │ public subnet AZ-a  │          │ │ public subnet││
  │   ┌─────────────────▼───────┐  │ │ AZ-b (spare) ││
  │   │ EC2 t3.micro (AL2023)   │  │ └──────────────┘│
  │   │ docker: status-api      │  │                 │
  │   │ IMDSv2, encrypted disk  │  │                 │
  │   └─────────────────────────┘  │                 │
  └────────────────────────────────┘                 │
                └────────────────────────────────────┘
   Admin access: SSM Session Manager (no SSH port, no keys)
```

| File | Creates |
|---|---|
| `network.tf` | VPC, Internet Gateway, 2 public subnets in different AZs, route table; locks down the default security group |
| `compute.tf` | Security group (only HTTP in, only 80/443 out), IAM role for SSM, EC2 with IMDSv2 and encrypted gp3 disk |
| `user_data.sh.tftpl` | Boot script: installs Docker and starts the container |
| `variables.tf` / `outputs.tf` | Inputs (region, CIDRs, instance type, image) and outputs (URL, instance id) |

### Security decisions

- **No SSH**: port 22 is closed and there are no key pairs; administration goes through **AWS SSM Session Manager**, which is audited in CloudTrail.
- **IMDSv2 required**: protects the instance's credentials against SSRF attacks.
- **Encrypted root volume** and **least-privilege security group**.
- The default security group is emptied so nothing can use it by accident.
- Every resource is tagged (`Project`, `ManagedBy`) through `default_tags`.
- Trivy scans the code in CI. One finding (egress to the internet on 80/443) is a documented, accepted risk in [.trivyignore](terraform/.trivyignore).

### Deploy (costs: Free Tier eligible; destroy when done)

```bash
cd aws-terraform-k8s/terraform
cp terraform.tfvars.example terraform.tfvars   # set your IP in allowed_http_cidr
terraform init
terraform plan          # review what will be created
terraform apply
# wait ~2 min, then open the app_url output
aws ssm start-session --target $(terraform output -raw instance_id)   # shell without SSH
terraform destroy       # remove everything
```

## 2. Kubernetes

| Manifest | What it does |
|---|---|
| `namespace.yaml` | Isolates the app in its own namespace |
| `deployment.yaml` | 3 replicas, rolling updates, CPU/memory requests and limits, readiness and liveness probes on `/health`, non-root + read-only filesystem + all Linux capabilities dropped |
| `service.yaml` | ClusterIP Service that load-balances across the pods |
| `kustomization.yaml` | Applies everything with one command |

Run it locally with [kind](https://kind.sigs.k8s.io/) or Minikube:

```bash
kind create cluster
docker build -t ghcr.io/gduarte123/status-api:latest ../cicd-docker-pipeline
kind load docker-image ghcr.io/gduarte123/status-api:latest
kubectl apply -k aws-terraform-k8s/k8s
kubectl -n status-api get pods
kubectl -n status-api port-forward svc/status-api 8080:80
curl localhost:8080/api/info     # run it several times: the hostname changes between pods
```

## CI ([workflow](../.github/workflows/aws-terraform-k8s.yml))

No AWS credentials are stored in GitHub and nothing is created in AWS by CI.

- **terraform** job: `fmt -check`, `init`, `validate`, **TFLint** and **Trivy** IaC scan.
- **kubernetes** job: creates a **kind** cluster, builds the image, deploys the manifests, waits for the 3 replicas and calls the API through the Service.

## What I learned

- Writing Terraform split by responsibility (network, compute) with variables and outputs
- AWS networking basics: VPC, subnets across AZs, route tables, Internet Gateway, security groups
- Replacing SSH with SSM and enforcing IMDSv2
- Kubernetes Deployments, Services, probes, resource limits and pod security settings
- Testing infrastructure code in CI without touching a real cloud account

## Next steps

- [ ] Private subnets + Application Load Balancer + Auto Scaling Group
- [ ] Remote state in S3 with locking (block already prepared in `versions.tf`)
- [ ] Deploy the Kubernetes manifests to Amazon EKS
- [ ] GitHub Actions → AWS with OIDC (no long-lived keys) for `terraform plan` on pull requests
