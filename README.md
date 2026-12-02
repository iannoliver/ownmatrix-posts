# ownmatrix-posts

Fila de posts do @ownmatrix.io. Um GitHub Actions publica o próximo post
aprovado toda quarta-feira, tentando de hora em hora das 8h às 12h (Brasília).

## Como funciona
- Cada post é uma pasta `posts/AAAA-MM-DD-slug/` com `post.json` e `imagem.jpg`.
- `status: draft` não publica. `approved` publica quando a data chegar.
- Depois de publicar, o workflow troca o status para `published`.
- O repositório precisa ser **público**: o Instagram baixa a imagem pelo link raw do GitHub.

## Configuração (uma vez)
1. Em Settings > Secrets and variables > Actions, crie:
   - `IG_SOFTWAREHOUSE_TOKEN` (token de usuário do sistema)
   - `IG_SOFTWAREHOUSE_ID` (ID numérico da conta)
2. Em Settings > Actions > General > Workflow permissions, marque "Read and write permissions".
3. Faça um teste manual em Actions > "Publicar post do dia" > Run workflow.
