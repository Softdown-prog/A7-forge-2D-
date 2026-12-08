# Cavaleiro — segunda referência de avaliação do A7

Prancha original fornecida pelo proprietário: source.webp (1536×864,
69.830 bytes), preservada sem recompressão. SHA256
f10b97dd150455ed817b28e8414ebef1122992d61ba30273f90215a6b1391344.
Extração executada localmente com código idêntico ao blob
45da9553ab4626740cd8c5a7f321deb12afe6751 (git hash-object conferido).

Layout e 32 quadros: 6 idle, 8 walk, 8 attack, 4 get_hit, 6 death.
Índices zero-based. O relatório mantém assinatura 24×24, limites,
contagem de pixels, fundo e paleta por quadro; reference.detail.json
contém máscaras 64×64 para todos os quadros, com SHA256 do payload.
O teste reexecuta o extrator e o empacotador com a fonte versionada.

## Uso e limites

Conjunto de avaliação separado do mago, para calibrar e testar
generalização. Evitar ajustar limiares só para esta imagem. O algoritmo
atual é determinístico, não uma rede neural. Não inferir geometria
oculta, rig, duração de frames ou direções não observadas. Máscaras
heurísticas não equivalem a rótulos semânticos ou aprovação de arte.

- Espada fina e pluma azul escura podem perder pixels contra o fundo.
- Escudo e espada ocluem membros; não confundir com anatomia.
- Ataque quadros 4–5 (numeração visual): rastros de espada devem ser
  separados da geometria antes do fitting. Rastro não é corpo.
- Morte altera orientação corporal e pode unir acessórios ao contorno.
- Para ajuste estático, começar apenas com idle. As outras ações
  são referências para rastreamento, efeitos e futuro rig.
- Produção futura: quatro direções reais, padrão 96 px e revisão
  manual. Não há receita renderizável de cavaleiro neste lote, nem
  integração ao jogo, nem alteração do algoritmo.

Reprodução: executar os módulos reference_extract e reference_detail
sobre source.webp e reference.layout.json em diretório temporário.
