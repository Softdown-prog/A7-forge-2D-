# Mago de fogo — referência independente

Prancha fornecida pelo proprietário, 1536×864, 92.076 bytes WebP,
preservada byte a byte. SHA256 fbaedc05c7698b311527b3c2e2e430a1099ed88b15dce51ef0ed0b3de1c2af4f.
32 quadros: idle 6, walk 8, attack 8, get_hit 4, death 6.
Extrator e empacotador existentes: threshold 22, minArea 8, inset 3.
Máscaras 24×24 e 64×64 de ocupação, paletas, limites e componentes
conexos. Reexecução do extrator no CI verifica todos os resultados.
Os dados são referência de avaliação, não treinamento de rede neural.

## Limites observados
- O fogo no cajado já aparece em idle e walk. Não usar a máscara
  integral como alvo de geometria corporal sem separar VFX.
- Nos ataques 4–6 (numeração visual), a chama avança; a separação
  temporal do efeito e a origem do disparo são problemas genéricos.
- Na morte, chapéu e cajado se desprendem, há mudança de postura e
  o quadro final mostra cinzas/fumaça, não um corpo renderizável.
- Ataque índices 3,4,5 e morte 1,2,3,4 atingem a margem interna da
  célula na extração; revisar clipping, não inferir pixels perdidos.
- As notas são observações manuais; componentes conexos não são
  segmentação semântica. Nenhum rig, timing, profundidade ou vistas
  ocultas foram inferidos. Nenhuma mudança na receita V3, no motor,
  nos PRs #187/#188 ou no Terrania. Não promover automaticamente.

Próximo trabalho: separação de efeitos e acessórios por sementes
semânticas com rastreamento e confiança temporal, reaproveitável
nos três conjuntos. Revisão humana antes de usar em fitting.
