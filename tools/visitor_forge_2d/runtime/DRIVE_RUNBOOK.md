# Ingestão visual privada do Google Drive

O `a7-forge-runtime` pesquisa alterações no Drive a cada 300 segundos por padrão. O mesmo worker CPU usa a fila SQLite WAL e trabalha em uma operação de cada vez. O módulo roda somente com `A7_GOOGLE_DRIVE_ENABLED=1`. A configuração distribuída deixa a ingestão desligada. A montagem opcional fica em [compose.drive.yaml](compose.drive.yaml).

## Contrato operacional

| Configuração | Valor padrão ou função |
|---|---|
| `A7_GOOGLE_DRIVE_ENABLED` | `0`. Ativar só após autorização. |
| `A7_GOOGLE_DRIVE_CREDENTIALS` | Caminho do JSON da conta de serviço. O overlay monta o arquivo do host somente para leitura em `/run/secrets/a7-drive-reader`. |
| `A7_GOOGLE_DRIVE_FOLDER_ID` | Identificador da única raiz autorizada. O proprietário mantém a raiz privada. |
| `A7_GOOGLE_DRIVE_INTERVAL` | `300` s entre varreduras, faixa 10–86400 s. |
| `A7_GOOGLE_DRIVE_MAX_BYTES` | 8 MiB, configurável para baixo. |
| `A7_GOOGLE_DRIVE_MAX_PIXELS` | 1.000.000 pixels por quadro, configurável para baixo. Há também limite de 8.192 pixels por lado e 2× o orçamento por arquivo animado. |

