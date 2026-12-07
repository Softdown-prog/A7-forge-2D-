# Importação de referências 2D — A7_REFERENCE_LAYOUT_V1

O extrator usa Pillow e processamento determinístico de pixels, sem modelos de IA.
É independente de jogo e não renderiza nem cria um rig 3D.

A partir de tools/visitor_forge_2d, com o pacote instalado:

```sh
python -m visitor_forge_2d.reference_extract --image /caminho/referencia.jpg --layout projects/terrania/hydra/reference.layout.json --output /caminho/novo-diretorio
```

O layout define as caixas em coordenadas absolutas (x0,y0,x1,y1 exclusivos à direita/baixo),
ações e índices explícitos, distância RGB mínima do fundo (threshold), área mínima por
componente conectado e margem para ignorar linhas de grade. Não detecta a grade automaticamente.
Imagens com transparência usam alfa >=128; imagens opacas usam a mediana RGB da borda interna.
O diretório de saída precisa não existir. A ferramenta arquiva os bytes originais em
source.image, o layout, máscaras PNG por quadro e reference.json com hash SHA-256,
dimensões, limites locais, área, paleta quantizada e assinatura 24x24 hexadecimal.
Bits da assinatura seguem ordem de linhas, do mais significativo ao menos significativo;
cada bit indica ocupação >=25% na redução BOX da máscara.

A paleta inclui iluminação/sombras da imagem e não é a cor base real do material 3D.
Sombras parecidas com o fundo, efeitos isolados e objetos encostados à borda podem ser perdidos.
As máscaras são aproximações, exigem inspeção, e não recuperam profundidade nem articulações ocultas.
Próximos passos: refinamento de máscara, marcação anatômica 2D explícita e comparação projetada
com as receitas; nunca inventar um rig como se tivesse sido medido.

## Piloto Hydra

reference.layout.json e reference.summary.json preservam o layout e as medições dos
32 quadros reais da imagem de 1536x864, com 6 assinaturas representativas.
O arquivo original e as máscaras completas foram extraídos localmente; não foram
publicados no Git nesta operação. O resumo não substitui a imagem original.
Não confundir as dimensões da referência com a escala final do jogo. Nenhuma renderização 3D.
