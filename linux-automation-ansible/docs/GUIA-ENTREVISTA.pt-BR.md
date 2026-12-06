# Guia do projeto (para entrevista)

## Explicação em 30 segundos

"Eu automatizei a configuração básica e o hardening de servidores Debian com Ansible. Um único comando instala pacotes, cria usuários com chave SSH, bloqueia login de root e senha, e configura o firewall com tudo fechado por padrão. Também fiz scripts de monitoramento em Bash e Python que seguem o padrão do Nagios. Tudo passa por um pipeline no GitHub Actions com lint e testes. É uma versão pública e genérica do que eu faço no trabalho com dezenas de servidores."

## Perguntas prováveis e respostas

**O que é idempotência?**
Rodar o playbook duas vezes dá o mesmo resultado. Na segunda vez nada muda, porque o Ansible só altera o que está diferente do estado desejado.

**Por que usar roles?**
Cada role cuida de um assunto (usuários, SSH, firewall). Fica fácil reaproveitar, testar e ligar ou desligar uma parte com `--tags`.

**Como você evita se trancar fora do servidor?**
1. O `sshd` é validado com `sshd -t` antes de reiniciar.
2. O sudoers é validado com `visudo -cf`.
3. A regra do SSH no firewall é criada antes de ativar o bloqueio padrão.

**Qual a diferença entre `defaults` e `group_vars`?**
`defaults` é o valor padrão da role, com a menor prioridade. `group_vars` sobrescreve por grupo de servidores, por exemplo, abrir 80/443 só no grupo `web`.

**O que o handler faz?**
Só reinicia o SSH se o arquivo de configuração mudou, e só uma vez no fim, mesmo que várias tarefas avisem.

**Por que códigos de saída 0/1/2?**
É o padrão do Nagios (OK, WARNING, CRITICAL). Assim o script entra direto em qualquer ferramenta de monitoramento.

**O que o pipeline de CI verifica?**
Sintaxe do playbook, ansible-lint, ShellCheck no Bash, Ruff e testes com pytest no Python.

**O que você melhoraria?**
Testes das roles com Molecule, segredos com Ansible Vault e o health check rodando por um timer do systemd.

## Como relaciono com meu trabalho

Na empresa eu administro firewalls pfSense/OPNsense em alta disponibilidade e servidores Linux. Este repositório mostra as mesmas práticas sem expor nenhum dado real de clientes.
