# Reconhecimento visual — fase 4A

Camada determinística CPU-only sobre as máscaras 24×24 existentes. Não substitui
reference_regions, reference_materials, reference_landmarks ou o compositor.
Separa medidas objetivas (ocupação, proporção, componentes, simetria, borda)
de identificação semântica. O vetor visual a7-shape-grid-v1 tem 36 dimensões:
16 ocupações espaciais, oito projeções verticais e oito horizontais, quatro
medidas de aspecto/preenchimento/componente dominante. Normalização L2 e
enquadramento central preservam aspecto e tornam translação/escala uniformes
aproximadamente invariantes. Não normaliza rotação/espelhamento. Não é o
vetor lexical de 256 dimensões nem um embedding visual neural.

## Medir sem banco ou rede

    python -m visitor_forge_2d.reference_recognition inspect tools/visitor_forge_2d/projects/terrania/knight/reference.summary.json

Retorna uma entrada por quadro, hash da máscara, medidas e vetor ou empty.
Não infere cabeça, braços, material ou pose por nome da pasta. Não cria
curvas suaves, não certifica geometria oculta. A máscara inteira pode
conter VFX, roupas ou objetos destacados; consultar notas de revisão antes
de rotular. Máscaras legadas RGB não são silhuetas e não entram neste modelo.

## Reconhecer com exemplos revisados

Manifesto A7_REVIEWED_SHAPE_EXEMPLARS_V1: reviewed=true e examples contendo
sourceSha256, action, index, maskSha256 (SHA256 dos 72 bytes decodificados
de mask24Hex), family, label, split (train/validation). O operador deve
rotular a máscara inteira explicitamente e agrupar personagens/variantes
relacionados na mesma family. Não usar a mesma família em treino/validação.
O importador confere os relatórios e rejeita máscaras iguais entre splits.
O campo reviewed é declaração do operador, não assinatura de aprovação.

    python -m visitor_forge_2d.reference_recognition recognize consulta.json --exemplars revisados.json --training-reports treino1.json treino2.json validacao1.json validacao2.json

Compara por cosseno, usando a melhor evidência por rótulo; requer pelo
menos dois rótulos competidores. Só libera candidato com similaridade >=.92
e margem >=.035 e rótulo habilitado na validação. Habilitação exige duas
famílias de validação por classe, pelo menos 75% de acerto dos exemplos
da classe e nenhuma previsão falsa positiva no conjunto fornecido.
Sem conjunto revisado suficiente, retorna unknown. O resultado candidate
não é aprovação. A pontuação não é probabilidade. Esses gates são iniciais,
não calibrados em acervo amplo; não há garantia de generalização.
Não usa fonte/família conhecida da própria consulta na comparação.
Para avaliação externa, separar um terceiro conjunto de teste independente;
não reutilizar a validação para alegar precisão fora da amostra.
O acervo atual não tem rótulos revisados suficientes de partes por máscara;
não são inventados nesta fase. Reconhecimento de partes, cores e materiais
com recortes segmentados, exemplos rotulados e validação independente é
a fase 4B. Não rotular grifo montado em quadros que mostram só o mago/VFX.

## Indexar descritor visual no PostgreSQL (Dot, após importação)

    python -m visitor_forge_2d.reference_recognition index tools/visitor_forge_2d/projects/terrania/knight/reference.summary.json --revision 1

Usa o DSN protegido e a tabela embeddings existente. Antes de inserir,
confere identidade da fonte/quadro/revisão e assinatura exata da geometria
já importada. Requer SELECT em evidence e SELECT/INSERT em embeddings.
Não cria tabelas nem altera revisão/aprovação. Repetição é idempotente.
A busca existente do reference_knowledge por modelo e dimensão continua
restrita à evidência aprovada: candidatos não passam a ser pesquisáveis
como conhecimento aprovado só por indexação. R2 e originais permanecem
intactos. O comando é opt-in, não roda no CI com credenciais reais.

## Testes

    python -m pytest -q tools/visitor_forge_2d/tests/test_reference_recognition.py

Casos sintéticos para invariância, rejeição e validação, mais cobertura
dos relatórios reais e verificação simulada de vínculo SQL. Não alegar
acurácia semântica real sem anotações independentes. Nenhuma promoção.
