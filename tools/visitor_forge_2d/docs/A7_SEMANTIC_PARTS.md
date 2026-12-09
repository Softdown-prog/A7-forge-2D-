# Fase semântica S1 — corpus de partes revisadas e baseline

O módulo `visitor_forge_2d.semantic_parts` cria um corpus offline, por
projeto, a partir de formulários de componentes e dos originais privados.
Cada exemplo precisa do hash exato do recibo aceito pelo operador
(`knowledge_component_review`); o módulo recalcula a revisão. Não publica
imagens, pesos, aprovações nem resultados no Git, Drive, PostgreSQL ou R2.

## Uso local

Crie um manifesto privado, com arquivos relativos à pasta dele:

```json
{
  "contract": "A7_SEMANTIC_PART_MANIFEST_V1",
  "projectId": "terrania",
  "examples": [
    {
      "family": "shipwreck-wood",
      "split": "train",
      "form": "plank-form.json",
      "source": "reference.jpg",
      "receiptSha256": "SUBSTITUIR_PELO_HASH_REAL_ACEITO"
    }
  ]
}
```

```sh
python -m visitor_forge_2d.semantic_parts manifest.json --output parts-report.json
```

Atribua manualmente famílias a variantes relacionadas, inclusive fontes
diferentes. Não atribua famílias por arquivo ou rótulo automaticamente.
O limite é 512 exemplos. O módulo rejeita fonte/família em splits distintos,
regiões duplicadas, assinaturas ou vetores repetidos (inclusive no mesmo
split), e rótulos conflitantes com forma idêntica. O hash do dataset inclui
a proveniência de cada revisão e a versão do descritor. A saída não contém
os arquivos originais, mas ainda é derivada de dados privados.

## Escopo e avaliação

O rótulo é o par categoria/papel explicitamente revisado; o vetor de 36
características é medido no alfa do **desenho procedural candidato**, não
no recorte da imagem original. O alfa é limiarizado em 128, recortado e
normalizado em uma grade 24×24 com proporção preservada. Não são máscaras
semânticas extraídas automaticamente, nem segmentação de personagens.
Partes visualmente indistinguíveis pelo descritor podem exigir cor,
contexto, máscaras anotadas ou novos descritores.

O baseline não neural mede vizinho mais próximo por rótulo, usa os
limiares conservadores existentes e contabiliza abstenções. Reporta
acurácia sobre todos os exemplos de validação, cobertura e acurácia entre
decisões; exige dois papéis compartilhados para status measured. Esse
status significa apenas que houve medição, não aprovação. Os testes
sintéticos não comprovam desempenho artístico ou generalização real.
Uma família atribuída incorretamente pode ainda causar vazamento.

Próximos passos: coletar exemplos reais com revisão e famílias
independentes, medir o baseline, definir anotação explícita de máscaras
nas referências originais e treinar um classificador separado do
autoencoder V1C. Não mudar os checkpoints existentes nem habilitar
integração com composição, agendamento ou produção sem homologação.

Continuação S2: [partes anotadas no original](A7_SOURCE_SEMANTIC_PARTS.md).
