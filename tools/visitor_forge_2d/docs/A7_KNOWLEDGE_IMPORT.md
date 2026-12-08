# Importação de conhecimento existente — fase 3

O importador lê o acervo versionado sem executar renderização nem inferir
anatomia, materiais ou partes. O plano offline não usa credenciais, rede
ou banco. O modo apply precisa de PostgreSQL/pgvector e R2 já homologados.

## Acervo atual

- 16 referências do catálogo legado, 481 regiões medidas (RGB, caixas,
  paletas e gradientes). Os originais legados estão no ZIP externo
  catalogado, não no Git. Não há máscaras semânticas dessas regiões.
- Oito relatórios de sprites: hidra, cavaleiro, mago, quatro variantes de
  mago e mago montado em grifo. 264 quadros com máscara 24×24. O detalhe
  64×64 está presente para 238 quadros (mago base: seis idle).
- Seis originais de sprites no repositório. Hidra e mago base precisam
  dos bytes originais externos. Identidade por SHA256, não nome parecido.
- 24 vetores lexicais de 256 dimensões por fonte, não embeddings visuais
  treinados. 264 caminhos de máscara 2D candidatos, sem aprovação.
  As 481 regiões antigas permanecem evidências de recorte, não vetores
  semânticos fabricados. Não confundir quadros com personagens únicos.
- O arquivo de notas sobre o grifo conserva a vista única, poses não
  montadas e exclusões de ajuste. Nenhum rótulo é promovido.

## Planejamento (qualquer ambiente)

    python -m visitor_forge_2d.knowledge_import --project-dir tools/visitor_forge_2d/projects/terrania

Opcionalmente, acrescente --legacy-archive /caminho/arquivo-legado.zip
e --original-dir /caminho/originais (arquivos SHA256.webp ou SHA256.png).
O ZIP é verificado pelo verificador existente, sem extrair caminhos no
filesystem. Os hashes de todos os recortes são conferidos novamente na
leitura de origem. Os originais de sprites são conferidos por SHA256 e
dimensões. O detalhe compactado é descompactado com limite e hash.
O plano enumera objetos, hashes, tamanho, candidatos e originais ausentes.
Limite 128 MiB de snapshot, 32 MiB por objeto; processamento sequencial.

## Aplicação (Dot, VPS, versão aprovada)

Leia A7_KNOWLEDGE_SERVICES.md. Use o ambiente Python isolado do A7 com
o extra [knowledge], bucket privado e role de aplicação. Execute init
com role de migração se as tabelas ainda não existirem. A role de aplicação
precisa de SELECT/INSERT em visual_evidence, object_refs e evidence.
Não conceda UPDATE de aprovação nem DDL à aplicação.

    python -m visitor_forge_2d.knowledge_import --project-dir tools/visitor_forge_2d/projects/terrania --legacy-archive /caminho/arquivo-legado.zip --original-dir /caminho/originais --apply

Por padrão, a falta de qualquer original impede escrita. Se o proprietário
autorizar a importação parcial das evidências versionadas, use
--allow-missing-originals; as ausências ficam no recibo, sem criar objetos
falsos. A reexecução com os originais completos registra os bytes que
faltavam, sem alterar os vetores por fonte ou substituir evidências.

O importador exige smoke real de ambos os serviços antes da carga. Faz um
commit SQL por fonte e emite recibo somente após commit. Usa as tabelas
existentes e não cria uma biblioteca paralela. R2 recebe os bytes exatos
do original, relatório, layout, notas, máscara compactada e catálogo.
PostgreSQL recebe as referências por hash, registros lexicais e caminhos
24×24 leves em JSONB. O mesmo objeto no projeto é escrito/verificado uma
vez por execução. Não cria arquivos SVG separados duplicando as máscaras.
Não aprova arte, não grava embeddings externos, não promove ao Terrania.

Falha interrompe a carga na fonte correspondente. As fontes já confirmadas
permanecem. Como não existe transação distribuída, o R2 pode conter objeto
sem linha SQL após falha; reexecutar é seguro, sem exclusão automática.
Revisão geométrica conflitante exige revisão humana (não sobrescrever).
Nenhum segredo deve aparecer no recibo.

## Validação

    python -m pytest -q tools/visitor_forge_2d/tests/test_knowledge_import.py

Teste offline cobre o acervo versionado real, rejeição de original incorreto,
modo plano sem serviços, opt-in de ausência e retomada após falha simulada.
A importação real só é comprovada pelos recibos da VPS. Próxima fase:
reconhecimento de características visuais e rótulos por região revisados.
