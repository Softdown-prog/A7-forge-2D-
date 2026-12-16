# A7 advanced 112 · homologação sem treino

Adaptação do kit de preparação para o workflow manual
[A7 advanced 112 validation only](../../.github/workflows/a7-advanced-112.yml).
A execução só aceita main no repositório de origem, ambiente a7-operator-vps,
runner self-hosted com label vpsops e permissão contents: read.
Não há operação de treinamento, publicação de artefatos ou promoção de pesos.

## Configurar o ambiente a7-operator-vps

Variáveis do GitHub Actions, sem conteúdo de licença ou credenciais nos logs:

| Variável | Valor |
|---|---|
| A7_OPERATOR_ROOT | Caminho absoluto para armazenamento privado persistente já existente, fora do checkout |
| A7_ADVANCED_IMAGE_ID | ID imutável sha256: seguido por 64 hexadecimais da imagem local revisada do executor |
| A7_ADVANCED_APPROVAL_PATH | Caminho absoluto para JSON privado já revisado na VPS, fora do checkout |
| A7_OPERATOR_PYTHON | Opcional, caminho absoluto para o Python do operador, padrão python3 |

O JSON contém apenas reviewer, license e license_evidence. A aprovação deve
cobrir o uso interno das famílias sintéticas originais do perfil advanced
no commit 36360d7a82ea3e6322cbd0f9a7e89d17ffd2f4c9. Não inserir aprovação
fictícia. Usar armazenamento exclusivo do operador, com permissão 0700.
O runner precisa de Linux, usuário e grupo não root, git, flock, tar, Docker
local autorizado, Python 3.11+ com NumPy e Node com require("typescript")
resolvido (por exemplo via NODE_PATH do serviço). A imagem precisa dos caminhos
esperados pelo executor congelado, incluindo /usr/local/bin/python3, node,
tsc e /usr/local/typescript/lib/typescript.js. Não há instalação automática.

## Operar e conferir

Após integrar o workflow na main, iniciar em Actions → A7 advanced 112
validation only → Run workflow → main. Reservar o runner para uma carga longa.
O fluxo usa a fila compartilhada a7-operator-vps. O código do produtor
é extraído por git archive do commit fixado. Cada verificação usa Docker
sem rede, em modo somente leitura, com uma CPU, 768 MiB, 64 processos,
32 MiB temporários e limite de 60 segundos. O executor compila com Python
e tsc strict, verifica os oráculos separadamente e remove os contêineres.

O destino é $A7_OPERATOR_ROOT/advanced-112-36360d7a82ea3e6322cbd0f9a7e89d17ffd2f4c9/.
Somente READY.json nesse diretório libera a entrega. O campo directory
indica a tentativa concluída com source/, batch/, config.json e licenses.json.
O registro inclui a imagem, as flags de CPU, as contagens e os hashes dos
JSONL, do manifesto físico e do payload. A sondagem de NumPy não comprova
treinamento. Confirmar avx=false e avx2=false antes de declarar uso sem AVX.
Manter evidence.jsonl fora das entradas. Guardar os hashes em local confiável.

São 16.800 verificações previstas para 10.080 registros, 1.680 por linguagem
e partição. A cada 250 verificações o log mostra progresso. Em caso de falha
consultar attempt.*/error.log na VPS. Se houver indicação de reconciliação,
conferir os contêineres pendentes antes de repetir a execução. Repetir o
workflow reaproveita recibos concluídos com os mesmos parâmetros, aprovação,
imagem e versão do kit. As tentativas incompletas ficam privadas. A proteção
dos recibos depende da integridade do armazenamento local. O SQLite não é
autenticação contra um administrador malicioso. Não usar um lote parcial.
Um READY.json já existente bloqueia nova produção no mesmo destino.

Testes locais de contrato com recibos simulados, sem Docker ou homologação:

```sh
python3 -B -m unittest tools.a7_advanced_112.test_validate
```
