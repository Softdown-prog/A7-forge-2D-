# Estudo unificado de assets — Terrania

31 referências fornecidas pelo proprietário: 12 criaturas, 1 objeto
natural, 6 cajados, 4 túnicas, 4 escudos e 4 projéteis mágicos. O catálogo
TSV identifica os originais por nome e SHA-256 e anota 34 conceitos
visuais, dos quais 18 atravessam categorias. As anotações são hipóteses visuais manuais, não medições,
máscaras segmentadas, materiais físicos ou receitas recuperadas.
O grupo identifica famílias aproximadas para revisão de vazamento;
não comprova ausência de variantes correlacionadas.

**Uso exclusivo de referência e benchmark qualitativo**, sem aprovação
de treino, arte ou promoção. Os arquivos binários originais foram
verificados localmente e reunidos em pacote separado, não estão neste
PR. Não substituir acervos anteriores. Não usar tags como se fossem
verdade de pixel; não copiar fundos, halos, ruído ou poses como requisito.
O perfil do Terrania governa arte final (96 px quando aplicável, quatro
vistas reais quando necessário). O motor/modelo deve ser genérico.

## Verificação local

~~~sh
cd tools/visitor_forge_2d/projects/terrania/references/unified_asset_study
python -m unittest -v
python reference_catalog.py
python reference_catalog.py --sources /data/review/reference-originals
~~~

5/5 testes focados passaram; 31/31 originais conferidos por SHA-256.
SHA-256 de catalog.tsv:
657c35a9487a05b95c26f1442ca4b3a6d04906254fcbf5c239af17175113ef76.
Sem --sources, verifiedSources=0: apenas integridade estrutural.
Não é treinamento nem homologação integral.

## Aprendizado compartilhado, não geradores por criatura

Objetivo: modelo CPU condicionado por intenção, categoria e atributos
autorizados, que proponha **programas Canvas e receitas editáveis**.
Geometria exata permanece no motor determinístico. O modelo decide
topologia, componentes, proporções, arranjo, materiais e detalhes que
não estejam explícitos na entrada. O renderer executa e mede validade.
Uma representação compartilhada de partes, relações, parâmetros
geométricos e materiais é a hipótese de arquitetura; não pressupõe que
um único checkpoint ou uma rede grande seja a melhor solução.

Exemplos de transferência a testar:
- madeira/fibras: toco, fera vegetal, golem, cajado, móveis;
- cristais/facetas: lodo, lesma, besouro, cajado, joia;
- curvas/ramificações/enrolamentos: raízes, caudas, serpentes, cipós,
  cintos e cordões;
- escamas/padrões: répteis, cobras ornamentais, armaduras e bordados;
- camadas/encaixes/recortes: criaturas, roupas, armas e construções;
- luz/material: quitina, metal, tecido, rocha, gel e madeira.

## Plano único e dependências

1. Consolidar verificadores 003–007 e pilotos P0/P1 (#210–217);
   os PRs permanecem experimentais, sem declarar main homologada.
2. Sincronizar Dataset em modo leitura: revisão
   fdccc32c431d0db52fd42cfe180fcdbeec75daf9 contém planos 008 vegetation,
   009 relief, 010 composition, 011 union_contours, 012 offsets,
   013 bezier_contacts, 014 curved_cutouts, 015 smoothing. Planos
   não comprovam ZIP oficial, execução ou compatibilidade. Validar
   cada artefato/revisão/hash e reaproveitar código existente.
3. Contrato comum de intenção e grafo de partes: papel, primitiva,
   parâmetros, relações/âncoras, oclusão, material, padrão, vista.
   Adaptadores versionados para os contratos existentes, sem alterar
   nem misturar corpora. Separar observação, decisão prevista e
   execução determinística. Adicionar acabamento P2 como executor
   compartilhado para criaturas, objetos e roupa.
4. Corpus sintético de composição cruzada: grupos por receita-base,
   família e origem; splits congelados; reservar combinações inteiras
   de categoria/material/estrutura. Não usar seed, imagem-alvo,
   máscara-alvo ou receita completa como entrada. Referências do
   proprietário ficam fora do treino e das métricas supervisionadas,
   até autorização e revisão de proveniência.
5. Piloto de aprendizado CPU: representação comum + cabeças pequenas
   condicionadas, comparadas a regras, reamostragem e modelos isolados.
   Aprender distribuições multimodais de partes/proporções e materiais.
   Medir transferência em combinações retidas, validade, diversidade,
   contatos, rejeições, consumo de RAM e tempo, com render de inspeção
   a 96/256 px. Contabilizar falhas; se baseline empatar/ganhar,
   preservar regra padrão. Aprovação visual independente.
6. Expandir para todas as famílias de assets do jogo, incluindo
   armaduras, armas, vegetação, arquitetura, objetos, terreno, NPCs
   e criaturas. Não criar um modelo por referência nem confundir
   aumento de amostras correlacionadas com generalização.

Este PR entrega catálogo e verificação de cobertura, não o contrato
treinável, o modelo multitarefa, pesos ou geração autônoma. Nenhum
deploy, treino de produção, merge ou alteração no Dataset/VPS.

## Continuação: representação comum

Piloto do [contrato de intenção e grafo de partes](../../../../docs/A7_ASSET_GRAPH.md) implementado, com adaptador P0/P1. Ainda não é corpus treinável nem modelo aprendido.

## Ampliação: escudos e projéteis mágicos

Usar as categorias já previstas no grafo de assets: armor e effect;
famílias shield e spell_projectile. Quatro escudos (cristal, torre
de escamas, redondo de madeira, grifo) e quatro projéteis (raio,
energia arcana, gelo, fogo). Os 23 registros anteriores ficam intactos.
Sete conceitos adicionais: rim, relief, emblem, core, trail, particles,
opacity_gradient. Emissão, facetas, madeira, escamas, folhagem, padrões
e enrolamentos continuam compartilhados, não duplicados por categoria.

components.tsv identifica 24 regiões retangulares anotadas manualmente
(3 por imagem nova), em coordenadas normalizadas inteiras 0..1000.
reference_components.py valida identidade, conceito, caixa e hash
do original antes de exportar recortes RGB via Pillow em diretório novo.
Não é segmentação automática, alpha recuperado, máscara, mapa de material,
geometria vetorizada ou receita treinável. Regiões podem sobrepor-se e
conter fundo ou elementos vizinhos. Não tratar os 24 recortes como
amostras independentes ou distribuir entre splits. Preservar o original,
a relação com a fonte e reference_only; não carregar recortes no treino.

~~~sh
python reference_components.py --sources /data/review/reference-originals --output /data/review/component-crops-001
~~~

Piloto local: 31 hashes verificados, 5 testes (3 existentes atualizados
para o inventário e 2 novos), 24 PNG exportados e inspecionados em
folha de contato. Originais e recortes não adicionados ao Git.
Sem homologação integral ou treinamento.

Próxima evolução do executor compartilhado: contornos/offsets para
aros, painéis e relevos; padrões orientados para escamas, madeira e
bordados; curvas afuniladas, ramificações, partículas e composição
RGBA com opacidade e emissão para efeitos. O grafo V1 só tem cor RGB
e caminhos fechados: não simular alpha ou emissão como se estivessem
implementadas. Versionar extensões e validar em CPU, com comparação
entre regras e decisões aprendidas, inclusive combinações retidas.
Animar efeitos e conferir direção, duração e continuidade em etapa
posterior; não exigir aura externa nos equipamentos ou criaturas.
Nenhuma alteração nos corpora do Dataset Forge, VPS ou runtime.
