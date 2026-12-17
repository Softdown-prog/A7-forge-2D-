# A7: checagem de cobertura antes do treino misto

O comando lê lotes concluídos e compara o que já existe com os perfis habilitados no código. Não gera exemplos, não muda lotes, não inicia treino e não promove pesos.

```sh
python -m tools.a7_code_learning.mixed_coverage \
  --batch advanced /caminho/do/lote-advanced PIN_HOMOLOGADO \
  --batch bash /caminho/do/lote-bash PIN_HOMOLOGADO
```

Use **pins de recibos já revisados**. O comando confere o perfil declarado, os hashes, as contagens e os exemplos limpos por linguagem e divisão. Não infere homologação só pela existência de arquivos. Um lote de TypeScript não prova a cobertura de Angular. O perfil `advanced` já cobre as famílias de `pilot` e `expanded`; não carregue as versões sobrepostas separadamente. Cada perfil independente recebe um lote selecionado para esta checagem.

O JSON indica `verified`, `covered_by`, `missing` e `blocked` por perfil. O código 2 indica cobertura incompleta ou falha de verificação; 0 significa **pronto para o preflight**, não pronto para treinar. O `training_readiness` ainda precisa validar o conjunto combinado com os mesmos pins, inclusive vínculo dos recibos, conflitos entre divisões, deduplicação e o índice real. O inventário contabiliza exemplos limpos, não garante que uma rodada curta amostre todos eles. Instrutivos são listados separadamente e precisam de validação própria; não são aceitos como lotes de código bruto.
