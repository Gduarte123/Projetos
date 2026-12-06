# Linux Automation with Ansible

[![CI](https://github.com/Gduarte123/Projetos/actions/workflows/linux-automation-ansible.yml/badge.svg)](https://github.com/Gduarte123/Projetos/actions/workflows/linux-automation-ansible.yml)

> 🇧🇷 Versão em português do roteiro do projeto: [docs/GUIA-ENTREVISTA.pt-BR.md](docs/GUIA-ENTREVISTA.pt-BR.md)

Automated **baseline and hardening of Debian servers** with Ansible, plus **Bash and Python monitoring scripts** that follow the Nagios exit-code convention.

This project reproduces, in a public and generic lab, the kind of work I do daily as a Linux infrastructure analyst: keeping dozens of servers configured the same way, secured, and monitored, without logging into each one by hand.

## What it does

| Role / script | What it automates |
|---|---|
| `roles/common` | Base packages, timezone, NTP (chrony), fail2ban and automatic security updates |
| `roles/users` | Admin users with SSH keys and sudo (validated with `visudo` before applying) |
| `roles/ssh_hardening` | Disables root login and passwords, limits auth tries; config is tested with `sshd -t` before restart |
| `roles/firewall` | UFW with default-deny, SSH rate-limited, and per-group ports (e.g. 80/443 only on web servers) |
| `scripts/health_check.sh` | Disk, memory, load and service checks; returns OK / WARNING / CRITICAL |
| `scripts/backup_check.py` | Alerts when the newest backup is too old or too small |

## Architecture

```
            ┌──────────────────────┐
            │  Control node        │
            │  ansible-playbook    │
            └─────────┬────────────┘
                      │ SSH (key-based)
        ┌─────────────┴─────────────┐
        ▼                           ▼
  web01 (192.168.56.11)       db01 (192.168.56.12)
  group: web → 80/443         group: db
```

Variables are layered: defaults inside each role → `group_vars/all` → `group_vars/<group>`. Adding a server is just one line in `inventory/hosts.ini`.

## Quick start

Requirements: Ansible ≥ 2.15, Vagrant and VirtualBox.

```bash
git clone https://github.com/Gduarte123/Projetos.git
cd Projetos/linux-automation-ansible
ansible-galaxy collection install -r requirements.yml

vagrant up                       # creates web01 and db01
ansible-playbook site.yml        # configures both servers
ansible-playbook site.yml        # run again: everything should be "ok" (idempotent)

ansible-playbook site.yml --tags ssh   # run only one part
vagrant destroy -f               # clean up
```

Monitoring scripts:

```bash
./scripts/health_check.sh -w 80 -c 90 -s "ssh chrony"
./scripts/backup_check.py /var/backups/db --pattern "*.sql.gz" --max-age-hours 26 --min-size-mb 1
```

## CI

Every push runs GitHub Actions ([linux-automation-ansible.yml](../.github/workflows/linux-automation-ansible.yml)):

- `ansible-playbook --syntax-check` and **ansible-lint** (production profile)
- **ShellCheck** for Bash
- **Ruff** and **pytest** for Python (unit tests in [tests/](tests/))

## Design decisions

- **Safety first:** every risky change (sudoers, sshd) is validated before it is applied, and SSH is allowed on the firewall *before* the default-deny policy, so a run can never lock the admin out.
- **Idempotent:** running the playbook twice changes nothing the second time.
- **Monitoring-ready:** the scripts use Nagios exit codes, so they plug into Nagios, Icinga or Zabbix without changes.

## What I learned

- Structuring Ansible code in roles with prefixed variables (ansible-lint rules)
- Validating configuration before restarting critical services
- Writing testable Python (logic separated from the CLI) and linting Bash with ShellCheck
- Building a CI pipeline that checks infrastructure code on every commit

## Next steps

- [ ] Molecule tests for each role
- [ ] Ansible Vault for secrets
- [ ] Deploy `health_check.sh` as a systemd timer through Ansible

## Author

**Gabriel Duarte de Oliveira** - Linux infrastructure analyst moving into DevOps / Cloud.

License: [MIT](LICENSE)
