# V2.5 — experimento neural nativo offline

Consome exclusivamente A7_NATIVE_REVIEWED_CORPUS_V1 da revisão V2.4.
Reutiliza o motor denso 36→24→12→24→36, SGD, seed 729, LR .05, batch 8.
Não é treino do gerador de imagens: reconstrói descritores de silhuetas.
Sem novo pacote, GPU, TensorFlow, banco, R2 ou alteração de campanha V1.
O módulo funciona em Python 3.11+ com PYTHONPATH apontando para runtime;
NumPy é opcional (A7_NEURAL_BACKEND=auto/python/numpy).
Definir OPENBLAS_NUM_THREADS=1 e OMP_NUM_THREADS=1 antes de executar.

## Campanha

Usar o hash do corpus revisado, conferido pelo operador. O módulo
revalida recibos, estrutura, versões, dimensões, fontes e famílias, mas
não possui os originais: não autentica revisores nem recalcula extração.
Não aceitar corpus não confiável; refazer a revisão se houver dúvida.
Os conjuntos são os do manifesto original; nunca redistribuir por SHA.

Fixar o orçamento antes do treino (1..480 passos, fatias de 1..10).
Exemplo com 20 passos, usando arquivos privados e nomes exclusivos:

```sh
python -m a7_runtime.native_neural train --corpus corpus-v2.json --corpus-sha HASH --limit 20 --steps 10 --output step-010.json
python -m a7_runtime.native_neural train --corpus corpus-v2.json --corpus-sha HASH --limit 20 --steps 10 --resume step-010.json --output step-020.json
```

O checkpoint liga corpus, backend, pesos, cursor, orçamento e pai.
Não sobrescreve arquivos; pode continuar no Colab ou na VPS.
O treinamento só usa o conjunto train e calcula métricas em validation.
Não usa o test para selecionar parâmetros ou parar antecipadamente.
Mudança de corpus ou orçamento exige outro experimento.
Hashes são integridade, não assinatura nem prova da trajetória de SGD.

## Avaliação final

Somente após completar o orçamento, conferir o SHA do checkpoint e
executar explicitamente:

```sh
python -m a7_runtime.native_neural evaluate --corpus corpus-v2.json --corpus-sha HASH --checkpoint step-020.json --checkpoint-sha HASH_CHECKPOINT --output evaluation.json
```

Compara três métodos: rede inicial sem treino, média dos descritores
do treino (baseline simples), rede treinada. MSE por fonte e macro-MSE
por família (cada família tem peso igual). Recalcula métricas usando
Python puro, sem confiar nos números do checkpoint. O indicador
beatsBothBaselinesOnTest exige superar ambos nos dois erros de teste;
não é gate de produção. Não ajustar hiperparâmetros repetidamente pelo
teste; reservar outro conjunto inédito para experimentos posteriores.
O arquivo corpus inclui vetores de teste, logo o isolamento é de uso
pelo código, não controle de acesso. Testes sintéticos não demonstram
qualidade real ou capacidade de desenhar. Revisar famílias e referências,
repetir com corpus maior e comparar resultados antes de qualquer promoção.
