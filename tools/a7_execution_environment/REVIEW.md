# Revisão integrada 0.7 — entrega de preparação

## Escopo e evidências

Base da revisão: 6abc3e825d978a322cb589298741ccbc5d9999d3.
Main observada: 871b907bf95387550efb633d0a805b4819ba3aea.
Seis commits de preparação, sem divergência da main naquele momento.
Comparação pré-revisão: 21 arquivos novos no ambiente e 3 índices
modificados; nenhum arquivo do modelo visual, runtime, workflow ou
infraestrutura ativa alterado. Esta revisão acrescenta teste integrado
e documentação; não muda o comportamento dos módulos.

Em Linux local, usuário não-root, foram reunidos os dez arquivos
Python correspondentes aos blobs da base. Os cinco arquivos Solaris
(package.json, três módulos, um teste) também foram conferidos por blob.
Não foi possível clonar por DNS; usaram-se cópias locais verificadas.
Versões: Python 3.13.5, Node 22.16.0, TypeScript 5.8.3, GCC 14.2.0,
Git 2.47.3. Node/TypeScript diferem da imagem planejada.

| Suíte | Resultado |
|---|---|
| probe | 5/5 |
| workspace | 8/8 |
| adapters | 9/9 |
| supervisor | 10/10 |
| attempts | 8/8 |
| integration (novo) | 2/2 |
| Solaris TaskRunner | 3/3 |
| Total | 45/45 |

Python: 42 casos, 5,493 s, sem skips. Node: 3 casos, sem skips.
Blob do novo test_integration.py: 753182b40437b89c3fab1fcad1d43460db2f070d.
Os novos casos reabrem o workspace e auditam recibos efetivamente
produzidos pelo supervisor, inclusive falha de código com limpeza
confirmada e bloqueio após falha de remoção. O daemon Docker é
simulado; a execução local de compiladores e captura de processos
é real apenas nas fixtures confiáveis dos testes correspondentes.

~~~sh
cd tools/a7_execution_environment
# Usuário não-root; compiladores locais disponíveis.
python3 -B -m unittest discover -v
(cd solaris && node --test)
~~~

## Limites encontrados na revisão

- O toolbox herda digests de imagens, mas apt e dependências opcionais
  não estão integralmente congelados. Ainda não houve build desta cópia
  nem validação no processador da VPS sem AVX/AVX2.
- Supervisor requer daemon local confiável e conta de serviço autorizada,
  que não pode ser compartilhada com modelo ou código de projeto.
  Verificar política efetiva do daemon, mounts, identidade, recursos
  e isolamento reais antes de admitir entradas não confiáveis.
- Sondagem de versões não comprova execução de compiladores ou sandbox;
  validação lexical de paths não substitui isolamento. Workspace não
  torna o snapshot imutável contra o UID do supervisor.
- Auditoria é de consistência local de intenção/recibo, não prova
  autenticidade, nem identifica container órfão diretamente no daemon.
  Lock local não cobre múltiplos hosts. Não permite retry automático.
- O supervisor conserva hashes e tamanhos de captura, não diagnósticos
  completos. Para correção de código e aprendizado, implementar coleta
  privada e limitada de diagnósticos estruturados, com referências a
  evidências. Não usar texto de stderr como instrução ou conceder
  acesso ao plano a segredos, socket ou credenciais.
- Não há execução de testes de projetos arbitrários, escrita de código,
  commits automáticos, protocolo DAG, serviço de fila ou modelo treinado.
  Não confundir os cinco checks de leitura com agente de programação.

## Gate de homologação real (não executado nesta revisão)

Somente em ambiente descartável autorizado com Docker local, nunca
diretamente em serviços ativos. Revisar imagem e origem, construir
explicitamente core, registrar ID imutável e executar smoke.sh e
probe.py conforme README. Usar a conta não-root de supervisão, sem
credenciais no workspace. Testar supervisor.run com arquivos de
fixture Python válido/inválido (e Node, TS, C++, Git quando presentes).
Verificar recibos, ausência de container após cada tentativa, inspeção
de política real (rede, usuário, mounts, recursos e privilégios),
bloqueio após interrupção e reconciliação controlada de órfãos.
Não alterar política para fazer teste passar. Registrar consumo e
compatibilidade CPU antes de ampliar perfis. Não ativar produção com
base nos 45 testes locais.

## Ponto de entrega

A preparação de código está pronta para o Codex continuar na mesma
branch. A main fica preservada; nenhum deploy, CI remoto, treino ou
homologação Docker foi realizado. Ver HANDOFF.md para a implementação
do motor universal. Manter os testes e a separação entre evidência
real, simulação e resultado de aprendizado.
