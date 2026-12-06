# Guia do projeto (para entrevista)

## Explicação em 30 segundos

"Fiz um pipeline de CI/CD no GitHub Actions para uma API em Python que roda em Docker. A cada push, o pipeline roda lint e testes, constrói a imagem, sobe o container para ver se ele responde, procura vulnerabilidades com o Trivy e, se tudo passar na branch main, publica a imagem no GitHub Container Registry com a tag do commit. A imagem é multi-stage, roda sem root e tem health check."

## Perguntas prováveis e respostas

**Qual a diferença entre CI e CD?**
CI (integração contínua) é testar e validar cada mudança automaticamente. CD (entrega contínua) é empacotar e publicar o que passou, pronto para ir para produção.

**Por que multi-stage build?**
O primeiro estágio instala as dependências e o segundo copia só o resultado. A imagem final fica menor e sem ferramentas de compilação, o que reduz a superfície de ataque.

**Por que rodar como usuário não-root?**
Se alguém explorar uma falha na aplicação, não ganha root dentro do container. Bancos e auditorias costumam exigir isso.

**O que o Trivy faz?**
Procura vulnerabilidades conhecidas (CVEs) nos pacotes da imagem. Se achar HIGH ou CRITICAL com correção disponível, o pipeline falha e a imagem não é publicada. Isso é "shift-left security": achar o problema antes de chegar em produção.

**Por que taguear a imagem com o SHA do commit?**
Rastreabilidade. Sei exatamente qual código está em cada imagem, e para voltar uma versão basta usar a tag anterior. Só com `latest` isso não é possível.

**O que é o smoke test?**
Um teste rápido que sobe o container e confere se `/health` responde. Ele pega erros que os testes unitários não pegam, como uma dependência faltando na imagem.

**Como o pipeline publica sem senha guardada?**
Usa o `GITHUB_TOKEN`, um token temporário que o GitHub cria para cada execução, com permissão só de escrever pacotes.

**O que você melhoraria?**
Assinar as imagens com Cosign, gerar SBOM e fazer deploy automático no Kubernetes.
