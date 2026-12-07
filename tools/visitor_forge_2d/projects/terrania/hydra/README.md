# Hidra verde — estudo volumétrico V01

Rascunho de autoria; não aprovado nem integrado ao Terrania. A referência de imagem original não foi recuperada nesta sessão; proporções, materiais, nomes e timings das cinco ações são hipóteses de trabalho, não medições. A câmera e a luz vêm do perfil Terrania. As quatro direções reais são responsabilidade do exportador, sem espelhamento.

A partir de tools/visitor_forge_2d, com o pacote instalado:

```sh
python -m visitor_forge_2d.volume_design_form check --form projects/terrania/hydra/hydra_v01.form.json
python -m visitor_forge_2d.volume_design_form compile --form projects/terrania/hydra/hydra_v01.form.json > /tmp/hydra_v01.json
python -m visitor_forge_2d.volume_animation_preview --recipe /tmp/hydra_v01.json --clips projects/terrania/hydra/hydra_v01.clips.json --output /tmp/hydra_v01_preview --size 144
```

A primeira prévia é diagnóstico, não tamanho final de sprite. Antes de publicação, inspecionar recortes, silhueta nas quatro direções, articulações de mandíbula e pescoços, contatos das quatro patas e pose de morte (agora usa o modo genérico de suporte pela malha inteira, `groundMode: mesh`). Depois medir altura real, escolher escala proporcional e verificar orçamento agregado de bytes. Não enviar ao CH Blender antes da validação procedural e não fazer merge antes do CI verde.

## Refinamento antes da renderização

- Cabeças: narinas, sobrancelhas, bochechas, dentes superiores/inferiores e queixo com vínculos explícitos.
- Pescoços: seção mais suave e faixa ventral com a mesma cadeia de skinning.
- Corpo: maior massa muscular, junções arredondadas, crista e garras curvadas.
- Animação: ataque escalonado das três cabeças e balanço de repouso com fases distintas.
- Motor: `groundMode` opcional em A7_VOLUME_CLIP_V1. `parts` preserva o comportamento antigo; `mesh` usa o ponto mais baixo de toda a malha antes de aplicar a altura aérea. Não é solver de colisão entre partes ou IK; a opção não altera `groundParts` como conjunto de contatos elegíveis.

Nenhum render realizado neste lote. A referência visual original continua indisponível; a anatomia e a paleta são decisões provisórias.
