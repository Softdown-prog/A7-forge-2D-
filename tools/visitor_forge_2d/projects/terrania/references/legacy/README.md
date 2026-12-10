# Terrania — acervo legado de referência procedural

Lote do proprietário: 20 uploads em duas mensagens, 16 imagens únicas.
481 regiões manuais preliminares: 328 de terreno/mistos, 112 poses de
montarias, 27 vegetação/objetos de inverno, 12 baús, uma criatura e
uma cena. Não são 481 sprites aprovadas. A ficha preserva tamanho,
SHA256 do original, caixa em pixels nativos e hash dos pixels RGB
de cada recorte. Evidência: média RGB, quatro cores dominantes em bins
de 32, média RGB das quatro bordas N/E/S/W e média do gradiente absoluto
horizontal/vertical. Não são mapas de altura, máscaras semânticas ou
prova de encaixe de tiles. Revisão dos limites é obrigatória.

## Fontes originais

O arquivo externo `a7_terrania_referencias_legado.zip` entregue ao dono
contém os 16 originais sem recompressão e as evidências completas.
SHA256 4084c4d52366d644c1280306bbe52af6b865cf0e506f6d35908cbed36114cda4. Os 15 MB de binários NÃO
foram versionados neste PR. Os caminhos sourcePath são relativos ao
ZIP, não arquivos presentes no Git. As evidências JSON e o catálogo
foram versionados integralmente, com verificação de transferência.
Não colocar o arquivo de referência no bundle do jogo.

A partir de tools/visitor_forge_2d, com o pacote instalado:

```sh
python -m visitor_forge_2d.reference_catalog projects/terrania/references/legacy /caminho/a7_terrania_referencias_legado.zip
```

O verificador confere os bytes, dimensões e hashes RGB de todos os
recortes, sem extrair caminhos do ZIP nem aprovar arte.
O CI valida a estrutura do catálogo e o verificador com fixture
sintética; o arquivo externo é necessário para validação real.

## Categorias e próximos passos

- mounts: cavalo e grifo; sete poses por linha visíveis apesar da
  legenda oito. Rótulos de direção, estados montado/a pé e poses
  precisam de revisão. Não inferir animação oculta, não espelhar.
  Separar sela, cavaleiro, corpo, patas, asas, capa e equipamento.
- terrain: grama, neve, gelo, lama, turfa, água, pântano, floresta
  e cemitério; distinguir tiles de elementos decorativos e VFX.
  Medir encaixes reais com amostras de borda e variação de densidade.
- vegetation: 17 variantes de árvores e dez objetos de inverno.
  Neve, cristais e flores como materiais/camadas; fundos coloridos
  não equivalem à transparência.
- objects: 12 baús, dobradiças, tampas, fechaduras e materiais;
  fundo xadrez impresso não é alfa.
- creatures: anatomia quadrúpede vegetal, raízes, folhas, musgo.
- scenes: composição de pântano para proporções e iluminação.

Os dados servem a calibração e regressão determinísticas, não
treinamento de rede neural. Nenhuma alteração em receitas atuais,
motor IK, workflows, Terrania ou arte aprovada.

## Protótipo anterior ao navegador

O catálogo [Worldgame/2d2](../worldgame_2026/README.md) complementa estas referências com inventário e metadados históricos. Uso exclusivo no perfil Terrania; não misturar com treino genérico nem alterar câmera atual.
