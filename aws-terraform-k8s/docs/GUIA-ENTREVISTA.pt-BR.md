# Guia do projeto (para entrevista)

## Explicação em 30 segundos

"Criei com Terraform uma infraestrutura na AWS: uma VPC com sub-redes em duas zonas de disponibilidade e uma EC2 que roda a imagem Docker do meu outro projeto. A máquina não tem SSH: o acesso é pelo SSM Session Manager, o IMDSv2 é obrigatório e o disco é criptografado. Fiz também os manifestos Kubernetes da mesma aplicação, com 3 réplicas, probes e limites de recurso. No GitHub Actions, o Terraform passa por fmt, validate, TFLint e Trivy, e os manifestos são aplicados num cluster kind temporário para testar se a aplicação sobe e responde."

## Perguntas prováveis e respostas

**O que é Infraestrutura como Código e por que usar?**
É descrever a infraestrutura em arquivos versionados. Dá para revisar mudanças como código, repetir o ambiente igual e destruir tudo com um comando.

**O que o `terraform plan` faz?**
Compara o código com o estado atual e mostra o que vai criar, mudar ou destruir, sem aplicar nada. É a etapa de revisão antes do `apply`.

**O que é o state e por que guardar no S3?**
O state é o "mapa" do que o Terraform criou. Em equipe ele fica no S3, criptografado e com lock, para duas pessoas não aplicarem ao mesmo tempo. O bloco já está pronto em `versions.tf`.

**Por que duas sub-redes em zonas diferentes?**
Alta disponibilidade: se uma zona da AWS cair, a outra continua. É o mesmo princípio do HA que faço com firewalls.

**Por que não abrir SSH?**
Menos superfície de ataque e nenhuma chave para vazar. O SSM dá um terminal pela própria AWS, controlado por IAM e registrado no CloudTrail.

**O que é IMDSv2?**
O serviço de metadados da EC2 entrega credenciais temporárias. A versão 2 exige um token de sessão, o que bloqueia ataques SSRF que roubavam essas credenciais.

**Por que existe um `.trivyignore`?**
O Trivy apontou saída liberada para a internet. Em vez de esconder, documentei o motivo (a máquina precisa baixar pacotes e a imagem, e a saída já está limitada às portas 80/443) e o que eu faria em produção: sub-rede privada com NAT ou VPC endpoints. Aceitar um risco de forma consciente e documentada é prática normal em banco.

**Deployment x Service no Kubernetes?**
O Deployment mantém o número de réplicas e faz atualização gradual. O Service dá um endereço fixo e distribui o tráfego entre os pods.

**Readiness x liveness probe?**
Readiness diz se o pod pode receber tráfego. Liveness diz se o container travou e precisa ser reiniciado.

**Para que servem requests e limits?**
Requests é o que o scheduler reserva para o pod. Limits é o teto: acima da memória o container é encerrado e a CPU é limitada.

**O que você melhoraria?**
Sub-redes privadas com Load Balancer e Auto Scaling, state remoto, EKS e autenticação do GitHub na AWS por OIDC, sem chave fixa.
