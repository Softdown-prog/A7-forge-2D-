# Projetos A7 Forge

O motor é comum. Cada pasta em `projects/<id>/` tem um `project.json`
versionado e um `handoff.json` opcional. A raiz é sempre explícita;
não existe seleção global nem perfil Terrania embutido no motor.

A partir de `tools/visitor_forge_2d`, após instalar o pacote:

```sh
python -m visitor_forge_2d.project_workspace --root projects list
python -m visitor_forge_2d.project_workspace --root projects resume terrania
python -m visitor_forge_2d.project_workspace --root projects create --profile novo.json
python -m visitor_forge_2d.project_workspace --root projects revise terrania --profile revisao.json --expect SHA_DO_PERFIL
python -m visitor_forge_2d.project_workspace --root projects checkpoint terrania --handoff estado.json --first
python -m visitor_forge_2d.project_workspace --root projects checkpoint terrania --handoff estado.json --expect SHA_DO_HANDOFF
```

O perfil começa na revisão 1, com identidade e repositório estáveis.
Uma revisão exige o hash lido anteriormente e incremento de uma unidade.
O checkpoint `A7_PROJECT_HANDOFF_V1` contém `projectId`, `profileSha256`,
`agent`, `completed` (lista), `next` (texto) e `references` (lista);
o campo `contract` identifica a versão. Se o perfil mudar, o checkpoint
anterior permanece consultável, mas `handoffCurrent` é falso. O agente
deve revisar as diferenças antes de atualizar o checkpoint.

Antes de trabalhar, atualizar o checkout, executar resume, verificar
o CI e ler referências. Ao concluir um lote, atualizar o checkpoint com
o hash esperado e publicar os arquivos no Git com os commits relevantes.
Não usar força para sobrescrever um checkout de outro agente. A trava
local protege escritores do mesmo diretório, não é uma trava distribuída;
uma trava deixada por processo interrompido deve ser investigada antes
de remover. Não armazenar credenciais. Os perfis não são uma barreira
de segurança contra edição direta dos arquivos por quem tem acesso.

No primeiro lote, os perfis e checkpoints podem ser lidos e alterados
pela CLI. Ainda não são consumidos obrigatoriamente pelos renderizadores
ou workers. Não mover receitas existentes até integrar esses consumidores.
Câmera fixa a elevação; span e target continuam específicos da geometria
e do enquadramento de cada asset. As direções e formatos declarados são
políticas, não uma promessa de que todos os exportadores já os suportam.
Terrania é o piloto inicial, não uma alteração no repositório do jogo.

Estado inicial do piloto: issue #150, commit f362c21 (CI verde),
planejamento de escala 96 px validado; falta exportação e avaliação das
oito animações nessa escala, orçamento agregado e aprovação visual.