O mount deve ser legível pelo UID 10001 do contêiner em arquivo de acesso restrito. Mantenha o arquivo e o `runtime.env` fora do checkout. O processo usa uma conta de serviço com permissão de **leitor**, escopo OAuth `drive.readonly`, token em `oauth2.googleapis.com` e Drive v3 em `www.googleapis.com`. O cliente valida a cadeia de pastas antes e depois de cada download, ignora atalhos, exige um único pai e recusa redirects. Mantenha a conta provisionada compartilhada apenas com o necessário e sem delegação de domínio. [Escopos e conta de serviço](https://developers.google.com/identity/protocols/oauth2/service-account) · [Listagem Drive v3](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/list) · [Leitura Drive v3](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/get)

Cada página tem até 32 entradas. A varredura segue até 8 níveis de subpastas, 512 pastas e 128 páginas por pasta. Salva os cursores no WAL, em fatias de até seis páginas, e suspende admissões quando a fila interna chega a 128 arquivos. Limites ou busca incompleta ficam visíveis em `lastScan=limited`. São aceitos PNG, JPEG, WEBP, GIF, BMP e TIFF. Um identificador de arquivo e uma versão do Drive identificam cada revisão da origem. A revisão é verificada antes e depois da captura, junto com tamanho e MD5 do Drive, quando fornecido. A fila usa SHA-256 dos bytes e versão do extrator para deduplicar evidência e mantém as origens separadas no PostgreSQL. Até quatro tentativas por arquivo, com espera de 5, 10 e 20 s entre elas. Corrupção e limites encerram o arquivo em quarentena lógica; alterações posteriores entram sob nova versão. O original continua no Drive. Falhas terminais ficam registradas para análise do operador.

A análise roda em processo filho com teto de 448 MiB de espaço de endereçamento, no máximo 120 s e sem concorrência adicional. O runtime mantém 0,75 vCPU e 640 MiB no Compose. A montagem e o comando de ingestão ficam no runtime administrativo. O workflow remoto continua usando a interface de pedidos validada e os workers de teste e o CI continuam independentes.

## Evidência e persistência

- `a7_knowledge.drive_observations` guarda a observação identificada por SHA-256 e versão do extrator, geometria leve e manifesto. `drive_descriptors` guarda vetores visuais de 36 dimensões e o modelo para candidatos regionais. `drive_provenance` guarda origem, revisão, metadados literais e vetor lexical de 256 dimensões. A geometria é separada dos vetores de similaridade.
- `drive_reviews` reserva um histórico separado de revisão explícita por operador autorizado. O processo escreve observações e candidatos, com zero aprovações automáticas ou promoção para Terrania. Os contratos e tabelas anteriores permanecem disponíveis.
- O bucket privado `a7-forge-knowledge` guarda os bytes originais, máscaras, recortes, amostras de textura, SVG, geometria e relatórios verificados. Chaves seguem `v1/drive_observations/sha256/<prefixo>/<sha256>`. O PUT condicional impede sobrescrita e a leitura completa valida SHA-256 e tamanho, inclusive em duplicatas. [Compatibilidade S3 do R2](https://developers.cloudflare.com/r2/api/s3/api/)
- A captura e o manifesto preparado são checkpoints privados deste worker no volume da fila. Antes de gravar o registro, verifica todos os objetos do manifesto. A transação grava e verifica referências, observação, descritores e origem; uma leitura após o commit confirma o recibo. Se houver interrupção entre R2 e PostgreSQL, a tentativa seguinte reutiliza os bytes e o manifesto locais, verifica o que já existe e grava o registro. Uma tentativa depois de um commit recupera a classificação de duplicata original. Um objeto faltante pode ser recriado se os mesmos bytes produzirem o manifesto idêntico. Um hash inválido é falha, pois a chave imutável continua intacta. Objetos órfãos após falha terminal podem ser inventariados em revisão autorizada. A ingestão não executa DELETE.
- Para reprocessar com uma versão nova, incrementar `VERSION` em `visual_observation.py`. A próxima varredura abre fila lógica e registros por nova versão, aproveitando objetos idênticos por hash. A reversão de imagem preserva o WAL, o histórico, os registros anteriores e os objetos. Uma alteração determinística no formato das evidências exige nova versão do extrator.

### Capacidades e limites

| Módulo | Uso para referências sem layout |
|---|---|
| `reference_extract`, `reference_static` | Segmentação por borda uniforme, suporte do canal alfa e assinaturas de silhueta. Layouts manuais de `reference_static` continuam disponíveis para revisão posterior. Em fundo opaco heterogêneo, preserva amostras tonais e registra máscara indeterminada. |
| `reference_shape`, `reference_knowledge` | Centroides, fronteiras e caminhos SVG da ocupação 24×24, caixas e retângulos preenchidos verificáveis. Curvas são amostras discretas da silhueta. |
| `reference_detail`, `reference_appearance` | Pacotes existentes em raster único sem redimensionamento. A análise genérica acrescenta paleta, grade de luminância, gradientes amostrados, contraste local e recortes de textura com evidência. A aparência tonal não resolve propriedade das sombras ou iluminação física. |
| `reference_topology`, `reference_regions`, `reference_landmarks` | Topologia, componentes e pontos geométricos da silhueta. Rastreamento anotado exige correspondências explícitas. O relatório não atribui anatomia ou rig. |
| `reference_temporal`, `reference_materials` | A ordem e a duração vêm do arquivo quando codificadas; sem ordem temporal inferida de spritesheet. Comparação temporal guiada e classificação de materiais exigem baselines ou protótipos calibrados. |
| `reference_recognition`, `semantic_knowledge`, `knowledge_import` | Reuso dos descritores geométricos, vetor lexical e da camada comum de verificação de objetos usada pelo importador. A ingestão ignora reconhecimento por exemplares rotulados, aprovação e importação Terrania. |

O relatório registra origem da máscara, dimensões nativas e de análise (até 512 por lado), resolução da geometria, cobertura `measured/partial` e limites por raster. Para uma possível spritesheet, corredores vazios coerentes geram células espaciais candidatas. Grades ambíguas ou incompletas mantêm evidência conjunta, com limite explícito. Até oito quadros codificados são analisados, com orçamento acumulado e truncamento registrado. Orientação EXIF, sentido de leitura semântico e reconstrução de curvas Bézier são etapas de revisão posterior.

## Painel

O exportador existente `python -m a7_runtime.panel` lê o heartbeat administrativo. Sua versão externa continua 1 e o objeto opcional `drive.version=1` aparece quando a ingestão está habilitada. A seção do Painel que consome o exportador pode ser implementada no repositório do Painel, fora deste PR.

| Campo | Significado |
|---|---|
| `state`, `lastScan`, `manualPending` | Estado do worker, resultado da varredura e solicitação manual pendente. `waiting` inclui espera por intervalo, serviço ou backoff. |
| `found`, `pending`, `processed`, `duplicates` | Revisões descobertas, em fila, observações novas e origens com conteúdo duplicado. |
| `failed`, `quarantined`, `skipped`, `partial` | Erros com tentativas esgotadas, imagens inválidas ou acima dos limites, revisões indisponíveis e arquivos de cobertura parcial. |
| `averageSeconds`, `evidence`, `lastSync` | Duração média da última tentativa dos estados terminais processados/duplicados/falhos/quarentena, regiões novas registradas e horário UTC da última varredura finalizada, mesmo se limitada. |
| `cpuPercent`, `memoryBytes` | Contêiner do runtime em cgroup v2, 100% representa um núcleo lógico. `null` até obter amostra ou se indisponível. |

Use a interface administrativa local existente para três comandos fixos no contêiner, `python -m a7_runtime pause`, `python -m a7_runtime resume` e `python -m a7_runtime drive-scan`. Os dois primeiros operam o gate global. O terceiro enfileira uma varredura no mesmo worker sem receber parâmetros externos e é rejeitado durante pausa ou manutenção. Para integrar botões, mapeie cada ação do Painel a seu comando fixo autorizado no host. O leitor de status continua com acesso apenas de leitura ao heartbeat. Nenhum identificador do Drive, nome de arquivo, caminho de credencial ou URL de objeto sai no exportador.

## Homologação real pela Sol, depois da autorização

1. Confirmar à parte a instalação e as permissões do runtime, PostgreSQL 18/pgvector em `a7_forge`, bucket privado `a7-forge-knowledge`, rede e Painel. Validar saúde pelo [runbook do runtime](README.md). Verificar a conta provisionada e o mount de leitor sem abrir, copiar ou registrar a chave. Usar uma pasta piloto privada com exatamente um PNG de teste autorizado.
2. Com o recurso desligado e seguindo o fluxo de revisão de releases, preparar o rollback para a imagem anterior. Executar a migração aditiva usando os dois Compose existentes, perfil `migration`, serviço `migrate` e comando `migrate-drive`, após a instalação do schema-base e pgvector. Usar a credencial de migração já prevista pelo runtime. Conceder ao papel de aplicação apenas `SELECT, INSERT` em `drive_observations`, `drive_descriptors`, `drive_provenance` e `object_refs`, além de `USAGE` no schema. Reserve `drive_reviews` ao papel de revisão.
3. Com a autorização para o primeiro PNG, preencher as três configurações de Drive no arquivo protegido e carregar o overlay junto aos dois Compose existentes. No ambiente do atualizador administrativo, manter `A7_RUNTIME_DRIVE_OVERLAY=1` quando a instalação usa esse overlay. Ao trocar imagem ou configuração, usar `maintenance-on`, esperar `summary.running=0` e respeitar o rollback do [runbook](README.md). Um dreno de ao menos 125 s dá espaço para o limite real de 120 s. Após a checagem, liberar manutenção e executar `drive-scan` ou aguardar a varredura automática.
4. Conferir no Painel que a raiz piloto trouxe uma única revisão. No canal autorizado, comparar o hash do original salvo com o manifesto, consultar o registro e a origem no PostgreSQL e verificar uma amostra de máscaras/relatório. Conferir `state=observed`, descritores regionais candidatos, zero aprovações e zero alterações no Drive. Registrar horário, contagens, duração, uso de CPU/RAM e inconsistências sem expor identificadores ou segredos.
5. Somente depois de aceitar o resultado do PNG, adicionar à mesma pasta piloto um lote pequeno e autorizado com arquivo duplicado, revisão alterada, sprite e referência opaca. Deixar o runtime varrer sem intervenção por arquivo. Repetir a verificação amostral, conferir origem para duplicatas e histórico de revisão, conferir cobertura parcial e medir fila, duração e pico de memória. Aceite de desenho e promoção são decisões separadas.
6. Em caso de falha, pausar, aguardar dreno e manter o volume da fila. O operador pode desativar a feature e voltar à configuração/imagem anterior pelo fluxo administrativo. Reter WAL, histórico e objetos verificados. A ativação real e a UI do Painel exigem verificação no ambiente autorizado.

## Reproduzir localmente

Na raiz do repositório, em ambiente descartável, instalar `./tools/visitor_forge_2d[knowledge,drive]` num venv e rodar os testes existentes de referências e `(cd tools/visitor_forge_2d/runtime && python -m unittest discover -s tests -v)`.

Para o lote completo, subir um PostgreSQL **descartável** com `pgvector/pgvector:pg18`, usuário `postgres`, banco novo `a7_forge`, `POSTGRES_PASSWORD=fixture_a7_local` e porta publicada apenas em loopback. Definir `A7_TEST_PG_PORT` com essa porta e executar `python tools/visitor_forge_2d/runtime/tests/drive_smoke.py` no venv. O teste inicia `python -m a7_runtime serve` e fornece fixtures HTTP para OAuth, Drive e o protocolo S3. Nenhuma configuração de produção é lida. O teste imprime contagens de evidência, origens, hashes, confirmações de objetos e aprovações. O [smoke da imagem](tests/smoke.sh) cobre a instalação, Compose e o caminho remoto independente. O teste HTTP simulado não verifica ACL do bucket, conta do Drive, instalação do Painel nem conectividade de produção.

### Resultado observado em ambiente descartável

A execução pelo `serve` terminou com 10 revisões descobertas, 5 observações por SHA-256, 6 origens, 1 duplicata, 3 quarentenas e 1 item movido para fora da raiz antes do download. O lote registrou 7 regiões de evidência, 38 objetos e zero aprovações. O teste confirmou 69 leituras de verificação após uploads e retries, incluindo a retomada do checkpoint sem baixar novamente o original. A duração média reportada para esse lote sintético foi 1,11 s. A medição do contêiner sob a cota de produção e os tempos com serviços reais ficam para a homologação.
