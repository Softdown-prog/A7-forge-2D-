# Projetos A7 Forge

Consulte o [catálogo de dados por projeto](../asset_catalog/projects/README.md) antes de buscar receitas ou referências; preserve os caminhos e hashes dos consumidores.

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

O comando render usa obrigatoriamente um perfil e seu hash para prévias
estáticas e o comando animate vincula animações e máscaras ao mesmo
perfil. Os comandos legados continuam independentes. Ainda falta integrar
lotes e migrar receitas; não mover consumidores sem verificar compatibilidade.
Câmera fixa a elevação; span e target continuam específicos da geometria
e do enquadramento de cada asset. As direções e formatos declarados são
políticas, não uma promessa de que todos os exportadores já os suportam.
Terrania é o piloto inicial, não uma alteração no repositório do jogo.

Estado inicial do piloto: issue #150, commit f362c21 (CI verde),
planejamento de escala 96 px validado; falta exportação e avaliação das
oito animações nessa escala, orçamento agregado e aprovação visual.

## Render estático vinculado ao projeto

```sh
python -m visitor_forge_2d.project_workspace --root projects render terrania --request job.json
```

O JSON A7_PROJECT_RENDER_V1 exige contract, projectId, profileSha256,
jobId, recipe (objeto inline), format e exatamente um de scaleClass
(classe existente no perfil) ou heightPx (altura específica da criatura).
budgetException é opcional e exige justificativa e permissão no perfil.
Elevação e iluminação omitidas na receita são preenchidas pelo perfil;
valores conflitantes são rejeitados, não corrigidos silenciosamente.
Span e target permanecem dados da receita; o planejador ajusta span.
As vistas saem em projects/<id>/renders/<jobId>/ sem sobrescrita.
project-render.json registra revisão, hashes, escala, bytes por vista,
estimativa de memória RGBA e orçamento total da variante. Orçamento
excedido sem exceção é sinalizado como budgetAccepted=false; a saída
continua disponível para diagnóstico, nunca é promovida ao jogo.
RGB565 é simulado em PNG RGBA8 e não reduz por si só a memória decodificada.
A prévia usa geometria estática, sem rig/poses animadas, e suporta o limite
de quadro nativo de 1024 px do rasterizador atual. Render não altera checkpoint.
Não versionar PNGs de diagnóstico por padrão; referenciar artefatos de CI.

## Animações vinculadas ao projeto

    python -m visitor_forge_2d.project_workspace --root projects animate terrania --request job.json

O JSON A7_PROJECT_ANIMATION_V1 usa os mesmos campos do render estático
e acrescenta clips (1..8), maskSpec e referenceClip (ID de um clip).
Exige rig declarativo e contratos de animação, rig, máscara e escala
compatíveis com o perfil. A referência é o quadro zero do clip informado:
escolher repouso apoiado no solo. O plano de escala inclui todas as poses;
nenhum quadro é redimensionado separadamente. As linhas seguem exatamente
a ordem do perfil. O exportador de animação/máscaras aceita até 1024 px
por quadro, limitado também por estimativa conservadora de buffers de
2 GiB por ação (2147483648 bytes), sem reservar essa memória antecipadamente.
O manifesto registra a estimativa e o limite; não são medição de RAM total.
O quadro máximo é capacidade, não tamanho padrão; casas e construções
podem solicitar altura específica por asset. A rasterização nativa
suporta 1024 px; supersampling continua limitado a 1536 px de resolução
interna, preservando o teto anterior de trabalho. Para quadros grandes,
usar resolução nativa. Jobs que se aproximem de 2 GiB de buffers exigem
RAM adicional para o processo, SO e demais containers; ajustar o limite
do container somente depois de medir o consumo real. Quando não couber, falha antes de escrever, sem
reduzir altura. Dividir exportações mantendo o mesmo plano global
requer suporte adicional; não recalcular escala separadamente como
atalho. Os exportadores legados de GIF e lote ainda limitam 256 px.

project-animation.json vincula a revisão do perfil ao color-qa.json.
O orçamento padrão conta a soma de todos os spritesheets da variante
selecionada. Máscaras auxiliares e IDs têm total separado, além do total
completo; caso sejam distribuídos em runtime, contabilizar esse custo.
Não confundir a estimativa de memória RGBA com medição do navegador.
Nenhuma aprovação artística ou promoção automática ocorre.
