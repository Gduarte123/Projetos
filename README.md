# Gabriel Duarte de Oliveira · Infrastructure → DevOps / Cloud

> 🇧🇷 Analista de infraestrutura Linux em transição para DevOps/Cloud. Cada projeto tem um guia em português na pasta `docs/`.

Linux infrastructure analyst (firewalls in high availability, Linux servers, automation with Bash/Python/PowerShell) building DevOps and Cloud skills. Postgraduate program in DevOps & Cloud Architecture starting in 2027.

**Stack:** Linux (Debian, Oracle Linux) · Ansible · Bash · Python · Docker · GitHub Actions · Terraform · AWS · Kubernetes · Prometheus/Grafana · Nagios

## Main projects

| Project | What it shows | CI |
|---|---|---|
| [linux-automation-ansible](linux-automation-ansible) | Ansible roles for baseline and hardening of Debian servers (users, SSH, UFW, updates) + Bash/Python monitoring scripts with Nagios exit codes | [![ci](https://github.com/Gduarte123/Projetos/actions/workflows/linux-automation-ansible.yml/badge.svg)](https://github.com/Gduarte123/Projetos/actions/workflows/linux-automation-ansible.yml) |
| [cicd-docker-pipeline](cicd-docker-pipeline) | Multi-stage, non-root Docker image delivered by a pipeline: lint, tests, smoke test, Trivy vulnerability scan, publish to GHCR | [![ci](https://github.com/Gduarte123/Projetos/actions/workflows/cicd-docker-pipeline.yml/badge.svg)](https://github.com/Gduarte123/Projetos/actions/workflows/cicd-docker-pipeline.yml) |
| [aws-terraform-k8s](aws-terraform-k8s) | Terraform for a VPC + hardened EC2 on AWS (no SSH, SSM, IMDSv2) and Kubernetes manifests tested on a kind cluster in CI | [![ci](https://github.com/Gduarte123/Projetos/actions/workflows/aws-terraform-k8s.yml/badge.svg)](https://github.com/Gduarte123/Projetos/actions/workflows/aws-terraform-k8s.yml) |

The three projects connect: the image built in **cicd-docker-pipeline** is the one deployed by **aws-terraform-k8s**, on EC2 and on Kubernetes.

## Labs

Hands-on labs with screenshots:

- [Docker](Docker) · Docker Compose stack managed with Portainer
- [Kubernetes with Minikube](<Kubernetes em ambiente local (Minikube)>) · Deployment with replicas, Service and Ingress
- [Prometheus + Grafana](<Monitoramento com Prometheus + Grafana>) · monitoring stack in containers
- [Nginx web server](<Servidor Web com Nginx>) · Nginx with UFW
- [Automatic backup server](<Servidor de Backup Automático>) · scheduled, compressed backups with logs
- [Samba file sharing](<Compartilhamento com Samba>)

